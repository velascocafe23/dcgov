"""Traduce los resultados de cada herramienta a pares (row_id, columna).

Es la unica pieza que depende del formato de salida de terceros, por eso vive
aislada y probada: si DQX o GX cambian su estructura, falla aqui y no en una
metrica silenciosamente erronea.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field

# DQX documenta los nombres por defecto de forma inconsistente entre paginas
# (`_error`/`_warning` frente a `_errors`/`_warnings`). Se aceptan ambos.
COLUMNAS_RESULTADO_DQX = ("_errors", "_warnings", "_error", "_warning")


@dataclass
class Extraccion:
    detecciones: list[tuple] = field(default_factory=list)
    sin_columnas: int = 0
    """Fallas reportadas sin columnas (reglas de conjunto, sql_expression)."""
    omitidas: int = 0
    """Reglas que DQX no pudo evaluar (skipped=True): se reportan, no se cuentan."""
    por_regla: dict = field(default_factory=dict)
    inaplicables: list = field(default_factory=list)
    """Reglas que el motor rechazo al compilarlas, con su motivo.

    Una regla que el modelo propone y Spark no sabe leer -una `sql_expression`
    vacia, por ejemplo- no es una deteccion ni una omision: es una regla que no
    existe. Se retira antes de aplicar el resto, para que una sola regla rota no
    tumbe la linea entera, y se cuenta aqui para que la linea no la esconda."""


def _como_lista(valor) -> list:
    if valor is None:
        return []
    if isinstance(valor, (list, tuple)):
        return list(valor)
    return [valor]


def detecciones_dqx(filas: Iterable[Mapping], id_col: str = "row_id") -> Extraccion:
    """Recorre filas con las columnas de resultado de DQX.

    Cada fila es un mapping con `row_id` y las columnas de resultado; cada
    resultado es un struct con `columns`, `name` y, opcionalmente, `skipped`.
    """
    salida = Extraccion()
    vistos: set = set()
    for fila in filas:
        row_id = fila[id_col]
        for nombre_col in COLUMNAS_RESULTADO_DQX:
            for res in _como_lista(fila.get(nombre_col)):
                res = dict(res) if not isinstance(res, dict) else res
                regla = res.get("name") or res.get("function") or "?"
                if res.get("skipped"):
                    salida.omitidas += 1
                    continue
                columnas = [c for c in _como_lista(res.get("columns")) if c]
                if not columnas:
                    salida.sin_columnas += 1
                    continue
                salida.por_regla[regla] = salida.por_regla.get(regla, 0) + 1
                for col in columnas:
                    par = (row_id, str(col).strip("`"))
                    if par not in vistos:
                        vistos.add(par)
                        salida.detecciones.append(par)
    return salida


def detecciones_gx(resultados: Iterable[Mapping], id_col: str = "row_id") -> Extraccion:
    """Recorre resultados de expectativas de GX 1.x serializados como dict.

    Requiere que la validacion se haya corrido con result_format COMPLETE y
    `unexpected_index_column_names=[id_col]`. Una expectativa sin columna
    (multicolumna o de tabla) se atribuye a las columnas de `column_list`.
    """
    salida = Extraccion()
    vistos: set = set()
    for r in resultados:
        config = r.get("expectation_config") or {}
        kwargs = config.get("kwargs") or {}
        columnas = (
            [kwargs["column"]]
            if kwargs.get("column")
            else list(
                kwargs.get("column_list")
                or [c for c in (kwargs.get("column_A"), kwargs.get("column_B")) if c]
            )
        )
        nombre = config.get("type") or config.get("expectation_type") or "?"
        if (r.get("exception_info") or {}).get("raised_exception"):
            salida.omitidas += 1
            continue
        indices = (r.get("result") or {}).get("unexpected_index_list") or []
        if indices and not columnas:
            salida.sin_columnas += len(indices)
            continue
        for idx in indices:
            row_id = idx.get(id_col) if isinstance(idx, Mapping) else idx
            salida.por_regla[nombre] = salida.por_regla.get(nombre, 0) + 1
            for col in columnas:
                par = (row_id, col)
                if par not in vistos:
                    vistos.add(par)
                    salida.detecciones.append(par)
    return salida


def contrato_desde_esquema(nombre: str, columnas: Iterable[str], tipo_fisico: str = "STRING") -> dict:
    """Contrato ODCS v3.1.0 que solo declara el esquema: **L3 hasta la enmienda**.

    Es lo que produce cualquier herramienta que importa un contrato a partir de
    una tabla: nombres y tipos, sin reglas semanticas ni procedencia. DQX exige
    `physicalType` con un tipo de Unity Catalog en cada propiedad.

    Se conserva porque es la L3 con la que se midieron los resultados publicados
    en `docs/resultados/sesion4/`, y una medicion publicada tiene que poder
    repetirse con el codigo que la produjo. **No es la L3 vigente**: compilada con
    el generador nativo produce cero reglas, y por eso la enmienda del 2 de
    octubre de 2026 a ADR-003 la sustituye por `contrato_desde_ddi`.
    """
    return {
        "apiVersion": "v3.1.0",
        "kind": "DataContract",
        "id": f"urn:dcgov:{nombre}:esquema",
        "version": "1.0.0",
        "status": "draft",
        "name": f"{nombre} (solo esquema)",
        "schema": [
            {
                "name": nombre,
                "physicalType": "table",
                "properties": [
                    {"name": c, "logicalType": "string", "physicalType": tipo_fisico, "required": False}
                    # row_id se incluye: la verificacion de esquema de DQX es
                    # estricta y, sin el, fallaba en todas las filas.
                    for c in columnas
                ],
            }
        ],
    }


# ------------------------------------------------------------------ L3 desde el DDI

MAX_DOMINIO = 60
"""Cuantas categorias declaradas se admiten como dominio cerrado de una variable.

Por encima de esta cifra el DDI no esta declarando un dominio sino listando un
catalogo abierto: `cod_munic` trae 536 codigos de municipio, `codmunre` 581 y
`otro_sit`, 540 cadenas de texto libre recogidas en campo. Convertir esas listas
en una regla produciria un rechazo cada vez que apareciera un municipio o una
redaccion que el documento no alcanzo a listar, que es un falso positivo y no
una deteccion.

El corte no sale del documento -el DDI no distingue un dominio de un catalogo- y
por tanto es una decision del experimento, declarada aqui y en el preregistro.
Deja fuera **tres** variables de treinta y nueve -`cod_munic`, `codmunre` y
`otro_sit`- y ninguna instancia de la taxonomia que L3 pudiera alcanzar: las tres
de catalogo externo (B1, K16, K18) ya estan fuera del experimento por faltar
DIVIPOLA.
"""


def _tramos_de_rango(minimo: int, maximo: int) -> list[tuple[int, int]]:
    """Parte un rango de enteros en tramos que una sola expresion puede describir.

    Cada tramo acaba en una frontera de potencia de diez, de modo que sus
    extremos comparten prefijo y difieren solo en el ultimo digito: 1-99 se parte
    en 1-9 y en nueve decenas. Es lo que permite escribir el rango como
    expresion regular exacta en vez de enumerar sus valores uno por uno.
    """
    tramos = []
    while minimo <= maximo:
        paso = 0
        while (
            minimo % (10 ** (paso + 1)) == 0
            and minimo + 10 ** (paso + 1) - 1 <= maximo
            # Un tramo cuyos extremos no tienen el mismo numero de digitos no lo
            # puede describir una sola expresion, y `_patron_de_tramo` lo trunca
            # en silencio al recorrerlos en paralelo. Solo ocurre cuando el rango
            # empieza en cero, que es el de `ultcurmad` y `ultcurpad` (0-99): sin
            # esta guarda el patron queda ^([0-9])$ y rechaza del 10 al 99.
            and len(str(minimo)) == len(str(minimo + 10 ** (paso + 1) - 1))
        ):
            paso += 1
        tramos.append((minimo, minimo + 10**paso - 1))
        minimo += 10**paso
    return tramos


def _patron_de_tramo(desde: int, hasta: int) -> str:
    """La expresion de un tramo cuyos extremos tienen el mismo numero de digitos."""
    piezas = []
    for a, b in zip(str(desde), str(hasta)):
        piezas.append(a if a == b else f"[{a}-{b}]")
    return "".join(piezas)


def patron_de_rango(minimo: str | int, maximo: str | int) -> str:
    """Expresion regular que acepta exactamente los enteros del rango declarado.

    El corpus se almacena como texto, de modo que el rango valido que el DDI
    declara no se puede expresar como una comparacion numerica: sobre una columna
    de cadenas, Spark en modo estricto aborta la carga en vez de evaluarla, que es
    el defecto que la ronda 1 del comite encontro. Expresado como patron, el mismo
    rango se verifica sin convertir nada.
    """
    tramos = _tramos_de_rango(int(minimo), int(maximo))
    return "^(" + "|".join(_patron_de_tramo(a, b) for a, b in tramos) + ")$"


def patron_de_dominio(valores: Iterable[str]) -> str:
    """Expresion regular que acepta exactamente los codigos declarados, **tal
    como el corpus los almacena**.

    El DDI escribe los codigos con ceros a la izquierda (`05` para Antioquia,
    `01` para enero) y el preprocesamiento los guarda sin ellos. Construir el
    patron con el codigo del documento marcaria todos los registros de ese
    codigo por un artefacto del preprocesamiento y no por un fallo: sobre EEVV
    afecta a nueve columnas, `mes` entre ellas, y bastaria para que la linea
    base rechazara la mayor parte del corpus limpio.

    Es el mismo hecho de formato que `INSTRUCCION_L5` le declara al modelo, y
    aqui se aplica con la misma funcion que escribio el corpus, de modo que
    contrato y datos no puedan discrepar en silencio.
    """
    import re as _re

    from ..injection.preparacion import como_texto

    unicos = sorted({como_texto(v) for v in valores if str(v).strip()} - {None})
    return "^(" + "|".join(_re.escape(v) for v in unicos) + ")$"


CODIGOS_DE_BLANCO = ('"', "'")
"""Codigos con que el DDI declara que una celda puede ir vacia.

El documento no declara la opcionalidad donde uno la buscaria -el recuento de
registros invalidos es cero en treinta y ocho de las treinta y nueve variables,
porque el faltante no se cuenta como invalido- sino en la lista de categorias:
siete variables traen una categoria cuyo codigo es la comilla, y es la celda en
blanco. Leerla es tan estructural como leer el ancho o el rango.
"""


def _blanco_declarado(variable) -> bool:
    """El documento declara que esta variable puede ir en blanco."""
    return any(codigo.strip() in CODIGOS_DE_BLANCO for codigo, _ in variable.categorias)


def contrato_desde_ddi(
    nombre: str,
    variables: Iterable,
    columnas: Iterable[str],
    clave: str = "row_id",
    tipo_fisico: str = "STRING",
    max_dominio: int = MAX_DOMINIO,
) -> dict:
    """Contrato ODCS v3.1.0 con lo que del documento se extrae sin leerlo: L3.

    Es la linea base que separa dos cosas que hasta la enmienda del 2 de octubre
    de 2026 estaban juntas. Un documento instrumental trae dos clases de
    contenido: **metadatos estructurales** -el tipo de cada variable, su ancho, su
    rango valido, su lista de codigos-, que cualquier programa parsea; y
    **definiciones en prosa**, que hay que leer y cruzar entre si. L3 recibe los
    primeros y nada mas.

    Asi construida, L3 deja de ser la linea debil que cubria cero instancias y
    pasa a alcanzar lo que un contrato de esquema bien escrito alcanza: campos
    obligatorios, unicidad, tipos y dominios declarados. Y la prediccion de la
    taxonomia queda contrastada contra una linea base fuerte: lo que ningun
    metadato estructural puede expresar es que un parto por cesarea atendido por
    una partera en un domicilio sea imposible, porque eso no esta en el tipo ni en
    el dominio de ninguna de las tres columnas, sino en la relacion entre sus tres
    definiciones.

    De cada variable se toma:

    - `required`, cuando el documento declara cero registros invalidos;
    - `maxLength`, del ancho del campo;
    - `pattern`, del rango valido si la variable es numerica, y de la lista de
      codigos si es de caracter y la lista es un dominio cerrado.

    El generador nativo de DQX deriva de ahi `is_not_null`, `is_unique`,
    `regex_match` y la longitud. **No deriva pertenencia a lista**: no hay campo
    de enumeracion en el esquema de ODCS del que lo haga, y por eso el dominio
    declarado viaja como patron y no como lista.
    """
    por_nombre = {v.nombre: v for v in variables}
    propiedades = []
    for columna in columnas:
        propiedad = {
            "name": columna,
            "logicalType": "string",
            "physicalType": tipo_fisico,
            "required": False,
        }
        if columna == clave:
            # La clave de fila no esta en el DDI: es del arnes. Cualquier contrato
            # de esta tabla la declararia obligatoria y unica, y de ahi sale la
            # unica regla de L3 que mira la fila entera.
            propiedad["required"] = True
            propiedad["unique"] = True
            propiedades.append(propiedad)
            continue

        variable = por_nombre.get(columna)
        if variable is None:
            propiedades.append(propiedad)
            continue

        # La obligatoriedad sale de DOS hechos del documento y no de uno. El
        # recuento de invalidos es cero en treinta y ocho de las treinta y nueve
        # variables, de modo que por si solo no extrae nada: constante-iza. Lo que
        # de verdad declara la opcionalidad es la categoria de blanco, y siete
        # variables la traen. Sin este segundo hecho el contrato exigia no-nulo
        # justo donde el documento admite la celda vacia, y marcaba cuatro de cada
        # cinco filas limpias -1863 detecciones falsas sobre 2000 filas- con lo que
        # la precision de L3 habria medido la convencion de blancos del DANE.
        propiedad["required"] = variable.invalidos == 0 and not _blanco_declarado(variable)
        opciones: dict = {}
        # Una columna que el documento declara opcional no recibe dominio. No es
        # una concesion: `regex_match`, que es la unica forma en que el generador
        # nativo sabe expresar un dominio, **marca el nulo como fallo** -verificado
        # ejecutando-, de modo que el dominio y la opcionalidad se contradicen en
        # la misma columna. Entre las dos manda la opcionalidad, porque es la que
        # el documento declara; el dominio de esas siete columnas queda fuera del
        # alcance de L3 y asi se reporta, que es un hecho sobre lo que un contrato
        # estructural alcanza y no un defecto de este.
        if not propiedad["required"]:
            propiedades.append(propiedad)
            continue
        if variable.ancho:
            opciones["maxLength"] = variable.ancho
        if variable.tipo == "numeric" and variable.rango:
            opciones["pattern"] = patron_de_rango(*variable.rango)
        elif variable.categorias and len(variable.categorias) <= max_dominio:
            opciones["pattern"] = patron_de_dominio(
                codigo
                for codigo, _ in variable.categorias
                # El codigo de blanco no es un valor del dominio: es la ausencia
                # de valor, y la expresa `required`.
                if codigo.strip() not in CODIGOS_DE_BLANCO
            )
        elif variable.tipo == "numeric":
            opciones["pattern"] = rf"^\d{{1,{variable.ancho or 9}}}$"
        if opciones:
            propiedad["logicalTypeOptions"] = opciones
        propiedades.append(propiedad)

    return {
        "apiVersion": "v3.1.0",
        "kind": "DataContract",
        "id": f"urn:dcgov:{nombre}:metadatos",
        "version": "2.0.0",
        "status": "draft",
        "name": f"{nombre} (metadatos estructurales del DDI)",
        "description": {
            "purpose": (
                "Linea base L3: lo que del documento instrumental se extrae sin leerlo. "
                "Tipos, anchos, rangos validos y listas de codigos; ninguna definicion en prosa."
            )
        },
        "schema": [{"name": nombre, "physicalType": "table", "properties": propiedades}],
    }
