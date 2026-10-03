# ADR-008 · Dimensionamiento y criterio de selección del bloque de control

- **Estado:** propuesta, pendiente de la enmienda 2 del preregistro
- **Fecha:** 2026-10-02
- **Decisor:** Sebastián Velasco Ardila
- **Implementación:** `src/dcgov/injection/control.py` · `seleccionar_trampas` en `src/dcgov/injection/preparacion.py` · `CASOS_LEGITIMOS` del registro de EEVV 2023 · `experiments/control/run_bloque_control.py`
- **Antecedentes:** [ADR-000](ADR-000-stack-y-reproducibilidad.md) (régimen de aleatoriedad y verdad-terreno firmada), [ADR-002](ADR-002-estrategia-e-instancia.md) (la tasa del bloque se desglosa por caso legítimo)

## Contexto

El bloque de control son registros reales, legítimos y raros que el inyector no toca. Existe para que la medición no premie a la herramienta que marca todo: toda detección sobre uno de ellos es un falso positivo por construcción. Sostiene la cuarta variable dependiente del preregistro —la tasa de detección sobre casos legítimos— y la predicción P6, que fija el umbral en el 1 %.

Hasta ahora el bloque tenía **6 familias y un cupo de 150 por familia**, 900 casos en total. El cupo de 150 venía del spike y se arrastró al experimento sin argumento estadístico; el propio `config.yaml` lo marcaba `[DECIDIR]`. El jurado académico pidió ampliarlo.

Hay además un hecho que obliga a rehacer el bloque y no solo a agrandarlo. Un defecto del inyector comparaba el identificador de fila como texto contra su versión numérica: las trampas llegan de un CSV (`"123"`) y el índice del corpus es numérico (`123`), de modo que la intersección era vacía y el bloque no estaba protegido. El resultado reportado fueron **40 de los 900 casos corrompidos**, que entraron en la tasa de falsos positivos medida sobre el bloque. La corrección existe; lo que faltaba era que el bloque recuperara tamaño y variedad, y que el modo de fallo no pudiera repetirse en silencio.

## Decisión

### 1. El cupo es de 300 por familia, y es uniforme

Con `n` casos de una familia y **cero** detecciones, la cota superior de la tasa verdadera al 95 % de confianza por una sola cola es `1 - 0.05^(1/n)`. El umbral que fija el preregistro es el 1 %. De ahí sale el número y no de una preferencia:

| Cupo | Cota superior al 95 % con 0 detecciones |
|---|---|
| 150 (anterior) | 1,98 % |
| 298 | 1,0002 % |
| **299** | **0,997 %** |
| **300 (decidido)** | **0,994 %** |

299 es el menor entero que deja la cota bajo el 1 %; 300 es ese número redondeado al alza. Con el cupo anterior de 150, una familia limpia **no podía sostener** la afirmación de P6 ni una sucia refutarla: su intervalo cubría el umbral por los dos lados. La cifra la calcula `cota_superior_sin_detecciones` y una prueba verifica que 300 es el mínimo, de modo que bajarlo rompe la suite en lugar de degradar la medición.

El cupo es **el mismo para todas las familias**. Es la parte de la decisión que más protege la defensa: si cada familia llevara el suyo, el peso relativo de cada una en la tasa agregada sería una decisión del autor tomada después de ver las poblaciones. Una familia con menos población que el cupo aporta la que tiene, y el conteo lo declara en `suficiente` con su cota propia; nunca se completa con filas de otra familia.

### 2. Doce familias, seis de ellas nuevas

El bloque pasa de 6 a 12 familias, lo que da un nominal de **3.600 casos** —hasta 300 por familia— frente a los 900 anteriores. La segunda razón de la ampliación, y la que el jurado pidió, es la variedad: ADR-002 estableció que la tasa se desglosa por familia, y con una sola familia por forma de fallo el desglose no distingue nada.

| Familia | Qué es | Procedencia documental (DDI F35) | Por qué es legítima | Por qué es rara | Se aproxima a |
|---|---|---|---|---|---|
| C7 | `t_ges` 3 con `t_ges_agru_cie` 4 | V1791 catgry 3; V1792 catgry 4 | Los cortes de las dos codificaciones difieren: la semana 37 cae en «De 28 a 37» y en «De 37 a 41». El par (3,4) es el único cruce admisible | Es una sola semana de las cuarenta y dos del rango | B3 (F11, P3) |
| C8 | Parto múltiple en primer embarazo | V1795 catgry 2-3; V1811; V1809 | Ningún hijo nacido vivo proviene de historia previa, y pueden ser menos que los nacidos del parto | Conjunción de parto múltiple y primer embarazo | B8 (F7), B14 |
| C9 | Apgar 1-3 al minuto y 8-10 al quinto | V1796 catgry 01-10; V1797 catgry 01-10 | Es la trayectoria que la reanimación busca, la contraria a la que B10 declara implausible | Exige depresión al nacer y recuperación completa | B10 (F10), B15, B16 |
| C10 | `seg_social` 5 sin `idclasadmi` | V1812 catgry 5; V1813 | Quien no está afiliada no tiene administradora que declarar: la celda vacía es la respuesta correcta, no un dato faltante | Minoría no asegurada | B2, B26, B27, B28 (F6) |
| C11 | `numconsul` 0 con gestación a término | V1793 catgry 00; V1791 catgry 4-5 | «Ninguna» es una categoría declarada, no un cero de relleno | Describe una barrera de acceso, no el curso ordinario | B5 (F8), B17 |
| C12 | `sexo` 3 | V1785 catgry 3 | Tercera categoría declarada de la variable | La menos frecuente de las tres, con diferencia | A2 (F2) |

Las seis familias anteriores (C1 a C6) se conservan y reciben el localizador documental que les faltaba, porque sin él que la combinación sea legítima es una conjetura del autor y no un hecho de la fuente.

C12 merece una nota aparte: su población la acota la fuente y **queda por debajo del cupo por construcción**. Se admite igual, porque es el único control de F2 y porque es exactamente el mecanismo que la nota de A2 describe —una categoría válida ausente de la ventana de referencia que el perfilador marca como inválida—. Su tasa se reporta con su intervalo, más ancho.

### 3. El criterio de selección es declarado y determinista

Cuatro reglas, ninguna a juicio del operador, documentadas en el docstring de `seleccionar_trampas`:

1. **Pertenencia.** El selector de la familia, que vive en el registro del dominio, reconoce la fila.
2. **Legitimidad respecto de todo el registro.** Se excluyen las filas con violaciones nativas de *cualquier* instancia, no solo de las que la familia nombra.
3. **Cupo uniforme**, con lo declarado en el punto 1.
4. **Exclusividad por orden de declaración.** Una fila ya elegida no vuelve a ofrecerse, de modo que la prioridad entre familias que se solapan la fija el orden del registro y no el azar.

El muestreo dentro de cada familia es una permutación de `dcgov.seeds` sembrada con `{etiqueta_de_corrida}:trampa:{familia}`: la misma semilla da exactamente el mismo bloque, en esta máquina y en otra, y dos familias no comparten estado de azar. No se usa `random.seed()` global ni `hash()` de Python (ADR-000).

### 4. La integridad del bloque se verifica y se reporta, no se supone

`dcgov.injection.control.auditar` comprueba la propiedad que define el bloque —**ningún registro del bloque de control recibe corrupción**— por los tres caminos por los que el motor puede alterar una fila, y sin nombrar ninguna causa:

1. el ledger anota una corrupción sobre la fila;
2. alguna celda de la fila cambia entre el corpus limpio y el corrupto;
3. una fila nueva de la corrida reproduce el contenido de la fila, con lo que el caso de control pasa a ser un duplicado exacto que nadie anotó.

El tercer camino es el que separa una auditoría de la propiedad de una prueba del defecto del día: la copia que `E09` agrega lleva su propio identificador, de modo que no deja rastro ni en la fila de control ni en su anotación.

`inject` ejecuta la auditoría y deja el veredicto en `ledger.metadata["bloque_control"]`, que viaja en el sidecar del ledger; `dcgov inject` lo imprime —casos, familias y cuántos quedaron sin protección— y **devuelve 1** si alguno quedó sin protección, porque un corpus con el bloque degradado no sirve para medir. `prepare.py` reporta población, seleccionadas, cupo, suficiencia y cota por familia.

## Verificación

- **La prueba de la propiedad.** `tests/test_bloque_control.py::test_ningun_registro_del_bloque_de_control_recibe_corrupcion` reconstruye el recorrido real —el bloque se escribe a CSV y se vuelve a leer, que es donde el identificador cambia de tipo— y comprueba la propiedad contra los datos. Sin la corrección del identificador falla con **135 de los 344 casos** de su bloque sin protección; con un segundo defecto distinto e inventado —un refactor que, al duplicar filas, selecciona sobre el índice entero y olvida la protección— falla por el tercer camino, el del duplicado, que no deja rastro ni en la fila ni en el ledger. Es la condición que se le pide: habría atrapado aquel defecto y atrapa el siguiente.
- **La corrida autocontenida.** `experiments/control/run_bloque_control.py` construye el corpus de `dcgov.corpus` con el esquema y las categorías del DDI versionado, selecciona el bloque con el registro real y el mismo criterio, le aplica el plan de `experiments/eevv_2023/config.yaml` y audita el resultado. Sobre 50.000 filas: 3.160 corrupciones anotadas, **3.372 casos de control en 12 familias, 0 sin protección**, once familias en el cupo y C3 por debajo con 72.
- **Lo que esas poblaciones no son.** Salen de un corpus que muestrea cada variable uniformemente sobre sus categorías declaradas, y por tanto **no estiman nada** sobre los nacimientos reales. La población real de cada familia la mide `experiments/eevv_2023/prepare.py` sobre el `.sav` y la reporta familia por familia. Que C3 quede corta aquí no dice nada de si quedará corta allá.

## Alternativas consideradas

**Mantener 150 y solo añadir familias.** Duplica el nominal a 1.800 casos y mejora la variedad, pero deja la cota por familia en 1,98 %: el desglose por familia que ADR-002 prometió seguiría sin poder sostener ni refutar el umbral del preregistro, que es para lo que existe el desglose.

**Un cupo por familia proporcional a su población.** Daría un bloque más grande con el mismo esfuerzo. Se descarta porque convierte el peso de cada familia en la tasa agregada en una decisión tomada después de ver los datos, que es justo lo que un preregistro existe para impedir.

**Dejar fuera las familias que no alcanzan el cupo** (C3 y C12). Produciría una tabla más limpia a cambio de perder el único control de F2 y el caso que la nota de A2 describe. Se descarta: una familia corta no invalida el bloque, cambia lo que su tasa puede sostener, y eso se reporta.

**Una sola prueba que pase trampas con `row_id` de texto.** Es la prueba que el defecto sugiere escribir y existía. Atrapa ese defecto y ninguno más. Se conserva como prueba de regresión, pero la que cierra el modo de fallo es la de la propiedad.

**Verificar la integridad solo en las pruebas.** Dejaría pasar una corrida real degradada, que es exactamente lo que ocurrió: el defecto no se manifestó como un error sino como una tasa de falsos positivos un poco más alta. De ahí que la auditoría corra dentro de `inject` y que la CLI falle.

## Consecuencias

**Positivas.** La afirmación de P6 se puede sostener o refutar familia por familia y no solo en agregado. El bloque de control deja de poder degradarse en silencio: la corrida lo audita, lo reporta y falla. El criterio de selección es repetible por un tercero con el registro y la semilla, y cada familia remite a un localizador del DDI.

**Negativas.** El bloque pasa de 900 a hasta 3.600 filas protegidas de 50.001, lo que reduce el universo disponible para inyectar; con 3.100 corrupciones el margen sigue siendo amplio, pero no es gratis. Cambiar el cupo cambia qué filas elige cada familia a partir de la segunda, porque la exclusividad del punto 4 depende de cuántas tomó la anterior: **el bloque de la sesión 4 no es un subconjunto del nuevo**, y hay que volver a preparar el corpus y volver a medir L1, L2 y L3 sobre él. Eso es materia de enmienda del preregistro, no de este ADR.

**Riesgo abierto.** El censo de duplicados nativos marca como violación la segunda fila de cada par y no la primera, de modo que la primera puede entrar al bloque de control. Si el inyector copiara su gemela, el caso de control pasaría a ser un duplicado exacto sin recibir corrupción. La auditoría lo detecta por el tercer camino y lo reporta; cerrarlo exige retirar los dos miembros del par del universo de trampas, lo que cambia conteos ya publicados y queda anotado como pendiente.
