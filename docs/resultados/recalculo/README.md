# Paquete de recálculo

Producido el 8 de octubre de 2026 con `make exportar-recalculo` en la máquina con los
microdatos. Sin las dos columnas que transcriben celdas del archivo del DANE; con su
suma en el `.meta.json`, y cubierto por el manifiesto. `make recalcular` sale en verde:
806 cifras de la sesión 10 (y 162 de la corrida corregida `sesion10c`), todas
coincidentes.

Los dos ficheros que permiten recalcular todas las cifras publicadas sin
descargar los microdatos, y por tanto sin registro con correo, sin Spark, sin
Databricks y sin pedirle nada al autor:

| Fichero | Qué es |
|---|---|
| `ledger_publicable.csv` | la verdad-terreno de las tres iteraciones (ledger `4ee089ab`, carpetas `sesion8`, `sesion9` y `sesion10`) sin las dos columnas que transcriben celdas del archivo del DANE, con su propia suma en `ledger_publicable.csv.meta.json` |
| `nativas.csv` | los identificadores de las filas que **ya** violaban una instancia en los datos oficiales, que salen del conteo porque una detección sobre ellas no es ni acierto ni error |

Con ellos y las detecciones archivadas en [`../sesion10/`](../sesion10) (y en `sesion8` y `sesion9` para las iteraciones anteriores):

```bash
make recalcular
```

recompone la tabla comparativa y el desglose por instancia de cada línea, los
compara con lo publicado celda por celda y **falla si una cifra se movió**. No
hay tolerancia: las detecciones están congeladas en el repositorio y la función
de evaluación es determinista, de modo que una diferencia de un milésimo es un
defecto y no ruido. El régimen de ±0,05 de [`REPRODUCIR.md`](../../../REPRODUCIR.md)
cubre otra pregunta —que una línea con modelo vuelva a *proponer* sus reglas— y
aquí no aplica.

## Qué se retiró del ledger, y por qué solo eso

`original_value` e `injected_value`. La primera transcribe literalmente la celda
del archivo oficial; la segunda la reconstruye cuando la estrategia es
invertible (E06 desplaza la categoría un paso dentro de un dominio que el DDI
publica, así que con el sustituto y el dominio se despeja el original).
Publicarlas redistribuiría microdato obtenido bajo registro, que es lo que las
condiciones de uso de la fuente no admiten (ver [`data/README.md`](../../../data/README.md)).

Las otras seis columnas no vienen de la fuente: `row_id` es el índice posicional
que asigna este proyecto, y `column`, `strategy`, `instance`, `is_trap` y
`rationale` salen del plan de inyección y del registro de la taxonomía, los dos
versionados aquí. El argumento columna por columna está en
`COLUMNAS_DE_MICRODATO`, en `src/dcgov/injection/ledger.py`, y
`tests/test_recalculo.py` falla si una de las dos prohibidas vuelve a aparecer.

`row_id` es un **puntero** a una posición del archivo del DANE, no una copia de
su contenido: sin el archivo delante no dice nada, y con el archivo delante no
dice nada que el archivo no diga ya. Publicar un puntero a un documento público
no publica el documento.

## Y qué se le quitó a `nativas.csv`

La columna `instance`. El censo que lo origina empareja cada fila con la regla
que viola, y esa pareja dice más sobre la fuente que todo el ledger junto: el
ledger afirma hechos *negativos* y de baja entropía —que la fila cumplía una
regla publicada, como la cumple casi todo el archivo—, mientras `(fila,
instancia)` afirma uno *positivo* y estrecho. Una instancia como B2, definida
por una combinación de dos códigos, fijaría dos celdas de un registro real.

La evaluación solo usa el identificador, así que retirar `instance` no le cuesta
nada al recálculo. Con el identificador solo se sabe que la fila viola *alguna*
de las 31 instancias, sin cuál, y el reparto agregado ya está publicado en el
censo.

## Lo que el paquete NO permite

**Volver a producir las detecciones.** Eso exige el corpus corrompido, y el
corpus corrompido exige `injected_value`, que es justo lo que se retira. Aquí se
recalcula la *medición* sobre las detecciones archivadas; no se vuelve a
ejecutar DQX ni el perfilador. Quien quiera repetir ese tramo necesita la fuente
y el camino está en [`REPRODUCIR.md`](../../../REPRODUCIR.md), sección 2.

## El segundo caso de estudio

`defunciones/` es el mismo paquete para la corrida única de defunciones no fetales de
2023, producido el 15 de octubre de 2026 con `make exportar-recalculo-defunciones`
(ledger `6c25167e`, carpeta [`../defunciones/`](../defunciones)): el ledger exportado
sin las dos columnas de microdato, con su suma en el `.meta.json`, y los identificadores
de las 277 filas con violación nativa. `make recalcular-defunciones` recompone las
1.106 cifras de su tabla comparativa y de sus cinco desgloses por instancia y las
compara con lo publicado celda por celda; las dos órdenes corren dentro de
`make reproducir`. El bloque de control y el censo por instancia del segundo caso
quedaron versionados al lado de la corrida (`bloque_de_control.csv`, `censo.csv`), y el
manifiesto firma el paquete y la carpeta entera.

## Cómo se produce (una sola vez, con los microdatos presentes)

```bash
make reproduce-eevv          # deja el ledger completo en data/processed/
make exportar-recalculo      # escribe los dos ficheros de este directorio
make reproduce-defunciones   # lo mismo para el segundo caso
make exportar-recalculo-defunciones
make manifiesto              # el manifiesto los declara entre sus entradas
```
