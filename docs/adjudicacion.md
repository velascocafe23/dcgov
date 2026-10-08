# Protocolo de adjudicación de detecciones inválidas

Cómo se llena una ficha y qué sale de ella. Las decisiones metodológicas y su justificación están en [ADR-007](adr/ADR-007-adjudicacion-de-detecciones-invalidas.md); esto es el instructivo.

La función de evaluación cuenta como **inválida** toda detección que no acierta una corrupción anotada. Dentro de esa bolsa hay tres cosas distintas, y solo una es un error de la herramienta. Adjudicar es separarlas, caso por caso, para poder reportar la precisión corregida.

## De principio a fin

Hacen falta el ledger de la corrida, el corpus corrompido y el censo de nativas, que son artefactos derivados y no están versionados. Se regeneran con `make reproduce-eevv`.

```bash
# 1. Una ficha por línea base de la corrida, con el corpus y las reglas de esa corrida
.venv/bin/python experiments/eevv_2023/adjudicacion.py muestrear \
    --corrida docs/resultados/sesion4 \
    --salida  docs/resultados/adjudicacion

# 2. Adjudicar: llenar la columna 'veredicto' de cada ficha_*.csv
#    (hoja de cálculo o editor de texto; los veredictos van en minúscula)

# 3. La precisión ajustada de todas las fichas llenas
.venv/bin/python experiments/eevv_2023/adjudicacion.py calcular \
    --salida docs/resultados/adjudicacion
```

El paso 1 **verifica que el ledger local sea el de la corrida**, comparando su checksum con el que `notas.json` dejó escrito. Si no coincide, se detiene: un ledger regenerado con otra semilla o con otro plan clasificaría las mismas detecciones de otra manera, y la corrección no sería comparable con la tabla del informe.

Para una sola línea base, la CLI del paquete hace lo mismo:

```bash
.venv/bin/dcgov muestrear-invalidas \
    --ledger     data/processed/eevv_2023_ledger.csv \
    --detections docs/resultados/sesion4/detecciones_L1.csv \
    --tool       L1 \
    --nativas    data/processed/eevv_2023_nativas.csv \
    --registro   dcgov.taxonomies.eevv_nacimientos_2023 \
    --corpus     data/processed/eevv_2023_corrupto.parquet \
    --reglas     docs/resultados/sesion4/reglas_L1.yaml \
    --salida     docs/resultados/adjudicacion/ficha_L1.csv

.venv/bin/dcgov precision-ajustada --ficha docs/resultados/adjudicacion/ficha_L1.csv
```

`--nativas` y `--registro` tienen que ser **los mismos que recibió `evaluate`** al producir la cifra publicada. Si no, la ficha corrige una precisión distinta de la del informe.

## La herramienta del navegador

`docs/adjudicacion/adjudicar.html` es la forma que menos cuesta y la que no rompe la firma. Se abre con doble clic (no necesita servidor ni red), se le da la ficha, y por cada caso muestra a la vez lo que hay que mirar: la columna marcada y su valor, lo que el ledger dice de esa fila (y qué columnas tocó, en azul), si está en el bloque de control, la regla, y la fila completa con la celda marcada en amarillo. Una pista encabeza cada caso con la lectura que el protocolo sugiere para ese tipo de fila; la decisión sigue siendo de quien adjudica.

- Teclas `1` a `4` para los cuatro veredictos, `←` `→` para moverse, `Ctrl+Enter` para pasar al siguiente pendiente. La nota se escribe debajo y es obligatoria en `nativa` e `indecidible`.
- El borrador se guarda en el navegador: se puede cerrar y seguir otro día con la misma ficha.
- «Descargar la ficha con veredictos» produce el CSV con las mismas columnas y filas; las trece fijas salen idénticas, de modo que la firma coincide. Se copia sobre la ficha original y se corre `make adjudicar-calcular CORRIDA=docs/resultados/sesion10`. Una prueba del repositorio (`tests/test_adjudicar_html.py`) hace ese recorrido en un Chromium y comprueba que la firma sobrevive.

Para la iteración 3 (`docs/resultados/sesion10/adjudicacion/`) hay 297 casos: 115 de L1, 1 de L2, 31 de L4 y 150 de L5. Lo que decide la tabla del informe son las fichas de L4 y L5; L1 va después.

## Los cuatro veredictos

El vocabulario es cerrado. Un valor fuera de estos cuatro hace fallar el cálculo; no se admite una categoría nueva escrita en la ficha.

| Veredicto | Cuándo | Efecto |
|---|---|---|
| `falso_positivo` | La fila es legítima en esa columna. La herramienta se equivocó. | Cuenta como error |
| `atribucion` | La fila sí estaba corrompida, pero la herramienta la señaló por otra columna o la atribuyó a otra instancia. | Rescata la detección |
| `nativa` | La fila trae un fallo real que los datos oficiales ya traían y que el ledger no anota, porque no lo inyectó nadie. | Rescata la detección |
| `indecidible` | No se puede juzgar con la información de la ficha. | Sale del estimador puntual; vuelve como cota |

**`indecidible` es un veredicto legítimo, no un abandono.** Es la respuesta correcta cuando el valor marcado no se puede declarar ni válido ni inválido sin información que la ficha no trae: un código de municipio que exigiría el catálogo DIVIPOLA, una fecha cuya plausibilidad depende de un registro que no está en la tabla. Lo que **no** se hace es borrar la fila: el cálculo se niega a correr sobre una ficha a la que le faltan casos, porque la muestra dejaría de ser la que la semilla produjo.

Si más del 10 % de la muestra queda indecidible, el resultado lo advierte y el valor a reportar son las cotas, no el punto. Suele significar que la ficha se generó sin `--corpus` o sin `--reglas`.

## Qué trae cada fila de la ficha

Todo lo necesario para juzgar el caso sin abrir otro archivo.

| Columna | Qué es |
|---|---|
| `id_caso` | Identificador derivado del contenido. Sobrevive a que la hoja se reordene. |
| `linea`, `row_id`, `columna` | La detección: qué herramienta, qué registro, qué columna. |
| `estrato` | `control`, las instancias que el ledger anota para esa fila, o `sin_anotacion`. |
| `regla`, `mensaje` | La regla que disparó y lo que exige. |
| `regla_origen` | `deteccion` si la regla es la que efectivamente falló; `candidata_por_columna` si es una de las que *pudieron* fallar sobre esa columna, reconstruida desde el YAML de la corrida. |
| `valor` | El valor de la celda marcada. `(nulo)` si es nulo; vacío si la ficha se generó sin corpus. |
| `ledger_fila` | Lo que el ledger dice de esa fila: instancia, columna y el cambio `original -> inyectado`. `(sin anotacion)` si no dice nada. |
| `en_control` | `si` si la fila pertenece al bloque de trampas. |
| `nativa` | Las instancias que la fila ya violaba en los datos oficiales, según el censo. |
| `fila_json` | La fila completa sin las celdas vacías. Es lo que permite juzgar una contradicción entre campos. |
| `veredicto`, `nota` | **Lo que usted escribe.** La nota es libre y es la que sostiene el veredicto ante un revisor. |

Las detecciones publicadas en `docs/resultados/sesion4/` son pares (registro, columna) y no dicen qué regla disparó; por eso en esa corrida `regla_origen` vale `candidata_por_columna`. **No lea una candidata como la regla que efectivamente falló.**

## Cómo leerse un caso

El orden que menos trabajo cuesta:

1. **`en_control` = `si`** → la fila es legítima por construcción: nadie la corrompió y el censo la dejó fuera por ser rara pero correcta. El veredicto esperado es `falso_positivo`. Estas filas son la calibración: si se encuentra rescatando muchas, está rescatando de más en toda la ficha.
2. **`ledger_fila` nombra una instancia** → la fila sí estaba corrompida. Compare la columna marcada con la que el ledger dice que se tocó. Si la herramienta señaló otra columna de la misma fila y el fallo es el mismo hecho, es `atribucion`. Si señaló algo sin relación con la corrupción anotada, mire el valor: puede ser `nativa` o `falso_positivo`.
3. **`ledger_fila` = `(sin anotacion)`** → nadie tocó esa fila. Decide el valor y la regla: si el valor incumple de verdad lo que la regla exige y el incumplimiento es real en el dato oficial, es `nativa`; si la regla es la que está mal —un dominio que el DDI no cierra, un rango que el documento no declara así—, es `falso_positivo`.

Deje nota siempre en los `nativa` y en los `indecidible`. Son los dos veredictos que un revisor va a querer verificar.

## Qué se puede y qué no se puede cambiar en la ficha

La ficha va firmada, pero solo en las trece columnas fijas. `veredicto` y `nota` quedan fuera de la firma por construcción: la ficha existe para que alguien escriba en ella.

- **Sí:** escribir `veredicto` y `nota`, reordenar las filas, abrirla y guardarla en una hoja de cálculo.
- **No:** editar cualquier otra columna, añadir filas, borrar filas. El cálculo se niega y dice cuál de las dos cosas pasó.

Si una hoja de cálculo altera las columnas fijas al guardar —reformateando un número o comiéndose un cero inicial—, recupere la ficha original y traslade ahí los veredictos por `id_caso`.

## Qué sale del cálculo

```
<línea>: precision cruda <C>%, ajustada <A>% (IC 95%: <lo>%-<hi>%); <n> de <N> invalidas adjudicadas
```

No hay cifras de ejemplo aquí a propósito: las únicas que valen son las que salga de correr el procedimiento sobre una ficha realmente adjudicada.

- **cruda** es la que publica `comparativa.csv`: no cambia, va al lado para que se vea la magnitud de la corrección.
- **ajustada** es `cruda + (1 − cruda) · θ`, donde `θ` es la fracción estimada de inválidas que no son error.
- **IC** es el intervalo de Wilson sobre el tamaño efectivo del diseño estratificado.
- **cotas**, cuando hay indecidibles: la precisión si todos fueran falsos positivos y si ninguno lo fuera.

La tabla de `precision_ajustada.csv` es la que responde al criterio 5 de la sustentación.

El `por_estrato` que el comando imprime es la auditoría del muestreo: `N_h` es el tamaño del estrato en la población, `n_h` los casos adjudicados en él y `theta_h` la proporción rescatada. Un estrato con `N_h` grande y `n_h` cero significa que su población heredó el `θ` global por imputación; el resumen lo dice cuando pasa.
