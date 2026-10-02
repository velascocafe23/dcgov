# El comité de revisión

Dos revisores leen el trabajo antes de que lo lea el jurado, y cada uno lo lee
desde el sitio por el que más fácil se rompe:

| Revisor | Qué juzga | Brief |
|---|---|---|
| **Revisor técnico** | Que lo que el trabajo afirma sobre Databricks, Unity Catalog, DQX y el paso Bronze–Silver sea cierto y esté al día | [`databricks.md`](databricks.md) |
| **Revisor metodológico** | Que el diseño experimental sostenga la conclusión, y que el dominio de detección de anomalías esté bien situado | [`metodologia.md`](metodologia.md) |

Los dos puntúan contra la misma [rúbrica](rubrica.md) y entregan hallazgos con
severidad, ubicación y una corrección concreta. Las actas de cada ronda quedan
en [`../actas/`](../actas/).

## Por qué dos y no uno

Porque los dos modos de fallar son distintos y un solo lector no los ve a la
vez. Un trabajo puede ser impecable como ingeniería y no sostener su propia
conclusión; y puede tener un diseño experimental irreprochable y afirmar cosas
falsas sobre la plataforma en la que corre. La primera clase de error la
encuentra quien conoce la plataforma; la segunda, quien conoce el método.

## El ciclo

1. Cada revisor lee el informe, el repositorio y el catálogo de figuras, y
   entrega sus hallazgos con severidad.
2. Se consolidan en un acta: qué se acepta, qué se rechaza y por qué.
3. Se aplican las correcciones aceptadas, cada una con su evidencia.
4. Se vuelve a someter. Una ronda cierra cuando no queda ningún hallazgo
   **bloqueante** y los **mayores** están atendidos o argumentados.

## Reglas que el comité no puede saltarse

- **Un hallazgo sin ubicación no es un hallazgo.** Sección, archivo o figura.
- **Un hallazgo sin corrección concreta es una queja.** Debe decir qué poner.
- **Lo que el revisor no pueda verificar, lo dice.** Si una afirmación no se
  puede comprobar con lo que hay en el repositorio, eso *es* el hallazgo.
- **Rechazar un hallazgo es legítimo**, pero queda escrito en el acta con el
  motivo. Lo que no es legítimo es ignorarlo.
- **Ningún hallazgo se cierra cambiando el texto si el defecto está en el
  artefacto.** Si el código no hace lo que el informe dice, se arregla el
  código.

## Severidades

| Severidad | Qué significa | Qué obliga |
|---|---|---|
| **Bloqueante** | Una afirmación falsa, un resultado no reproducible o una conclusión que los datos no sostienen | Corregir antes de someter |
| **Mayor** | Un vacío que el jurado preguntará y el trabajo no responde | Corregir o argumentar por escrito |
| **Menor** | Precisión, redacción, consistencia de cifras o de figuras | Corregir si no cuesta |
| **Sugerencia** | Mejora que sube la nota pero no corrige nada | Opcional |
