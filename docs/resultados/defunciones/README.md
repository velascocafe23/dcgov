# Segundo caso de estudio · EEVV Defunciones no fetales 2023 · corrida única

Corrida del 14 de octubre de 2026, con el protocolo final del primer caso (iteración 3) y la Enmienda 1 del [preregistro del segundo caso](../../preregistro_defunciones.md) (tope de salida 32.000 tokens). Corpus: 50.002 registros estratificados por departamento, 43 instancias, 4.300 corrupciones, 2.386 casos de control en 12 familias; ledger `6c25167e…92fe5`. Catálogo DIVIPOLA presente, de modo que B1 entra al experimento.

## Qué hay aquí

| Fichero | Qué es |
|---|---|
| `comparativa.csv` | Las cinco líneas en una tabla (recompuesta de las corridas) |
| `por_instancia_L*.csv`, `detecciones_L*.csv`, `reglas_L*.yaml` | Por línea: cobertura por instancia, detecciones por registro y columna, reglas DQX |
| `corridas/<marca>/` | Cada corrida de Databricks con sus `notas.json` y `comparativa.csv`: `20261014T204719Z` L1, L2, L3 y L5 con tope 16.000; `20261014T211642Z` L5 con tope 32.000 (Enmienda 1; idéntica a la anterior: 42 reglas, la respuesta cabía en el tope viejo); `20261014T212752Z` L4 |
| `autoria/` | La superficie de autoría: entrada con su huella (`b4806a36…`, 99.121 caracteres, DDI F38 más el manual con 58 localizadores `D`), respuestas crudas de las dos llamadas, acta, cola de revisión y el contrato L4 (`contrato_l4.yaml`, 108 reglas) |
| `figuras/`, `aridad/` | Matriz de cobertura, figuras por faceta y aridad de las reglas, con `experiments/eevv_2023/analizar.py --registro dcgov.taxonomies.eevv_defunciones_2023` y `dcgov.evaluation.aridad` |

La primera autoría (job `702856060113984`) terminó con la respuesta cortada por el tope de 16.000 tokens y no produjo contrato; la Enmienda 1 lo declara y `autoria/` es la corrida repetida con 32.000.

## Las cinco líneas

| Línea | Recall | Precisión | FP filas limpias | FP control | Instancias | Entre campos (con regla entre campos) |
|---|---|---|---|---|---|---|
| L1 perfilador | 0,303 | 0,751 | 0,85 % | 3,77 % | 13/43 | 1/22 (0) |
| L2 DQX asistido | 0,140 | 0,207 | 2,44 % | 15,5 % | 6/43 | 2/22 (0) |
| L3 DDI estructural | 0,395 | 0,013 | **99,99 %** | **99,96 %** | 17/43 (degenerada) | 0/22 |
| **L4 dcgov** | **0,693** | **0,708** | **0,53 %** | **5,66 %** | **30/43** | **11/22 (8)** |
| L5 modelo sin proceso | 0,349 | 1,000 | 0 % | 0 % | 15/43 | 0/22 |

Cobertura: una instancia cuenta como cubierta cuando la línea detecta al menos la mitad de sus 100 registros corrompidos. Entre paréntesis, las instancias entre campos cubiertas por una regla que relaciona sus propias columnas (aridad): ocho de las once de L4 (B27, B28, B29, B31, B33, B35, B38, B39); las otras tres se acreditan por atribución a una regla vecina sobre otro par de columnas (B30 por `emb_fal`/`emb_sem`, B32 por `codocur`/`codmunoc`, B34 por `codpres`/`codptore`), que es el descuento que el primer caso aprendió a hacer con B9, y `aridad/aridad_por_instancia_L4.csv` lo deja escrito en `columnas_cubiertas`. La de L1 (B6) y las dos de L2 (B35, B36) se acreditan por atribución a una regla de una sola columna. `aridad_resumen.json` cuenta 31 instancias para L4 y no 30 porque incluye B7, donde L4 detecta 1 de 100 registros: la aridad juzga toda instancia con alguna detección y la cobertura exige la mitad. Las cifras de precisión son cotas inferiores y las de falsos positivos cotas superiores, como en el primer caso: las fichas no están adjudicadas.

## Lo que el segundo caso añade al primero

1. **Las secciones condicionales del certificado llegan al contrato, con un descuento.** De las once instancias de presencia condicional (B26 a B36), L4 cubre nueve por el criterio de acierto (B27 a B35); seis de ellas con una regla que relaciona sus propias columnas (B27, B28, B29, B31, B33, B35) y tres por atribución (B30, B32, B34). De las seis, cuatro citan el documento que declara la instancia (B27, declarada por el DDI, cita `V1954` y además `D30`; B28, B29 y B35, declaradas por el manual, citan `D35`, `D41` y `D8`) y dos, declaradas por el manual, citan solo el DDI (B31, B33). Q9 pedía seis con cita `D` o `V`: se cumple en el límite, y no se cumpliría si la cita tuviera que ser al documento que declara la instancia. Las dos que faltan (B26, B36) tienen regla en el contrato pero en la dirección contraria a la corrupción inyectada («si el sitio es 6, el texto debe estar» frente a «hay texto sin sitio 6»). L5, con los mismos documentos, escribió 42 reglas y ninguna entre campos.
2. **La forma nueva (F16) es alcanzable:** B38 y B39, el rango del último grado aprobado por nivel educativo, están cubiertas por L4 con reglas que citan `D17` y `D38`, una por nivel.
3. **Los metadatos estructurales fallan donde hay secciones condicionales.** L3 marca el 99,99 % de las filas limpias: el DDI de F38 declara cero registros inválidos y ninguna categoría en blanco para `t_ges`, `peso_nac` y `otrsitiode`, de modo que el contrato estructural las exige no nulas, y en la fuente vienen nulas en todo fallecido de un año o más (y en todo sitio distinto de «otro»). Lo que en nacimientos era una línea sana es aquí una línea degenerada, por la misma razón que hace al proceso necesario: la condición de presencia está en la prosa del manual, no en el metadato.
4. **El falso positivo que el censo no detiene lo puso el artefacto, no el documento.** L4 marca el 5,66 % del bloque de control, casi todo (4,8 puntos) por una sola regla, `dcgov_r017`, que exige que `codpres` esté en una lista de 39 códigos. El DDI declara 50 más el blanco. La presentación canónica del DDI que recibe el modelo (`ddi_como_texto`, `MAX_CATEGORIAS = 40` en `src/dcgov/fuentes.py`) corta las listas largas y escribió, en la línea 478 de `autoria/entrada_L4.txt`, «… y 11 categorías más no listadas»; el modelo copió los 39 que vio y enunció la regla como si la lista fuera completa. La regla pasó el censo con 114 violaciones en 50.002 filas (0,23 %, por debajo del umbral del 1 %) y marca a 109 de los 144 residentes en el extranjero (C10): 98 con código 862 (Venezuela), 9 con 840 (Estados Unidos), uno con 804 (Ucrania) y uno con 780 (Trinidad y Tobago), los cuatro códigos entre los once cortados y los cuatro presentes en el DDI. No es un límite del productor ni el corte de sesenta categorías del primer caso: la compuerta de citas verifica que el localizador exista y no que el dominio enumerado sea el del documento, y el censo no lo detiene porque los residentes en el extranjero son el 0,23 % de la fuente. Sin esa regla, el bloque de control queda en 0,88 %. La primera versión de este README atribuía el error al DDI («51 códigos», «la lista no es el catálogo ISO», 109 violaciones); la lectura de validez de la V1.11 lo corrigió el 15 de octubre de 2026.
5. **Las cuatro de régimen frente a administradora (B2 a B5) siguen sin cubrirse**, como sus homólogas del primer caso: ningún documento enuncia la exclusión y ninguna línea la escribió.

El veredicto de Q1 a Q12 está en el preregistro del segundo caso.
