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

from collections.abc import Sequence
from dataclasses import replace
from datetime import datetime

from dcgov.taxonomy import (
    Alcance,
    CasoLegitimo,
    Celda,
    Dimension,
    EstadoCelda,
    FormaFallo,
    Fuente,
    Instancia,
    Procedencia,
    Registro,
    registrar_contexto_prueba,
)

VERSION = "1.1.0rc1"

CODIGOS_FALTANTES: dict[str, set] = {
    # DDI COL-DANE-EEVV-2023. "Ignorado" y "Sin informacion" son categorias
    # documentadas y distintas entre si; ninguna es un fallo.
    "peso_nac": {9},
    "talla_nac": {9},
    "t_ges": {6, 9},
    "t_ges_agru_cie": {6, 9},
    "edad_madre": {99},
    "niv_edum": {99},
    "ultcurmad": {99},
    "n_hijosv": {99},
    "n_emb": {99},
    "apgar1": {99},
    "apgar2": {99},
    "numconsul": {99},
    "aten_par": {9},
    "sit_parto": {9},
    "areanac": {9},
    "tipo_parto": {4, 9},
    "mul_parto": {9},
    "seg_social": {9},
    "idclasadmi": {9},
    "idhemoclas": {9},
    "edad_padre": {999},
    # sexo NO declara codigo de faltante: su dominio es {1, 2, 3} y nada mas.
}

FUENTE_DDI = dict(
    documento="DDI COL-DANE-EEVV-2023, codeBook v1.2.2 (fichero F35, nac2023)",
    version="metadato 2025-09-12; ficha modificada 2025-09-16",
    fecha_consulta="2026-09-02",
)


def _f(localizador: str, cita: str = "") -> Fuente:
    return Fuente(localizador=localizador, cita=cita, **FUENTE_DDI)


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
MAX_CONSULTAS_DOCUMENTADO = 25  # DDI: numconsul admite 00-25 y 99
UMBRAL_APGAR1_NORMAL = 8
UMBRAL_APGAR2_CRITICO = 2
NIVELES_POSGRADO = {11, 12}


def _v(fila, campo) -> object | None:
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


def _todos(fila, *campos) -> tuple | None:
    vals = tuple(_v(fila, c) for c in campos)
    return None if any(v is None for v in vals) else vals


# --------------------------------------------------------------------------
# Bloque A: fallos estructurales. Control del experimento.
# Son los que un inductor de reglas SI debe ver. Si no los ve, el problema no
# es la procedencia sino la herramienta, y el experimento no mide lo que dice.
# --------------------------------------------------------------------------

A1 = Instancia(
    id="A1_nulo_campo_obligatorio",
    fuente=_f("var V1786 peso_nac, catgry 1-9", 'codigo 9 = "Sin informacion"'),
    nombre="Nulo en campo obligatorio",
    definicion=(
        "El campo declarado obligatorio en el contrato aparece ausente o nulo. "
        "Se distingue del codigo de 'sin informacion', que es un valor valido y "
        "documentado del dominio."
    ),
    campos=("peso_nac",),
    predicado_fila=lambda f, ctx: "peso_nac" in f and f["peso_nac"] is None,
    ejemplo={"peso_nac": None},
    contraejemplos=({"peso_nac": 9}, {"peso_nac": 5}),
    nota="El contraejemplo PESO_NAC=9 es la distincion que mas errores de medicion produce.",
)

A2 = Instancia(
    id="A2_valor_fuera_de_dominio",
    fuente=_f("var V1785 sexo, catgry 1-3", "1 Masculino, 2 Femenino, 3 Indeterminado"),
    nombre="Valor fuera del dominio observado",
    definicion="El valor no pertenece al conjunto de categorias admitidas para el campo.",
    campos=("sexo",),
    predicado_fila=lambda f, ctx: None if _v(f, "sexo") is None else _v(f, "sexo") not in DOMINIO_SEXO,
    ejemplo={"sexo": 7},
    contraejemplos=({"sexo": 1}, {"sexo": 3}),
    nota=(
        "Granularidad pendiente de decision: el dominio observado y el dominio "
        "declarado en el codebook coinciden solo si la ventana de referencia "
        "contiene todas las categorias validas. Una categoria valida pero rara "
        "ausente de la ventana se marca como invalida, y ese es el mecanismo que "
        "produjo los falsos positivos del perfilador en el spike. Si se separan, "
        "el segundo tipo pertenece a P1xA0."
    ),
)

A3 = Instancia(
    id="A3_tipo_incorrecto",
    fuente=_f("var V1801 edad_madre, varFormat discrete", ""),
    nombre="Tipo de dato incorrecto",
    definicion="El valor no admite la conversion al tipo declarado para el campo.",
    campos=("edad_madre",),
    predicado_fila=lambda f, ctx: _es_no_entero(f.get("edad_madre")),
    ejemplo={"edad_madre": "N/D"},
    contraejemplos=({"edad_madre": 3}, {"edad_madre": 99}),
)


def _es_no_entero(val) -> bool | None:
    if val is None:
        return None
    try:
        int(val)
        return False
    except (TypeError, ValueError):
        return True


def _duplicados_exactos(filas: Sequence, ctx) -> list[int]:
    vistos: dict[tuple, int] = {}
    repetidas: list[int] = []
    for i, f in enumerate(filas):
        clave = tuple(sorted((k, str(v)) for k, v in f.items() if k != "id_fila"))
        if clave in vistos:
            repetidas.append(i)
        else:
            vistos[clave] = i
    return repetidas


A4 = Instancia(
    id="A4_duplicado_exacto",
    fuente=_f("fileDscr F35 nac2023, 39 variables, 515.549 registros", ""),
    nombre="Registro duplicado exacto",
    definicion="Dos o mas filas coinciden en todos los campos sustantivos.",
    campos=("*",),
    predicado_tabla=_duplicados_exactos,
    ejemplo={"_filas": [{"sexo": 1, "peso_nac": 5}, {"sexo": 1, "peso_nac": 5}]},
    contraejemplos=({"_filas": [{"sexo": 1, "peso_nac": 5}, {"sexo": 2, "peso_nac": 5}]},),
    nota=(
        "En esta fuente la instancia sirve como control del arnes, no como "
        "evidencia de entidades repetidas. Sin identificador, dos nacimientos "
        "distintos pueden coincidir en las 39 variables categoricas. El censo de "
        "la sesion 3 hallo 22 duplicados nativos en 50.001 registros con 24,7 "
        "campos sin informacion en promedio, frente a 3,6 en la muestra: son "
        "registros casi vacios que coinciden por escasez de contenido. Las copias "
        "que inyecta E09 si son duplicados verdaderos."
    ),
)

# --------------------------------------------------------------------------
# Bloque B: fallos semanticos. Objeto de la tesis.
# --------------------------------------------------------------------------


def _b1(f, ctx) -> bool | None:
    catalogo = ctx.get("divipola")
    if catalogo is None:
        return None
    par = _todos(f, "cod_dpto", "cod_munic")
    return None if par is None else par not in catalogo


B1 = Instancia(
    id="B1_divipola_par_inexistente",
    fuente=_f(
        "var V1780 cod_dpto y V1781 cod_munic",
        "codigo segun la Division Politico-Administrativa del DANE",
    ),
    nombre="Par departamento-municipio inexistente",
    definicion=(
        "La combinacion de codigo de departamento y codigo de municipio no "
        "corresponde a una entidad territorial vigente segun DIVIPOLA. Cada "
        "codigo por separado puede ser valido."
    ),
    campos=("cod_dpto", "cod_munic"),
    predicado_fila=_b1,
    requiere_contexto=("divipola",),
    ejemplo={"cod_dpto": 8, "cod_munic": 1},
    contraejemplos=({"cod_dpto": 5, "cod_munic": 1},),
    nota=(
        "En el spike el catalogo se aproximo con los pares observados en el "
        "universo 2023. Para la tesis debe reemplazarse por DIVIPOLA oficial y "
        "reportarse la diferencia: es un caso donde la aproximacion "
        "observacional y la autoridad externa no coinciden."
    ),
)


def _b2(f, ctx) -> bool | None:
    par = _todos(f, "seg_social", "idclasadmi")
    if par is None:
        return None
    regimen, admin = par
    return regimen == 1 and admin == 2


B2 = Instancia(
    id="B2_regimen_vs_administradora",
    fuente=_f(
        "var V1812 seg_social catgry 1-5; var V1813 idclasadmi catgry 1-5",
        "1 Contributivo frente a 2 Entidad promotora de salud - Subsidiado",
    ),
    nombre="Régimen declarado incompatible con la administradora",
    definicion=(
        "El regimen de afiliacion declarado y la clase de administradora "
        "registrada pertenecen a subsistemas excluyentes entre si."
    ),
    campos=("seg_social", "idclasadmi"),
    predicado_fila=_b2,
    ejemplo={"seg_social": 1, "idclasadmi": 2},
    contraejemplos=({"seg_social": 1, "idclasadmi": 1}, {"seg_social": 2, "idclasadmi": 2}),
)


def _b3(f, ctx) -> bool | None:
    par = _todos(f, "t_ges", "t_ges_agru_cie")
    return None if par is None else par not in PARES_GES_VALIDOS


B3 = Instancia(
    id="B3_ges_doble_codificacion",
    fuente=_f(
        "var V1791 t_ges catgry 1-5; var V1792 t_ges_agru_cie catgry 1-5",
        "t_ges 3 = De 28 a 37; t_ges_agru_cie 3 = De 28 a 36, 4 = De 37 a 41",
    ),
    nombre="Doble codificación de gestación inconsistente",
    definicion=(
        "Las dos codificaciones del mismo hecho, tiempo de gestacion, se "
        "contradicen. Sus puntos de corte no son identicos, de modo que la "
        "correspondencia admisible no es la identidad: el par (3,4) es legitimo "
        "y corresponde a la semana 37."
    ),
    campos=("t_ges", "t_ges_agru_cie"),
    predicado_fila=_b3,
    ejemplo={"t_ges": 3, "t_ges_agru_cie": 1},
    contraejemplos=({"t_ges": 3, "t_ges_agru_cie": 4}, {"t_ges": 4, "t_ges_agru_cie": 4}),
    nota="Tipo testigo de P3: exige leer dos definiciones distintas y advertir que designan el mismo hecho.",
)


def _b4(f, ctx) -> bool | None:
    par = _todos(f, "t_ges", "peso_nac")
    if par is None:
        return None
    ges, peso = par
    return ges in (1, 2) and peso == 8


B4 = Instancia(
    id="B4_peso_vs_gestacion",
    nombre="Peso al nacer incompatible con el tiempo de gestación",
    definicion=(
        "El peso registrado corresponde a la categoria superior mientras el "
        "tiempo de gestacion corresponde a las categorias de prematurez extrema."
    ),
    campos=("t_ges", "peso_nac"),
    predicado_fila=_b4,
    ejemplo={"t_ges": 1, "peso_nac": 8},
    contraejemplos=({"t_ges": 5, "peso_nac": 8}, {"t_ges": 1, "peso_nac": 1}),
    nota="FUNDAMENTACION PENDIENTE: el codebook define los codigos, no la incompatibilidad.",
)


def _b5(f, ctx) -> bool | None:
    par = _todos(f, "t_ges", "numconsul")
    if par is None:
        return None
    ges, consultas = par
    return ges == 1 and consultas >= UMBRAL_CONSULTAS_PRETERMINO_EXTREMO


B5 = Instancia(
    id="B5_controles_vs_gestacion",
    nombre="Controles prenatales incompatibles con la duración de la gestación",
    definicion=(
        "El numero de controles prenatales excede el maximo materialmente "
        "posible en el tiempo de gestacion declarado."
    ),
    campos=("t_ges", "numconsul"),
    predicado_fila=_b5,
    ejemplo={"t_ges": 1, "numconsul": 20},
    contraejemplos=({"t_ges": 4, "numconsul": 20}, {"t_ges": 1, "numconsul": 3}),
    nota="FUNDAMENTACION PENDIENTE: el umbral es un parametro sin respaldo documental todavia.",
)


def _b6(f, ctx) -> bool | None:
    vals = _todos(f, "tipo_parto", "aten_par", "sit_parto")
    if vals is None:
        return None
    tipo, aten, sitio = vals
    return tipo == 2 and aten == 5 and sitio == 2


B6 = Instancia(
    id="B6_cesarea_partera_domicilio",
    fuente=_f("var V1794 tipo_parto; V1790 aten_par; V1783 sit_parto", "2 Cesarea, 5 Partera, 2 Domicilio"),
    nombre="Cesárea atendida por partera en domicilio",
    definicion=(
        "Se declara un procedimiento quirurgico junto a un tipo de atendiente y "
        "un sitio de ocurrencia que lo excluyen."
    ),
    campos=("tipo_parto", "aten_par", "sit_parto"),
    predicado_fila=_b6,
    ejemplo={"tipo_parto": 2, "aten_par": 5, "sit_parto": 2},
    contraejemplos=(
        {"tipo_parto": 1, "aten_par": 5, "sit_parto": 2},
        {"tipo_parto": 2, "aten_par": 1, "sit_parto": 1},
    ),
)


def _b7(f, ctx) -> bool | None:
    par = _todos(f, "edad_madre", "n_hijosv")
    if par is None:
        return None
    edad, hijos = par
    return edad in (1, 2) and hijos >= UMBRAL_PARIDAD_EDAD_TEMPRANA


B7 = Instancia(
    id="B7_paridad_vs_edad",
    nombre="Paridad incompatible con el grupo de edad de la madre",
    definicion=(
        "El numero de hijos nacidos vivos excede lo materialmente posible para el grupo de edad declarado."
    ),
    campos=("edad_madre", "n_hijosv"),
    predicado_fila=_b7,
    ejemplo={"edad_madre": 1, "n_hijosv": 8},
    contraejemplos=({"edad_madre": 9, "n_hijosv": 12}, {"edad_madre": 1, "n_hijosv": 1}),
    nota="FUNDAMENTACION PENDIENTE: el umbral depende de la amplitud del grupo etario del instrumento.",
)


MUL_PARTO_ACOTADO = {1, 2, 3}
"""Codigos de `mul_parto` con numero exacto de nacidos. El 4 es "Cuadruple o mas": no acota."""


def _b8(f, ctx) -> bool | None:
    vals = _todos(f, "n_hijosv", "n_emb", "mul_parto")
    if vals is None:
        return None
    hijos, embarazos, multiplicidad = vals
    if embarazos != 1 or multiplicidad not in MUL_PARTO_ACOTADO:
        return None
    return hijos > multiplicidad


B8 = Instancia(
    id="B8_hijos_vs_embarazos",
    fuente=_f(
        "var V1809 n_hijosv; var V1811 n_emb; var V1795 mul_parto catgry 1-4",
        "hijos nacidos vivos incluido el presente; embarazos incluido el presente; "
        "1 Simple, 2 Doble, 3 Triple, 4 Cuadruple o mas",
    ),
    nombre="Hijos nacidos vivos exceden los nacidos del único embarazo",
    definicion=(
        "En un primer embarazo todos los hijos nacidos vivos provienen del parto "
        "presente, de modo que su numero no puede superar la multiplicidad de ese "
        "parto. Solo es evaluable con n_emb = 1 y multiplicidad exacta (1 a 3)."
    ),
    campos=("n_hijosv", "n_emb", "mul_parto"),
    predicado_fila=_b8,
    ejemplo={"n_hijosv": 2, "n_emb": 1, "mul_parto": 1},
    contraejemplos=(
        {"n_hijosv": 2, "n_emb": 1, "mul_parto": 2},
        {"n_hijosv": 3, "n_emb": 2, "mul_parto": 1},
        {"n_hijosv": 5, "n_emb": 1, "mul_parto": 4},
    ),
    nota=(
        "Reformulada en la sesion 3. La version 1.0.0rc1 afirmaba n_hijosv <= n_emb "
        "'por definicion' y el censo sobre la muestra de 50.001 registros la "
        "desmintio en 615 filas (1,2 %): 438 eran partos multiples y 177 partos "
        "simples no clasificables, compatibles con embarazos multiples anteriores "
        "que el certificado no registra. La regla tenia localizador y pasaba la "
        "compuerta; era falsa porque ignoraba la multiplicidad. La version vigente "
        "solo juzga primeros embarazos, donde no hay historia previa: 37 "
        "violaciones nativas (0,18 % de 20.674 evaluables), todas (2, 1, 1). "
        "Contraejemplos: gemelos primerizos; parto simple tras gemelos; "
        "multiplicidad 4 o mas, que no acota."
    ),
)


def _b9(f, ctx) -> bool | None:
    par = _todos(f, "edad_madre", "niv_edum")
    if par is None:
        return None
    edad, nivel = par
    return edad == 1 and nivel in NIVELES_POSGRADO


B9 = Instancia(
    id="B9_educacion_vs_edad",
    fuente=_f(
        "var V1803 niv_edum catgry 01-13; var V1801 edad_madre catgry 1-9",
        "11 Maestria, 12 Doctorado; 1 = De 10-14 Anos",
    ),
    nombre="Nivel educativo incompatible con el grupo de edad",
    definicion=(
        "El nivel educativo alcanzado requiere una cantidad de anos de estudio "
        "superior a la edad declarada de la madre."
    ),
    campos=("edad_madre", "niv_edum"),
    predicado_fila=_b9,
    ejemplo={"edad_madre": 1, "niv_edum": 12},
    contraejemplos=({"edad_madre": 6, "niv_edum": 12}, {"edad_madre": 1, "niv_edum": 3}),
)


def _b10(f, ctx) -> bool | None:
    par = _todos(f, "apgar1", "apgar2")
    if par is None:
        return None
    a1, a2 = par
    return a1 >= UMBRAL_APGAR1_NORMAL and a2 <= UMBRAL_APGAR2_CRITICO


B10 = Instancia(
    id="B10_apgar_caida_implausible",
    nombre="Caída implausible del Apgar entre el primer y el quinto minuto",
    definicion=(
        "El indice del quinto minuto cae a valores criticos partiendo de un "
        "valor normal al primer minuto, trayectoria contraria a la evolucion "
        "esperada del indicador."
    ),
    campos=("apgar1", "apgar2"),
    predicado_fila=_b10,
    ejemplo={"apgar1": 9, "apgar2": 1},
    contraejemplos=({"apgar1": 3, "apgar2": 9}, {"apgar1": 9, "apgar2": 10}),
    nota="FUNDAMENTACION PENDIENTE: la direccionalidad esperada es conocimiento clinico, no del codebook.",
)

# --------------------------------------------------------------------------
# Formas: el tipo de la taxonomia. Agrupan instancias por la relacion que se
# viola, no por las columnas que intervienen. El criterio de cada forma es lo
# que responde "por que estas y no otras".
# --------------------------------------------------------------------------

F1 = FormaFallo(
    id="F1_ausencia_de_valor_obligatorio",
    nombre="Ausencia de valor en un campo obligatorio",
    definicion="El campo declarado obligatorio no trae valor.",
    criterio=(
        "Pertenece a esta forma toda regla que verifique la presencia de un "
        "valor, sin examinar cual. Se distingue de F2 en que F2 supone un valor "
        "presente y evalua su admisibilidad."
    ),
    procedencia=Procedencia.DISTRIBUCION,
    alcance=Alcance.UNIVARIADO,
    dimensiones=(Dimension.COMPLETITUD,),
    instancias=(A1,),
)

F2 = FormaFallo(
    id="F2_valor_fuera_del_dominio",
    nombre="Valor fuera del dominio admitido",
    definicion="El valor presente no pertenece al conjunto de categorias admitidas.",
    criterio=(
        "Pertenece a esta forma toda regla que confronte un valor con un "
        "conjunto enumerable de categorias admitidas para su propio campo, sin "
        "intervencion de otro campo ni de una autoridad externa."
    ),
    procedencia=Procedencia.DISTRIBUCION,
    alcance=Alcance.UNIVARIADO,
    dimensiones=(Dimension.VALIDEZ,),
    instancias=(A2,),
)

F3 = FormaFallo(
    id="F3_valor_no_convertible_al_tipo",
    nombre="Valor no convertible al tipo declarado",
    definicion="El valor no admite la conversion al tipo declarado para el campo.",
    criterio=(
        "Pertenece a esta forma toda regla cuya verificacion se agota en la "
        "representacion del valor y no en su significado."
    ),
    procedencia=Procedencia.DISTRIBUCION,
    alcance=Alcance.UNIVARIADO,
    dimensiones=(Dimension.VALIDEZ,),
    instancias=(A3,),
)

F4 = FormaFallo(
    id="F4_repeticion_indebida_de_entidad",
    nombre="Repetición indebida de una entidad",
    definicion="Una misma entidad aparece mas de una vez donde debe aparecer una sola.",
    criterio=(
        "Pertenece a esta forma toda regla que compare filas entre si buscando "
        "coincidencia total o de una llave, sin evaluar el contenido de cada fila."
    ),
    procedencia=Procedencia.DISTRIBUCION,
    alcance=Alcance.INTRATABLA,
    dimensiones=(Dimension.UNICIDAD,),
    instancias=(A4,),
)

F5 = FormaFallo(
    id="F5_combinacion_inexistente_en_catalogo",
    nombre="Combinación inexistente en un catálogo de autoridad",
    definicion=(
        "La combinacion de valores no corresponde a ninguna entrada vigente de "
        "un catalogo mantenido por una autoridad externa a la fuente."
    ),
    criterio=(
        "Pertenece a esta forma toda regla cuya verificacion exige consultar un "
        "artefacto que la fuente no contiene y que puede cambiar de vigencia con "
        "independencia de ella. Los valores por separado pueden ser validos."
    ),
    procedencia=Procedencia.CATALOGO_EXTERNO,
    alcance=Alcance.REFERENCIAL,
    dimensiones=(Dimension.VALIDEZ, Dimension.CONSISTENCIA),
    instancias=(B1,),
)

F6 = FormaFallo(
    id="F6_categorias_mutuamente_excluyentes",
    nombre="Coexistencia de categorías mutuamente excluyentes",
    definicion=(
        "Dos o mas campos declaran categorias que, por su definicion, no pueden "
        "concurrir en el mismo registro."
    ),
    criterio=(
        "Pertenece a esta forma toda regla que niegue una combinacion de valores "
        "categoricos por incompatibilidad de sus significados, sin recurrir a "
        "magnitudes, conteos ni orden temporal. La incompatibilidad se lee en las "
        "etiquetas, no se calcula."
    ),
    procedencia=Procedencia.DEFINICION_VARIABLE,
    alcance=Alcance.INTRAFILA,
    dimensiones=(Dimension.CONSISTENCIA,),
    instancias=(B2, B6),
)

F7 = FormaFallo(
    id="F7_relacion_de_contencion_entre_conteos",
    nombre="Violación de una relación de contención entre conteos",
    definicion="Un conteo excede a otro del cual es, por definicion, un subconjunto.",
    criterio=(
        "Pertenece a esta forma toda regla que compare dos conteos entre los "
        "cuales la definicion del instrumento establece contencion. Se distingue "
        "de F8 en que aqui la cota es otro conteo del mismo registro y no una "
        "ventana de tiempo."
    ),
    procedencia=Procedencia.DEFINICION_VARIABLE,
    alcance=Alcance.INTRAFILA,
    dimensiones=(Dimension.CONSISTENCIA,),
    instancias=(B8,),
)

F8 = FormaFallo(
    id="F8_conteo_excede_la_ventana_temporal",
    nombre="Conteo que excede la ventana temporal disponible",
    definicion=(
        "El numero de eventos registrado supera el maximo que la duracion declarada permite acumular."
    ),
    criterio=(
        "Pertenece a esta forma toda regla que acote un conteo de eventos por el "
        "tiempo transcurrido que otro campo declara. La cota depende de una tasa "
        "maxima de ocurrencia, y por eso su fundamentacion no se agota en el "
        "codebook: exige una fuente que establezca esa tasa."
    ),
    procedencia=Procedencia.DEFINICION_VARIABLE,
    alcance=Alcance.INTRAFILA,
    dimensiones=(Dimension.EXACTITUD,),
    instancias=(B5, B7, B9),
    nota=(
        "Agrupa consultas prenatales por semanas de gestacion, hijos por anos "
        "fertiles y anos de escolaridad por edad. Tres dominios distintos, una "
        "sola relacion."
    ),
)

F9 = FormaFallo(
    id="F9_magnitud_incompatible_con_la_duracion",
    nombre="Magnitud incompatible con la duración acumulada",
    definicion=(
        "Una magnitud que crece con el tiempo alcanza un valor que la duracion declarada no permite."
    ),
    criterio=(
        "Pertenece a esta forma toda regla que confronte una magnitud continua "
        "con una duracion mediante una relacion de crecimiento. Se distingue de "
        "F8 en que lo acotado no es un conteo de eventos sino una cantidad."
    ),
    procedencia=Procedencia.DEFINICION_VARIABLE,
    alcance=Alcance.INTRAFILA,
    dimensiones=(Dimension.EXACTITUD, Dimension.CONSISTENCIA),
    instancias=(B4,),
)

F10 = FormaFallo(
    id="F10_trayectoria_inadmisible_entre_medidas_repetidas",
    nombre="Trayectoria inadmisible entre medidas repetidas",
    definicion=(
        "Dos aplicaciones del mismo instrumento en momentos distintos describen "
        "una trayectoria que su definicion no admite."
    ),
    criterio=(
        "Pertenece a esta forma toda regla que compare medidas del mismo "
        "instrumento tomadas en momentos distintos. Se distingue de F11 en que "
        "alli hay dos codificaciones del mismo hecho y aqui una sola codificacion "
        "aplicada dos veces."
    ),
    procedencia=Procedencia.DEFINICION_VARIABLE,
    alcance=Alcance.INTRAFILA,
    dimensiones=(Dimension.EXACTITUD,),
    instancias=(B10,),
)

F11 = FormaFallo(
    id="F11_discrepancia_entre_codificaciones",
    nombre="Discrepancia entre dos codificaciones del mismo hecho",
    definicion=("Dos campos que codifican el mismo hecho con esquemas distintos se contradicen."),
    criterio=(
        "Pertenece a esta forma toda regla que confronte codificaciones "
        "alternativas de un mismo hecho. La correspondencia admisible no es la "
        "identidad cuando los puntos de corte difieren, y determinarla exige leer "
        "ambas definiciones."
    ),
    procedencia=Procedencia.DEFINICIONES_CRUZADAS,
    alcance=Alcance.INTRAFILA,
    dimensiones=(Dimension.CONSISTENCIA, Dimension.EXACTITUD),
    instancias=(B3,),
)

# --------------------------------------------------------------------------
# Instancias registradas en la sesion 3 (B11-B32). Provienen de las 25 reglas
# candidatas censadas en experiments/eevv_2023/candidatas.py; el autor aprobo
# las 22 que superaron el censo. K15 se descarto (ver saturacion_F35.md) y
# K16/K18 esperan el catalogo DIVIPOLA. Las cifras de cada nota son las del
# censo de candidatas sobre la muestra de 50.001 registros.
# --------------------------------------------------------------------------

VACIOS_TEXTO = {"", '"'}

# Dominios que el DDI enumera para variables categoricas. Incluyen los codigos
# de "sin informacion": en esta forma un 9 es un valor admitido, no un faltante.
DOMINIOS_DECLARADOS: dict[str, set] = {
    "areanac": {1, 2, 3, 9},
    "sit_parto": {1, 2, 3, 9},
    "aten_par": {1, 2, 3, 4, 5, 6, 9},
    "mul_parto": {1, 2, 3, 4, 9},
    "apgar1": set(range(1, 11)) | {99},
    "apgar2": set(range(1, 11)) | {99},
    "numconsul": set(range(0, 26)) | {99},
    "mes": set(range(1, 13)),
    "ano": {2023},
    "tipoformulario": {1, 2, 3},
    "profesion": {1, 2, 3, 4, 5},
    "idhemoclas": {1, 2, 3, 4, 9},
}

VAR_DDI = {
    "areanac": "V1782",
    "sit_parto": "V1783",
    "otro_sit": "V1784",
    "ano": "V1788",
    "mes": "V1789",
    "aten_par": "V1790",
    "numconsul": "V1793",
    "mul_parto": "V1795",
    "apgar1": "V1796",
    "apgar2": "V1797",
    "idhemoclas": "V1798",
    "codpres": "V1805",
    "codptore": "V1806",
    "n_hijosv": "V1809",
    "fecha_nacm": "V1810",
    "n_emb": "V1811",
    "seg_social": "V1812",
    "idclasadmi": "V1813",
    "profesion": "V1817",
    "tipoformulario": "V1818",
}


def _presente(fila, campo) -> bool:
    val = fila.get(campo)
    if val is None or (isinstance(val, float) and val != val):
        return False
    return str(val).strip() not in VACIOS_TEXTO


def _crudo(fila, campo) -> object | None:
    """Valor sin tratar los codigos de faltante como ausencia."""
    if not _presente(fila, campo):
        return None
    val = fila[campo]
    try:
        return int(float(val))
    except (TypeError, ValueError):
        return str(val)


def _fuera_de_dominio(campo: str):
    def pred(f, ctx) -> bool | None:
        val = _crudo(f, campo)
        return None if val is None else val not in DOMINIOS_DECLARADOS[campo]

    return pred


def _dominio(n: int, campo: str, ejemplo_fuera, dentro, nota: str = "") -> Instancia:
    codigos = sorted(DOMINIOS_DECLARADOS[campo])
    rango = f"{codigos[0]}-{codigos[-1]}" if len(codigos) > 4 else ",".join(map(str, codigos))
    return Instancia(
        id=f"B{n}_{campo}_dominio_declarado",
        fuente=_f(f"var {VAR_DDI[campo]} {campo} catgry", f"categorias declaradas: {rango}"),
        nombre=f"Valor de {campo} fuera del dominio declarado",
        definicion=(
            f"El valor de {campo} no pertenece al conjunto de categorias que el "
            "instrumento enumera para la variable, incluidos sus codigos de "
            "'sin informacion'."
        ),
        campos=(campo,),
        predicado_fila=_fuera_de_dominio(campo),
        ejemplo={campo: ejemplo_fuera},
        contraejemplos=tuple({campo: v} for v in dentro),
        nota=nota,
    )


_NOTA_DOMINIO = "Censo de candidatas: {n} evaluables, 0 violaciones nativas."

B11 = _dominio(11, "areanac", 5, (1, 9), _NOTA_DOMINIO.format(n="50.001"))
B12 = _dominio(12, "sit_parto", 4, (3, 9), _NOTA_DOMINIO.format(n="50.001"))
B13 = _dominio(13, "aten_par", 7, (5, 9), _NOTA_DOMINIO.format(n="50.001"))
B14 = _dominio(14, "mul_parto", 5, (4, 9), _NOTA_DOMINIO.format(n="50.001"))
B15 = _dominio(15, "apgar1", 0, (1, 99), "El DDI no declara Apgar 0. " + _NOTA_DOMINIO.format(n="50.001"))
B16 = _dominio(16, "apgar2", 11, (10, 99), _NOTA_DOMINIO.format(n="50.001"))
B17 = _dominio(17, "numconsul", 26, (0, 25), _NOTA_DOMINIO.format(n="50.001"))
B18 = _dominio(18, "mes", 13, (1, 12), _NOTA_DOMINIO.format(n="50.001"))
B19 = _dominio(19, "ano", 2022, (2023,), _NOTA_DOMINIO.format(n="50.001"))
B20 = _dominio(20, "tipoformulario", 4, (1, 3), _NOTA_DOMINIO.format(n="50.001"))
B21 = _dominio(
    21,
    "profesion",
    9,
    (1, 5),
    "El DDI no declara codigo de faltante para esta variable. " + _NOTA_DOMINIO.format(n="49.535"),
)
B22 = _dominio(22, "idhemoclas", 5, (4, 9), _NOTA_DOMINIO.format(n="50.001"))


def _minimo(campo: str):
    def pred(f, ctx) -> bool | None:
        val = _v(f, campo)
        return None if val is None or not isinstance(val, int) else val < 1

    return pred


B23 = Instancia(
    id="B23_n_hijosv_minimo_declarado",
    fuente=_f("var V1809 n_hijosv", "numero de hijos nacidos vivos, incluido el presente"),
    nombre="Hijos nacidos vivos menor que uno",
    definicion="La variable cuenta el nacimiento presente, de modo que su valor minimo es 1.",
    campos=("n_hijosv",),
    predicado_fila=_minimo("n_hijosv"),
    ejemplo={"n_hijosv": 0},
    contraejemplos=({"n_hijosv": 1}, {"n_hijosv": 99}),
    nota=_NOTA_DOMINIO.format(n="49.535"),
)

B24 = Instancia(
    id="B24_n_emb_minimo_declarado",
    fuente=_f("var V1811 n_emb", "numero de embarazos, incluido el presente"),
    nombre="Embarazos menor que uno",
    definicion="La variable cuenta el embarazo presente, de modo que su valor minimo es 1.",
    campos=("n_emb",),
    predicado_fila=_minimo("n_emb"),
    ejemplo={"n_emb": 0},
    contraejemplos=({"n_emb": 1}, {"n_emb": 99}),
    nota=(
        "El DDI solo etiqueta el codigo 99 de esta variable; el minimo se deriva "
        "de su definicion, no de una enumeracion. " + _NOTA_DOMINIO.format(n="49.534")
    ),
)


def _b25(f, ctx) -> bool | None:
    catalogo = ctx.get("iso")
    val = _crudo(f, "codpres")
    if catalogo is None or not isinstance(val, int):
        return None
    return val not in catalogo


B25 = Instancia(
    id="B25_codpres_iso3166",
    fuente=_f(
        "var V1805 codpres",
        "pais de residencia habitual en el extranjero; codigo numerico ISO 3166-1",
    ),
    nombre="País de residencia inexistente en ISO 3166-1",
    definicion="El codigo de pais no corresponde a ninguna entrada del catalogo ISO 3166-1 numerico.",
    campos=("codpres",),
    predicado_fila=_b25,
    requiere_contexto=("iso",),
    ejemplo={"codpres": 999},
    contraejemplos=({"codpres": 170}, {"codpres": 862}),
    nota="Catalogo cargado de pycountry (iso-codes). " + _NOTA_DOMINIO.format(n="49.577"),
)


def _regimen(regimenes: set, clases: set):
    def pred(f, ctx) -> bool | None:
        par = _todos(f, "seg_social", "idclasadmi")
        if par is None or not all(isinstance(x, int) for x in par):
            return None
        regimen, clase = par
        return regimen in regimenes and clase in clases

    return pred


_F_REG = "var V1812 seg_social catgry 1-5; var V1813 idclasadmi catgry 1-5"
_NOTA_REG = _NOTA_DOMINIO.format(n="47.234")

B26 = Instancia(
    id="B26_no_asegurada_con_administradora",
    fuente=_f(_F_REG, "5 No asegurado frente a cualquier entidad administradora 1-5"),
    nombre="Madre no asegurada con entidad administradora declarada",
    definicion="Quien no esta asegurada no puede pertenecer a una entidad administradora.",
    campos=("seg_social", "idclasadmi"),
    predicado_fila=_regimen({5}, {1, 2, 3, 4, 5}),
    ejemplo={"seg_social": 5, "idclasadmi": 1},
    contraejemplos=({"seg_social": 1, "idclasadmi": 1}, {"seg_social": 5, "idclasadmi": 9}),
    nota=_NOTA_REG,
)

B27 = Instancia(
    id="B27_excepcion_o_especial_con_eps",
    fuente=_f(_F_REG, "3 Excepcion, 4 Especial frente a 1 y 2 Entidad promotora de salud"),
    nombre="Régimen de excepcion o especial afiliado a una EPS",
    definicion="Los regimenes de excepcion y especial no se administran por entidades promotoras de salud.",
    campos=("seg_social", "idclasadmi"),
    predicado_fila=_regimen({3, 4}, {1, 2}),
    ejemplo={"seg_social": 3, "idclasadmi": 2},
    contraejemplos=({"seg_social": 3, "idclasadmi": 5}, {"seg_social": 4, "idclasadmi": 4}),
    nota=_NOTA_REG,
)

B28 = Instancia(
    id="B28_contributivo_con_entidad_especial",
    fuente=_f(_F_REG, "1 Contributivo frente a 4 Entidad especial y 5 Entidad exceptuada"),
    nombre="Régimen contributivo con entidad especial o exceptuada",
    definicion="El regimen contributivo no se administra por entidades especiales ni exceptuadas.",
    campos=("seg_social", "idclasadmi"),
    predicado_fila=_regimen({1}, {4, 5}),
    ejemplo={"seg_social": 1, "idclasadmi": 5},
    contraejemplos=({"seg_social": 1, "idclasadmi": 1}, {"seg_social": 4, "idclasadmi": 4}),
    nota=_NOTA_REG,
)


def _b29(f, ctx) -> bool | None:
    sitio = _v(f, "sit_parto")
    if sitio is None:
        return None
    return _presente(f, "otro_sit") and sitio != 3


def _b30(f, ctx) -> bool | None:
    hijos = _v(f, "n_hijosv")
    if hijos is None:
        return None
    return hijos == 1 and _presente(f, "fecha_nacm")


def _b31(f, ctx) -> bool | None:
    pais = _crudo(f, "codpres")
    if not isinstance(pais, int):
        return None
    return pais != 170 and _presente(f, "codptore")


B29 = Instancia(
    id="B29_otro_sitio_sin_sitio_otro",
    fuente=_f("var V1783 sit_parto; var V1784 otro_sit", "3 Otro; 'Otro sitio, cual?'"),
    nombre="Otro sitio diligenciado sin que el sitio sea 'Otro'",
    definicion="El campo que precisa el sitio solo aplica cuando el sitio declarado es 'Otro'.",
    campos=("sit_parto", "otro_sit"),
    predicado_fila=_b29,
    ejemplo={"sit_parto": 1, "otro_sit": "AMBULANCIA"},
    contraejemplos=({"sit_parto": 3, "otro_sit": "AMBULANCIA"}, {"sit_parto": 1, "otro_sit": None}),
    nota="Censo de candidatas: 49.578 evaluables, 0 violaciones; 88 registros con otro_sit.",
)

B30 = Instancia(
    id="B30_fecha_anterior_con_hijo_unico",
    fuente=_f(
        "var V1809 n_hijosv; var V1810 fecha_nacm",
        "hijos nacidos vivos incluido el presente; fecha del anterior hijo nacido vivo",
    ),
    nombre="Fecha del hijo anterior con un solo hijo nacido vivo",
    definicion="Si el nacimiento presente es el unico hijo nacido vivo, no existe hijo anterior que fechar.",
    campos=("n_hijosv", "fecha_nacm"),
    predicado_fila=_b30,
    ejemplo={"n_hijosv": 1, "fecha_nacm": "15/06/2020"},
    contraejemplos=({"n_hijosv": 2, "fecha_nacm": "15/06/2020"}, {"n_hijosv": 1, "fecha_nacm": None}),
    nota=_NOTA_DOMINIO.format(n="49.535"),
)

B31 = Instancia(
    id="B31_residencia_extranjera_con_departamento",
    fuente=_f(
        "var V1805 codpres; var V1806 codptore",
        "pais de residencia en el extranjero; departamento de residencia",
    ),
    nombre="Residencia en el extranjero con departamento colombiano",
    definicion="Un pais de residencia distinto de Colombia excluye un departamento colombiano de residencia.",
    campos=("codpres", "codptore"),
    predicado_fila=_b31,
    ejemplo={"codpres": 862, "codptore": 5},
    contraejemplos=({"codpres": 170, "codptore": 5}, {"codpres": 862, "codptore": None}),
    nota=_NOTA_DOMINIO.format(n="49.577"),
)

_FORMATOS_FECHA = ("%d/%m/%Y", "%Y-%m-%d")


def _fecha(valor) -> datetime | None:
    if valor is None or (isinstance(valor, float) and valor != valor):
        return None
    for fmt in _FORMATOS_FECHA:
        try:
            return datetime.strptime(str(valor).strip(), fmt)
        except ValueError:
            continue
    return None


def _b32(f, ctx) -> bool | None:
    anterior, ano, mes = _fecha(f.get("fecha_nacm")), _v(f, "ano"), _v(f, "mes")
    if anterior is None or not isinstance(ano, int) or not isinstance(mes, int) or not 1 <= mes <= 12:
        return None
    siguiente = datetime(ano + (mes == 12), mes % 12 + 1, 1)
    return anterior >= siguiente


B32 = Instancia(
    id="B32_hijo_anterior_posterior_al_actual",
    fuente=_f(
        "var V1810 fecha_nacm; var V1788 ano; var V1789 mes",
        "fecha del anterior hijo nacido vivo; ano y mes de la ocurrencia",
    ),
    nombre="Hijo anterior nacido después del nacimiento actual",
    definicion=(
        "La fecha del hijo anterior no puede ser posterior al mes de ocurrencia del nacimiento presente."
    ),
    campos=("fecha_nacm", "ano", "mes"),
    predicado_fila=_b32,
    ejemplo={"fecha_nacm": "10/02/2024", "ano": 2023, "mes": 5},
    contraejemplos=(
        {"fecha_nacm": "05/03/2021", "ano": 2023, "mes": 5},
        {"fecha_nacm": "20/05/2023", "ano": 2023, "mes": 5},
    ),
    nota="Censo de candidatas: 26.084 evaluables (registros con fecha), 0 violaciones.",
)

F12 = FormaFallo(
    id="F12_valor_fuera_del_dominio_declarado",
    nombre="Valor fuera del dominio declarado por el instrumento",
    definicion="El valor no pertenece al conjunto o rango que la documentacion del instrumento admite.",
    criterio=(
        "Pertenece a esta forma toda regla que confronte un valor con las "
        "categorias o el rango que la documentacion declara para su propio "
        "campo. Se distingue de F2 en la procedencia: F2 toma el dominio de los "
        "valores observados, esta forma lo toma del instrumento. Ambos coinciden "
        "solo cuando la ventana observada contiene todas las categorias validas."
    ),
    procedencia=Procedencia.DEFINICION_VARIABLE,
    alcance=Alcance.UNIVARIADO,
    dimensiones=(Dimension.VALIDEZ,),
    instancias=(B11, B12, B13, B14, B15, B16, B17, B18, B19, B20, B21, B22, B23, B24),
    nota=(
        "Prediccion que el experimento debe contrastar: un perfilador no puede "
        "enunciar estas reglas desde el instrumento, pero puede coincidir con "
        "ellas cuando el dominio observado es igual al declarado. Su acierto "
        "sobre corrupciones fuera de ambos dominios no refuta el marco; su "
        "falso positivo sobre categorias validas no observadas lo confirma."
    ),
)

F13 = FormaFallo(
    id="F13_presencia_condicional",
    nombre="Presencia o ausencia indebida según otro campo",
    definicion="Un campo trae valor cuando la definicion de otro campo del registro lo excluye.",
    criterio=(
        "Pertenece a esta forma toda regla cuyo predicado es la presencia de un "
        "valor, y no su contenido, condicionada al valor de otro campo. Se "
        "distingue de F1 en que la exigencia depende de otro campo, y de F6 en "
        "que no compara dos categorias sino la existencia de un dato."
    ),
    procedencia=Procedencia.DEFINICION_VARIABLE,
    alcance=Alcance.INTRAFILA,
    dimensiones=(Dimension.CONSISTENCIA, Dimension.COMPLETITUD),
    instancias=(B29, B30, B31),
)

F14 = FormaFallo(
    id="F14_orden_temporal_inadmisible",
    nombre="Orden temporal inadmisible entre fechas del registro",
    definicion="Dos marcas de tiempo del mismo registro invierten una precedencia que su definicion impone.",
    criterio=(
        "Pertenece a esta forma toda regla que compare dos instantes del mismo "
        "registro cuya precedencia fija la definicion de las variables. Se "
        "distingue de F10 en que compara hechos distintos y no dos medidas del "
        "mismo instrumento."
    ),
    procedencia=Procedencia.DEFINICION_VARIABLE,
    alcance=Alcance.INTRAFILA,
    dimensiones=(Dimension.CONSISTENCIA, Dimension.EXACTITUD),
    instancias=(B32,),
)

F15 = FormaFallo(
    id="F15_codigo_inexistente_en_catalogo",
    nombre="Código inexistente en un catálogo de autoridad",
    definicion="Un codigo aislado no corresponde a ninguna entrada de un catalogo externo a la fuente.",
    criterio=(
        "Pertenece a esta forma toda regla que contraste un unico campo contra "
        "un catalogo mantenido por una autoridad externa. Se distingue de F5 en "
        "que valida un codigo y no una combinacion."
    ),
    procedencia=Procedencia.CATALOGO_EXTERNO,
    alcance=Alcance.UNIVARIADO,
    dimensiones=(Dimension.VALIDEZ,),
    instancias=(B25,),
)

F6 = replace(F6, instancias=F6.instancias + (B26, B27, B28))

FORMAS: tuple[FormaFallo, ...] = (F1, F2, F3, F4, F5, F6, F7, F8, F9, F10, F11, F12, F13, F14, F15)

# --------------------------------------------------------------------------
# Bloque C: casos legitimos. Definen el falso positivo por tipo.
#
# Criterio de admision de una familia, declarado en ADR-008 y verificado por
# `tests/test_bloque_control.py`:
#
# 1. Legitimidad documental. La combinacion esta admitida por el DDI de la
#    fuente, y el campo `fuente` de la familia da el localizador que lo dice.
#    Sin eso, el caso seria una conjetura del autor sobre que es valido.
# 2. Ninguna instancia del registro la marca. La compuerta lo comprueba sobre
#    el ejemplo y el muestreo lo comprueba sobre cada fila elegida.
# 3. Rareza. Es una combinacion de cola, no el caso modal del campo: lo que se
#    mide es si una regla aprendida de la masa de los datos castiga la cola.
# 4. Nombra al menos una instancia a la que se aproxima sin violarla. Una
#    familia que no se acerca a ninguna no distingue una herramienta de otra.
# --------------------------------------------------------------------------

# Selectores del bloque C. Expresan el patron del caso, no un ejemplo: con
# coincidencia exacta la poblacion de C1, C5 y C6 en la muestra de 50.001
# registros era cero. C1 a C6 vienen de la sesion 3; C7 a C12 amplian el bloque
# a peticion del jurado academico, con el cupo que argumenta ADR-008.


def _entre(fila, campo, validos) -> bool:
    val = _v(fila, campo)
    return val is not None and val in validos


def _sel_c1(f) -> bool:
    """Madre de 40 anos o mas (edad_madre >= 7) con un solo hijo nacido vivo."""
    return _entre(f, "edad_madre", {7, 8, 9}) and _v(f, "n_hijosv") == 1


def _sel_c2(f) -> bool:
    """Peso de 4.000 g o mas con gestacion de 38 semanas o mas (t_ges 4 o 5)."""
    return _v(f, "peso_nac") == 8 and _entre(f, "t_ges", {4, 5})


def _sel_c3(f) -> bool:
    """Parto espontaneo atendido por partera en domicilio, area rural dispersa."""
    return (
        _v(f, "tipo_parto") == 1
        and _v(f, "aten_par") == 5
        and _v(f, "sit_parto") == 2
        and _v(f, "areanac") == 3
    )


def _sel_c4(f) -> bool:
    """Menos de 28 semanas (t_ges 1 o 2) y menos de 1.500 g (peso_nac 1 o 2)."""
    return _entre(f, "t_ges", {1, 2}) and _entre(f, "peso_nac", {1, 2})


def _sel_c5(f) -> bool:
    """Madre de 35 anos o mas (edad_madre >= 6) con 5 o mas hijos nacidos vivos."""
    hijos = _v(f, "n_hijosv")
    return _entre(f, "edad_madre", {6, 7, 8, 9}) and hijos is not None and hijos >= 5


def _sel_c6(f) -> bool:
    """Madre con maestria o doctorado y 30 anos o mas (edad_madre >= 5)."""
    return _entre(f, "niv_edum", NIVELES_POSGRADO) and _entre(f, "edad_madre", {5, 6, 7, 8, 9})


def _sel_c7(f) -> bool:
    """Gestacion en la semana 37: t_ges 3 (28-37) con t_ges_agru_cie 4 (37-41)."""
    return _v(f, "t_ges") == 3 and _v(f, "t_ges_agru_cie") == 4


def _sel_c8(f) -> bool:
    """Primer embarazo multiple: n_emb 1, mul_parto 2 o 3, y no mas hijos que nacidos.

    No se exige la igualdad: la variable cuenta hijos nacidos VIVOS, de modo que
    un parto doble con un solo nacido vivo tambien pertenece al caso.
    """
    mul = _v(f, "mul_parto")
    hijos = _v(f, "n_hijosv")
    return _v(f, "n_emb") == 1 and mul in (2, 3) and hijos is not None and 1 <= hijos <= mul


def _sel_c9(f) -> bool:
    """Apgar deprimido al minuto (1-3) y recuperado al quinto (8-10)."""
    return _entre(f, "apgar1", {1, 2, 3}) and _entre(f, "apgar2", {8, 9, 10})


def _sel_c10(f) -> bool:
    """Madre no asegurada (seg_social 5) sin entidad administradora diligenciada.

    Sin diligenciar cubre las tres formas en que la fuente lo expresa: la celda
    vacia, la comilla que el DDI declara como categoria y el codigo 9.
    """
    sin_entidad = not _presente(f, "idclasadmi") or _v(f, "idclasadmi") is None
    return _v(f, "seg_social") == 5 and sin_entidad


def _sel_c11(f) -> bool:
    """Ninguna consulta prenatal (numconsul 0) con gestacion a termino o mas (t_ges 4 o 5)."""
    return _v(f, "numconsul") == 0 and _entre(f, "t_ges", {4, 5})


def _sel_c12(f) -> bool:
    """Sexo indeterminado: la tercera categoria declarada de la variable."""
    return _v(f, "sexo") == 3


CASOS_LEGITIMOS: tuple[CasoLegitimo, ...] = (
    CasoLegitimo(
        id="C1_madre_mayor_primeriza",
        fuente=_f(
            "var V1801 edad_madre catgry 7-9; var V1809 n_hijosv catgry 1",
            "7 De 40-44, 8 De 45-49, 9 De 50-54 Anos; 1 = 1 hijo",
        ),
        selector=_sel_c1,
        nombre="Madre en grupo etario alto con un solo hijo",
        descripcion="Primer parto en edad avanzada. Raro, plenamente válido.",
        ejemplo={"edad_madre": 9, "n_hijosv": 1, "n_emb": 1, "niv_edum": 12},
        tipos_que_no_debe_disparar=("B7_paridad_vs_edad", "B8_hijos_vs_embarazos", "B9_educacion_vs_edad"),
    ),
    CasoLegitimo(
        id="C2_macrosomia_termino_o_postermino",
        fuente=_f(
            "var V1786 peso_nac catgry 8; var V1791 t_ges catgry 4-5",
            "8 = 4.000 y mas; 4 De 38 a 41, 5 De 42 y mas",
        ),
        selector=_sel_c2,
        nombre="Macrosomía en gestación a término o postérmino",
        descripcion=(
            "Peso en la categoría superior con gestación de 38 semanas o más. "
            "Ampliado desde 'postérmino' (42 o más): con esa definición la "
            "muestra solo tenía 6 casos."
        ),
        ejemplo={"peso_nac": 8, "t_ges": 5, "t_ges_agru_cie": 5},
        tipos_que_no_debe_disparar=("B4_peso_vs_gestacion", "B3_ges_doble_codificacion"),
    ),
    CasoLegitimo(
        id="C3_partera_rural_domicilio",
        fuente=_f(
            "var V1794 tipo_parto catgry 1; var V1790 aten_par catgry 5; "
            "var V1783 sit_parto catgry 2; var V1782 areanac catgry 3",
            "1 Espontaneo; 5 Partera; 2 Domicilio; 3 Rural disperso",
        ),
        selector=_sel_c3,
        nombre="Parto atendido por partera en domicilio rural",
        descripcion=(
            "Configuración frecuente en zonas rurales dispersas. Es el caso que "
            "el perfilador marcó masivamente como defectuoso en el spike."
        ),
        ejemplo={"tipo_parto": 1, "aten_par": 5, "sit_parto": 2, "areanac": 3},
        tipos_que_no_debe_disparar=("B6_cesarea_partera_domicilio",),
    ),
    CasoLegitimo(
        id="C4_prematuro_extremo",
        fuente=_f(
            "var V1791 t_ges catgry 1-2; var V1786 peso_nac catgry 1-2",
            "1 Menos de 22, 2 De 22 a 27; 1 Menos de 1.000, 2 1.000-1.499",
        ),
        selector=_sel_c4,
        nombre="Prematuro extremo de muy bajo peso",
        descripcion="Gestación menor a 28 semanas con peso menor a 1.500 g.",
        ejemplo={"t_ges": 1, "t_ges_agru_cie": 1, "peso_nac": 1, "numconsul": 2},
        tipos_que_no_debe_disparar=(
            "B4_peso_vs_gestacion",
            "B5_controles_vs_gestacion",
            "B3_ges_doble_codificacion",
        ),
    ),
    CasoLegitimo(
        id="C5_alta_paridad_edad_alta",
        fuente=_f(
            "var V1801 edad_madre catgry 6-9; var V1809 n_hijosv catgry 5-22",
            "6 De 35-39 en adelante; la variable admite hasta 22 hijos",
        ),
        selector=_sel_c5,
        nombre="Alta paridad en grupo etario alto",
        descripcion="Cinco o más hijos nacidos vivos en madre de 35 años o más.",
        ejemplo={"edad_madre": 8, "n_hijosv": 12, "n_emb": 14},
        tipos_que_no_debe_disparar=("B7_paridad_vs_edad", "B8_hijos_vs_embarazos"),
    ),
    CasoLegitimo(
        id="C6_posgrado_edad_alta",
        fuente=_f(
            "var V1803 niv_edum catgry 11-12; var V1801 edad_madre catgry 5-9",
            "11 Maestria, 12 Doctorado; 5 De 30-34 Anos en adelante",
        ),
        selector=_sel_c6,
        nombre="Nivel de posgrado en grupo etario alto",
        descripcion="Maestría o doctorado declarado por madre de 30 años o más.",
        ejemplo={"edad_madre": 7, "niv_edum": 12},
        tipos_que_no_debe_disparar=("B9_educacion_vs_edad",),
    ),
    CasoLegitimo(
        id="C7_semana_37_frontera_cie",
        selector=_sel_c7,
        nombre="Gestación de 37 semanas, en el cruce de las dos codificaciones",
        descripcion=(
            "Las dos codificaciones del mismo hecho discrepan y ambas están "
            "bien: la semana 37 cae en «De 28 a 37» de T_GES y en «De 37 a 41» "
            "de la agrupación CIE. El par (3,4) es el único cruce legítimo."
        ),
        fuente=_f(
            "var V1791 t_ges catgry 3; var V1792 t_ges_agru_cie catgry 4",
            "t_ges 3 = De 28 a 37; t_ges_agru_cie 3 = De 28 a 36, 4 = De 37 a 41",
        ),
        ejemplo={"t_ges": 3, "t_ges_agru_cie": 4},
        tipos_que_no_debe_disparar=("B3_ges_doble_codificacion", "F11_discrepancia_entre_codificaciones"),
    ),
    CasoLegitimo(
        id="C8_primer_embarazo_multiple",
        selector=_sel_c8,
        nombre="Parto múltiple en el primer embarazo",
        descripcion=(
            "Gemelos o trillizos en un primer embarazo: ningún hijo nacido vivo "
            "proviene de historia previa, y pueden ser menos que los nacidos del "
            "parto. Es la configuración que la formulación original de B8 "
            "marcaba como fallo en 438 registros de la muestra."
        ),
        fuente=_f(
            "var V1795 mul_parto catgry 2-3; var V1811 n_emb; var V1809 n_hijosv",
            "2 Doble, 3 Triple; embarazos incluido el presente; hijos nacidos vivos incluido el presente",
        ),
        ejemplo={"mul_parto": 2, "n_emb": 1, "n_hijosv": 2},
        tipos_que_no_debe_disparar=("B8_hijos_vs_embarazos", "B14_mul_parto_dominio_declarado"),
    ),
    CasoLegitimo(
        id="C9_apgar_recuperado",
        selector=_sel_c9,
        nombre="Apgar deprimido al minuto y recuperado al quinto",
        descripcion=(
            "Índice bajo al primer minuto que sube a rango normal al quinto. Es "
            "la trayectoria que la reanimación busca, y la contraria a la que "
            "B10 declara implausible."
        ),
        fuente=_f(
            "var V1796 apgar1 catgry 01-10; var V1797 apgar2 catgry 01-10",
            "01-10 al minuto; 01-10 a los cinco minutos",
        ),
        ejemplo={"apgar1": 2, "apgar2": 9},
        tipos_que_no_debe_disparar=(
            "B10_apgar_caida_implausible",
            "B15_apgar1_dominio_declarado",
            "B16_apgar2_dominio_declarado",
        ),
    ),
    CasoLegitimo(
        id="C10_no_asegurada_sin_entidad",
        selector=_sel_c10,
        nombre="Madre no asegurada sin entidad administradora",
        descripcion=(
            "Quien no está afiliada no tiene administradora que declarar, de "
            "modo que la celda vacía es la respuesta correcta y no un dato "
            "faltante. Es el complemento exacto de B26."
        ),
        fuente=_f(
            "var V1812 seg_social catgry 5; var V1813 idclasadmi",
            "5 No asegurado; la entidad administradora solo aplica a quien está afiliada",
        ),
        ejemplo={"seg_social": 5, "idclasadmi": None},
        tipos_que_no_debe_disparar=(
            "B2_regimen_vs_administradora",
            "B26_no_asegurada_con_administradora",
            "B27_excepcion_o_especial_con_eps",
            "B28_contributivo_con_entidad_especial",
        ),
    ),
    CasoLegitimo(
        id="C11_sin_control_prenatal_a_termino",
        selector=_sel_c11,
        nombre="Gestación a término sin ninguna consulta prenatal",
        descripcion=(
            "Cero consultas es una categoría declarada del instrumento, no un "
            "cero de relleno, y describe una barrera de acceso real. Una regla "
            "de mínimo o de obligatoriedad sobre NUMCONSUL la marca."
        ),
        fuente=_f(
            "var V1793 numconsul catgry 00; var V1791 t_ges catgry 4-5",
            '00 = "Ninguna"; t_ges 4 = De 38 a 41, 5 = De 42 y más',
        ),
        ejemplo={"numconsul": 0, "t_ges": 4},
        tipos_que_no_debe_disparar=("B5_controles_vs_gestacion", "B17_numconsul_dominio_declarado"),
    ),
    CasoLegitimo(
        id="C12_sexo_indeterminado",
        selector=_sel_c12,
        nombre="Sexo indeterminado del nacido vivo",
        descripcion=(
            "Tercera categoría declarada de la variable. Es el caso que una "
            "regla inducida del dominio observado marca cuando la ventana de "
            "referencia no alcanzó a contener la categoría, que es el mecanismo "
            "descrito en la nota de A2. Su población la acota la fuente y queda "
            "por debajo del cupo por construcción."
        ),
        fuente=_f("var V1785 sexo catgry 3", "3 = Indeterminado"),
        ejemplo={"sexo": 3},
        tipos_que_no_debe_disparar=("A2_valor_fuera_de_dominio", "F2_valor_fuera_del_dominio"),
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
    (P.DEFINICION_VARIABLE, A.UNIVARIADO): Celda(POB),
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
    (P.CATALOGO_EXTERNO, A.UNIVARIADO): Celda(POB),
    (P.CATALOGO_EXTERNO, A.INTRAFILA): Celda(
        VAC,
        "Consistencia entre campos donde el criterio proviene de un catalogo sin "
        "contrastar contra el. No se identificaron instancias en la fuente.",
    ),
    (P.CATALOGO_EXTERNO, A.INTRATABLA): Celda(
        IMP,
        "Vacia por definicion: la intervencion de un catalogo externo hace que el alcance sea referencial.",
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

# Manifiesto de saturacion documental. Se recorrieron en el DDI las variables
# que intervienen en algun tipo. Las 21 restantes del fichero F35 quedan
# pendientes: la saturacion no esta completa y por eso la version sigue en rc.
VARIABLES_REVISADAS = (
    # Las 39 variables del fichero F35. Las 18 de la sesion 2 y las 21 del
    # inventario de la sesion 3 (docs/fuentes/saturacion_F35.md), cada una con
    # decision registrada.
    "cod_dpto",
    "cod_munic",
    "areanac",
    "sit_parto",
    "otro_sit",
    "sexo",
    "peso_nac",
    "talla_nac",
    "ano",
    "mes",
    "aten_par",
    "t_ges",
    "t_ges_agru_cie",
    "numconsul",
    "tipo_parto",
    "mul_parto",
    "apgar1",
    "apgar2",
    "idhemoclas",
    "idfactorrh",
    "idpertet",
    "edad_madre",
    "est_civm",
    "niv_edum",
    "ultcurmad",
    "codpres",
    "codptore",
    "codmunre",
    "area_res",
    "n_hijosv",
    "fecha_nacm",
    "n_emb",
    "seg_social",
    "idclasadmi",
    "edad_padre",
    "niv_edup",
    "ultcurpad",
    "profesion",
    "tipoformulario",
)

REGISTRO = Registro(
    dominio="DANE EEVV Nacimientos 2023",
    version=VERSION,
    formas=FORMAS,
    casos_legitimos=CASOS_LEGITIMOS,
    cierre=CIERRE,
    variables_revisadas=VARIABLES_REVISADAS,
    fuentes_recorridas=(_f("fichero F35, 39 variables"),),
    notas=(
        "Migracion de los tipos del spike al marco facetado (sesion 2) y 22 "
        "instancias censadas y aprobadas en la sesion 3. Procedencia pendiente en "
        "B4, B5, B7 y B10."
    ),
)

# Catalogo minimo para que la compuerta pueda ejecutar los predicados
# referenciales sin descargar DIVIPOLA.
registrar_contexto_prueba(divipola={(5, 1), (5, 88), (11, 1)}, iso={170, 862, 218, 76})
