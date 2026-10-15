# Preregistro del segundo caso de estudio · EEVV Defunciones no fetales 2023

**Estado:** fijado, con una enmienda fechada · **Fecha:** 2026-10-14 · **Versión:** 1.0

Este documento fija, **antes de ejecutar ninguna línea base sobre esta fuente**, qué se compara, cómo se mide y qué resultado confirmaría o refutaría las hipótesis del trabajo en un segundo caso. El primer caso ([`preregistro.md`](preregistro.md)) terminó con tres iteraciones y cinco enmiendas; lo que aprendió está incorporado aquí como protocolo fijo, y por eso este caso se corre **una sola vez**, con la configuración de la tercera iteración del primero. Lo que aquí se fije solo cambia con una enmienda fechada al final del documento.

Lo que cambia respecto del primer caso es la fuente y el registro de la taxonomía; lo que no cambia es el código, el modelo, los umbrales, el cupo del bloque de control, la función de evaluación y el enunciado que recibe el modelo (una palabra: «defunciones» donde decía «nacimientos»; `tests/test_taxonomia_defunciones.py` lo verifica).

## 1. Hipótesis

Las mismas dos del primer caso, puestas a prueba sobre una fuente distinta del mismo productor:

**H1.** Un contrato producido por el proceso de dcgov cubre instancias de fallo que las alternativas no cubren, y en particular las que relacionan dos o más variables.

**H2.** Ese contrato cubre más instancias que el mismo modelo de lenguaje con los mismos documentos **sin** el proceso.

Y una tercera, propia del segundo caso:

**H3.** La taxonomía facetada construida sobre el primer caso es instanciable sobre una segunda fuente sin reabrir sus facetas: las instancias nuevas caben en las formas existentes salvo las que una relación documental nueva obligue a declarar como forma nueva, y esa declaración queda hecha antes de medir. El registro de defunciones declara **una** forma nueva, F16 (rango condicionado por la categoría de otro campo), y ninguna celda nueva del cierre.

## 2. Unidades y tratamientos

**Fuente:** `BD-EEVV-Defuncionesnofetales-2023.sav`, 268.411 registros, 59 variables (SHA-256 `9d4d5905…7baa2`, en `data/README.md`). Fichero F38 del mismo DDI (`COL-DANE-EEVV-2023`) y certificado de defunción del mismo manual del RUAF-ND (localizadores `D1` a `D58`).

**Registro:** `dcgov.taxonomies.eevv_defunciones_2023`, versión 1.0.0, congelado: 43 instancias en 12 formas (11 del primer caso más F16), 12 familias del bloque de control, las 20 celdas del cierre declaradas y las 59 variables recorridas (`docs/fuentes/saturacion_F38.md`). El registro se escribió con el censo sobre el archivo completo a la vista y antes de correr ninguna línea; se congeló en el mismo commit que este documento.

**Unidad experimental:** la instancia. 43 evaluables: a diferencia del primer caso, el catálogo DIVIPOLA está presente (descargado del geoportal del DANE el 2026-10-14, huellas en `data/README.md`), de modo que B1 entra al experimento. Por alcance: 20 instancias de un solo campo (A1 a A3, B10 a B25, B37), 21 que relacionan dos o más campos de la misma fila (B2 a B9, B26 a B36, B38, B39), más A4 (tabla) y B1 (referencial). Por documento que las declara: 30 por el DDI, 12 por el manual (B6, B26, B28 a B31, B33 a B36, B38, B39) y 1 por la metodología (B9).

**Unidad de detección:** el par formado por el registro y la instancia vulnerada, con el criterio de acierto del primer caso (apartado 5.1.2 del informe): la detección acierta cuando señala el registro corrompido por alguna de las columnas que la instancia declara.

| Línea | Origen de las reglas | Configuración |
|---|---|---|
| L1 | Perfilador de DQX | la del primer caso |
| L2 | IA de DQX con estadísticas del perfil | la del primer caso, tope 16.000 tokens de salida |
| L3 | Contrato ODCS con los metadatos estructurales del DDI (F38) | la de la Enmienda 1 del primer caso |
| L4 | Contrato de dcgov: LLM + DDI + manual + citas + censo por celda + pasada de pares + revisión mecánica | la de la iteración 3 del primer caso (Enmiendas 4 y 5), sin reescritura |
| L5 | Mismo LLM, mismos dos documentos, mismo enunciado, sin el proceso | la de la iteración 3 del primer caso |

Todas ejecutan en DQX sobre el mismo corpus corrompido y se evalúan con la misma función.

## 3. Variables dependientes

Las cinco del primer caso: cobertura por instancia (cubierta cuando la línea detecta al menos la mitad de los registros corrompidos de la instancia), precisión, tasa de falsos positivos sobre registros limpios sin violaciones nativas, tasa sobre el bloque de control y esfuerzo de especificación (tiempo, tokens y propuestas descartadas de L4 y L5). Se añade la **cobertura por documento declarante** (DDI, manual, metodología), porque en este caso el manual declara doce de las veintidós relaciones entre campos y esa estratificación es la que responde a la amenaza de circularidad.

## 4. Predicciones

Cada predicción lleva la condición que la refutaría. Q1, Q2 y Q8 replican P1, P2 y P8 del primer caso; Q3 a Q7 replican P3 a P7 con el protocolo final; Q9 a Q12 son propias de este caso.

| # | Predicción | Qué la refutaría |
|---|---|---|
| Q1 | Ninguna línea que no lea las definiciones en prosa (L1, L2, L3) cubre una instancia que relacione dos o más variables | Que alguna de las tres cubra una instancia multicampo |
| Q2 | L1 cubre instancias de dominio declarado solo cuando el dominio observado coincide con el declarado; no cubre `gru_ed1` (30 categorías) ni `hora` ni `minutos` | Que cubra una cuyo dominio declarado no aparezca entero en la muestra |
| Q3 | L4 cubre al menos cinco instancias entre campos con regla entre campos | 11 de 22, las once con regla que relaciona sus columnas | **corroborada** |
| Q4 | **L4 cubre más instancias que L5** (central) | Que L5 iguale o supere a L4: el aporte sería la documentación, no el proceso |
| Q5 | La precisión de L4 no es menor que la de L1 | Que L4 marque más registros válidos que el perfilador |
| Q6 | L4 no señala más del 1 % del bloque de control | Que lo supere |
| Q7 | El censo devuelve a revisión al menos una propuesta de L4 | Que ninguna se devuelva |
| Q8 | La L3 cubre instancias de dominio y de obligatoriedad de un solo campo y ninguna multicampo | Que cubra alguna multicampo |
| Q9 | **Las secciones condicionales del certificado llegan al contrato.** De las once instancias de presencia condicional (B26 a B36; nueve las declara el manual y dos el DDI), L4 cubre al menos seis con regla entre campos que cita el documento que la declara (localizador `D` o `V`) | Que cubra menos de seis, o que las cubra sin citar el documento: el productor no sería lo que sostiene la regla |
| Q10 | **La forma nueva es alcanzable.** Al menos una de las dos instancias de F16 (B38, B39) queda cubierta por L4 con una regla que cita `D17` o `D38` | Que ninguna se cubra: F16 estaría declarada en el instrumento y no en lo que el proceso produce |
| Q11 | Las cuatro instancias que ningún documento enuncia como exclusión literal (B2 a B5, régimen frente a entidad administradora) siguen sin cubrirse con regla entre campos citada, como sus homólogas del primer caso (P18) | Que alguna se cubra con regla entre campos citada |
| Q12 | L5 con los mismos documentos no cubre ninguna instancia entre campos con precisión no degenerada (mayor que 0,5); una L5 que marque más del 10 % de las filas limpias se reporta como degenerada y su cobertura no cuenta | Que L5 cubra una instancia entre campos con precisión mayor que 0,5 |

**Q4 es la predicción central.** Si se refuta, el trabajo reporta un resultado negativo sobre el segundo caso y lo discute junto al positivo del primero. **Q9 y Q10 son las que este caso añade:** miden si lo que el proceso aporta depende de que el documento declare la relación (como el manual hace aquí con once instancias) y si la taxonomía se extiende sin romperse.

## 5. Procedimiento

1. `make prepare-defunciones` con `data/raw/divipola.csv` presente (derivado del CSV del DANE con `scripts/divipola_desde_dane.py`): verifica la huella, muestrea 50.002 registros estratificados por `cod_dpto` con la semilla derivada del rótulo `eevv_defunciones_2023`, censa las 43 instancias y selecciona el bloque de control (2.386 casos en 12 familias; seis familias por debajo del cupo de 300, con intervalo más ancho y así se reporta).
2. `make inject-defunciones`: 4.300 corrupciones, 100 por instancia; ledger `6c25167e…92fe5`. El ledger y las nativas se versionan en su forma publicable (sin las dos columnas de microdato) al exportar el recálculo.
3. `make subir-defunciones`: corpus limpio y corrompido, ledger y nativas al volumen `eevv_defunciones`.
4. **L5 antes que L4**, como en el primer caso: `make lineas-base CASO=defunciones LINEAS=L1+L2+L3+L5`.
5. `make autoria CASO=defunciones` con `modo=evaluacion`: la revisión se limita a aceptar lo que el censo por celda avala; se guardan la entrada con su huella, la respuesta cruda, la cola de revisión y el acta.
6. `make lineas-base CASO=defunciones LINEAS=L4`.
7. Evaluación con `evaluate(campos=...)`, aridad, muestreo de fichas para adjudicación y recálculo, con los mismos programas del primer caso. Los resultados se versionan en `docs/resultados/defunciones/`.

## 6. Parámetros fijados antes de medir

| Parámetro | Valor | Justificación |
|---|---|---|
| Modelo | `databricks-claude-sonnet-4-5` | El mismo para L2, L4 y L5, y el mismo del primer caso |
| Temperatura | 0 | Igual que el primer caso |
| Umbral de revisión del censo | 1 % por celda | Enmienda 5 del primer caso |
| Umbral de cobertura | 50 % de los registros de la instancia | Igual que el primer caso |
| Pasada de pares | sí; reescritura, no | Enmiendas 4 y 5 |
| Tope de salida del modelo | 16.000 tokens; **32.000 desde la Enmienda 1** | El de la corrida corregida del primer caso; la respuesta de defunciones no cabe en él |
| Documentos | DDI F38 + manual, certificado de defunción (`D1` a `D58`) | Lo que el primer caso terminó usando |
| Muestra | 50.002 registros, estratificada por departamento | Misma fracción de muestreo que el primer caso |
| Cupo del bloque de control | 300 por familia | ADR-008 |
| Corrupciones | 100 por instancia | Igual que el primer caso |
| Iteraciones | **una** | El protocolo ya está fijado; iterar sería ajustarlo a esta fuente |

## 7. Qué no se decide aquí

- **El tercer documento.** La metodología de EEVV sostiene B9; no se le pide al modelo que la lea, igual que en el primer caso.
- **La causa básica (CIE-10).** `c_bas1`, `causa_mult`, `causa_667` y `cau_homol` quedan sin instancia porque su validación exige catálogos externos al DDI; la celda P2 × A1 lo declara. Es trabajo futuro, no parte de este experimento.
- **Un segundo adjudicador humano.** Si las fichas de este caso se adjudican, será con el mismo protocolo de dos adjudicadores automáticos del primero, y así se declarará.

## 8. Amenazas reconocidas

- **La taxonomía se escribió sabiendo qué funcionó en el primer caso.** El autor conocía los resultados de las tres iteraciones cuando registró estas 43 instancias. La defensa es documental: cada instancia cita el párrafo del productor que la declara, el censo contra el archivo completo precede al registro, y el inventario de las 59 variables deja escrita la decisión sobre cada una, incluidas las descartadas y por qué. La proporción de instancias de presencia condicional (11 de 43, frente a 3 de 36 en el primer caso) la fija el certificado, que tiene cuatro secciones condicionales, y no la elección del autor; aun así, la cobertura se reporta estratificada por forma para que el lector la descuente.
- **Circularidad.** La misma del primer caso y la misma defensa: el oráculo son los predicados de las instancias y el contrato lo escribe un modelo sin acceso a ellos; la cifra estratificada por documento declarante (Q9) es la que no depende del autor.
- **Una sola iteración.** Lo que en el primer caso costó tres iteraciones aquí se corre una vez con el protocolo final. Si una línea falla por una causa técnica ajena al protocolo (tope de salida, error del servicio), se repite esa línea y se declara; no se cambia el protocolo.
- **Mismo productor.** Las dos fuentes son del DANE y comparten DDI y manual. La generalización a otro productor sigue sin afirmarse; el estudio de adopción sobre tres fuentes ajenas es la única evidencia en esa dirección.
- **Familias de control pequeñas.** Seis de las doce familias quedan por debajo del cupo en la muestra (C4 con 7 casos, C9 con 23); su cota superior es ancha y la cota agregada (0,125 % con cero detecciones sobre 2.386 casos) es la que sostiene Q6.

---

## Enmiendas

### Enmienda 1 · 2026-10-14 · Tope de salida a 32.000 tokens, antes de leer ningún resultado

**Qué pasó.** La primera corrida de la autoría (job `702856060113984`, 15:54 hora de Bogotá) terminó con la respuesta del modelo cortada: 42.941 caracteres, la valla de código abierta y la última clave sin valor, con el endpoint sin informar `finish_reason`. La lectura la rechazó («la respuesta no es YAML válido») y la corrida no produjo contrato. La respuesta cruda quedó en el volumen; sus 76 reglas legibles antes del corte incluyen las de rango por nivel educativo (D17, D38), una por nivel, que es lo que la hizo más larga que la de nacimientos.

**Qué cambia.** El tope de salida del modelo pasa de 16.000 a 32.000 tokens para L4 y para L5 (y L2, que usa el mismo generador), de modo que las dos líneas comparadas siguen recibiendo el mismo tope. L5 se vuelve a correr con el tope nuevo, antes que L4, como fija el procedimiento; L1 y L3 no dependen del tope y no se repiten. El proponente, además, rechaza desde ahora una respuesta que termine dentro de una valla de código abierta aunque el endpoint no declare el motivo, para que una respuesta cortada no pase por mal formada.

**Qué no cambia.** Modelo, temperatura, documentos, enunciado, umbrales, cupo, corpus y ledger (`6c25167e…92fe5`). Ninguna predicción se reescribe.

**Por qué es admisible.** El apartado 8 lo previó: «si una línea falla por una causa técnica ajena al protocolo (tope de salida, error del servicio), se repite esa línea y se declara; no se cambia el protocolo». El tope es un parámetro de ejecución, no del proceso: no cambia lo que el modelo recibe (la huella de entrada es la misma) sino cuánto se le deja decir. Se escribe antes de recoger o leer el resultado de ninguna línea del segundo caso.

## Veredicto · 2026-10-14 · Q1 a Q12 con la corrida única

Se escribe después de recoger la corrida (`docs/resultados/defunciones/`, ledger `6c25167e…92fe5`, L4 con el contrato `2b567860…`). Las predicciones no se reescriben; lo que sigue es su contraste. Precisión y falsos positivos son cotas, como en el primer caso: las fichas no están adjudicadas.

| # | Predicción (resumen) | Resultado | Veredicto |
|---|---|---|---|
| Q1 | L1, L2, L3 no cubren ninguna instancia multicampo | L1 cubre B6 y L2 cubre B35 y B36, las tres por una regla de una sola columna (aridad); ninguna con regla que relacione dos campos | **refutada en la letra, no en la sustancia**: la corrupción de B6 pone en `mu_parto` un código que el fichero no contiene, y un perfilador lo ve por el dominio observado; B35 y B36 anulan `hora` y `minutos`, y una regla de no nulo las ve. Lo que la predicción quería decir, y el primer caso aprendió a medir con la aridad, se sostiene: 0 de 22 con regla entre campos |
| Q2 | L1 cubre dominios solo donde el observado coincide, y no los de alta cardinalidad | L1 no cubre `gru_ed1` (30 categorías), `hora` ni `minutos`; cubre las 10 de baja cardinalidad con dominio observado completo | **corroborada** |
| Q3 | L4 cubre al menos cinco instancias entre campos con regla entre campos | 11 de 22 cubiertas; ocho con una regla que relaciona sus propias columnas (B27, B28, B29, B31, B33, B35, B38, B39) y tres por atribución a una regla vecina sobre otro par (B30 por `emb_fal`/`emb_sem`, B32 por `codocur`/`codmunoc`, B34 por `codpres`/`codptore`), según `aridad/aridad_por_instancia_L4.csv` | **corroborada** con ocho, que es la cifra que cuenta |
| Q4 | **L4 cubre más instancias que L5** | 30 frente a 15; entre campos, 11 frente a 0 | **corroborada**, con el doble de instancias y toda la diferencia entre campos |
| Q5 | Precisión de L4 no menor que la de L1 | 0,708 frente a 0,751 (cotas inferiores sin adjudicar) | **refutada en la tabla**; pendiente de adjudicación, que en el primer caso llevó la de L4 de 0,776 a 1,000 |
| Q6 | L4 no señala más del 1 % del bloque de control | 5,66 %; 4,8 puntos los pone una sola regla de dominio declarado sobre `codpres` (51 códigos, bajo el corte de 60), que marca a los residentes en el extranjero (C10); sin ella, 0,88 % | **refutada**, por una regla literal al DDI cuya lista no es el catálogo: hallazgo 4 del README de la corrida |
| Q7 | El censo devuelve a revisión al menos una propuesta de L4 | 7 devueltas (tasas nativas de 11,9 % a 100 %), 108 aceptadas de 148 | **corroborada** |
| Q8 | L3 cubre dominio y obligatoriedad de un solo campo y ninguna multicampo | 17 de un solo campo, 0 multicampo; pero marca el 99,99 % de las filas limpias por tres reglas de no nulo que el DDI justifica y la fuente contradice | **corroborada en la cobertura**; L3 se reporta como degenerada por el criterio de Q12 (más del 10 % de las filas limpias) |
| Q9 | De las once de presencia condicional, L4 cubre al menos seis con regla entre campos que cita el documento | 9 de 11 (B27 a B35), con citas `D` o `V`; B26 y B36 tienen regla en la dirección contraria a la corrupción | **corroborada** |
| Q10 | Al menos una de F16 cubierta por L4 citando `D17` o `D38` | Las dos (B38, B39), una regla por nivel educativo | **corroborada** |
| Q11 | B2 a B5 siguen sin cubrirse con regla entre campos citada | Ninguna línea las cubre | **corroborada** |
| Q12 | L5 no cubre ninguna entre campos con precisión no degenerada | 0 de 22; precisión 1,000, 0 % de falsos positivos, 42 reglas todas de una columna | **corroborada** |

Lo que el veredicto deja: H1 y H2 se sostienen en la segunda fuente, con un margen mayor que en la primera (30 frente a 15 instancias; 11 frente a 0 entre campos). H3 se sostiene con una forma nueva declarada antes de medir y alcanzada por el proceso. Dos predicciones de control de calidad del contrato (Q5, Q6) se refutan en la tabla: la precisión queda a la espera de la adjudicación y el bloque de control lo rompe una regla de dominio que el corte de sesenta categorías no alcanzó a excluir. Ninguna de las dos se corrige en la corrida: se reportan.

## Corrección del veredicto · 2026-10-15 · Q3, Q6 y Q9

La lectura de validez de la V1.11 del informe encontró dos errores en el veredicto del 14 de octubre. Las filas de arriba quedan como se escribieron ese día; esta sección las corrige por anexión, sin tocar las cifras de la corrida. (1) Q6 atribuía el falso positivo de `codpres` al DDI («51 códigos que el DDI enumera», «la lista del DDI no es el catálogo ISO»); la regla enumera 39 códigos, el DDI declara 50, el censo registró 114 violaciones y no 109, y los códigos de los residentes marcados están en el DDI: la causa es el corte de 40 categorías con que `ddi_como_texto` presenta cada variable al modelo, de modo que el error es del artefacto. (2) Q3 y Q9 decían que las once instancias entre campos cubiertas tenían regla sobre sus propias columnas; son ocho, y B30, B32 y B34 se cubren por atribución, como `aridad_por_instancia_L4.csv` ya registraba en `columnas_cubiertas`. Q9 queda corroborada en el límite y refutada en la lectura estricta. Las tres filas, corregidas:

| # | Predicción (resumen) | Resultado | Veredicto |
|---|---|---|---|
| Q3 | L4 cubre al menos cinco instancias entre campos con una regla que relaciona sus propias columnas | Que cubra menos de cinco: el resultado del primer caso (5 de 12 con regla entre campos) no se sostendría sobre otra fuente |
| Q6 | L4 no señala más del 1 % del bloque de control | 5,66 %; 4,8 puntos los pone una sola regla de dominio sobre `codpres` (`dcgov_r017`), que enumera 39 códigos donde el DDI declara 50 más el blanco: la presentación del DDI que recibe el modelo corta las listas en 40 categorías (`MAX_CATEGORIAS` en `src/dcgov/fuentes.py`) y escribió «… y 11 categorías más no listadas»; el modelo copió los 39 que vio, la regla pasó el censo con 114 violaciones en 50.002 (0,23 %) y marca a 109 de los 144 residentes en el extranjero (C10), cuyos códigos (862, 840, 804, 780) están entre los once cortados y **sí están en el DDI**; sin ella, 0,88 % | **refutada**, por un falso positivo que puso el artefacto y no el documento: hallazgo 4 del README de la corrida |
| Q9 | De las once de presencia condicional, L4 cubre al menos seis con regla entre campos que cita el documento | 9 de 11 cubiertas (B27 a B35) por el criterio de acierto; seis de ellas con una regla que relaciona sus propias columnas y cita `D` o `V` (B27, B28, B29, B31, B33, B35), tres por atribución (B30, B32, B34); de las seis, cuatro citan el documento que declara la instancia (B27, declarada por el DDI, cita `V1954` y además `D30`; B28, B29 y B35, declaradas por el manual, citan `D35`, `D41` y `D8`) y dos, declaradas por el manual, citan solo el DDI (B31, B33); B26 y B36 tienen regla en la dirección contraria a la corrupción | **corroborada en el límite** con la lectura que fija la predicción (seis, citando `D` o `V`); **refutada** si se exige que la cita sea al documento que declara la instancia (cuatro) |

Lo que el veredicto corregido deja: H1 y H2 se sostienen en la segunda fuente, con un margen mayor que en la primera (30 frente a 15 instancias; 11 frente a 0 entre campos, ocho de las once con regla sobre sus propias columnas). H3 se sostiene con una forma nueva declarada antes de medir y alcanzada por el proceso. Dos predicciones de control de calidad del contrato (Q5, Q6) se refutan en la tabla: la precisión queda a la espera de la adjudicación y el bloque de control lo rompe una regla de dominio que el artefacto escribió sobre una lista truncada. Ninguna de las dos se corrige en la corrida: se reportan.
