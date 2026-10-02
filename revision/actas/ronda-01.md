# Acta de la ronda 1

**Fecha:** 2026-10-02 · **Versión sometida:** informe V0.7 · repositorio en `899b6f3`
**Revisores:** técnico (plataforma Databricks) y metodológico (diseño experimental
y detección de anomalías), con los briefs de [`../comite/`](../comite/).

## Veredicto

| | Técnico | Metodológico |
|---|---|---|
| Bloqueantes | 6 | 7 |
| Mayores | 9 | 7 |
| Menores | 7 | 3 |
| Sugerencias | 2 | 1 |
| **Mención de honor** | no | no |

Los dos revisores coinciden en lo mismo por caminos distintos: **el instrumento es
mejor que el resultado**. El arnés de inyección, el ledger, el determinismo y la
taxonomía están por encima de lo que se le pide a una maestría; lo que el trabajo
concluye hoy todavía no.

Calificaciones por criterio (técnico / metodológico):

| Criterio | T | M |
|---|---|---|
| 1 · Problema y pertinencia | 5 | 4 |
| 2 · Estado del arte | 3 | **1** |
| 3 · Rigor metodológico | 4 | **2** |
| 4 · Artefacto | **2** | 4 |
| 5 · Evaluación | **2** | **2** |
| 6 · Reproducibilidad | 3 | 4 |
| 7 · Comunicación | 4 | 3 |

La divergencia en «Artefacto» es la que más dice: el revisor metodológico lo
calificó 4 leyendo el diseño, y el técnico 2 ejecutándolo. Tenía razón el técnico,
y la diferencia entre los dos números es exactamente lo que esta ronda corrigió.

## Lo mejor, según los revisores

> «La delimitación del aporte es la más honesta que he leído en una tesis de
> plataforma: el autor ejecutó el perfilador de DQX sobre sus propios datos,
> reportó que produjo 91 reglas monocolumna y que ninguna detectó las
> inconsistencias entre campos, y construyó el trabajo sobre ese resultado
> negativo.» — revisor técnico

> «Un arnés de inyección con oráculo bidireccional, ledger firmado y determinismo
> verificado en CI, más una taxonomía facetada de 15 formas y 36 instancias sobre
> las 39 variables de una fuente oficial.» — revisor metodológico

## La pregunta que hay que poder responder en la sustentación

> «Usted inyecta exactamente la combinación que su predicado prohíbe, su oráculo
> es ese mismo predicado, y quien acepta o rechaza las reglas de L4 es el autor de
> ese predicado, mientras L5 no tiene revisor. ¿Qué mide su experimento que no sea
> su propia taxonomía comparándose consigo misma?»

Esa pregunta no se responde con una corrección de código. Está en el plan de la
ronda 2.

---

## Disposición: lo corregido en esta ronda

Todo lo de aquí está en el repositorio, con la prueba que lo verifica.

| id | Hallazgo | Qué se hizo | Verificado con |
|---|---|---|---|
| **T-01** | Silver se escribía con `overwrite`: la segunda carga borraba la primera | `escribir_tabla` **rechaza** el modo `overwrite` con un error que lo explica; el notebook usa `fusionar`, un `MERGE` idempotente | `test_silver_no_se_puede_sobrescribir` |
| **T-02** | `metricas` devolvía cero filas en cuarentena si faltaba `row_id`; `detalle_por_regla` lanzaba una excepción | La clave de fila se declara en el contrato (`dcgovClaveFila`), viaja en `Ejecucion.clave` y su ausencia levanta `SinClaveDeFila` | `test_una_carga_sin_clave_de_fila_falla_en_vez_de_contar_cero`, `test_la_clave_de_fila_se_declara_en_el_contrato` |
| **T-03** | La etiqueta usaba la clave `dcgov.reglas`, y Unity Catalog no admite `.` en claves de etiqueta | Clave `dcgov_reglas`, valor recortado a 256 caracteres, y la vista 6 del tablero actualizada | `CLAVE_ETIQUETA` + `observabilidad/tablero.sql` |
| **T-04** | El pin de versión del contrato no llegaba al job: el notebook re-leía el YAML | El DAG pasa `contrato_version` y `contrato_huella`; el notebook recalcula la huella y **aborta si no coincide** | `notebooks/pipeline_bronze_silver.py` §1 |
| **T-05** | `CAST` sin `TRY_` sobre columnas de texto: con el modo ANSI de Spark 4, un valor no convertible **aborta la carga entera** | El contrato usa `TRY_CAST`; el validador del perfil y la compuerta de autoría **rechazan** el `CAST` desnudo; el demo del pipeline inyecta 30 filas no convertibles para que la diferencia se vea en la corrida | `test_una_regla_con_cast_desnudo_no_pasa_la_validacion`, caso `cast_desnudo` del banco, `run_pipeline.py` |
| **T-06** | El entorno traía DQX 0.13 mientras el informe afirmaba haber verificado contra 0.16 | **Parcialmente aceptado.** Se instaló 0.16, se regeneró la compilación y **coincide exactamente** con el fixture guardado: la afirmación del informe era cierta, lo que faltaba era el pin. Versión fijada en `pyproject.toml`, el Makefile y el notebook, y una prueba marcada regenera la compilación contra DQX ejecutado en vez de confiar en el fixture | `test_la_compilacion_local_coincide_con_dqx_0_16_de_verdad` |
| **T-07** | Una expresión que devuelve `NULL` no marca la fila: una regla evaluable en el 5 % del corpus pasaba la compuerta con tasa cero | El censo informa `noEvaluables` y `coberturaEvaluable`, y una cobertura por debajo del 50 % devuelve la propuesta a revisión con el motivo escrito | `test_el_censo_devuelve_a_revision_una_regla_que_casi_no_mira_nada` |
| **T-08** | Bronze se cargaba por ruta, perdiendo el linaje aguas arriba | `COPY INTO` contra la tabla nombrada | `notebooks/pipeline_bronze_silver.py` §2 |
| **T-11** | `mergeSchema=true` absorbía en silencio toda columna nueva | Retirado. `comprobar_esquema` compara la carga con el contrato y avisa de lo que falta y de lo que sobra | `test_el_cambio_de_esquema_se_detecta_en_vez_de_absorberse` |
| **T-12** | El DAG consultaba `dcgov.validaciones`, un nombre de dos niveles | Nombre de tres niveles, catálogo y esquema parametrizados, y la fuente pasada como parámetro de consulta en vez de interpolada | `orquestacion/dags/dcgov_eevv_2023.py` |
| **T-14** | La cuarentena no tenía estado: la cola crecía sin fin y el ciclo no se podía cerrar | Columnas `dcgov_estado` y `dcgov_detectado_en`, escritura idempotente con `fusionar`, y dos vistas del tablero: la cola de lo pendiente y el histórico de lo remediado | `test_la_cuarentena_lleva_estado_y_momento` |
| **T-16** | `detectar_carga` miraba el sistema de ficheros del worker de Airflow | Se pregunta al Volume por el SDK | `orquestacion/dags/dcgov_eevv_2023.py` |
| **T-19** | Valores interpolados sin escapar en `SET TBLPROPERTIES` y `SET TAGS` | `_literal` escapa; el DAG usa parámetros de consulta | `src/dcgov/operacion/pipeline.py` |
| **T-21** | La figura b01 decía 50.101 registros y el texto 50.001 | Las dos cifras son ciertas y de cosas distintas: la muestra tiene 50.001 y la estrategia de duplicación agrega 100. La figura lo dice ahora | `b01_cifras_del_experimento` |
| **T-22** | Sin cota de versión para `pyspark` ni `databricks-labs-dqx` | Extra `spark` con versiones exactas, y el Makefile con las mismas | `pyproject.toml`, `Makefile` |
| **T-23** | `etiquetar_columnas` leía `columns` y no `column` | Lee las dos formas | `src/dcgov/operacion/pipeline.py` |

**Trece bloqueantes y mayores cerrados, con dieciséis pruebas nuevas.** El revisor
técnico dijo que la capa de operación nunca había corrido contra Unity Catalog, y
tenía razón: los cinco defectos que lo demostraban eran precisamente los que una
corrida local no podía encontrar, y por eso esta ronda añadió pruebas que sí los
encuentran sin necesidad de un workspace.

## Disposición: lo aceptado y pendiente

Son correcciones reales que esta ronda no alcanzó a hacer. Cada una tiene dueño en
el plan de la ronda 2.

| id | Qué falta | Por qué no se hizo hoy |
|---|---|---|
| **M-01** | Situar el aporte frente a LeDQeR, Auto-Test y el preprint de contratos generados por IA, y reenunciar la contribución en lo que quede en pie | Hay que leer las tres fuentes antes de escribir la frase, y la frase es lo que el jurado va a juzgar. No se improvisa |
| **M-02** | Pedir al DANE el «Instructivo de Validación y Depuración» que la metodología de EEVV cita, y reincorporar B4, B5, B7 y B10 | Depende de una gestión institucional con plazo propio. Es además la mejor noticia del acta: ese instructivo sería un **oráculo que no escribió el autor** |
| **M-03** | Testigos reservados: declarar varias combinaciones por instancia, inyectar unas y guardar otras | Es la corrección más importante de las pendientes y cambia el plan de inyección. Va antes de medir L4 |
| **M-04** | Volver la aceptación de L4 mecánica y preespecificada, o añadir un segundo anotador ciego | Decide qué significa P4. Va en la enmienda del preregistro, antes de la primera corrida |
| **M-05** | Reportar A1–A4 por línea, incluidos los fallos de L1 en A3 y A4, y rediseñar A3 | Aceptado sin reservas: el propio trabajo escribió la regla que ahora lo obliga |
| **M-06** | Separar el preregistro en «ya medido» y «por medir», con fecha verificable y predicciones que puedan fallar | Va con M-04 en la misma enmienda |
| **M-07** | Rehacer L3 como contrato ODCS con tipos y enumeraciones, y conseguir una línea humana | L3 con todo `STRING` no puede detectar nada por construcción: el revisor tiene razón en llamarlo espantapájaros |
| **M-08** | Adjudicar a mano una muestra de las detecciones «inválidas» y reportar precisión ajustada | Trabajo manual acotado; entra en la ronda 2 |
| **M-09** | Ampliar el bloque de control a las 8 instancias centrales que no cubre | Aceptado |
| **M-10** | Reportar la cobertura agrupada por relación además de por instancia | Aceptado |
| **M-11** | Añadir la literatura de *statistical data editing* (Fellegi–Holt, Eurostat, `validate`/`validatetools`) | Aceptado. Es el flanco más fácil para un jurado con formación estadística |
| **M-12** | Instanciar los tres ciclos de DSR y producir la matriz de criterios que la Tabla 1 promete | Aceptado |
| **M-13** | Reportar las violaciones nativas de las 31 instancias, no solo las de B8 | El censo ya las calcula: es reportarlas |
| **M-14** | Reformular el objetivo general a lo que el diseño mide, y cerrar o retirar la variable de esfuerzo | Aceptado |
| **T-09** | Usar `apply_checks_by_metadata_and_split` de DQX y quedarse con el `explode` enriquecido como aporte propio | Aceptado; es además menos código |
| **T-10** | Posicionar el artefacto frente a *Lakeflow expectations* y DQX Studio | Aceptado |
| **T-13** | El informe dice que falta el tablero y el repositorio lo tiene | Se corrige **después** de T-02 y T-03, no antes. Ya se puede |
| **T-15** | Un `.sql` de gobierno con propietarios y permisos | Aceptado: el trabajo se titula «gobernanza» y la capa de autorización no existe |
| **T-17** | Pasar el DDI a `validar()` también en operación | Aceptado |
| **T-18** | Parametrizar el tablero por fuente | Hecho en la vista 5; falta revisar las demás |
| **T-20** | Explicar o cerrar el hueco de ADR-001 | Aceptado |
| **T-24** | Métricas en una sola pasada | Sugerencia; entra si sobra tiempo |
| **M-15 · M-16 · M-17 · M-18** | Sensibilidad del umbral, criterio de acierto contradictorio entre documento y anexo, figuras y capítulos pendientes, decisiones por fijar antes de medir | Aceptados |

## Disposición: lo discutido

**T-06, en parte.** El revisor concluyó que la verificación contra DQX 0.16 «nunca
se ejecutó». No es exacto: instalada la versión 0.16, la compilación del contrato
de ejemplo coincide **carácter por carácter** con el fixture guardado en la sesión
5. Lo que el revisor encontró —y en eso tenía toda la razón— es que nada en el
repositorio obligaba a esa versión, de modo que la afirmación era cierta pero no
verificable por un tercero. Corregido como pin y como prueba ejecutable.

**M-01, en parte.** Que un trabajo previo cubra dos de los tres pilares no anula la
contribución: la reduce y la obliga a reenunciarse. Lo que queda en pie —el
localizador documental obligatorio por regla, propagado hasta el *check* ejecutable
y hasta el registro de cuarentena— es comprobable y no aparece en lo que el revisor
cita. La ronda 2 lo escribe así, y no se presentará la compuerta de censo como
aporte propio sino como convergente.

Ninguna otra observación se rechaza.

## Qué entra en la ronda 2

En este orden, porque cada uno condiciona al siguiente:

1. **La enmienda del preregistro** (M-03, M-04, M-06, M-18): testigos reservados,
   aceptación mecánica de L4, predicciones que puedan fallar. Antes de medir nada.
2. **Las líneas base justas** (M-07): L3 con tipos y enumeraciones, y la línea
   humana.
3. **El estado del arte** (M-01, M-10 técnico, M-11): LeDQeR, Auto-Test, Lakeflow
   expectations, DQX Studio, Fellegi–Holt y Eurostat. Y la frase de contribución
   reescrita.
4. **Lo que el informe debe reportar y no reporta** (M-05, M-13, M-17): los
   controles A1–A4 por línea, las violaciones nativas de las 31 instancias, y las
   figuras del catálogo dentro del documento.
5. **El gobierno** (T-15) y el resto de lo aceptado.

La ronda 2 se somete cuando los cinco estén hechos.
