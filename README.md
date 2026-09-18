# dcgov

Contratos de datos con procedencia documental y validación en la frontera Bronze–Silver de arquitecturas Lakehouse sobre Databricks.

Artefacto de la tesis de Maestría en Ciencia de Datos de la Universidad Pontificia Bolivariana: *Diseño y evaluación de un framework de contratos de datos con observabilidad activa para la gobernanza shift-left de pipelines Bronze–Silver en Databricks*.
Autor: Sebastián Velasco Ardila · Director: John Fernando Vargas.

## Qué es y qué no es

Las librerías de calidad de datos resuelven la **ejecución** de las comprobaciones, y DQX compila contratos ODCS a verificaciones desde su versión 0.11. Ninguna resuelve de dónde salen las reglas que relacionan variables, ni cómo se verifica que sean ciertas antes de ejecutarlas.

dcgov no compite con DQX: lo usa como motor de compilación y de ejecución (ADR-003). Su aporte es otro:
- la **especificación con procedencia documental**, en la que cada regla cita la fuente que la sustenta;
- la **compuerta de censo**, que contrasta cada regla con los datos reales antes de aceptarla;
- el **instrumento** que mide la diferencia contra las alternativas, con verdad-terreno.

La idea que lo orienta cabe en una línea: **la documentación propone las reglas y los datos las refutan**.

## Cómo funciona

Los datos llegan tal cual a Bronze. Antes de pasar a Silver, cada carga se valida contra el contrato de su fuente, y hay dos caminos: las filas conformes siguen a Silver y las no conformes van a cuarentena, con la regla que incumplieron y su fuente documental. Las reglas las propone un modelo de lenguaje a partir de la documentación de la fuente, se contrastan con los datos y las decide el responsable de gobierno de datos.

![Contenedores del sistema](docs/arquitectura/arquitectura_dcgov.png)

Detalle en el capítulo 6 del informe, en [ADR-005](docs/adr/ADR-005-arquitectura-de-operacion.md) y en [`docs/arquitectura/`](docs/arquitectura/).

## Empezar

```bash
make install             # entorno reproducible
make test                # suite de pruebas
make demo                # el arnés de medición en 20 segundos, sin descargar datos
make validar-contratos   # valida los contratos contra ODCS v3.1.0 y el perfil de procedencia
```

`make demo` genera un corpus sintético, le inyecta un fallo estructural y uno semántico, y evalúa dos líneas base contra la misma verdad-terreno. El perfilador ve uno de los dos tipos; el contrato ve los dos. Es la tesis entera en miniatura.

## Avance por objetivo

| Objetivo específico | Estado | Evidencia |
|---|---|---|
| OE1 · Caracterizar el estado del arte | **completo** | Estado del arte con seis líneas de trabajo y la brecha (4.2), taxonomía (4.1.9), síntesis de fases 1–2 (7.1.1) |
| OE2 · Diseñar la arquitectura y el lenguaje de contratos | **completo** | Lenguaje ODCS con perfil de procedencia (ADR-004), arquitectura C4 y componentes (ADR-005), capítulo 6 |
| OE3 · Implementar el framework en Databricks | en curso | Lenguaje y validación de contratos, arnés, censo y runners de líneas base · faltan superficie de autoría, cuarentena, observabilidad, Unity Catalog y DAG de Airflow |
| OE4 · Evaluar con experimento controlado | avanzado | Diseño experimental (5.1), verdad-terreno, L1–L3 medidas · faltan L4, L5, USAFacts y preregistro |

Informe vigente: [`docs/tesis/Informe_Final_MCD_UPB_Velasco_V0_6.docx`](docs/tesis/).

## El lenguaje de contratos

Un contrato de dcgov es **ODCS v3.1.0 estándar más un perfil de procedencia**, sin campos inventados ni fork del estándar. Cada regla ejecutable declara, con campos que ODCS ya prevé:
- la cita textual de la fuente;
- las variables que la sustentan;
- el censo contra datos reales;
- la revisión humana;
- su autoría.

El validador rechaza toda regla aceptada con un censo que la devuelve a revisión.

Verificado con el JSON Schema oficial de ODCS, con `datacontract lint` y con el generador nativo de DQX 0.16. Especificación en [`docs/contratos/perfil-procedencia.md`](docs/contratos/perfil-procedencia.md); ejemplo en [`contratos/eevv_2023/`](contratos/eevv_2023/).

## Estructura

```
src/dcgov/
  seeds.py          Control central de aleatoriedad. Nada usa azar por fuera de aquí.
  taxonomy.py       Marco de la taxonomía: facetas, formas, instancias y cierre.
  taxonomies/       Registros por dominio. El primero es EEVV Nacimientos 2023.
  fuentes.py        Lectura del DDI y su presentación canónica para modelos de lenguaje.
  contrato/         Lenguaje de contratos: perfil de procedencia, validación, enriquecimiento.
  injection/        Motor de inyección (11 estrategias, oráculo), censo y ledger.
  evaluation/       Métricas comunes a todas las líneas base.
  lineas_base/      Líneas base L1–L5: extracción probada y ejecución en Databricks.
contratos/          Contratos ODCS por fuente.
experiments/
  demo/             Demo autocontenida.
  eevv_2023/        Preparación, reglas candidatas, plan de inyección y contrato de ejemplo.
notebooks/
  lineas_base.py    Ejecución de L1–L5 en Databricks (job del bundle).
docs/
  adr/              Registros de decisión arquitectónica (ADR-000 a ADR-005).
  arquitectura/     Diagramas C4 y ciclo de vida del contrato (.dot, .png, .svg).
  contratos/        Especificación del lenguaje de contratos.
  fuentes/          Documentación instrumental de las fuentes (DDI) e inventario de saturación.
  resultados/       Resultados versionados de cada corrida citada en el informe.
  tesis/            Informe, presentaciones y discurso de avance.
  reproducibilidad.md
  ROADMAP.md        Plan de trabajo, deuda abierta y hallazgos por sesión.
```

## Experimento en Databricks

```bash
make prepare-eevv       # verifica el .sav, censa instancias y selecciona trampas
make inject-eevv        # aplica el plan de inyección y firma el ledger
make subir-eevv         # sube corpus, ledger y nativas al volumen de Unity Catalog
make lineas-base        # despliega el bundle y ejecuta las líneas base en serverless
```

Requiere la CLI de Databricks autenticada. El catálogo por defecto es `az_dbk_sva` y el volumen, `az_dbk_sva.dcgov.eevv`.

| Línea | Origen de las reglas | Qué representa |
|---|---|---|
| L1 | Perfilador de DQX | Reglas inducidas de los datos |
| L2 | Generación asistida por IA de DQX, con estadísticas | Un LLM que ve los datos, no el documento |
| L3 | Contrato ODCS de solo esquema | Un contrato sin procedencia |
| L4 | Contrato de dcgov (LLM + DDI + citas + censo + revisión) | La propuesta |
| L5 | Mismo LLM y mismo DDI, sin el proceso de dcgov | Ablación de L4 |

## Resultados

Primera corrida limpia sobre EEVV Nacimientos 2023: 50.001 registros, 31 instancias evaluadas, ledger `09c89895`. Detalle en [`docs/resultados/sesion4/`](docs/resultados/sesion4/).

| Línea | Instancias cubiertas | Recall | Precisión | FP filas limpias | FP trampas |
|---|---|---|---|---|---|
| L1 | 11/31 | 35,5 % | 56,4 % | 0,92 % | 0 |
| L2 | 3/31 | 9,7 % | 100 % | 0 | 0 |
| L3 | 0/31 | 0 | — | 0 | 0 |

Ninguna de las tres cubre una relación entre campos. L4 y L5 están pendientes.

## Estado de los componentes

| Componente | Estado |
|---|---|
| Entorno reproducible y CI | listo · 287 pruebas, Python 3.9–3.12 |
| Ledger de verdad-terreno y métricas | listo · acierto por fila dentro de la instancia, FP por fila |
| Taxonomía formal | v1.1.0rc1 · 15 formas, 36 instancias, 32/36 con procedencia, 39/39 variables recorridas |
| Arnés de inyección | listo · 11 estrategias, oráculo de instancia, censo de nativas, bloque de trampas |
| Líneas base | L1–L3 medidas · L5 implementada, sin correr · L4 pendiente |
| Lenguaje de contratos | listo · ODCS v3.1.0 con perfil de procedencia 1.0 (ADR-004) |
| Compilación contrato → verificaciones | delegada al generador nativo de DQX (ADR-003), con enriquecimiento de procedencia |
| Arquitectura | diseñada · C4, cuarentena por fuente, Unity Catalog con linaje, Airflow (ADR-005) |
| Superficie de autoría | pendiente |
| Cuarentena y observabilidad | pendiente |
| Integración con Unity Catalog y DAG de Airflow | pendiente |
| Segundo caso de estudio (USAFacts) | pendiente |

## Reproducibilidad

Todo resultado que aparezca en el informe sale de un target del `Makefile`. Toda aleatoriedad deriva de `GLOBAL_SEED`. Todo ledger lleva checksum SHA-256 y falla al cargarse si fue alterado. Todo contrato cita la huella SHA-256 del documento fuente. El job `determinismo` de CI verifica en cada push que dos ejecuciones limpias producen la misma huella.

Detalles de obtención de datos en [`docs/reproducibilidad.md`](docs/reproducibilidad.md).

## Taxonomía

Los fallos se clasifican por **procedencia de la expectativa**, es decir, por el artefacto del que debe extraerse la regla para poder enunciarla:
- la distribución observada;
- la definición instrumental de la variable;
- un catálogo de autoridad externa;
- la confrontación de dos definiciones del mismo hecho.

De ahí se sigue una predicción falsable: un mecanismo que induce reglas de los datos observados solo alcanza el primer nivel, por principio y no por implementación.

La clasificación distingue dos niveles. Una **forma** es la relación que se vulnera, con criterio explícito de pertenencia, independiente de las columnas. Una **instancia** es la regla concreta y es la unidad que el ledger mide.

No se afirma cobertura del espacio de fallos posibles. Se afirma cierre sobre el plano procedencia × alcance, con las veinte celdas declaradas una a una, y saturación relativa a una fuente documental declarada. `verificar_registro` lo comprueba en CI.

## Licencia

Apache-2.0. Ver `LICENSE`.
