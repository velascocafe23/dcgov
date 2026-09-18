# dcgov

Capa de gobernanza de contratos de datos con observabilidad activa para pipelines Bronze–Silver en arquitecturas Lakehouse.

Artefacto de la tesis de Maestría en Ciencia de Datos, Universidad Pontificia Bolivariana.
Autor: Sebastián Velasco Ardila · Director: John Fernando Vargas.

## Qué es y qué no es

Las librerías de calidad de datos existentes resuelven la **ejecución** de las comprobaciones. Ninguna resuelve de dónde salen las expectativas, quién responde por ellas y cómo evolucionan sin romper a los consumidores. Este proyecto no compite con DQX ni con Great Expectations: los usa como motores de ejecución y aporta la capa que no existe, donde el contrato es un artefacto versionado con procedencia documental que se compila a comprobaciones ejecutables.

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
  injection/        Motor de inyección y ledger de verdad-terreno.
  evaluation/       Métricas comunes a todas las líneas base.
experiments/
  demo/             Demo autocontenida.
  eevv_2023/        Preparación y plan de inyección sobre EEVV Nacimientos 2023.
docs/
  adr/              Registros de decisión arquitectónica.
  fuentes/          Documentación instrumental de las fuentes (DDI, diccionarios).
  reproducibilidad.md
  ROADMAP.md        Plan de trabajo por entregable.
```

## Reproducibilidad

Todo resultado que aparezca en el documento sale de un target del `Makefile`. Toda aleatoriedad deriva de `GLOBAL_SEED`. Todo ledger lleva checksum SHA-256 y falla al cargarse si fue alterado. El job `determinismo` de CI verifica en cada push que dos ejecuciones limpias producen la misma huella.

Detalles de obtención de datos en [`docs/reproducibilidad.md`](docs/reproducibilidad.md).

## Estado

| Componente | Estado |
|---|---|
| Entorno reproducible y CI | listo |
| Ledger de verdad-terreno y métricas | listo |
| Taxonomía formal | v1.1.0rc1 · 15 formas, 36 instancias, 32/36 con procedencia, 39/39 variables recorridas |
| Arnés completo de inyección | 10 de 10 estrategias, oráculo de instancia, preparación EEVV · selectores de trampas pendientes |
| Líneas base comparativas | L1–L5 listas para Databricks (ADR-003) · ejecución pendiente |
| Especificación del contrato | pendiente (Chat 5) |
| Compilador contrato → checks | delegado al generador nativo de DQX (ADR-003) |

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
