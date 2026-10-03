# Acta de la ronda 7

**Fecha:** 2026-10-02 · **Objeto:** las tres piezas que cierran el criterio de evaluación
· repositorio en `b4a2a0a`
**Revisores:** tres, los tres con el mismo encargo —**ingeniero de datos sénior**, uno
por entrega— y la instrucción de verificar ejecutando y no razonando.

Es la primera ronda que no revisa el documento sino el instrumento, y la primera en que
los tres veredictos son negativos. Conviene decirlo así y no suavizarlo: **las tres
piezas se entregaron con pruebas en verde y las tres tenían un bloqueante que las pruebas
no podían ver.**

## Veredictos

| Pieza | Veredicto | El bloqueante |
|---|---|---|
| **L3 y su verificación** | **No, tal como está** | La obligatoriedad no se extraía del documento: se constante-izaba, y marcaba el 79 % de las filas limpias |
| **Adjudicación manual** | **Sí, con condiciones** (siete) | El intervalo no cubre lo que dice cubrir: 95 % nominal, 60 % medido por simulación |
| **Bloque de control** | **No todavía** | La auditoría declara intacto un bloque que no pudo localizar |

## El hallazgo que vale por los otros

`contrato_desde_ddi` fijaba `required = (invalidos == 0)`. El DDI declara cero registros
inválidos en **treinta y ocho de las treinta y nueve** variables, porque el faltante no
se cuenta como inválido: viaja como una categoría cuyo código es la comilla, y siete
variables la traen. El contrato exigía no-nulo exactamente donde el documento admite la
celda vacía.

**1.863 detecciones falsas sobre 2.000 filas limpias.** La precisión de L3, su tasa de
falsos positivos y su tasa sobre el bloque de control habrían medido la convención de
blancos del DANE y nada más.

Y lo que ninguna de las dos partes había previsto, que es lo que lo convierte en
bloqueante y no en ruido: **la cobertura sube, no baja.** La función de evaluación
acredita una unidad de anotación de fila con cualquier columna detectada en esa fila, y
la copia duplicada hereda los blancos de su original. L3 habría salido **cubriendo A4**
—una instancia que relaciona dos filas— que es precisamente lo que ningún metadato
estructural puede alcanzar. El informe lo habría reportado como cobertura.

> «El instrumento refutó un contrato que el instrumento mismo construyó, y lo refutó
> contra el corpus limpio del propio proyecto.» — revisor de L3

Corregido: la opcionalidad se lee de la categoría de blanco, que es tan estructural como
el ancho o el rango. **114 → 94 reglas**, y ADR-003 y el preregistro citan ya esa cifra.

Al corregirlo apareció un quinto hecho de la plataforma: **`regex_match` marca el nulo
como fallo**, de modo que dominio y opcionalidad no caben en la misma columna. Manda la
opcionalidad, porque es la que el documento declara, y el dominio de esas siete columnas
queda fuera del alcance de L3. Eso es un hecho sobre lo que un contrato estructural
alcanza, no un defecto de este.

## Y la prueba que debía verlo era un espejo

El corpus de la verificación de extremo a extremo metía el carácter de blanco como si
fuera un código válido, de modo que corpus y contrato coincidían **por construcción**. La
prueba que destapó los tres defectos del día anterior era ciega al cuarto, y por la misma
mecánica que la hizo potente: compartía función con lo que verificaba.

> «Ahí no había cobertura, había un espejo.»

Corregido: el blanco va como nulo, que es como lo escribe el preprocesamiento.

## Lo que queda abierto

**De la adjudicación**, siete condiciones, de las que tres son de fondo:

- el estimador imputa el θ global a los estratos que no reciben casos, y la varianza de
  esa imputación es cero: con un 8,5 % de población sin representar, la cobertura medida
  por simulación cae al 60 %. La corrección —colapsar los estratos pequeños antes de
  repartir— cuesta un 13 % de ancho y devuelve la cobertura al 99,8 %;
- dos claves ausentes en un JSON desactivan las dos firmas, y borrar las filas incómodas
  da precisión 1,0000;
- el bloque de control, que es la calibración declarada del adjudicador, **lleva la
  respuesta escrita al lado de la pregunta** en tres columnas distintas. La propuesta del
  revisor —una pasada ciega antes de la informada— no toca el estimador y cuesta una
  columna.

**Del bloque de control**, dos bloqueantes y dos mayores:

- la auditoría opera sobre la intersección de las claves con el índice del corpus, de
  modo que una clave que no normaliza se cae de los tres caminos a la vez y el veredicto
  sale «intacto». Comprobado con un defecto hermano del original: **39 % del bloque
  corrompido, `sin_proteccion=0`, las pruebas en verde**;
- la mitigación que ADR-008 declara para los duplicados nativos no existe: el gemelo no
  sale del corpus, de modo que el caso de control **ya es un duplicado exacto** antes de
  que el inyector haga nada;
- el cupo de 300 es aritméticamente correcto y no sostiene lo que se quiere concluir: P6
  habla del bloque y no de la familia, y con 900 casos la cota agregada ya era 0,33 %. Si
  la afirmación por familia es la que importa, doce familias exigen n ≥ 546;
- **cuatro de las doce familias no pueden alcanzar el cupo**, y el propio DDI lo dice
  antes de tocar un dato: C12 tiene un techo de 37 registros en el archivo entero.

## La lección

Las rondas 2, 4, 5 y 6 encontraron defectos introducidos por las correcciones de la ronda
anterior. Esta encontró algo distinto y peor: **defectos que las pruebas de la propia
pieza no podían ver, porque la prueba y lo probado compartían el supuesto equivocado.**

Las tres piezas se entregaron con la suite en verde. El verde no era falso: era
irrelevante. Lo que lo destapó fue poner a alguien a mirar desde fuera con el encargo de
romperlo, y exigirle que cada hallazgo viniera con la orden que lo reproduce.
