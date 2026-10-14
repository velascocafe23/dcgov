"""Tablas y figuras del capitulo de resultados, desde una corrida versionada.

    python experiments/eevv_2023/analizar.py [directorio] [--salida docs/resultados/figuras]

Lee las tablas por instancia de una corrida, las cruza con el registro de la
taxonomia y produce las figuras y las tablas que cita el informe. Todo lo que
aparece en el documento sale de aqui, de modo que repetir la corrida repite las
figuras sin pasos manuales.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from dcgov.cli import cargar_registro
from dcgov.resultados import analisis, cargar, matriz_de_cobertura
from dcgov.resultados.figuras import cobertura_por_faceta, perfil_de_lineas
from dcgov.resultados.figuras import matriz_de_cobertura as figura_matriz


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("corrida", nargs="?", default="docs/resultados/sesion10")
    p.add_argument("--salida", default="docs/resultados/figuras")
    p.add_argument("--registro", default="dcgov.taxonomies.eevv_nacimientos_2023")
    args = p.parse_args()
    REGISTRO = cargar_registro(args.registro)

    corrida, salida = Path(args.corrida), Path(args.salida)
    por_linea = cargar(corrida)
    lineas = list(por_linea)
    matriz = matriz_de_cobertura(REGISTRO, por_linea)

    resumen = analisis.brecha(matriz, lineas)
    print(f"corrida: {corrida}")
    print(f"lineas:  {', '.join(lineas)}")
    print(
        f"instancias evaluadas: {resumen['instancias_evaluadas']} "
        f"({resumen['instancias_multicampo']} relacionan dos o mas campos)\n"
    )

    procedencia = analisis.por_procedencia(matriz, lineas)
    alcance = analisis.por_alcance(matriz, lineas)
    print("Cobertura por procedencia de la regla")
    print(procedencia[["etiqueta", "instancias", *lineas]].to_string(index=False), "\n")
    print("Cobertura por alcance de la regla")
    print(alcance[["etiqueta", "instancias", *lineas]].to_string(index=False), "\n")

    multicampo = analisis.relaciones_entre_campos(matriz, lineas)
    cubiertas = int(multicampo[lineas].any(axis=1).sum())
    print(f"Instancias que relacionan dos o mas campos: {len(multicampo)}")
    print(f"  cubiertas por alguna linea: {cubiertas}")
    if cubiertas == 0:
        print("  -> ninguna linea alcanza una relacion entre campos\n")

    salida.mkdir(parents=True, exist_ok=True)
    matriz.to_csv(salida / "matriz_cobertura.csv", index=False)
    procedencia.to_csv(salida / "cobertura_por_procedencia.csv", index=False)
    alcance.to_csv(salida / "cobertura_por_alcance.csv", index=False)
    multicampo.to_csv(salida / "relaciones_entre_campos.csv", index=False)

    figuras = [
        figura_matriz(matriz, lineas, salida),
        cobertura_por_faceta(alcance, lineas, salida, "alcance", "cobertura_por_alcance"),
        cobertura_por_faceta(procedencia, lineas, salida, "procedencia", "cobertura_por_procedencia"),
    ]
    comparativa = corrida / "comparativa.csv"
    if comparativa.exists():
        figuras.append(perfil_de_lineas(pd.read_csv(comparativa), salida))
    for f in figuras:
        print(f"-> {f}")


if __name__ == "__main__":
    main()
