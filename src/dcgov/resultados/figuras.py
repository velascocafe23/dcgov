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
    ANCHO,
    BANDA,
    BORDE,
    PIE_CORRIDA,
    SERIES,
    TINTA,
    TINTA_SUAVE,
    VACIA,
    envolver,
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

    # Las medidas salen de la caja de la pagina y no del gusto. La figura es la
    # central del capitulo y la unica que llega a las treinta y una instancias, de
    # modo que su alto manda: para que quepa a 14,5 cm de ancho sin pasar de 19 de
    # alto, su proporcion no puede superar 1,31, y de ahi la fila de 17.
    alto_fila, ancho_col = 17, 84
    x_eti, x_tabla = 28, 430
    y0 = 118
    ancho = x_tabla + len(lineas) * ancho_col + 56

    grupos = []
    for procedencia in ORDEN_PROCEDENCIA:
        g = matriz[matriz["procedencia"] == procedencia]
        if not len(g):
            continue
        bloques = [(a, g[g["alcance"] == a]) for a in ORDEN_ALCANCE]
        grupos.append((procedencia, g, [(a, b) for a, b in bloques if len(b)]))

    alto = y0 + 44
    for _, _, bloques in grupos:
        alto += 30 + sum(22 + len(b) * alto_fila for _, b in bloques) + 18

    bajada = envolver(
        "Una celda llena es una instancia cubierta. Las instancias se agrupan por el artefacto del que "
        "debe salir su regla y, dentro de cada grupo, por cuántos campos mira.",
        ancho,
        x_eti,
    )
    s = [texto(x_eti, 38, "Qué clase de fallo alcanza cada línea base", 21, 700)]
    for i, parte in enumerate(bajada):
        s.append(texto(x_eti, 64 + i * 19, parte, 13, 400, TINTA_SUAVE))
    y0 += max(0, len(bajada) - 1) * 19
    alto += max(0, len(bajada) - 1) * 19
    for j, linea in enumerate(lineas):
        cx = x_tabla + j * ancho_col + ancho_col / 2
        s.append(texto(cx, y0 - 22, linea, 15, 700, SERIES[j % len(SERIES)], "middle"))

    y = y0
    for procedencia, grupo, bloques in grupos:
        s.append(rect(x_eti - 10, y - 8, ancho - x_eti - 40, 28, BANDA, radio=3))
        s.append(texto(x_eti, y + 6, ETIQUETA_PROCEDENCIA[procedencia], 14, 700))
        plural = "instancia" if len(grupo) == 1 else "instancias"
        s.append(texto(ancho - 56, y + 6, f"{len(grupo)} {plural}", 12, 400, TINTA_SUAVE, "end"))
        y += 30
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
            y += 22
            for _, fila in bloque.iterrows():
                s.append(
                    texto(x_eti + 24, y + alto_fila / 2, _corto(fila["instancia"], 40), 12, 400, TINTA_SUAVE)
                )
                for j, linea in enumerate(lineas):
                    cx = x_tabla + j * ancho_col + ancho_col / 2
                    cubierta = bool(fila[linea])
                    color = relleno_serie(j) if cubierta else VACIA
                    s.append(rect(cx - 28, y + 2, 56, alto_fila - 5, color, None if cubierta else BORDE, 3))
                    if cubierta:
                        s.append(texto(cx, y + alto_fila / 2, "✓", 12, 700, "#FFFFFF", "middle"))
                y += alto_fila
        y += 18

    titulo = "Cobertura por instancia y linea base"
    return guardar(nombre, lienzo(ancho, alto, "".join(s), titulo, PIE_CORRIDA, x_eti), Path(destino))


def cobertura_por_faceta(tabla, lineas, destino, faceta="alcance", nombre="cobertura_por_alcance") -> Path:
    """Barras agrupadas: instancias cubiertas sobre el total de cada faceta.

    Cada grupo lleva su total escrito, de modo que la barra se lee como
    proporcion sin que el lector tenga que estimarla, y el cero -que es el
    resultado que importa- aparece rotulado en vez de desaparecer.

    El rotulo del grupo va sobre sus barras y no a su izquierda. En el lienzo
    ancho de la V1.3 cabia al lado; en la pagina vertical, una columna de rotulos
    lo bastante ancha para «P1 · la definicion de la variable» se comia la mitad
    del grafico y dejaba las barras sin recorrido para distinguirse. Puesto
    encima, el rotulo dispone del ancho entero y las barras tambien.
    """
    x_eti, x0 = 34, 76
    ancho = ANCHO
    ancho_util = ancho - x0 - 104
    alto_barra, paso = 20, 26
    alto = 134 + len(tabla) * (18 + len(lineas) * paso + 24) + 34
    maximo = max(int(tabla["instancias"].max()), 1)

    titulo = (
        "Cobertura según cuántos campos mira la regla"
        if faceta == "alcance"
        else "Cobertura según de dónde sale la regla"
    )
    s = [
        texto(x_eti, 40, titulo, 20, 700),
        texto(x_eti, 66, "Instancias cubiertas sobre el total de cada grupo.", 13, 400, TINTA_SUAVE),
        leyenda(x_eti, 93, list(lineas)),
    ]

    y = 134
    for _, fila in tabla.iterrows():
        total = int(fila["instancias"])
        s.append(texto(x_eti, y, fila["etiqueta"], 15, 700))
        plural = "instancia" if total == 1 else "instancias"
        s.append(texto(ancho - 34, y, f"{total} {plural}", 12, 400, TINTA_SUAVE, "end"))
        y += 18
        for j, linea in enumerate(lineas):
            cubiertas = int(fila[linea])
            largo = ancho_util * cubiertas / maximo
            yy = y + j * paso
            # El nombre de la linea sobre su propia barra: en tres barras pegadas
            # la leyenda obliga a contar de arriba abajo para saber cual es cual.
            s.append(texto(x_eti, yy + alto_barra / 2, linea, 12, 700, SERIES[j % len(SERIES)], media=True))
            s.append(rect(x0, yy, ancho_util, alto_barra, "#F6F4F1", radio=3))
            if cubiertas:
                s.append(rect(x0, yy, max(largo, 3), alto_barra, relleno_serie(j), radio=3))
            s.append(
                texto(
                    x0 + ancho_util + 10,
                    yy + alto_barra / 2,
                    f"{cubiertas} de {total}",
                    12,
                    500,
                    TINTA_SUAVE,
                    media=True,
                )
            )
        y += len(lineas) * paso + 24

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
    ancho = ANCHO
    x_eti, x0 = 34, 164
    util = ancho - x0 - 92
    # El subtitulo se envuelve al lienzo en vez de ir en una linea: en la pagina
    # vertical se salia por el borde derecho y el documento lo recortaba (ronda 7).
    subtitulo = envolver(
        "Cobertura de detección: de los registros corrompidos, cuántos vio. "
        "Precisión: de lo que marcó, cuánto estaba de verdad corrompido.",
        ancho,
        x_eti,
    )
    y0 = 92 + len(subtitulo) * 20
    alto = y0 + len(lineas) * 92 + 14

    s = [texto(x_eti, 40, "Qué tanto detecta cada línea y con cuánta precisión", 20, 700)]
    for i, parte in enumerate(subtitulo):
        s.append(texto(x_eti, 66 + i * 20, parte, 13, 400, TINTA_SUAVE))
    y = y0
    for i, fila in comparativa.iterrows():
        color = SERIES[i % len(SERIES)]
        s.append(texto(x_eti, y + 10, fila["Herramienta"], 17, 700, color))
        s.append(texto(x_eti, y + 32, f"{fila['Tipos cubiertos']} instancias", 12, 400, TINTA_SUAVE))
        for k, (clave, rotulo) in enumerate([("Recall", "Cobertura"), ("Precision", "Precisión")]):
            valor = fila[clave]
            yy = y + k * 30
            s.append(texto(x0 - 10, yy + 10, rotulo, 12, 400, TINTA_SUAVE, "end"))
            s.append(rect(x0, yy, util, 20, "#F6F4F1", radio=3))
            if valor and valor == valor:  # descarta NaN
                s.append(rect(x0, yy, max(util * float(valor), 3), 20, relleno_serie(i), radio=3))
                rotulo_valor = f"{float(valor):.1%}".replace(".", ",")
            else:
                rotulo_valor = "—"
            s.append(texto(x0 + util + 10, yy + 10, rotulo_valor, 12, 500, TINTA_SUAVE, media=True))
        y += 92

    return guardar(
        nombre,
        lienzo(ancho, alto, "".join(s), "Perfil de las lineas base", PIE_CORRIDA, x_eti),
        Path(destino),
    )
