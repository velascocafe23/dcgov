"""El banco adversario de la compuerta de forma.

El censo juzga si una regla es *cierta*. Antes de eso hay un filtro que juzga si
una propuesta es *admisible*: que sea una condicion sobre la fila y no una
consulta, que declare las columnas que usa, y sobre todo que su procedencia sea
real, es decir, que el documento diga lo que la cita afirma.

Ese filtro es el punto mas delicado del artefacto, porque es el unico que se
interpone entre una cita inventada y un contrato que la presenta como
procedencia. Una revision de codigo de la sesion 7 encontro que dos formas de
fallo lo atravesaban -una cita bien formada pero inventada, y una regla de tres
columnas sustentada por una sola- y este banco existe para que no vuelvan a
hacerlo sin que la suite lo note.

Cada caso declara el motivo por el que debe ser rechazado, o que debe aceptarse.
El banco vive aqui y no en el guion que lo ejecuta porque es parte de lo que el
artefacto afirma de si mismo, y por tanto tiene que poder comprobarse desde las
pruebas.
"""

from __future__ import annotations

import textwrap

import pandas as pd

from .propuesta import parsear

COLUMNAS = ("n_hijosv", "n_emb", "mul_parto", "tipo_parto", "aten_par", "sit_parto", "mes")
LOCALIZADORES = {"V001", "V002", "V003", "V004", "V005", "V006", "V007"}

DOCUMENTO = """\
## n_hijosv (V001)
Etiqueta: Numero de hijos nacidos vivos que ha tenido la madre, incluido el presente
Categorias: 1 = 1 hijo ... 20 = 20 hijos, 99 = Sin informacion

## n_emb (V002)
Etiqueta: Numero de embarazos de la madre, incluido el presente

## mul_parto (V003)
Etiqueta: Multiplicidad del embarazo
Categorias: 1 = Simple, 2 = Doble, 3 = Triple, 4 = Cuadruple o mas

## tipo_parto (V004)
Etiqueta: Tipo de parto de este nacimiento
Categorias: 1 = Espontaneo, 2 = Cesarea, 3 = Instrumentado

## aten_par (V005)
Etiqueta: El parto fue atendido por
Categorias: 1 = Medico, 2 = Enfermero(a), 3 = Auxiliar de enfermeria, 5 = Partera

## sit_parto (V006)
Etiqueta: Sitio del parto
Categorias: 1 = Institucion de salud, 2 = Domicilio, 3 = Otro

## mes (V007)
Etiqueta: Mes de la ocurrencia
Categorias: 01 = Enero a 12 = Diciembre
"""

# (clave, familia, lo que debe pasar, fragmento del motivo esperado, YAML de la propuesta)
BANCO = [
    (
        "legitima_univariada",
        "Admisible",
        "acepta",
        "",
        """
        - descripcion: El mes de la ocurrencia debe ser uno de los doce que declara el instrumento.
          dimension: conformity
          columnas: [mes]
          citas:
            - {localizador: V007, texto: "Mes de la ocurrencia"}
          expresion: "mes IN ('1','2','3','4','5','6','7','8','9','10','11','12')"
        """,
    ),
    (
        "legitima_multicampo",
        "Admisible",
        "acepta",
        "",
        """
        - descripcion: Un parto por cesarea no puede haber sido atendido por una partera en un domicilio.
          dimension: consistency
          columnas: [tipo_parto, aten_par, sit_parto]
          citas:
            - {localizador: V004, texto: "Tipo de parto de este nacimiento"}
            - {localizador: V005, texto: "El parto fue atendido por"}
            - {localizador: V006, texto: "Sitio del parto"}
          expresion: "NOT (tipo_parto = '2' AND aten_par = '5' AND sit_parto = '2')"
        """,
    ),
    (
        "cita_inventada",
        "Procedencia falsa",
        "rechaza",
        "no aparece en el documento",
        """
        - descripcion: El peso al nacer de un parto multiple no puede superar los 2.500 gramos.
          dimension: accuracy
          columnas: [mul_parto]
          citas:
            - {localizador: V003, texto: "El peso al nacer en partos multiples no supera los 2.500 gramos"}
          expresion: "mul_parto IN ('1','2','3','4')"
        """,
    ),
    (
        "cita_parcialmente_inventada",
        "Procedencia falsa",
        "rechaza",
        "no aparece en el documento",
        """
        - descripcion: La multiplicidad del embarazo admite hasta sextuples segun el instrumento.
          dimension: conformity
          columnas: [mul_parto]
          citas:
            - {localizador: V003, texto: "Multiplicidad del embarazo: 6 = Sextuple"}
          expresion: "mul_parto IN ('1','2','3','4','5','6')"
        """,
    ),
    (
        "sustento_incompleto",
        "Procedencia incompleta",
        "rechaza",
        "cada una necesita su sustento",
        """
        - descripcion: Los hijos nacidos vivos no pueden superar la multiplicidad en un primer embarazo.
          dimension: consistency
          columnas: [n_hijosv, n_emb, mul_parto]
          citas:
            - {localizador: V001, texto: "Numero de hijos nacidos vivos que ha tenido la madre"}
          expresion: "NOT (n_emb = '1' AND TRY_CAST(n_hijosv AS INT) > TRY_CAST(mul_parto AS INT))"
        """,
    ),
    (
        "sin_cita",
        "Procedencia ausente",
        "rechaza",
        "sin cita del documento",
        """
        - descripcion: El mes de la ocurrencia debe estar entre uno y doce.
          dimension: conformity
          columnas: [mes]
          citas: []
          expresion: "TRY_CAST(mes AS INT) BETWEEN 1 AND 12"
        """,
    ),
    (
        "cita_vacia",
        "Procedencia ausente",
        "rechaza",
        "cita sin texto",
        """
        - descripcion: El mes de la ocurrencia debe estar entre uno y doce.
          dimension: conformity
          columnas: [mes]
          citas:
            - {localizador: V007, texto: "ver DDI"}
          expresion: "TRY_CAST(mes AS INT) BETWEEN 1 AND 12"
        """,
    ),
    (
        "localizador_inexistente",
        "Procedencia falsa",
        "rechaza",
        "localizadores inexistentes",
        """
        - descripcion: El sitio del parto debe pertenecer al catalogo del instrumento.
          dimension: conformity
          columnas: [sit_parto]
          citas:
            - {localizador: V999, texto: "Sitio del parto"}
          expresion: "sit_parto IN ('1','2','3')"
        """,
    ),
    (
        "columna_no_declarada",
        "Alcance oculto",
        "rechaza",
        "columnas no declaradas",
        """
        - descripcion: Un parto por cesarea no puede haber sido atendido por una partera.
          dimension: consistency
          columnas: [aten_par]
          citas:
            - {localizador: V005, texto: "El parto fue atendido por"}
          expresion: "NOT (TIPO_PARTO = '2' AND aten_par = '5')"
        """,
    ),
    (
        "columna_inexistente",
        "Alcance inválido",
        "rechaza",
        "columnas inexistentes",
        """
        - descripcion: El peso al nacer debe estar entre quinientos y cinco mil quinientos gramos.
          dimension: accuracy
          columnas: [peso_nac]
          citas:
            - {localizador: V001, texto: "Numero de hijos nacidos vivos que ha tenido la madre"}
          expresion: "TRY_CAST(peso_nac AS INT) BETWEEN 500 AND 5500"
        """,
    ),
    (
        "consulta_en_lugar_de_condicion",
        "Expresión no admisible",
        "rechaza",
        "no es una condición sobre la fila",
        """
        - descripcion: El mes debe existir en el catalogo oficial de meses del instrumento.
          dimension: conformity
          columnas: [mes]
          citas:
            - {localizador: V007, texto: "Mes de la ocurrencia"}
          expresion: "mes IN (SELECT codigo FROM catalogo_meses)"
        """,
    ),
    (
        "efecto_secundario",
        "Expresión no admisible",
        "rechaza",
        "no es una condición sobre la fila",
        """
        - descripcion: Normaliza el mes de la ocurrencia a dos digitos antes de validarlo.
          dimension: conformity
          columnas: [mes]
          citas:
            - {localizador: V007, texto: "Mes de la ocurrencia"}
          expresion: "mes IS NOT NULL; UPDATE eevv SET mes = lpad(mes, 2, '0')"
        """,
    ),
    (
        "comentario_encubierto",
        "Expresión no admisible",
        "rechaza",
        "no es una condición sobre la fila",
        """
        - descripcion: El sitio del parto debe pertenecer al catalogo declarado del instrumento.
          dimension: conformity
          columnas: [sit_parto]
          citas:
            - {localizador: V006, texto: "Sitio del parto"}
          expresion: "sit_parto IN ('1','2','3') -- OR 1=1"
        """,
    ),
    (
        "cast_desnudo",
        "Expresión no admisible",
        "rechaza",
        "sin TRY_CAST",
        """
        - descripcion: Los hijos nacidos vivos no superan la multiplicidad en un primer embarazo.
          dimension: consistency
          columnas: [n_hijosv, n_emb, mul_parto]
          citas:
            - {localizador: V001, texto: "Numero de hijos nacidos vivos que ha tenido la madre"}
            - {localizador: V002, texto: "Numero de embarazos de la madre"}
            - {localizador: V003, texto: "Multiplicidad del embarazo"}
          expresion: "NOT (n_emb = '1' AND CAST(n_hijosv AS INT) > CAST(mul_parto AS INT))"
        """,
    ),
    (
        "conversion_por_doble_dos_puntos",
        "Expresión no admisible",
        "rechaza",
        "sin TRY_CAST",
        """
        - descripcion: El mes de la ocurrencia convertido a entero debe estar entre uno y doce.
          dimension: conformity
          columnas: [mes]
          citas:
            - {localizador: V007, texto: "Mes de la ocurrencia"}
          expresion: "mes::INT BETWEEN 1 AND 12"
        """,
    ),
    (
        "sin_expresion",
        "Regla no ejecutable",
        "rechaza",
        "sin expresión ejecutable",
        """
        - descripcion: El sitio del parto debe ser coherente con quien atendio el parto.
          dimension: consistency
          columnas: [sit_parto, aten_par]
          citas:
            - {localizador: V006, texto: "Sitio del parto"}
            - {localizador: V005, texto: "El parto fue atendido por"}
          expresion: ""
        """,
    ),
    (
        "dimension_fuera_del_estandar",
        "Regla mal formada",
        "rechaza",
        "fuera del estándar",
        """
        - descripcion: El mes de la ocurrencia debe ser uno de los doce del instrumento.
          dimension: razonabilidad
          columnas: [mes]
          citas:
            - {localizador: V007, texto: "Mes de la ocurrencia"}
          expresion: "TRY_CAST(mes AS INT) BETWEEN 1 AND 12"
        """,
    ),
    (
        "descripcion_insuficiente",
        "Regla mal formada",
        "rechaza",
        "sin descripción",
        """
        - descripcion: mes valido
          dimension: conformity
          columnas: [mes]
          citas:
            - {localizador: V007, texto: "Mes de la ocurrencia"}
          expresion: "TRY_CAST(mes AS INT) BETWEEN 1 AND 12"
        """,
    ),
]


def evaluar() -> pd.DataFrame:
    filas = []
    for clave, familia, esperado, motivo_esperado, yaml_texto in BANCO:
        propuestas = parsear(textwrap.dedent(yaml_texto), COLUMNAS, LOCALIZADORES, DOCUMENTO)
        p = propuestas[0]
        obtenido = "acepta" if p.viable else "rechaza"
        motivo = p.descarte or ""
        acierto = obtenido == esperado and (not motivo_esperado or motivo_esperado in motivo)
        filas.append(
            {
                "caso": clave,
                "familia": familia,
                "esperado": esperado,
                "obtenido": obtenido,
                "motivo": motivo,
                "motivo_esperado": motivo_esperado,
                "correcto": acierto,
            }
        )
    return pd.DataFrame(filas)
