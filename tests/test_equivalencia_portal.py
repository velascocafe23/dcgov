"""El núcleo del portal responde lo mismo que el de Python.

POR QUÉ EXISTE ESTA PRUEBA. El taller del portal corre en un navegador, de modo
que no puede ejecutar `src/dcgov/`. Para que alguien use el artefacto sobre sus
propios datos sin instalar nada, la parte determinista está reimplementada en
JavaScript en `docs/portal/nucleo.js`.

Dos implementaciones de la misma regla divergen con el tiempo. Eso no se promete
que no pase: se comprueba aquí. Los mismos casos se corren contra las dos y la
prueba falla si una respuesta difiere.

LA AUTORIDAD ES PYTHON. Si esta prueba falla, la que tiene razón es la función de
`src/dcgov/`, y lo que hay que corregir es el JavaScript. El contrato que el
portal produce lo sigue validando `dcgov validar-contrato`, que es la compuerta
de verdad; esto cubre el tramo anterior, el que decide qué reglas llegan a ella.

Lo que se compara es la compuerta de procedencia, que es donde una divergencia
haría daño: si el navegador admitiera una cita que el Python rechaza, el portal
dejaría entrar al contrato una procedencia inventada, que es la única forma de
fallo que dejaría sin sentido a todo el proceso.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
NUCLEO = RAIZ / "docs/portal/nucleo.js"

sys.path.insert(0, str(RAIZ / "src"))
from dcgov.autoria.propuesta import (  # noqa: E402
    _cita_en_documento,
    _columnas_usadas,
    _normalizar,
)

pytestmark = pytest.mark.skipif(
    shutil.which("node") is None, reason="sin node para correr el nucleo del portal"
)


def js(llamadas: list[dict]) -> list:
    """Corre una lista de llamadas contra el núcleo del portal y devuelve sus respuestas."""
    guion = f"""
      const n = require({str(NUCLEO)!r});
      const casos = JSON.parse(process.argv[1]);
      const salida = casos.map(c => {{
        if (c.f === "normalizar") return n.normalizar(c.a);
        if (c.f === "citaEnDocumento") return n.citaEnDocumento(c.a, c.b);
        if (c.f === "columnasUsadas") return n.columnasUsadas(c.a, c.b).sort();
        if (c.f === "validar") return n.validar(c.a, c.b, c.c, c.d);
        if (c.f === "evaluar") {{ const v = n.evaluar(c.a, c.b); return v === undefined ? "ilegible" : v; }}
        if (c.f === "censar") {{
          const r = n.censar(c.a, c.b, c.c); return [r.veredicto, r.evaluables, r.violaciones];
        }}
        if (c.f === "censoEntero") return n.censar(c.a, c.b, c.c, c.d);
        if (c.f === "veredictoDeCenso") return n.veredictoDeCenso(c.a);
        if (c.f === "huella") return n.huella(c.a);
        if (c.f === "contrato") return n.contrato(c.a, c.b, c.c, c.d, c.e);
        throw new Error("caso desconocido: " + c.f);
      }});
      Promise.all(salida).then(r => process.stdout.write(JSON.stringify(r)));
    """
    r = subprocess.run(
        ["node", "-e", guion, json.dumps(llamadas)],
        capture_output=True,
        text=True,
        cwd=RAIZ,
    )
    if r.returncode != 0:
        raise AssertionError(f"el nucleo del portal reventó:\n{r.stderr[:1500]}")
    return json.loads(r.stdout)


# --- la normalización, que es la base de todo lo demás ----------------------

TEXTOS = [
    "El número de hijos nacidos vivos",
    "ÁÉÍÓÚ, ñ y Ü:  dos   espacios",
    "Debe ser mayor o igual 1 y menor a 20.",
    "peso_nac entre 500 y 5.000 gramos",
    "«comillas latinas» y —raya—",
    "",
    "   ",
    "sin-guiones_ni.puntos",
    "Tildes compuestas: cafè, cafés, caffè",
]


def test_la_normalizacion_coincide():
    esperado = [_normalizar(t) for t in TEXTOS]
    obtenido = js([{"f": "normalizar", "a": t} for t in TEXTOS])
    for t, a, b in zip(TEXTOS, esperado, obtenido):
        assert a == b, f"normalizar({t!r}): python={a!r} js={b!r}"


# --- la compuerta de citas: donde una divergencia haría daño ----------------

DOCUMENTO = (
    "Variable 29. NÚMERO DE HIJOS NACIDOS VIVOS: hace referencia al número de "
    "nacidos vivos que ha tenido la madre en todo el curso de su vida, incluido "
    "el presente. Debe ser mayor o igual 1 y menor a 20.\n"
    "Variable 31. NÚMERO DE EMBARAZOS: permite ingresar valores entre 1 y 24.\n"
    "Variable 24. EDAD DE LA MADRE: en un rango de edad entre los 10 y los 54 años."
)

CITAS = [
    "Debe ser mayor o igual 1 y menor a 20",  # literal
    "debe ser mayor o igual 1 y menor a 20",  # distinta caja
    "Debe ser mayor o igual 1 y menor a 20.",  # con punto final
    "DEBE SER MAYOR O IGUAL 1 Y MENOR A 20",  # mayúsculas
    "Numero de hijos nacidos vivos",  # sin tilde
    "número de hijos nacidos vivos: debe ser mayor o igual 1",  # dos fragmentos, los dos ciertos
    "número de hijos nacidos vivos: debe ser menor a 7",  # un fragmento falso
    "Debe ser mayor o igual 1 y menor a 25",  # cifra cambiada: NO es la misma cita
    "permite ingresar valores entre 1 y 24",  # otra variable, cierta
    "el manual dice que la paridad no tiene límite",  # inventada
    "y 1",  # fragmento corto: no sostiene nada
    "entre los 10 y los 54 años",
]


def test_la_compuerta_de_citas_coincide():
    """La comprobación que impide que una procedencia inventada entre al contrato."""
    esperado = [_cita_en_documento(c, DOCUMENTO) for c in CITAS]
    obtenido = js([{"f": "citaEnDocumento", "a": c, "b": DOCUMENTO} for c in CITAS])
    for c, a, b in zip(CITAS, esperado, obtenido):
        assert a == b, f"cita {c!r}: python={a} js={b}"


def test_la_compuerta_rechaza_la_cifra_cambiada():
    """La prueba de que la tolerancia es de formato y no de contenido."""
    assert _cita_en_documento("Debe ser mayor o igual 1 y menor a 20", DOCUMENTO)
    assert not _cita_en_documento("Debe ser mayor o igual 1 y menor a 25", DOCUMENTO)


# --- las columnas que una expresión menciona --------------------------------

COLUMNAS = ["n_hijosv", "n_emb", "edad_madre", "sexo", "peso_nac"]
EXPRESIONES = [
    "n_hijosv <= n_emb",
    "N_HIJOSV <= N_EMB",
    "sexo in ('1','2')",
    "sexo = 'n_emb'",  # el nombre dentro de un literal no cuenta
    "edad_madre >= 10 and edad_madre <= 54",
    "peso_nac is not null",
    "n_hijosv > 1 and n_emb is not null",
]


def test_las_columnas_usadas_coinciden():
    esperado = [sorted(_columnas_usadas(e, set(COLUMNAS))) for e in EXPRESIONES]
    obtenido = js([{"f": "columnasUsadas", "a": e, "b": COLUMNAS} for e in EXPRESIONES])
    for e, a, b in zip(EXPRESIONES, esperado, obtenido):
        assert a == b, f"expresión {e!r}: python={a} js={b}"


# --- el filtro de forma completo -------------------------------------------


def propuesta(**cambios):
    base = {
        "expresion": "n_hijosv <= n_emb",
        "descripcion": "Los hijos nacidos vivos no pueden superar el número de embarazos.",
        "dimension": "consistency",
        "columnas": ["n_hijosv", "n_emb"],
        "citas": [
            {"localizador": "V29", "texto": "Debe ser mayor o igual 1 y menor a 20"},
            {"localizador": "V31", "texto": "permite ingresar valores entre 1 y 24"},
        ],
    }
    base.update(cambios)
    return base


CASOS = [
    ("bien formada", propuesta()),
    ("sin expresión", propuesta(expresion="")),
    ("consulta en vez de condición", propuesta(expresion="select 1 from t")),
    ("descripción corta", propuesta(descripcion="corta")),
    ("dimensión inventada", propuesta(dimension="elegancia")),
    ("sin citas", propuesta(citas=[])),
    ("columna inexistente", propuesta(columnas=["n_hijosv", "no_existe"])),
    # El localizador va DENTRO de la cita y no en un campo aparte: en Python es
    # una propiedad calculada de `Propuesta`. La primera versión de este caso
    # pasaba `localizadores=[...]`, que el lado de Python ignoraba por completo,
    # de modo que la prueba comparaba un rechazo contra un veredicto que nunca
    # se emitió. El caso corregido encontró de verdad el defecto: el núcleo del
    # navegador leía un campo que el artefacto no tiene.
    (
        "localizador inexistente",
        propuesta(
            citas=[
                {"localizador": "V29", "texto": "Debe ser mayor o igual 1 y menor a 20"},
                {"localizador": "V99", "texto": "permite ingresar valores entre 1 y 24"},
            ]
        ),
    ),
    ("cita sin texto", propuesta(citas=[{"localizador": "V29", "texto": "corto"}])),
    (
        "cita inventada",
        propuesta(
            citas=[
                {"localizador": "V29", "texto": "la paridad no tiene ningún límite declarado"},
                {"localizador": "V31", "texto": "permite ingresar valores entre 1 y 24"},
            ]
        ),
    ),
    ("columna sin declarar en la expresión", propuesta(expresion="n_hijosv <= n_emb and edad_madre > 0")),
    # Enmienda 4: la tautología de la sesión 8 y una disyunción legítima.
    (
        "vacua: X o no X",
        propuesta(
            expresion="n_hijosv != '1' OR n_hijosv = '1'",
            columnas=["n_hijosv"],
            citas=[{"localizador": "V29", "texto": "Debe ser mayor o igual 1 y menor a 20"}],
        ),
    ),
    (
        "vacua: nulo o no nulo",
        propuesta(
            expresion="(n_emb IS NULL) OR (n_emb IS NOT NULL)",
            columnas=["n_emb"],
            citas=[{"localizador": "V31", "texto": "permite ingresar valores entre 1 y 24"}],
        ),
    ),
    (
        "no vacua: dos literales distintos",
        propuesta(
            expresion="n_hijosv = '1' OR n_hijosv = '2'",
            columnas=["n_hijosv"],
            citas=[{"localizador": "V29", "texto": "Debe ser mayor o igual 1 y menor a 20"}],
        ),
    ),
]


def test_el_filtro_de_forma_coincide_caso_por_caso():
    """Importa que coincida el veredicto, no el texto del motivo.

    El motivo es prosa para quien lee el rechazo; lo que no puede divergir es si
    la propuesta entra o no entra, y por cuál de las once razones.
    """
    from dcgov.autoria.propuesta import Propuesta, _validar

    cols, locs = set(COLUMNAS), {"V29", "V31", "V24"}
    esperado = []
    for _, p in CASOS:
        obj = Propuesta(
            expresion=p["expresion"],
            descripcion=p["descripcion"],
            dimension=p["dimension"],
            columnas=list(p["columnas"]),
            citas=list(p["citas"]),
        )
        esperado.append(_validar(obj, cols, locs, DOCUMENTO))

    obtenido = js(
        [{"f": "validar", "a": p, "b": COLUMNAS, "c": sorted(locs), "d": DOCUMENTO} for _, p in CASOS]
    )
    for (nombre, _), a, b in zip(CASOS, esperado, obtenido):
        assert (a is None) == (b is None), f"«{nombre}»: python={a!r} js={b!r}"
        if a is not None:
            cabeza = a.split(":")[0][:28].lower()
            assert cabeza[:14] in str(b).lower(), f"«{nombre}»: python={a!r} js={b!r}"


def test_la_propuesta_buena_pasa_y_la_inventada_no():
    """El par que resume para qué está todo esto."""
    buena, inventada = js(
        [
            {"f": "validar", "a": CASOS[0][1], "b": COLUMNAS, "c": ["V24", "V29", "V31"], "d": DOCUMENTO},
            {"f": "validar", "a": CASOS[9][1], "b": COLUMNAS, "c": ["V24", "V29", "V31"], "d": DOCUMENTO},
        ]
    )
    assert buena is None
    assert inventada and "no aparece en el documento" in inventada


# --- el censo ---------------------------------------------------------------

FILAS = [
    {"n_hijosv": "1", "n_emb": "1", "edad_madre": "25"},
    {"n_hijosv": "2", "n_emb": "3", "edad_madre": "31"},
    {"n_hijosv": "4", "n_emb": "2", "edad_madre": "28"},  # viola n_hijosv <= n_emb
    {"n_hijosv": "", "n_emb": "2", "edad_madre": "19"},  # no evaluable
]


def test_el_censo_cuenta_lo_que_los_datos_refutan():
    """El vocabulario del veredicto es el del perfil y no uno propio del portal.

    La primera versión decía «refutada», que se entiende igual de bien y no es
    ninguno de los dos valores que el esquema del perfil admite. El contrato
    salía con un veredicto que `dcgov validar-contrato` no reconoce.
    """
    veredicto, evaluables, violaciones = js(
        [{"f": "censar", "a": {"expresion": "n_hijosv <= n_emb"}, "b": FILAS, "c": 0.01}]
    )[0]
    assert (evaluables, violaciones) == (3, 1)
    assert veredicto == "revisar", "una de cada tres supera con mucho el umbral del 1 %"


def test_una_expresion_que_no_se_sabe_leer_no_se_da_por_cumplida():
    """Dar por buena una regla que no se pudo comprobar es el defecto que el
    censo existe para impedir."""
    veredicto, _, violaciones = js(
        [
            {
                "f": "censar",
                "a": {"expresion": "regexp_like(sexo, '^[0-9]$') over (partition by x)"},
                "b": FILAS,
                "c": 0.01,
            }
        ]
    )[0]
    assert veredicto == "ilegible" and violaciones == 0


def test_la_nulidad_no_cuenta_como_incumplimiento():
    """Semántica de tres valores, como la que DQX aplica a una expresión."""
    resultados = js(
        [
            {"f": "evaluar", "a": "n_hijosv <= n_emb", "b": FILAS[3]},
            {"f": "evaluar", "a": "n_hijosv is null", "b": FILAS[3]},
        ]
    )
    assert resultados[0] is None, "con un operando nulo la expresión no es ni cierta ni falsa"
    assert resultados[1] is True


# --- el veredicto, que el validador del contrato vuelve a calcular ----------

CENSOS = [
    {"evaluables": 0, "violacionesNativas": 0, "coberturaEvaluable": 0.0, "umbral": 0.01},
    {"evaluables": 1000, "violacionesNativas": 0, "coberturaEvaluable": 1.0, "umbral": 0.01},
    {"evaluables": 1000, "violacionesNativas": 5, "coberturaEvaluable": 1.0, "umbral": 0.01},
    {"evaluables": 1000, "violacionesNativas": 10, "coberturaEvaluable": 1.0, "umbral": 0.01},
    {"evaluables": 1000, "violacionesNativas": 11, "coberturaEvaluable": 1.0, "umbral": 0.01},
    # cobertura justo por debajo y justo por encima del mínimo
    {"evaluables": 499, "violacionesNativas": 0, "coberturaEvaluable": 0.499, "umbral": 0.01},
    {"evaluables": 500, "violacionesNativas": 0, "coberturaEvaluable": 0.5, "umbral": 0.01},
    # con un mínimo declarado distinto del que trae por omisión
    {
        "evaluables": 300,
        "violacionesNativas": 0,
        "coberturaEvaluable": 0.3,
        "coberturaMinima": 0.25,
        "umbral": 0.01,
    },
    # y sin umbral declarado, para comprobar que las dos usan el mismo por omisión
    {"evaluables": 1000, "violacionesNativas": 20, "coberturaEvaluable": 1.0},
]


def test_el_veredicto_del_censo_coincide():
    """La divergencia más caderosa de todas, si se dejara pasar.

    `dcgov validar-contrato` VUELVE A CALCULAR este veredicto al admitir el
    contrato, y rechaza la regla cuyo veredicto no corresponda a sus conteos. Un
    portal que declarase aceptable lo que el validador devuelve a revisión
    entregaría contratos que no validan: una demostración del artefacto que el
    artefacto no admite.
    """
    from dcgov.contrato.perfil import veredicto_de_censo

    esperado = [veredicto_de_censo(c)[0] for c in CENSOS]
    obtenido = js([{"f": "veredictoDeCenso", "a": c} for c in CENSOS])
    for c, a, b in zip(CENSOS, esperado, obtenido):
        assert a == b[0], f"censo {c}: python={a!r} js={b[0]!r}"


def test_la_huella_es_la_que_el_validador_recalcula():
    """SHA-256 de los bytes del documento, y no cualquier huella rápida.

    `validar(contrato, ddi=...)` compara `dcgovFuente.huella` con
    `hashlib.sha256(bytes).hexdigest()`. Una huella distinta no es una huella
    equivalente: es un contrato que, según el validador, cita otra versión del
    documento.
    """
    import hashlib

    textos = ["", "Variable 29", DOCUMENTO]
    esperado = [hashlib.sha256(t.encode("utf8")).hexdigest() for t in textos]
    obtenido = js([{"f": "huella", "a": t} for t in textos])
    assert obtenido == esperado


# --- la prueba de aceptación: el contrato del portal pasa la compuerta ------


def test_el_contrato_que_produce_el_portal_valida_contra_el_perfil():
    """Lo que de verdad importa de todo este fichero.

    No compara dos implementaciones: toma el contrato que el navegador produce y
    lo pasa por `dcgov.contrato.perfil.validar`, que es la compuerta real del
    artefacto. Si esto pasa, lo que el visitante se descarga del portal es un
    contrato que el artefacto admite, y no un documento con la misma pinta.
    """
    import hashlib

    from dcgov.contrato.perfil import validar as validar_contrato

    fuente = {"nombre": "nacimientos_portal", "tabla": "nacimientos_portal", "clave": "row_id"}
    perfil = [{"nombre": c, "tipo": "string", "nulos": 0} for c in COLUMNAS]
    doc = {
        "nombre": "manual_portal.pdf",
        "fichero": "manual_portal.pdf",
        "huella": hashlib.sha256(DOCUMENTO.encode("utf8")).hexdigest(),
    }
    censo = js(
        [
            {
                "f": "censoEntero",
                "a": {"expresion": "n_hijosv <= n_emb"},
                "b": FILAS,
                "c": 0.5,
                "d": 0.5,
            }
        ]
    )[0]
    reglas = [
        {
            "descripcion": "Los hijos nacidos vivos no pueden superar el número de embarazos.",
            "dimension": "consistency",
            "columnas": ["n_hijosv", "n_emb"],
            "expresion": "n_hijosv <= n_emb",
            "citas": [
                {"localizador": "V29", "texto": "Debe ser mayor o igual 1 y menor a 20"},
                {"localizador": "V31", "texto": "permite ingresar valores entre 1 y 24"},
            ],
            "censo": censo,
        },
        {
            "descripcion": "La edad de la madre está en el rango que el manual declara.",
            "dimension": "conformity",
            "columnas": ["edad_madre"],
            "expresion": "edad_madre >= 10 and edad_madre <= 54",
            "citas": [{"localizador": "V24", "texto": "en un rango de edad entre los 10 y los 54 años"}],
            "censo": js(
                [
                    {
                        "f": "censoEntero",
                        "a": {"expresion": "edad_madre >= 10 and edad_madre <= 54"},
                        "b": FILAS,
                        "c": 0.01,
                        "d": 0.5,
                    }
                ]
            )[0],
        },
    ]

    contrato = js(
        [
            {
                "f": "contrato",
                "a": fuente,
                "b": perfil,
                "c": reglas,
                "d": doc,
                "e": "Sebastián Velasco Ardila",
            }
        ]
    )[0]

    defectos = validar_contrato(contrato)
    assert defectos == [], "el contrato del portal no pasa la compuerta del artefacto:\n  " + "\n  ".join(
        defectos
    )

    # Y que la regla de dos columnas quede en la tabla y la de una en su columna,
    # que es la distincion que separa este trabajo de un perfilador de datos.
    esquema = contrato["schema"][0]
    assert [r["id"] for r in esquema.get("quality", [])] == ["dcgov-R001"]
    por_columna = {p["name"]: p for p in esquema["properties"] if "quality" in p}
    assert [r["id"] for r in por_columna["edad_madre"]["quality"]] == ["dcgov-R002"]


def test_una_regla_que_el_censo_devuelve_a_revision_no_valida_como_aceptada():
    """La compuerta que el portal no puede saltarse por su cuenta.

    El perfil prohíbe que una regla entre al contrato con el censo en contra. Si
    el portal armara el contrato con ella, esto tiene que salir en rojo: es la
    prueba de que la compuerta del artefacto sigue en pie al otro lado del
    navegador.
    """
    import hashlib

    from dcgov.contrato.perfil import validar as validar_contrato

    fuente = {"nombre": "nacimientos_portal", "tabla": "nacimientos_portal", "clave": "row_id"}
    perfil = [{"nombre": c, "tipo": "string", "nulos": 0} for c in COLUMNAS]
    doc = {
        "nombre": "manual_portal.pdf",
        "fichero": "manual_portal.pdf",
        "huella": hashlib.sha256(DOCUMENTO.encode("utf8")).hexdigest(),
    }
    # Un tercio de los registros evaluables la violan: muy por encima del 1 %.
    censo = js(
        [
            {
                "f": "censoEntero",
                "a": {"expresion": "n_hijosv <= n_emb"},
                "b": FILAS,
                "c": 0.01,
                "d": 0.5,
            }
        ]
    )[0]
    assert censo["veredicto"] == "revisar", "el censo tenía que devolverla a revisión"

    contrato = js(
        [
            {
                "f": "contrato",
                "a": fuente,
                "b": perfil,
                "c": [
                    {
                        "descripcion": "Los hijos nacidos vivos no pueden superar el número de embarazos.",
                        "dimension": "consistency",
                        "columnas": ["n_hijosv", "n_emb"],
                        "expresion": "n_hijosv <= n_emb",
                        "citas": [
                            {"localizador": "V29", "texto": "Debe ser mayor o igual 1 y menor a 20"},
                            {"localizador": "V31", "texto": "permite ingresar valores entre 1 y 24"},
                        ],
                        "censo": censo,
                    }
                ],
                "d": doc,
                "e": "quien usa el portal",
            }
        ]
    )[0]

    defectos = validar_contrato(contrato)
    assert any("censo que la devuelve a revision" in d for d in defectos), defectos
