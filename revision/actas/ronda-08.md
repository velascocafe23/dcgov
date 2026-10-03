# Acta de la ronda 8

**Fecha:** 2026-10-03 · **Objeto:** el proyecto entero · repositorio en `484d7a3`
**Revisores:** seis, todos con el encargo de **profesor de ciencia de datos de una
universidad puntera y sin vínculo con el trabajo**. Tres para proponer mejoras —método
experimental, contribución, artefacto— y tres para calificar en cinco iteraciones —rigor,
valor práctico, defendibilidad—.

Es la primera ronda que mira el proyecto completo con gente de fuera, y la primera que
califica en vez de solo señalar. **Ninguno de los seis recomienda sustentar hoy.**

## Las tres calificaciones

| Eje | Nota | Recomendación |
|---|---|---|
| Rigor científico | — | la del evaluador, en su informe |
| Valor práctico | **3,2 / 5** | «Lo pilotaría sobre una sola fuente, con menos de cincuenta reglas, y con el censo conectado a Spark antes de escribir la primera regla» |
| Comunicación y defensa | **3,0 / 5** | «Aplazar hasta cerrar la higiene del documento y, antes que nada, hasta que el anexo A reproduzca de verdad las predicciones» |

> «No es un 3,0 de trabajo flojo. Debajo de este documento hay una tesis de 4,5. Lo que
> baja la nota no es el pensamiento: es que el documento no está terminado y lo muestra en
> cada capítulo. Un jurado no califica lo que el autor sabe; califica lo que entregó.»

## El hallazgo que vale por los otros

**El anexo A dice reproducir el preregistro íntegro y entrega sus dos piezas centrales
vacías.** El apartado 4 lleva una frase introductoria y salta a «P4 es la predicción
central»: **P1 a P5 no aparecen en ninguna parte del documento**. El apartado 6,
«Parámetros fijados antes de medir», es un encabezado sin una sola línea: ahí van el
modelo, la temperatura, los dos umbrales y las réplicas.

La causa es una línea de `docs/tesis/ronda3.py`:

```python
if not linea or linea.startswith("---") or linea.startswith("|"):
    continue
```

Toda tabla de markdown se caía en silencio. Y con ella, la declaración de uso de IA, que
remite al anexo A para la versión exacta de los modelos, quedaba apuntando a una página en
blanco.

> «El trabajo entero consiste en sostener que una afirmación sin su respaldo verificable
> no vale nada. La tesis se refuta a sí misma en su propio anexo.»

Corregido: las tablas se convierten a una frase por fila, con el encabezado delante de cada
valor. Y, porque la clase de fallo es la que importa y no el fallo, **el documento tiene
ahora su propia compuerta**: `docs/tesis/higiene.py` corre dentro de `construir.sh` y la
construcción no termina si el texto lleva `[Completar]`, `[PENDIENTE]`, un párrafo entero
entre corchetes, vocabulario de la bitácora —«sesión 13»— o un apartado sin contenido.
Sobre la V1.4 entregada encuentra **once defectos y ningún falso positivo**.

Lo que esa compuerta **no** encuentra, y hay que decirlo: los tres párrafos que se dicen
dos veces a sí mismos, el conteo que anuncia seis elementos y enumera cinco, las dos voces
del documento. Eso lo encuentra una persona leyendo en voz alta.

## Lo corregido en la misma sesión

De los tres revisores de artefacto, antes de los evaluadores:

- **El verificador bendecía una cifra inventada.** Un `L4` con recall 0,99 y 30 de 31
  instancias añadido a mano a `comparativa.csv` salía `REPRODUCIDO`. Recorría las líneas
  *declaradas* y no las *presentes*. Y `CIFRAS` estaba escrita a mano, con `detecciones` e
  `instancias_totales` fuera: `11/31` podía volverse `11/99` sin una queja.
- **La evidencia no estaba protegida.** Vaciar `detecciones_L1.csv`, `por_instancia_L1.csv`
  y `reglas_L1.yaml` dejaba la verificación en verde. Se comprobaba el resumen y no lo que
  el resumen resume.
- **El censo solo aceptaba XML de DDI.** La vía de adopción se rompía en su tercer paso:
  `adoptar.py` aceptaba un manual en Markdown y `dcgov censar` no, de modo que la compuerta
  que el proyecto declara como su aporte solo se podía ejercer sobre microdatos del DANE.
- **Adoptar rompía reproducir.** El armazón iba a `contratos/`, que es lo que
  `make reproducir` valida, y el armazón no valida a propósito.
- Y tres cifras: 94 reglas de L3 y no 114, `REPRODUCIR.md` ya no anuncia cinco líneas de
  las que solo tres están medidas, y el manifiesto no se escribe desde un árbol sucio.

## Lo que queda abierto, por gravedad

**Del método (M).** El contraste L4/L5 no es limpio: el prompt de L4 pide expresamente
reglas que relacionen dos o más variables, que es justo lo que P3 y P4 miden. El censo que
selecciona las reglas de L4 corre sobre el mismo corpus en que después se evalúa. Cada
instancia multicampo se inyecta con **una sola tupla prohibida**, de modo que cubrirla mide
coincidencia y no generalidad. El informe anuncia tres réplicas, bootstrap y pruebas
pareadas que no existen; para P4 la prueba correcta no necesita réplicas, es McNemar
exacto sobre 31 resultados pareados. De ocho predicciones, dos ya estaban confirmadas al
escribirse y solo dos son refutables.

**De la contribución (C).** El delta frente a DQX 0.16 son dos piezas, no seis: la
compuerta de censo y la verificación de citas; lo demás es configuración de plataforma. El
censo es una compuerta de un solo lado: refuta la regla demasiado estricta y **no detecta
ninguna regla vacía**, que es el modo de fallo dominante de un modelo al que se le piden
reglas. La verificación de citas comprueba presencia, no soporte. El parámetro `modo` de
la revisión es inerte: en la configuración evaluada el cuarto paso del recorrido es la
función identidad sobre el tercero. Y falta L6: entre L3 —metadatos, sin leer— y L4/L5
—modelo que lee— no hay ninguna línea que lea la prosa **sin** un modelo, de modo que el
experimento no separa «leer el documento ayuda» de «el modelo ayuda».

**Del artefacto (I).** El recenso hace **un job de Spark por regla**, medido a 117 ms/regla
sin datos: 400 reglas sobre mil millones de filas es inviable. `remediar` no lo invoca
nada, interpola `quien` y `nota` sin escapar y no lotea el `IN`. El DAG detecta la carga y
**no se la pasa al cuaderno**. La alerta de tasa solo imprime. `publicar()` lleva cuatro
valores de EEVV incrustados, de modo que el contrato de una fuente propia no valida. El
censo corre en DuckDB y el motor en Spark: `regexp_matches` y `list_contains` atraviesan la
compuerta y tumbarían la carga en producción.

**Del documento (D).** La hipótesis retirada sigue enunciada en presente en 4.1.7. Cuatro
páginas de aparato matemático —KS, Wasserstein, Chi², PSI— que el apartado 6.5 declara
fuera de alcance. La única tabla del documento describe los objetivos del anteproyecto. Y
el marco conceptual 4.1 cierra once apartados consecutivos con el mismo gancho y el estado
del arte cinco con el mismo molde «El aporte… Su límite…», con el conector rotando entre
`sin embargo`, `no obstante` y `empero`.

## La lección

La ronda 7 encontró defectos que las pruebas de la propia pieza no podían ver. Esta
encontró algo distinto: **defectos que ninguna compuerta del proyecto estaba mirando,
porque el proyecto no se había puesto una compuerta ahí.** El artefacto exige a cada regla
que cite su fuente y sobreviva al censo; el documento que lo defiende se entregó con un
`[PENDIENTE]` donde va la contribución y un anexo que promete lo que no reproduce.

> «No aplicar esa clase de compuerta a su propio texto es la última inconsistencia entre lo
> que el artefacto exige de las reglas y lo que el documento se exige a sí mismo.»
