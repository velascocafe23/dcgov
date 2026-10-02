# Acta de la ronda 2

**Fecha:** 2026-10-02 · **Versión sometida:** informe V0.8 · repositorio en `6f843b5`
**Revisores:** los mismos de la ronda 1, con el encargo de **verificar las
correcciones**, no de volver a revisar el trabajo entero.

## Veredicto

El revisor técnico verificó los 16 hallazgos suyos que el acta de la ronda 1
declaraba corregidos: **9 cerrados, 6 parciales, 1 no cerrado**. Y encontró **seis
defectos nuevos, tres de ellos bloqueantes, introducidos por las propias
correcciones**. Es el resultado que hacía falta: una ronda de verificación que no
encuentra nada no verifica nada.

El revisor metodológico leyó los textos nuevos —resumen, abstract, introducción,
limitaciones y conclusiones— y encontró **nueve puntos donde sobreafirman, dos de
ellos errores de hecho**, además de verificar las referencias que había citado en la
ronda 1.

| Criterio | R1 (T / M) | R2 (T / M) |
|---|---|---|
| 1 · Problema y pertinencia | 5 / 4 | 5 / 4 |
| 2 · Estado del arte | 3 / 1 | 3 / **1** |
| 3 · Rigor metodológico | 4 / 2 | 4 / **2** |
| 4 · Artefacto | 2 / 4 | **3** / 4 |
| 5 · Evaluación | 2 / 2 | **2** / **2** |
| 6 · Reproducibilidad | 3 / 4 | **4** / 4 |
| 7 · Comunicación | 4 / 3 | 4 / **4** |

Mención de honor: **sigue sin proceder**, por los mismos dos criterios.

## La observación que vale más que los hallazgos

> «Los tres bloqueantes nuevos comparten mecanismo con los cinco de la ronda 1: una
> pieza se escribe, se afirma correcta en el comentario y en el acta, y la prueba que
> la cubriría no existe o se ejecuta en un entorno donde el defecto no puede
> aparecer. La corrección de fondo no es otro parche: es una corrida del cuaderno
> contra el workspace cuyo resultado se publique junto a `metricas.json`.»
> — revisor técnico

Se acepta sin reservas. Entra en la ronda 3 como la primera tarea, y hasta que
exista ninguna afirmación sobre la capa de operación debe presentarse como
verificada contra Unity Catalog.

## Los seis defectos nuevos, y qué se hizo

| id | Defecto que introdujo la ronda 1 | Corrección | Prueba |
|---|---|---|---|
| **N-01** | El `MERGE` que se añadió para no duplicar **no era idempotente**: llevaba `dcgov_ejecucion` en su condición, y ese identificador se derivaba del reloj, de modo que cada reintento producía otro y la condición no emparejaba nunca. El `MERGE` se comportaba exactamente como un `append`, que es lo que venía a corregir | `Ejecucion` recibe `carga` —qué se está validando: el fichero, la versión de la tabla Bronze, la fecha lógica del DAG— y deriva su identificador de ella con BLAKE2b. Sin `carga`, la propiedad `reproducible` es falsa y `fusionar` **se niega a escribir**. La condición del `MERGE` ya no lleva el identificador de la ejecución: lo que identifica una fila es la fila | `test_dos_corridas_de_la_misma_carga_comparten_identificador`, `test_una_ejecucion_sin_carga_declarada_no_puede_fusionar`, `test_la_llave_de_fusion_no_lleva_el_identificador_de_la_ejecucion` |
| **N-02** | El censo empezó a devolver a revisión por cobertura insuficiente y el validador del contrato, que seguía mirando solo la tasa, declaraba que esa misma propuesta correspondía aceptarla. Las dos mitades de la corrección de T-07 se contradecían, y un contrato legítimo dejaba de validar | Una sola función, `veredicto_de_censo`, en `contrato/perfil.py`, que llaman el censo al proponer y el validador al admitir | Reproducido antes de corregir; el contrato de ejemplo vuelve a validar |
| **N-03** | `CREATE TABLE IF NOT EXISTS … USING DELTA` sin columnas seguido de `COPY INTO … mergeSchema='false'`: una tabla de cero columnas nunca coincide con el esquema de entrada, de modo que la primera carga falla. Choque entre la corrección de T-08 y la de T-11, aplicadas sin reconciliarse | Bronze se crea con el esquema que declara el contrato (`columnas_declaradas`), que además es lo coherente con T-11: el esquema lo manda el contrato y no el fichero que llegue | `columnas_declaradas` + la comprobación de esquema, que ahora **detiene la carga** si faltan columnas declaradas en vez de solo imprimirlo |
| **N-04** | Las vistas del tablero contaban `count(DISTINCT row_id)`: la indirección que se introdujo para cerrar T-02 no llegó al SQL, de modo que una fuente con otra clave rompía las vistas con el mismo defecto que T-02 denunciaba | `${clave}` como parámetro de las vistas, documentado en la cabecera del fichero | `observabilidad/tablero.sql` |
| **N-05** | El CI instalaba `dqx>=0.16` y `pyspark>=3.5,<4.1`, contradiciendo los pines exactos que T-22 había añadido. Y **pyspark 3.5 trae ANSI desactivado**: la única prueba del hallazgo más caro de la ronda 1 podía estar corriendo en el modo donde el defecto no se manifiesta | Las mismas versiones exactas en el CI | `.github/workflows/ci.yml` |
| **N-06** | `fusionar` usaba `hash()` de Python, que ADR-000 prohíbe explícitamente por estar aleatorizado por proceso | BLAKE2b, como en `seeds.py` | `src/dcgov/operacion/pipeline.py` |

## Lo que faltaba de los parciales, y qué se hizo

- **T-05.** La guarda solo buscaba `cast(`, y Databricks acepta `columna::INT` y las
  funciones `int(x)`, `double(x)` y las demás, que bajo ANSI lanzan igual. El patrón
  cubre ahora las tres formas, en el validador y en la compuerta, y el banco
  adversario tiene un caso por cada una. Cuatro pruebas parametrizadas lo fijan.
- **T-07.** En operación nada contaba las filas sobre las que una regla no decide
  nada. `no_evaluables_por_regla` las cuenta por regla, el cuaderno las publica en
  las métricas y la figura del reparto de la carga las nombra. En la corrida del
  demo aparecen las treinta filas con un valor no convertible: **no están en la
  cuarentena, pasaron a Silver, y ahora la métrica lo dice**.
- **T-11.** El cuaderno solo imprimía los avisos de esquema. Ahora los registra en
  las métricas y **detiene la carga** si faltan columnas que el contrato declara.
- **T-02.** El contrato de ejemplo declara ya `dcgovClaveFila`.
- **T-22.** Cerrado con N-05.
- **T-08.** El `COPY INTO` corregido con N-03. Los matices del linaje de Unity
  Catalog —retención de un año en las tablas de sistema, versiones mínimas de DBR
  para *streaming* y para pipelines, las UDF sin linaje de columna— siguen sin estar
  en el capítulo 6. Queda para la ronda 3.

## Los nueve puntos donde el texto nuevo sobreafirmaba

Los escribí yo en esta misma sesión y el revisor los encontró a la primera. Siete se
corrigieron; los dos primeros eran errores de hecho.

| id | Qué decía | Qué dice ahora |
|---|---|---|
| **M-20** | «Cuatro de las treinta y seis instancias son alcanzables induciendo de la distribución observada» | La faceta predice el **techo**, no el conteo: cuatro tienen procedencia distribucional declarada y la inducción alcanza once, porque en siete variables el dominio observado coincide con el declarado. La figura b02 lo refutaba en la misma página |
| **M-19** | «Ese instrumento es independiente del artefacto que evalúa» en las conclusiones, dos páginas después de que las limitaciones dijeran que el estímulo y el criterio comparten origen | «Es reproducible y está versionado. Lo que todavía no es, y conviene no confundirlo, es independiente del artefacto que evalúa: su oráculo son los predicados de la taxonomía» |
| **M-22** | «Las plataformas de datos modernas verifican la calidad de sus tablas columna por columna» (en el resumen y en el abstract) | «Las herramientas que **derivan automáticamente** sus reglas las formulan columna por columna. Expresar una regla que relacione varias columnas es posible en todas ellas; lo que ninguna sabe hacer es proponerla» |
| **M-23** | «no está en la distribución de ninguna de las tres» | «no está en la distribución **marginal** de ninguna de las tres, y los perfiladores evaluados solo examinan marginales». La celda correspondiente del cierre facetado está declarada vacía justificada, no imposible |
| — | «demuestra que el hueco es sistemático» | «es consistente en las **seis relaciones distintas** evaluadas»: las doce instancias se reducen a unas seis relaciones |
| — | «No es cuestión de grado ni de configuración» | Se suprime «ni de configuración», que es justamente lo que no se probó, y se dice qué falta para poder afirmarlo |
| — | Titular «La documentación de la fuente es un artefacto ejecutable» sobre un párrafo que solo habla de las alternativas | «Las reglas que relacionan campos no están al alcance de la inducción desde los datos» |
| **M-24** | «se corre sobre cincuenta mil filas» | «sobre un corpus **sintético** de cincuenta mil filas —no sobre la muestra de EEVV—», y se aclara que los 555/555 comprueban el enrutamiento del motor y no la calidad de las reglas |
| **M-21** | Las limitaciones omitían cuatro ya aceptadas | Se añaden las cuatro: el fallo de L1 en dos de los cuatro controles del instrumento, la debilidad de L3 y la ausencia de línea humana, que la precisión se mide contra el catálogo del propio autor, y que las doce instancias son unas seis relaciones |

## Verificación de las referencias de M-01

El revisor metodológico comprobó lo que había citado, y el resultado obliga a dos
cosas.

**Verificadas y citables:** LeDQeR (arXiv:2609.06053, sep-2026), con el matiz
decisivo de que **las contradicciones multicolumna son su debilidad declarada, con
F1 ≈ 0,4**; Akella et al., EMNLP 2025 Industry Track, arbitrado y por tanto
preferible a cualquier preprint; Ehrlinger et al. (arXiv:2604.09163), que respalda
la justificación de las líneas base; TableEG (arXiv:2507.10934), como preprint y no
como PVLDB —el revisor corrige aquí su propia cita de la ronda 1—; y Auto-Test
(arXiv:2504.10762), cuyo *venue* hay que comprobar en la cabecera del PDF antes de
escribirlo.

**Retirada:** arXiv:2507.21056, preprint de autor único con referencias de relleno.
No entra.

La frase con la que la contribución debe reenunciarse está en el informe de la ronda
2 y entra en la ronda 3, con el estado del arte.

## Qué entra en la ronda 3

1. **Una corrida del cuaderno contra el workspace**, con su resultado publicado junto
   a `metricas.json`. Es la respuesta de fondo a la observación de método, y hasta
   que exista toda afirmación sobre la operación es una afirmación sobre código
   leído.
2. **La enmienda del preregistro**, con los diez puntos que el revisor metodológico
   marcó como obligatorios **antes** de medir L4 y L5: M-06, M-18, M-03, M-09, M-05,
   M-04, M-07, M-10, M-08 y M-14. Cada uno introducido después obliga a repetir la
   medición.
3. **La solicitud a DANE** del instructivo de validación (M-02). Se pide ya porque es
   lenta, aunque no bloquee.
4. **El estado del arte** (M-01, M-11, T-10) y la frase de contribución reenunciada.
5. **El gobierno** (T-15) y el resto de lo aceptado en la ronda 1.
