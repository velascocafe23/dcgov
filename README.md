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
  taxonomy.py       Taxonomía operativa de fallos semánticos.
  injection/        Motor de inyección y ledger de verdad-terreno.
  evaluation/       Métricas comunes a todas las líneas base.
experiments/
  demo/             Demo autocontenida.
  spike_dane/       Experimento sobre EEVV Nacimientos 2023.
docs/
  adr/              Registros de decisión arquitectónica.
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
| Taxonomía formal | borrador (Chat 2) |
| Arnés completo de inyección | 3 de 10 estrategias (Chat 3) |
| Líneas base comparativas | pendiente (Chat 4) |
| Especificación del contrato | pendiente (Chat 5) |
| Compilador contrato → checks | pendiente (Chat 6) |

## Licencia

Apache-2.0. Ver `LICENSE`.
