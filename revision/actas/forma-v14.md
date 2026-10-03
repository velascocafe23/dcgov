# Revisión de forma · V1.4

**Fecha:** 2026-10-02 · **Versión:** informe V1.4 · parte del acabado formal que el
jurado listó en las rondas 4 y 6.

No es una ronda del comité. No hubo revisores: hubo mediciones. Se midió el
documento construido contra lo que el propio documento afirma, y de ahí salió todo
lo que sigue. Queda escrito porque tres de los defectos eran míos y recientes, y
porque dos de las comprobaciones nuevas son del mismo tipo que la compuerta del
artefacto.

## Lo que el autor encontró leyendo el PDF

> «La tabla de contenido dice 80 páginas y son 150 o más.»

Era peor que un número desactualizado. La tabla es un campo `TOC` de verdad y cada
entrada un campo `PAGEREF`; un campo guarda su último resultado para poder mostrarse
sin recalcular, y **nadie lo había recalculado nunca**. La plantilla llegó con los
números de un documento de ochenta páginas y el trabajo creció a ciento cuarenta y
ocho sin que una sola entrada cambiara.

Y la conversión a PDF no los recalcula: exporta lo guardado. De modo que pedirle al
documento que actualice sus campos —`updateFields`, que es lo que arregla Word— no
arregla el PDF, que es lo que lee el jurado.

**La construcción pasa a ser de dos vueltas.** La primera arma el documento y lo
convierte; la segunda escribe en cada campo la página en que ese apartado cae de
verdad en el PDF, medida buscando el número del apartado al principio de un renglón,
y vuelve a convertir. Al final una tercera comprobación recorre la tabla entrada por
entrada y falla si alguna no coincide. `construir.sh` no termina si hay una sola
discrepancia.

## Los tres defectos que la medición destapó

| | Defecto | Dónde estaba |
|---|---|---|
| **1** | **REFERENCIAS había dejado de ser un capítulo.** La ronda 4 insertó las nueve referencias nuevas sustituyendo el párrafo que empezaba por «REFERENCIAS», que era su encabezado: perdió su nivel de título y con él su número de capítulo y su marcador. El cuerpo numeraba «9 TRABAJOS FUTUROS, 10 ANEXOS» mientras la tabla seguía diciendo «10 REFERENCIAS, 11 ANEXOS», y la entrada de REFERENCIAS apuntaba a la página de los anexos | `ronda4.py`, desde la V1.0 |
| **2** | **El número de página se partía en dos renglones a partir de la 100.** El marco que lo contiene medía 5 y 11,2 puntos en la plantilla, que es lo que ocupa un número de dos cifras. El pie de la página 102 decía «10» encima de «2», y así cuarenta y nueve páginas | plantilla, visible solo al pasar de 99 |
| **3** | **La nota de la plantilla seguía impresa.** «Nota: Usted puede crear tablas de contenido automáticamente desde Office Word…», en los preliminares, debajo de la lista de figuras, desde la primera versión. Es lo que un jurado ve antes de leer una línea | plantilla, página vi |

## La orientación

El documento alternaba vertical y horizontal **cuarenta y ocho veces**: cada figura
abría su propia sección horizontal y la siguiente la cerraba. Leerlo obligaba a
girarlo cuarenta veces, y de paso cada sección nueva podía reiniciar la numeración.

La decisión del autor fue dejarlo **vertical de principio a fin**, con las figuras
rehechas para la página alta. No reducidas: rehechas. Encoger un lienzo de 1180
unidades a la caja de 14,5 cm habría dejado su tipografía en cuatro puntos
impresos, que no es una figura más pequeña sino una figura ilegible.

- **Las treinta y siete figuras del catálogo** pasan a un lienzo de 840 unidades, que
  es el ancho con el que su texto imprime exactamente al mismo tamaño que antes.
  Cuatro hubo que rehacerlas de disposición: la cobertura por faceta y el embudo
  llevaban el rótulo a la izquierda de la barra y se repartían el ancho con ella;
  ahora el rótulo va encima y la barra ocupa la línea entera. El perfil de líneas y
  la matriz de cobertura envuelven su subtítulo, que antes salía por el borde.
- **Los tres diagramas de arquitectura** se vuelven a disponer a lo alto. El de
  contexto pasa de plataforma-en-el-centro-con-actores-a-los-lados a lo que entra
  arriba y lo que sale abajo. El del ciclo de vida apila sus seis pasos y sube los
  tres retornos por la derecha, que es donde por fin se ven. El de contenedores
  convierte sus dos columnas externas —fuentes a la izquierda, consumidores a la
  derecha, un tercio del ancho entre las dos— en una fila arriba y una fila abajo, y
  el recorrido de la carga, que ya era de arriba abajo, se lee de corrido.

## Las tres comprobaciones nuevas

Son del mismo tipo que la compuerta que el artefacto aplica a las reglas, y existen
por la misma razón: lo que no se comprueba, se afirma.

| Comprobación | Qué cierra |
|---|---|
| **`make encaje`** | Que ninguna figura se salga de su lienzo ni baje de 5,5 puntos impresos, midiendo el ancho de cada rótulo **contra la fuente con que se dibuja** y no contándolo por caracteres. Un SVG dibuja felizmente fuera de su propio marco y el visor se limita a recortarlo: al estrechar el lienzo aparecieron **diecisiete rótulos cortados en siete figuras**, ninguno de los cuales fallaba nada |
| **`validar_docx.py`** | Que el documento armado sea XML bien formado, antes de convertirlo. Lo estrenó un corte mal puesto: el párrafo de la nota de plantilla vivía dentro de un cuadro de texto, de modo que el patrón de párrafo abarcaba desde el `<w:p>` que envuelve el cuadro hasta el `</w:p>` de dentro. El archivo salía armado, pesaba lo que debía y no abría; `soffice` decía «source file could not be loaded» y la construcción fallaba cien líneas más abajo, donde ya no se parecía a su causa |
| **La tercera vuelta de `construir.sh`** | Que la tabla de contenido coincida con el PDF, entrada por entrada |

## Dos defectos de reproducibilidad, de paso

- **`hash()` en el identificador de los dibujos.** El guion que inserta las figuras
  derivaba el identificador de cada dibujo con la función de dispersión del
  lenguaje, que está aleatorizada por proceso y que ADR-000 prohíbe en todo el
  proyecto exactamente por eso. Dos construcciones del mismo documento producían
  identificadores distintos, de modo que el `.docx` no era reproducible byte a byte
  y su huella no significaba nada. Ahora sale de BLAKE2b, como todo lo demás.
- **`row_id` fijado en el tablero.** La vista de remediación tenía escrita la clave
  del caso de estudio, que es el defecto que la propiedad `dcgovClaveFila` vino a
  cerrar y que la cabecera de ese mismo archivo advierte dos párrafos antes.

## Y una lección sobre el método, que es la que más vale

A mitad de este trabajo copié el guion de figuras desde el repositorio al directorio
de construcción, en el sentido equivocado. Se llevó por delante una tarde de
correcciones. **La construcción no falló**: salió un documento entero, correcto y
viejo, y lo descubrí tres pasos después por una numeración de páginas que no cuadraba.

`construir.sh` ejecuta ahora los guiones **desde el repositorio**, que es donde se
editan, y no copia nada. Es el mismo modo de fallo que el comité lleva seis rondas
nombrando —una pieza se afirma correcta y la comprobación que la cubriría no
existe— aplicado esta vez a la herramienta y no al artefacto.
