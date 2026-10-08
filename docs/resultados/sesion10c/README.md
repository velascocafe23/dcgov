# Sesión 10c · 8 de octubre de 2026 · iteración 3, corrida corregida

La misma entrada que la iteración 3 (`docs/resultados/sesion10`: huella de la llamada
individual `307846b4…`, huella de pares `64b7aed6…`, DDI más manual del RUAF-ND), con el
único cambio del tope de salida del proponente: 16.000 tokens, igual que L5, en vez de
los 8.000 con que corrieron las iteraciones 2 y 3 y que cortaron la respuesta a media
propuesta. El proponente rechaza ahora una respuesta que el modelo no terminó.

| Carpeta | Corrida | Qué contiene |
|---|---|---|
| `autoria/` | job `autoria` 07:57 | acta con dos llamadas (72 y 29 propuestas), contrato de 62 reglas |
| `L4/` | `20261008T130944Z` | L4 con ese contrato |

Lo que salió, y cómo se lee junto a la corrida cortada:

| | cortada (`sesion10`) | corregida (`sesion10c`) |
|---|---|---|
| propuestas | 66 | 101 |
| aceptadas / devueltas / descartadas | 55 / 7 / 4 | 62 / 8 / 31 |
| instancias | 24/31 | 21/31 |
| entre campos | 6/12 (B3, B26, B30, B31, B32; B9 por atribución) | 4/12 (B3, B29, B30, B31) |
| recall | 0,763 | 0,694 |
| precisión | 0,776 | 0,759 |
| FP filas limpias / control | 0,04 % / 0,0 % | 0,07 % / 0,18 % |

Dos cosas que el acta deja claras. (1) Las 35 propuestas adicionales no eran reglas que
el tope escondía: 24 de las 31 descartadas son una sola familia (nivel educativo por
último curso aprobado, de la madre y del padre) con citas que no están en el documento,
y la compuerta de procedencia las rechazó todas. (2) Las dos respuestas coinciden solo
en sus primeros 68 caracteres: el modelo a temperatura cero no es determinista, y la
diferencia de instancias entre las dos corridas (pierde B26, B32 y B9, gana B29) es
varianza del modelo y no efecto del tope. Por eso el informe reporta la iteración 3
como rango de las dos corridas, 21 a 24 instancias y 4 a 6 entre campos, y ninguna de
las dos como la cifra.

L1, L2, L3 y L5 no cambian: son los de la sesión 10.
