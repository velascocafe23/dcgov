# Guía de adopción: cargar una fuente nueva con su documentación

Esta guía recorre, paso a paso y con un caso concreto, cómo se pone dcgov sobre
una fuente que no es la del experimento. El caso es el que ya está corrido y
versionado: **los viajes en taxi amarillo de Nueva York (NYC TLC, enero de
2026)**, un parquet público con su diccionario de datos en PDF. Cada paso dice
qué orden se corre, qué sale, cuánto tarda y dónde queda. Las cifras son las de
`docs/resultados/adopcion/nyc_tlc_yellow/`; si usted repite la corrida, el
modelo no devolverá exactamente las mismas propuestas, y eso también se dice.

Hay tres caminos, del más ligero al más completo. Los tres producen un contrato
ODCS v3.1.0 con el perfil de procedencia, y los tres pasan por las mismas dos
compuertas: que cada regla cite el documento, y que los datos no la refuten.

| Camino | Qué hace falta | Qué sale | Cuándo usarlo |
|---|---|---|---|
| A · El taller del portal | un navegador | el contrato, descargable | para ver cómo funciona, o para una fuente pequeña, sin instalar nada |
| B · El proceso completo | el repositorio, Spark local, acceso al modelo | la carpeta de la corrida: acta, entrada con huella, cola de revisión, contrato validado | para una fuente real, con todo registrado |
| C · Una fuente propia | lo mismo que B más su documentación en texto | lo mismo que B, sobre sus datos | cuando la fuente es suya |

## Lo único que no es técnico

Hace falta **documentación de la fuente, en texto, con localizadores estables**:
un identificador de variable, un número de apartado, algo a lo que una cita
pueda apuntar y contra lo que se pueda verificar carácter por carácter. Un
diccionario de datos sirve; un PDF escaneado sin capa de texto, no. En el caso
de NYC TLC el diccionario es un PDF con texto, y `preparar.py` lo convierte en
un documento con un apartado por campo (`## C1 · VendorID`, `## C2 ·
tpep_pickup_datetime`, …): esos `C1`, `C2` son los localizadores que las reglas
citan.

## Camino A · El taller del portal

1. Abra el portal (`docs/portal/index.html`, o la página publicada) y vaya al
   taller.
2. Paso 1, los datos: arrastre `muestra.csv`. Para NYC TLC, `make
   adopcion-preparar` deja uno de 50.000 filas en
   `data/adopcion/nyc_tlc_yellow/muestra.csv` (no se versiona; se regenera en
   un minuto).
3. Paso 2, el documento: arrastre `documento.txt`
   (`docs/resultados/adopcion/nyc_tlc_yellow/documento.txt`, versionado).
4. Paso 3, las reglas: pídale propuestas a Claude (en la página publicada) o
   escriba una a mano, con su cita. Pruebe con esta, que es la segunda que el
   proceso completo aceptó:
   - Expresión: `tpep_dropoff_datetime >= tpep_pickup_datetime`
   - Qué dice: la fecha de bajada no puede ser anterior a la de subida.
   - Columnas: `tpep_pickup_datetime, tpep_dropoff_datetime`
   - Citas: `C2` → «The date and time when the meter was engaged.»; `C3` →
     «The date and time when the meter was disengaged.»

   La compuerta de citas comprueba que cada frase esté en el documento tal
   cual; el censo ejecuta la expresión sobre las 50.000 filas y dice cuántas la
   violan (cero, en este caso). Una cita cambiada en una cifra no entra; una
   regla que los datos refutan vuelve a revisión con su tasa.
5. Paso 4, el contrato: descárguelo. Es ODCS v3.1.0 con el perfil de
   procedencia, y pasa la misma orden de validación que el artefacto:

   ```bash
   dcgov validar-contrato contrato.json --ddi documento.txt
   ```

El taller es una reimplementación en JavaScript de la parte determinista; la
autoridad es el Python del repositorio y `tests/test_equivalencia_portal.py`
comprueba que los dos dan lo mismo, incluida una muestra de SECOP II.

## Camino B · El proceso completo, sobre NYC TLC

Requiere el repositorio instalado (`make install`), Java para el Spark local, y
acceso al modelo: la CLI de Databricks autenticada (el `WorkspaceClient` del SDK
toma su configuración) contra un espacio de trabajo que sirva
`databricks-claude-sonnet-4-5`. El censo corre en Spark local; no hace falta
espacio de trabajo para él.

### B1 · Preparar la fuente (un minuto)

```bash
make adopcion-preparar FUENTE=experiments/adopcion/fuentes/nyc_tlc_yellow.yaml
```

Descarga el parquet y el PDF, toma 50.000 filas, convierte todo a texto (es la
convención del experimento: el contrato decide los tipos, no el fichero) y
escribe:

- `data/adopcion/nyc_tlc_yellow/muestra.parquet` y `muestra.csv` (no se
  versionan);
- `docs/resultados/adopcion/nyc_tlc_yellow/documento.txt`, el diccionario con
  un apartado por campo (20 campos documentados de 21 columnas: `row_id` es la
  clave que se añade);
- `meta.json`, con la huella del parquet, la del PDF y la del documento
  (`ee9c7b1e…`), la licencia y la fecha.

La declaración de la fuente es `experiments/adopcion/fuentes/nyc_tlc_yellow.yaml`:
origen, clave de fila, nombre de tabla y las convenciones de formato que el
modelo necesita saber (fechas como `yyyy-MM-dd HH:mm:ss`, importes con punto).

### B2 · Correr la superficie de autoría (un minuto de modelo, dos en total)

```bash
make adopcion FUENTE=experiments/adopcion/fuentes/nyc_tlc_yellow.yaml
```

Lo que pasó en la corrida versionada (`acta.json`, `resumen.json`):

| Etapa | Resultado |
|---|---|
| Entrada del modelo | 5.837 caracteres, huella `70195a83…`; dos llamadas (individual y pares), 60,4 s en total |
| Propuestas | 36 (25 de la llamada individual, 11 de la de pares) |
| Compuerta de forma | 10 descartadas: 7 citan texto que el documento no dice, 1 relaciona diez columnas citando dos, 1 repite una expresión, 1 cita sin texto |
| Censo contra las 50.000 filas | 12 devueltas a revisión |
| Aceptadas | 14, 4 de ellas entre campos |
| Columnas gobernadas | 15 de 20 |
| Validador | contrato válido, 0 reproches |

Lo que el censo devolvió es el resultado más instructivo: la regla 1, «VendorID
debe ser 6 o 7», copia literalmente el diccionario y **la violan el 97,97 % de
los viajes**, porque el texto extraído del PDF perdió los otros dos códigos
que el fichero usa. La regla está bien citada y está mal: solo los datos lo
dicen, y por eso el censo es una compuerta y no un informe. Queda en la cola de
revisión con su cifra, no en el contrato ni en la basura.

Todo queda en `docs/resultados/adopcion/nyc_tlc_yellow/`:

```
entrada.txt            lo que recibió el modelo, exacto, con huella en el acta
respuesta_cruda.txt    lo que devolvió, sin tocar (y respuesta_pares.txt)
acta.json              la corrida: modelo, tope, tiempos, descartes con motivo
cola_revision.csv      las 36 propuestas, una por fila, con su veredicto y su tasa
contrato.odcs.yaml     el contrato: solo las 14 aceptadas
validador.txt          los reproches del validador (vacío)
resumen.json           las cifras de la tabla del estudio
```

Si repite la corrida, las propuestas cambian: el modelo no es determinista ni a
temperatura cero. Lo que no cambia es el proceso, y por eso cada corrida deja
su entrada con huella y su respuesta cruda.

### B3 · Validar y desplegar

```bash
dcgov validar-contrato docs/resultados/adopcion/nyc_tlc_yellow/contrato.odcs.yaml \
    --ddi docs/resultados/adopcion/nyc_tlc_yellow/documento.txt
```

Valida contra el esquema ODCS v3.1.0 y el perfil, recalcula el veredicto de
cada censo desde sus conteos, y con `--ddi` coteja la huella del documento y la
existencia de cada localizador: una regla no cita «el diccionario», cita esta
versión del diccionario.

El contrato válido va al paso Bronze→Silver. En Databricks, con el bundle
desplegado, el job `pipeline` recibe la fuente, el contrato y el origen
(`databricks.yml` muestra los tres parámetros); en local,
`experiments/demo/run_pipeline.py` es el mismo paso con Spark y DQX reales.
Las filas conformes siguen a `<fuente>_silver`; las que incumplen van a
`<fuente>_cuarentena` con la regla, sus columnas, el localizador del documento
y el mensaje del motor.

### B4 · Gobernar la cuarentena

La cuarentena no se vacía sola. La mesa de gobierno
(`docs/portal/gobierno.html`, explicada en [`gobierno.md`](gobierno.md))
carga la cuarentena exportada, alguien decide por fila o por regla si el dato
está mal o si la que está mal es la regla, y `dcgov remediar` escribe la
decisión en la tabla con quién y cuándo, y lista las reglas que vuelven a
revisión del contrato. El tablero (`docs/tablero/`, o el AI/BI de
`observabilidad/`) muestra cómo salió cada carga y qué espera decisión.

## Camino C · Una fuente propia

Lo mismo que B, con dos cosas suyas: el fichero y la documentación.

1. **Declare la fuente.** Si su documentación está en un portal Socrata, en un
   CSV con diccionario en CSV o en un parquet con diccionario en PDF, copie uno
   de `experiments/adopcion/fuentes/*.yaml` (son los tres tipos de origen que
   `preparar.py` sabe leer) y cambie las rutas, la clave de fila, el nombre de
   la tabla y las convenciones. Si está en otra forma, escriba usted el
   `documento.txt` con un apartado por campo (`## C<n> · <campo>`) y una
   `muestra.parquet` con todo como texto, en `data/adopcion/<fuente>/`.
2. **Corra B2, B3 y B4** con su YAML.
3. **O empiece sin modelo.** `cp plantilla/fuente.ejemplo.yaml
   plantilla/mi_fuente.yaml`, edítelo y `make adoptar
   FUENTE=plantilla/mi_fuente.yaml`: sale un armazón de contrato con el
   esquema, la clave y la huella del documento, el texto exacto que recibiría
   la superficie de autoría, y la lista de lo que falta. El armazón **no valida
   a propósito**: un contrato sin reglas no gobierna nada, y dejarlo pasar es la
   forma más común de que un catálogo mienta. Las reglas se escriben a mano con
   su cita (en el taller del portal o con
   `dcgov.contrato.perfil.construir_regla`) y se censan con `dcgov censar`.

La primera regla que conviene escribir no es la más fácil: es una que relacione
dos columnas. Las de una sola columna las induce un perfilador sin documento y
sin usted; las que relacionan columnas están en la prosa del documento, y son
las que este trabajo midió que ninguna herramienta sin documento alcanza.

## Lo que esto no hace

No mide cuántos fallos detectan esas reglas sobre esa fuente: eso exige una
taxonomía de fallos y un corpus corrompido con verdad-terreno por fuente, que
es el segundo caso de estudio y está declarado como pendiente en el informe. El
estudio de adopción responde a otra pregunta, y la responde en tres fuentes de
dos países y dos sectores: el proceso corre sin tocar código y produce un
contrato válido con reglas entre campos.
