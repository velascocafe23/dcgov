"""Aridad de la regla que cubrio una instancia: cuantas columnas mira, de verdad.

LO QUE ESTE MODULO CIERRA. La afirmacion central del trabajo es que un mecanismo
que induce reglas de la distribucion observada no alcanza los fallos que
relacionan dos o mas campos. Hasta aqui el experimento la sostenia con
**cobertura de la instancia**: una instancia se da por cubierta si la herramienta
marco las filas corrompidas por alguna de las columnas que la instancia declara
(`metrics.clasificar`). Ese criterio no distingue dos cosas que no son la misma:

- la herramienta expreso la relacion -una regla que mira `tipo_parto`,
  `aten_par` y `sit_parto` a la vez-;
- la herramienta vio la fila -una regla de una sola columna que acerto porque la
  corrupcion, al contradecir otro campo, dejo tambien un valor raro en el suyo-.

El revisor externo lo puso en una pregunta que el repositorio no podia responder:
que proporcion de las instancias que una linea cubre las cubrio con una regla que
mira mas de una columna. Este modulo la responde midiendo la **aridad de la
regla**, no la de la instancia, y cruzando las dos.

COTA SUPERIOR, NO ATRIBUCION. Las detecciones publicadas en
`docs/resultados/sesion4/` son pares (fila, columna) y no dicen que regla
disparo. Lo que se puede medir, entonces, no es la aridad de la regla que
disparo, sino la maxima de las que **pudieron** disparar sobre esas columnas. La
medida es generosa con la herramienta a proposito: si incluso asi la aridad sale
1, la afirmacion del trabajo se sostiene con mas razon que si se hubiera medido
la regla exacta. Lo que no se puede hacer con esta medida es lo contrario -leer
una aridad alta como prueba de que la herramienta expreso la relacion-, y por eso
la tabla nombra la procedencia de las columnas en cada renglon.

TRES COSAS QUE NO SE CONFUNDEN. La aridad sola no basta, porque una regla puede
nombrar las treinta y nueve variables del fichero sin relacionar ninguna:
`has_valid_schema` -la linea
base L3- comprueba cada columna contra su tipo declarado, una por una. Contarla
como una regla de treinta y nueve campos la convertiria en la linea mas multicampo del
experimento, que es justo lo contrario de lo que hace. De ahi que cada regla
salga con un `alcance` de tres valores -`una_columna`, `entre_columnas`,
`por_columna`- y la pregunta del revisor se responda con `entre_columnas`.

Y LO QUE NO SE PUDO LEER NO ES UNA COLUMNA. Una regla cuya expresion no se puede
analizar sale con aridad **desconocida**, nunca con aridad 1. Confundir «no pude
leerla» con «mira una columna» es el defecto que la auditoria del bloque de
control corrigio en otro sitio del proyecto: una cosa es «lo mire y esta bien» y
otra «no lo encontre». Aqui tiene la misma consecuencia -una regla ilegible
contada como univariada inflaria la evidencia a favor de la tesis- y se cierra
igual: `motivo` dice por que no se pudo, y una instancia cuyas candidatas tienen
aridad desconocida no se cuenta ni a favor ni en contra.

Las columnas de una expresion SQL se resuelven contra las columnas reales de la
tabla -el esquema declarado del DDI, `fuentes.esquema_declarado`- y no con una
expresion regular que adivine identificadores: sin el esquema no hay forma de
saber si `mes` en `TRY_CAST(mes AS INT) > 12` es una columna, una funcion o parte
de un literal, y adivinarlo produciria una aridad que nadie puede verificar.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import yaml

# La resolucion de columnas de una expresion ya existe en la superficie de
# autoria, donde el filtro de forma la usa para rechazar una propuesta que usa
# columnas que no declaro. Es la misma pregunta y se responde en un solo sitio:
# si las dos divergieran, el censo y esta medida hablarian de reglas distintas.
from ..autoria.propuesta import _columnas_usadas as columnas_en_expresion
from ..injection.ledger import ROW_LEVEL
from .adjudicacion import _como_lista, reglas_por_columna
from .metrics import Clasificacion, clasificar

# ------------------------------------------------------------------ alcance

UNA_COLUMNA = "una_columna"
ENTRE_COLUMNAS = "entre_columnas"
POR_COLUMNA = "por_columna"
"""La regla nombra varias columnas pero las juzga una por una: no relaciona
nada. Es el caso de las verificaciones de esquema, que comparan cada columna
contra su tipo declarado."""
DESCONOCIDO = "desconocido"
"""No se pudo leer la regla. No equivale a `una_columna` y no se suma a ninguno
de los dos lados de la pregunta."""

ALCANCES = (UNA_COLUMNA, ENTRE_COLUMNAS, POR_COLUMNA, DESCONOCIDO)

# ------------------------------------------------------------------ origen de las columnas

ORIGEN_ARGUMENTO = "argumento"
ORIGEN_EXPRESION = "expresion_sql"
ORIGEN_ESQUEMA = "esquema_esperado"
ORIGEN_FILTRO = "filtro"
ORIGEN_INDETERMINADO = "indeterminado"

PROCEDENCIA_DECLARADA = "declarada"
"""Las columnas candidatas son las que la instancia declara en la taxonomia. Es
la cota superior reproducible desde los artefactos versionados: no hace falta el
ledger de la corrida, que no se versiona."""
PROCEDENCIA_OBSERVADA = "observada"
"""Las columnas candidatas son las que la linea marco de verdad en las filas de
esa instancia. Mas estrecha que la declarada, pero exige el ledger."""

# ------------------------------------------------------------------ argumentos de DQX

ARGUMENTOS_DE_COLUMNA = (
    "column",
    "columns",
    "column1",
    "column2",
    "time_column",
    "country_column",
    "condition_column",
    "merge_columns",
)
"""Argumentos con los que una verificacion de DQX 0.16 nombra columnas de la
tabla que juzga.

No basta con `column` y `columns`, que son los dos que la ficha de adjudicacion
mira: `is_older_than_col2_for_n_days` recibe `column1` y `column2`, y
`is_valid_subdivision_code` recibe `column` y `country_column`. Las dos son
reglas de dos campos cuya aridad se leeria como 1 si solo se miraran los dos
nombres habituales, y las dos son exactamente el caso que este modulo mide."""

ARGUMENTOS_DE_OTRA_TABLA = ("ref_columns", "exclude_columns", "ref_df_name", "ref_table")
"""Argumentos que no suman a la aridad sobre esta tabla.

`ref_columns` de `foreign_key` nombra columnas de la tabla de referencia, no de
la juzgada; `exclude_columns` nombra lo que la regla deja fuera. Contarlos
inflaria la aridad con columnas que la regla no mira en esta fila."""

ARGUMENTOS_DE_EXPRESION = ("expression",)
ARGUMENTOS_DE_ESQUEMA = ("expected_schema",)

ARGUMENTOS_DE_LIMITE = ("limit", "min_limit", "max_limit")
"""Argumentos que admiten tanto un literal como una columna.

`is_in_range(column=mes, min_limit=1, max_limit=12)` mira una columna;
`is_not_greater_than(column=apgar1, limit=apgar2)` mira dos, con la misma
funcion y el mismo numero de argumentos. La diferencia solo se ve comparando el
valor contra el esquema de la tabla, y sin esquema no se ve: entonces la aridad
queda desconocida en vez de 1."""


class ColumnaNoResuelta(ValueError):
    """`reglas_por_columna` indexo una columna que la resolucion de aridad no ve.

    Es imposible por construccion -esta resolucion lee los mismos argumentos y
    algunos mas- y por eso se comprueba: si alguna vez ocurre, las dos mitades
    del proyecto estarian hablando de reglas distintas y la aridad medida no
    corresponderia a las reglas que la ficha de adjudicacion presenta."""


# ------------------------------------------------------------------ aridad de una regla


@dataclass(frozen=True)
class AridadDeRegla:
    """Cuantas columnas referencia una verificacion, y como se supo."""

    nombre: str
    funcion: str
    columnas: tuple[str, ...]
    aridad: int | None
    """`None` cuando la regla no se pudo leer entera. Nunca 1 por defecto."""
    alcance: str
    origen: str
    motivo: str = ""
    """Por que la aridad quedo desconocida, **o que hay que saber de lo que si se leyo**.

    Las dos cosas, y por eso no esta vacio cuando se pudo medir: la fila de L3
    trae aridad 39 y el motivo de que su esquema nombre `row_id`, que la tabla
    no declara. Un motivo sin aridad significa «no pude leerlo»; un motivo con
    aridad significa «lo lei, y esto conviene saberlo»."""

    @property
    def multicampo(self) -> bool | None:
        """Si la regla relaciona mas de una columna. `None` si no se sabe."""
        if self.alcance == DESCONOCIDO:
            return None
        return self.alcance == ENTRE_COLUMNAS


def _normalizar_columna(valor: object) -> str:
    return str(valor).strip().strip("`")


def _es_numero(texto: str) -> bool:
    try:
        float(texto)
    except (TypeError, ValueError):
        return False
    return True


def _columnas_de_ddl(ddl: str) -> set[str] | None:
    """Nombres de columna de un esquema declarado como DDL de Spark.

    `None` si el texto no se puede leer. El corte por comas respeta la
    profundidad de `<`, `(` y `[`, porque un `STRUCT<a: INT, b: INT>` lleva comas
    que no separan columnas; si los delimitadores no cierran, o un fragmento no
    tiene la forma `nombre TIPO`, el resultado es desconocido y no una cuenta
    aproximada.
    """
    partes: list[str] = []
    actual: list[str] = []
    profundidad = 0
    for caracter in ddl:
        if caracter in "<([":
            profundidad += 1
        elif caracter in ">)]":
            profundidad -= 1
            if profundidad < 0:
                return None
        if caracter == "," and profundidad == 0:
            partes.append("".join(actual))
            actual = []
        else:
            actual.append(caracter)
    partes.append("".join(actual))
    if profundidad != 0:
        return None

    nombres = set()
    for parte in partes:
        piezas = parte.split()
        if len(piezas) < 2:
            return None
        nombre = _normalizar_columna(piezas[0])
        if not nombre or not nombre.replace("_", "").isalnum():
            return None
        nombres.add(nombre)
    return nombres or None


def aridad_de_regla(regla: Mapping, columnas_tabla: Iterable[str] = ()) -> AridadDeRegla:
    """Cuantas columnas de la tabla referencia una verificacion de DQX.

    `columnas_tabla` son las columnas reales -el esquema declarado del DDI-. Sin
    ellas, una regla que decide con una expresion SQL o con un limite que podria
    ser una columna sale con aridad desconocida: los identificadores de una
    expresion no se pueden separar de las funciones y los literales sin saber
    como se llaman las columnas, y una aridad adivinada no es una medicion.

    Todo argumento que la resolucion no reconoce se contrasta contra el esquema:
    si su valor nombra una columna de la tabla, la regla puede estar mirando una
    columna por una via que este modulo no entiende, y entonces la aridad queda
    desconocida con el argumento nombrado en `motivo`. Es una alarma conservadora
    y se prefiere a seguir contando: la alternativa silenciosa es devolver una
    aridad menor que la real, que es la que favorece la tesis.
    """
    conocidas = {_normalizar_columna(c) for c in columnas_tabla}
    check = dict(regla.get("check") or {})
    funcion = str(check.get("function") or "")
    argumentos = dict(check.get("arguments") or {})
    nombre = str(regla.get("name") or funcion or "?")

    columnas: set[str] = set()
    origenes: set[str] = set()
    motivos: list[str] = []
    """Por que NO se pudo leer la regla. Cualquiera deja la aridad desconocida."""
    notas: list[str] = []
    """Hechos sobre lo que SI se leyo. No tocan la aridad."""

    for argumento in ARGUMENTOS_DE_COLUMNA:
        for valor in _como_lista(argumentos.pop(argumento, None)):
            if valor is None or str(valor).strip() == "":
                continue
            columnas.add(_normalizar_columna(valor))
            origenes.add(ORIGEN_ARGUMENTO)

    for argumento in ARGUMENTOS_DE_OTRA_TABLA:
        argumentos.pop(argumento, None)

    for argumento in ARGUMENTOS_DE_ESQUEMA:
        ddl = argumentos.pop(argumento, None)
        if ddl is None or str(ddl).strip() == "":
            continue
        nombres = _columnas_de_ddl(str(ddl))
        if nombres is None:
            motivos.append(f"el esquema esperado de {argumento!r} no se pudo leer como DDL de Spark")
            continue
        # Se cuenta contra las columnas de la tabla, igual que la rama de
        # expresiones. Sin esta interseccion las dos vias del modulo no
        # coincidian en que es «una columna de la tabla»: el esquema de L3
        # declara `row_id`, que es el indice posicional que pone el propio
        # proyecto y no una variable de la fuente, y la cifra salia 40 cuando el
        # DDI declara 39. Un esquema que nombra columnas que la tabla no tiene es
        # ademas un hecho que merece decirse, no uno que merece sumarse.
        if not conocidas:
            # El aviso de la CLI promete que sin esquema la aridad sale
            # desconocida, y la rama de expresiones lo cumple. Esta no lo hacia:
            # devolvia el recuento crudo del DDL, que es como el 40 de L3 -39
            # variables mas `row_id`- se publicaba como si estuviera contrastado.
            motivos.append(
                f"el esquema esperado de {argumento!r} no se pudo contrastar: "
                "no se recibio el esquema de la tabla"
            )
            continue
        if conocidas:
            ajenas = nombres - set(conocidas)
            if ajenas:
                # Nota y no motivo: el esquema **si** se pudo leer, y lo que se
                # dice es un hecho sobre lo leido. Meterlo en `motivos` dejaria
                # la aridad desconocida, que es lo contrario de lo que pasa aqui:
                # se sabe exactamente cuantas columnas de la tabla nombra.
                notas.append(
                    f"el esquema esperado de {argumento!r} nombra columnas que la tabla no "
                    f"declara: {', '.join(sorted(ajenas))}"
                )
            nombres = nombres & set(conocidas)
        columnas |= nombres
        origenes.add(ORIGEN_ESQUEMA)

    for argumento in ARGUMENTOS_DE_EXPRESION:
        expresion = argumentos.pop(argumento, None)
        if expresion is None or str(expresion).strip() == "":
            continue
        if not conocidas:
            motivos.append(
                f"la regla decide con la expresion {argumento!r} y no se recibio el esquema de la "
                "tabla: sin el no se puede saber que identificadores de la expresion son columnas"
            )
            continue
        halladas = columnas_en_expresion(str(expresion), conocidas)
        if not halladas:
            motivos.append(
                f"la expresion de {argumento!r} no menciona ninguna columna del esquema declarado: "
                "o la tabla no es la que se cree, o la expresion nombra columnas por una via que "
                "esta resolucion no ve"
            )
            continue
        columnas |= halladas
        origenes.add(ORIGEN_EXPRESION)

    for argumento in ARGUMENTOS_DE_LIMITE:
        for valor in _como_lista(argumentos.pop(argumento, None)):
            if valor is None or str(valor).strip() == "":
                continue
            texto = str(valor)
            if _es_numero(texto):
                continue
            if not conocidas:
                motivos.append(
                    f"el limite {argumento!r} no es un numero y no se recibio el esquema de la "
                    "tabla: puede ser una columna o un literal y no hay con que distinguirlo"
                )
                continue
            halladas = columnas_en_expresion(texto, conocidas)
            if halladas:
                columnas |= halladas
                origenes.add(ORIGEN_ARGUMENTO)

    filtro = regla.get("filter")
    if filtro is not None and str(filtro).strip() != "":
        if not conocidas:
            motivos.append(
                "la regla lleva un filtro y no se recibio el esquema de la tabla: un filtro que "
                "mira otra columna hace condicional una regla de una sola columna"
            )
        else:
            del_filtro = columnas_en_expresion(str(filtro), conocidas)
            if not del_filtro:
                # Misma exigencia que para la expresion de la regla, y por la
                # misma razon. Un filtro que no nombra ninguna columna conocida
                # o no es una condicion sobre la fila, o nombra la columna por
                # una via que esta resolucion no ve. En los dos casos la regla
                # queda **condicionada por algo que no se pudo leer**, y
                # devolverla como regla limpia de una columna es contar
                # «no pude leerla» como «mira una columna»: el defecto que este
                # modulo existe para no cometer.
                motivos.append(
                    f"el filtro {filtro!r} no menciona ninguna columna del esquema declarado: "
                    "la regla queda condicionada por algo que no se pudo leer"
                )
            columnas |= del_filtro
            origenes.add(ORIGEN_FILTRO)

    for argumento, valor in sorted(argumentos.items()):
        # Los valores se comparan tal cual, sin quitar comillas: en un dominio
        # declarado los codigos llegan entrecomillados ("'1'") y no colisionan
        # con un nombre de columna, mientras una referencia de verdad va desnuda.
        for pieza in _como_lista(valor):
            if isinstance(pieza, str) and _normalizar_columna(pieza) in conocidas:
                motivos.append(
                    f"el argumento {argumento!r} nombra la columna {pieza!r} por una via que esta "
                    "resolucion no reconoce"
                )

    if not columnas and not motivos:
        motivos.append("la verificacion no declara ninguna columna")

    aridad = None if motivos else len(columnas)
    return AridadDeRegla(
        nombre=nombre,
        funcion=funcion,
        columnas=tuple(sorted(columnas)),
        aridad=aridad,
        alcance=_alcance(aridad, origenes),
        origen=_origen(origenes, motivos),
        motivo="; ".join(motivos + notas),
    )


def _alcance(aridad: int | None, origenes: set[str]) -> str:
    """El alcance se deduce de donde salieron las columnas, no de un catalogo.

    Las columnas que salen de un esquema esperado se juzgan una por una: eso lo
    dice la forma del argumento y no hay que mantener una lista de funciones de
    DQX al dia. De cualquier otro argumento con dos o mas columnas -`columns` de
    `is_unique`, `column1`/`column2`, una expresion SQL- el predicado es uno solo
    sobre todas, que es lo que `entre_columnas` afirma.
    """
    if aridad is None:
        return DESCONOCIDO
    if aridad <= 1:
        return UNA_COLUMNA
    if origenes == {ORIGEN_ESQUEMA}:
        return POR_COLUMNA
    return ENTRE_COLUMNAS


def _origen(origenes: set[str], motivos: list[str]) -> str:
    if not origenes:
        return ORIGEN_INDETERMINADO
    if len(origenes) == 1:
        return next(iter(origenes))
    return "+".join(sorted(origenes))


def aridad_de_reglas(reglas: Iterable[Mapping], columnas_tabla: Iterable[str] = ()) -> list[AridadDeRegla]:
    """La aridad de cada verificacion de un YAML de corrida, en el orden del archivo.

    El orden importa y la identidad es posicional: los YAML de las lineas base
    que inducen reglas de los datos no traen `name` -L2 publica seis
    verificaciones llamadas todas `is_not_null`-, de modo que el nombre no
    identifica una regla y no se puede usar como clave.
    """
    columnas_tabla = tuple(columnas_tabla)
    return [aridad_de_regla(regla or {}, columnas_tabla) for regla in (reglas or ())]


def indice_por_columna(
    reglas: Iterable[Mapping], aridades: Iterable[AridadDeRegla]
) -> dict[str, list[AridadDeRegla]]:
    """Columna -> reglas que pudieron dispararse sobre ella.

    `adjudicacion.reglas_por_columna` ya responde esta pregunta para la ficha, y
    se usa aqui como contraste en vez de como base: indexa por nombre de regla, y
    el nombre no identifica una verificacion. Lo que si tiene que cumplirse es la
    inclusion -toda columna que esa funcion encuentra esta aqui, porque esta
    resolucion lee sus dos argumentos y varios mas-, y si no se cumple el
    desacuerdo se levanta en vez de quedar en una columna sin candidatas.
    """
    indice: dict[str, list[AridadDeRegla]] = {}
    for aridad in aridades:
        for columna in aridad.columnas:
            indice.setdefault(columna, []).append(aridad)

    declaradas = {_normalizar_columna(c) for c in reglas_por_columna(reglas)}
    faltantes = sorted(declaradas - set(indice))
    if faltantes:
        raise ColumnaNoResuelta(
            f"reglas_por_columna indexa {faltantes} y la resolucion de aridad no las ve. "
            "Las dos leen los mismos argumentos de DQX; si difieren, la aridad medida no "
            "corresponde a las reglas que la ficha de adjudicacion presenta."
        )
    return indice


# ------------------------------------------------------------------ cruce con la instancia


@dataclass(frozen=True)
class CoberturaDeInstancia:
    """Una instancia cubierta, su aridad y la de la regla que pudo cubrirla."""

    instancia: str
    aridad_instancia: int | None
    """`None` cuando no se puede medir, por dos razones que `motivo` separa: la
    anotacion es de fila completa (`*`) -un duplicado o una trampa no tiene
    campos culpables- o la unidad no esta en la taxonomia, que es lo que pasa
    cuando el ledger la anoto solo con la estrategia que la produjo. Nunca 0: una
    instancia sin campos declarados es una que no se midio."""
    columnas_instancia: tuple[str, ...]
    columnas: tuple[str, ...]
    """Columnas por las que se da la instancia por cubierta. Declaradas u
    observadas segun `procedencia`."""
    procedencia: str
    reglas: tuple[str, ...]
    aridad_regla: int | None
    """La maxima de las candidatas con aridad conocida."""
    alcance_regla: str
    motivo: str = ""

    @property
    def multicampo_instancia(self) -> bool | None:
        if self.aridad_instancia is None:
            return None
        return self.aridad_instancia > 1

    @property
    def relacion_entre_columnas(self) -> bool | None:
        """La respuesta del renglon a la pregunta del revisor. `None` si no se sabe."""
        if self.alcance_regla == DESCONOCIDO:
            return None
        return self.alcance_regla == ENTRE_COLUMNAS


def columnas_declaradas(instancias: Iterable[str], campos: Mapping[str, Iterable[str]]) -> dict[str, set]:
    """Instancia -> las columnas que declara en la taxonomia.

    La cota superior: cualquier regla que mire una de esas columnas pudo producir
    la deteccion que dio la instancia por cubierta, porque el criterio de acierto
    admite exactamente esas columnas (`metrics.clasificar`). Se calcula solo con
    el registro y el YAML de reglas, los dos versionados, y por eso es la via que
    `make aridad` puede ejercer sobre una corrida publicada: el ledger de
    verdad-terreno no se versiona.
    """
    return {str(i): set(campos.get(str(i), ()) or ()) - {ROW_LEVEL} for i in instancias}


def columnas_observadas(clasificacion: Clasificacion) -> dict[str, set]:
    """Instancia -> las columnas por las que la linea la vio de verdad.

    Mas estrecha que la declarada: descarta las reglas que miran columnas de la
    instancia que la herramienta nunca marco. Exige el ledger de la corrida,
    porque es lo que relaciona una fila con la instancia que se le inyecto.
    """
    salida: dict[str, set] = {}
    for fila, unidad in clasificacion.aciertos:
        vistas = set(clasificacion.columnas_por_fila.get(fila, ()))
        admitidas = clasificacion.unidades.get((fila, unidad))
        salida.setdefault(str(unidad), set()).update(vistas if admitidas is None else vistas & set(admitidas))
    return salida


def _resolver(candidatas: list[AridadDeRegla]) -> tuple[int | None, str, str]:
    """Aridad y alcance de un conjunto de reglas que pudieron disparar.

    Se toma el maximo porque la medida es una cota superior declarada: sin saber
    que regla disparo, la lectura generosa con la herramienta es suponer que fue
    la mas ancha. Lo que no se hace es cerrar la pregunta cuando alguna candidata
    tiene aridad desconocida y ninguna conocida relaciona columnas: ahi el
    renglon sale `desconocido`, porque la candidata ilegible podria ser
    precisamente la que relaciona campos.
    """
    if not candidatas:
        return (
            None,
            DESCONOCIDO,
            (
                "ninguna regla de la corrida referencia esas columnas: la cobertura no se "
                "puede atribuir a una regla"
            ),
        )
    conocidas = [c for c in candidatas if c.aridad is not None]
    desconocidas = [c for c in candidatas if c.aridad is None]
    aridad = max((c.aridad for c in conocidas), default=None)

    if any(c.alcance == ENTRE_COLUMNAS for c in conocidas):
        return aridad, ENTRE_COLUMNAS, ""
    if desconocidas:
        return (
            aridad,
            DESCONOCIDO,
            (
                f"{len(desconocidas)} de {len(candidatas)} reglas candidatas tienen aridad "
                f"desconocida: {desconocidas[0].motivo}"
            ),
        )
    if any(c.alcance == POR_COLUMNA for c in conocidas):
        return aridad, POR_COLUMNA, ""
    return aridad, UNA_COLUMNA, ""


def cruzar(
    columnas_por_instancia: Mapping[str, Iterable[str]],
    indice: Mapping[str, list],
    campos: Mapping[str, Iterable[str]] | None = None,
    procedencia: str = PROCEDENCIA_DECLARADA,
) -> list[CoberturaDeInstancia]:
    """Un renglon por instancia cubierta: su aridad y la de la regla que la cubrio.

    Es la tabla que responde la pregunta del revisor. La aridad de la instancia
    sale de la taxonomia -cuantos campos declara- y la de la regla, del YAML de
    la corrida; que las dos esten en el mismo renglon es lo que separa «vio la
    fila» de «expreso la relacion».
    """
    campos = campos or {}
    salida = []
    for instancia in sorted(columnas_por_instancia):
        columnas = sorted({str(c) for c in columnas_por_instancia[instancia] or ()})
        declaradas = tuple(str(c) for c in (campos.get(instancia) or ()))
        candidatas: list[AridadDeRegla] = []
        for columna in columnas:
            for candidata in indice.get(columna, ()):
                if candidata not in candidatas:
                    candidatas.append(candidata)
        aridad_regla, alcance, motivo = _resolver(candidatas)
        aridad_instancia, motivo_instancia = _aridad_de_instancia(instancia, declaradas, campos)
        salida.append(
            CoberturaDeInstancia(
                instancia=instancia,
                aridad_instancia=aridad_instancia,
                columnas_instancia=tuple(sorted(c for c in declaradas if c != ROW_LEVEL)),
                columnas=tuple(columnas),
                procedencia=procedencia,
                reglas=tuple(c.nombre for c in candidatas),
                aridad_regla=aridad_regla,
                alcance_regla=alcance,
                motivo="; ".join(m for m in (motivo_instancia, motivo) if m),
            )
        )
    return salida


def _aridad_de_instancia(
    instancia: str, declaradas: tuple[str, ...], campos: Mapping[str, Iterable[str]]
) -> tuple[int | None, str]:
    """Cuantos campos declara la instancia, o por que no se sabe.

    Una unidad que la taxonomia no conoce no tiene aridad 0: el ledger la anota
    con la estrategia que la produjo cuando no declaro instancia (ADR-002), y de
    esa etiqueta no se sigue cuantos campos relaciona el fallo. Devolver 0 la
    metaria en el cubo de las univariadas, que es la mitad que favorece a la
    tesis.
    """
    if instancia not in campos:
        return None, (
            "la taxonomia no declara campos para esta unidad -el ledger la anoto por su "
            "estrategia-: su aridad no se puede medir"
        )
    efectivas = [c for c in declaradas if c != ROW_LEVEL]
    if not efectivas:
        return None, (
            "la anotacion es de fila completa: un duplicado o una trampa no tiene campos "
            "culpables y su aridad no esta definida"
        )
    return len(efectivas), ""


# ------------------------------------------------------------------ tablas y resumen


def tabla_de_reglas(aridades: Iterable[AridadDeRegla]) -> pd.DataFrame:
    """Una regla por renglon, con su aridad y por que se sabe o no se sabe.

    Las columnas de aridad van en `Int64` y no en el `float64` al que pandas
    degrada un entero con nulos: una aridad desconocida tiene que verse como
    `<NA>` y no como `NaN`, que en una tabla de conteos se lee como cero.
    """
    tabla = pd.DataFrame(
        [
            {
                "regla": a.nombre,
                "funcion": a.funcion,
                "aridad": a.aridad,
                "alcance": a.alcance,
                "columnas": ", ".join(a.columnas),
                "origen": a.origen,
                "motivo": a.motivo,
            }
            for a in aridades
        ],
        columns=["regla", "funcion", "aridad", "alcance", "columnas", "origen", "motivo"],
    )
    return tabla.astype({"aridad": "Int64"})


def tabla_de_aridad(coberturas: Iterable[CoberturaDeInstancia]) -> pd.DataFrame:
    """Instancia x aridad de la instancia x aridad de la regla que la cubrio.

    La tabla del entregable. Se lee por renglon: una instancia de tres campos
    cubierta con `aridad_regla` 1 es una instancia que la herramienta vio sin
    expresar la relacion, y una con `alcance_regla` `desconocido` es una que no
    se puede contar para ningun lado.
    """
    tabla = pd.DataFrame(
        [
            {
                "instancia": c.instancia,
                "aridad_instancia": c.aridad_instancia,
                "multicampo_instancia": c.multicampo_instancia,
                "columnas_instancia": ", ".join(c.columnas_instancia),
                "columnas_cubiertas": ", ".join(c.columnas),
                "procedencia_columnas": c.procedencia,
                "reglas_candidatas": len(c.reglas),
                "aridad_regla": c.aridad_regla,
                "alcance_regla": c.alcance_regla,
                "relacion_entre_columnas": c.relacion_entre_columnas,
                "motivo": c.motivo,
            }
            for c in coberturas
        ],
        columns=[
            "instancia",
            "aridad_instancia",
            "multicampo_instancia",
            "columnas_instancia",
            "columnas_cubiertas",
            "procedencia_columnas",
            "reglas_candidatas",
            "aridad_regla",
            "alcance_regla",
            "relacion_entre_columnas",
            "motivo",
        ],
    )
    return tabla.astype(
        {
            "aridad_instancia": "Int64",
            "aridad_regla": "Int64",
            "multicampo_instancia": "boolean",
            "relacion_entre_columnas": "boolean",
        }
    )


def resumen(coberturas: Iterable[CoberturaDeInstancia]) -> dict:
    """Las cifras que contestan la pregunta del revisor, con lo indecidible aparte.

    `proporcion_con_relacion` tiene por denominador las instancias cubiertas que
    se pudieron juzgar, no todas: meter las desconocidas en el denominador las
    contaria como «cubiertas sin relacion», que es afirmar lo que no se midio.
    `sin_juzgar` dice cuantas quedaron fuera para que el denominador no se lea sin
    ella.
    """
    coberturas = list(coberturas)
    multicampo = [c for c in coberturas if c.multicampo_instancia]

    def contar(grupo: list, alcance: str) -> int:
        return sum(1 for c in grupo if c.alcance_regla == alcance)

    juzgadas = [c for c in coberturas if c.relacion_entre_columnas is not None]
    juzgadas_multi = [c for c in multicampo if c.relacion_entre_columnas is not None]
    con_relacion = sum(1 for c in juzgadas if c.relacion_entre_columnas)
    con_relacion_multi = sum(1 for c in juzgadas_multi if c.relacion_entre_columnas)
    return {
        "instancias_cubiertas": len(coberturas),
        "multicampo": len(multicampo),
        "con_relacion_entre_columnas": con_relacion,
        "con_regla_de_una_columna": contar(coberturas, UNA_COLUMNA),
        "con_regla_por_columna": contar(coberturas, POR_COLUMNA),
        "sin_juzgar": len(coberturas) - len(juzgadas),
        "proporcion_con_relacion": (con_relacion / len(juzgadas)) if juzgadas else None,
        "multicampo_con_relacion_entre_columnas": con_relacion_multi,
        "multicampo_sin_juzgar": len(multicampo) - len(juzgadas_multi),
        "proporcion_multicampo_con_relacion": (
            (con_relacion_multi / len(juzgadas_multi)) if juzgadas_multi else None
        ),
    }


@dataclass(frozen=True)
class Analisis:
    """La aridad de una linea base: sus reglas, su cruce con las instancias y el resumen."""

    linea: str
    aridades: tuple[AridadDeRegla, ...]
    coberturas: tuple[CoberturaDeInstancia, ...]

    @property
    def reglas(self) -> pd.DataFrame:
        return tabla_de_reglas(self.aridades)

    @property
    def cruce(self) -> pd.DataFrame:
        return tabla_de_aridad(self.coberturas)

    @property
    def resumen(self) -> dict:
        datos = resumen(self.coberturas)
        aridades = [a.aridad for a in self.aridades]
        datos.update(
            {
                "linea": self.linea,
                "reglas": len(self.aridades),
                "reglas_multicampo": sum(1 for a in self.aridades if a.alcance == ENTRE_COLUMNAS),
                "reglas_por_columna": sum(1 for a in self.aridades if a.alcance == POR_COLUMNA),
                "reglas_con_aridad_desconocida": sum(1 for a in aridades if a is None),
                "aridad_maxima": max([a for a in aridades if a is not None], default=None),
            }
        )
        return datos

    def summary(self) -> str:
        r = self.resumen
        texto = (
            f"{self.linea}: {r['reglas']} reglas, {r['reglas_multicampo']} relacionan dos o mas "
            f"columnas, aridad maxima {r['aridad_maxima']}"
        )
        if r["reglas_con_aridad_desconocida"]:
            texto += f", {r['reglas_con_aridad_desconocida']} con aridad desconocida"
        if r["instancias_cubiertas"]:
            proporcion = r["proporcion_con_relacion"]
            texto += (
                f"\n  {r['instancias_cubiertas']} instancias cubiertas, "
                f"{r['con_relacion_entre_columnas']} con una regla que mira mas de una columna"
            )
            if proporcion is not None:
                texto += f" ({proporcion:.0%} de las juzgables)"
            if r["sin_juzgar"]:
                texto += f"; {r['sin_juzgar']} sin juzgar"
            texto += (
                f"\n  de las {r['multicampo']} instancias multicampo cubiertas, "
                f"{r['multicampo_con_relacion_entre_columnas']} con una regla que relaciona columnas"
            )
        else:
            texto += "\n  ninguna instancia cubierta: no hay cruce que hacer"
        return texto


def analizar(
    linea: str,
    reglas: Iterable[Mapping],
    columnas_tabla: Iterable[str] = (),
    columnas_por_instancia: Mapping[str, Iterable[str]] | None = None,
    campos: Mapping[str, Iterable[str]] | None = None,
    procedencia: str = PROCEDENCIA_DECLARADA,
) -> Analisis:
    """La aridad de una linea base de punta a punta."""
    reglas = list(reglas or ())
    aridades = aridad_de_reglas(reglas, columnas_tabla)
    indice = indice_por_columna(reglas, aridades)
    coberturas = cruzar(columnas_por_instancia or {}, indice, campos, procedencia)
    return Analisis(linea=linea, aridades=tuple(aridades), coberturas=tuple(coberturas))


# ------------------------------------------------------------------ carga de una corrida


def cargar_reglas(ruta: str | Path) -> list[dict]:
    """El YAML de verificaciones de una linea base."""
    datos = yaml.safe_load(Path(ruta).read_text(encoding="utf-8"))
    if datos is None:
        return []
    if not isinstance(datos, list):
        raise ValueError(f"{ruta} no es una lista de verificaciones de DQX")
    return datos


def instancias_cubiertas(ruta: str | Path) -> list[str]:
    """Las instancias que una tabla `por_instancia_*.csv` da por cubiertas.

    Se lee la columna `covered` y no `n_detected`: `covered` es el criterio
    publicado -la mitad de las instancias de ese tipo detectadas- y la pregunta
    del revisor es sobre las instancias que el experimento declara cubiertas.
    """
    frame = pd.read_csv(ruta)
    if "tipo" not in frame.columns or "covered" not in frame.columns:
        raise ValueError(f"{ruta} no tiene las columnas 'tipo' y 'covered'")
    marcadas = frame["covered"].astype(str).str.strip().str.lower().isin(("true", "1", "si"))
    return [str(t) for t in frame.loc[marcadas, "tipo"]]


def lineas_de_corrida(directorio: str | Path) -> list[str]:
    """Las lineas base que publicaron un YAML de reglas en ese directorio."""
    base = Path(directorio)
    return sorted(p.stem.removeprefix("reglas_") for p in base.glob("reglas_*.yaml"))


class LedgerAjeno(ValueError):
    """El ledger entregado no es el de la corrida que se quiere medir."""


def verificar_ledger(ledger, directorio: str | Path) -> None:
    """El ledger local tiene que ser el que midio la corrida.

    `notas.json` deja escrito el checksum del ledger con el que se obtuvieron las
    detecciones. Un ledger regenerado con otra semilla o con otro plan produce
    otra clasificacion, y el cruce describiria una corrida que no existe. La
    comprobacion es la misma que hace la adjudicacion antes de muestrear, por la
    misma razon y con el mismo efecto: se levanta en vez de medir.
    """
    notas = Path(directorio) / "notas.json"
    if not notas.exists():
        return
    esperado = json.loads(notas.read_text(encoding="utf-8")).get("ledger_checksum")
    if esperado and esperado != ledger.checksum():
        raise LedgerAjeno(
            f"el ledger entregado tiene checksum {ledger.checksum()} y {notas.name} declara "
            f"{esperado}: no es el ledger con el que se midio {Path(directorio).name}. "
            "Regenerelo con 'make reproduce-eevv' o mida la corrida que le corresponda."
        )


def analizar_corrida(
    directorio: str | Path,
    columnas_tabla: Iterable[str] = (),
    campos: Mapping[str, Iterable[str]] | None = None,
    lineas: Iterable[str] | None = None,
    ledger=None,
    nativas: Iterable | None = None,
) -> list[Analisis]:
    """Todas las lineas de una corrida publicada, por una de sus dos vias.

    Sin `ledger`, las columnas candidatas de cada instancia son las que la
    taxonomia declara: la cota superior, y la unica via que se puede ejercer
    sobre una corrida publicada, porque el ledger de verdad-terreno es un
    artefacto derivado que no se versiona. Con `ledger`, las candidatas son las
    columnas que la linea marco de verdad sobre las filas de esa instancia, que
    es mas estrecho y exige regenerar el ledger de la corrida.
    """
    base = Path(directorio)
    if ledger is not None:
        verificar_ledger(ledger, base)
    salida = []
    for linea in lineas if lineas is not None else lineas_de_corrida(base):
        reglas = cargar_reglas(base / f"reglas_{linea}.yaml")
        detecciones = base / f"detecciones_{linea}.csv"
        if ledger is not None and detecciones.exists():
            frame = pd.read_csv(detecciones, dtype=str)
            clas = clasificar(
                ledger,
                list(zip(frame["row_id"], frame["column"])),
                excluidas=nativas,
                campos=campos,
            )
            columnas_por_instancia = columnas_observadas(clas)
            procedencia = PROCEDENCIA_OBSERVADA
        else:
            por_instancia = base / f"por_instancia_{linea}.csv"
            cubiertas = instancias_cubiertas(por_instancia) if por_instancia.exists() else []
            columnas_por_instancia = columnas_declaradas(cubiertas, campos or {})
            procedencia = PROCEDENCIA_DECLARADA
        salida.append(
            analizar(
                linea,
                reglas,
                columnas_tabla=columnas_tabla,
                columnas_por_instancia=columnas_por_instancia,
                campos=campos,
                procedencia=procedencia,
            )
        )
    return salida


# ------------------------------------------------------------------ interfaz de linea de comandos


def _main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m dcgov.evaluation.aridad",
        description="Aridad de las reglas de cada linea base y su cruce con la de la instancia",
    )
    parser.add_argument("--corrida", required=True, help="directorio con reglas_L*.yaml")
    parser.add_argument("--ddi", default=None, help="XML del DDI: las columnas reales de la tabla")
    parser.add_argument("--fichero", default="F35")
    parser.add_argument("--registro", default=None, help="registro de la taxonomia: campos por instancia")
    parser.add_argument("--lineas", nargs="*", default=None)
    parser.add_argument(
        "--ledger",
        default=None,
        help="ledger de la corrida: mide por las columnas observadas en vez de las declaradas",
    )
    parser.add_argument("--nativas", default=None, help="el mismo CSV que recibe 'dcgov evaluate'")
    parser.add_argument("--salida", default=None, help="directorio donde escribir las tablas")
    args = parser.parse_args(argv)

    columnas: tuple[str, ...] = ()
    if args.ddi:
        from ..fuentes import esquema_declarado

        columnas = tuple(sorted(esquema_declarado(args.ddi, args.fichero)))
    else:
        print(
            "aviso: sin --ddi no hay esquema de la tabla, y toda regla que decida con una "
            "expresion SQL saldra con aridad desconocida en vez de con una aridad adivinada.",
            file=sys.stderr,
        )

    campos: dict = {}
    if args.registro:
        from ..cli import campos_por_instancia, cargar_registro

        campos = campos_por_instancia(cargar_registro(args.registro))

    ledger = None
    if args.ledger:
        from ..injection.ledger import Ledger

        ledger = Ledger.load(args.ledger)
    elif args.registro:
        print(
            "aviso: sin --ledger las columnas candidatas de cada instancia son las que la "
            "taxonomia declara, no las que la linea marco. La aridad medida es una cota "
            "superior: una aridad 1 es concluyente, una alta no.",
            file=sys.stderr,
        )
    nativas = pd.read_csv(args.nativas, dtype=str)["row_id"] if args.nativas else None

    analisis = analizar_corrida(
        args.corrida,
        columnas_tabla=columnas,
        campos=campos,
        lineas=args.lineas,
        ledger=ledger,
        nativas=nativas,
    )
    if not analisis:
        print(f"ninguna linea con reglas_*.yaml en {args.corrida}", file=sys.stderr)
        return 2

    destino = Path(args.salida) if args.salida else None
    if destino:
        destino.mkdir(parents=True, exist_ok=True)
    for a in analisis:
        print(f"\n{'=' * 78}\n{a.summary()}\n")
        print(a.reglas.to_string(index=False, max_colwidth=44))
        if a.coberturas:
            print()
            print(a.cruce.to_string(index=False, max_colwidth=36))
        if destino:
            a.reglas.to_csv(destino / f"aridad_reglas_{a.linea}.csv", index=False)
            a.cruce.to_csv(destino / f"aridad_por_instancia_{a.linea}.csv", index=False)

    resumenes = [a.resumen for a in analisis]
    print(f"\n{'=' * 78}")
    print(pd.DataFrame(resumenes).to_string(index=False))
    if destino:
        (destino / "aridad_resumen.json").write_text(
            json.dumps(resumenes, indent=2, ensure_ascii=False, default=str), encoding="utf-8"
        )
        print(f"\n-> {destino}")
    return 0


if __name__ == "__main__":
    sys.exit(_main())
