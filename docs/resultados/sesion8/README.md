# Sesión 8 · 7 y 8 de octubre de 2026

Corridas en Databricks sobre el ledger `4ee089ab…565a` (50.101 filas, 31 instancias, 6.150 anotaciones).

**La raíz es la corrida plana que se publica**: las cinco líneas juntas, cada una tomada de la tanda en que se midió en sus condiciones definitivas. `comparativa.csv` y `notas.json` de la raíz son los consolidados; `notas.json` dice de qué tanda sale cada línea. Los guiones (`make aridad`, `make adjudicar-muestrear`, `make recalcular`) leen la raíz.

| Carpeta | Corrida | Qué contiene |
|---|---|---|
| `L1L2L3_primera/` | `20261008T001048Z` | la primera tanda tal cual: L1, L3 (las publicadas) y una L2 con el tope de 1.000 tokens, superada |
| `L2L5/` | `20261008T011329Z` | L2 y L5 con el tope de 16.000 tokens; **la L2 publicada es ésta** |
| `autoria/` | job `autoria` 21:24 | acta, respuesta cruda, entrada y contrato L4 |
| `L4/` | `20261008T022828Z` | L4 con el contrato de `autoria/` |

Cada `notas.json` registra el modelo, la huella de la entrada, el tope de tokens y las reglas que el motor no pudo compilar (`inaplicables`).
