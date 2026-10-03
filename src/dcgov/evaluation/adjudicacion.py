"""Adjudicacion manual de las detecciones que la evaluacion cuenta como invalidas.

La funcion de evaluacion es binaria: una deteccion (fila, columna) acierta si esa
fila estaba corrompida en esa instancia, y es invalida en cualquier otro caso. El
jurado senalo que esa dicotomia mete en la misma bolsa tres cosas distintas, y
que mientras lo haga la precision reportada esta sesgada a la baja sin que se
sepa cuanto:

1. un falso positivo de verdad: la herramienta marco un registro legitimo;
2. un acierto mal atribuido: la fila si estaba corrompida, pero la herramienta la
   senalo por otra columna o la atribuyo a otra instancia;
3. una deteccion correcta no anotada: la fila trae un fallo real que ya venia en
   los datos oficiales y que el ledger no anota, porque no lo inyecto nadie.

Solo la primera es un error de la herramienta. Este modulo no decide cual es
cual -ese juicio es del autor y no se puede automatizar sin convertir la
correccion en una peticion de principio- sino que construye el instrumento que
convierte ese juicio en una cifra con intervalo:

- `muestrear` toma la clasificacion de `metrics.clasificar`, extrae una muestra
  estratificada reproducible de las detecciones invalidas y escribe una ficha;
- la ficha es un CSV firmado donde cada caso llega con todo lo necesario para
  juzgarlo -el valor, la fila completa, la regla, lo que el ledger dice de esa
  fila, si esta en el bloque de control, si tiene violaciones nativas- y dos
  columnas vacias, `veredicto` y `nota`;
- `precision_ajustada` lee la ficha llena y devuelve la precision corregida con
  su intervalo de confianza, junto a la cruda para poder comparar.

La firma cubre solo las columnas fijas de la ficha, no las dos que la persona
llena. Es la misma idea del ledger -un artefacto alterado falla en vez de
producir una metrica silenciosamente erronea- adaptada a un archivo cuyo
proposito es que alguien escriba en el.

Las decisiones metodologicas -tamano de muestra, vocabulario, metodo del
intervalo y tratamiento de lo indecidible- estan en ADR-007, y el protocolo de
uso en `docs/adjudicacion.md`.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from ..injection.ledger import Ledger
from ..seeds import GLOBAL_SEED, derive_seed, rng
from .metrics import Clasificacion, _key

ESQUEMA_FICHA = 1

# ------------------------------------------------------------------ vocabulario

VEREDICTOS = {
    "falso_positivo": "la fila es legitima en esa columna: error de la herramienta",
    "atribucion": "la fila si estaba corrompida, pero senalada por otra columna o instancia",
    "nativa": "la fila trae un fallo real que los datos oficiales ya traian y el ledger no anota",
    "indecidible": "no se puede juzgar con la informacion de la ficha",
}
"""Vocabulario cerrado de veredictos (ADR-007).

Son cuatro y no mas porque cada uno tiene un efecto distinto y declarado sobre el
numerador de la precision. Un vocabulario mas fino -distinguir, por ejemplo, el
fallo nativo que el censo ya conocia del que no- produciria categorias que el
adjudicador no puede separar de forma fiable, y una categoria que no se aplica de
forma consistente es peor que no tenerla.
"""

NO_SON_ERROR = ("atribucion", "nativa")
"""Veredictos que rescatan la deteccion: la herramienta vio algo, aunque el ledger
no lo anotara donde ella lo puso."""

INDECIDIBLE = "indecidible"

UMBRAL_INDECIDIBLES = 0.10
"""Por encima de esta fraccion de la muestra, la estimacion se reporta con la
advertencia de que las cotas, y no el punto, son el resultado defendible."""

# ------------------------------------------------------------------ estratos

ESTRATO_CONTROL = "control"
"""La fila pertenece al bloque de trampas: registros raros pero legitimos que
nadie corrompio. Es su propio estrato porque ahi el veredicto esperado se conoce
de antemano, y eso lo convierte en la calibracion del adjudicador."""

ESTRATO_SIN_ANOTACION = "sin_anotacion"
"""El ledger no dice nada de esa fila. Es el estrato donde viven los falsos
positivos de verdad y los fallos nativos no anotados."""

ESTRATO_RESTO = "resto_colapsado"
"""Los estratos que el reparto habria dejado sin casos, fundidos en uno.

El nombre no puede chocar con el de una instancia de la taxonomia -que empiezan
por letra y numero- ni con los dos de arriba."""

MINIMO_POR_ESTRATO = 2
"""Casos que todo estrato del diseño debe recibir.

Dos y no uno: con un solo caso el estrato da su `theta_h` y no da varianza, de
modo que el estimador tiene que colapsarlo con otros para estimarla y el
intervalo se calcula sobre un diseño distinto del que se muestreo. Con dos,
cada estrato del diseño admite su propia varianza."""

# ------------------------------------------------------------------ ficha

COLUMNAS_FIJAS = (
    "id_caso",
    "linea",
    "row_id",
    "columna",
    "estrato",
    "estrato_declarado",
    "regla",
    "regla_origen",
    "mensaje",
    "valor",
    "ledger_fila",
    "en_control",
    "nativa",
    "fila_json",
)
"""Lo que la ficha le da al adjudicador. Va firmado: si cambia, la ficha deja de
corresponder a la muestra que dice representar."""

COLUMNAS_VEREDICTO = ("veredicto", "nota")
"""Lo que el adjudicador escribe. Queda fuera de la firma por construccion."""

COLUMNAS_FICHA = COLUMNAS_FIJAS + COLUMNAS_VEREDICTO

ORIGEN_DETECCION = "deteccion"
ORIGEN_COLUMNA = "candidata_por_columna"
ORIGEN_SIN_REGLA = "sin_regla"


class FichaAjena(ValueError):
    """La ficha no corresponde a la muestra que su sidecar declara."""


class FichaIncompleta(ValueError):
    """Hay casos sin veredicto."""


class VeredictoDesconocido(ValueError):
    """Hay un veredicto que no esta en el vocabulario cerrado."""


class SinCasosDecidibles(ValueError):
    """Todos los casos de la muestra quedaron indecidibles."""


# ------------------------------------------------------------------ intervalo

Z = {
    0.90: 1.6448536269514722,
    0.95: 1.959963984540054,
    0.99: 2.5758293035489004,
}
"""Cuantiles normales de las tres confianzas admitidas.

Se tabulan en vez de calcularse: una aproximacion racional de la normal inversa
anadiria a la tesis un numero que nadie puede verificar a mano, para resolver un
problema que no tiene -ninguna tesis reporta un intervalo al 93 %-.
"""


def _z(confianza: float) -> float:
    if confianza not in Z:
        raise ValueError(f"confianza {confianza} no admitida; use una de {sorted(Z)}")
    return Z[confianza]


def wilson(exitos: float, n: float, confianza: float = 0.95) -> tuple[float, float]:
    """Intervalo de Wilson para una proporcion.

    Se elige frente al de Wald porque el estimador aqui vive cerca de los
    extremos: si casi toda deteccion invalida resulta ser un acierto mal
    atribuido, Wald devuelve un limite superior mayor que 1 y un intervalo de
    ancho cero cuando la proporcion es exactamente 0 o 1. Wilson no sale de
    [0, 1] y conserva cobertura con muestras de cien casos, que es el tamano
    que una persona puede adjudicar de verdad (Brown, Cai y DasGupta, 2001).

    No lleva correccion por poblacion finita, aunque la muestra sea una fraccion
    apreciable de las detecciones invalidas. La correccion estrecharia el
    intervalo, y se omite para que el reportado sea el conservador.
    """
    if n <= 0:
        raise ValueError("el intervalo de Wilson necesita al menos un caso")
    z = _z(confianza)
    p = exitos / n
    centro = (p + z * z / (2 * n)) / (1 + z * z / n)
    radio = (z / (1 + z * z / n)) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, centro - radio), min(1.0, centro + radio)


# ------------------------------------------------------------------ tamano de muestra

MARGEN_OBJETIVO = 0.04
"""Semiamplitud buscada sobre la precision ajustada, en puntos de proporcion.

El objetivo se declara sobre la cifra que el informe reporta -la precision- y no
sobre la proporcion intermedia que se adjudica, porque es la precision la que el
jurado lee. Cuatro puntos es el ancho con el que la correccion sigue siendo
informativa: con la precision cruda de L1 en 56,4 %, un intervalo de +-4 puntos
distingue una correccion pequena de una que cambia la conclusion.
"""


def tamano_de_muestra(
    n_invalidas: int,
    precision_cruda: float,
    margen: float = MARGEN_OBJETIVO,
    confianza: float = 0.95,
) -> int:
    """Casos a adjudicar para acotar la precision ajustada dentro de `margen`.

    La precision ajustada es afin en la proporcion que se adjudica: vale
    `cruda + (1 - cruda) * theta`, donde `theta` es la fraccion de las invalidas
    que no son error. Un margen de `m` sobre la precision equivale entonces a uno
    de `m / (1 - cruda)` sobre `theta`, y el tamano sale de la formula de la
    proporcion en el peor caso `theta = 0,5`:

        n = 0,25 * (z / (m / (1 - cruda)))^2

    El peor caso se usa a proposito: `theta` es justamente lo que no se sabe antes
    de adjudicar, y suponerlo favorable para abaratar la muestra seria circular.
    El resultado es conservador por dos vias mas: ignora que el muestreo es sin
    reemplazo sobre una poblacion finita, e ignora que la estratificacion reduce
    la varianza frente al muestreo simple que la formula supone.

    Cuando el tamano asi calculado alcanza o supera la poblacion, devuelve la
    poblacion entera: por debajo de ese punto el censo cuesta menos que el
    argumento de por que la muestra basta.
    """
    if n_invalidas <= 0:
        return 0
    if not 0.0 < margen < 1.0:
        raise ValueError(f"margen {margen} fuera de (0, 1)")
    holgura = 1.0 - precision_cruda
    if holgura <= 0:
        # Sin detecciones invalidas no hay nada que corregir; con precision cruda
        # de 1 la poblacion deberia ser cero, y si no lo es el dato es incoherente.
        return n_invalidas
    margen_theta = margen / holgura
    if margen_theta >= 1.0:
        return min(n_invalidas, 1)
    n = math.ceil(0.25 * (_z(confianza) / margen_theta) ** 2)
    return int(min(n, n_invalidas))


# ------------------------------------------------------------------ estratificacion


def estratos_por_fila(ledger: Ledger) -> dict:
    """Estrato de cada fila que el ledger menciona.

    Una fila del bloque de control es `control`; una fila corrompida lleva las
    unidades que la corrompieron, unidas por `+` cuando son varias. El resto de
    las filas del corpus no aparece aqui y cae en `sin_anotacion`.

    Se estratifica por instancia porque el estrato predice el veredicto casi por
    completo: una deteccion sobre una fila que el ledger anota en B6 es candidata
    a acierto mal atribuido, y una sobre una fila que el ledger no menciona no lo
    es. Separarlas evita que la muestra caiga por azar en el estrato equivocado y
    reduce la varianza de la estimacion frente al muestreo simple.
    """
    salida: dict = {}
    for e in ledger.corruptions:
        clave = _key(e.row_id)
        salida.setdefault(clave, set()).add(e.unidad)
    estratos = {fila: "+".join(sorted(us)) for fila, us in salida.items()}
    # Las trampas pisan: una fila del bloque de control no fue corrompida, y si
    # apareciera en ambos lados seria un defecto del plan de inyeccion, no un
    # caso de adjudicacion ambiguo.
    for e in ledger.traps:
        estratos[_key(e.row_id)] = ESTRATO_CONTROL
    return estratos


def colapsar_estratos(tamanos: Mapping, n: int, minimo: int = MINIMO_POR_ESTRATO) -> tuple[dict, dict]:
    """Funde en uno los estratos a los que el reparto no llegaria.

    Devuelve `(tamanos_finales, mapa)`, donde `mapa` lleva **todo** nombre
    original a su nombre final; los estratos que no se tocan se mapean a si
    mismos.

    EL DEFECTO QUE CIERRA. Con reparto proporcional, un estrato cuya cuota es
    menor que uno no recibe ningun caso. El estimador no podia hacer otra cosa
    que renormalizar los pesos sobre los estratos representados, que equivale a
    imputarles el `theta` global **con varianza cero**: la poblacion sin
    representar entra en el punto y no entra en el intervalo. Con un 8,5 % de la
    poblacion bajo esa imputacion, un intervalo nominal del 95 % cubria mucho
    menos, y el estimador no tenia forma de saberlo porque la varianza que le
    faltaba era precisamente la que no se habia medido.

    La correccion va en el diseño y no en el estimador, que es donde se puede
    corregir: si cada estrato del diseño recibe casos, no hay nada que imputar.
    Se paga en ancho del intervalo -los estratos fundidos pierden la reduccion
    de varianza que la estratificacion les daba- y se gana un intervalo que
    cubre lo que dice cubrir. Un intervalo mas estrecho que no cubre no es mas
    informativo: es falso.

    La regla de parada es que **ningun estrato final quede por debajo de
    `minimo`**. Se absorbe el mas pequeño primero, y se sigue absorbiendo
    mientras el monton acumulado tampoco llegue, de modo que el resultado no
    depende de en que orden se recorra el diccionario.
    """
    total = sum(tamanos.values())
    if total <= 0 or n <= 0:
        return dict(tamanos), {h: h for h in tamanos}

    def cuota(poblacion: float) -> float:
        return n * poblacion / total

    restantes = sorted(tamanos, key=lambda h: (tamanos[h], h))
    monton: list = []
    while restantes:
        if monton and cuota(sum(tamanos[h] for h in monton)) < minimo:
            monton.append(restantes.pop(0))
            continue
        if cuota(tamanos[restantes[0]]) < minimo:
            monton.append(restantes.pop(0))
            continue
        break

    if len(monton) < 2:
        # Un solo estrato corto no se funde consigo mismo. O no habia ninguno, o
        # el unico que hay es el unico estrato que existe.
        return dict(tamanos), {h: h for h in tamanos}

    mapa = {h: (ESTRATO_RESTO if h in monton else h) for h in tamanos}
    finales = {h: tamanos[h] for h in restantes}
    finales[ESTRATO_RESTO] = sum(tamanos[h] for h in monton)
    return finales, mapa


def asignar(tamanos: Mapping, n: int) -> dict:
    """Reparte `n` casos entre estratos de forma proporcional y determinista.

    Asignacion proporcional con resto mayor: cada estrato recibe la parte entera
    de su cuota y las unidades que sobran van a los restos mas grandes, con el
    nombre del estrato como desempate para que el reparto no dependa del orden de
    iteracion de un diccionario.

    Proporcional y no con un piso de un caso por estrato: el piso daria voz a los
    estratos diminutos, pero rompe la autoponderacion y obliga a un estimador con
    pesos muy desiguales, que es exactamente lo que infla la varianza que la
    estratificacion venia a reducir. Con reparto proporcional los pesos quedan
    casi iguales y el estimador ponderado se aparta del promedio simple solo por
    el redondeo.
    """
    total = sum(tamanos.values())
    if n > total:
        raise ValueError(f"se piden {n} casos y la poblacion tiene {total}")
    if total == 0 or n == 0:
        return {h: 0 for h in tamanos}
    cuotas = {h: n * tam / total for h, tam in tamanos.items()}
    base = {h: int(math.floor(c)) for h, c in cuotas.items()}
    faltan = n - sum(base.values())
    # Solo los estratos donde todavia cabe una unidad compiten por el resto.
    orden = sorted(tamanos, key=lambda h: (-(cuotas[h] - base[h]), h))
    for h in orden:
        if faltan == 0:
            break
        if base[h] < tamanos[h]:
            base[h] += 1
            faltan -= 1
    return base


# ------------------------------------------------------------------ contexto de la ficha


@dataclass
class ContextoFicha:
    """Lo que la ficha necesita para que cada caso se pueda juzgar sin abrir otra cosa.

    Todo es opcional y lo que falte deja su columna vacia: la ficha se puede
    construir con solo el ledger y las detecciones, pero entonces el adjudicador
    tendra que abrir el corpus, y el proposito de la ficha es que no lo haga.
    """

    corpus: pd.DataFrame | None = None
    """Corpus corrompido, con `row_id` como columna o como indice."""
    reglas: Mapping | None = None
    """Columna -> [(nombre de regla, mensaje)]. De `reglas_por_columna`."""
    reglas_por_deteccion: Mapping | None = None
    """(fila, columna) -> (nombre, mensaje), cuando las detecciones traen la regla."""
    nativas: Mapping | None = None
    """Fila -> instancias que ya violaba en los datos oficiales."""


def reglas_por_columna(reglas: Iterable) -> dict:
    """Indexa por columna las reglas de un YAML de verificaciones de DQX.

    Las detecciones publicadas en `docs/resultados/sesion4/` son pares
    (fila, columna) y no dicen que regla disparo. Con el YAML de la corrida se
    recupera al menos el conjunto de reglas que *pudieron* disparar sobre esa
    columna, que es lo que el adjudicador necesita para saber que se le estaba
    exigiendo al valor. La ficha marca ese origen como `candidata_por_columna`
    para que nadie lea una candidata como la regla que efectivamente fallo.
    """
    salida: dict = {}
    for regla in reglas or ():
        check = regla.get("check") or {}
        argumentos = check.get("arguments") or {}
        columnas = [c for c in _como_lista(argumentos.get("column")) if c]
        columnas += [c for c in _como_lista(argumentos.get("columns")) if c]
        nombre = regla.get("name") or check.get("function") or "?"
        mensaje = _mensaje_de_regla(check)
        for columna in columnas:
            salida.setdefault(str(columna).strip("`"), []).append((str(nombre), mensaje))
    return salida


def _como_lista(valor) -> list:
    if valor is None:
        return []
    if isinstance(valor, (list, tuple)):
        return list(valor)
    return [valor]


def _mensaje_de_regla(check: Mapping) -> str:
    """Resumen legible de una verificacion: la funcion y lo que exige."""
    funcion = check.get("function") or "?"
    argumentos = dict(check.get("arguments") or {})
    for descartable in ("column", "columns"):
        argumentos.pop(descartable, None)
    piezas = []
    for clave, valor in argumentos.items():
        texto = ", ".join(str(v) for v in valor) if isinstance(valor, (list, tuple)) else str(valor)
        if len(texto) > 120:
            texto = texto[:117] + "..."
        piezas.append(f"{clave}={texto}")
    return f"{funcion}({'; '.join(piezas)})" if piezas else str(funcion)


def reglas_de_detecciones(frame: pd.DataFrame) -> dict:
    """Regla y mensaje por deteccion, cuando el CSV de la herramienta los trae."""
    if not {"regla", "row_id", "column"} <= set(frame.columns):
        return {}
    salida = {}
    for fila in frame.to_dict(orient="records"):
        clave = (_key(fila["row_id"]), str(fila["column"]))
        salida[clave] = (str(fila.get("regla") or ""), str(fila.get("mensaje") or ""))
    return salida


def nativas_por_fila(frame: pd.DataFrame) -> dict:
    """Fila -> instancias que ya violaba, desde el censo de nativas."""
    if "row_id" not in frame.columns:
        return {}
    salida: dict = {}
    columna = "instance" if "instance" in frame.columns else None
    for fila in frame.to_dict(orient="records"):
        clave = _key(fila["row_id"])
        salida.setdefault(clave, set()).add(str(fila[columna]) if columna else "si")
    return {fila: "+".join(sorted(v)) for fila, v in salida.items()}


# ------------------------------------------------------------------ la ficha


@dataclass
class Ficha:
    """Muestra de detecciones invalidas lista para adjudicar, con su procedencia."""

    frame: pd.DataFrame
    metadata: dict = field(default_factory=dict)

    def checksum(self) -> str:
        """Firma de las columnas fijas. Las dos del adjudicador quedan fuera."""
        return _firmar(self.frame, list(COLUMNAS_FIJAS))

    @property
    def casos(self) -> list:
        return sorted(self.frame["id_caso"].astype(str))

    def muestra_checksum(self) -> str:
        """Firma del conjunto de casos: cambia si se anade o se quita una fila."""
        return hashlib.sha256("\n".join(self.casos).encode()).hexdigest()

    def save(self, path: str | Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.frame[list(COLUMNAS_FICHA)].to_csv(path, index=False)
        sidecar = path.with_suffix(path.suffix + ".meta.json")
        sidecar.write_text(
            json.dumps(
                {
                    "esquema_ficha": ESQUEMA_FICHA,
                    "checksum_sha256": self.checksum(),
                    "muestra_sha256": self.muestra_checksum(),
                    "vocabulario": sorted(VEREDICTOS),
                    **self.metadata,
                },
                indent=2,
                ensure_ascii=False,
                default=str,
            ),
            encoding="utf-8",
        )
        return path

    @classmethod
    def load(cls, path: str | Path) -> Ficha:
        """Lee una ficha y verifica que sus columnas fijas no hayan cambiado."""
        frame = pd.read_csv(path, dtype=str, keep_default_na=False)
        faltan = [c for c in COLUMNAS_FICHA if c not in frame.columns]
        if faltan:
            raise FichaAjena(f"la ficha {path} no trae las columnas {faltan}; no es una ficha de dcgov")
        meta_path = Path(str(path) + ".meta.json")
        if not meta_path.exists():
            raise FichaAjena(
                f"falta {meta_path.name}, que declara la muestra y el tamano de la poblacion. "
                "Sin el no se puede saber de que corrida sale la ficha ni calcular la precision; "
                "vuelva a generarla con 'dcgov muestrear-invalidas'."
            )
        metadata = json.loads(meta_path.read_text(encoding="utf-8"))
        ficha = cls(frame, metadata)
        # Primero la composicion de la muestra y luego el contenido: borrar las
        # filas que no se supieron juzgar es el accidente probable, y rompe las
        # dos firmas a la vez. Comprobada en este orden, el mensaje nombra el
        # accidente en vez de hablar de una firma que no cuadra.
        esperada_muestra = metadata.get("muestra_sha256")
        if esperada_muestra and esperada_muestra != ficha.muestra_checksum():
            raise FichaAjena(
                f"{Path(path).name} no contiene los mismos casos que la muestra que declara: "
                f"se anadieron o se quitaron filas ({len(frame)} donde habia "
                f"{metadata.get('n_muestra', '?')}). La precision ajustada se calcula sobre la "
                f"muestra completa o no se calcula; un caso que no se pudo juzgar va con "
                f"veredicto '{INDECIDIBLE}', no borrado."
            )
        esperado = metadata.get("checksum_sha256")
        if esperado and esperado != ficha.checksum():
            raise FichaAjena(
                f"las columnas fijas de {Path(path).name} fueron modificadas: la firma "
                f"esperada era {esperado} y es {ficha.checksum()}. Solo 'veredicto' y "
                "'nota' se pueden escribir; recupere la ficha original y traslade ahi "
                "los veredictos."
            )
        return ficha

    def veredictos(self) -> pd.Series:
        """Los veredictos validados. Falla diciendo que falta y donde."""
        serie = self.frame["veredicto"].fillna("").astype(str).str.strip().str.lower()
        vacios = self.frame.loc[serie == "", "id_caso"].astype(str).tolist()
        if vacios:
            raise FichaIncompleta(
                f"{len(vacios)} de {len(serie)} casos siguen sin veredicto: "
                f"{', '.join(vacios[:5])}{' ...' if len(vacios) > 5 else ''}. "
                f"Escriba uno de {sorted(VEREDICTOS)} en la columna 'veredicto' de cada fila; "
                f"si un caso no se puede juzgar, el veredicto es '{INDECIDIBLE}'."
            )
        desconocidos = sorted(set(serie) - set(VEREDICTOS))
        if desconocidos:
            raise VeredictoDesconocido(
                f"veredictos fuera del vocabulario: {desconocidos}. "
                f"El vocabulario es cerrado y tiene cuatro entradas: {sorted(VEREDICTOS)}. "
                "Lo que no encaje en ninguna va con nota y veredicto "
                f"'{INDECIDIBLE}', no con una categoria nueva."
            )
        return serie


def muestrear(
    clasificacion: Clasificacion,
    ledger: Ledger,
    tool: str,
    contexto: ContextoFicha | None = None,
    n: int | None = None,
    margen: float = MARGEN_OBJETIVO,
    confianza: float = 0.95,
    etiqueta: str | None = None,
    global_seed: int = GLOBAL_SEED,
) -> Ficha:
    """Muestra estratificada y reproducible de las detecciones invalidas.

    La semilla se deriva de `dcgov.seeds` con una etiqueta que incluye el nombre
    de la linea base, de modo que cada linea se muestrea con su propio generador
    y anadir una no cambia la muestra de las demas. Con la misma clasificacion y
    la misma etiqueta, la muestra es identica hasta el ultimo caso.
    """
    contexto = contexto or ContextoFicha()
    etiqueta = etiqueta or f"adjudicacion:{tool}"
    invalidas = sorted((str(f), str(c)) for f, c in clasificacion.invalidas)
    n_detecciones = len(clasificacion.detecciones)
    n_validas = len(clasificacion.validas)
    precision_cruda = n_validas / n_detecciones if n_detecciones else 0.0

    if n is None:
        n = tamano_de_muestra(len(invalidas), precision_cruda, margen=margen, confianza=confianza)
    n = int(min(n, len(invalidas)))

    declarados = estratos_por_fila(ledger)
    por_declarado: dict = {}
    for celda in invalidas:
        por_declarado.setdefault(declarados.get(celda[0], ESTRATO_SIN_ANOTACION), []).append(celda)
    tamanos_declarados = {h: len(v) for h, v in por_declarado.items()}

    # El colapso va **antes** del reparto, no despues de medir: un estrato que no
    # recibe casos obliga al estimador a imputarle el theta global con varianza
    # cero, y eso no se puede arreglar aguas abajo.
    tamanos, mapa = colapsar_estratos(tamanos_declarados, n)
    por_estrato: dict = {}
    for declarado, celdas in por_declarado.items():
        por_estrato.setdefault(mapa[declarado], []).extend(celdas)
    for celdas in por_estrato.values():
        celdas.sort()
    asignacion = asignar(tamanos, n)

    generador = rng(etiqueta, global_seed=global_seed)
    elegidas: list = []
    for h in sorted(por_estrato):  # orden fijo: la muestra no depende del dict
        poblacion = por_estrato[h]
        cuantos = asignacion[h]
        if cuantos == 0:
            continue
        indices = generador.choice(len(poblacion), size=cuantos, replace=False)
        elegidas.extend(poblacion[int(i)] for i in sorted(indices))

    frame = _construir_frame(elegidas, tool, declarados, mapa, ledger, contexto)
    metadata = {
        "linea": tool,
        "etiqueta_semilla": etiqueta,
        "global_seed": global_seed,
        "semilla_derivada": derive_seed(etiqueta, global_seed),
        "confianza": confianza,
        "margen_objetivo": margen,
        "n_detecciones": n_detecciones,
        "n_validas": n_validas,
        "n_invalidas": len(invalidas),
        "n_muestra": len(frame),
        "precision_cruda": precision_cruda,
        "poblacion_por_estrato": dict(sorted(tamanos.items())),
        # Los declarados viajan al lado para que se pueda ver que se fundio con
        # que. El colapso es una decision del diseño y tiene que quedar a la
        # vista en el sidecar, no deducirse de que un nombre no aparece.
        "poblacion_por_estrato_declarado": dict(sorted(tamanos_declarados.items())),
        "colapso_de_estratos": {h: d for h, d in sorted(mapa.items()) if h != d},
        "minimo_por_estrato": MINIMO_POR_ESTRATO,
        "muestra_por_estrato": {h: k for h, k in sorted(asignacion.items()) if k},
        "ledger_checksum": ledger.checksum(),
        "n_excluidas": len(clasificacion.excluidas),
    }
    return Ficha(frame, metadata)


def _construir_frame(
    celdas: Iterable,
    tool: str,
    declarados: Mapping,
    mapa: Mapping,
    ledger: Ledger,
    contexto: ContextoFicha,
) -> pd.DataFrame:
    """La ficha lleva los dos estratos: el del diseño y el que el ledger declara.

    `estrato` es el del diseño, el que el estimador pondera. `estrato_declarado`
    es la instancia que el ledger anota, que es lo que el adjudicador necesita
    para juzgar el caso y lo que se perderia al fundir estratos. Guardar solo el
    primero haria que el colapso borrara informacion del ledger; guardar solo el
    segundo dejaria la ficha sin la variable con la que se estima.
    """
    anotaciones = _anotaciones_por_fila(ledger)
    control = {_key(e.row_id) for e in ledger.traps}
    corpus = _corpus_por_fila(contexto.corpus)
    filas = []
    for fila_id, columna in celdas:
        datos = corpus.get(fila_id, {})
        regla, mensaje, origen = _regla_del_caso(fila_id, columna, contexto)
        filas.append(
            {
                "id_caso": _id_caso(tool, fila_id, columna),
                "linea": tool,
                "row_id": fila_id,
                "columna": columna,
                "estrato": mapa.get(_declarado(fila_id, declarados), _declarado(fila_id, declarados)),
                "estrato_declarado": _declarado(fila_id, declarados),
                "regla": regla,
                "regla_origen": origen,
                "mensaje": mensaje,
                # Celda ausente y celda nula son hechos distintos: sin corpus la
                # columna queda vacia, y un nulo inyectado se ve como tal.
                "valor": _texto(datos[columna]) if columna in datos else "",
                "ledger_fila": anotaciones.get(fila_id, "(sin anotacion)"),
                "en_control": "si" if fila_id in control else "no",
                "nativa": (contexto.nativas or {}).get(fila_id, "no"),
                "fila_json": _fila_json(datos),
                "veredicto": "",
                "nota": "",
            }
        )
    frame = pd.DataFrame(filas, columns=list(COLUMNAS_FICHA))
    repetidos = frame["id_caso"].duplicated()
    if repetidos.any():
        raise ValueError(
            f"colision de identificadores de caso en {frame.loc[repetidos, 'id_caso'].tolist()}; "
            "la ficha no puede llevar dos filas con el mismo id"
        )
    return frame


def _declarado(fila_id: str, declarados: Mapping) -> str:
    return declarados.get(fila_id, ESTRATO_SIN_ANOTACION)


def _id_caso(tool: str, fila: str, columna: str) -> str:
    """Identificador estable del caso, no su posicion en la ficha.

    Derivado del contenido con BLAKE2b y no de un contador: si la ficha se
    reordena -y una hoja de calculo reordena- los veredictos siguen pegados a su
    caso. Por la misma razon no usa hash(), que cambia entre procesos.
    """
    payload = f"{tool}|{fila}|{columna}".encode()
    return hashlib.blake2b(payload, digest_size=5).hexdigest()


def _anotaciones_por_fila(ledger: Ledger) -> dict:
    """Lo que el ledger dice de cada fila, en una linea legible."""
    partes: dict = {}
    for e in ledger.entries:
        clave = _key(e.row_id)
        marca = "TRAMPA" if e.is_trap else e.unidad
        cambio = f"{e.column}: {e.original_value!r} -> {e.injected_value!r}" if not e.is_trap else e.column
        partes.setdefault(clave, []).append(f"{marca} [{cambio}]")
    return {fila: "; ".join(sorted(v)) for fila, v in partes.items()}


def _corpus_por_fila(corpus: pd.DataFrame | None) -> dict:
    if corpus is None or corpus.empty:
        return {}
    claves = corpus["row_id"] if "row_id" in corpus.columns else corpus.index
    registros = corpus.to_dict(orient="records")
    return {_key(k): r for k, r in zip(claves, registros)}


def _regla_del_caso(fila: str, columna: str, contexto: ContextoFicha) -> tuple:
    directa = (contexto.reglas_por_deteccion or {}).get((fila, columna))
    if directa and directa[0]:
        return directa[0], directa[1], ORIGEN_DETECCION
    candidatas = (contexto.reglas or {}).get(columna) or []
    if candidatas:
        return (
            " | ".join(nombre for nombre, _ in candidatas),
            " | ".join(mensaje for _, mensaje in candidatas),
            ORIGEN_COLUMNA,
        )
    return "", "", ORIGEN_SIN_REGLA


def _texto(valor) -> str:
    if valor is None or (isinstance(valor, float) and pd.isna(valor)):
        return "(nulo)"
    return str(valor)


def _fila_json(datos: Mapping) -> str:
    """La fila completa, sin las celdas vacias.

    Las instancias de contradiccion entre campos no se pueden juzgar mirando la
    celda marcada: hace falta ver las otras columnas de la fila. Se omiten las
    vacias porque los registros de EEVV traen decenas de campos sin informacion y
    el adjudicador tendria que leerlas todas para encontrar las tres que importan.
    """
    if not datos:
        return ""
    limpio = {
        k: str(v)
        for k, v in datos.items()
        if v is not None and not (isinstance(v, float) and pd.isna(v)) and str(v) != ""
    }
    return json.dumps(limpio, ensure_ascii=False, sort_keys=True, default=str)


def _firmar(frame: pd.DataFrame, columnas: list) -> str:
    faltan = [c for c in columnas if c not in frame.columns]
    if faltan:
        raise FichaAjena(f"no se puede firmar: faltan las columnas {faltan}")
    recorte = frame[columnas].astype(str)
    recorte = recorte.replace({"nan": "", "None": "", "<NA>": "", "NaT": ""})
    payload = recorte.sort_values(columnas).to_csv(index=False).encode()
    return hashlib.sha256(payload).hexdigest()


# ------------------------------------------------------------------ el calculo


@dataclass
class PrecisionAjustada:
    """Precision corregida por adjudicacion, con la cruda al lado para comparar."""

    tool: str
    n_detecciones: int
    n_validas: int
    n_invalidas: int
    n_muestra: int
    n_decidibles: int
    n_invalidas_representadas: int
    """Invalidas que viven en estratos con al menos un caso adjudicado. Por debajo
    de `n_invalidas`, el resto hereda el `theta` global por imputacion."""
    conteo: dict
    theta: float
    """Fraccion estimada de las detecciones invalidas que no son error."""
    n_efectivo: float
    precision_cruda: float
    precision_ajustada: float
    ic: tuple
    confianza: float
    cota_inferior: float
    """Precision si todos los casos indecidibles fueran falsos positivos."""
    cota_superior: float
    """Precision si ninguno lo fuera."""
    por_estrato: pd.DataFrame

    @property
    def fraccion_indecidible(self) -> float:
        return self.conteo.get(INDECIDIBLE, 0) / self.n_muestra if self.n_muestra else 0.0

    def summary(self) -> str:
        texto = (
            f"{self.tool}: precision cruda {self.precision_cruda:.1%}, "
            f"ajustada {self.precision_ajustada:.1%} "
            f"(IC {self.confianza:.0%}: {self.ic[0]:.1%}-{self.ic[1]:.1%}); "
            f"{self.n_muestra} de {self.n_invalidas} invalidas adjudicadas"
        )
        if self.conteo.get(INDECIDIBLE):
            texto += (
                f"; {self.conteo[INDECIDIBLE]} indecidibles, "
                f"cotas {self.cota_inferior:.1%}-{self.cota_superior:.1%}"
            )
        if self.n_invalidas_representadas < self.n_invalidas:
            texto += (
                f"; {self.n_invalidas - self.n_invalidas_representadas} invalidas "
                "viven en estratos sin ningun caso sorteado y heredan el theta global"
            )
        if self.fraccion_indecidible > UMBRAL_INDECIDIBLES:
            texto += (
                f"\nADVERTENCIA: {self.fraccion_indecidible:.0%} de la muestra quedo indecidible, "
                f"por encima del {UMBRAL_INDECIDIBLES:.0%} declarado. Reporte las cotas, no el punto."
            )
        return texto


def precision_ajustada(ficha: Ficha, confianza: float | None = None) -> PrecisionAjustada:
    """Lee los veredictos de una ficha y devuelve la precision corregida.

    El estimador es el de muestreo estratificado: `theta` es el promedio de las
    proporciones de cada estrato, ponderado por el tamano del estrato en la
    poblacion de detecciones invalidas. Se usa el ponderado y no la proporcion
    simple porque el reparto proporcional solo es exacto salvo redondeo, y un
    estrato pequeno que recibio una unidad de resto pesaria de mas en el promedio
    simple.

    El intervalo es el de Wilson sobre un tamano efectivo: se estima la varianza
    del estimador estratificado -con correccion por poblacion finita en cada
    estrato- y se convierte en el tamano de muestra que produciria esa varianza
    bajo muestreo simple. Asi el intervalo hereda el buen comportamiento de
    Wilson en los extremos sin ignorar el diseno (Kish, 1965; Dean y Pagano, 2015).

    Los casos indecidibles salen del estimador puntual -no se inventa un
    veredicto para ellos- y vuelven como cotas: la inferior supone que todos eran
    falsos positivos y la superior que ninguno lo era. Si la fraccion indecidible
    pasa de `UMBRAL_INDECIDIBLES`, las cotas y no el punto son el resultado.
    """
    confianza = confianza if confianza is not None else float(ficha.metadata.get("confianza", 0.95))
    serie = ficha.veredictos()
    conteo = {v: int((serie == v).sum()) for v in sorted(VEREDICTOS)}

    n_detecciones = int(ficha.metadata["n_detecciones"])
    n_validas = int(ficha.metadata["n_validas"])
    n_invalidas = int(ficha.metadata["n_invalidas"])
    poblacion = {h: int(k) for h, k in (ficha.metadata.get("poblacion_por_estrato") or {}).items()}
    if not poblacion:
        raise FichaAjena(
            "el sidecar no declara 'poblacion_por_estrato'; sin los tamanos de los "
            "estratos el estimador estratificado no se puede calcular"
        )

    rescatados = serie.isin(NO_SON_ERROR)
    decidibles = serie != INDECIDIBLE
    n_decidibles = int(decidibles.sum())
    if n_decidibles == 0:
        raise SinCasosDecidibles(
            f"los {len(serie)} casos de la muestra quedaron '{INDECIDIBLE}': no hay nada que "
            "estimar. Amplie la ficha con el corpus y las reglas de la corrida "
            "('--corpus' y '--reglas') y vuelva a adjudicar."
        )

    estratos = ficha.frame["estrato"].astype(str)
    por_estrato = _tabla_estratos(estratos, rescatados, decidibles, poblacion)
    theta, varianza = _estimar(por_estrato)
    n_efectivo = _tamano_efectivo(theta, varianza, n_decidibles)
    theta_lo, theta_hi = wilson(theta * n_efectivo, n_efectivo, confianza)

    # Las cotas de lo indecidible se calculan con el mismo estimador ponderado,
    # cambiando solo el veredicto que se les imputa. Calcularlas como proporcion
    # simple las dejaria fuera del intervalo que acotan.
    todos = pd.Series(True, index=serie.index)
    theta_min, _ = _estimar(_tabla_estratos(estratos, rescatados, todos, poblacion))
    theta_max, _ = _estimar(_tabla_estratos(estratos, rescatados | ~decidibles, todos, poblacion))

    def a_precision(t: float) -> float:
        return (n_validas + n_invalidas * t) / n_detecciones if n_detecciones else 0.0

    n_muestra = len(serie)
    return PrecisionAjustada(
        tool=str(ficha.metadata.get("linea", "?")),
        n_detecciones=n_detecciones,
        n_validas=n_validas,
        n_invalidas=n_invalidas,
        n_muestra=n_muestra,
        n_decidibles=n_decidibles,
        n_invalidas_representadas=int(por_estrato.loc[por_estrato["n_h"] > 0, "N_h"].sum()),
        conteo=conteo,
        theta=theta,
        n_efectivo=n_efectivo,
        precision_cruda=n_validas / n_detecciones if n_detecciones else 0.0,
        precision_ajustada=a_precision(theta),
        ic=(a_precision(theta_lo), a_precision(theta_hi)),
        confianza=confianza,
        cota_inferior=a_precision(theta_min),
        cota_superior=a_precision(theta_max),
        por_estrato=por_estrato,
    )


def _tabla_estratos(
    estratos: pd.Series,
    exitos: pd.Series,
    incluidos: pd.Series,
    poblacion: Mapping,
) -> pd.DataFrame:
    """Un renglon por estrato con lo que el estimador necesita.

    `incluidos` decide que casos entran en el denominador de cada estrato: con los
    decidibles se obtiene el estimador puntual, y con todos, imputando un
    veredicto a los indecidibles, cada una de las dos cotas.
    """
    filas = []
    # Se recorren los estratos de la muestra **y** los que el sidecar declara. Un
    # estrato declarado del que no salio ningun caso sale aqui con `n_h = 0`, que
    # es como se ve que su poblacion quedo bajo imputacion. Recorriendo solo los
    # de la muestra desaparecia del cuadro: no quedaba fila que mirar, y la unica
    # señal era que dos totales no cuadraban.
    for h in sorted(set(estratos) | set(poblacion)):
        en_h = estratos == h
        n_h = int((en_h & incluidos).sum())
        exitos_h = int((en_h & incluidos & exitos).sum())
        filas.append(
            {
                "estrato": h,
                "N_h": poblacion.get(h, 0),
                "n_h": n_h,
                "n_excluidos": int((en_h & ~incluidos).sum()),
                "rescatados": exitos_h,
                "theta_h": exitos_h / n_h if n_h else float("nan"),
            }
        )
    return pd.DataFrame(filas)


def _estimar(por_estrato: pd.DataFrame) -> tuple:
    """Estimador estratificado de `theta` y su varianza.

    Los pesos se normalizan sobre los estratos que la muestra representa, no
    sobre la poblacion entera. Con reparto proporcional, los estratos que quedan
    sin ningun caso son los mas pequenos, y normalizar asi equivale a imputarles
    el `theta` global: es lo unico que se puede hacer sin adjudicar en ellos, y
    `PrecisionAjustada.n_invalidas_representadas` deja ver cuanta poblacion
    quedo bajo esa imputacion en vez de esconderlo.

    Los estratos con un solo caso decidible no admiten varianza propia y se
    colapsan en uno solo para estimarla: es la practica habitual, y la
    alternativa -darles varianza cero- subestimaria el intervalo precisamente
    donde hay menos informacion.
    """
    utiles = por_estrato[por_estrato["n_h"] > 0]
    total = float(utiles["N_h"].sum())
    if total <= 0:
        raise FichaAjena("los estratos de la ficha no suman poblacion; el sidecar es incoherente")

    theta = float((utiles["N_h"] / total * utiles["theta_h"]).sum())

    grandes = utiles[utiles["n_h"] >= 2]
    varianza = 0.0
    for _, fila in grandes.iterrows():
        peso = fila["N_h"] / total
        fpc = max(0.0, 1.0 - fila["n_h"] / fila["N_h"]) if fila["N_h"] else 0.0
        s2 = fila["theta_h"] * (1 - fila["theta_h"]) / (fila["n_h"] - 1)
        varianza += peso**2 * fpc * s2

    pequenos = utiles[utiles["n_h"] < 2]
    if len(pequenos) >= 2:
        n_p = float(pequenos["n_h"].sum())
        n_grande = float(pequenos["N_h"].sum())
        theta_p = float(pequenos["rescatados"].sum()) / n_p
        peso = n_grande / total
        fpc = max(0.0, 1.0 - n_p / n_grande) if n_grande else 0.0
        varianza += peso**2 * fpc * theta_p * (1 - theta_p) / (n_p - 1)
    return theta, varianza


def _tamano_efectivo(theta: float, varianza: float, n_decidibles: int) -> float:
    """Tamano de muestra simple que daria la varianza del diseno estratificado.

    Se acota por arriba al numero de casos realmente adjudicados: la
    estratificacion reduce la varianza, y de ahi saldria un tamano efectivo
    mayor que la muestra, lo que estrecharia el intervalo por debajo de lo que
    la evidencia sostiene.
    """
    if varianza <= 0 or theta <= 0 or theta >= 1:
        return float(n_decidibles)
    return float(min(n_decidibles, max(1.0, theta * (1 - theta) / varianza)))


def tabla_ajustada(resultados: Iterable) -> pd.DataFrame:
    """Cruda y ajustada lado a lado. Es la tabla que responde al criterio 5."""
    return pd.DataFrame(
        [
            {
                "Herramienta": r.tool,
                # Encabezados sin tildes, como los de `comparison_table`: las dos
                # tablas van juntas en el capitulo de resultados.
                "Precision cruda": round(r.precision_cruda, 4),
                "Precision ajustada": round(r.precision_ajustada, 4),
                f"IC {r.confianza:.0%}": f"{r.ic[0]:.3f}-{r.ic[1]:.3f}",
                "Invalidas": r.n_invalidas,
                "Adjudicadas": r.n_muestra,
                "Indecidibles": r.conteo.get(INDECIDIBLE, 0),
                "Cotas": f"{r.cota_inferior:.3f}-{r.cota_superior:.3f}",
            }
            for r in resultados
        ]
    )
