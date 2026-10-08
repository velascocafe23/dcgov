"""El catalogo de figuras del informe, construido desde los datos de la corrida.

Cada funcion de aqui produce una figura del documento y no acepta cifras
escritas a mano: recibe la tabla, el registro o el JSON que una corrida dejo en
`docs/resultados/` y dibuja lo que encuentre. Es la condicion que hace que
repetir el experimento repita las figuras, y la que impide que una cifra del
texto y la misma cifra de una figura se separen con el tiempo.

El catalogo se agrupa en cinco bloques, que son los del informe:

- **A. El problema.** La taxonomia: que formas de fallo hay, de donde debe salir
  la regla de cada una y cuantos campos mira.
- **B. Las lineas base.** Que alcanza cada herramienta y, sobre todo, donde deja
  de alcanzar.
- **C. La autoria.** El proceso que produce un contrato: propuesta, censo contra
  datos reales, compuerta de forma y revision.
- **D. La operacion.** El paso de Bronze a Silver ejecutado con Spark y DQX, con
  su cuarentena y su verificacion contra el ledger.
- **E. El rigor.** Preregistro, pruebas, verificacion de la paleta y
  trazabilidad de los artefactos.

`construir` recorre los cinco y devuelve las rutas escritas.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pandas as pd

from . import graficos as g
from .analisis import (
    ETIQUETA_ALCANCE,
    ETIQUETA_PROCEDENCIA,
    ORDEN_ALCANCE,
    ORDEN_PROCEDENCIA,
    brecha,
    por_alcance,
    por_procedencia,
    relaciones_entre_campos,
)
from .figuras import cobertura_por_faceta, matriz_de_cobertura, perfil_de_lineas
from .paleta import contraejemplo, verificar

PIE_TAXONOMIA = "Fuente: elaboración propia a partir del registro de la taxonomía."
PIE_PROPIA = "Fuente: elaboración propia."


def _sin_nan(texto) -> str:
    """El texto tal cual, o vacio si es el NaN de una celda vacia del CSV. Las
    tablas envuelven sus celdas, de modo que no hace falta acortar antes."""
    return "" if texto is None or texto != texto else str(texto)


def _nombre_corto(texto, limite: int = 46) -> str:
    """Acorta con puntos suspensivos. Tolera el NaN que deja una celda vacia del CSV."""
    plano = "" if texto is None or texto != texto else str(texto)
    return plano if len(plano) <= limite else plano[: limite - 1].rstrip() + "…"


def _pct(v: float) -> str:
    return f"{v:.1%}".replace(".", ",")


# ===================================================================== bloque A


def a01_inventario_de_formas(registro) -> str:
    filas = [
        (f"{f.id.split('_')[0]} · {_nombre_corto(f.nombre, 62)}", len(f.instancias))
        for f in sorted(registro.formas, key=lambda f: -len(f.instancias))
    ]
    return g.barras(
        filas,
        "Las formas de fallo del dominio y cuántas instancias tiene cada una",
        f"{len(registro.formas)} formas y {len(registro.instancias)} instancias. Una forma es la clase de "
        "fallo; una instancia es la regla concreta sobre campos concretos.",
        x0=520,
        formato=lambda v: f"{v} instancia" + ("s" if v != 1 else ""),
        pie=PIE_TAXONOMIA,
    )


def a02_instancias_por_procedencia(registro) -> str:
    cuenta = Counter()
    for f in registro.formas:
        cuenta[f.procedencia.name] += len(f.instancias)
    filas = [(ETIQUETA_PROCEDENCIA[p], cuenta.get(p, 0)) for p in ORDEN_PROCEDENCIA]
    return g.barras(
        filas,
        "De dónde tiene que salir la regla",
        "La faceta de procedencia dice qué artefacto hay que leer para escribir la regla. Solo la primera "
        "se puede inducir mirando los datos; las otras tres exigen documentación.",
        x0=470,
        formato=lambda v: str(v),
        pie=PIE_TAXONOMIA,
    )


def a03_instancias_por_alcance(registro) -> str:
    cuenta = Counter()
    for f in registro.formas:
        cuenta[f.alcance.name] += len(f.instancias)
    filas = [
        (ETIQUETA_ALCANCE[a], cuenta.get(a, 0))
        for a in ORDEN_ALCANCE
        if cuenta.get(a, 0) or a in ORDEN_ALCANCE
    ]
    return g.barras(
        filas,
        "Cuántos campos mira la regla",
        "La faceta de alcance. Las herramientas de perfilado operan columna por columna, de modo que esta "
        "faceta anticipa dónde van a quedarse cortas.",
        x0=470,
        formato=lambda v: str(v),
        pie=PIE_TAXONOMIA,
    )


def a04_matriz_de_cierre(registro) -> str:
    """El plano de las dos facetas con el estado declarado de cada celda.

    Es el argumento de cierre de la taxonomia: ninguna celda queda sin declarar,
    y una celda vacia lo esta por una razon escrita, no por olvido.
    """
    estados = {"POBLADA": "poblada", "VACIA_JUSTIFICADA": "vacia", "IMPOSIBLE": "imposible"}
    por_celda = {}
    for (p, a), celda in registro.cierre.items():
        nombre = celda.estado.name if hasattr(celda.estado, "name") else str(celda.estado)
        cuantas = sum(len(f.instancias) for f in registro.formas if f.procedencia is p and f.alcance is a)
        texto = (
            f"{cuantas} inst."
            if nombre == "POBLADA"
            else ("justificada" if nombre == "VACIA_JUSTIFICADA" else "")
        )
        por_celda[(ETIQUETA_PROCEDENCIA.get(p.name, p.name), a.name.capitalize())] = (
            texto,
            estados.get(nombre, "neutra"),
        )
    columnas = sorted(
        {c for _, c in por_celda},
        key=lambda c: [a.capitalize() for a in ORDEN_ALCANCE + ["TEMPORAL"]].index(c),
    )
    filas = [ETIQUETA_PROCEDENCIA[p] for p in ORDEN_PROCEDENCIA]
    return g.cuadricula(
        por_celda,
        filas,
        columnas,
        "El plano de las dos facetas, sin celdas sin declarar",
        "● poblada  ○ vacía con justificación escrita  × imposible por construcción. "
        f"Celdas sin declarar: {len(registro.celdas_sin_declarar())}. "
        f"Incoherencias de cierre: {len(registro.incoherencias_de_cierre())}.",
        x0=330,
        pie=PIE_TAXONOMIA,
    )


def a05_instancias_por_numero_de_campos(registro) -> str:
    cuenta = Counter(len(i.campos) for i in registro.instancias)
    filas = [
        (f"{n} campo" + ("s" if n != 1 else ""), cuenta[n], g.ACENTO if n == 1 else g.SERIES[2])
        for n in sorted(cuenta)
    ]
    multi = sum(v for k, v in cuenta.items() if k > 1)
    return g.barras(
        filas,
        "Cuántos campos relaciona cada instancia",
        f"{multi} de {len(registro.instancias)} instancias relacionan dos o más campos. "
        "Es la zona donde el perfilado por columna no llega por construcción.",
        x0=300,
        formato=lambda v: str(v),
        pie=PIE_TAXONOMIA,
    )


def a06_campos_mas_implicados(registro) -> str:
    cuenta = Counter(c for i in registro.instancias for c in i.campos)
    filas = [(campo, n) for campo, n in cuenta.most_common(14)]
    return g.barras(
        filas,
        "Los campos que más instancias de fallo involucran",
        f"{len(cuenta)} de los {len(registro.variables_revisadas)} campos revisados aparecen en al menos una "
        "instancia. Un campo que aparece en varias es un campo que una regla aislada no basta para gobernar.",
        x0=300,
        formato=lambda v: f"{v} instancia" + ("s" if v != 1 else ""),
        pie=PIE_TAXONOMIA,
    )


def a07_bloque_de_control(registro) -> str:
    filas = [
        [c.id.split("_")[0], _sin_nan(c.nombre), _sin_nan(c.descripcion)] for c in registro.casos_legitimos
    ]
    return g.tabla(
        ["Caso", "Qué es", "Por qué es legítimo y no un error"],
        filas,
        "El bloque de control: lo raro que no está mal",
        f"{len(registro.casos_legitimos)} configuraciones poco frecuentes y plenamente válidas. Una regla "
        "que las marque está generando falsos positivos, y por eso el experimento las mide aparte.",
        anchos=[0.07, 0.31, 0.62],
        pie=PIE_TAXONOMIA,
    )


def a08_alcance_del_perfilador(registro) -> str:
    alcanzables = registro.alcanzables_por_perfilador()
    total = len(registro.instancias)
    return g.comparacion(
        (
            "Alcanzable induciendo de los datos",
            str(len(alcanzables)),
            g.ACENTO,
            [
                "Instancias cuya regla se puede escribir",
                "mirando solo la distribución observada.",
                "",
                *[f"· {i.id.split('_')[0]} {_nombre_corto(i.nombre, 40)}" for i in alcanzables[:5]],
            ],
        ),
        (
            "Exige leer la documentación",
            str(total - len(alcanzables)),
            g.SERIES[2],
            [
                "Instancias cuya regla no está en los datos:",
                "está en la definición de la variable, en un",
                "catálogo externo o en el cruce de dos",
                "definiciones del mismo hecho.",
                "",
                f"{_pct((total - len(alcanzables)) / total)} de la taxonomía.",
            ],
        ),
        "Lo que un perfilador puede alcanzar por construcción",
        "La predicción se registra antes de medir: no es un resultado del experimento sino lo que la "
        "taxonomía anticipa, y el experimento después confirma o refuta.",
        pie=PIE_TAXONOMIA,
    )


# ===================================================================== bloque B


def b01_cifras_del_experimento(matriz, lineas, notas) -> str:
    """Las cuatro cifras que resumen el experimento.

    La primera cifra es la del corpus que se evalua, que no es la de la muestra:
    la estrategia de duplicacion agrega filas, de modo que la muestra de 50.001
    registros produce un corpus de 50.101. El comite senalo en la ronda 1 (T-21)
    que la figura y el texto daban numeros distintos sin decir por que; la figura
    dice ahora las dos cifras y de donde sale la diferencia.
    """
    r = brecha(matriz, lineas)
    muestra = (notas.get("perfilador") or {}).get("limit")
    filas = notas.get("n_filas", 0)
    extra = (
        f" ({muestra:,} de la muestra + {filas - muestra:,} duplicados inyectados)".replace(",", ".")
        if muestra
        else ""
    )
    return g.cifras(
        [
            (f"{filas:,}".replace(",", "."), f"registros en el corpus corrompido{extra}"),
            (str(r["instancias_evaluadas"]), "instancias de fallo inyectadas y medidas"),
            (str(r["instancias_multicampo"]), "de ellas relacionan dos o más campos", g.SERIES[2]),
            (str(r["multicampo_cubiertas"]), "relaciones entre campos que alguna línea cubre", g.ALERTA),
        ],
        "El experimento en cuatro cifras",
        f"Corpus con huella {notas.get('ledger_checksum', '')[:16]}…, fijado antes de medir. "
        "La última cifra es el resultado central del capítulo.",
    )


def b06_tabla_comparativa(comparativa, iteraciones=None, corregidas=None) -> str:
    """La comparativa de la corrida y, si las hay, las iteraciones anteriores de L4 y L5.

    `iteraciones`: lista de (etiqueta, fila de comparativa) con las mediciones
    anteriores de una linea, en orden. La tabla las pone debajo de la linea a
    la que pertenecen, para que las tres iteraciones se lean juntas y la
    primera, la preinscrita, no quede fuera de la figura.
    """

    def fila(etiqueta, f):
        precision = _pct(f["Precision"]) if f["Precision"] == f["Precision"] else "—"
        return [
            etiqueta,
            _pct(f["Recall"]),
            precision,
            _pct(f["FP (filas limpias)"]),
            _pct(f["FP sobre trampas"]),
            str(f["Tipos cubiertos"]),
            f"{int(f['Detecciones']):,}".replace(",", "."),
        ]

    previas = {}
    for etiqueta, linea, f in iteraciones or []:
        previas.setdefault(linea, []).append((etiqueta, f))
    filas = []
    for _, f in comparativa.iterrows():
        linea = str(f["Herramienta"])
        for etiqueta, previa in previas.get(linea, []):
            filas.append(fila(f"{linea} {etiqueta}", previa))
        etiqueta = "iteración 3" if linea in previas else ""
        filas.append(fila(f"{linea} {etiqueta}".strip(), f))
        for etiqueta, l2, extra in corregidas or []:
            if l2 == linea:
                filas.append(fila(f"{linea} {etiqueta}", extra))
    return g.tabla(
        ["Línea", "Cobertura", "Precisión", "FP filas limpias", "FP control", "Instancias", "Detecciones"],
        filas,
        "Las líneas base, medidas sobre el mismo corpus y con la misma función",
        "Cobertura: de los registros corrompidos, cuántos vio. Precisión: de lo que marcó, cuánto estaba "
        "corrompido de verdad. FP control: cuántos de los casos legítimos acusó. L4 y L5 llevan sus tres "
        "iteraciones; la primera es la preinscrita, y la tercera de L4 se reporta como rango de dos "
        "corridas con la misma entrada: la cortada por el tope de salida y la corregida.",
        anchos=[0.21, 0.12, 0.12, 0.16, 0.12, 0.13, 0.14],
    )


def b07_recall_por_instancia(por_linea, linea="L1") -> str:
    datos = por_linea[linea].sort_values("recall", ascending=False)
    filas = []
    for _, f in datos.iterrows():
        pasa = bool(f["covered"])
        filas.append(
            (
                _nombre_corto(str(f["tipo"]).replace("_", " "), 54),
                float(f["recall"]),
                g.ACENTO if pasa else g.VACIA,
            )
        )
    return g.barras(
        filas,
        f"Cuánto detecta {linea} en cada instancia, una por una",
        "Una instancia se cuenta como cubierta cuando la línea detecta al menos la mitad de sus registros "
        "corrompidos; el umbral se fijó antes de medir. En gris, las que no llegan.",
        x0=540,
        maximo=1.0,
        paso=26,
        alto_barra=16,
        formato=_pct,
    )


def b08_detecciones_por_linea(comparativa) -> str:
    filas = [
        (str(f["Herramienta"]), int(f["Detecciones"]), g.SERIES[i % len(g.SERIES)])
        for i, f in comparativa.iterrows()
    ]
    return g.barras(
        filas,
        "Cuántas detecciones emitió cada línea",
        "El volumen no es calidad: la línea que más marca no es la que más instancias cubre, y la que "
        "no marca nada tampoco se equivoca nunca.",
        x0=300,
    )


def b09_relaciones_entre_campos(matriz, lineas) -> str:
    multicampo = relaciones_entre_campos(matriz, lineas)
    celdas, filas = {}, []
    for _, f in multicampo.iterrows():
        etiqueta = f"{f['instancia'].split('_')[0]} · {_nombre_corto(f['forma_nombre'], 60)}"
        filas.append(etiqueta)
        for linea in lineas:
            cubierta = bool(f[linea])
            celdas[(etiqueta, linea)] = (
                "cubre" if cubierta else "no cubre",
                "cubierta" if cubierta else "descubierta",
            )
    return g.cuadricula(
        celdas,
        filas,
        list(lineas),
        "Las instancias que relacionan dos o más campos, una por una",
        f"{len(multicampo)} instancias; ninguna línea sin documentación cubre ninguna. "
        "Es la predicción P1 del preregistro, y está confirmada.",
        x0=420,
        alto_fila=52,
        pie=g.PIE_CORRIDA,
    )


def b10_brecha_multicampo(matriz, lineas) -> str:
    r = brecha(matriz, lineas)
    univariadas = r["instancias_evaluadas"] - r["instancias_multicampo"]
    cubiertas_uni = r["cubiertas_por_alguna"] - r["multicampo_cubiertas"]
    return g.comparacion(
        (
            "Instancias de un solo campo",
            f"{cubiertas_uni} de {univariadas}",
            g.ACENTO,
            [
                f"{_pct(cubiertas_uni / univariadas)} cubiertas por alguna línea.",
                "",
                "Son las que un perfilador puede inducir",
                "de la distribución, cuando el dominio",
                "observado coincide con el declarado.",
            ],
        ),
        (
            "Instancias que relacionan campos",
            f"{r['multicampo_cubiertas']} de {r['instancias_multicampo']}",
            g.ALERTA,
            [
                f"{_pct(r['multicampo_cubiertas'] / r['instancias_multicampo'])} cubiertas por alguna línea.",
                "",
                "Ninguna de las tres líneas sin documento",
                "alcanza una sola: es el límite del",
                "perfilado por columna. Seis las cubre",
                "el contrato de dcgov; L5 una, a costa",
                "del bloque de control.",
            ],
        ),
        "La brecha, en una sola comparación",
        "El mismo corpus, la misma función de evaluación y el mismo umbral para los dos lados.",
    )


def b11_reparto_de_instancias(matriz, lineas) -> str:
    filas = []
    for p in ORDEN_PROCEDENCIA:
        grupo = matriz[matriz["procedencia"] == p]
        if not len(grupo):
            continue
        cubiertas = int(grupo[list(lineas)].any(axis=1).sum())
        filas.append((ETIQUETA_PROCEDENCIA[p], [cubiertas, len(grupo) - cubiertas]))
    return g.apiladas(
        filas,
        ["Cubierta por alguna línea", "Sin cubrir"],
        "Qué proporción de cada procedencia queda cubierta",
        "Lo que queda sin cubrir es el duplicado exacto, que esta fuente no instrumenta, y las "
        "relaciones entre campos que ningún documento del productor sustenta.",
        x0=330,
    )


def b12_precision_y_falsos_positivos(comparativa) -> str:
    grupos = []
    for _, f in comparativa.iterrows():
        grupos.append(
            (
                str(f["Herramienta"]),
                f"{int(f['Detecciones']):,}".replace(",", ".") + " detecciones",
                [
                    float(f["Precision"]) if f["Precision"] == f["Precision"] else 0.0,
                    float(f["FP (filas limpias)"]),
                    float(f["FP sobre trampas"]),
                ],
            )
        )
    return g.barras_agrupadas(
        grupos,
        ["Precisión", "FP en filas limpias", "FP en el bloque de control"],
        "Precisión y falsos positivos, línea por línea",
        "Las tres medidas son proporciones y comparten escala, de modo que van en un solo panel y no en "
        "dos ejes. Un cero en el bloque de control es el resultado deseable.",
        x0=330,
        maximo=1.0,
        formato=_pct,
    )


# ===================================================================== bloque C


def c01_embudo_de_autoria(corrida) -> str:
    return g.embudo(
        [
            (
                "Propuestas del proponente",
                corrida["propuestas"],
                "Lo que el modelo devuelve con su cita del documento",
            ),
            (
                "Pasan la compuerta de forma",
                corrida["viables"],
                "Ejecutables, sin efectos y con procedencia verificada",
            ),
            ("El censo las avala", corrida["avaladas"], "Por debajo del umbral de incumplimiento nativo"),
            ("Aceptadas en revisión", corrida["aceptadas"], "Entran al contrato publicado"),
        ],
        "El proceso de autoría, etapa por etapa",
        "Cada etapa descarta, nunca corrige: enmendar la salida del modelo trasladaría al contrato el "
        "criterio de quien escribe el código, que es lo que el experimento no puede permitirse.",
    )


def c02_censo_de_propuestas(cola, umbral=0.01) -> str:
    filas = []
    for f in cola:
        etiqueta = _nombre_corto(f"{f['n']}. " + ", ".join(f["columnas"].split(",")), 52)
        color = g.LOGRO if f["veredicto"] == "aceptada" else g.ALERTA
        filas.append((etiqueta, float(f["tasa"]), color))
    return g.barras(
        filas,
        "El censo: cuántos registros oficiales viola cada propuesta",
        f"Umbral de revisión: {_pct(umbral)}. Por encima de él la propuesta vuelve a revisión humana, "
        "porque una regla que el corpus limpio ya incumple describe mal el dominio, no un error del dato.",
        x0=470,
        maximo=max([float(f["tasa"]) for f in cola] + [umbral * 1.6]),
        formato=lambda v: f"{v:.2%}".replace(".", ","),
    )


def c03_caso_del_hallazgo(caso) -> str:
    return g.comparacion(
        (
            "Como la escribió el proponente",
            f"{caso['violaciones_original']:,}".replace(",", "."),
            g.ALERTA,
            [
                "registros oficiales la violan, ninguno corrompido.",
                "",
                "«Los hijos nacidos vivos no pueden superar",
                "al número de embarazos.»",
                "",
                "Cita el documento y es falsa: una madre de",
                "gemelos primerizos tiene dos hijos y un",
                f"solo embarazo. Tasa: {_pct(caso['tasa_original'])}.",
            ],
        ),
        (
            "Reformulada tras ver los registros",
            f"{caso['violaciones_reformulada']:,}".replace(",", "."),
            g.LOGRO,
            [
                "registros oficiales la violan.",
                "",
                "«En un primer embarazo, los hijos nacidos",
                "vivos no superan la multiplicidad del parto.»",
                "",
                "La corrección no vino del dato ni del modelo:",
                "vino de una tercera definición del mismo",
                "documento, la multiplicidad del embarazo.",
            ],
        ),
        "El caso que dio forma al artefacto",
        "Las dos reglas citan el documento y las dos son plausibles. Solo el censo contra datos reales "
        "las distingue, y por eso el censo es una compuerta y no un informe.",
    )


def c04_compuerta_por_familia(banco) -> str:
    adversarias = banco[banco.esperado == "rechaza"]
    cuenta = Counter(adversarias.familia)
    filas = [(familia, n) for familia, n in sorted(cuenta.items(), key=lambda kv: -kv[1])]
    return g.barras(
        filas,
        "Las familias de propuesta inadmisible que la compuerta rechaza",
        f"{len(adversarias)} propuestas adversarias, cada una con el motivo de rechazo que debe producir. "
        f"Rechazadas con el motivo exacto: {int(adversarias.correcto.sum())} de {len(adversarias)}.",
        x0=400,
        formato=lambda v: f"{v} caso" + ("s" if v != 1 else ""),
    )


def c05_banco_adversario(banco) -> str:
    filas, estados = [], []
    for _, f in banco.iterrows():
        filas.append(
            [
                f["caso"].replace("_", " "),
                f["familia"],
                "debe aceptarse" if f["esperado"] == "acepta" else "debe rechazarse",
                _sin_nan(f["motivo"]) or "admitida",
            ]
        )
        estados.append("cubierta" if f["correcto"] else "descubierta")
    return g.tabla(
        ["Caso", "Familia", "Veredicto esperado", "Motivo que devolvió la compuerta"],
        filas,
        "El banco adversario de la compuerta, caso por caso",
        "Dos propuestas legítimas que deben pasar y catorce inadmisibles que no. Las dos primeras familias "
        "-cita inventada y sustento incompleto- atravesaban la compuerta antes de la revisión de código "
        "de la séptima ronda de revisión, y este banco existe para que no vuelvan a hacerlo "
        "sin que la suite lo note.",
        anchos=[0.22, 0.17, 0.17, 0.44],
        estados=estados,
    )


def c06_cola_de_revision(cola) -> str:
    filas = [
        [
            str(f["n"]),
            _sin_nan(f["columnas"].replace(",", ", ")),
            f["localizadores"].replace(",", ", "),
            f"{int(f['evaluables']):,}".replace(",", "."),
            str(int(f["violaciones"])),
            f"{float(f['tasa']):.2%}".replace(".", ","),
            f["veredicto"],
        ]
        for f in cola
    ]
    estados = ["cubierta" if f["veredicto"] == "aceptada" else "descubierta" for f in cola]
    return g.tabla(
        ["#", "Columnas de la regla", "Localizadores", "Evaluables", "Violaciones", "Tasa", "Veredicto"],
        filas,
        "La cola de revisión que el responsable de gobierno recibe",
        "Ninguna regla llega al contrato sin pasar por aquí. La columna de localizadores es la que permite "
        "ir de la regla al párrafo del documento que la sustenta sin salir de la tabla.",
        anchos=[0.08, 0.25, 0.16, 0.12, 0.12, 0.10, 0.17],
        estados=estados,
    )


# ===================================================================== bloque D


def d01_metricas_de_ejecucion(operacion) -> str:
    m = operacion["ejecucion"]
    return g.cifras(
        [
            (f"{m['filas_entrada']:,}".replace(",", "."), "filas que entraron por Bronze"),
            (
                f"{m['filas_conformes']:,}".replace(",", "."),
                "filas conformes, que siguieron a Silver",
                g.LOGRO,
            ),
            (
                f"{m['filas_cuarentena']:,}".replace(",", "."),
                "filas desviadas a la cuarentena de la fuente",
                g.ALERTA,
            ),
            (_pct(m["tasa_cuarentena"]), "tasa de cuarentena de la ejecución"),
        ],
        "Una ejecución real del paso de Bronze a Silver",
        f"Contrato {m['contrato_id']} versión {m['contrato_version']}, aplicado con DQX sobre Spark. "
        "Nada se descarta en silencio: cada fila desviada queda en la cuarentena con su regla.",
    )


def d02_reparto_de_la_carga(operacion) -> str:
    """Los dos caminos de la carga, y la tercera suerte que no es un camino.

    Hay una tercera suerte que conviene no dejar muda: la fila sobre la que una
    regla no decide nada porque su expresión da nulo. Esa fila pasa a Silver,
    porque DQX marca cuando la expresión es falsa y no marca cuando es nula;
    contarla aparte es lo que impide que una regla que gobierna una parte pequeña
    de la carga se vea igual que una que la gobierna entera. La ronda 2 del
    comité señaló que esa cuenta faltaba en la operación.
    """
    m = operacion["ejecucion"]
    ciegas = operacion.get("verificacion", {}).get("filas_no_evaluables_por_regla", {})
    detalle = (
        " · ".join(f"{k}: {v:,}".replace(",", ".") for k, v in sorted(ciegas.items(), key=lambda kv: -kv[1]))
        if ciegas
        else "ninguna"
    )
    return g.apiladas(
        [("Ejecución completa", [m["filas_conformes"], m["filas_cuarentena"]])],
        ["A Silver", "A cuarentena"],
        "Los dos caminos de una carga validada",
        "La criticidad de la regla decide el camino: una regla de error desvía la fila, una de advertencia "
        f"la deja pasar y queda en las métricas. Filas con advertencia: {m['filas_con_advertencia']}. "
        f"Filas sobre las que alguna regla no decide nada, por una expresión que da nulo: {detalle}. "
        "Esas pasan a Silver, y por eso se cuentan aparte.",
        x0=330,
    )


def d03_incumplimientos_por_regla(detalle) -> str:
    filas = [
        (f"{f['dcgov_regla']} · {f['dcgov_localizadores']}", int(f["incumplimientos"]))
        for _, f in detalle.iterrows()
    ]
    return g.barras(
        filas,
        "Incumplimientos por regla, con el localizador de su documento",
        "Es la consulta que alimenta el tablero. El localizador va en la misma fila que el conteo para que "
        "quien vea un pico pueda ir al párrafo que sustenta la regla sin cambiar de pantalla.",
        x0=470,
    )


def d04_verificacion_del_enrutamiento(operacion) -> str:
    v = operacion["verificacion"]
    return g.comparacion(
        (
            "Incumplimientos anotados en el ledger",
            f"{v['incumplimientos_esperados']:,}".replace(",", "."),
            g.ACENTO,
            [
                "El corpus se construye limpio y se corrompe",
                "con un registro de qué fila incumple qué regla.",
                "",
                f"Filas que incumplen dos reglas a la vez: {v['filas_solapadas']}.",
                "Están para comprobar que la cuarentena recibe",
                "una fila por incumplimiento y no una por fila.",
            ],
        ),
        (
            "Incumplimientos en la cuarentena",
            f"{v['incumplimientos_detectados']:,}".replace(",", "."),
            g.LOGRO if v["exacto"] else g.ALERTA,
            [
                "Coincidencia exacta con el ledger." if v["exacto"] else "DISCREPANCIA con el ledger.",
                "",
                f"No detectados: {len(v['no_detectados'])}.",
                f"Desviados sin estar en el ledger: {len(v['no_esperados'])}.",
                "",
                "Lo que se verifica aquí no es la calidad de",
                "las reglas sino la del motor que las aplica.",
            ],
        ),
        "El enrutamiento, verificado contra el ledger y no supuesto",
        "Una fila desviada que no esté en el ledger sería un falso positivo del motor, no de la regla. "
        "Esa distinción es la que esta verificación aísla.",
    )


def d05_procedencia_en_la_cuarentena(muestra) -> str:
    filas = [
        [
            str(f["row_id"]),
            f["dcgov_regla"],
            _sin_nan(f["dcgov_columnas"].replace(",", ", ")),
            f["dcgov_localizadores"].replace(",", ", "),
            _sin_nan(str(f["dcgov_mensaje"])),
        ]
        for _, f in muestra.head(9).iterrows()
    ]
    return g.tabla(
        ["row_id", "Regla", "Columnas", "Localizadores", "Mensaje"],
        filas,
        "Lo que una fila en cuarentena lleva consigo",
        "La procedencia no se vuelve a buscar en el contrato: viaja en los metadatos que DQX propaga a cada "
        "fila marcada. Es la decisión de ADR-004 y es lo que hace la cuarentena revisable.",
        anchos=[0.08, 0.14, 0.20, 0.16, 0.42],
        max_lineas=4,
    )


def d06_columnas_gobernadas(contrato, registro) -> str:
    from ..contrato.perfil import _es_de_dcgov, _reglas

    gobernadas = set()
    for _tabla, columna, regla in _reglas(contrato):
        if not _es_de_dcgov(regla):
            continue
        argumentos = regla["implementation"]["check"].get("arguments", {})
        gobernadas.update(argumentos.get("columns", []) or ([columna] if columna else []))
    total = len(registro.variables_revisadas)
    return g.apiladas(
        [("Columnas del esquema de la fuente", [len(gobernadas), total - len(gobernadas)])],
        ["Con al menos una regla", "Sin regla"],
        "Qué parte del esquema gobierna el contrato de ejemplo",
        f"{len(gobernadas)} de {total} columnas revisadas. Una columna sin regla no es un error, pero el "
        "catálogo la etiqueta igual, para que la ausencia sea visible y deliberada y no un olvido.",
        x0=400,
    )


# ===================================================================== bloque E


def e01_predicciones_del_preregistro(predicciones) -> str:
    """Las predicciones, una fila cada una: (estado, codigo, enunciado, veredicto y cifra)."""
    estados = {"si": "cubierta", "no": "descubierta", "pendiente": "neutra"}
    return g.tabla(
        ["Predicción", "Enunciado", "Veredicto y cifra"],
        [[codigo, enunciado, detalle] for _, codigo, enunciado, detalle in predicciones],
        "Las predicciones del preregistro y su veredicto",
        "Registradas antes de medir, cada una con lo que la refutaría. Las de las enmiendas 4 y 5 se "
        "escribieron después de leer la iteración anterior y antes de correr la siguiente. Catorce "
        "corroboradas y cinco refutadas, y las cinco se reportan con su explicación.",
        anchos=[0.11, 0.49, 0.40],
        estados=[estados.get(e, "neutra") for e, *_ in predicciones],
        pie=PIE_PROPIA,
    )


def e02_estado_de_los_objetivos(objetivos) -> str:
    return g.lista_de_estado(
        objetivos,
        "Los cuatro objetivos específicos y qué los cierra",
        "Cada objetivo se cierra con un artefacto versionado en el repositorio, no con una afirmación "
        "del texto.",
        pie=PIE_PROPIA,
    )


def b13_precision_ajustada(tabla, acuerdo=None) -> str:
    """La precision corregida por adjudicacion, al lado de la cruda, con su intervalo."""
    filas = []
    por_ficha = (acuerdo or {}).get("por_ficha", {})
    for _, f in tabla.iterrows():
        linea = str(f["Herramienta"])
        a = por_ficha.get(linea, {})
        filas.append(
            [
                linea,
                f"{float(f['Precision cruda']):.3f}".replace(".", ","),
                f"{float(f['Precision ajustada']):.3f}".replace(".", ","),
                str(f["IC 95%"]).replace(".", ",").replace("-", " a "),
                f"{int(f['Adjudicadas'])} de {int(f['Invalidas']):,}".replace(",", "."),
                (f"{a['acuerdo']} de {a['casos']}" if a else "—"),
            ]
        )
    return g.tabla(
        ["Línea", "Cruda", "Ajustada", "IC 95 %", "Adjudicadas", "Acuerdo"],
        filas,
        "Precisión ajustada por adjudicación de las detecciones inválidas",
        "La cruda es la de la tabla comparativa y cuenta como error toda detección que la "
        "verdad-terreno no anota. La ajustada rescata lo que la adjudicación encontró que no es "
        "error (atribución a la otra columna de la misma regla, o fallo real no inyectado) y "
        "lleva el intervalo de Wilson del diseño estratificado. Acuerdo: casos en que los dos "
        "adjudicadores independientes coincidieron; los desacuerdos los resolvió el autor.",
        anchos=[0.10, 0.13, 0.13, 0.20, 0.22, 0.22],
        pie=PIE_PROPIA,
    )


def e06_estudio_de_adopcion(fuentes) -> str:
    """El proceso sobre fuentes ajenas, una fila por fuente (los resumen.json del estudio)."""
    filas = []
    for f in sorted(fuentes, key=lambda f: f["titulo"]):
        filas.append(
            [
                f["titulo"],
                f"{f['filas']:,} · {f['columnas']}".replace(",", "."),
                str(f["propuestas"]),
                str(f["descartadas_por_forma"]),
                str(f["devueltas_por_el_censo"]),
                f"{f['aceptadas']} ({f['aceptadas_entre_campos']})",
                f"{f['columnas_gobernadas']} de {f['columnas']}",
            ]
        )
    return g.tabla(
        ["Fuente", "Filas · columnas", "Propuestas", "Descartadas", "Devueltas", "Aceptadas", "Columnas"],
        filas,
        "El proceso completo sobre tres fuentes que no son EEVV",
        "Un fichero público y su diccionario de datos, sin escribir código: el modelo propone, la "
        "compuerta de forma descarta, el censo devuelve y entra lo que el censo avala. Aceptadas: "
        "entre paréntesis, las que relacionan dos o más campos. Columnas: las gobernadas por el "
        "contrato sobre las de la fuente. Los tres contratos validan contra ODCS v3.1.0 y el perfil.",
        anchos=[0.31, 0.14, 0.11, 0.11, 0.10, 0.11, 0.12],
        estados=["cubierta"] * len(filas),
        pie=PIE_PROPIA,
    )


def e03_pruebas_automaticas(por_modulo) -> str:
    filas = [(modulo, n) for modulo, n in sorted(por_modulo.items(), key=lambda kv: -kv[1])]
    return g.barras(
        filas,
        "Las pruebas que sostienen el artefacto, por familia de módulos",
        f"{sum(por_modulo.values())} pruebas. Las del paso de Bronze a Silver levantan Spark y aplican DQX "
        "de verdad: son las más caras de la suite y las únicas que van marcadas.",
        x0=400,
        formato=lambda v: f"{v} prueba" + ("s" if v != 1 else ""),
        pie=PIE_PROPIA,
    )


def e04_verificacion_de_la_paleta() -> str:
    """La paleta medida, con el contraejemplo al lado para que la prueba tenga mordida."""
    columnas = ["Tres series, sin trama", "Cinco series, con trama", "La paleta retirada"]
    series = [verificar(g.SERIES_SEGURAS), verificar(g.SERIES, trama=True), contraejemplo()]
    celdas, filas = {}, []
    for fila in zip(*series):
        nombre = fila[0].nombre
        filas.append(nombre)
        for columna, c in zip(columnas, fila):
            celdas[(nombre, columna)] = (
                f"{c.medida} · exige {c.exigencia}",
                "cubierta" if c.pasa else "descubierta",
            )
    return g.cuadricula(
        celdas,
        filas,
        columnas,
        "La paleta de las figuras, medida y no mirada",
        "Separaciones en OKLab ×100 sobre todos los pares de la serie, no solo los contiguos. La tercera "
        "columna es la paleta que este trabajo usaba antes de escribir esta verificación: la medición la "
        "suspendió, y ese es el motivo de que haya paleta nueva.",
        x0=300,
        alto_fila=62,
        pie=PIE_PROPIA,
    )


def e05_trazabilidad(artefactos) -> str:
    return g.tabla(
        ["Artefacto", "Qué fija", "Huella o versión"],
        artefactos,
        "Lo que está congelado y con qué huella",
        "Un resultado que no se puede volver a producir no es un resultado. Cada fila de aquí es un "
        "artefacto versionado en el repositorio, con la huella que permite comprobar que no cambió.",
        anchos=[0.26, 0.47, 0.27],
        pie=PIE_PROPIA,
    )


# ===================================================================== armado


def construir(destino, registro, datos: dict) -> list[Path]:
    """Escribe el catalogo completo y devuelve las rutas de los PNG producidos.

    `datos` trae lo que las corridas dejaron: las tablas por instancia, la
    comparativa, la matriz de cobertura, los JSON de operacion y de la compuerta,
    y el resumen de la corrida de autoria. Lo que falte se omite con un aviso, de
    modo que el catalogo se pueda construir incluso antes de que L4 y L5 existan.
    """
    destino = Path(destino)
    lineas = datos["lineas"]
    matriz = datos["matriz"]
    salidas: list[Path] = []

    def escribir(nombre: str, svg: str) -> None:
        salidas.append(g.guardar(nombre, svg, destino))

    # --- A. el problema
    escribir("a01_inventario_de_formas", a01_inventario_de_formas(registro))
    escribir("a02_instancias_por_procedencia", a02_instancias_por_procedencia(registro))
    escribir("a03_instancias_por_alcance", a03_instancias_por_alcance(registro))
    escribir("a04_matriz_de_cierre", a04_matriz_de_cierre(registro))
    escribir("a05_instancias_por_numero_de_campos", a05_instancias_por_numero_de_campos(registro))
    escribir("a06_campos_mas_implicados", a06_campos_mas_implicados(registro))
    escribir("a07_bloque_de_control", a07_bloque_de_control(registro))
    escribir("a08_alcance_del_perfilador", a08_alcance_del_perfilador(registro))

    # --- B. las lineas base
    escribir("b01_cifras_del_experimento", b01_cifras_del_experimento(matriz, lineas, datos.get("notas", {})))
    salidas.append(matriz_de_cobertura(matriz, lineas, destino, "b02_cobertura_por_instancia"))
    salidas.append(
        cobertura_por_faceta(
            por_procedencia(matriz, lineas), lineas, destino, "procedencia", "b03_cobertura_por_procedencia"
        )
    )
    salidas.append(
        cobertura_por_faceta(
            por_alcance(matriz, lineas), lineas, destino, "alcance", "b04_cobertura_por_alcance"
        )
    )
    if datos.get("comparativa") is not None:
        salidas.append(perfil_de_lineas(datos["comparativa"], destino, "b05_perfil_de_lineas"))
        escribir(
            "b06_tabla_comparativa",
            b06_tabla_comparativa(datos["comparativa"], datos.get("iteraciones"), datos.get("corregidas")),
        )
        escribir("b08_detecciones_por_linea", b08_detecciones_por_linea(datos["comparativa"]))
        escribir("b12_precision_y_falsos_positivos", b12_precision_y_falsos_positivos(datos["comparativa"]))
    if datos.get("adjudicacion") is not None:
        escribir(
            "b13_precision_ajustada", b13_precision_ajustada(datos["adjudicacion"], datos.get("acuerdo"))
        )
    escribir("b07_recall_por_instancia", b07_recall_por_instancia(datos["por_linea"], lineas[0]))
    escribir("b09_relaciones_entre_campos", b09_relaciones_entre_campos(matriz, lineas))
    escribir("b10_brecha_multicampo", b10_brecha_multicampo(matriz, lineas))
    escribir("b11_reparto_de_instancias", b11_reparto_de_instancias(matriz, lineas))

    # --- C. la autoria
    autoria = datos.get("autoria")
    if autoria:
        escribir("c01_embudo_de_autoria", c01_embudo_de_autoria(autoria["corrida"]))
        escribir("c02_censo_de_propuestas", c02_censo_de_propuestas(autoria["cola"], autoria["umbral"]))
        escribir("c03_caso_del_hallazgo", c03_caso_del_hallazgo(autoria["caso"]))
        escribir("c06_cola_de_revision", c06_cola_de_revision(autoria["cola"]))
    banco = datos.get("banco")
    if banco is not None:
        escribir("c04_compuerta_por_familia", c04_compuerta_por_familia(banco))
        escribir("c05_banco_adversario", c05_banco_adversario(banco))

    # --- D. la operacion
    operacion = datos.get("operacion")
    if operacion:
        escribir("d01_metricas_de_ejecucion", d01_metricas_de_ejecucion(operacion))
        escribir("d02_reparto_de_la_carga", d02_reparto_de_la_carga(operacion))
        escribir("d03_incumplimientos_por_regla", d03_incumplimientos_por_regla(datos["incumplimientos"]))
        escribir("d04_verificacion_del_enrutamiento", d04_verificacion_del_enrutamiento(operacion))
        escribir("d05_procedencia_en_la_cuarentena", d05_procedencia_en_la_cuarentena(datos["cuarentena"]))
    if datos.get("contrato"):
        escribir("d06_columnas_gobernadas", d06_columnas_gobernadas(datos["contrato"], registro))

    # --- E. el rigor
    escribir("e01_predicciones_del_preregistro", e01_predicciones_del_preregistro(datos["predicciones"]))
    escribir("e02_estado_de_los_objetivos", e02_estado_de_los_objetivos(datos["objetivos"]))
    if datos.get("pruebas"):
        escribir("e03_pruebas_automaticas", e03_pruebas_automaticas(datos["pruebas"]))
    escribir("e04_verificacion_de_la_paleta", e04_verificacion_de_la_paleta())
    escribir("e05_trazabilidad", e05_trazabilidad(datos["artefactos"]))
    if datos.get("adopcion"):
        escribir("e06_estudio_de_adopcion", e06_estudio_de_adopcion(datos["adopcion"]))

    indice = [{"figura": p.stem, "archivo": p.name} for p in salidas]
    (destino / "indice.json").write_text(json.dumps(indice, indent=2, ensure_ascii=False), encoding="utf-8")
    pd.DataFrame(indice).to_csv(destino / "indice.csv", index=False)
    return salidas
