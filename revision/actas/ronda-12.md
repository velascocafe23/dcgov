# Acta de la ronda 12 · el panel de validez, cuarta lectura: la V1.12

**Fecha:** 2026-10-15 · **Objeto:** el informe V1.12 (repositorio en `0065271`), que aplica las
seis correcciones de la ronda 11 · **Revisores:** los tres de las rondas 9 a 11, con las mismas
lentes (validez interna y de constructo; validez externa, de conclusión y reproducibilidad;
jurado calificador contra la rúbrica) · **Encargo:** verificar cada corrección contra el
repositorio y no contra el texto, buscar lo que la corrección haya roto, y calificar. Los
tres corrieron `make recalcular` (806), `make recalcular-defunciones` (1.106) y
`make verificar-reproduccion` (REPRODUCIDO); los tres recompusieron el 5,66 % del control
(135 de 2.386) y el 0,88 % sin `codpres` (21) desde el ledger publicable y las detecciones; los
tres comprobaron en git que ninguna cifra de la corrida cambió desde `5b539ee`.

Los tres recomiendan **sustentar**, sin condición sobre la nota. Dos de los tres dan la
mención de honor con la condición de que las correcciones de texto de abajo estén en la
versión depositada; el tercero la condiciona a una sola frase de 7.3.

## Calificaciones

| Criterio | Ronda 11 | Interna | Externa | Jurado |
|---|---|---|---|---|
| Problema y pertinencia | 4 | 4 | | 4 |
| Estado del arte | 4 | 4 | | 4 |
| Rigor metodológico | 4 | 4 | 4 | 4 |
| Artefacto | 4 | 4 | | 4 |
| Evaluación | 4 / 3 | 4 | 4 | 4 |
| Reproducibilidad | 4 | 4 | 5 | 5 |
| Comunicación | 3 | 4 | 4 | 4 |
| **Global sobre 5** | **4,0** | **4,0** | **4,3** | **4,4** |

Nota del panel: **4,2**. Sube lo que se verificó y nada más: la reproducibilidad del segundo
caso (en la ronda 11, «el único que un tercero no puede recalcular») y la comunicación (el
OE4 dice una sola cosa en los once sitios donde se nombra). Rigor y evaluación no cambian
porque no hubo medición nueva: la precisión del segundo caso sigue sin adjudicar.

> «Las dos causas de la baja están corregidas y verificadas; queda una frase falsa en 7.3.» (interna)

> «Hoy los dos casos se recalculan con una orden sin la fuente, y el manifiesto firma el segundo.» (externa)

> «El documento dice una cosa sobre su cuarto objetivo y el resumen sabe que el segundo caso existe.» (jurado)

## Las seis correcciones de la ronda 11, verificadas

1. `codpres`: `fuentes.py:98`, `entrada_L4.txt:478`, `cola_revision.csv` fila 18 (114, aceptada),
   `dcgov_r017` con 39 códigos, V1941 con 51 categorías y 862/840/804/780 entre las once
   cortadas. La explicación de 7.1.3, del README y de Q6 es exacta y acusa al artefacto sin
   exculparlo ni acusar al productor. El desglose por país (98/9/1/1) exige el `.sav`: no
   verificado por el panel.
2. Once → ocho: `aridad_por_instancia_L4.csv` y las citas de `contrato_l4.yaml` dan el mismo
   recuento que el informe (nueve por acierto, seis con regla propia, cuatro con cita al
   documento declarante). La doble lectura de Q9 es legítima y se reporta en las dos direcciones.
3. OE4: resumen, abstract, introducción, 5.1.2, 5.1.9, Figura 38 (SVG regenerado), 7.2,
   objetivo general, capítulo 8, Anexo A y Anexo C, con las mismas cifras.
4. Recálculo de defunciones: corrido por los tres; 78 ficheros de `docs/resultados/defunciones/`
   firmados; ledger exportado sin `original_value` ni `injected_value`; bloque de control y
   censo versionados.
5. Amenaza de la taxonomía en 7.3 y descuento 30 → 21 → 19 frente a 15: bien calculado
   (L5 no cubre ninguna de B26 a B39).
6. Menores: pie de la Figura 52, Anexo C sin «.py.py», README del repositorio.

## Lo que la corrección dejó, en orden de gravedad

1. **Una frase nueva de 7.3 es falsa en la letra** (los tres): «las tres líneas que no leen el
   manual no alcanzan ninguna de esas once en ninguna lectura». L2 cubre B35 y B36 por el
   criterio de acierto (`por_instancia_L2.csv`), y 7.1.3, Q1 y el capítulo 8 lo dicen. Debe decir
   «con una regla que relacione dos campos».
2. **El veredicto del segundo preregistro se corrigió en su sitio** (jurado): las filas Q3, Q6
   y Q9 bajo el rótulo «Veredicto · 2026-10-14» son texto del día 15. La corrección lo declara,
   pero un veredicto preinscrito debe ser de solo anexión: filas originales intactas y la
   corrección fechada debajo.
3. **B27 la declara el DDI y no el manual** (interna): «cuatro citan el párrafo del manual que
   declara la sección (B27 `D30`…)» atribuye mal; B27 cuenta en la lectura estricta porque su
   regla cita V1954, que es su fuente. El número no cambia; la justificación sí.
4. **21 frente a 22 relaciones entre campos** (externa): el preregistro cuenta 21 (B1 aparte,
   por su alcance referencial) y el cuerpo 22. Falta una frase que fije el criterio.
5. **Residuos de texto**: «El experimento mide el proceso sobre una fuente» en el estudio de
   adopción; «acta de la undécima lectura del panel» en el Anexo A (lenguaje interno); tres
   anexos que no existen («anexo correspondiente», «anexo de reproducibilidad», «anexo de
   adjudicación»; los anexos son A, B y C); la declaración de uso de IA dice «diez rondas» y
   «en las dos últimas un panel» cuando son doce y cuatro; la Tabla 1 y el apartado 2.2
   describen el OE4 y el recálculo solo con el primer caso; `codpres` no figura en 7.3.
6. **Anexo C**: «1 pruebas en 1 fichero», «collection skipped» en inglés, y la prueba de Airflow
   «omitida» sin decir que corre en un trabajo aparte de integración continua.

## Mención de honor

Interna: procede si se corrige la frase de 7.3. Externa: procede por su lente, con la
salvedad de que rigor y evaluación siguen en 4 (una corrida, sin adjudicación humana).
Jurado: procede con las correcciones de forma en la versión depositada. Los cinco
requisitos, por los tres: contribución en una frase, sí; lo negativo con la misma claridad,
sí (Q6 acusa ahora al artefacto y el capítulo 8 lo lleva con el mismo peso); artefacto usable,
sí; reproducibilidad completa, sí, verificada en los dos casos; honestidad en los límites,
sí, con el desliz de 7.3.

## Las preguntas que harían en la sustentación

1. La compuerta de citas verifica que el localizador exista y no que el dominio enumerado sea
   el del documento. ¿Qué compuerta añadiría para que `codpres` no pase, y cómo la probaría en
   el banco adversario? (los tres)
2. B31 y B33 están declaradas por el manual y sus reglas citan solo el DDI: ¿qué dice eso de la
   cifra estratificada por documento declarante que Q9 pretendía medir? (interna)
3. L2 cubre B35 y B36 anulando hora y minutos: ¿cuánto del «once frente a cero» depende de la
   estrategia de inyección (E11) y no de la relación entre campos? (interna, externa)
4. ¿Cuál es el criterio que hace a B1 relación entre campos en unas páginas y referencial en
   otras? (externa)
5. Con L3 degenerada y L2 al 15,5 % del control, ¿qué queda del 30 frente a 15 descontando las
   instancias de un solo campo? (jurado)
6. ¿Qué regla de solo anexión adoptaría para los veredictos, y por qué no la aplicó? (jurado)
