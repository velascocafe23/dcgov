# ADR-002 · Estrategia de inyección frente a instancia de la taxonomía

- **Estado:** aceptada
- **Fecha:** 2026-09-18
- **Decisor:** Sebastián Velasco Ardila
- **Sustituye:** el puente `taxonomy.get()` introducido en la sesión 2

## Contexto

El arnés de inyección nació en la sesión 1 con una sola noción, el «tipo de error», que mezclaba dos cosas distintas. Una es el **mecanismo** con que se corrompe un dato: sustituir un valor por otro del mismo catálogo, fijar dos campos a una combinación, romper el orden entre dos cantidades. La otra es la **expectativa** que la corrupción viola: que las dos codificaciones de la gestación coincidan según sus puntos de corte, que los hijos nacidos vivos no superen los embarazos.

La taxonomía de la sesión 2 formalizó la segunda noción como `Instancia`, con procedencia documental. Durante esa sesión se detectó que el inyector validaba los identificadores de estrategia contra el registro de EEVV, lo que ataba un mecanismo agnóstico a un único dominio. Se cortó el acoplamiento con un validador de formato y se dejó un puente, `taxonomy.get()`, que resolvía identificadores contra un registro global por defecto. Ese puente contradice el diseño que protege: un arnés que corre sobre cualquier dataset no puede resolver nombres contra un dominio fijo.

## Decisión

**Dos capas con dos identificadores.** La estrategia (`E01`–`E10`) es un mecanismo sin dominio que vive en `dcgov.injection`. La instancia (`A1`–`B10`) es una expectativa con procedencia que vive en el registro del dominio, `dcgov.taxonomies`. El plan del experimento las une bloque a bloque: `{strategy: E06_…, instance: B3_…, column: t_ges_agru_cie}`. Ninguna capa importa a la otra.

**Registro explícito.** El motor recibe el registro como argumento. La configuración del experimento declara su ruta de módulo y la CLI lo importa. Se retiran `taxonomy.get()`, `all_ids()`, `registro_por_defecto()` y `fijar_registro_por_defecto()`; una prueba verifica que no reaparezcan.

**La instancia como oráculo de la verdad-terreno.** Cuando un bloque declara instancia, el motor la evalúa dos veces por fila. Antes de corromper exige que la fila original sea evaluable y conforme; después de corromper exige que la fila la viole. Una propuesta que no la viola se descarta y la estrategia propone otra, hasta un máximo de intentos. De ahí se siguen dos garantías que el diseño anterior no daba:

1. Ninguna violación presente en los datos oficiales entra al ledger como si hubiera sido inyectada. El spike encontró 27 contradicciones aritméticas nativas; sin esta precondición, la detección correcta de un fallo real se contaría como falso positivo.
2. Toda anotación es, por construcción, una violación de la expectativa que declara. El caso que lo motiva es B3: el desplazamiento aleatorio de `t_ges_agru_cie` produce a veces el par (3, 4), que es legítimo porque corresponde a la semana 37. Sin oráculo, ese par entraría al ledger como fallo.

**Ledger con dos columnas (esquema v2).** La columna única `error_type` se reemplaza por `strategy` e `instance`. La cobertura se mide contra instancias; la validez interna se argumenta con estrategias. Las trampas usan `instance` para el identificador del caso legítimo, de modo que la tasa de falsos positivos se puede desglosar por caso. Los ledgers v1 archivados se siguen leyendo y se verifican con su firma original antes de migrarlos en memoria.

**Anotaciones de fila completa.** Los duplicados inyectados y las trampas no tienen una celda culpable. Se anotan con la columna comodín `*` y se evalúan por fila: cuentan como acertados si la herramienta marca cualquier columna de esa fila.

## Consecuencia sobre la línea de reproducibilidad

El checksum del demo cambia de `b490e1f979d5cea5` a `2eb3c6a0914ab5f9`. Hay dos causas y ambas son deliberadas: el encabezado del CSV firmado cambia (`error_type` pasa a ser `strategy` e `instance`), y el motor selecciona filas por permutación perezosa en lugar de muestreo previo, lo que cambia qué filas se corrompen. Las métricas del demo no cambian: el perfilador cubre 1 de 2 tipos y el contrato 2 de 2, con precisión de 100 %.

Se consideró conservar el checksum antiguo manteniendo el nombre `error_type` para la columna de estrategias. Se descartó porque dejaba en el archivo que un evaluador abriría primero la misma confusión que este ADR resuelve.

## Alternativas consideradas

**Mapear estrategia a instancia dentro del código.** Cada estrategia declararía las instancias que puede violar. Se descarta porque reintroduce el acoplamiento con el dominio: una estrategia no puede saber qué expectativas existen en un dataset que todavía no se ha registrado.

**Estrategias específicas por instancia**, como las del inyector del spike. Garantizan la violación sin oráculo, pero cada instancia nueva exige código nuevo y el argumento de validez interna se debilita: ya no hay un mecanismo común cuya aplicación se controle, sino catorce funciones distintas.

**Inyectar sin precondición y restar después las violaciones nativas.** Es equivalente en el agregado, pero deja en el ledger filas con dos causas superpuestas, una nativa y otra inyectada, que no se pueden atribuir.

## Riesgo abierto: circularidad

El oráculo usa los mismos predicados que definen las instancias. Si el contrato que se evalúa en la sesión 5 se compilara a partir de esos mismos predicados, dcgov acertaría por construcción y la comparación con las líneas base no mediría nada. Este ADR no resuelve el riesgo; lo acota. El oráculo certifica la verdad-terreno, no al detector, y el detector evaluado debe ser un artefacto independiente. Cómo se garantiza esa independencia es una decisión de diseño experimental que se fija en el preregistro y se argumenta en la sección correspondiente del informe.

## Consecuencias

**Positivas.** El mismo motor corre sobre EEVV y sobre USAFacts sin cambios; el registro del segundo dominio se entrega como argumento. La verdad-terreno es válida por construcción. El ledger responde por separado qué se hizo y qué se violó.

**Negativas.** El oráculo exige que la instancia tenga predicado ejecutable, de modo que una expectativa que solo existe en prosa no puede inyectarse. Las instancias sin procedencia (`B4`, `B5`, `B7`, `B10`) quedan fuera del plan hasta fundamentarse.

**Adenda (misma fecha).** Ninguna de las diez estrategias de la sesión 1 anulaba un valor, de modo que la instancia de control `A1` era inalcanzable. Se añade `E11_anulacion_de_valor` por decisión del autor: un control que no puede ejecutarse no controla nada. Al implementarla se detectó que la CLI escribía el corpus con `astype(str)`, lo que convertía el nulo inyectado en el texto `"None"`; se corrigió para que el nulo siga siendo nulo en el archivo.
