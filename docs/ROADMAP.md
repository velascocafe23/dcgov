# Plan de trabajo

Cada entrada es una sesión de trabajo con un entregable ejecutable y una sección
de documento. Ninguna cierra sin commit y sin párrafo escrito.

Eje de objetivos: **Versión A** (cobertura, falsos positivos y esfuerzo de
especificación). MTTD y MTTR permanecen en el planteamiento del problema como
evidencia del fenómeno, no como variables dependientes del experimento.

| # | Sesión | Código | Documento | Estado |
|---|---|---|---|---|
| 1 | Repositorio y entorno reproducible | paquete, semillas, ledger, métricas, CI, DAB | Anexo de reproducibilidad, ADR-000 | hecho |
| 2 | Taxonomía formal de fallos semánticos | `taxonomy.py` v1.0rc1 + registro EEVV | Marco conceptual | hecho |
| 3 | Arnés completo de inyección | 10 estrategias, preparación EEVV, trampas | Diseño experimental | hecho |
| 4 | Líneas base comparativas | runners L1–L5 en Databricks (ADR-003) | Estado del arte con cifras | código hecho · ejecución y documento pendientes |

**2026-10-02 · L3 rehecha.** Toma los metadatos estructurales del DDI (tipo, ancho, rango válido, lista de códigos) en vez de un esquema vacío: el generador nativo compila **94 reglas** donde antes compilaba 0. La cifra bajó de 114 a 94 al corregir el bloqueante de la ronda 7: la obligatoriedad se leía de `invalidos == 0` y se constante-izaba, cuando el DDI declara el faltante como una categoría cuyo código es la comilla. Enmiendas fechadas en [ADR-003](adr/ADR-003-compilacion-nativa-y-lineas-base.md) y en el [preregistro](preregistro.md). **Falta volver a medir L1–L3** con `make lineas-base` y actualizar los apartados 5.1 y 7 del informe con esas cifras, en una sola pasada.

**2026-10-02 · Las tres entregas que pidió el director.** Reproducibilidad por terceros ([`REPRODUCIR.md`](../REPRODUCIR.md), manifiesto, contenedor y plantilla de adopción), el portal del artefacto ([`docs/portal/`](portal/)) y el tablero de resultados en Databricks ([`observabilidad/resultados.sql`](../observabilidad/resultados.sql) y el `.lvdash.json` generado). Lo que queda de ellas: publicar el tablero contra un almacén SQL real —`make tablero-publicar WAREHOUSE=<id>`—, que no se ha ejecutado nunca contra el espacio de trabajo, y medir la tolerancia de ±0,05 de las líneas con modelo en vez de declararla.
| 5 | Especificación del contrato | perfil ODCS con procedencia documental, JSON Schema | Capítulo de diseño, ADR-001 | |
| 6 | Integración con el generador nativo de DQX (ADR-003) | contrato → DQX vía `generate_rules_from_contract` | Arquitectura C4 | alcance reducido |
| 7 | Cuarentena y remediación trazable | aislamiento, metadata, linaje UC | Capítulo de diseño | |
| 8 | Observabilidad activa | freshness, volumen, KS, Chi², PSI, Wasserstein | Valida capítulo matemático | |
| 9 | Ciclo de vida del contrato y CI | versionado, clasificación de cambios, bloqueo de merge | Capítulo de diseño | |
| 10 | Capa de diseño asistida por LLM | generador de hipótesis desde documentación | Capítulo con el resultado negativo | |
| 11 | Preregistro y experimento principal (DANE) | corrida completa | Resultados | |
| 12 | Segundo caso de estudio (USAFacts, datos públicos) | corrida completa | Resultados | |
| 13 | Estudio de esfuerzo de especificación | protocolo cronometrado | Resultados | |
| 14 | Análisis estadístico | pruebas no paramétricas, bootstrap, sensibilidad | Resultados | |
| 15 | Redacción de resultados y discusión | — | Capítulos finales | |
| 16 | Artículo, DOI y sustentación | release etiquetado | Artículo, diapositivas | |

## Preámbulo para abrir cada sesión

> Tesis MCD UPB, autor único Sebastián Velasco Ardila. Framework de contratos de
> datos con observabilidad activa, Bronze–Silver en Databricks. Objetivos versión A.
> Repositorio `dcgov`, estado en `docs/ROADMAP.md`. Vamos por la sesión N: <título>.
> Entregable de código: <...>. Entregable de documento: <...>.


## Deuda abierta

### Cerrada en la sesión 3

- [x] **ADR-002.** Estrategia e instancia como capas separadas, oráculo de
      instancia, ledger v2. `docs/adr/ADR-002-estrategia-e-instancia.md`.
- [x] **Puente `taxonomy.get()` retirado.** El motor recibe el registro de
      forma explícita; una prueba impide que el registro global reaparezca.
- [x] **Ledger con dos columnas.** `strategy` e `instance`. Los ledgers v1 se
      leen y se verifican con su firma original.
- [x] **Campos contra el esquema real.** `test_procedencia.py` lo verifica en
      CI contra el DDI versionado, sin microdatos. Verifica además que todo
      código usado por el registro figure entre las categorías del DDI.
- [x] **`cli.py` sin pruebas.** Estaba además roto desde la sesión 2 (importaba
      `TAXONOMY`, que ya no existía). Cobertura 0 % → 99 %.
- [x] **Restricción de `pyreadstat`.** Enmienda de ADR-000: marcadores de
      entorno, verificados en 3.9.25 y 3.12.
- [x] **CI en rojo desde la sesión 2.** `ruff check` reportaba 94 errores
      sobre `main`. Corregidos sin cambiar la huella del registro.

- [x] **B8 reformulada.** Ver hallazgos. Huella del registro
      `ccfc41b5` → `410cbc1d`.
- [x] **Filas nativas fuera de la evaluación.** `evaluate(excluidas=...)` y
      `dcgov evaluate --nativas`. Adelantado de la sesión 4.

- [x] **Selectores del bloque C** aprobados por el autor. C2 ampliado a
      término o postérmino (antes: 6 casos). La compuerta exige que el ejemplo
      de cada caso cumpla su selector.
- [x] **A1 alcanzable.** `E11_anulacion_de_valor`, decisión del autor. Arregla
      además un bug de la CLI que escribía los nulos como el texto "None".

- [x] **22 instancias nuevas (B11–B32)** aprobadas tras el censo. Cuatro
      formas nuevas: F12 dominio declarado (P1 × A0), F13 presencia
      condicional, F14 orden temporal, F15 código en catálogo (P2 × A0).
      Registro 1.1.0rc1: 15 formas, 36 instancias, 7 celdas pobladas. Huella
      `410cbc1d` → `911ac983`.
- [x] **Saturación documental completa:** 39 de 39 variables recorridas, cada
      una con decisión en `docs/fuentes/saturacion_F35.md`.

### Resultados de líneas base (sesión 4, EEVV 2023, 50.001 registros, 31 instancias)

Corrida limpia: ledger `09c89895`, trampas sin corrupciones. Salidas en
`docs/resultados/sesion4/`.

| Línea | Cobertura | Recall | Precisión | FP filas limpias | FP trampas |
|---|---|---|---|---|---|
| L1 perfilador DQX | 11/31 | 35,5 % | 56,4 % | 0,92 % | 0 |
| L2 IA de DQX con estadísticas | 3/31 | 9,7 % | 100 % | 0 | 0 |
| L3 contrato de solo esquema | 0/31 | 0 | — | 0 | 0 |

1. **Ninguna línea cubre una relación entre campos** (B2, B3, B6, B8, B9,
   B26–B32). Predicción central de la taxonomía, medida.
2. **L1 cubre por coincidencia** A1, A2, B25 y ocho de las catorce de F12. No
   cubre las de mayor cardinalidad (`apgar1`, `apgar2`, `numconsul`, `mes`).
3. **Los falsos positivos de L1 son reglas de no-nulo** sobre `profesion` y
   `codpres`, generadas aunque el corpus limpio tenía vacíos legítimos (466
   y 424). L1 no marca ninguna trampa.
4. **L2 acierta `mes` por conocimiento del mundo**, no por documentación.
5. **Bugs detectados y corregidos antes de la corrida limpia:** trampas sin
   protección por comparar `row_id` texto contra numérico (40 de 900
   corrompidas, 4,4 %), `row_id` heredado en duplicados E09, `row_id`
   ausente del contrato L3, y tasa de FP que dividía celdas entre filas.

### Hallazgos de la sesión 3 (censo sobre 50.001 registros de EEVV 2023)

1. **B8 era falsa con procedencia documentada.** Afirmaba `n_hijosv <= n_emb`
   por definición. 615 violaciones nativas (1,2 %): 438 partos múltiples y
   177 partos simples compatibles con embarazos múltiples anteriores. Pasaba
   la compuerta porque la compuerta verifica que exista un localizador, no que
   la regla sea cierta. Reformulada: con `n_emb = 1`, `n_hijosv <= mul_parto`.
   Quedan 37 violaciones nativas en 20.674 evaluables, todas (2, 1, 1): errores
   de los datos oficiales respecto de sus propias definiciones.
2. **A4 no mide entidades repetidas en esta fuente.** 22 duplicados exactos
   nativos con 24,7 campos sin información en promedio (3,6 en la muestra).
3. **B2, B3, B6 y B9 no tienen violaciones nativas.** Los datos oficiales
   cumplen siempre esas combinaciones.
4. **`n_emb` sí trae datos** aunque el DDI solo documente su código 99.
5. **El DDI no declara el rango de las variables numéricas.** K15 afirmaba
   que `ultcurmad` solo vale 99 y la muestra la contradice en el 96 %.
6. **Las 22 candidatas aprobadas no tienen violaciones nativas.** El DANE
   valida dominios y combinaciones antes de publicar; los fallos reales están
   en relaciones que no valida, como B8.
7. **Principio de diseño derivado:** el censo contra datos reales es parte de
   la fundamentación. Una instancia fundamentada con tasa nativa alta vuelve a
   revisión (`revisar` en el censo).

### Cerrada en la sesión 5 (lenguaje de contratos)

- [x] **Lenguaje de contratos** (ADR-004): ODCS v3.1.0 con perfil de
      procedencia 1.0, JSON Schema oficial y del perfil, validación semántica,
      `dcgov validar-contrato` y `make validar-contratos`. Contrato de ejemplo
      en `contratos/eevv_2023/`, compilado por DQX 0.16 real.
- [x] **Decisiones de arquitectura** para la sesión 6: Airflow en alcance,
      Unity Catalog con linaje, cuarentena con una tabla por fuente.

### Cerrada en la sesión 6 (diseño de la solución)

- [x] **Capítulo 6 del informe** (V0.6): visión general, principios,
      arquitectura C4, componentes, ciclo de vida del contrato y modo
      operativo frente a protocolo de evaluación.
- [x] **Diagramas** en `docs/arquitectura/` (`.dot`, `.png`, `.svg`).
- [x] **ADR-005**: cuarentena por fuente, enrutamiento por criticidad, Unity
      Catalog con linaje, tablas por nombre, Airflow, versionado semántico.

### Cerrada en la sesión 7 (el artefacto)

- [x] **Superficie de autoría** (ADR-006): contexto base con huella, filtro de
      forma que descarta sin enmendar, censo con la semántica de tres valores de
      DQX y revisión que decide. `dcgov censar` y `make demo-autoria`.
- [x] **Protocolo de L5 resuelto por construcción**: L4 y L5 comparten
      `INSTRUCCION_BASE` palabra por palabra, con una prueba que lo verifica; lo
      único que L4 añade es la exigencia de procedencia.
- [x] **Cuarentena por fuente, métricas y enrutamiento por criticidad**
      (ADR-005), probados de extremo a extremo con Spark y DQX reales.
- [x] **Unity Catalog**: propiedades del contrato, etiquetas por columna y
      linaje por leer y escribir por nombre de tabla.
- [x] **DAG de Airflow** por fuente, que detiene la carga si el contrato no es
      válido (`orquestacion/`).
- [x] **Notebooks** de autoría y de pipeline, con sus jobs en el bundle.
- [x] **Tablero de observabilidad**: seis vistas sobre las tablas de métricas,
      con la versión del contrato como dimensión central (`observabilidad/`).
- [x] **Preregistro** (`docs/preregistro.md`): hipótesis, predicciones P1 a P7 y
      parámetros fijados antes de medir L4 y L5. P4 es la central.
- [x] **Informe V0.7**: apartado 6.4.2 reescrito con la autoría implementada y
      estado de la fase 3 actualizado.

### Abierta

- [ ] **Reformular el objetivo específico del informe** que menciona el
      compilador: la compilación se delega a DQX (ADR-003).

- [ ] **Correr L5 y luego L4** en Databricks, en ese orden (preregistro §5), y
      cerrar la comparación de las cinco líneas. Es lo único que falta para la
      tesis empírica.
- [ ] **Circularidad del oráculo.** El oráculo usa los predicados de las
      instancias. Cómo se garantiza que el contrato evaluado sea independiente
      de ellos se decide antes de la sesión 5 y se fija en el preregistro.
- [ ] **Catálogo DIVIPOLA oficial** en `data/raw/divipola.csv`. Sin él, `B1`
      sale del experimento.
- [ ] **Fijar el umbral de revisión nativa.** Provisional en 1 % en
      `config.yaml`. Con ese valor, B8 original (1,24 %) dispara y la
      reformulada (0,18 %) no.
- [x] **Unidad de detección para instancias multicampo** (decisión del autor,
      sesión 4): acierto por fila dentro de las columnas que declara la
      instancia. `evaluate(campos=...)` y `dcgov evaluate --registro`.
- [ ] **K16 y K18** esperan el catálogo DIVIPOLA oficial.
- [ ] **Sección de diseño experimental.** Defensa de la circularidad elegida:
      A + B. Falta la justificación del autor en sus palabras.
- [ ] **Precisar la predicción sobre F12 antes del preregistro.** Un
      perfilador puede coincidir con el dominio declarado cuando el observado
      es igual. Ver la nota de F12 en el registro.
- [ ] **Fundamentar F8 y F9** (`B4`, `B5`, `B7`, `B10`). Sin cambios.
- [ ] **Excepción de `test_una_forma_no_mezcla_procedencias`.** Sin cambios.
