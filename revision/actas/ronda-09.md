# Acta de la ronda 9 · panel de validez

**Fecha:** 2026-10-08 · **Objeto:** el informe V1.5 terminado, con las cinco líneas
medidas y las tres iteraciones de L4 y L5 · repositorio en `d0fd001` (antes de las
correcciones de esta acta) · **Revisores:** tres, con el encargo de **profesor de ciencia
de datos de una universidad puntera y sin vínculo con el trabajo**, cada uno con una
lente: validez interna y de constructo; validez externa, de conclusión y
reproducibilidad; jurado calificador contra la rúbrica.

Es la ronda que el plan de la V1.5 fijó como último paso antes del jurado. Los tres
recomiendan **sustentar, con correcciones**. Ninguno recomienda la mención en este
estado, y los tres dicen exactamente qué falta para ella.

## Calificaciones

| Criterio | Interna | Externa | Jurado |
|---|---|---|---|
| Problema y pertinencia | | | 3 |
| Estado del arte | | | 3 |
| Rigor metodológico | 4 | | 3 |
| Artefacto | | | 4 |
| Evaluación | 3 | | 4 |
| Reproducibilidad | | 3 | 3 |
| Comunicación | | 4 | 4 |

Ningún criterio en 1 o 2: no hay bloqueo.

> «El instrumento es de los mejores que he visto en una tesis de maestría. Pero hoy
> ningún tercero puede verificar una sola cifra del capítulo 7.» (externa)

> «El resultado negativo, cero de doce para los inductores sin documentación, es la
> pieza con más valor científico. El positivo descansa en una corrida por iteración,
> con un comparador confundido por la petición de relaciones que no recibe.» (interna)

## Lo que coincidieron en señalar

1. **El resumen titulaba con la iteración 3 sin decir que la medición preinscrita dio
   15 frente a 14.** Los tres lo nombraron. Corregido: el resumen y el abstract dicen
   «en la tercera de tres iteraciones declaradas», dan la cifra preinscrita y declaran
   que son cifras de una corrida por línea, sin intervalo, con la precisión como cota.
2. **«El margen creció de una instancia a siete» leía tres corridas no comparables
   como una tendencia.** Corregido en 7.1.3, 7.2, el capítulo 8 y el veredicto del
   preregistro: «se sostuvo en las tres corridas, con márgenes de una, dos y siete
   instancias que no son comparables entre sí, sin varianza estimada».
3. **La cifra inmune a la circularidad era una en 7.1.3 y dos en 7.3.** Corregido:
   una, B30; la categoría «pista del productor y predicado del autor» con que se
   describe B26 queda declarada como añadida tras la iteración 3.
4. **B9 por atribución entraba en el «seis» de cabecera mientras B8 por atribución se
   descontaba para P13.** Corregido: el resumen y las conclusiones dicen «seis, cinco
   con una regla sobre sus propias columnas y una por atribución».
5. **Una afirmación falsa contra el propio código:** 7.3 decía que el censo excluye
   los casos de control de su denominador; `notebooks/autoria.py` censa sobre la muestra
   entera. Corregido.
6. **El bloque de control del texto (seis familias, 900 casos) era el de la primera
   corrida; las tres iteraciones corrieron con el de ADR-008 (doce familias, cupo
   300).** Corregido en 5.1.5, 7.3 y la Figura 10; el preregistro lo registra como
   desviación (6). El total exacto de casos queda pendiente del conteo que produce
   `make reproduce-eevv` en la máquina con los microdatos.
7. **La equivalencia entre ledgers se apoyaba en L2, que no reprodujo** (3/31 con el
   ledger viejo frente a 4/31 con el nuevo; solo coincidió la configuración de 1.000
   tokens después descartada). Corregido: la evidencia es L1, determinista, y el plan
   de inyección versionado.
8. **«No es cuestión de grado ni de configuración»** sobrepasaba la evidencia: solo se
   midieron inductores que reciben datos o metadatos estructurales, y la literatura
   (Glock et al., 2026) alcanza en parte las relaciones con una descripción del dominio.
   Corregido en el capítulo 8.
9. **REPRODUCIR.md y el README del paquete de recálculo seguían diciendo que L4 y L5
   estaban sin medir y apuntando a la sesión 4.** Corregidos; REPRODUCIR declara además
   la tolerancia de ±1 instancia para L4 y L5 y que, en sentido estricto, esas líneas
   están documentadas y no son repetibles exactamente.
10. **Las enmiendas 4 y 5 se escribieron minutos después de leer la iteración anterior,
    la misma noche.** Los tres lo verificaron en git. El preregistro lo dice ahora en
    sus desviaciones: lo que el historial prueba es que precedieron a la corrida, no que
    fueran deliberación larga; y «tres revisiones independientes del acta» pasa a decir
    lo que fueron, tres agentes de revisión automatizados con encargos distintos.

## Amenazas que faltaban y ahora están en 7.3

La documentación es posterior al dato (manual V3.0 de 2026, DDI de 2025, cosecha de
2023); las catorce instancias de dominio declarado son una sola evidencia; la precisión
por celda penaliza a las reglas de varias columnas en espejo de la ventaja del criterio
relajado; el generador de DQX descarta en silencio reglas de L5 que no se cuentan; el
orden L4 antes que L5 en la iteración 3 es la quinta desviación del preregistro.

## Lo que se acepta y queda para después de la sustentación, y por qué

- **Una L5 con la pasada de pares**, para separar la petición de relaciones del
  proceso (interna, hallazgo 2; jurado, pregunta 2). Es una llamada al modelo y una
  corrida; está en trabajos futuros y el informe declara el confusor en 5.1.7, 6.4.2,
  7.3 y 8. No se corre hoy porque sería una cuarta iteración y la Enmienda 5 cerró la
  serie; si se corre, lleva su propia enmienda.
- **Recensar el contrato de la iteración 2 con el umbral por celda, sin llamar al
  modelo** (interna, hallazgo 3): dice cuánto de la recuperación de precisión fue el
  umbral y cuánto varianza del modelo. Cómputo barato; pendiente.
- **Réplicas de la iteración 3 con la misma entrada** (los tres): lo que convierte un
  punto en un rango. Pendiente, con enmienda.
- **El paquete de recálculo y la adjudicación de las fichas** (los tres): es lo que
  convierte «reproducible por el autor» en «verificable por el jurado». Pendiente, en
  la máquina con los microdatos.
- **Reescribir 2.1 alrededor del problema que el trabajo ataca** y **añadir al estado
  del arte el descubrimiento de denial constraints y dependencias funcionales y la
  validación dirigida por metadatos estadísticos** (jurado, hallazgos 1 y 2). Son dos
  reescrituras de capítulo que el autor y el director deben decidir; el capítulo 8 ya
  acota la afirmación «de principio» a los mecanismos medidos.
- **Tablas incrustadas como imágenes y la lista de tablas con una entrada** (jurado,
  hallazgo 8): el guion de construcción compone párrafos y no celdas; convertir seis
  figuras en tablas reales es trabajo del guion y queda para la versión de depósito.
- **El título** (jurado, hallazgo 5): promete observabilidad activa, gobernanza y
  Unity Catalog, que el cuerpo acota. Cambiarlo tiene trámite propio; el 7.2 declara
  cómo se lee cada cláusula.

## Lo que se rechaza, con el motivo

- «Mover las Figuras 38 y 39 a un anexo o retirarlas» (jurado, hallazgo 10): se
  mantienen. La paleta medida y las pruebas por módulo son parte del argumento de
  rigor del capítulo 7, y la ronda 8 pidió precisamente que el documento mostrara lo
  que sostiene al artefacto.

## Para la mención, según el panel

Con las correcciones de esta acta el trabajo queda en 4 en comunicación y evaluación y
en 3 en problema, estado del arte, rigor y reproducibilidad. Para la mención faltan,
en este orden: el paquete de recálculo con `make reproducir` en verde; réplicas de la
iteración 3 y una L5 con la pasada de pares; las fichas adjudicadas; la reescritura de
2.1 y el estado del arte con las dos familias ausentes.
