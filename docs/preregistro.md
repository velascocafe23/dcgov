# Preregistro del experimento

**Estado:** borrador para revisión del director · **Fecha:** 2026-10-02 · **Versión:** 0.1

Este documento fija, **antes de medir L4 y L5**, qué se compara, cómo se mide y qué resultado confirmaría o refutaría la hipótesis. Se escribe ahora porque las tres primeras líneas base ya están medidas y las dos restantes no: comprometerse después de ver los resultados invalidaría la comparación.

Lo que aquí se fije solo cambia con una enmienda fechada al final del documento, que diga qué cambió y por qué.

## 1. Hipótesis

**H1.** Un contrato producido por el proceso de dcgov —documentación de la fuente, citas obligatorias, censo contra datos reales y revisión humana— cubre instancias de fallo que las alternativas no cubren, y en particular las que relacionan dos o más variables.

**H2 (la que pone a prueba la contribución).** Ese contrato cubre más instancias que el mismo modelo de lenguaje con el mismo documento **sin** el proceso. Si H2 no se sostiene, la contribución del trabajo no es el proceso sino la documentación, y así debe reportarse.

## 2. Unidades y tratamientos

**Unidad experimental:** la instancia de la taxonomía (31 evaluables en EEVV 2023; B1 queda fuera mientras falte el catálogo DIVIPOLA).

**Unidad de detección:** el par formado por el registro y la instancia vulnerada. Una detección acierta cuando señala el registro corrompido por alguna de las columnas que la instancia declara (apartado 5.1.2 del informe).

| Línea | Origen de las reglas | Medida |
|---|---|---|
| L1 | Perfilador de DQX | ya medida |
| L2 | IA de DQX con estadísticas del perfil | ya medida |
| L3 | Contrato ODCS con los metadatos estructurales del DDI | **pendiente de volver a medir** (enmienda 1) |
| L4 | Contrato de dcgov: LLM + DDI + citas + censo + revisión | **pendiente** |
| L5 | Mismo LLM y mismo DDI, sin el proceso | **pendiente** |

Todas ejecutan en DQX sobre el mismo corpus corrompido y se evalúan con la misma función. L4 y L5 usan el mismo modelo y comparten el enunciado del problema palabra por palabra, verificado por una prueba automática.

## 3. Variables dependientes

1. **Cobertura por instancia.** Proporción de registros corrompidos de una instancia que la línea detecta. Una instancia se considera cubierta cuando esa proporción alcanza al menos la mitad.
2. **Precisión.** Proporción de detecciones válidas.
3. **Tasa de falsos positivos.** Proporción de registros limpios con al menos una detección inválida, excluidos los que tienen violaciones nativas.
4. **Tasa sobre el bloque de control.** Proporción de los 900 casos legítimos que la línea señala.
5. **Esfuerzo de especificación.** Para L4 y L5: tiempo de la corrida, tokens de entrada y de salida, y número de propuestas descartadas.

## 4. Predicciones

Se registran antes de medir. Las dos primeras ya tienen evidencia de L1–L3; las demás son las que el experimento pone a prueba.

| # | Predicción | Qué la refutaría |
|---|---|---|
| P1 | Ninguna línea que no lea las definiciones en prosa (L1, L2, L3) cubre una instancia que relacione dos o más variables | Confirmada con la L3 anterior (0 de 11). **Se vuelve a medir con la L3 enmendada**, que sí recibe los metadatos estructurales del documento |
| P2 | L1 cubre instancias de dominio declarado solo cuando el dominio observado coincide con el declarado, y no las de alta cardinalidad | Ya confirmada: cubre 8 de 14 de F12, y ninguna de las de 11 o más categorías |
| P3 | **L4 cubre al menos una instancia de relación entre campos** | Que L4 no cubra ninguna: la contribución no alcanzaría su objetivo |
| P4 | **L4 cubre más instancias que L5** | Que L5 iguale o supere a L4: el aporte sería la documentación, no el proceso |
| P5 | La precisión de L4 no es menor que la de L1 | Que L4 marque más registros válidos que el perfilador |
| P6 | L4 no señala más del 1 % del bloque de control | Que lo supere: el contrato acusaría casos legítimos raros |
| P7 | El censo devuelve a revisión al menos una propuesta de L4 | Que ninguna se devuelva: la compuerta no estaría ejerciendo función en este caso |
| P8 | La L3 enmendada cubre instancias de dominio y de obligatoriedad de un solo campo, y **ninguna** de las que relacionan dos o más | Que cubra alguna multicampo: la predicción de la faceta de alcance quedaría refutada y habría que explicar con qué metadato estructural lo logró |

**P4 es la predicción central.** Si se refuta, el trabajo reporta un resultado negativo y discute qué parte del proceso no aportó.

## 5. Procedimiento

1. El corpus y el ledger están fijados desde la primera corrida de líneas base (ledger `09c89895`, 50.001 registros, 3.100 corrompidos en 31 instancias, 900 casos de control).
2. **L4:** se ejecuta `make autoria` con `modo=evaluacion`. La revisión se limita a aceptar lo que el censo avala. Se guardan la entrada del modelo con su huella, su respuesta cruda, la cola de revisión y el acta.
3. **L5:** se ejecuta la línea en `notebooks/lineas_base.py`, con el mismo modelo y el mismo documento, sin el proceso.
4. Ambas se aplican al corpus corrompido con DQX y se evalúan con `evaluate(campos=...)`.
5. Los resultados se versionan en `docs/resultados/` junto con las reglas generadas.

**Orden de ejecución:** L5 antes que L4, para que la configuración de L4 no pueda ajustarse a la vista del resultado de su comparador.

## 6. Parámetros fijados antes de medir

| Parámetro | Valor | Justificación |
|---|---|---|
| Modelo | `databricks-claude-sonnet-4-5` | El mismo para L2, L4 y L5 |
| Temperatura | 0 | Reduce la varianza entre réplicas |
| Umbral de revisión del censo | 1 % | Con él, B8 original (1,24 %) dispara y la reformulada (0,18 %) no |
| Umbral de cobertura | 50 % de los registros de la instancia | Evita atribuir cobertura a aciertos incidentales |
| Réplicas | 3 por línea, con semillas distintas | Se reporta la mediana y el rango |
| Muestra | 50.001 registros, estratificada por departamento | Fijada antes de la primera medición |

## 7. Qué no se decide aquí

- **El catálogo DIVIPOLA.** Mientras falte, B1, K16 y K18 quedan fuera y así se reporta.
- **El segundo caso de estudio (USAFacts).** Tendrá su propio preregistro cuando se defina su taxonomía.
- **El protocolo de esfuerzo de especificación con un ingeniero humano.** Si se consigue a alguien sin conocimiento del proyecto, entra como L6 con su propio preregistro.

## 8. Amenazas reconocidas

- **Circularidad.** El oráculo usa los predicados de las instancias, y el contrato evaluado lo escribe un modelo sin acceso a ellos (defensa A + B del apartado 5.1.6).
- **Una sola fuente documental.** La generalización a fuentes sin documentación formal no se afirma.
- **Variabilidad del modelo.** Se mitiga con temperatura cero y tres réplicas; el rango se reporta.
- **El proceso puede perder propuestas bien intencionadas.** Una respuesta mal formada se descarta en vez de recuperarse, y eso cuenta en contra de L4. Es deliberado y se reporta.

---

## Enmiendas

### Enmienda 1 · 2026-10-02 · L3 se rehace desde los metadatos del DDI, antes de volver a medir

**Qué cambia.** La línea base L3 dejaba cada columna declarada como texto, opcional y sin
restricción. Compilada con el generador nativo de DQX produce **cero reglas**, comprobado
con el generador instalado. Su resultado de 0 sobre 31 instancias no medía, por tanto, lo
que el experimento quería medir: medía un contrato vacío.

L3 pasa a construirse con los metadatos estructurales que el DDI declara y que cualquier
programa parsea —tipo, ancho, rango válido y lista de códigos—, de donde el generador
compila 94 reglas. Lo que L3 **no** recibe, y es lo que el experimento aísla, son las
definiciones en prosa: las que hay que leer y cruzar entre sí para enunciar que un parto
por cesárea atendido por una partera en un domicilio es imposible.

**Por qué, y por qué ahora.** Lo pidió el jurado académico en la ronda 6 de revisión
interna, y la razón es de validez y no de forma: una línea base artificialmente débil
convierte el resultado en un hombre de paja, y la afirmación del trabajo solo pesa si se
contrasta contra la versión más fuerte de la alternativa.

**Qué obliga.**

1. **Volver a medir L1, L2 y L3** sobre el mismo corpus congelado y con la misma función
   de evaluación. Las cifras de L1 y L2 no cambian —no se tocó nada suyo—, pero se
   reportan de la misma corrida para que la comparación sea una sola.
2. **P1 deja de estar confirmada** y vuelve a ser una predicción abierta. Su confirmación
   anterior vale para la L3 anterior y se reporta como tal.
3. **Se registra P8**, que es la predicción nueva que esta enmienda hace falsable.

**Lo que ya se sabe y no es una medición.** Antes de medir está comprobado, sobre el
generador y no sobre los datos, que de las 94 reglas que L3 compila **ninguna mira más
de una columna**, y que quedan gobernadas las 32 columnas que el documento declara
obligatorias; las siete que declara opcionales quedan sin regla, por lo que la enmienda
de ADR-003 explica. Es un hecho sobre
lo que el mecanismo puede expresar, anterior a lo que detecte; se registra aquí para que
no se lea después como si fuera un resultado del experimento. Una prueba automática lo
verifica en cada ejecución de la suite.

**Lo que esta enmienda no toca.** El corpus, el ledger, la función de evaluación, el
umbral de cobertura, el bloque de control ni ninguna de las demás líneas base.

**Decisión del corte de dominio.** Una lista de más de 60 categorías se trata como
catálogo abierto y no como dominio cerrado: `cod_munic` trae 536 códigos de municipio y
`otro_sit`, 540 cadenas de texto libre recogidas en campo, y convertirlas en regla
produciría un rechazo por cada valor que el documento no alcanzó a listar. El DDI no
distingue un dominio de un catálogo, de modo que el corte es una decisión del
experimento y queda declarada aquí. Afecta a tres variables de treinta y nueve —`cod_munic`, `codmunre` y `otro_sit`— y a
ninguna instancia que L3 pudiera alcanzar: las tres de catálogo externo (B1, K16, K18)
ya están fuera por faltar DIVIPOLA.
