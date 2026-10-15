# Acta de la ronda 11 · el panel de validez, tercera lectura: la nota

**Fecha:** 2026-10-15 · **Objeto:** el informe V1.11 (repositorio en `5b539ee`), con la
declaración de uso de IA en el cuerpo, las capturas del artefacto, la verificación real de
Unity Catalog, el DAG de Airflow en integración continua y el segundo caso de estudio
(defunciones no fetales 2023) · **Revisores:** los tres de las rondas 9 y 10, con las mismas
lentes (validez interna y de constructo; validez externa, de conclusión y reproducibilidad;
jurado calificador contra la rúbrica) · **Encargo:** leer la V1.11 entera, verificar lo que
afirma contra el repositorio y calificar. No se pidió una lista de correcciones; las que
siguen son las que los tres dan como condición de su nota. Los tres corrieron la suite del
segundo caso, `make verificar-reproduccion` (REPRODUCIDO) y `make recalcular` (806 cifras);
los tres confirmaron en git que el preregistro del segundo caso (11:55) precede a toda
corrida (desde las 15:47) y que la Enmienda 1 (16:11) precede a la repetición de L5 (16:16).

Los tres recomiendan **sustentar, con correcciones de texto**. Ninguno recomienda la mención
en este estado; los tres dicen que con esas correcciones los siete criterios quedan en 4.

## Calificaciones

| Criterio | Ronda 10 | Interna | Externa | Jurado |
|---|---|---|---|---|
| Problema y pertinencia | 4 | 4 | | 4 |
| Estado del arte | 4 | 4 | | 4 |
| Rigor metodológico | 4 / 3 | 4 | 4 | 4 |
| Artefacto | 4 | | | 4 |
| Evaluación | 4 | 3 | 4 | 4 |
| Reproducibilidad | 4 | | 4 | 4 |
| Comunicación | 4 | | 3 | 3 |
| **Global sobre 5** | **4,0** | **3,8** | **4,0** | **4,2** |

Ningún criterio en 1 o 2: no hay bloqueo. Nota del panel: **4,0**, la misma de la ronda 10,
con la sustancia subiendo (el jurado lleva el rigor de 3 a 4 por el segundo preregistro y
las predicciones refutadas reportadas) y la superficie bajando (comunicación a 3 en dos
lentes, evaluación a 3 en una).

> «El falso positivo de `codpres` no lo puso el DANE: lo puso `MAX_CATEGORIAS = 40`, y el
> informe culpa al documento por lo que hizo el artefacto.» (interna)

> «El segundo caso es el resultado más fuerte del trabajo y, hoy, el único que un tercero
> no puede recalcular.» (externa)

> «El segundo caso es la mejor página de la tesis y el resumen no sabe que existe.» (jurado)

## Lo que los tres verificaron y coincide con el repositorio

La tabla de las cinco líneas del segundo caso (`comparativa.csv`); Q1 refutada en la letra por
reglas de una columna que la aridad identifica; L3 degenerada por tres `is_not_null` que el
DDI justifica y la fuente contradice; F16 alcanzada con reglas que citan `D17` y `D38`; B2 a
B5 sin cubrir; 5,66 % del control y 0,88 % sin la regla de `codpres`; las dos corridas de L5
idénticas con 16.000 y 32.000 tokens; Unity Catalog verificado; el DAG en CI.

## Lo que los tres señalaron, en orden de gravedad

1. **El hallazgo sobre `codpres` está mal explicado, y la explicación exculpa al
   artefacto** (interna; el jurado y la externa lo preguntan en la sustentación). El informe
   dice que la regla es «literal al documento», con «los 51 códigos que el DDI enumera», y que
   la lista del DDI «no es el catálogo ISO». Contra el repositorio: la regla enumera 39
   códigos; el DDI enumera 50 más el blanco; el censo registró 114 violaciones, no 109; y los
   residentes en el extranjero marcados tienen códigos que **sí están en el DDI** (862, 840,
   804, 780). La causa es `src/dcgov/fuentes.py:98`, `MAX_CATEGORIAS = 40`: la presentación
   canónica del DDI que recibe el modelo corta las listas largas y escribió «… y 11
   categorías más no listadas» (`entrada_L4.txt`, línea 478); el modelo copió los 39 que vio.
   No es un límite del productor ni del corte de sesenta categorías: el artefacto le entregó
   al proponente un documento truncado, y la compuerta de citas, que verifica que el
   localizador exista, no verifica que un dominio enumerado sea el del documento. Es un
   hallazgo más fuerte que el publicado y contrario a la lectura de 6.4.2.
2. **«Las once con una regla que relaciona sus propias columnas» son ocho** (interna).
   B30, B32 y B34 las cubren reglas vecinas sobre otros pares (`emb_fal`/`emb_sem`,
   `codocur`/`codmunoc`, `codpres`/`codptore`), que es la atribución que el primer caso
   aprendió a descontar con B9; `aridad_por_instancia_L4.csv` lo deja escrito en
   `columnas_cubiertas`. Q9 («nueve de once») pasa a seis con la lectura laxa y a cuatro con
   la estricta, y el informe no lo discute. Q3 y Q4 no se tocan.
3. **El documento dice tres cosas sobre su cuarto objetivo** (jurado, externa). 7.2 lo da
   cumplido; la Figura 38 y su pie dicen «parcial: un caso de los dos»; el párrafo del
   objetivo general dice «evaluación sobre un caso»; la introducción dice «sobre una fuente»
   y «cinco de las dieciocho» donde el resumen dice diecinueve; 5.1.9 dice «una sola fuente
   documental»; p. 108 «las cifras de este capítulo son verificables con una orden» ya no
   vale para el capítulo entero. **El resumen y el abstract no mencionan el segundo caso.**
   El capítulo 8 enuncia las conclusiones 1 y 2 solo con cifras de nacimientos; la
   diapositiva 27 de la sustentación sí concluye «en dos fuentes»: la defensa dice más que
   el documento.
4. **El segundo caso no se puede recalcular sin los microdatos** (externa, jurado). No hay
   paquete de recálculo para defunciones (`docs/resultados/recalculo/` solo trae nacimientos);
   el manifiesto no firma ninguna entrada del segundo caso; el bloque de control no está
   versionado; `recalculo.py:53` fija el registro de nacimientos. La externa exportó el
   paquete en su máquina y recompuso 1.106 cifras con `--registro`: el mecanismo funciona, la
   publicación falta. El preregistro §5.2 lo prometía.
5. **El diseño y las amenazas del segundo caso viven en el repositorio y no en el informe**
   (jurado, interna): el capítulo 5 no lo diseña, 7.3 no trae la amenaza de que la taxonomía
   se escribió conociendo el primer caso (§8 del preregistro), y el Anexo A no reproduce el
   segundo preregistro (su §7 sigue diciendo que USAFacts «tendrá su propio preregistro»).
   La interna añade: 11 de 43 instancias son de presencia condicional y L4 las alcanza
   porque el manual las enuncia; el informe debe descontarlas con la misma claridad con que
   descuenta las catorce de dominio en nacimientos (sin ellas el margen es 19 a 15).
6. **Menores:** el pie de la Figura 52 dice «diecinueve» donde hay trece; `aridad_resumen.json`
   cuenta 31 instancias para L4 por una detección en B7 (1 de 100); residuo del guion en el
   Anexo C («.py · 1 pruebas en 1 fichero: .py.py»); README del repositorio con un cuarto
   estado del OE4.

## Lo que la ronda 10 dejó para después de la sustentación

Sigue pendiente, y así consta en el informe: la adjudicación humana externa, la segunda
corrida de L5 en nacimientos (en defunciones L5 corrió dos veces con el mismo resultado), la
L5 con la pasada de pares, el recenso de la iteración 2 por celda y el descubridor de
restricciones de negación. Ninguno de los tres lo penaliza.

## Mención de honor

No en este estado. Los cinco requisitos, por los tres: (1) contribución en una frase: sí.
(2) Negativo con la misma claridad que el positivo: sí en el capítulo 7; no en Q6, cuya
causa publicada exculpa al artefacto, ni en el 8, que no lleva el segundo caso. (3) Artefacto
usable: sí. (4) Reproducibilidad completa: no para el segundo caso. (5) Honestidad en los
límites: sí en 7.3, 8 y 9; no en el resumen ni en la amenaza de la taxonomía del segundo caso.
Los tres coinciden en que las correcciones son de texto y de exportación, de una tarde, y
que con ellas los siete criterios quedan en 4.

## Las preguntas que harían en la sustentación

1. ¿Qué lista de países recibió el modelo para `codpres` y por qué? (interna)
2. ¿Cuántas de las once de presencia condicional tienen regla sobre sus propias columnas? (interna)
3. ¿Cuál es el estado del OE4: el de la Figura 38, el de 7.2 o el del objetivo general? (jurado)
4. ¿Por qué el paquete de recálculo cubre nacimientos y no defunciones? (externa)
5. ¿Qué parte del 30 frente a 15 lo fija la taxonomía, escrita conociendo el primer caso? (jurado, interna)
6. L3 degenera en defunciones: ¿evidencia a favor del proceso o defecto de L3? (externa)
7. ¿Cuál es el piso de la precisión de L4 en defunciones si un humano discrepa? (jurado)
