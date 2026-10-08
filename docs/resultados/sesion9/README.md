# Sesión 9 · 8 de octubre de 2026 · segunda iteración (Enmienda 4)

Mismo ledger que la sesión 8 (`4ee089ab…565a`). Cambian solo L4 y L5, por la Enmienda 4:
encabezado de dialecto compartido, pasada de pares, autocrítica de descartes de forma,
vacuidad y duplicados en la compuerta. L1, L2 y L3 no dependen del encabezado y se toman
de la sesión 8 tal cual (sus ficheros se copian aquí para que los guiones lean una corrida).

| Carpeta | Corrida | Qué contiene |
|---|---|---|
| `L5/` | `20261008T030551Z` | L5 con el encabezado de dialecto |
| `autoria/` | job `autoria` 22:10 | acta con tres llamadas y sus huellas, respuestas crudas, dos contratos |
| `L4/` | `20261008T031552Z` | L4 con `contrato_l4.yaml` (56 reglas) |
| `L4_sin_reescritura/` | `20261008T031819Z` | L4 con el contrato sin la pasada de reescritura: **idéntico** |
| `aridad/` | local | aridad de las cinco líneas sobre esta corrida |

La raíz es la corrida plana con las cinco líneas; `notas.json` dice de dónde sale cada una.
La muestra de adjudicación de L4 se saca con `make adjudicar-muestrear CORRIDA=docs/resultados/sesion9 ADJUDICACION=docs/resultados/sesion9/adjudicacion` en la máquina que tiene el ledger.
