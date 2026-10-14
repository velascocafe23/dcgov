"""Registro de la taxonomia para EEVV Defunciones no fetales 2023 (DANE).

Segundo caso de estudio. Las formas son las mismas quince de `eevv_nacimientos_2023`
(importadas, no copiadas: la taxonomia es una y aqui se instancia sobre otra
fuente), mas una, F16, que esta fuente obligo a abrir y que el primer caso no
tenia. Las instancias son propias del certificado de defuncion y cada una cita
el documento que la declara: el DDI del fichero F38 (localizadores `V1921` a
`V1979`), el manual del RUAF-ND (localizadores `D1` a `D58`, en
`docs/fuentes/MINSULAD-RUAF-ND.defunciones.txt`) o la metodologia de EEVV.

Lo que cambia respecto del primer caso, y que la instanciacion hizo visible:

1. El certificado de defuncion tiene secciones condicionales que el DDI no
   declara y el manual si: D26 a D40 solo para menores de un ano, D41 y D42
   solo para mujeres de 10 a 54 anos, D43 a D45 solo para muertes no
   naturales. Son reglas de presencia (F13) declaradas por el productor, y la
   fuente las cumple en los 268.411 registros con una sola excepcion
   documentada en B32.
2. El manual declara el rango del ultimo grado aprobado condicionado al nivel
   educativo (D17, D38). Ninguna forma del primer caso recibe un rango
   numerico condicionado por una categoria de otro campo: F6 compara dos
   categorias, F12 un valor contra su propio dominio, F13 la presencia. Se
   abre F16. Que la forma falte en el primer caso no es una omision de
   saturacion: `nivel_edum` y `ultcurmad` existen en F35 y la misma regla
   aplica, pero el DDI de F35 documenta `ultcurmad` solo por su codigo de
   faltante y el manual de nacimientos se incorporo al experimento despues de
   congelar el registro.
3. No hay fechas completas en F38 (solo ano, mes, hora y minutos): F14 queda
   sin instancia en esta fuente.

Convencion de codificacion (EEVV): las variables son categoricas y los codigos
9, 99 significan "sin informacion". Nunca cuentan como fallo: los predicados
devuelven None sobre ellos. Los microdatos publicados traen vacio (nulo) donde
el DDI declara 98 "sin establecer" en hora y minutos, y nulo en toda variable
de una seccion condicional que no aplica.

Censo: cada nota "Censo de candidatas" sale de la corrida de
`experiments/eevv_defunciones_2023/prepare.py` sobre el archivo completo
(268.411 registros) del 14 de octubre de 2026.
"""

from __future__ import annotations

from dataclasses import replace

from dcgov.taxonomies.eevv_nacimientos_2023 import (
    F1 as _F1,
)
from dcgov.taxonomies.eevv_nacimientos_2023 import (
    F2 as _F2,
)
from dcgov.taxonomies.eevv_nacimientos_2023 import (
    F3 as _F3,
)
from dcgov.taxonomies.eevv_nacimientos_2023 import (
    F4 as _F4,
)
from dcgov.taxonomies.eevv_nacimientos_2023 import (
    F5 as _F5,
)
from dcgov.taxonomies.eevv_nacimientos_2023 import (
    F6 as _F6,
)
from dcgov.taxonomies.eevv_nacimientos_2023 import (
    F9 as _F9,
)
from dcgov.taxonomies.eevv_nacimientos_2023 import (
    F11 as _F11,
)
from dcgov.taxonomies.eevv_nacimientos_2023 import (
    F12 as _F12,
)
from dcgov.taxonomies.eevv_nacimientos_2023 import (
    F13 as _F13,
)
from dcgov.taxonomies.eevv_nacimientos_2023 import (
    F15 as _F15,
)
from dcgov.taxonomies.eevv_nacimientos_2023 import (
    _duplicados_exactos,
    _es_no_entero,
)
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

VERSION = "1.0.0"

N_REGISTROS = "268.411"

CODIGOS_FALTANTES: dict[str, set] = {
    # DDI COL-DANE-EEVV-2023, fichero F38. "Sin informacion" (9, 99) y
    # "Ignorado" son categorias documentadas; ninguna es un fallo. "Edad
    # desconocida" (29 en gru_ed1, 7 en gru_ed2) tampoco.
    "a_defun": {9},
    "sit_defun": {9},
    "hora": {98, 99},
    "minutos": {98, 99},
    "est_civil": {9},
    "gru_ed1": {29},
    "gru_ed2": {7},
    "nivel_edu": {99},
    "ultcurfal": {99},
    "muerteporo": {9},
    "simuertepo": {9},
    "idpertet": {9},
    "area_res": {9},
    "seg_social": {9},
    "idadmisalud": {9},
    "cons_exp": {9},
    "mu_parto": {4, 9},
    "t_parto": {4, 9},
    "tipo_emb": {5, 9},
    "t_ges": {6, 9},
    "t_ges_agru_cie": {6, 9},
    "peso_nac": {9},
    "edad_madre": {99},
    "n_hijosv": {99},
    "n_hijosm": {99},
    "est_civm": {9},
    "niv_edum": {99},
    "ultcurmad": {99},
    "emb_fal": {9},
    "emb_sem": {9},
    "emb_mes": {9},
    "asis_med": {3, 9},
    "idprofcer": {9},
    # sexo y p_pman_iris no declaran codigo de faltante.
}

FUENTE_DDI = dict(
    documento="DDI COL-DANE-EEVV-2023, codeBook v1.2.2 (fichero F38, nofetal2023)",
    version="metadato 2025-09-12; ficha modificada 2025-09-16",
    fecha_consulta="2026-10-14",
)

FUENTE_MANUAL = dict(
    documento=(
        "Manual de usuarios del modulo de nacimientos y defunciones RUAF-ND, "
        "certificado de defuncion (docs/fuentes/MINSALUD-RUAF-ND.defunciones.txt)"
    ),
    version="V3.0, junio de 2026",
    fecha_consulta="2026-10-14",
)

FUENTE_METODOLOGIA = dict(
    documento="Metodologia general de Estadisticas Vitales, DANE (docs/fuentes/DANE-EEVV-Metodologia.pdf)",
    version="septiembre de 2022",
    fecha_consulta="2026-10-07",
)


def _f(localizador: str, cita: str = "") -> Fuente:
    return Fuente(localizador=localizador, cita=cita, **FUENTE_DDI)


def _m(localizador: str, cita: str = "") -> Fuente:
    return Fuente(localizador=localizador, cita=cita, **FUENTE_MANUAL)


def _met(localizador: str, cita: str = "") -> Fuente:
    return Fuente(localizador=localizador, cita=cita, **FUENTE_METODOLOGIA)


DOMINIO_SEXO = {1, 2, 3}
COLOMBIA = 170

# Grupos de edad del fallecido: gru_ed1 (30 categorias) y gru_ed2 (7), DDI
# V1933 y V1934. Las dos codifican la misma edad con cortes anidados.
GRU_ED1_A_GRU_ED2 = {
    **{g: 1 for g in range(0, 7)},  # menor de un ano
    7: 2,
    8: 2,  # 1 a 4 anos
    9: 3,
    10: 3,  # 5 a 14
    **{g: 4 for g in range(11, 17)},  # 15 a 44
    **{g: 5 for g in range(17, 21)},  # 45 a 64
    **{g: 6 for g in range(21, 29)},  # 65 y mas
    29: 7,  # edad desconocida
}
MENOR_DE_UN_ANO = 1  # gru_ed2
EDAD_FERTIL_GRU_ED1 = set(range(10, 19))  # 10 a 54 anos (D41)

# T_GES y T_GES_AGRU_CIE difieren en el corte de la semana 37: (3,4) es
# legitimo y cualquier otro par cruzado no lo es. Igual que en nacimientos.
PARES_GES_VALIDOS = {(1, 1), (2, 2), (3, 3), (3, 4), (4, 4), (5, 5)}

MANERAS_NO_NATURALES = {1, 2, 4, 8, 9}  # homicidio, accidente, suicidio, intervencion legal, guerra
MANERA_NATURAL = 0
INSTITUCION_DE_SALUD = {1, 2}  # sit_defun: hospital/clinica, centro/puesto de salud
SITIO_OTRO = 6

# Rango del ultimo grado aprobado por nivel educativo (manual D17 y D38; la
# tabla es la misma para el fallecido y para la madre).
RANGO_GRADO_POR_NIVEL = {
    1: (1, 3),  # preescolar
    2: (1, 5),  # basica primaria
    3: (6, 9),  # basica secundaria
    4: (10, 11),  # media academica
    5: (10, 11),  # media tecnica
    6: (10, 13),  # normalista
    7: (1, 2),  # tecnica profesional
    8: (1, 3),  # tecnologica
    9: (1, 6),  # profesional
    10: (1, 2),  # especializacion
    11: (1, 3),  # maestria
    12: (1, 6),  # doctorado
}


def _v(fila, campo) -> object | None:
    """Valor evaluable del campo, o None si falta o codifica 'sin informacion'."""
    if campo not in fila:
        return None
    val = fila[campo]
    if val is None or (isinstance(val, float) and val != val):
        return None
    try:
        num = int(float(val))
    except (TypeError, ValueError):
        return val
    if num in CODIGOS_FALTANTES.get(campo, set()):
        return None
    return num


def _todos(fila, *campos) -> tuple | None:
    vals = tuple(_v(fila, c) for c in campos)
    return None if any(v is None for v in vals) else vals


VACIOS_TEXTO = {"", '"'}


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


# --------------------------------------------------------------------------
# Bloque A: fallos estructurales. Control del experimento.
# --------------------------------------------------------------------------

A1 = Instancia(
    id="A1_nulo_campo_obligatorio",
    fuente=_f("var V1933 gru_ed1, catgry 00-29", 'codigo 29 = "Edad desconocida"'),
    nombre="Nulo en campo obligatorio",
    definicion=(
        "El campo declarado obligatorio en el contrato aparece ausente o nulo. "
        "Se distingue del codigo de 'edad desconocida', que es un valor valido y "
        "documentado del dominio."
    ),
    campos=("gru_ed1",),
    predicado_fila=lambda f, ctx: "gru_ed1" in f and not _presente(f, "gru_ed1"),
    ejemplo={"gru_ed1": None},
    contraejemplos=({"gru_ed1": 29}, {"gru_ed1": 22}),
    nota=f"Censo de candidatas: {N_REGISTROS} evaluables, 0 nulos nativos.",
)

A2 = Instancia(
    id="A2_valor_fuera_de_dominio",
    fuente=_f("var V1931 sexo, catgry 1-3", "1 Masculino, 2 Femenino, 3 Indeterminado"),
    nombre="Valor fuera del dominio observado",
    definicion="El valor no pertenece al conjunto de categorias admitidas para el campo.",
    campos=("sexo",),
    predicado_fila=lambda f, ctx: (v := _v(f, "sexo")) is not None and v not in DOMINIO_SEXO,
    ejemplo={"sexo": 4},
    contraejemplos=({"sexo": 3}, {"sexo": 1}),
    nota=(
        f"Censo de candidatas: {N_REGISTROS} evaluables, 0 violaciones; 40 registros con sexo 3. "
        "La tercera categoria existe y es rara: una regla inducida de una ventana que no la "
        "contenga la marcara (C4)."
    ),
)

A3 = Instancia(
    id="A3_tipo_incorrecto",
    fuente=_f("var V1928 mes, varFormat discrete", ""),
    nombre="Tipo de dato incorrecto",
    definicion="El valor no admite la conversion al tipo declarado para el campo.",
    campos=("mes",),
    predicado_fila=lambda f, ctx: _es_no_entero(f.get("mes")),
    ejemplo={"mes": "N/D"},
    contraejemplos=({"mes": 3}, {"mes": 12}),
)

A4 = Instancia(
    id="A4_duplicado_exacto",
    fuente=_f("fileDscr F38 nofetal2023, 59 variables, 268.411 registros", ""),
    nombre="Registro duplicado exacto",
    definicion="Dos o mas filas coinciden en todos los campos sustantivos.",
    campos=("*",),
    predicado_tabla=_duplicados_exactos,
    ejemplo={"_filas": [{"sexo": 1, "gru_ed1": 22}, {"sexo": 1, "gru_ed1": 22}]},
    contraejemplos=({"_filas": [{"sexo": 1, "gru_ed1": 22}, {"sexo": 2, "gru_ed1": 22}]},),
    nota=(
        "Control del arnes, no evidencia de entidades repetidas: sin identificador, "
        "dos defunciones distintas pueden coincidir en las 59 variables. El censo "
        "hallo 225 duplicados nativos en el archivo completo."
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
        "var V1921 cod_dpto y V1922 cod_munic",
        "departamento y municipio donde ocurrio la defuncion, segun DIVIPOLA",
    ),
    nombre="Par departamento-municipio inexistente",
    definicion=(
        "La combinacion de codigo de departamento y codigo de municipio de "
        "ocurrencia no corresponde a una entidad territorial vigente segun "
        "DIVIPOLA. Cada codigo por separado puede ser valido."
    ),
    campos=("cod_dpto", "cod_munic"),
    predicado_fila=_b1,
    requiere_contexto=("divipola",),
    ejemplo={"cod_dpto": 8, "cod_munic": 1},
    contraejemplos=({"cod_dpto": 5, "cod_munic": 1},),
    nota="El DDI remite a DIVIPOLA sin incluirla (V1922 enumera 576 codigos sin departamento).",
)


def _regimen(regimenes: set, entidades: set):
    def pred(f, ctx) -> bool | None:
        par = _todos(f, "seg_social", "idadmisalud")
        if par is None:
            return None
        return par[0] in regimenes and par[1] in entidades

    return pred


_F_REG = "var V1945 seg_social catgry 1-5; var V1946 idadmisalud catgry 1-5"
_NOTA_DOMINIO = "Censo de candidatas: {n} evaluables, 0 violaciones nativas."

B2 = Instancia(
    id="B2_regimen_vs_administradora",
    fuente=_f(_F_REG, "1 Contributivo frente a 2 Entidad promotora de salud - Subsidiado"),
    nombre="Régimen contributivo con administradora del subsidiado",
    definicion="El regimen declarado y la clase de entidad administradora son incompatibles por definicion.",
    campos=("seg_social", "idadmisalud"),
    predicado_fila=_regimen({1}, {2}),
    ejemplo={"seg_social": 1, "idadmisalud": 2},
    contraejemplos=({"seg_social": 1, "idadmisalud": 1}, {"seg_social": 2, "idadmisalud": 2}),
    nota=_NOTA_DOMINIO.format(n="265.876"),
)

B3 = Instancia(
    id="B3_no_asegurado_con_administradora",
    fuente=_f(_F_REG, "5 No asegurado; las cinco clases de entidad administradora"),
    nombre="No asegurado con entidad administradora",
    definicion="Quien no esta afiliado a ningun regimen no puede tener entidad administradora.",
    campos=("seg_social", "idadmisalud"),
    predicado_fila=_regimen({5}, {1, 2, 3, 4, 5}),
    ejemplo={"seg_social": 5, "idadmisalud": 1},
    contraejemplos=({"seg_social": 5, "idadmisalud": None}, {"seg_social": 2, "idadmisalud": 2}),
    nota=(
        f"Censo de candidatas: {N_REGISTROS} evaluables, 0 violaciones; los 2.535 no "
        "asegurados traen idadmisalud nulo."
    ),
)

B4 = Instancia(
    id="B4_excepcion_o_especial_con_eps",
    fuente=_f(_F_REG, "3 Excepcion, 4 Especial frente a 1 EPS y 2 EPS - Subsidiado"),
    nombre="Régimen de excepción o especial con EPS",
    definicion="Los regimenes de excepcion y especial tienen entidades propias; una EPS los excluye.",
    campos=("seg_social", "idadmisalud"),
    predicado_fila=_regimen({3, 4}, {1, 2}),
    ejemplo={"seg_social": 3, "idadmisalud": 1},
    contraejemplos=({"seg_social": 3, "idadmisalud": 5}, {"seg_social": 4, "idadmisalud": 4}),
    nota=_NOTA_DOMINIO.format(n="265.876"),
)

B5 = Instancia(
    id="B5_contributivo_o_subsidiado_con_entidad_especial",
    fuente=_f(_F_REG, "1 Contributivo, 2 Subsidiado frente a 4 Entidad especial y 5 Entidad exceptuada"),
    nombre="Contributivo o subsidiado con entidad especial o exceptuada",
    definicion="Una entidad especial o exceptuada administra solo los regimenes especial y de excepcion.",
    campos=("seg_social", "idadmisalud"),
    predicado_fila=_regimen({1, 2}, {4, 5}),
    ejemplo={"seg_social": 1, "idadmisalud": 5},
    contraejemplos=({"seg_social": 1, "idadmisalud": 1}, {"seg_social": 3, "idadmisalud": 5}),
    nota=_NOTA_DOMINIO.format(n="265.876"),
)


def _b6(f, ctx) -> bool | None:
    par = _todos(f, "tipo_defun", "mu_parto")
    if par is None:
        return None
    return par[0] == 2 and par[1] in (1, 2)


B6 = Instancia(
    id="B6_no_fetal_muerta_antes_del_parto",
    fuente=_m(
        "D6 tipo de defuncion; D26 relacion con el parto",
        "No fetal: desaparicion permanente de todo signo de vida, cualquiera que sea el tiempo "
        "transcurrido desde el nacimiento con vida. Antes: fallecido antes del proceso de expulsion",
    ),
    nombre="Defunción no fetal ocurrida antes o durante el parto",
    definicion=(
        "Una defuncion no fetal supone nacimiento con vida; una muerte antes o durante "
        "el parto es, por definicion del mismo manual, fetal."
    ),
    campos=("tipo_defun", "mu_parto"),
    predicado_fila=_b6,
    ejemplo={"tipo_defun": 2, "mu_parto": 1},
    contraejemplos=({"tipo_defun": 2, "mu_parto": 3}, {"tipo_defun": 2, "mu_parto": 4}),
    nota=(
        "Censo de candidatas: 5.556 evaluables, 0 violaciones. Tipo testigo de P3: hay que "
        "leer dos definiciones (D6 y D26) para ver que se contradicen."
    ),
)


def _b7(f, ctx) -> bool | None:
    par = _todos(f, "gru_ed1", "gru_ed2")
    if par is None:
        return None
    return GRU_ED1_A_GRU_ED2.get(par[0]) != par[1]


B7 = Instancia(
    id="B7_edad_doble_codificacion",
    fuente=_f(
        "var V1933 gru_ed1 catgry 00-29; var V1934 gru_ed2 catgry 01-07",
        "dos agrupaciones de la edad del fallecido con cortes anidados",
    ),
    nombre="Grupos de edad del fallecido inconsistentes entre sí",
    definicion=(
        "Las dos agrupaciones de edad codifican el mismo hecho con cortes anidados: "
        "cada categoria de gru_ed1 cae en exactamente una de gru_ed2."
    ),
    campos=("gru_ed1", "gru_ed2"),
    predicado_fila=_b7,
    ejemplo={"gru_ed1": 22, "gru_ed2": 1},
    contraejemplos=({"gru_ed1": 22, "gru_ed2": 6}, {"gru_ed1": 6, "gru_ed2": 1}),
    nota=_NOTA_DOMINIO.format(n="268.163"),
)


def _b8(f, ctx) -> bool | None:
    par = _todos(f, "t_ges", "t_ges_agru_cie")
    return None if par is None else par not in PARES_GES_VALIDOS


B8 = Instancia(
    id="B8_ges_doble_codificacion",
    fuente=_f(
        "var V1952 t_ges catgry 1-5; var V1953 t_ges_agru_cie catgry 1-5",
        "3 De 28 a 37 frente a 3 De 28 a 36 y 4 De 37 a 41",
    ),
    nombre="Tiempo de gestación inconsistente entre sus dos codificaciones",
    definicion=(
        "Las dos agrupaciones del tiempo de gestacion difieren solo en la semana 37, de modo "
        "que (3,4) es el unico par cruzado legitimo."
    ),
    campos=("t_ges", "t_ges_agru_cie"),
    predicado_fila=_b8,
    ejemplo={"t_ges": 4, "t_ges_agru_cie": 3},
    contraejemplos=({"t_ges": 3, "t_ges_agru_cie": 4}, {"t_ges": 2, "t_ges_agru_cie": 2}),
    nota="Censo de candidatas: 5.157 evaluables, 0 violaciones; 485 pares (3,4).",
)


def _b9(f, ctx) -> bool | None:
    par = _todos(f, "t_ges", "peso_nac")
    if par is None:
        return None
    return par[0] in (1, 2) and par[1] == 8


B9 = Instancia(
    id="B9_peso_vs_gestacion",
    fuente=_met(
        "§2.3.8.1 validacion y consistencia",
        "El validador permite hacer cruces de valores logicos relacionando variables como peso, "
        "talla del recien nacido, con tiempo de gestacion, que tienen unos rangos validos",
    ),
    nombre="Peso al nacer incompatible con el tiempo de gestación",
    definicion=(
        "El peso del menor de un ano fallecido corresponde a la categoria superior "
        "mientras el tiempo de gestacion corresponde a las categorias de prematurez extrema."
    ),
    campos=("t_ges", "peso_nac"),
    predicado_fila=_b9,
    ejemplo={"t_ges": 1, "peso_nac": 8},
    contraejemplos=({"t_ges": 5, "peso_nac": 8}, {"t_ges": 1, "peso_nac": 1}),
    nota=(
        "Censo de candidatas: 4.864 evaluables, 0 violaciones. Misma instancia que B4 del "
        "primer caso, aqui con la fuente que alli llego tarde: la metodologia del productor."
    ),
)

# ---- F12: dominio declarado por el instrumento.

DOMINIOS_DECLARADOS: dict[str, set] = {
    "a_defun": {1, 2, 3, 9},
    "sit_defun": {1, 2, 3, 4, 5, 6, 9},
    "est_civil": {1, 2, 3, 4, 5, 6, 9},
    "gru_ed1": set(range(0, 30)),
    "gru_ed2": set(range(1, 8)),
    "nivel_edu": set(range(1, 14)) | {99},
    "p_pman_iris": {0, 1, 2, 3, 4, 5, 6, 8, 9},
    "cons_exp": {1, 2, 3, 4, 5, 6, 9},
    "asis_med": {1, 2, 3, 9},
    "idprofcer": {1, 2, 3, 4, 5, 6, 9},
    "hora": set(range(0, 24)) | {98, 99},
    "minutos": set(range(0, 60)) | {98, 99},
    "mes": set(range(1, 13)),
    "ano": {2023},
    "tipoformulario": {1, 2, 3},
}

VAR_DDI = {
    "a_defun": "V1923",
    "sit_defun": "V1924",
    "otrsitiode": "V1925",
    "tipo_defun": "V1926",
    "ano": "V1927",
    "mes": "V1928",
    "hora": "V1929",
    "minutos": "V1930",
    "est_civil": "V1932",
    "gru_ed1": "V1933",
    "gru_ed2": "V1934",
    "nivel_edu": "V1935",
    "ultcurfal": "V1936",
    "muerteporo": "V1937",
    "simuertepo": "V1938",
    "codpres": "V1941",
    "codptore": "V1942",
    "area_res": "V1944",
    "p_pman_iris": "V1947",
    "cons_exp": "V1948",
    "peso_nac": "V1954",
    "edad_madre": "V1955",
    "n_hijosv": "V1956",
    "niv_edum": "V1959",
    "ultcurmad": "V1960",
    "emb_fal": "V1961",
    "emb_sem": "V1962",
    "codocur": "V1964",
    "asis_med": "V1973",
    "idprofcer": "V1977",
    "tipoformulario": "V1979",
}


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
        nota=nota or _NOTA_DOMINIO.format(n=N_REGISTROS),
    )


B10 = _dominio(10, "a_defun", 4, (3, 9))
B11 = _dominio(11, "sit_defun", 7, (6, 9))
B12 = _dominio(12, "est_civil", 7, (6, 9))
B13 = _dominio(13, "gru_ed1", 30, (0, 29))
B14 = _dominio(14, "gru_ed2", 8, (1, 7))
B15 = _dominio(
    15,
    "nivel_edu",
    14,
    (13, 99),
    "13 = Ninguno esta por encima de 12 = Doctorado: la variable no es ordinal. "
    + _NOTA_DOMINIO.format(n=N_REGISTROS),
)
B16 = _dominio(
    16,
    "p_pman_iris",
    7,
    (0, 8),
    "El DDI salta el 7: 6 Desconocido, 8 Intervencion legal, 9 Guerra. "
    + _NOTA_DOMINIO.format(n=N_REGISTROS),
)
B17 = _dominio(17, "cons_exp", 7, (6, 9))
B18 = _dominio(18, "asis_med", 4, (3, 9))
B19 = _dominio(19, "idprofcer", 7, (6, 9))
B20 = _dominio(
    20,
    "hora",
    24,
    (0, 23),
    "Los microdatos publicados traen nulo donde el DDI declara 98 y 99. "
    "Censo de candidatas: 260.855 evaluables, 0 violaciones.",
)
B21 = _dominio(
    21,
    "minutos",
    60,
    (0, 59),
    "Censo de candidatas: 260.855 evaluables, 0 violaciones.",
)
B22 = _dominio(22, "mes", 13, (1, 12))
B23 = _dominio(23, "ano", 2022, (2023,))
B24 = _dominio(24, "tipoformulario", 4, (1, 3))


def _minimo(campo: str):
    def pred(f, ctx) -> bool | None:
        val = _v(f, campo)
        return None if val is None or not isinstance(val, int) else val < 1

    return pred


B25 = Instancia(
    id="B25_n_hijosv_minimo_declarado",
    fuente=_f("var V1956 n_hijosv", "numero de hijos nacidos vivos de la madre (incluyendo el presente)"),
    nombre="Hijos nacidos vivos menor que uno",
    definicion=(
        "En una defuncion no fetal el menor de un ano nacio vivo y la variable lo cuenta, "
        "de modo que su valor minimo es 1."
    ),
    campos=("n_hijosv",),
    predicado_fila=_minimo("n_hijosv"),
    ejemplo={"n_hijosv": 0},
    contraejemplos=({"n_hijosv": 1}, {"n_hijosv": 99}),
    nota="Censo de candidatas: 5.213 evaluables, 0 violaciones.",
)

# ---- F13: presencia condicionada a otro campo. Las secciones condicionales
# del certificado que el manual declara y el DDI no.


def _b28(f, ctx) -> bool | None:
    sitio = _v(f, "sit_defun")
    if sitio is None:
        return None
    return _presente(f, "otrsitiode") and sitio != SITIO_OTRO


B26 = Instancia(
    id="B26_otro_sitio_sin_sitio_otro",
    fuente=_m(
        "D4 sitio donde ocurrio la defuncion", "Al escoger la opcion otro sitio se habilita el campo de texto"
    ),
    nombre="Otro sitio diligenciado sin que el sitio sea 'Otro'",
    definicion="El campo que precisa el sitio solo aplica cuando el sitio declarado es 'Otro'.",
    campos=("sit_defun", "otrsitiode"),
    predicado_fila=_b28,
    ejemplo={"sit_defun": 1, "otrsitiode": "AMBULANCIA"},
    contraejemplos=({"sit_defun": 6, "otrsitiode": "AMBULANCIA"}, {"sit_defun": 1, "otrsitiode": None}),
    nota="Censo de candidatas: 265.585 evaluables, 0 violaciones; 7.693 con texto, todos con sitio 6",
)


def _b29(f, ctx) -> bool | None:
    grupo = _v(f, "gru_ed2")
    if grupo is None:
        return None
    return grupo != MENOR_DE_UN_ANO and _presente(f, "peso_nac")


B27 = Instancia(
    id="B27_peso_al_nacer_en_mayor_de_un_ano",
    fuente=_f(
        "var V1954 peso_nac catgry 0; var V1934 gru_ed2",
        "0 = N/A (Esta variable solo aplica para menores de un ano)",
    ),
    nombre="Peso al nacer en fallecido de un año o más",
    definicion="Los datos del parto (D26 a D30) solo aplican a la muerte fetal o del menor de un ano.",
    campos=("gru_ed2", "peso_nac"),
    predicado_fila=_b29,
    ejemplo={"gru_ed2": 6, "peso_nac": 5},
    contraejemplos=({"gru_ed2": 1, "peso_nac": 5}, {"gru_ed2": 6, "peso_nac": None}),
    nota="Censo de candidatas: 268.163 evaluables, 0 violaciones; 5.610 menores de un ano con peso.",
)


def _b30(f, ctx) -> bool | None:
    grupo = _v(f, "gru_ed2")
    if grupo is None:
        return None
    return grupo != MENOR_DE_UN_ANO and _presente(f, "edad_madre")


B28 = Instancia(
    id="B28_edad_de_la_madre_en_mayor_de_un_ano",
    fuente=_m(
        "D35 edad de la madre del feto o del menor de un ano fallecido",
        "edad de la madre en anos cumplidos al momento del fallecimiento del feto o menor de un ano",
    ),
    nombre="Edad de la madre en fallecido de un año o más",
    definicion="Los datos de la madre (D31 a D40) solo aplican a la muerte fetal o del menor de un ano.",
    campos=("gru_ed2", "edad_madre"),
    predicado_fila=_b30,
    ejemplo={"gru_ed2": 4, "edad_madre": 3},
    contraejemplos=({"gru_ed2": 1, "edad_madre": 3}, {"gru_ed2": 4, "edad_madre": None}),
    nota="Censo de candidatas: 268.163 evaluables, 0 violaciones.",
)


def _b31(f, ctx) -> bool | None:
    sexo = _v(f, "sexo")
    if sexo is None:
        return None
    return sexo == 1 and _presente(f, "emb_fal")


B29 = Instancia(
    id="B29_embarazo_en_fallecido_masculino",
    fuente=_m(
        "D41 estuvo embarazada; D13 sexo del fallecido",
        "Este campo es obligatorio en los casos de defunciones de mujeres en edad fertil entre 10 y 54 anos",
    ),
    nombre="Pregunta de embarazo respondida para un fallecido masculino",
    definicion="La seccion de mujeres en edad fertil (D41, D42) solo aplica a fallecidas.",
    campos=("sexo", "emb_fal"),
    predicado_fila=_b31,
    ejemplo={"sexo": 1, "emb_fal": 2},
    contraejemplos=({"sexo": 2, "emb_fal": 2}, {"sexo": 1, "emb_fal": None}),
    nota=f"Censo de candidatas: {N_REGISTROS} evaluables, 0 violaciones; 16.429 fallecidas con respuesta.",
)


def _b32(f, ctx) -> bool | None:
    grupo = _v(f, "gru_ed1")
    if grupo is None:
        return None
    return grupo not in EDAD_FERTIL_GRU_ED1 and _presente(f, "emb_fal")


B30 = Instancia(
    id="B30_embarazo_fuera_de_edad_fertil",
    fuente=_m(
        "D41 estuvo embarazada; D16 edad del fallecido",
        "obligatorio en los casos de defunciones de mujeres en edad fertil entre 10 y 54 anos",
    ),
    nombre="Pregunta de embarazo respondida fuera de los 10 a 54 años",
    definicion="La seccion de mujeres en edad fertil aplica entre los 10 y los 54 anos (gru_ed1 10 a 18).",
    campos=("gru_ed1", "emb_fal"),
    predicado_fila=_b32,
    ejemplo={"gru_ed1": 24, "emb_fal": 2},
    contraejemplos=({"gru_ed1": 12, "emb_fal": 2}, {"gru_ed1": 24, "emb_fal": None}),
    nota="Censo de candidatas: 268.163 evaluables, 0 violaciones.",
)


def _b33(f, ctx) -> bool | None:
    fal = _v(f, "emb_fal")
    if fal is None:
        return None
    return fal == 1 and _presente(f, "emb_sem")


B31 = Instancia(
    id="B31_embarazada_al_morir_con_pregunta_posterior",
    fuente=_m(
        "D41 estuvo embarazada",
        "1. Cuando fallecio 2. En los ultimos 42 dias 3. Entre los 43 dias y un ano 4. No",
    ),
    nombre="Embarazada al fallecer con la pregunta de las seis semanas respondida",
    definicion=(
        "D41 es una sola pregunta de respuesta unica que el DDI reparte en tres variables "
        "en cascada: si estaba embarazada al fallecer, las siguientes no se formulan."
    ),
    campos=("emb_fal", "emb_sem"),
    predicado_fila=_b33,
    ejemplo={"emb_fal": 1, "emb_sem": 2},
    contraejemplos=({"emb_fal": 2, "emb_sem": 2}, {"emb_fal": 1, "emb_sem": None}),
    nota="Censo de candidatas: 16.163 evaluables, 0 violaciones; las 80 embarazadas al morir sin emb_sem",
)


def _b34(f, ctx) -> bool | None:
    manera = _v(f, "p_pman_iris")
    if manera is None:
        return None
    return manera == MANERA_NATURAL and _presente(f, "codocur")


B32 = Instancia(
    id="B32_lugar_del_hecho_en_muerte_natural",
    fuente=_f(
        "var V1964 codocur; var V1947 p_pman_iris catgry 0",
        "Departamento de ocurrencia del hecho cuando es muerte violencia; 0 = Natural (Enfermedad)",
    ),
    nombre="Lugar del hecho violento en una muerte natural",
    definicion="El departamento de ocurrencia del hecho (D45) solo aplica a las muertes no naturales.",
    campos=("p_pman_iris", "codocur"),
    predicado_fila=_b34,
    ejemplo={"p_pman_iris": 0, "codocur": 11},
    contraejemplos=({"p_pman_iris": 1, "codocur": 11}, {"p_pman_iris": 0, "codocur": None}),
    nota=(
        f"Censo de candidatas: {N_REGISTROS} evaluables, 112 violaciones nativas (0,05 %): "
        "muertes certificadas como naturales con lugar del hecho. Por debajo del umbral de "
        "revision del preregistro; las filas quedan protegidas."
    ),
)


def _b35(f, ctx) -> bool | None:
    causa = _v(f, "muerteporo")
    if causa is None:
        return None
    return causa != 1 and _presente(f, "simuertepo")


B33 = Instancia(
    id="B33_accidente_de_trabajo_sin_ocupacion_causa",
    fuente=_m(
        "D18 la ocupacion pudo ser causa o estar asociada con la muerte",
        "Si la respuesta es SI se habilitara solo la opcion de Trabajo para obtener ingresos: "
        "1. Accidente de trabajo 2. Enfermedad profesional",
    ),
    nombre="Tipo de relación laboral sin que la ocupación sea causa",
    definicion="La clase de relacion laboral (accidente o enfermedad) solo aplica si la ocupacion fue causa.",
    campos=("muerteporo", "simuertepo"),
    predicado_fila=_b35,
    ejemplo={"muerteporo": 2, "simuertepo": 1},
    contraejemplos=({"muerteporo": 1, "simuertepo": 1}, {"muerteporo": 2, "simuertepo": None}),
    nota="Censo de candidatas: 223.394 evaluables, 0 violaciones; 138 con ocupacion causa y relacion",
)


def _b36(f, ctx) -> bool | None:
    pais = _crudo(f, "codpres")
    if not isinstance(pais, int):
        return None
    return pais != COLOMBIA and _presente(f, "area_res")


B34 = Instancia(
    id="B34_residencia_extranjera_con_area",
    fuente=_m(
        "D21 area de residencia del fallecido",
        "En el caso que el pais de residencia habitual no sea Colombia, se deshabilita el campo Area",
    ),
    nombre="Residencia en el extranjero con área de residencia colombiana",
    definicion="Un pais de residencia distinto de Colombia excluye el area de residencia.",
    campos=("codpres", "area_res"),
    predicado_fila=_b36,
    ejemplo={"codpres": 862, "area_res": 1},
    contraejemplos=({"codpres": 170, "area_res": 1}, {"codpres": 862, "area_res": None}),
    nota=(
        f"Censo de candidatas: {N_REGISTROS} evaluables, 0 violaciones; los 825 residentes en el "
        "extranjero traen area, departamento y municipio nulos."
    ),
)


def _b37(f, ctx) -> bool | None:
    sitio = _v(f, "sit_defun")
    if sitio is None:
        return None
    return sitio in INSTITUCION_DE_SALUD and not _presente(f, "hora")


B35 = Instancia(
    id="B35_hora_ausente_en_institucion_de_salud",
    fuente=_m(
        "D8 hora en que ocurrio la defuncion",
        "La opcion sin establecer aplica para las defunciones ocurridas en domicilio u otro lugar. "
        "El dato es obligatorio cuando la defuncion ocurre en institucion de salud",
    ),
    nombre="Hora sin establecer en una defunción ocurrida en institución de salud",
    definicion="La hora es obligatoria cuando la defuncion ocurre en hospital, clinica o centro de salud.",
    campos=("sit_defun", "hora"),
    predicado_fila=_b37,
    ejemplo={"sit_defun": 1, "hora": None},
    contraejemplos=({"sit_defun": 3, "hora": None}, {"sit_defun": 1, "hora": 14}),
    nota=(
        "Censo de candidatas: 170.967 evaluables, 1.336 violaciones nativas (0,78 %), la tasa mas "
        "alta del registro y aun bajo el umbral de revision; fuera de institucion la hora falta "
        "en el 6,4 %. Es la unica regla del bloque que el certificador incumple con frecuencia."
    ),
)


def _b38(f, ctx) -> bool | None:
    if "hora" not in f or "minutos" not in f:
        return None
    return _presente(f, "hora") != _presente(f, "minutos")


B36 = Instancia(
    id="B36_hora_y_minutos_desparejados",
    fuente=_m(
        "D8 hora en que ocurrio la defuncion",
        "Hace referencia a la hora y minutos en que ocurrio la defuncion",
    ),
    nombre="Hora establecida sin minutos, o minutos sin hora",
    definicion="Hora y minutos son un solo dato del certificado: se establecen o se omiten juntos.",
    campos=("hora", "minutos"),
    predicado_fila=_b38,
    ejemplo={"hora": 14, "minutos": None},
    contraejemplos=({"hora": 14, "minutos": 30}, {"hora": None, "minutos": None}),
    nota=f"Censo de candidatas: {N_REGISTROS} evaluables, 0 violaciones; 7.556 sin hora ni minutos.",
)

# ---- F15: codigo contra catalogo externo.


def _b39(f, ctx) -> bool | None:
    iso = ctx.get("iso")
    if iso is None:
        return None
    pais = _crudo(f, "codpres")
    return None if not isinstance(pais, int) else pais not in iso


B37 = Instancia(
    id="B37_codpres_iso3166",
    fuente=_f("var V1941 codpres catgry", "codigos numericos de pais; 170 = Colombia"),
    nombre="País de residencia fuera de ISO 3166-1 numérico",
    definicion="El codigo de pais no corresponde a ningun pais del catalogo ISO 3166-1.",
    campos=("codpres",),
    predicado_fila=_b39,
    requiere_contexto=("iso",),
    ejemplo={"codpres": 999},
    contraejemplos=({"codpres": 170}, {"codpres": 862}),
    nota=f"Censo de candidatas: {N_REGISTROS} evaluables, 0 violaciones.",
)

# ---- F16: rango declarado condicionado por otro campo. Forma nueva en este caso.


def _grado_por_nivel(campo_nivel: str, campo_grado: str):
    def pred(f, ctx) -> bool | None:
        par = _todos(f, campo_nivel, campo_grado)
        if par is None:
            return None
        nivel, grado = par
        rango = RANGO_GRADO_POR_NIVEL.get(nivel)
        if rango is None or not isinstance(grado, int):
            return None
        return not (rango[0] <= grado <= rango[1])

    return pred


_CITA_GRADOS = (
    "Preescolar: permite valores entre 1-3. Basica primaria: 1-5. Basica Secundaria: 6-9. "
    "Media academica o clasica: 10-11. Media tecnica: 10-11. Normalista: 10-13. Tecnica "
    "Profesional: 1-2. Tecnologica: 1-3. Profesional: 1-6. Especializacion: 1-2. Maestria: 1-3. "
    "Doctorado: 1-6"
)

B38 = Instancia(
    id="B38_grado_fuera_del_rango_del_nivel",
    fuente=_m("D17 ultimo ano de estudios que aprobo el fallecido", _CITA_GRADOS),
    nombre="Último grado aprobado fuera del rango que admite el nivel educativo",
    definicion="El rango valido del ultimo grado aprobado depende del nivel educativo declarado.",
    campos=("nivel_edu", "ultcurfal"),
    predicado_fila=_grado_por_nivel("nivel_edu", "ultcurfal"),
    ejemplo={"nivel_edu": 2, "ultcurfal": 8},
    contraejemplos=(
        {"nivel_edu": 2, "ultcurfal": 5},
        {"nivel_edu": 6, "ultcurfal": 13},
        {"nivel_edu": 13, "ultcurfal": 0},
    ),
    nota="Censo de candidatas: 164.157 evaluables, 0 violaciones nativas.",
)

B39 = Instancia(
    id="B39_grado_de_la_madre_fuera_del_rango_del_nivel",
    fuente=_m("D38 ultimo ano de estudios que aprobo la madre", _CITA_GRADOS),
    nombre="Último grado aprobado por la madre fuera del rango de su nivel",
    definicion="Misma tabla de rangos que D17, aplicada a la madre del menor de un ano.",
    campos=("niv_edum", "ultcurmad"),
    predicado_fila=_grado_por_nivel("niv_edum", "ultcurmad"),
    ejemplo={"niv_edum": 3, "ultcurmad": 11},
    contraejemplos=({"niv_edum": 3, "ultcurmad": 9}, {"niv_edum": 9, "ultcurmad": 5}),
    nota="Censo de candidatas: 3.660 evaluables, 0 violaciones nativas.",
)

# --------------------------------------------------------------------------
# Formas: las del primer caso, con las instancias de esta fuente, mas F16.
# --------------------------------------------------------------------------

F1 = replace(_F1, instancias=(A1,))
F2 = replace(_F2, instancias=(A2,))
F3 = replace(_F3, instancias=(A3,))
F4 = replace(_F4, instancias=(A4,))
F5 = replace(_F5, instancias=(B1,))
F6 = replace(_F6, instancias=(B2, B3, B4, B5, B6))
F9 = replace(_F9, instancias=(B9,))
F11 = replace(_F11, instancias=(B7, B8))
F12 = replace(
    _F12,
    instancias=(B10, B11, B12, B13, B14, B15, B16, B17, B18, B19, B20, B21, B22, B23, B24, B25),
)
F13 = replace(_F13, instancias=(B26, B27, B28, B29, B30, B31, B32, B33, B34, B35, B36))
F15 = replace(_F15, instancias=(B37,))

F16 = FormaFallo(
    id="F16_rango_condicionado_por_otro_campo",
    nombre="Rango declarado condicionado por la categoría de otro campo",
    definicion=(
        "Un valor numerico cae fuera del rango que la documentacion admite para la "
        "categoria que otro campo del registro declara."
    ),
    criterio=(
        "Pertenece a esta forma toda regla en la que el rango admisible de un campo "
        "numerico lo fija la categoria de otro campo. Se distingue de F12 en que el "
        "rango no es propio del campo sino condicional; de F6 en que compara una "
        "magnitud con un rango y no dos categorias; y de F13 en que exige un valor "
        "presente y juzga su contenido."
    ),
    procedencia=Procedencia.DEFINICION_VARIABLE,
    alcance=Alcance.INTRAFILA,
    dimensiones=(Dimension.VALIDEZ, Dimension.CONSISTENCIA),
    instancias=(B38, B39),
    nota=(
        "Forma abierta por el segundo caso de estudio. El primer caso no la necesito "
        "porque el DDI de F35 documenta ultcurmad solo por su codigo de faltante y el "
        "manual entro al experimento con el registro ya congelado. Es la prueba de "
        "saturacion que una taxonomia de un solo caso no puede dar."
    ),
)

FORMAS: tuple[FormaFallo, ...] = (F1, F2, F3, F4, F5, F6, F9, F11, F12, F13, F15, F16)

# --------------------------------------------------------------------------
# Bloque C: casos legitimos. Criterio de admision de ADR-008: legitimidad
# documental, ninguna instancia los marca, rareza, y cercania a una instancia.
# La poblacion de cada familia en el archivo completo va en la descripcion.
# --------------------------------------------------------------------------


def _entre(fila, campo, validos) -> bool:
    val = _v(fila, campo)
    return val is not None and val in validos


def _sel_c1(f) -> bool:
    """Menor de un ano con datos del parto completos."""
    return _v(f, "gru_ed2") == MENOR_DE_UN_ANO and _entre(f, "peso_nac", set(range(1, 9)))


def _sel_c2(f) -> bool:
    """Fallecida que estuvo embarazada en el ultimo ano (cualquiera de las tres respuestas)."""
    return any(_v(f, c) == 1 for c in ("emb_fal", "emb_sem", "emb_mes"))


def _sel_c3(f) -> bool:
    """Defuncion fuera de institucion de salud con hora sin establecer."""
    return _entre(f, "sit_defun", {3, 4, 5, 6}) and not _presente(f, "hora")


def _sel_c4(f) -> bool:
    return _v(f, "sexo") == 3


def _sel_c5(f) -> bool:
    """Muerte no natural con departamento del hecho diligenciado."""
    return _entre(f, "p_pman_iris", MANERAS_NO_NATURALES) and _presente(f, "codocur")


def _sel_c6(f) -> bool:
    """Regimen de excepcion con entidad exceptuada."""
    return _v(f, "seg_social") == 3 and _v(f, "idadmisalud") == 5


def _sel_c7(f) -> bool:
    """Centenario: 100 anos y mas en ambas agrupaciones."""
    return _v(f, "gru_ed1") == 28 and _v(f, "gru_ed2") == 6


def _sel_c8(f) -> bool:
    """Profesional con seis anos aprobados: el tope del rango que el manual admite."""
    return _v(f, "nivel_edu") == 9 and _v(f, "ultcurfal") == 6


def _sel_c9(f) -> bool:
    """La ocupacion fue causa, con la clase de relacion laboral diligenciada."""
    return _v(f, "muerteporo") == 1 and _entre(f, "simuertepo", {1, 2})


def _sel_c10(f) -> bool:
    """Residente en el extranjero sin area ni departamento de residencia."""
    pais = _crudo(f, "codpres")
    return isinstance(pais, int) and pais != COLOMBIA and not _presente(f, "area_res")


def _sel_c11(f) -> bool:
    """Edad desconocida, codificada como tal en las dos agrupaciones."""
    return _crudo(f, "gru_ed1") == 29 and _crudo(f, "gru_ed2") == 7


def _sel_c12(f) -> bool:
    """Otro sitio con el texto que lo precisa."""
    return _v(f, "sit_defun") == SITIO_OTRO and _presente(f, "otrsitiode")


CASOS_LEGITIMOS: tuple[CasoLegitimo, ...] = (
    CasoLegitimo(
        id="C1_menor_de_un_ano_con_datos_del_parto",
        fuente=_f("var V1934 gru_ed2 catgry 01; var V1954 peso_nac catgry 1-8", "01 = Menor de 1 ano"),
        selector=_sel_c1,
        nombre="Menor de un año con los datos del parto diligenciados",
        descripcion="La seccion condicional aplica y esta completa. 5.287 registros.",
        ejemplo={"gru_ed2": 1, "gru_ed1": 5, "peso_nac": 5, "t_ges": 4, "t_ges_agru_cie": 4, "mu_parto": 3},
        tipos_que_no_debe_disparar=(
            "B27_peso_al_nacer_en_mayor_de_un_ano",
            "B28_edad_de_la_madre_en_mayor_de_un_ano",
            "B6_no_fetal_muerta_antes_del_parto",
        ),
    ),
    CasoLegitimo(
        id="C2_fallecida_embarazada_en_el_ultimo_ano",
        fuente=_m(
            "D41 estuvo embarazada",
            "1. Cuando fallecio 2. En los ultimos 42 dias 3. Entre los 43 dias y un ano",
        ),
        selector=_sel_c2,
        nombre="Mujer en edad fértil que estuvo embarazada en el último año",
        descripcion="Respuesta afirmativa en alguna de las tres variables en cascada. 508 registros.",
        ejemplo={"sexo": 2, "gru_ed1": 13, "emb_fal": 1, "emb_sem": None, "emb_mes": None},
        tipos_que_no_debe_disparar=(
            "B29_embarazo_en_fallecido_masculino",
            "B30_embarazo_fuera_de_edad_fertil",
            "B31_embarazada_al_morir_con_pregunta_posterior",
        ),
    ),
    CasoLegitimo(
        id="C3_hora_sin_establecer_fuera_de_institucion",
        fuente=_m(
            "D8 hora en que ocurrio la defuncion",
            "sin establecer aplica para las defunciones ocurridas en domicilio u otro lugar",
        ),
        selector=_sel_c3,
        nombre="Defunción en domicilio o vía pública sin hora establecida",
        descripcion="El manual admite la omision fuera de institucion de salud. 6.220 registros.",
        ejemplo={"sit_defun": 5, "hora": None, "minutos": None},
        tipos_que_no_debe_disparar=(
            "B35_hora_ausente_en_institucion_de_salud",
            "B36_hora_y_minutos_desparejados",
            "A1_nulo_campo_obligatorio",
        ),
    ),
    CasoLegitimo(
        id="C4_sexo_indeterminado",
        fuente=_f("var V1931 sexo catgry 3", "3 = Indeterminado"),
        selector=_sel_c4,
        nombre="Sexo indeterminado",
        descripcion="Tercera categoria declarada de la variable. 40 registros, bajo el cupo.",
        ejemplo={"sexo": 3},
        tipos_que_no_debe_disparar=("A2_valor_fuera_de_dominio", "F2_valor_fuera_del_dominio"),
    ),
    CasoLegitimo(
        id="C5_muerte_no_natural_con_lugar_del_hecho",
        fuente=_f("var V1947 p_pman_iris catgry 1,2,4; var V1964 codocur", "cuando es muerte violencia"),
        selector=_sel_c5,
        nombre="Muerte no natural con el departamento del hecho diligenciado",
        descripcion="La seccion de muertes no naturales aplica. 30.590 registros.",
        ejemplo={"p_pman_iris": 2, "codocur": 11, "codmunoc": 1},
        tipos_que_no_debe_disparar=(
            "B32_lugar_del_hecho_en_muerte_natural",
            "B16_p_pman_iris_dominio_declarado",
        ),
    ),
    CasoLegitimo(
        id="C6_regimen_de_excepcion_con_entidad_exceptuada",
        fuente=_f(_F_REG, "3 Excepcion; 5 Entidad exceptuada de salud"),
        selector=_sel_c6,
        nombre="Régimen de excepción con entidad exceptuada",
        descripcion="Par legitimo de cola (2,7 %) cuyos nombres no se parecen. 7.152 registros.",
        ejemplo={"seg_social": 3, "idadmisalud": 5},
        tipos_que_no_debe_disparar=("F6_categorias_mutuamente_excluyentes",),
    ),
    CasoLegitimo(
        id="C7_centenario",
        fuente=_f(
            "var V1933 gru_ed1 catgry 28; var V1934 gru_ed2 catgry 06",
            "28 = De 100 anos y mas; 06 = De 65 y mas anos",
        ),
        selector=_sel_c7,
        nombre="Fallecido de cien años o más",
        descripcion="Cola superior de la edad, consistente en las dos agrupaciones. 2.400 registros.",
        ejemplo={"gru_ed1": 28, "gru_ed2": 6},
        tipos_que_no_debe_disparar=("B7_edad_doble_codificacion", "B13_gru_ed1_dominio_declarado"),
    ),
    CasoLegitimo(
        id="C8_profesional_con_seis_anos",
        fuente=_m(
            "D17 ultimo ano de estudios que aprobo el fallecido", "Profesional: permite valores entre 1-6"
        ),
        selector=_sel_c8,
        nombre="Profesional con seis años aprobados",
        descripcion="Tope del rango admitido; el grueso de los profesionales declara cinco. 1.498 registros.",
        ejemplo={"nivel_edu": 9, "ultcurfal": 6},
        tipos_que_no_debe_disparar=("B38_grado_fuera_del_rango_del_nivel", "B15_nivel_edu_dominio_declarado"),
    ),
    CasoLegitimo(
        id="C9_ocupacion_causa_con_relacion_laboral",
        fuente=_m(
            "D18 la ocupacion pudo ser causa",
            "Si la respuesta es SI: 1. Accidente de trabajo 2. Enfermedad profesional",
        ),
        selector=_sel_c9,
        nombre="Ocupación causa de la muerte con la relación laboral diligenciada",
        descripcion="La seccion condicional aplica y esta completa. 138 registros.",
        ejemplo={"muerteporo": 1, "simuertepo": 1},
        tipos_que_no_debe_disparar=("B33_accidente_de_trabajo_sin_ocupacion_causa",),
    ),
    CasoLegitimo(
        id="C10_residente_en_el_extranjero",
        fuente=_m(
            "D21 area de residencia del fallecido",
            "si el pais de residencia habitual no es Colombia, se deshabilita el campo Area",
        ),
        selector=_sel_c10,
        nombre="Residente en el extranjero sin área ni departamento de residencia",
        descripcion="Los campos deshabilitados vienen nulos, como el manual prescribe. 825 registros.",
        ejemplo={"codpres": 862, "area_res": None, "codptore": None, "codmunre": None},
        tipos_que_no_debe_disparar=("B34_residencia_extranjera_con_area", "B37_codpres_iso3166"),
    ),
    CasoLegitimo(
        id="C11_edad_desconocida",
        fuente=_f(
            "var V1933 gru_ed1 catgry 29; var V1934 gru_ed2 catgry 07",
            "29 = Edad desconocida; 07 = Edad desconocida",
        ),
        selector=_sel_c11,
        nombre="Edad desconocida en las dos agrupaciones",
        descripcion="Codigo de faltante consistente, no un fallo. 248 registros.",
        ejemplo={"gru_ed1": 29, "gru_ed2": 7},
        tipos_que_no_debe_disparar=(
            "B7_edad_doble_codificacion",
            "A1_nulo_campo_obligatorio",
            "B13_gru_ed1_dominio_declarado",
        ),
    ),
    CasoLegitimo(
        id="C12_otro_sitio_con_texto",
        fuente=_m(
            "D4 sitio donde ocurrio la defuncion",
            "Al escoger la opcion otro sitio se habilita el campo de texto",
        ),
        selector=_sel_c12,
        nombre="Otro sitio con el texto que lo precisa",
        descripcion="El campo condicional aplica y esta diligenciado. 7.693 registros.",
        ejemplo={"sit_defun": 6, "otrsitiode": "AMBULANCIA"},
        tipos_que_no_debe_disparar=("B26_otro_sitio_sin_sitio_otro", "B11_sit_defun_dominio_declarado"),
    ),
)

# --------------------------------------------------------------------------
# Cierre facetado: Procedencia x Alcance, 20 celdas, todas declaradas.
# --------------------------------------------------------------------------

P, A = Procedencia, Alcance
POB, VAC, IMP = EstadoCelda.POBLADA, EstadoCelda.VACIA_JUSTIFICADA, EstadoCelda.IMPOSIBLE

CIERRE = {
    (P.DISTRIBUCION, A.UNIVARIADO): Celda(POB),
    (P.DISTRIBUCION, A.INTRAFILA): Celda(
        VAC,
        "Reglas multivariadas inducidas de correlaciones observadas. Ninguno de los "
        "perfiladores evaluados las genera; sin herramienta que las produzca la celda no es medible.",
    ),
    (P.DISTRIBUCION, A.INTRATABLA): Celda(POB),
    (P.DISTRIBUCION, A.REFERENCIAL): Celda(
        VAC,
        "Aproximacion observacional a un catalogo. Misma justificacion que en el primer caso.",
    ),
    (P.DISTRIBUCION, A.TEMPORAL): Celda(
        VAC,
        "Deriva de distribucion: capa de observabilidad, no arnes de inyeccion.",
    ),
    (P.DEFINICION_VARIABLE, A.UNIVARIADO): Celda(POB),
    (P.DEFINICION_VARIABLE, A.INTRAFILA): Celda(POB),
    (P.DEFINICION_VARIABLE, A.INTRATABLA): Celda(
        VAC,
        "Unicidad sobre una llave declarada por el instrumento. El certificado de defuncion "
        "tiene numero (D1) y documento del fallecido (D10, D11), pero los microdatos no los exponen.",
    ),
    (P.DEFINICION_VARIABLE, A.REFERENCIAL): Celda(
        IMP,
        "Vacia por definicion: si el predicado contrasta contra una autoridad externa, la "
        "procedencia deja de ser la definicion de la variable.",
    ),
    (P.DEFINICION_VARIABLE, A.TEMPORAL): Celda(
        VAC,
        "Variables monotonas o acumulativas entre periodos. No aplica a una carga anual unica.",
    ),
    (P.CATALOGO_EXTERNO, A.UNIVARIADO): Celda(POB),
    (P.CATALOGO_EXTERNO, A.INTRAFILA): Celda(
        VAC,
        "Consistencia entre campos con criterio de un catalogo sin contrastar contra el. "
        "Candidata: la causa basica (c_bas1, CIE-10) frente al sexo y la edad del fallecido, "
        "que exige las tablas de causas por sexo y edad de la OPS; fuera del alcance.",
    ),
    (P.CATALOGO_EXTERNO, A.INTRATABLA): Celda(
        IMP,
        "Vacia por definicion: la intervencion de un catalogo externo hace que el alcance sea referencial.",
    ),
    (P.CATALOGO_EXTERNO, A.REFERENCIAL): Celda(POB),
    (P.CATALOGO_EXTERNO, A.TEMPORAL): Celda(
        VAC,
        "Vigencia del catalogo: DIVIPOLA y la CIE-10 cambian entre anos. Trabajo futuro.",
    ),
    (P.DEFINICIONES_CRUZADAS, A.UNIVARIADO): Celda(
        IMP,
        "Vacia por definicion: confrontar dos definiciones exige al menos dos campos.",
    ),
    (P.DEFINICIONES_CRUZADAS, A.INTRAFILA): Celda(POB),
    (P.DEFINICIONES_CRUZADAS, A.INTRATABLA): Celda(
        VAC,
        "Dos definiciones del mismo hecho entre filas relacionadas, por ejemplo entre los "
        "fallecidos de un mismo parto multiple. tipo_emb no permite reconstruir el vinculo.",
    ),
    (P.DEFINICIONES_CRUZADAS, A.REFERENCIAL): Celda(
        VAC,
        "Una de las dos definiciones vive en un catalogo externo. No se identificaron instancias.",
    ),
    (P.DEFINICIONES_CRUZADAS, A.TEMPORAL): Celda(
        VAC,
        "Recodificacion del instrumento entre versiones. Trabajo futuro.",
    ),
}

# Manifiesto de saturacion documental: las 59 variables del fichero F38, cada
# una con decision registrada en docs/fuentes/saturacion_F38.md.
VARIABLES_REVISADAS = (
    "cod_dpto", "cod_munic", "a_defun", "sit_defun", "otrsitiode", "tipo_defun", "ano", "mes", "hora",
    "minutos", "sexo", "est_civil", "gru_ed1", "gru_ed2", "nivel_edu", "ultcurfal", "muerteporo",
    "simuertepo", "ocupacion", "idpertet", "codpres", "codptore", "codmunre", "area_res", "seg_social",
    "idadmisalud", "p_pman_iris", "cons_exp", "mu_parto", "t_parto", "tipo_emb", "t_ges",
    "t_ges_agru_cie", "peso_nac", "edad_madre", "n_hijosv", "n_hijosm", "est_civm", "niv_edum",
    "ultcurmad", "emb_fal", "emb_sem", "emb_mes", "codocur", "codmunoc", "c_muerte", "c_muerteb",
    "c_muertec", "c_muerted", "c_muertee", "c_muertef", "c_muerteg", "asis_med", "causa_mult", "c_bas1",
    "causa_667", "idprofcer", "cau_homol", "tipoformulario",
)  # fmt: skip

REGISTRO = Registro(
    dominio="DANE EEVV Defunciones no fetales 2023",
    version=VERSION,
    formas=FORMAS,
    casos_legitimos=CASOS_LEGITIMOS,
    cierre=CIERRE,
    variables_revisadas=VARIABLES_REVISADAS,
    fuentes_recorridas=(
        _f("fichero F38, 59 variables"),
        _m("certificado de defuncion, variables D1 a D58"),
        _met("§2.3.8.1"),
    ),
    notas=(
        "Segundo caso de estudio. 43 instancias en 12 formas, 11 del primer caso y una nueva "
        "(F16). Censo contra el archivo completo el 14 de octubre de 2026: dos instancias con "
        "violaciones nativas (B32, B35), ambas bajo el umbral de revision."
    ),
)

# Catalogo minimo para que la compuerta pueda ejecutar los predicados
# referenciales sin descargar DIVIPOLA. Comparte el diccionario con el primer caso.
registrar_contexto_prueba(divipola={(5, 1), (5, 88), (11, 1)}, iso={170, 862, 218, 76})
