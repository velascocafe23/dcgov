"""Registro de la taxonomia para EEVV Nacimientos 2023 (DANE).

ESTADO: 1.0.0rc1. Los catorce tipos provienen del spike y aqui quedan migrados
al marco facetado, con predicado ejecutable, ejemplo y contraejemplo. Falta lo
unico que no se puede escribir sin el codebook: la procedencia documental de
cada tipo y el manifiesto de variables recorridas. Mientras eso falte, la
version lleva sufijo `rc` y `verificar_registro` lo admite; al quitar el sufijo,
la compuerta exige `Fuente` en los catorce y falla si alguno esta pendiente.

Convencion de codificacion (EEVV): las variables son categoricas y los codigos
9, 99 y 999 significan "sin informacion". Nunca cuentan como fallo: los
predicados devuelven None sobre ellos.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

from dcgov.taxonomy import (
    Alcance,
    CasoLegitimo,
    Celda,
    Dimension,
    EstadoCelda,
    Procedencia,
    Registro,
    TipoFallo,
    registrar_contexto_prueba,
)

VERSION = "1.0.0rc1"

CODIGOS_FALTANTES: Dict[str, set] = {
    "PESO_NAC": {9}, "TALLA_NAC": {9},
    "T_GES": {6, 9}, "T_GES_AGRU_CIE": {6, 9},
    "EDAD_MADRE": {99}, "NIV_EDUM": {99}, "ULTCURMAD": {99},
    "N_HIJOSV": {99}, "N_EMB": {99},
    "APGAR1": {99}, "APGAR2": {99}, "NUMCONSUL": {99},
    "ATEN_PAR": {9}, "SIT_PARTO": {9}, "AREANAC": {9},
    "TIPO_PARTO": {4, 9}, "MUL_PARTO": {9},
    "SEG_SOCIAL": {9}, "IDCLASADMI": {9},
    "EDAD_PADRE": {999},
}

DOMINIO_SEXO = {1, 2, 3}

# T_GES:          1 <22 | 2 22-27 | 3 28-37 | 4 38-41 | 5 42+
# T_GES_AGRU_CIE: 1 <22 | 2 22-27 | 3 28-36 | 4 37-41 | 5 42+
# Los cortes difieren: la semana 37 cae en T_GES=3 pero en CIE=4, de modo que
# (3,4) es legitimo y cualquier otro par cruzado no lo es.
PARES_GES_VALIDOS = {(1, 1), (2, 2), (3, 3), (3, 4), (4, 4), (5, 5)}

# Parametros cuya fundamentacion documental esta pendiente. Se aislan aqui para
# que la revision del codebook sea una edicion de constantes y no de predicados.
UMBRAL_CONSULTAS_PRETERMINO_EXTREMO = 18
UMBRAL_PARIDAD_EDAD_TEMPRANA = 6
UMBRAL_APGAR1_NORMAL = 8
UMBRAL_APGAR2_CRITICO = 2
NIVELES_POSGRADO = {11, 12}


def _v(fila, campo) -> Optional[object]:
    """Valor evaluable del campo, o None si falta o codifica 'sin informacion'."""
    if campo not in fila:
        return None
    val = fila[campo]
    if val is None:
        return None
    try:
        num = int(val)
    except (TypeError, ValueError):
        return val
    if num in CODIGOS_FALTANTES.get(campo, set()):
        return None
    return num


def _todos(fila, *campos) -> Optional[Tuple]:
    vals = tuple(_v(fila, c) for c in campos)
    return None if any(v is None for v in vals) else vals


# --------------------------------------------------------------------------
# Bloque A: fallos estructurales. Control del experimento.
# Son los que un inductor de reglas SI debe ver. Si no los ve, el problema no
# es la procedencia sino la herramienta, y el experimento no mide lo que dice.
# --------------------------------------------------------------------------

A1 = TipoFallo(
    id="A1_nulo_campo_obligatorio",
    nombre="Nulo en campo obligatorio",
    definicion=(
        "El campo declarado obligatorio en el contrato aparece ausente o nulo. "
        "Se distingue del codigo de 'sin informacion', que es un valor valido y "
        "documentado del dominio."
    ),
    procedencia=Procedencia.DISTRIBUCION,
    alcance=Alcance.UNIVARIADO,
    dimensiones=(Dimension.COMPLETITUD,),
    campos=("PESO_NAC",),
    predicado_fila=lambda f, ctx: "PESO_NAC" in f and f["PESO_NAC"] is None,
    ejemplo={"PESO_NAC": None},
    contraejemplos=({"PESO_NAC": 9}, {"PESO_NAC": 5}),
    nota="El contraejemplo PESO_NAC=9 es la distincion que mas errores de medicion produce.",
)

A2 = TipoFallo(
    id="A2_valor_fuera_de_dominio",
    nombre="Valor fuera del dominio observado",
    definicion="El valor no pertenece al conjunto de categorias admitidas para el campo.",
    procedencia=Procedencia.DISTRIBUCION,
    alcance=Alcance.UNIVARIADO,
    dimensiones=(Dimension.VALIDEZ,),
    campos=("SEXO",),
    predicado_fila=lambda f, ctx: (
        None if _v(f, "SEXO") is None else _v(f, "SEXO") not in DOMINIO_SEXO
    ),
    ejemplo={"SEXO": 7},
    contraejemplos=({"SEXO": 1}, {"SEXO": 3}),
    nota=(
        "Granularidad pendiente de decision: el dominio observado y el dominio "
        "declarado en el codebook coinciden solo si la ventana de referencia "
        "contiene todas las categorias validas. Una categoria valida pero rara "
        "ausente de la ventana se marca como invalida, y ese es el mecanismo que "
        "produjo los falsos positivos del perfilador en el spike. Si se separan, "
        "el segundo tipo pertenece a P1xA0."
    ),
)

A3 = TipoFallo(
    id="A3_tipo_incorrecto",
    nombre="Tipo de dato incorrecto",
    definicion="El valor no admite la conversion al tipo declarado para el campo.",
    procedencia=Procedencia.DISTRIBUCION,
    alcance=Alcance.UNIVARIADO,
    dimensiones=(Dimension.VALIDEZ,),
    campos=("EDAD_MADRE",),
    predicado_fila=lambda f, ctx: _es_no_entero(f.get("EDAD_MADRE")),
    ejemplo={"EDAD_MADRE": "N/D"},
    contraejemplos=({"EDAD_MADRE": 3}, {"EDAD_MADRE": 99}),
)


def _es_no_entero(val) -> Optional[bool]:
    if val is None:
        return None
    try:
        int(val)
        return False
    except (TypeError, ValueError):
        return True


def _duplicados_exactos(filas: Sequence, ctx) -> List[int]:
    vistos: Dict[Tuple, int] = {}
    repetidas: List[int] = []
    for i, f in enumerate(filas):
        clave = tuple(sorted((k, str(v)) for k, v in f.items() if k != "ID_FILA"))
        if clave in vistos:
            repetidas.append(i)
        else:
            vistos[clave] = i
    return repetidas


A4 = TipoFallo(
    id="A4_duplicado_exacto",
    nombre="Registro duplicado exacto",
    definicion="Dos o mas filas coinciden en todos los campos sustantivos.",
    procedencia=Procedencia.DISTRIBUCION,
    alcance=Alcance.INTRATABLA,
    dimensiones=(Dimension.UNICIDAD,),
    campos=("*",),
    predicado_tabla=_duplicados_exactos,
    ejemplo={"_filas": [{"SEXO": 1, "PESO_NAC": 5}, {"SEXO": 1, "PESO_NAC": 5}]},
    contraejemplos=({"_filas": [{"SEXO": 1, "PESO_NAC": 5}, {"SEXO": 2, "PESO_NAC": 5}]},),
)

# --------------------------------------------------------------------------
# Bloque B: fallos semanticos. Objeto de la tesis.
# --------------------------------------------------------------------------


def _b1(f, ctx) -> Optional[bool]:
    catalogo = ctx.get("divipola")
    if catalogo is None:
        return None
    par = _todos(f, "COD_DPTO", "COD_MUNIC")
    return None if par is None else par not in catalogo


B1 = TipoFallo(
    id="B1_divipola_par_inexistente",
    nombre="Par departamento-municipio inexistente",
    definicion=(
        "La combinacion de codigo de departamento y codigo de municipio no "
        "corresponde a una entidad territorial vigente segun DIVIPOLA. Cada "
        "codigo por separado puede ser valido."
    ),
    procedencia=Procedencia.CATALOGO_EXTERNO,
    alcance=Alcance.REFERENCIAL,
    dimensiones=(Dimension.VALIDEZ, Dimension.CONSISTENCIA),
    campos=("COD_DPTO", "COD_MUNIC"),
    predicado_fila=_b1,
    requiere_contexto=("divipola",),
    ejemplo={"COD_DPTO": 8, "COD_MUNIC": 1},
    contraejemplos=({"COD_DPTO": 5, "COD_MUNIC": 1},),
    nota=(
        "En el spike el catalogo se aproximo con los pares observados en el "
        "universo 2023. Para la tesis debe reemplazarse por DIVIPOLA oficial y "
        "reportarse la diferencia: es un caso donde la aproximacion "
        "observacional y la autoridad externa no coinciden."
    ),
)


def _b2(f, ctx) -> Optional[bool]:
    par = _todos(f, "SEG_SOCIAL", "IDCLASADMI")
    if par is None:
        return None
    regimen, admin = par
    return regimen == 1 and admin == 2


B2 = TipoFallo(
    id="B2_regimen_vs_administradora",
    nombre="Regimen declarado incompatible con la administradora",
    definicion=(
        "El regimen de afiliacion declarado y la clase de administradora "
        "registrada pertenecen a subsistemas excluyentes entre si."
    ),
    procedencia=Procedencia.DEFINICION_VARIABLE,
    alcance=Alcance.INTRAFILA,
    dimensiones=(Dimension.CONSISTENCIA,),
    campos=("SEG_SOCIAL", "IDCLASADMI"),
    predicado_fila=_b2,
    ejemplo={"SEG_SOCIAL": 1, "IDCLASADMI": 2},
    contraejemplos=({"SEG_SOCIAL": 1, "IDCLASADMI": 1}, {"SEG_SOCIAL": 2, "IDCLASADMI": 2}),
)


def _b3(f, ctx) -> Optional[bool]:
    par = _todos(f, "T_GES", "T_GES_AGRU_CIE")
    return None if par is None else par not in PARES_GES_VALIDOS


B3 = TipoFallo(
    id="B3_ges_doble_codificacion",
    nombre="Doble codificacion de gestacion inconsistente",
    definicion=(
        "Las dos codificaciones del mismo hecho, tiempo de gestacion, se "
        "contradicen. Sus puntos de corte no son identicos, de modo que la "
        "correspondencia admisible no es la identidad: el par (3,4) es legitimo "
        "y corresponde a la semana 37."
    ),
    procedencia=Procedencia.DEFINICIONES_CRUZADAS,
    alcance=Alcance.INTRAFILA,
    dimensiones=(Dimension.CONSISTENCIA, Dimension.EXACTITUD),
    campos=("T_GES", "T_GES_AGRU_CIE"),
    predicado_fila=_b3,
    ejemplo={"T_GES": 3, "T_GES_AGRU_CIE": 1},
    contraejemplos=({"T_GES": 3, "T_GES_AGRU_CIE": 4}, {"T_GES": 4, "T_GES_AGRU_CIE": 4}),
    nota="Tipo testigo de P3: exige leer dos definiciones distintas y advertir que designan el mismo hecho.",
)


def _b4(f, ctx) -> Optional[bool]:
    par = _todos(f, "T_GES", "PESO_NAC")
    if par is None:
        return None
    ges, peso = par
    return ges in (1, 2) and peso == 8


B4 = TipoFallo(
    id="B4_peso_vs_gestacion",
    nombre="Peso al nacer incompatible con el tiempo de gestacion",
    definicion=(
        "El peso registrado corresponde a la categoria superior mientras el "
        "tiempo de gestacion corresponde a las categorias de prematurez extrema."
    ),
    procedencia=Procedencia.DEFINICION_VARIABLE,
    alcance=Alcance.INTRAFILA,
    dimensiones=(Dimension.EXACTITUD, Dimension.CONSISTENCIA),
    campos=("T_GES", "PESO_NAC"),
    predicado_fila=_b4,
    ejemplo={"T_GES": 1, "PESO_NAC": 8},
    contraejemplos=({"T_GES": 5, "PESO_NAC": 8}, {"T_GES": 1, "PESO_NAC": 1}),
    nota="FUNDAMENTACION PENDIENTE: el codebook define los codigos, no la incompatibilidad.",
)


def _b5(f, ctx) -> Optional[bool]:
    par = _todos(f, "T_GES", "NUMCONSUL")
    if par is None:
        return None
    ges, consultas = par
    return ges == 1 and consultas >= UMBRAL_CONSULTAS_PRETERMINO_EXTREMO


B5 = TipoFallo(
    id="B5_controles_vs_gestacion",
    nombre="Controles prenatales incompatibles con la duracion de la gestacion",
    definicion=(
        "El numero de controles prenatales excede el maximo materialmente "
        "posible en el tiempo de gestacion declarado."
    ),
    procedencia=Procedencia.DEFINICION_VARIABLE,
    alcance=Alcance.INTRAFILA,
    dimensiones=(Dimension.EXACTITUD,),
    campos=("T_GES", "NUMCONSUL"),
    predicado_fila=_b5,
    ejemplo={"T_GES": 1, "NUMCONSUL": 20},
    contraejemplos=({"T_GES": 4, "NUMCONSUL": 20}, {"T_GES": 1, "NUMCONSUL": 3}),
    nota="FUNDAMENTACION PENDIENTE: el umbral es un parametro sin respaldo documental todavia.",
)


def _b6(f, ctx) -> Optional[bool]:
    vals = _todos(f, "TIPO_PARTO", "ATEN_PAR", "SIT_PARTO")
    if vals is None:
        return None
    tipo, aten, sitio = vals
    return tipo == 2 and aten == 5 and sitio == 2


B6 = TipoFallo(
    id="B6_cesarea_partera_domicilio",
    nombre="Cesarea atendida por partera en domicilio",
    definicion=(
        "Se declara un procedimiento quirurgico junto a un tipo de atendiente y "
        "un sitio de ocurrencia que lo excluyen."
    ),
    procedencia=Procedencia.DEFINICION_VARIABLE,
    alcance=Alcance.INTRAFILA,
    dimensiones=(Dimension.CONSISTENCIA,),
    campos=("TIPO_PARTO", "ATEN_PAR", "SIT_PARTO"),
    predicado_fila=_b6,
    ejemplo={"TIPO_PARTO": 2, "ATEN_PAR": 5, "SIT_PARTO": 2},
    contraejemplos=(
        {"TIPO_PARTO": 1, "ATEN_PAR": 5, "SIT_PARTO": 2},
        {"TIPO_PARTO": 2, "ATEN_PAR": 1, "SIT_PARTO": 1},
    ),
)


def _b7(f, ctx) -> Optional[bool]:
    par = _todos(f, "EDAD_MADRE", "N_HIJOSV")
    if par is None:
        return None
    edad, hijos = par
    return edad in (1, 2) and hijos >= UMBRAL_PARIDAD_EDAD_TEMPRANA


B7 = TipoFallo(
    id="B7_paridad_vs_edad",
    nombre="Paridad incompatible con el grupo de edad de la madre",
    definicion=(
        "El numero de hijos nacidos vivos excede lo materialmente posible para "
        "el grupo de edad declarado."
    ),
    procedencia=Procedencia.DEFINICION_VARIABLE,
    alcance=Alcance.INTRAFILA,
    dimensiones=(Dimension.EXACTITUD,),
    campos=("EDAD_MADRE", "N_HIJOSV"),
    predicado_fila=_b7,
    ejemplo={"EDAD_MADRE": 1, "N_HIJOSV": 8},
    contraejemplos=({"EDAD_MADRE": 9, "N_HIJOSV": 12}, {"EDAD_MADRE": 1, "N_HIJOSV": 1}),
    nota="FUNDAMENTACION PENDIENTE: el umbral depende de la amplitud del grupo etario del instrumento.",
)


def _b8(f, ctx) -> Optional[bool]:
    par = _todos(f, "N_HIJOSV", "N_EMB")
    if par is None:
        return None
    hijos, embarazos = par
    return hijos > embarazos


B8 = TipoFallo(
    id="B8_hijos_vs_embarazos",
    nombre="Hijos nacidos vivos superan el numero de embarazos",
    definicion=(
        "El conteo de hijos nacidos vivos excede el de embarazos, relacion "
        "imposible por la definicion misma de ambas variables."
    ),
    procedencia=Procedencia.DEFINICION_VARIABLE,
    alcance=Alcance.INTRAFILA,
    dimensiones=(Dimension.CONSISTENCIA,),
    campos=("N_HIJOSV", "N_EMB"),
    predicado_fila=_b8,
    ejemplo={"N_HIJOSV": 5, "N_EMB": 2},
    contraejemplos=({"N_HIJOSV": 2, "N_EMB": 5}, {"N_HIJOSV": 3, "N_EMB": 3}),
    nota="Caso minimo de P1: la regla se deriva de la definicion, sin conocimiento clinico.",
)


def _b9(f, ctx) -> Optional[bool]:
    par = _todos(f, "EDAD_MADRE", "NIV_EDUM")
    if par is None:
        return None
    edad, nivel = par
    return edad == 1 and nivel in NIVELES_POSGRADO


B9 = TipoFallo(
    id="B9_educacion_vs_edad",
    nombre="Nivel educativo incompatible con el grupo de edad",
    definicion=(
        "El nivel educativo alcanzado requiere una cantidad de anos de estudio "
        "superior a la edad declarada de la madre."
    ),
    procedencia=Procedencia.DEFINICION_VARIABLE,
    alcance=Alcance.INTRAFILA,
    dimensiones=(Dimension.EXACTITUD,),
    campos=("EDAD_MADRE", "NIV_EDUM"),
    predicado_fila=_b9,
    ejemplo={"EDAD_MADRE": 1, "NIV_EDUM": 12},
    contraejemplos=({"EDAD_MADRE": 6, "NIV_EDUM": 12}, {"EDAD_MADRE": 1, "NIV_EDUM": 3}),
)


def _b10(f, ctx) -> Optional[bool]:
    par = _todos(f, "APGAR1", "APGAR2")
    if par is None:
        return None
    a1, a2 = par
    return a1 >= UMBRAL_APGAR1_NORMAL and a2 <= UMBRAL_APGAR2_CRITICO


B10 = TipoFallo(
    id="B10_apgar_caida_implausible",
    nombre="Caida implausible del Apgar entre el primer y el quinto minuto",
    definicion=(
        "El indice del quinto minuto cae a valores criticos partiendo de un "
        "valor normal al primer minuto, trayectoria contraria a la evolucion "
        "esperada del indicador."
    ),
    procedencia=Procedencia.DEFINICION_VARIABLE,
    alcance=Alcance.INTRAFILA,
    dimensiones=(Dimension.EXACTITUD,),
    campos=("APGAR1", "APGAR2"),
    predicado_fila=_b10,
    ejemplo={"APGAR1": 9, "APGAR2": 1},
    contraejemplos=({"APGAR1": 3, "APGAR2": 9}, {"APGAR1": 9, "APGAR2": 10}),
    nota="FUNDAMENTACION PENDIENTE: la direccionalidad esperada es conocimiento clinico, no del codebook.",
)

TIPOS: Tuple[TipoFallo, ...] = (A1, A2, A3, A4, B1, B2, B3, B4, B5, B6, B7, B8, B9, B10)

# --------------------------------------------------------------------------
# Bloque C: casos legitimos. Definen el falso positivo por tipo.
# --------------------------------------------------------------------------

CASOS_LEGITIMOS: Tuple[CasoLegitimo, ...] = (
    CasoLegitimo(
        id="C1_madre_mayor_primeriza",
        nombre="Madre en grupo etario alto con un solo hijo",
        descripcion="Primer parto en edad avanzada. Raro, plenamente valido.",
        ejemplo={"EDAD_MADRE": 9, "N_HIJOSV": 1, "N_EMB": 1, "NIV_EDUM": 12},
        tipos_que_no_debe_disparar=("B7_paridad_vs_edad", "B8_hijos_vs_embarazos", "B9_educacion_vs_edad"),
    ),
    CasoLegitimo(
        id="C2_macrosomia_postermino",
        nombre="Macrosomia en gestacion postermino",
        descripcion="Peso en la categoria superior con gestacion de 42 semanas o mas.",
        ejemplo={"PESO_NAC": 8, "T_GES": 5, "T_GES_AGRU_CIE": 5},
        tipos_que_no_debe_disparar=("B4_peso_vs_gestacion", "B3_ges_doble_codificacion"),
    ),
    CasoLegitimo(
        id="C3_partera_rural_domicilio",
        nombre="Parto atendido por partera en domicilio rural",
        descripcion=(
            "Configuracion frecuente en zonas rurales dispersas. Es el caso que "
            "el perfilador marco masivamente como defectuoso en el spike."
        ),
        ejemplo={"TIPO_PARTO": 1, "ATEN_PAR": 5, "SIT_PARTO": 2, "AREANAC": 3},
        tipos_que_no_debe_disparar=("B6_cesarea_partera_domicilio",),
    ),
    CasoLegitimo(
        id="C4_prematuro_extremo",
        nombre="Prematuro extremo de bajo peso",
        descripcion="Gestacion menor a 22 semanas con peso en la categoria inferior.",
        ejemplo={"T_GES": 1, "T_GES_AGRU_CIE": 1, "PESO_NAC": 1, "NUMCONSUL": 2},
        tipos_que_no_debe_disparar=(
            "B4_peso_vs_gestacion",
            "B5_controles_vs_gestacion",
            "B3_ges_doble_codificacion",
        ),
    ),
    CasoLegitimo(
        id="C5_alta_paridad_edad_alta",
        nombre="Alta paridad en grupo etario alto",
        descripcion="Doce hijos nacidos vivos sobre catorce embarazos.",
        ejemplo={"EDAD_MADRE": 8, "N_HIJOSV": 12, "N_EMB": 14},
        tipos_que_no_debe_disparar=("B7_paridad_vs_edad", "B8_hijos_vs_embarazos"),
    ),
    CasoLegitimo(
        id="C6_posgrado_edad_alta",
        nombre="Nivel de posgrado en grupo etario alto",
        descripcion="Doctorado declarado por madre en grupo etario compatible.",
        ejemplo={"EDAD_MADRE": 7, "NIV_EDUM": 12},
        tipos_que_no_debe_disparar=("B9_educacion_vs_edad",),
    ),
)

# --------------------------------------------------------------------------
# Cierre facetado: Procedencia x Alcance, 20 celdas, todas declaradas.
# Una celda vacia justificada es un hallazgo. Varias de estas son, de hecho,
# el trabajo de sesiones posteriores o candidatos de trabajo futuro.
# --------------------------------------------------------------------------

P, A = Procedencia, Alcance
POB, VAC, IMP = EstadoCelda.POBLADA, EstadoCelda.VACIA_JUSTIFICADA, EstadoCelda.IMPOSIBLE

CIERRE = {
    (P.DISTRIBUCION, A.UNIVARIADO): Celda(POB),
    (P.DISTRIBUCION, A.INTRAFILA): Celda(
        VAC,
        "Reglas multivariadas inducidas de correlaciones observadas. Fuera del "
        "arnes: ninguno de los perfiladores evaluados las genera, y sin "
        "herramienta que las produzca la celda no es medible.",
    ),
    (P.DISTRIBUCION, A.INTRATABLA): Celda(POB),
    (P.DISTRIBUCION, A.REFERENCIAL): Celda(
        VAC,
        "Aproximacion observacional a un catalogo, es decir, tomar por valido lo "
        "que aparece en el universo. Es lo que hizo el inyector del spike con "
        "DIVIPOLA. No se registra como tipo porque no es un fallo sino un "
        "sustituto imperfecto de B1; su diferencia con el catalogo oficial se "
        "reporta como limitacion.",
    ),
    (P.DISTRIBUCION, A.TEMPORAL): Celda(
        VAC,
        "Deriva de distribucion. Corresponde a la capa de observabilidad activa "
        "(KS, Chi-cuadrado, PSI, Wasserstein) y no al arnes de inyeccion, porque "
        "no se manifiesta en una fila sino entre cargas.",
    ),
    (P.DEFINICION_VARIABLE, A.UNIVARIADO): Celda(
        VAC,
        "Valor fuera del dominio declarado en el codebook, distinto del dominio "
        "observado de A2. Pendiente de decision de granularidad: separarlo hace "
        "visible el mecanismo del falso positivo del perfilador.",
    ),
    (P.DEFINICION_VARIABLE, A.INTRAFILA): Celda(POB),
    (P.DEFINICION_VARIABLE, A.INTRATABLA): Celda(
        VAC,
        "Unicidad sobre una llave declarada por el instrumento. El certificado "
        "de nacido vivo no expone en los microdatos un identificador unico "
        "utilizable, de modo que la celda queda vacia por caracteristica de la "
        "fuente y no por omision.",
    ),
    (P.DEFINICION_VARIABLE, A.REFERENCIAL): Celda(
        IMP,
        "Vacia por definicion: si el predicado contrasta contra una autoridad "
        "externa, la procedencia deja de ser la definicion de la variable.",
    ),
    (P.DEFINICION_VARIABLE, A.TEMPORAL): Celda(
        VAC,
        "Variables que el instrumento declara monotonas o acumulativas entre "
        "periodos. No aplica a una carga anual unica.",
    ),
    (P.CATALOGO_EXTERNO, A.UNIVARIADO): Celda(
        VAC,
        "Pertenencia de un solo campo a un catalogo. Subsumido por B1, que es "
        "estrictamente mas exigente al validar el par.",
    ),
    (P.CATALOGO_EXTERNO, A.INTRAFILA): Celda(
        VAC,
        "Consistencia entre campos donde el criterio proviene de un catalogo sin "
        "contrastar contra el. No se identificaron instancias en la fuente.",
    ),
    (P.CATALOGO_EXTERNO, A.INTRATABLA): Celda(
        IMP,
        "Vacia por definicion: la intervencion de un catalogo externo hace que el "
        "alcance sea referencial.",
    ),
    (P.CATALOGO_EXTERNO, A.REFERENCIAL): Celda(POB),
    (P.CATALOGO_EXTERNO, A.TEMPORAL): Celda(
        VAC,
        "Vigencia del catalogo: DIVIPOLA cambia entre anos y un codigo valido en "
        "2023 puede no serlo despues. Candidato de trabajo futuro y caso "
        "pertinente para el gobierno del cambio del contrato.",
    ),
    (P.DEFINICIONES_CRUZADAS, A.UNIVARIADO): Celda(
        IMP,
        "Vacia por definicion: confrontar dos definiciones exige al menos dos campos.",
    ),
    (P.DEFINICIONES_CRUZADAS, A.INTRAFILA): Celda(POB),
    (P.DEFINICIONES_CRUZADAS, A.INTRATABLA): Celda(
        VAC,
        "Dos definiciones del mismo hecho que se contradicen entre filas "
        "relacionadas, por ejemplo entre partos multiples de un mismo evento. "
        "MUL_PARTO no permite reconstruir el vinculo en los microdatos.",
    ),
    (P.DEFINICIONES_CRUZADAS, A.REFERENCIAL): Celda(
        VAC,
        "Una de las dos definiciones vive en un catalogo externo. No se "
        "identificaron instancias en la fuente.",
    ),
    (P.DEFINICIONES_CRUZADAS, A.TEMPORAL): Celda(
        VAC,
        "Recodificacion del instrumento entre versiones: el mismo hecho cambia "
        "de codificacion entre anos. Es el caso de mayor interes para la sesion "
        "de ciclo de vida del contrato y queda anotado como trabajo futuro.",
    ),
}

REGISTRO = Registro(
    dominio="DANE EEVV Nacimientos 2023",
    version=VERSION,
    tipos=TIPOS,
    casos_legitimos=CASOS_LEGITIMOS,
    cierre=CIERRE,
    variables_revisadas=(),  # pendiente: manifiesto de recorrido del codebook
    fuentes_recorridas=(),
    notas="Migracion de los tipos del spike al marco facetado. Procedencia documental pendiente.",
)

# Catalogo minimo para que la compuerta pueda ejecutar los predicados
# referenciales sin descargar DIVIPOLA.
registrar_contexto_prueba(divipola={(5, 1), (5, 88), (11, 1)})
