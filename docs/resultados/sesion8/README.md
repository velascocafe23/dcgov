# Sesión 8 · 7 y 8 de octubre de 2026

Corridas en Databricks sobre el ledger `4ee089ab…565a` (50.101 filas, 31 instancias, 6.150 anotaciones).

| Carpeta | Corrida | Qué contiene |
|---|---|---|
| `.` | `20261008T001048Z` | L1, L2 (tope de 1.000 tokens, superada) y L3 |
| `L2L5/` | `20261008T011329Z` | L2 y L5 con el tope de 16.000 tokens; **la L2 que se publica es ésta** |
| `autoria/` | job `autoria` 21:24 | acta, respuesta cruda, entrada y contrato L4 |
| `L4/` | `20261008T022828Z` | L4 con el contrato de `autoria/` |

`comparativa_consolidada.csv` junta las cinco líneas: L1 y L3 de la primera corrida, L2 y L5 de la segunda, L4 de la cuarta.
Cada `notas.json` registra el modelo, la huella de la entrada, el tope de tokens y las reglas que el motor no pudo compilar (`inaplicables`).
