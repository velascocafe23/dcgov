# La mesa de gobierno: ¿este dato está bien o no?

La cuarentena no se vacía sola (ADR-005). Cada fila desviada espera que alguien
decida si el dato está mal o si la que está mal es la regla, y esa decisión queda
escrita con quién y cuándo. Esta es la herramienta con que se decide y la orden
que aplica lo decidido.

## De principio a fin

```bash
# 1. La cuarentena de una fuente, exportada a CSV (el esquema de la fuente mas las
#    columnas dcgov_*). En Databricks:
#       SELECT * FROM <catalogo>.<esquema>.<fuente>_cuarentena WHERE dcgov_estado = 'pendiente'
#    y descargar el resultado. Sin Databricks, la demostracion la deja en
#    docs/resultados/operacion/cuarentena.csv:
make demo-pipeline

# 2. Decidir: abrir docs/portal/gobierno.html en el navegador, cargar el CSV,
#    decidir fila a fila o por regla entera, descargar decisiones.csv.

# 3. Aplicar lo decidido. Sobre la tabla, con Spark (un cuaderno o un job de Databricks):
dcgov remediar --decisiones decisiones.csv --tabla <catalogo>.<esquema>.<fuente>_cuarentena --reglas reglas_a_revision.csv
#    O sobre el CSV exportado, sin Spark:
dcgov remediar --decisiones decisiones.csv --cuarentena cuarentena.csv --reglas reglas_a_revision.csv
```

## Las cinco decisiones

| Decisión | Estado que deja | Qué significa |
|---|---|---|
| Dato erróneo | remediada | El dato estaba mal; se corrige en la fuente y la fila se reprocesa |
| Reprocesar la fila | remediada | El incumplimiento fue de la carga (formato, conversión), no del dato |
| Dato legítimo, la regla falla | descartada | La fila es correcta y la regla no contempla ese caso: **la regla vuelve a revisión del contrato** |
| No aplica a esta fila | descartada | Caso que el documento admite y la regla no contempla, sin revisar la regla |
| Duplicado | descartada | Ya atendida por otra decisión, o duplicado de carga |

El estado sale de la decisión y no al revés: quien decide dice qué pasó, y de ahí
se sigue si la fila queda remediada o descartada. Nada se borra: una fila
remediada sigue siendo evidencia de que la fuente tuvo ese problema, y es lo que
el tablero usa para responder si una versión del contrato detectó más o solo
molestó más.

La decisión es por **fila y regla**: una fila con dos reglas incumplidas puede
estar bien para una y mal para la otra. Lo ya decidido no se vuelve a decidir.

## Lo que sale

- La tabla (o el CSV) con `dcgov_estado`, `dcgov_remediado_por`,
  `dcgov_remediado_en` y `dcgov_nota_remediacion` escritos en las filas decididas.
- `reglas_a_revision.csv`: las reglas que al menos una decisión devolvió a
  revisión, con cuántas filas lo piden. Es la señal que cierra el ciclo: de la
  cuarentena al contrato, y no solo del contrato a la cuarentena.

## El fichero de decisiones

CSV con estas columnas, que la mesa produce y `dcgov remediar` valida una por una
antes de tocar nada (una decisión sin `quien`, con un motivo desconocido o con
un estado que no corresponde a su motivo rechaza el fichero entero):

```
clave_columna, clave, regla, estado, motivo, quien, nota, decidido_en
```

## Lo que lo prueba

`tests/test_gobierno.py`: la validación de las decisiones, la aplicación por
(fila, regla) sin tocar lo ya decidido, la orden de línea de comandos con la
lista de reglas a revisión, el SQL que llega a la tabla (con la regla en el
`WHERE` y la nota escapada) y, con Playwright, la mesa de extremo a extremo
sobre la cuarentena de la demostración: cargar, decidir, aplicar a toda una
regla, descargar y remediar.
