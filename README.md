# dcgov

Capa de gobernanza de contratos de datos con observabilidad activa para pipelines Bronze–Silver en arquitecturas Lakehouse.

Artefacto de la tesis de Maestría en Ciencia de Datos, Universidad Pontificia Bolivariana.
Autor: Sebastián Velasco Ardila · Director: John Fernando Vargas.

## Qué es y qué no es

Las librerías de calidad de datos existentes resuelven la **ejecución** de las comprobaciones, y DQX ya compila contratos ODCS a verificaciones desde su versión 0.11. Lo que ninguna resuelve es de dónde salen las expectativas y cómo se verifica que sean ciertas antes de ejecutarlas. Este proyecto no compite con DQX: lo usa como motor de ejecución y de compilación (ADR-003) y aporta la **especificación con procedencia documental**, la compuerta de censo contra datos reales y el instrumento que mide la diferencia.

La afirmación anterior no es una opinión. Es una hipótesis que este repositorio mide, con verdad-terreno, sobre datos oficiales.

## Empezar

```bash
make install     # entorno reproducible
make test        # suite de pruebas
make demo        # el arnés de medición en 20 segundos, sin descargar datos
```

`make demo` genera un corpus sintético, le inyecta un fallo estructural y uno semántico, y evalúa dos líneas base contra la misma verdad-terreno. El perfilador ve uno de los dos tipos; el contrato ve los dos. Es la tesis entera en miniatura.

## Estructura

```
src/dcgov/
  seeds.py          Control central de aleatoriedad. Nada usa azar por fuera de aquí.
  taxonomy.py       Marco de la taxonomía: facetas, formas, instancias y cierre.
  taxonomies/       Registros por dominio. El primero es EEVV Nacimientos 2023.
  fuentes.py        Lectura del DDI y su presentación canónica para modelos de lenguaje.
  injection/        Motor de inyección (11 estrategias, oráculo), censo y ledger.
  evaluation/       Métricas comunes a todas las líneas base.
  lineas_base/      Líneas base L1–L5: extracción probada y ejecución en Databricks.
experiments/
  demo/             Demo autocontenida.
  eevv_2023/        Preparación, reglas candidatas y plan de inyección sobre EEVV 2023.
notebooks/
  lineas_base.py    Ejecución de L1–L5 en Databricks (job del bundle).
docs/
  adr/              Registros de decisión arquitectónica.
  fuentes/          Documentación instrumental de las fuentes (DDI, diccionarios).
  resultados/       Resultados versionados de cada corrida citada en el informe.
  tesis/            Informe (V0.3) y presentaciones de avance.
  reproducibilidad.md
  ROADMAP.md        Plan de trabajo, deuda abierta y hallazgos por sesión.
```

## Reproducibilidad

Todo resultado que aparezca en el documento sale de un target del `Makefile`. Toda aleatoriedad deriva de `GLOBAL_SEED`. Todo ledger lleva checksum SHA-256 y falla al cargarse si fue alterado. El job `determinismo` de CI verifica en cada push que dos ejecuciones limpias producen la misma huella.

Detalles de obtención de datos en [`docs/reproducibilidad.md`](docs/reproducibilidad.md).

## Experimento en Databricks

```bash
make prepare-eevv       # verifica el .sav, censa instancias y selecciona trampas
make inject-eevv        # aplica el plan de inyección y firma el ledger
make subir-eevv         # sube corpus, ledger y nativas al volumen de Unity Catalog
make lineas-base        # despliega el bundle y ejecuta L1–L5 en serverless
```

Requiere la CLI de Databricks autenticada. El catálogo por defecto es `az_dbk_sva` y el volumen `az_dbk_sva.dcgov.eevv`.

| Línea | Origen de las reglas | Qué representa |
|---|---|---|
| L1 | Perfilador de DQX | Reglas inducidas de los datos |
| L2 | Generación asistida por IA de DQX, con estadísticas | Un LLM que ve los datos, no el documento |
| L3 | Contrato ODCS de solo esquema | Un contrato sin procedencia |
| L4 | Contrato de dcgov (LLM + DDI + citas + censo + revisión) | La propuesta |
| L5 | Mismo LLM y mismo DDI, sin el proceso de dcgov | Ablación de L4 |

## Resultados

Primera corrida limpia sobre EEVV Nacimientos 2023 (50.001 registros, 31 instancias evaluadas, ledger `09c89895`). Detalle en [`docs/resultados/sesion4/`](docs/resultados/sesion4/).

| Línea | Instancias cubiertas | Recall | Precisión | FP filas limpias | FP trampas |
|---|---|---|---|---|---|
| L1 | 11/31 | 35,5 % | 56,4 % | 0,92 % | 0 |
| L2 | 3/31 | 9,7 % | 100 % | 0 | 0 |
| L3 | 0/31 | 0 | — | 0 | 0 |

Ninguna de las tres cubre una relación entre campos. L4 y L5 están pendientes.

## Avance por objetivo

| Objetivo específico | Estado | Evidencia |
|---|---|---|
| OE1 · Caracterizar el estado del arte | **completo** | Informe V0.5: estado del arte con seis líneas de trabajo y la brecha (4.2), taxonomía (4.1.9), síntesis de fases 1–2 (7.1.1) |
| OE2 · Diseñar la arquitectura y el lenguaje de contratos | **completo** | Lenguaje ODCS con perfil de procedencia (ADR-004), arquitectura C4 y componentes (ADR-005, `docs/arquitectura/`), capítulo 6 del informe V0.6 |
| OE3 · Implementar el framework en Databricks | inicial | Arnés, censo y runners de líneas base · faltan superficie de autoría, cuarentena y observabilidad |
| OE4 · Evaluar con experimento controlado | avanzado | Diseño experimental (5.1), verdad-terreno, L1–L3 medidas · faltan L4, L5, USAFacts y preregistro |

La brecha que orienta el trabajo: **la documentación propone las reglas y los datos las refutan**. Las herramientas actuales ejecutan y compilan reglas, pero ninguna deriva de la documentación de la fuente reglas que relacionen variables, con procedencia rastreable, ni las contrasta con los datos reales antes de aceptarlas.

## Estado

| Componente | Estado |
|---|---|
| Entorno reproducible y CI | listo · 271 pruebas, Python 3.9–3.12 |
| Ledger de verdad-terreno y métricas | listo · acierto por fila dentro de la instancia, FP por fila |
| Taxonomía formal | v1.1.0rc1 · 15 formas, 36 instancias, 32/36 con procedencia, 39/39 variables recorridas |
| Arnés de inyección | listo · 11 estrategias, oráculo de instancia, censo de nativas, bloque de trampas |
| Líneas base | L1–L3 medidas · L5 implementada, sin correr · L4 pendiente |
| Lenguaje de contratos | listo · ODCS v3.1.0 con perfil de procedencia 1.0 (ADR-004) |
| Superficie de autoría | pendiente (sesión 10) |
| Compilador contrato → checks | delegado al generador nativo de DQX (ADR-003) |
| Cuarentena y observabilidad | pendiente |
| Segundo caso de estudio (USAFacts) | pendiente |

## Taxonomía

Los fallos se clasifican por **procedencia de la expectativa**, esto es, por el
artefacto del que debe extraerse la regla para poder enunciarla: la distribución
observada, la definición instrumental de la variable, un catálogo de autoridad
externa, o la confrontación de dos definiciones del mismo hecho. De ahí se sigue
una predicción falsable: un mecanismo que induce reglas de los datos observados
solo alcanza el primer nivel, por principio y no por implementación.

La clasificación distingue dos niveles. Una **forma** es la relación que se
vulnera, con criterio explícito de pertenencia, independiente de las columnas.
Una **instancia** es la regla concreta y es la unidad que el ledger mide. Así, la
granularidad deja de ser un artefacto del orden en que el autor concibió las
reglas.

No se afirma cobertura del espacio de fallos posibles. Se afirma cierre sobre el
plano procedencia × alcance, con las veinte celdas declaradas una a una, y
saturación relativa a una fuente documental declarada. `verificar_registro` lo
comprueba en CI: una versión sin sufijo `rc` no pasa si alguna instancia carece
de procedencia.

## Licencia

Apache-2.0. Ver `LICENSE`.
