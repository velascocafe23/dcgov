# La campaña de medición, paso a paso

Lo que falta para que el trabajo mida lo que su título promete. `REPRODUCIR.md`
dice cómo un tercero reproduce lo ya publicado; esto dice qué queda por producir,
en el orden en que hay que hacerlo y con la razón de ese orden.

**El orden no es negociable y la razón es de validez.** Medir L4 antes de tener un
oráculo independiente deja un resultado que hay que defender contra la declaración
de circularidad del propio informe: como el contrato de dcgov se redacta del mismo
documento del que salió la taxonomía, una cobertura alta admite la lectura de que
coincide con el catálogo por construcción. Primero el oráculo, después la
remedición que la Enmienda 1 ya obliga, y L4 al final.

Cada paso dice qué correr, qué tiene que salir, y qué hacer si sale otra cosa.

---

## Bloque A · El oráculo independiente

No necesita microdatos ni Databricks. Son dos ficheros y una verificación.

### A1 · Descargar los dos documentos

```
docs/fuentes/MINSALUD-RUAF-ND.pdf
    https://www.minsalud.gov.co/sites/rid/Lists/BibliotecaDigital/RIDE/VS/ED/GCFI/manual-usuario-ruafnd.pdf

docs/fuentes/DANE-EEVV-Metodologia.pdf
    https://bibliotecadoctecnica.dane.gov.co/static/documentos/DCD/EEVV/EEVV_Metodolog%C3%ADa.pdf
```

Esos nombres exactos: los espera la entrada del inventario en
[`docs/fuentes/README.md`](fuentes/README.md). Anote la fecha de descarga, que va
en el campo `fecha_consulta` de cada `Fuente`.

**Qué tiene que salir.** Nada todavía. Pero al correr las pruebas, una de ellas
falla a propósito:

```bash
make test
```

> `MINSALUD-RUAF-ND.pdf ya esta versionado: verifique las citas y retire el
> estado de «pendiente» del documento de contraste.`

Ese fallo es el recordatorio de A2, no un defecto. No lo silencie: desaparece
cuando A2 esté hecho.

### A2 · Verificar las citas contra el fichero

El contraste de
[`docs/fuentes/oraculo_independiente.md`](fuentes/oraculo_independiente.md) está
transcrito de la fuente en línea y **no cotejado**: el contenedor donde se redactó
no alcanza `minsalud.gov.co` ni la biblioteca técnica del DANE. Hay que cotejarlo.

Son nueve citas y están todas en las secciones 1 a 4 de ese documento. Para cada
una, compruebe que el texto aparece **literalmente** en el PDF y que el número de
variable es el que dice.

Las dos que más importan, porque de ellas cuelga lo demás:

| Cita | Dónde | De qué cuelga |
|---|---|---|
| «Debe ser mayor o igual 1 y menor a 20» | RUAF-ND, var. 29 | la predicción P9 entera |
| «El validador permite hacer cruces de valores lógicos relacionando variables como peso, talla del recién nacido, con tiempo de gestación, que tienen unos rangos válidos» | Metodología, §2.3.8.1 | la fuente de `B4` y la instancia talla × gestación |

**Los localizadores de página se omitieron a propósito** y hay que ponerlos ahora:
dos lecturas del mismo PDF devolvieron páginas distintas para `numconsul` y para
`peso_nac`. El número de variable, impreso en el documento, es el localizador
estable; la página es secundaria y se anota al verificar.

**Si una cita no aparece literalmente.** No la ajuste para que encaje. Retírela del
contraste y anote en la sección 5 qué se buscó y qué se encontró en su lugar. Una
cita que no está en el documento es el defecto que este proyecto ya publicó dos
veces, y la compuerta de procedencia existe por eso.

### A3 · Quitar el estado de «pendiente»

Con las citas verificadas: en `oraculo_independiente.md`, reescriba la sección 5
—que hoy declara que los documentos no están— y retire de la cabecera la frase
«está pendiente de verificación carácter por carácter». En
`docs/fuentes/README.md`, mueva la entrada de «Pendientes de versionar» al
inventario normal, con la fecha de consulta.

Luego:

```bash
make test        # la prueba del recordatorio ya no debe fallar
make manifiesto  # los dos PDF son entradas nuevas del manifiesto
```

---

## Bloque B · Los microdatos y la predicción P9

Desde aquí hace falta el corpus. Un solo paso no es una orden.

### B1 · Obtener el corpus

Catálogo 843 del Archivo Nacional de Datos del DANE, archivo
`BD-EEVV-Nacimientos-2023` (ZIP, 32,66 MB, requiere registro con correo).
Descomprimir en `data/raw/`. El fichero que el arnés usa es el `.sav`.

```bash
sha256sum data/raw/BD-EEVV-Nacimientos-2023.sav
```

Tiene que dar exactamente:

```
e6db2a924c88d5b5a01f94714cabb0089eb9ac8e7aa7339e50ab5c154ff9da39
```

**Si no coincide, pare.** El productor republicó el archivo sin cambiar de nombre.
Eso es un hallazgo sobre la fuente y no sobre este código: anote la suma que
obtuvo y la fecha de descarga, y dígamelo antes de seguir. Todo lo que viene
después mediría otra cosa, y las cifras publicadas dejarían de ser comparables.

### B2 · Decidir P9

```bash
make p9
```

Esto es lo primero que se corre sobre los datos, y a propósito: es una predicción
preinscrita y la respuesta no debe conocerse mientras se toca otra cosa.

**Qué tiene que salir.** Una de dos, y las dos son resultados:

- **P9 CONFIRMADA** — el fichero trae paridades de 20 o más, que el sistema de
  captura declara inadmisibles. El conflicto entre los dos documentos del productor
  alcanza al dato. Si además aparecen en la muestra, hay instancia nueva que
  registrar en B4, con fuente en el RUAF-ND var. 29 y **no** en el DDI.
- **P9 REFUTADA** — el fichero no trae ninguna. La lista de categorías del DDI es
  declarada y no observada: más ancha que el dato. No hay instancia que registrar.

En los dos casos, anote el resultado y la fecha en `docs/preregistro.md`, bajo la
Enmienda 3. Una predicción cuyo resultado no se escribe es una predicción que no
se hizo.

### B3 · Preparar e inyectar

```bash
make reproduce-eevv
```

Verifica la huella, censa cada instancia, selecciona el bloque de control e
inyecta según el plan. **Qué tiene que salir:** el censo con sus evaluables y sus
violaciones nativas por instancia, y el conteo del bloque de control por familia.

**Guarde esa salida.** El censo es insumo del capítulo de diseño experimental, y
si alguna instancia sale con cero evaluables hay que decidir qué se hace con ella
antes de medir, no después.

### B4 · Registrar las fuentes y las instancias nuevas

Ahora, y no antes: el censo es la compuerta.

```bash
make candidatas-eevv
```

Lo que hay que registrar, por el camino normal —propuesta, censo, revisión—:

| Qué | Fuente | Estado |
|---|---|---|
| Fuente de `B4_peso_vs_gestacion` | Metodología §2.3.8.1 | el cruce ya está declarado; `B4` deja de estar sin fuente |
| Instancia talla × gestación | Metodología §2.3.8.1 | nueva; el inventario de saturación la había descartado por heredar la falta de fuente de `B4` |
| Dominio de `n_emb` en `B8` | RUAF-ND var. 31 | `B8` cita hoy `V1811`, que no declara dominio alguno |
| Instancia de dominio sobre `edad_padre` | RUAF-ND var. 34 | nueva; estaba descartada por falta de fuente, no de expectativa |
| Segunda fuente de `B30` | RUAF-ND var. 30 | corroboración; procedencia doble |
| Instancia sobre `n_hijosv` ≥ 20 | RUAF-ND var. 29 | **solo si P9 salió confirmada y aparece en la muestra** |

Y la estratificación que la Enmienda 3 preinscribe: cada instancia marcada según
**de quién** es el documento que la funda. Las de la tabla de arriba quedan en el
estrato de *procedencia del productor*; las demás, en el del autor.

**Lo que no hay que registrar.** `B5` (controles × gestación), `B7` (paridad ×
edad) y `B10` (caída del APGAR) siguen sin fuente del cruce. El RUAF-ND declara
sus dominios por separado y ninguna relación entre ellos. Estirar una cita de
dominio para que parezca una cita de relación es exactamente el defecto que la
compuerta de procedencia impide, y el episodio B8 ya costó la lección de que una
cita no hace cierta una regla.

### B5 · Publicar el paquete de recálculo

```bash
make exportar-recalculo
make manifiesto
```

Este paso es el que convierte su corrida en una corrida que **otros** pueden
recalcular. Está hecho para `sesion10` y `sesion10c` desde el 8 de octubre de 2026;
se corre una vez por corrida, en la máquina que tiene los microdatos.

---

## Bloque C · La remedición en Databricks

Hace falta un espacio de trabajo con Unity Catalog y la CLI autenticada.

### C1 · Subir el corpus

```bash
make crear-volumen    # una sola vez
make subir-eevv
```

El catálogo, el esquema y el volumen vienen por omisión como `az_dbk_sva`,
`dcgov` y `eevv`. Si su espacio de trabajo usa otros, páselos a cada orden de
este bloque: `make subir-eevv CATALOGO=mi_catalogo ESQUEMA=gobierno`.

### C2 · Volver a medir L1, L2 y L3

```bash
make lineas-base LINEAS=L1+L2+L3
make recoger SALIDA=<marca de tiempo> DESTINO=docs/resultados/<nombre>
```

**Esto no es opcional: lo obliga la Enmienda 1.** La L3 que midió 0 sobre 31
instancias compilaba cero reglas, de modo que su cero no era un resultado sobre
los metadatos estructurales sino la ausencia de reglas que evaluar. La L3 enmendada
compila 94 reglas y no se ha medido, y hasta que se mida la tercera línea base no
tiene cifra que sostenga una comparación.

**Lo que salió el 7 de octubre de 2026, y lo que cambia.** `make reproduce-eevv`
sobre el `.sav` con la suma esperada produjo un ledger de 6.150 anotaciones con
suma `4ee089ab…565a`, distinta de la `09c89895…8239` de la sesión 4. No es un
defecto: entre las dos corridas cambiaron `src/dcgov/injection/preparacion.py` y
la taxonomía (971 líneas, commits del 2 y 3 de octubre), y el ledger sale de
ellas. La consecuencia es la que `REPRODUCIR.md` §3 deja escrita: dos corridas
con sumas de ledger distintas no son la misma medición repetida. Por tanto la
sesión 8 no repite la sesión 4 por construcción. Lo que salió después matiza
eso, y conviene decirlo con la misma precisión: L1 y L2 reprodujeron **exactamente**
sus cifras de la sesión 4, instancia por instancia (mismo `n_injected` y mismo
`n_detected` en las 31), de modo que la diferencia de suma del ledger no cambió lo
que se inyectó en las instancias medidas; cambió el fichero, no la verdad-terreno
que esas líneas ven. La sesión 8 sustituye a la sesión 4 como medición publicada,
y la coincidencia de L1 y L2 es la evidencia de que ambas miden lo mismo.

**Resultado de L1–L3 (corrida `20261008T001048Z`).** L1: recall 0,3552,
precisión 0,564, 11/31, 1.954 detecciones (idéntica a la sesión 4). L2: 0,0968,
1,0, 3/31, 300 (idéntica, con el tope de 1.000 tokens; se repite con el tope
nuevo junto a L5). L3 enmendada: recall 0,5161, precisión 1,0, 16/31, 1.600
detecciones, frente a 0/31 de la L3 vieja que no compilaba reglas. Cubre las
instancias de dominio y obligatoriedad de un solo campo (y no A4 duplicado, B21
profesión ni B25 ISO 3166) y **ninguna de las doce que relacionan dos o más
campos**: P8 corroborada, y P1 sigue en pie tras reabrirla la Enmienda 1.

**Qué tiene que salir.** L1 y L3 son deterministas: si L1 no reproduce sus cifras
anteriores, hay un defecto y hay que buscarlo antes de seguir. L2 tolera ±0,05.
L3 **va a cambiar**, y eso es lo esperado.

**Y qué decide.** P8 se contrasta aquí: la L3 enmendada debe cubrir instancias de
dominio y de obligatoriedad de un solo campo, y **ninguna** de las que relacionan
dos o más. Si cubre alguna multicampo, P8 queda refutada y hay que explicar con
qué metadato estructural lo logró. P1 también se vuelve a contrastar: la Enmienda 1
la reabrió.

### C3 · Medir L5, y después L4

```bash
make lineas-base LINEAS=L5
make lineas-base LINEAS=L4     # o make autoria, para producir el contrato primero
make recoger SALIDA=<marca de tiempo> DESTINO=docs/resultados/<nombre>
```

**Lo que salió el 7 de octubre de 2026 con L5, y lo que se cambió.** La primera
corrida de L5 (`20261008T004206Z`) no produjo reglas: el modelo respondió en 63 s
con 31.011 caracteres de entrada, y DQX 0.16 corta la respuesta en 1.000 tokens
(`LLMModelConfig.max_tokens`), de modo que la lista JSON llegó partida y el
adaptador de DSPy no pudo leerla. Se subió el tope a 16.000 tokens y el tiempo por
llamada a 600 s (`MAX_TOKENS_SALIDA` y `TIEMPO_LIMITE` en
`src/dcgov/lineas_base/spark.py`), y la corrida lo registra en `notas.json`. No
cambia lo que el modelo recibe: la huella de entrada es la misma. Como L2 pasa por
el mismo generador y se midió con el tope viejo, **L2 se vuelve a correr junto
con L5**, para que las dos líneas que llaman al modelo lo hagan con el mismo
tope; L1 y L3 no llaman al modelo y no se repiten.

**Resultado de L2 y L5 (corrida `20261008T011329Z`, tope de 16.000 tokens).**
L5: 30 reglas generadas (23 `is_in_list`, 5 `sql_expression`, 1 `is_not_null`,
1 `is_equal_to`), recall 0,4516, precisión 1,0, 14/31, 1.400 detecciones, y
**ninguna de las doce instancias que relacionan dos o más campos**. Una regla
quedó inaplicable: un `CAST(... AS INT)` desnudo que bajo el modo ANSI lanza
`CAST_INVALID_INPUT` con el valor `N/D`, es decir el mismo defecto que la
compuerta de dcgov rechaza antes de ejecutar. L5 cubre menos que la L3
estructural (14 frente a 16): el mismo modelo leyendo la prosa del DDI sin el
proceso no alcanza lo que el DDI parseado da gratis, y tampoco cruza campos. L2
con el tope nuevo: 10 reglas, recall 0,129, precisión 0,9901, 4/31, 404
detecciones; se mueve 0,032 respecto de la corrida con el tope de 1.000, dentro
del ±0,05 declarado, y la que se publica es ésta, por ser la medida en las mismas
condiciones que L5.

**L5 antes que L4, y no por comodidad.** L5 es el mismo modelo con el mismo
documento sin el proceso, de modo que es la línea que decide si el aporte es el
proceso o la mera disponibilidad del documento. Medirla después de L4 invita a
leerla a la luz del resultado que ya se conoce.

En L4 la revisión **se limita a aceptar lo que el censo avala**. Aceptación
mecánica: cualquier criterio que el autor aplique a mano en este punto reabre la
circularidad por otra puerta.

**Resultado de la autoría (7 de octubre de 2026, modelo
`databricks-claude-sonnet-4-5`, 32.635 caracteres de entrada, huella
`1cc9e724…8304`, 74,8 s).** 44 propuestas. La compuerta de forma descartó 9:
siete por convertir tipos con `CAST` desnudo (bajo el modo ANSI un valor no
convertible tumba la carga) y dos por sintaxis que Spark no admite (el operador
`~` de expresión regular, que es de PostgreSQL). Las 35 restantes pasaron el censo
con **cero violaciones nativas** sobre las 50.001 filas limpias, y entraron al
contrato por aceptación mecánica. **P7 queda refutada: el censo no devolvió
ninguna propuesta a revisión.** Es un resultado y no una avería: sobre este
corpus, todo lo que el modelo propuso y el documento sostenía lo cumplen los
datos oficiales; la compuerta que sí ejerció función fue la de forma.

De las 44, cinco relacionan dos o más columnas. Tres entraron al contrato
(`sit_parto`/`otro_sit` dos veces, `cod_dpto`/`codptore`) y dos murieron en la
compuerta de `CAST`: la que exige `n_emb >= n_hijosv`, que es exactamente la
instancia B8, y la que ordena `apgar2 >= apgar1`. Hay que decirlo entero: la
instrucción que recibe el modelo no nombra el dialecto SQL ni `TRY_CAST`, y la
compuerta lo exige. Veinte por ciento de las propuestas, y dos de las cinco entre
campos, se perdieron por eso. Cambiar la instrucción ahora y volver a correr
sería ajustar el instrumento después de ver el resultado, y la huella de entrada
está preinscrita; se reporta tal cual, y la corrección de la instrucción queda
como enmienda declarada para una corrida posterior, con su propia huella.

**Qué decide.** P3 (L4 cubre al menos una instancia de relación entre campos), P4
—la central— (L4 cubre más instancias que L5), P5 (precisión de L4 no menor que la
de L1), P6 (no más del 1 % del bloque de control) y P7 (el censo devuelve a
revisión al menos una propuesta).

**Resultado de L4 (corrida `20261008T022828Z`, 35 reglas del contrato).** Recall
0,4839, precisión 1,0, 0 % de falsos positivos sobre filas limpias y 0 % sobre el
bloque de control, 15/31, 1.600 detecciones. Cubre **una** de las doce instancias
entre campos: B29 (`otro_sit` sin `sit_parto` = otro), que ninguna de las otras
cuatro líneas cubre. No cubre B23 ni B24 (mínimos de `n_hijosv` y `n_emb`), que
L5 sí cubre: las reglas que las sostenían murieron en la compuerta de `CAST`.

**Veredicto de las predicciones, con la sesión 8 completa.**

| | Enunciado | Veredicto | Cifra |
|---|---|---|---|
| P1 | L1, L2, L3 no cubren ninguna instancia multicampo | corroborada | 0/12, 0/12, 0/12 |
| P2 | L1 cubre dominios solo donde el observado coincide, no alta cardinalidad | corroborada | por instancia, sin cambio frente a la sesión 4 |
| P3 | L4 cubre al menos una instancia multicampo | **corroborada** | 1/12 (B29) |
| P4 | L4 cubre más instancias que L5 | **corroborada, por una** | 15 frente a 14 |
| P5 | precisión de L4 no menor que la de L1 | corroborada | 1,0 frente a 0,564 |
| P6 | L4 no señala más del 1 % del bloque de control | corroborada | 0,0 % |
| P7 | el censo devuelve a revisión al menos una propuesta | **refutada** | 0 de 35 |
| P8 | L3 enmendada cubre un campo y ninguna multicampo | corroborada | 16/31, 0/12 |
| P9 | el fichero contiene `n_hijosv` ≥ 20 | refutada | 0 de 515.549 |

**Cómo leer P4, sin inflarla.** La diferencia es una instancia, y es justo la
instancia entre campos. L4 cubre menos que L3 (15 frente a 16) y pierde dos
instancias de un campo que L5 sí cubre, porque sus reglas cayeron en la compuerta
de `CAST`. Lo que la sesión 8 sostiene es exactamente esto: de cinco maneras de
producir reglas, la única que encontró un error de relación entre campos fue la
que leyó el documento con el proceso, y la compuerta de forma le costó dos más
(B8 entre ellas) por una instrucción que no nombra `TRY_CAST`. El aporte es
real, es pequeño sobre esta fuente, y lo que lo limitó está identificado y es
corregible en una corrida posterior declarada como enmienda.

**Segunda iteración (sesión 9, Enmienda 4, 8 de octubre de 2026).** Autoría en
tres llamadas con huella propia (individual 43 propuestas en 77 s, pares 26 en 49 s,
reescritura 2 en 7 s; huella del conjunto `d7eb1fc4…d22f`): 71 propuestas, 56
aceptadas, 13 entre campos en el contrato. Descartes por `CAST` o sintaxis: 4
(antes 9). El censo devolvió **cuatro** propuestas, dos de ellas `n_emb >=
n_hijosv` al 1,23 %. La reescritura no aportó nada: sus dos reglas volvieron a
caer, y el contrato con y sin esa pasada mide idéntico.

| | Recall | Precisión | FP limpias | FP control | Tipos | Entre campos |
|---|---|---|---|---|---|---|
| L4 iteración 1 (sesión 8) | 0,484 | 1,0 | 0 % | 0 % | 15/31 | 1/12 |
| **L4 iteración 2** | **0,660** | 0,559 | 1,67 % | **6,9 %** | **20/31** | **4/12** |
| L5 iteración 1 (sesión 8) | 0,452 | 1,0 | 0 % | 0 % | 14/31 | 0/12 |
| L5 iteración 2 | 0,573 | **0,0065** | **100 %** | **100 %** | 18/31 | 3/12 |

Tres hallazgos, y los tres van al informe con el mismo peso.

1. *L5 con el dialecto declarado marcó el 100 % de las filas limpias.* Escribió
   patrones `RLIKE '^(0[1-9]|1[0-2])$'` con ceros a la izquierda, que el encabezado
   dice expresamente que la tabla no tiene, y sin censo nada lo detuvo: 390.587
   detecciones, precisión 0,0065. Su cobertura de 18/31 y 3/12 es un artefacto de
   marcarlo todo, y la métrica de cobertura **sola** no lo distingue; por eso la
   tabla lleva precisión y falsos positivos al lado. La L5 comparable sigue siendo
   la de la sesión 8 (14/31, precisión 1,0), y frente a ella L4 gana seis instancias
   y tres relaciones entre campos con regla entre campos.
2. *L4 subió a 20/31 y 4/12, pero la precisión bajó a 0,559 y los falsos positivos
   sobre el bloque de control subieron a 6,9 %.* La causa está en el acta: dos
   familias de reglas aceptadas con violaciones nativas del 0,72 % (`n_hijosv` ×
   `fecha_nacm`) y del 0,93 % (`profesion` × `tipoformulario`), **por debajo del 1 %
   del censo**, que sobre el corpus corrompido marcan esas mismas filas, dos celdas
   cada una. El umbral del censo (1 %) y el presupuesto de falsos positivos sobre el
   control (1 %) no son compatibles cuando las reglas tocan dos columnas; es un
   hallazgo sobre el instrumento y queda para una enmienda posterior, no se toca
   ahora.
3. *B8 cuenta como cubierta y no debería leerse así.* Las dos reglas `n_emb >=
   n_hijosv` las devolvió el censo (P13 en sustancia); la cobertura de B8 la
   acredita una regla de `n_hijosv` × `fecha_nacm` que toca una de sus tres columnas.
   La aridad lo marca como cota superior. Las instancias entre campos cubiertas con
   una regla entre campos que las sostiene son tres: B29, B30 y B31.

**Veredicto de las predicciones de la Enmienda 4, y de P3 a P7 en la iteración 2.**

| | Veredicto | Cifra |
|---|---|---|
| P10 | corroborada | 4 descartes de dialecto; B23 y B24 cubiertas |
| P11 | corroborada | 4/12 (3/12 con regla entre campos que las sostiene) |
| P12 | **refutada en la letra** | L5 3/12, por reglas que marcan el 100 % de las filas |
| P4 bis | corroborada | 20 frente a 18 (frente a 14 de la L5 sana de la sesión 8) |
| P13 | corroborada en sustancia | el censo devolvió `n_emb >= n_hijosv` al 1,23 %; B8 acreditada por atribución |
| P3 | corroborada | 4/12 |
| P4 | corroborada | 20 > 18 |
| P5 | **refutada** | 0,559 < 0,564 |
| P6 | **refutada** | 6,9 % > 1 % |
| P7 | corroborada | 4 devueltas a revisión |

**Tercera iteración (sesión 10, Enmienda 5, 8 de octubre de 2026).** Autoría en
dos llamadas (individual 42 propuestas en 78 s, pares 24 en 74 s), con el DDI y el
manual del RUAF-ND (41 localizadores `R`): 66 propuestas, 55 aceptadas, 20 entre
campos en el contrato, **20 reglas aceptadas citan el manual**. El censo devolvió
siete, entre ellas dos reglas de prefijo de código municipal con 100 % y 98,6 % de
violaciones nativas (las que en la sesión 9 hicieron que L5 marcara todas las filas)
y las dos familias que costaron la precisión en la sesión 9, ahora por encima del
0,5 % por celda.

| | Recall | Precisión | FP limpias | FP control | Tipos | Entre campos |
|---|---|---|---|---|---|---|
| L4 iteración 1 (sesión 8) | 0,484 | 1,0 | 0 % | 0 % | 15/31 | 1/12 |
| L4 iteración 2 (sesión 9) | 0,660 | 0,559 | 1,67 % | 6,9 % | 20/31 | 4/12 |
| **L4 iteración 3 (sesión 10)** | **0,763** | **0,776** | **0,04 %** | **0,0 %** | **24/31** | **6/12** |
| L5 iteración 3 (mismos documentos, sin proceso) | 0,549 | 0,501 | 1,38 % | **7,7 %** | 17/31 | 1/12 |

Las seis instancias entre campos de L4 son B3, B9, B26, B30, B31 y B32. Cinco las
cubre una regla entre campos sobre sus propias columnas (`t_ges` × `t_ges_agru_cie`,
`seg_social` × `idclasadmi`, `n_hijosv` × `fecha_nacm`, `codpres` × `codptore` ×
`codmunre`, `ano` × `mes` × `fecha_nacm`); B9 la acredita por atribución una regla
`niv_edum` × `ultcurmad`, no una de edad × educación, y se reporta así. B29, cubierta
en las dos iteraciones anteriores, no entró: el modelo a temperatura 0 no repite las
mismas propuestas cuando cambia la entrada. B8 volvió a quedar fuera por el censo
(1,23 %).

L5, con los mismos documentos y sin proceso, cubre una instancia entre campos, B8,
**precisamente por conservar la regla que el censo devuelve**: le cuesta 1,38 % de
las filas limpias y 7,7 % del bloque de control. Es la tesis en una línea: la misma
regla, sin censo, acusa casos legítimos raros; con censo, vuelve a quien gobierna.

**Veredicto de las predicciones de la Enmienda 5, y de P3 a P7 en la iteración 3.**

| | Veredicto | Cifra |
|---|---|---|
| P14 | corroborada | precisión 0,776 ≥ 0,564 (P5); control 0,0 % ≤ 1 % (P6) |
| P15 | **refutada en B29** | B30 y B31 siguen; B29 no fue propuesta esta vez |
| P16 | corroborada | 20 reglas aceptadas citan `R`; B30 con `R30` |
| P17 | **refutada en la letra** | L5 cubre B8 con precisión 0,5006, a costa del 7,7 % del control |
| P18 | **refutada en B26 y B9** | B26 con `seg_social` × `idclasadmi` citando `R32`; B9 por atribución |
| P3 | corroborada | 6/12 |
| P4 | corroborada | 24 frente a 17 |
| P5 | corroborada | 0,776 ≥ 0,564 |
| P6 | corroborada | 0,0 % |
| P7 | corroborada | 7 devueltas |

Esta es la última iteración sobre esta fuente, como la Enmienda 5 deja escrito.

**Si P4 se refuta**, el trabajo reporta un resultado negativo y discute qué parte
del proceso no aportó. Está preinscrito y no es un fracaso: es el resultado.

### C4 · Reportar por estrato

Lo que la Enmienda 3 preinscribe y es la cifra que responde al jurado:

```bash
make aridad CORRIDA=docs/resultados/<nombre>
make adjudicar-muestrear CORRIDA=docs/resultados/<nombre>
```

Las dos toman `CORRIDA` y por omisión apuntan a `docs/resultados/sesion4`, que es
la corrida vieja: si no la pasa, medirá lo anterior y parecerá que funcionó.

La cobertura de L4 y de L5 se reporta **por separado sobre los dos estratos**. La
del estrato de procedencia del productor es la inmune a la objeción de
circularidad, porque sobre ella el oráculo y el instrumento juzgado no tienen el
mismo autor.

Y la adjudicación convierte la precisión y la tasa de falsos positivos de cotas en
estimaciones. Hoy el informe las publica como cotas —inferior la precisión,
superior los falsos positivos— porque las dos salen del mismo conjunto de
detecciones sin adjudicar.

---

## Lo que queda abierto después de todo esto

El oráculo independiente reduce la superficie de la objeción de circularidad; no la
elimina. La verdad-terreno sigue siendo el plan de inyección, derivado de los
predicados de la taxonomía, de modo que mientras una instancia la formule el autor,
la corrupción que la prueba también.

Eliminarla pide una malla de validación escrita por el productor. La metodología
del DANE declara en §2.4.5 que diseña instrumentos de edición y validación de
datos, y los describe en §2.3.8.1, **sin publicarlos**. Pedir ese documento al DANE
es la vía que queda, y es un trámite, no una tarea técnica.

---

## Lo que bloquea la entrega, y no lo desbloquea ninguna medición

Los cinco datos del director: nombre, correo, formación máxima, cédula e ID UPB.
La compuerta de higiene rechaza el documento mientras falten, y es correcto que lo
haga. El anteproyecto los trae como «asesor UPB por confirmar», de modo que es lo
único de esta lista que no depende de datos ni de código: hay que pedírselos.

Cuando los tenga, se rellenan en [`docs/tesis/portada.yaml`](tesis/portada.yaml) y
se reconstruye. **No hay que abrir Word.** Vivían dentro de `base.docx`, que es un
binario: el cambio no dejaba rastro en `git`, se perdía si alguien regeneraba la
base, y era el único dato del trabajo que no estaba en un fichero de texto.

El guion no inventa nada: un campo vacío se queda como `[Completar]`, la higiene
lo sigue rechazando, y el mensaje dice cuáles faltan. Un nombre inventado en una
portada es peor que un hueco declarado.
