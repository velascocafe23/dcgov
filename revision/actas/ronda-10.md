# Acta de la ronda 10 · el panel de validez, segunda lectura

**Fecha:** 2026-10-08 · **Objeto:** el informe V1.6 (repositorio en `5039de0`), con
2.1 reescrito, dos familias nuevas en el estado del arte, las 297 fichas adjudicadas,
la precisión ajustada con intervalo, la réplica de la iteración 3 y el estudio de
adopción sobre tres fuentes · **Revisores:** los tres de la ronda 9, con las mismas
lentes (validez interna y de constructo; validez externa, de conclusión y
reproducibilidad; jurado calificador contra la rúbrica), con el encargo de verificar
qué se corrigió de su propia acta y calificar de nuevo. Cada uno leyó el informe
entero y comprobó lo que afirma en el repositorio; los tres corrieron el paquete de
recálculo (806 cifras de `sesion10` y 162 de `sesion10c`, coincidentes).

Los tres recomiendan **sustentar**. Ninguno recomienda la mención en este estado, y
los tres dicen lo mismo sobre qué falta. El jurado escribe que los cinco requisitos de
la tesis laureada ya se cumplen y que lo que falta es que el criterio de rigor llegue
a 4.

## Calificaciones

| Criterio | Ronda 9 (V1.5) | Interna | Externa | Jurado |
|---|---|---|---|---|
| Problema y pertinencia | 3 | 4 | | 4 |
| Estado del arte | 3 | 4 | | 4 |
| Rigor metodológico | 3 | 4 | | 3 |
| Artefacto | 4 | | | 4 |
| Evaluación | 3–4 | 4 | 4 | 4 |
| Reproducibilidad | 3 | | 4 | 4 |
| Comunicación | 4 | | 4 | 4 |
| **Global sobre 5** | | **3,9** | **3,9** | **4,1** |

Ningún criterio en 1 o 2: no hay bloqueo. Nota del panel: **4,0**.

> «Lo que me impide llegar a 4 es un solo hecho que la tesis misma convierte en
> grave: el capítulo 7 remite a una declaración de uso de IA que el documento
> construido no contiene, y es en esa declaración donde se dice que los dos
> adjudicadores "independientes" son modelos de lenguaje.» (interna)

> «De "ningún tercero puede verificar una cifra" a 968 cifras recompuestas desde un
> paquete público, verificadas con el código del repositorio y con el mío.» (externa)

> «No es un 3 de rigor por el diseño, que es ejemplar: es porque las tres cosas que lo
> frenan son de la misma especie que el trabajo denuncia.» (jurado)

## Lo que la ronda 9 pidió y los tres verificaron

Hecho: el resumen con la cifra preinscrita; el margen ya no leído como tendencia; una
sola cifra inmune a la circularidad; el censo sobre la muestra entera; el bloque de
control de 2.739 casos en el cuerpo; las enmiendas 4 y 5 declaradas como lo que
fueron; el paquete de recálculo en verde; las fichas adjudicadas; 2.1 reescrito; las
dos familias en el estado del arte (4.2.7 y 4.2.8). Parcial: B9 por atribución fuera
del «seis» en el cuerpo pero no en el resumen; la equivalencia entre ledgers corregida
en 7.1.3 pero no en el veredicto del Anexo A; una réplica de L4 y ninguna de L5. No
hecho y aceptado: la L5 con pasada de pares, el recenso de la iteración 2 por celda,
las tablas como imágenes, el título.

## Lo que los tres señalaron, y lo que se hizo en la misma sesión

1. **Quién adjudicó no estaba dicho en el documento.** 7.1.3 remitía a la declaración
   de uso de IA y la declaración no estaba en el informe construido: existía en
   `docs/tesis/declaracion-ia.md` y ningún guion la insertaba. Un jurado leía «dos
   adjudicadores independientes, kappa 0,671» y entendía dos personas. Es el modo de
   fallo que la tesis denuncia: una cita bien formada a algo ausente. **Corregido:**
   `texto.py` inserta la declaración después de los agradecimientos; 7.1.3, 7.2, la
   Figura 36, la Tabla 1, el resumen y el abstract dicen «dos adjudicadores
   automáticos, agentes de modelo de lenguaje y no personas, pendiente de una
   adjudicación humana externa»; 7.3 declara como amenaza que son de la misma familia
   que el proponente; y `segundo_adjudicador/ENCARGO.md` registra cómo se ejecutó y
   qué no se puede repetir de ello (el encargo literal del segundo no se conservó, y
   así se dice).
2. **Los 14 desacuerdos los resolvió el autor contra L5 sin la cota alternativa.**
   **Corregido:** 7.1.3 da la cifra con la lectura contraria, 0,603 (0,574 a 0,639),
   y que el intervalo de L4 no se toca.
3. **El 1,000 de L4 descansa en una ficha del único estrato donde cabe un falso
   positivo.** 817 de las 857 detecciones inválidas son atribución mecánica; de las 40
   sobre filas limpias se adjudicó una. **Corregido en el texto:** 7.1.3 lo dice así,
   con la cota sin juicio alguno (0,990). Adjudicar las 40 exige los microdatos y queda
   en el capítulo 9.
4. **El capítulo 8 decía «no es cuestión de grado ni de configuración» y el nuevo
   4.2.7 lo desmentía** para un descubridor de denial constraints, no medido.
   **Corregido:** el 8 y 7.3 se acotan a «los tres inductores de una sola columna
   medidos»; el 9 pone esa línea base, la L5 con pares y las réplicas de L5 en primer
   lugar.
5. **`make reproducir` salía en rojo** en `sensibilidad.py`, pidiendo una
   verdad-terreno que no se redistribuye cuando el paquete de recálculo ya llevaba su
   forma publicable. **Corregido:** el guion la usa cuando la huella del ledger
   completo coincide con la de la corrida; la medición bajo el criterio estricto se
   ejecutó sobre las dos corridas y no mueve la cobertura de ninguna línea (mueve la
   precisión cruda: L4 0,776 a 0,633 y 0,759 a 0,639; L5 0,501 a 0,473); 5.1.7 y la
   desviación (3) lo reportan; una prueba lo fija; `make reproducir` termina en verde.
6. **Menores, todos corregidos:** Tabla 1 («pendiente la adjudicación manual»); el
   veredicto del Anexo A («900 casos» y «L1 y L2 reprodujeron»); «Tres cosas» por seis
   desviaciones; REPRODUCIR.md con la tolerancia medida (±3 instancias) y sin listar
   como pendiente lo producido; las figuras de resultados rotuladas con la corrida que
   muestran y lo que da la corregida; resumen y 5.1.8 sin «sin réplicas»; «cinco de las
   diecinueve predicciones»; la introducción con el cuarto objetivo parcial; los dos
   restos del 2.1 viejo en 2.1.3; Airbnb «39 de las 54 columnas documentadas»; las
   50.101 filas explicadas en 5.1.2; el manifiesto firma ahora la adjudicación, la
   corrida corregida y las salidas de adopción.

## Lo que se acepta y queda para después de la sustentación

- **Adjudicación humana externa** de las 297 fichas y de las 40 detecciones de L4
  sobre filas limpias (los tres). Exige un lector ajeno al trabajo y los microdatos.
- **Segunda corrida de L5** con la misma entrada, para que su margen tenga la misma
  varianza estimada que L4 (interna, externa). Una llamada al modelo en la máquina con
  los microdatos; se declara como réplica, sin enmienda nueva.
- **L5 con la pasada de pares** (los tres) y **un descubridor de restricciones de
  negación como sexta línea** (interna, jurado). Ambas con enmienda propia.
- **Recensar el contrato de la iteración 2 con el umbral por celda** (interna).
- **Tablas reales en vez de imágenes** y **el título**, como en la ronda 9.

## Lo que se rechaza, con el motivo

- «Mover la crónica de las revisiones de 6.6 a un anexo» (jurado, J-07): se mantiene.
  Ese tramo explica por qué el documento tiene compuertas sobre su propio texto, que
  es una decisión de diseño del artefacto de evaluación y no solo del informe; la
  ronda 8 pidió que el documento mostrara lo que lo sostiene.

## Para la mención, según el panel

Con lo corregido en esta sesión, lo que separa el trabajo de la mención es lo que
exige la máquina con los microdatos y un lector externo: la adjudicación humana, la
segunda corrida de L5 y la L5 con pares. Los tres coinciden en el orden.
