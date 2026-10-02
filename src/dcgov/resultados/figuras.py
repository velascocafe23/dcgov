"""Las tres figuras centrales del capitulo de resultados.

Las demas figuras del informe viven en `catalogo`, que las construye con las
primitivas de `graficos`. Estas tres estan aparte porque no son una forma
generica aplicada a unos datos: cada una tiene una disposicion propia, pensada
para que el patron que la tesis afirma se vea sin que haya que explicarlo.

La paleta, la tipografia y la nota de fuente vienen de `graficos`, de modo que
un cambio de color no haya que hacerlo en dos sitios.
"""

from __future__ import annotations

from pathlib import Path

from .graficos import (
    BANDA,
    BORDE,
    PIE_CORRIDA,
    SERIES,
    TINTA,
    TINTA_SUAVE,
    VACIA,
    guardar,
    leyenda,
    lienzo,
    rect,
    relleno_serie,
    sin_acentos,
    texto,
)


def _corto(instancia: str, limite: int = 34) -> str:
    """El identificador legible de una instancia, sin el prefijo tecnico."""
    partes = instancia.split("_", 1)
    nombre = partes[1].replace("_", " ") if len(partes) > 1 else instancia
    nombre = nombre[0].upper() + nombre[1:]
    if len(nombre) > limite:
        nombre = nombre[: limite - 1].rstrip() + "…"
    return f"{partes[0]} · {nombre}"


def matriz_de_cobertura(matriz, lineas, destino, nombre="cobertura_por_instancia") -> Path:
    """Una celda por instancia y linea base, agrupada por procedencia y alcance.

    La figura central del capitulo. Lo que muestra no es cuanto detecta cada
    linea sino donde deja de detectar, y ese patron solo aparece con las
    instancias ordenadas por las dos facetas de la taxonomia: dentro de una
    misma procedencia, las reglas de un solo campo se cubren y las que relacionan
    campos no.
    """
    from .analisis import ETIQUETA_ALCANCE, ETIQUETA_PROCEDENCIA, ORDEN_ALCANCE, ORDEN_PROCEDENCIA

    alto_fila, ancho_col = 21, 92
    x_eti, x_tabla = 28, 470
    y0 = 128
    ancho = x_tabla + len(lineas) * ancho_col + 60

    grupos = []
    for procedencia in ORDEN_PROCEDENCIA:
        g = matriz[matriz["procedencia"] == procedencia]
        if not len(g):
            continue
        bloques = [(a, g[g["alcance"] == a]) for a in ORDEN_ALCANCE]
        grupos.append((procedencia, g, [(a, b) for a, b in bloques if len(b)]))

    alto = y0 + 60
    for _, _, bloques in grupos:
        alto += 34 + sum(26 + len(b) * alto_fila for _, b in bloques) + 26

    s = [
        texto(x_eti, 38, "Qué clase de fallo alcanza cada línea base", 21, 700),
        texto(x_eti, 64, "Una celda llena es una instancia cubierta.", 13, 400, TINTA_SUAVE),
        texto(
            x_eti,
            84,
            "Las instancias se agrupan por el artefacto del que debe salir su regla y, dentro de cada grupo, "
            "por cuántos campos mira.",
            13,
            400,
            TINTA_SUAVE,
        ),
    ]
    for j, linea in enumerate(lineas):
        cx = x_tabla + j * ancho_col + ancho_col / 2
        s.append(texto(cx, y0 - 22, linea, 15, 700, SERIES[j % len(SERIES)], "middle"))

    y = y0
    for procedencia, grupo, bloques in grupos:
        s.append(rect(x_eti - 10, y - 8, ancho - x_eti - 40, 28, BANDA, radio=3))
        s.append(texto(x_eti, y + 6, ETIQUETA_PROCEDENCIA[procedencia], 14, 700))
        s.append(texto(ancho - 56, y + 6, f"{len(grupo)} instancias", 12, 400, TINTA_SUAVE, "end"))
        y += 34
        for alcance, bloque in bloques:
            s.append(texto(x_eti + 12, y + 10, ETIQUETA_ALCANCE[alcance], 12, 700, TINTA_SUAVE, media=True))
            cubiertas = {linea: int(bloque[linea].sum()) for linea in lineas}
            for j, linea in enumerate(lineas):
                cx = x_tabla + j * ancho_col + ancho_col / 2
                s.append(
                    texto(
                        cx,
                        y + 10,
                        f"{cubiertas[linea]} de {len(bloque)}",
                        12,
                        700,
                        TINTA,
                        "middle",
                        media=True,
                    )
                )
            y += 26
            for _, fila in bloque.iterrows():
                s.append(
                    texto(x_eti + 24, y + alto_fila / 2, _corto(fila["instancia"], 40), 12, 400, TINTA_SUAVE)
                )
                for j, linea in enumerate(lineas):
                    cx = x_tabla + j * ancho_col + ancho_col / 2
                    cubierta = bool(fila[linea])
                    color = relleno_serie(j) if cubierta else VACIA
                    s.append(rect(cx - 32, y + 3, 64, alto_fila - 6, color, None if cubierta else BORDE, 3))
                    if cubierta:
                        s.append(texto(cx, y + alto_fila / 2, "✓", 12, 700, "#FFFFFF", "middle"))
                y += alto_fila
        y += 26

    titulo = "Cobertura por instancia y linea base"
    return guardar(nombre, lienzo(ancho, alto, "".join(s), titulo, PIE_CORRIDA, x_eti), Path(destino))


def cobertura_por_faceta(tabla, lineas, destino, faceta="alcance", nombre="cobertura_por_alcance") -> Path:
    """Barras agrupadas: instancias cubiertas sobre el total de cada faceta.

    Cada grupo lleva su total escrito, de modo que la barra se lee como
    proporcion sin que el lector tenga que estimarla, y el cero -que es el
    resultado que importa- aparece rotulado en vez de desaparecer.
    """
    ancho, alto = 1180, 150 + len(tabla) * 110
    x_eti, x0 = 34, 430
    ancho_util = ancho - x0 - 150
    maximo = max(int(tabla["instancias"].max()), 1)

    titulo = (
        "Cobertura según cuántos campos mira la regla"
        if faceta == "alcance"
        else "Cobertura según de dónde sale la regla"
    )
    s = [
        texto(x_eti, 40, titulo, 20, 700),
        texto(x_eti, 66, "Instancias cubiertas sobre el total de cada grupo.", 13, 400, TINTA_SUAVE),
        leyenda(x0, 93, list(lineas), paso=110),
    ]

    y = 134
    alto_barra, paso = 20, 26
    for _, fila in tabla.iterrows():
        total = int(fila["instancias"])
        s.append(texto(x_eti, y + 14, fila["etiqueta"], 15, 700))
        s.append(texto(x_eti, y + 36, f"{total} instancias", 12, 400, TINTA_SUAVE))
        for j, linea in enumerate(lineas):
            cubiertas = int(fila[linea])
            largo = ancho_util * cubiertas / maximo
            yy = y + j * paso
            s.append(rect(x0, yy, ancho_util, alto_barra, "#F6F4F1", radio=3))
            if cubiertas:
                s.append(rect(x0, yy, max(largo, 3), alto_barra, relleno_serie(j), radio=3))
            s.append(
                texto(
                    x0 + max(largo, 3) + 10,
                    yy + alto_barra / 2,
                    f"{cubiertas} de {total}",
                    12,
                    500,
                    TINTA_SUAVE,
                    media=True,
                )
            )
        y += len(lineas) * paso + 46

    return guardar(
        nombre, lienzo(ancho, alto, "".join(s), sin_acentos(titulo), PIE_CORRIDA, x_eti), Path(destino)
    )


def perfil_de_lineas(comparativa, destino, nombre="perfil_de_lineas") -> Path:
    """Cobertura y precision de cada linea, una al lado de la otra.

    Dos medidas con la misma escala -ambas son proporciones- en un solo panel
    por linea: separarlas en dos graficos obligaria a cruzar la mirada, y
    superponerlas en dos ejes seria peor.
    """
    lineas = comparativa["Herramienta"].tolist()
    ancho, alto = 1180, 180 + len(lineas) * 92
    x_eti, x0 = 34, 300
    util = ancho - x0 - 150

    s = [
        texto(x_eti, 40, "Qué tanto detecta cada línea y con cuánta precisión", 20, 700),
        texto(
            x_eti,
            66,
            "Cobertura de detección: de los registros corrompidos, cuántos vio. "
            "Precisión: de lo que marcó, cuánto estaba de verdad corrompido.",
            13,
            400,
            TINTA_SUAVE,
        ),
    ]
    y = 120
    for i, fila in comparativa.iterrows():
        color = SERIES[i % len(SERIES)]
        s.append(texto(x_eti, y + 24, fila["Herramienta"], 17, 700, color))
        s.append(texto(x_eti, y + 46, f"{fila['Tipos cubiertos']} instancias", 12, 400, TINTA_SUAVE))
        for k, (clave, rotulo) in enumerate([("Recall", "Cobertura"), ("Precision", "Precisión")]):
            valor = fila[clave]
            yy = y + k * 30
            s.append(texto(x0 - 14, yy + 10, rotulo, 12, 400, TINTA_SUAVE, "end"))
            s.append(rect(x0, yy, util, 20, "#F6F4F1", radio=3))
            if valor and valor == valor:  # descarta NaN
                s.append(rect(x0, yy, max(util * float(valor), 3), 20, relleno_serie(i), radio=3))
                rotulo_valor = f"{float(valor):.1%}".replace(".", ",")
            else:
                rotulo_valor = "—"
            ancho_barra = util * float(valor) if valor == valor and valor else 0
            s.append(
                texto(x0 + max(ancho_barra, 3) + 10, yy + 10, rotulo_valor, 12, 500, TINTA_SUAVE, media=True)
            )
        y += 92

    return guardar(
        nombre,
        lienzo(ancho, alto, "".join(s), "Perfil de las lineas base", PIE_CORRIDA, x_eti),
        Path(destino),
    )
