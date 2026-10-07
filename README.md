# dcgov

Contratos de datos con procedencia documental y validación en la frontera Bronze–Silver de arquitecturas Lakehouse sobre Databricks.

Artefacto de la tesis de Maestría en Ciencia de Datos de la Universidad Pontificia Bolivariana: *Diseño y evaluación de un framework de contratos de datos con observabilidad activa para la gobernanza shift-left de pipelines Bronze–Silver en Databricks*.
Autor: Sebastián Velasco Ardila · Director: John Fernando Vargas.

## Qué es y qué no es

Las librerías de calidad de datos resuelven la **ejecución** de las comprobaciones, y DQX compila contratos ODCS a verificaciones desde su versión 0.11. Ninguna resuelve de dónde salen las reglas que relacionan variables, ni cómo se verifica que sean ciertas antes de ejecutarlas.

dcgov no compite con DQX: lo usa como motor de compilación y de ejecución (ADR-003). Su aporte es otro:
- la **especificación con procedencia documental**, en la que cada regla cita la fuente que la sustenta;
- la **compuerta de censo**, que contrasta cada regla con los datos reales antes de aceptarla;
- el **instrumento** que mide la diferencia contra las alternativas, con verdad-terreno.

La idea que lo orienta cabe en una línea: **la documentación propone las reglas y los datos las refutan**.

## Cómo funciona

Los datos llegan tal cual a Bronze. Antes de pasar a Silver, cada carga se valida contra el contrato de su fuente, y hay dos caminos: las filas conformes siguen a Silver y las no conformes van a cuarentena, con la regla que incumplieron y su fuente documental. Las reglas las propone un modelo de lenguaje a partir de la documentación de la fuente, se contrastan con los datos y las decide el responsable de gobierno de datos.

![Contenedores del sistema](docs/arquitectura/arquitectura_dcgov.png)

Detalle en el capítulo 6 del informe, en [ADR-005](docs/adr/ADR-005-arquitectura-de-operacion.md) y en [`docs/arquitectura/`](docs/arquitectura/).

## Empezar

```bash
make install             # entorno reproducible
make reproducir          # lo que corre un tercero: suite, demos, compuertas, recalculo y manifiesto
make test                # suite de pruebas
make demo                # el arnés de medición en 20 segundos, sin descargar datos
make validar-contratos   # valida los contratos contra ODCS v3.1.0 y el perfil de procedencia
make demo-autoria        # la superficie de autoría en 20 segundos: el caso que dio forma al framework
make demo-pipeline       # el paso Bronze–Silver de verdad, con Spark y DQX en local
make compuerta           # la compuerta de forma frente al banco adversario, con veredicto
make paleta              # verifica la paleta de las figuras bajo las tres dicromacias
make catalogo            # regenera las 37 figuras del informe desde los datos de las corridas
make encaje              # comprueba que cada figura quepa en la caja de la página vertical
make referencias         # la compuerta sobre la bibliografía del informe construido
```

Quien venga de fuera —a reproducir las cifras o a usar dcgov sobre otra fuente— empieza en [`REPRODUCIR.md`](REPRODUCIR.md), que es la guía operativa de las dos cosas. Y el [portal del artefacto](docs/portal/index.html) cuenta la cadena entera, del documento a la cuarentena, para quien no va a abrir el repositorio.

El informe se construye aparte, con [`docs/tesis/construir.sh`](docs/tesis/), que arma el `.docx` desde la plantilla, lo convierte y **repite la vuelta**: la tabla de contenido no se puede escribir antes de saber cuántas páginas ocupa cada capítulo, y eso solo se sabe con el PDF hecho. La construcción no termina si una sola entrada de la tabla no coincide con la página en que ese apartado cae de verdad.

`make demo` genera un corpus sintético, le inyecta un fallo estructural y uno semántico, y evalúa dos líneas base contra la misma verdad-terreno. El perfilador ve uno de los dos tipos; el contrato ve los dos. Es la tesis entera en miniatura.

`make demo-autoria` muestra el proceso que produce el contrato. Un proponente escribe dos reglas sobre partos, las dos citando el documento del instrumento. El censo las separa: una la sostienen los datos, la otra la refutan 116 registros que no tienen nada de malo —son partos múltiples—. Reformulada con la tercera definición del documento, pasa. **Las dos citaban el documento; solo los datos las distinguieron.**

`make demo-pipeline` levanta Spark en local y aplica el contrato con DQX sobre 50.000 filas. El corpus se construye limpio y se corrompe con un ledger que anota qué fila incumple qué regla; al final la cuarentena se compara contra ese ledger. La corrida no termina si la comparación no es exacta.

`make compuerta` enfrenta la compuerta de forma a 18 propuestas, 16 de ellas inadmisibles, cada una con el motivo de rechazo que debe producir. Dos de esas formas de fallo —una cita bien formada pero inventada, y una regla de tres columnas sustentada por una sola— atravesaban la compuerta hasta la sesión 7.

## Avance por objetivo

| Objetivo específico | Estado | Evidencia |
|---|---|---|
| OE1 · Caracterizar el estado del arte | **completo** | Estado del arte con seis líneas de trabajo y la brecha (4.2), taxonomía (4.1.9), síntesis de fases 1–2 (7.1.1) |
| OE2 · Diseñar la arquitectura y el lenguaje de contratos | **completo** | Lenguaje ODCS con perfil de procedencia (ADR-004), arquitectura C4 y componentes (ADR-005), capítulo 6 |
| OE3 · Implementar el framework en Databricks | **completo** | Lenguaje y validación de contratos; superficie de autoría (ADR-006); cuarentena por fuente y métricas, probadas con Spark y DQX; etiquetas y linaje en Unity Catalog; DAG de Airflow; tablero de observabilidad |
| OE4 · Evaluar con experimento controlado | avanzado | Diseño experimental (5.1), verdad-terreno, L1–L3 medidas, preregistro escrito, L4 y L5 listas para correr · falta ejecutarlas y el segundo caso |

Informe vigente: [`docs/tesis/Informe_Final_MCD_UPB_Velasco_V1_4.docx`](docs/tesis/) · 148 páginas, 40 figuras, una sola orientación vertical.

## El lenguaje de contratos

Un contrato de dcgov es **ODCS v3.1.0 estándar más un perfil de procedencia**, sin campos inventados ni fork del estándar. Cada regla ejecutable declara, con campos que ODCS ya prevé:
- la cita textual de la fuente;
- las variables que la sustentan;
- el censo contra datos reales;
- la revisión humana;
- su autoría.

El validador rechaza toda regla aceptada con un censo que la devuelve a revisión.

Verificado con el JSON Schema oficial de ODCS, con `datacontract lint` y con el generador nativo de DQX 0.16. Especificación en [`docs/contratos/perfil-procedencia.md`](docs/contratos/perfil-procedencia.md); ejemplo en [`contratos/eevv_2023/`](contratos/eevv_2023/).

## La superficie de autoría

El componente que produce el contrato, y la contribución central del trabajo ([ADR-006](docs/adr/ADR-006-superficie-de-autoria.md)):

```
contexto base ──> el proponente escribe ──> censo contra datos ──> revisión ──> contrato
```

- **El contexto base** es la documentación de la fuente y el esquema de la tabla. Nada más: ni la taxonomía, ni el ledger, ni el corpus corrompido. Lo que recibe el modelo queda guardado con su huella SHA-256.
- **El filtro de forma descarta, no enmienda.** Sin cita del documento, con localizadores inventados o con una expresión que no es una condición sobre la fila, la propuesta se cae con su motivo.
- **El censo es la compuerta.** Ejecuta cada propuesta sobre el corpus limpio con la misma semántica de tres valores que DQX usa en Spark, y devuelve a revisión la que los datos refutan.
- **La revisión decide**, y la decisión se escribe en el contrato junto a la regla. Lo rechazado queda en el acta de la corrida.

La línea base **L4** es el contrato que produce este recorrido. **L5** es el mismo modelo con el mismo documento sin recorrerlo: las dos comparten el enunciado del problema palabra por palabra, y una prueba lo verifica.

## Operación

El paso de Bronze a Silver ([ADR-005](docs/adr/ADR-005-arquitectura-de-operacion.md)), probado de extremo a extremo con Spark y DQX reales:

- enrutamiento por criticidad: una regla `error` desvía la fila, una `warn` la deja pasar y queda en las métricas;
- **cuarentena por fuente**, donde cada fila lleva la regla que incumplió, sus localizadores documentales y la versión del contrato;
- métricas por ejecución y detalle por regla, con la versión del contrato como dimensión;
- propiedades y etiquetas en Unity Catalog, y linaje a nivel de columna por leer y escribir **por nombre de tabla, nunca por ruta**;
- un DAG de Airflow por fuente ([`orquestacion/`](orquestacion/)) que detiene la carga si el contrato no es válido;
- **el recenso**, que vuelve a correr el censo contra la carga entrante en vez del corpus original y devuelve qué reglas dejaron de describir la fuente. La tasa se mide sobre las filas que no incumplen ninguna otra regla y la cobertura sobre la carga entera: es lo que separa «la fuente cambió» de «el lote vino sucio»;
- **la remediación**, que mueve el estado de una fila en cuarentena dejando constancia de quién y cuándo, y la devuelve a la carga siguiente por reproceso. Una cuarentena que no se vacía no es una cola de trabajo: es una tabla que nadie abre a los dos meses;
- un tablero de nueve vistas ([`observabilidad/`](observabilidad/)) que responde, entre otras, la pregunta del ciclo de vida: la versión nueva del contrato, ¿detectó más o solo molestó más?

## Estructura

```
src/dcgov/
  seeds.py          Control central de aleatoriedad. Nada usa azar por fuera de aquí.
  taxonomy.py       Marco de la taxonomía: facetas, formas, instancias y cierre.
  taxonomies/       Registros por dominio. El primero es EEVV Nacimientos 2023.
  fuentes.py        Lectura del DDI y su presentación canónica para modelos de lenguaje.
  contrato/         Lenguaje de contratos: perfil de procedencia, validación, enriquecimiento.
  autoria/          Superficie de autoría: contexto, propuestas, censo, revisión (ADR-006).
  operacion/        Cuarentena, métricas y enrutamiento Bronze→Silver (ADR-005).
  injection/        Motor de inyección (11 estrategias, oráculo), censo y ledger.
  evaluation/       Métricas comunes a todas las líneas base.
  reproducibilidad.py  Manifiesto de reproducción: qué debe salir igual y qué no puede.
  lineas_base/      Líneas base L1–L5: extracción probada y ejecución en Databricks.
  resultados/       Figuras del informe, y publicación de las corridas en tablas.
contratos/          Contratos ODCS por fuente.
plantilla/          Punto de partida para adoptar dcgov sobre una fuente propia.
experiments/
  demo/             Demo autocontenida.
  eevv_2023/        Preparación, reglas candidatas, plan de inyección y contrato de ejemplo.
orquestacion/       DAG de Airflow por fuente.
observabilidad/     Vistas SQL y el tablero AI/BI de Databricks, generado y publicable.
notebooks/
  autoria.py        Produce el contrato de L4 con la superficie de autoría.
  pipeline_bronze_silver.py   Validación, enrutamiento y métricas en Databricks.
  lineas_base.py    Ejecución de L1–L5 contra la verdad-terreno.
  publicar_resultados.py      Las corridas, de ficheros a tablas Delta y vistas.
revision/
  comite/           Briefs de los cinco revisores y la rúbrica común.
  actas/            Un acta por ronda, con lo aceptado, lo discutido y lo corregido.
docs/
  adr/              Registros de decisión arquitectónica (ADR-000 a ADR-006).
  arquitectura/     Diagramas C4 y ciclo de vida del contrato (.dot, .png, .svg).
  contratos/        Especificación del lenguaje de contratos.
  fuentes/          Documentación instrumental de las fuentes (DDI) e inventario de saturación.
  preregistro.md    Qué se compara y qué resultado refutaría la hipótesis, fijado antes de medir.
  portal/           El portal del artefacto: la cadena entera en una página.
  resultados/       Resultados versionados de cada corrida, y el manifiesto de reproducción.
  tesis/            Informe, guiones de construcción y compuertas del documento.
  reproducibilidad.md  Anexo metodológico; la guía operativa es REPRODUCIR.md.
  ROADMAP.md        Plan de trabajo, deuda abierta y hallazgos por sesión.
```

## Experimento en Databricks

```bash
make prepare-eevv       # verifica el .sav, censa instancias y selecciona trampas
make inject-eevv        # aplica el plan de inyección y firma el ledger
make subir-eevv         # sube corpus, ledger y nativas al volumen de Unity Catalog
make autoria            # produce el contrato de L4 con la superficie de autoría
make pipeline           # valida una carga y la enruta a Silver o a cuarentena
make lineas-base        # despliega el bundle y ejecuta las líneas base en serverless
make recoger SALIDA=…   # trae del volumen los resultados de esa corrida
make publicar-resultados          # los pasa a tablas Delta y crea las vistas
make tablero-publicar WAREHOUSE=… # crea o actualiza el tablero AI/BI de dos páginas
```

Requiere la CLI de Databricks autenticada. El catálogo por defecto es `az_dbk_sva` y el volumen, `az_dbk_sva.dcgov.eevv`.

| Línea | Origen de las reglas | Qué representa |
|---|---|---|
| L1 | Perfilador de DQX | Reglas inducidas de los datos |
| L2 | Generación asistida por IA de DQX, con estadísticas | Un LLM que ve los datos, no el documento |
| L3 | Contrato ODCS con los metadatos estructurales del DDI | El contrato con la procedencia que se extrae sin leer |
| L4 | Contrato de dcgov (LLM + DDI + citas + censo + revisión) | La propuesta |
| L5 | Mismo LLM y mismo DDI, sin el proceso de dcgov | Ablación de L4 |

## Resultados

Primera corrida limpia sobre EEVV Nacimientos 2023: 50.001 registros, 31 instancias evaluadas, ledger `09c89895`. Detalle en [`docs/resultados/sesion4/`](docs/resultados/sesion4/).

| Línea | Instancias cubiertas | Recall | Precisión | FP filas limpias | FP trampas |
|---|---|---|---|---|---|
| L1 | 11/31 | 35,5 % | 56,4 % | 0,92 % | 0 |
| L2 | 3/31 | 9,7 % | 100 % | 0 | 0 |
| L3 *(versión anterior)* | 0/31 | 0 | — | 0 | 0 |

Ninguna de las tres cubre una relación entre campos: **0 de las 12 instancias que relacionan dos o más campos**. L4 y L5 están pendientes, y son las que ponen a prueba la contribución propia.

Estas cifras corresponden a la **L3 anterior a la enmienda del 2 de octubre de 2026**, que compilaba cero reglas. La L3 vigente toma los metadatos estructurales del DDI y compila 94; volver a medir las tres líneas sobre el mismo corpus congelado es lo primero que queda por hacer, y hasta entonces esta tabla se lee con esa salvedad.

Las 37 figuras del capítulo de resultados y de evaluación están en [`docs/resultados/catalogo/`](docs/resultados/catalogo/), con su índice. Ninguna lleva cifras escritas a mano: todas se construyen desde lo que dejaron las corridas, de modo que repetir el experimento repite las figuras.

## Estado de los componentes

| Componente | Estado |
|---|---|
| Entorno reproducible y CI | listo · 542 pruebas, Python 3.9–3.12, versiones de Spark y DQX fijadas |
| Ledger de verdad-terreno y métricas | listo · acierto por fila dentro de la instancia, FP por fila |
| Taxonomía formal | v1.1.0rc1 · 15 formas, 36 instancias, 32/36 con procedencia, 39/39 variables recorridas |
| Arnés de inyección | listo · 11 estrategias, oráculo de instancia, censo de nativas, bloque de trampas |
| Líneas base | L1–L3 medidas · L4 y L5 implementadas, pendientes de correr |
| Lenguaje de contratos | listo · ODCS v3.1.0 con perfil de procedencia 1.0 (ADR-004) |
| Compilación contrato → verificaciones | delegada al generador nativo de DQX (ADR-003), con enriquecimiento de procedencia |
| Arquitectura | diseñada · C4, cuarentena por fuente, Unity Catalog con linaje, Airflow (ADR-005) |
| Superficie de autoría | listo · contexto, filtro de forma, censo y revisión (ADR-006) |
| Cuarentena y enrutamiento | listo · por fuente, probado con Spark y DQX reales |
| Tablero de observabilidad | listo · nueve vistas de operación más seis de resultados, y el tablero AI/BI que las junta |
| Reproducibilidad por terceros | listo · manifiesto, contenedor y plantilla de adopción (`REPRODUCIR.md`) |
| Catálogo de figuras del informe | listo · 37 figuras construidas desde las corridas, verificadas con `make encaje` |
| Comité de revisión | ocho rondas cerradas · la última, con seis profesores externos (`revision/actas/ronda-08.md`) |
| Unity Catalog y DAG de Airflow | listo · propiedades, etiquetas, linaje por nombre de tabla y DAG por fuente |
| Ciclo de vida del contrato | listo · recenso y remediación (`src/dcgov/operacion/enmienda.py`) |
| Informe | V1.4 · aprobado por los tres revisores, con el criterio de evaluación aún en 2 |
| Línea base L3 | rehecha desde los metadatos del DDI · 94 reglas donde antes 0 · **pendiente de volver a medir** |
| Precisión ajustada | **pendiente** · adjudicación manual de una muestra de las detecciones inválidas |
| Segundo caso de estudio (USAFacts) | pendiente |

## Qué falta

El informe V1.4 lo aprueban los tres revisores del comité, y el jurado lo deja en
**4,0 sobre 5 con un solo criterio bloqueante**: la evaluación. Con una frase que
ordena el trabajo que queda: *«el bloqueo que queda no necesita medir L4 ni L5»*.

La **[ronda 8](revision/actas/ronda-08.md)** —seis profesores de ciencia de datos sin
vínculo con el trabajo, tres proponiendo mejoras y tres calificando— es más dura: la
califica en **3,0 / 5** por comunicación y **3,2 / 5** por valor práctico, y **ninguno de
los seis recomienda sustentar hoy**. Lo que encontraron, en una línea: el anexo A promete
reproducir el preregistro íntegro y entregaba sus predicciones y sus parámetros como
encabezados vacíos, porque el guion de construcción descartaba toda tabla de markdown.
Corregido, con una compuerta nueva —`docs/tesis/higiene.py`— que hace fallar la
construcción si el documento lleva `[Completar]`, `[PENDIENTE]`, un párrafo entre
corchetes o un apartado sin contenido. **Sobre la V1.4 entregada encuentra once defectos.**
El documento hay que volver a construirlo, y la compuerta lo rechazará hasta que la portada
tenga los datos del director.

**Lo que cierra el bloqueo**, y no depende de correr nada en Databricks:

1. **Volver a medir L1–L3.** L3 ya está rehecha: toma los metadatos estructurales que
   el DDI declara —tipo, ancho, rango válido y lista de códigos— y el generador nativo
   compila de ahí **94 reglas** donde la versión anterior compilaba **0**
   ([ADR-003, enmienda](docs/adr/ADR-003-compilacion-nativa-y-lineas-base.md), y la
   [enmienda 1 del preregistro](docs/preregistro.md), fechada antes de medir). Falta
   correr `make lineas-base` y actualizar con esas cifras los apartados 5.1 y 7 del
   informe, en una sola pasada.
2. **Adjudicar a mano** una muestra de las detecciones que la función de evaluación
   cuenta como inválidas, y reportar la precisión ajustada. Es la otra mitad del
   criterio 5.
3. **Ampliar el bloque de control**, que hoy tiene 900 casos, 40 de los cuales
   quedaron sin protección por un defecto del instrumento ya corregido.

**Lo que cierra el documento**, y es decisión del autor y de su director:

4. **Una lectura en voz alta de principio a fin.** Es lo que encuentra las frases que
   no cierran, y en seis rondas han aparecido tres.
5. **Portada con director** y **la decisión del título**. El jurado recomienda
   cambiarlo, porque promete observabilidad activa sobre un artefacto que entrega un
   tablero de cuarentena y la acotación vive en la página sesenta. Si el título del
   anteproyecto aprobado es el actual, cambiarlo tiene trámite con su propio plazo.
6. **Ensayo de sustentación**, con la [presentación](docs/presentacion/) delante.
7. **Reescribir el apartado 4.1** en la voz del 7.3 y a la mitad de largo. Es el único
   capítulo donde la asistencia de IA se nota —once apartados consecutivos cerrando con el
   mismo gancho, cinco bloques «El aporte… Su límite…» en serie— y es también donde viven
   la hipótesis retirada que sigue enunciada en presente y cuatro páginas de aparato
   matemático que el apartado 6.5 declara fuera de alcance.

**Lo que queda fuera de la entrega**, declarado como tal y no omitido:

- **Medir L4 y L5**, que son las que ponen a prueba la contribución propia. Están
  implementadas y preregistradas; falta producir el contrato y correrlas.
- **El segundo caso de estudio** (USAFacts), que tendrá su propio preregistro.
- **El catálogo DIVIPOLA**, sin el cual B1, K16 y K18 quedan fuera del experimento.
- **El costo humano de especificar un contrato**, con protocolo cronometrado y
  personas ajenas al proyecto. Es la variable que más le importa a quien tenga que
  decidir si adopta esto, y la que este trabajo dejó fuera.
- **La capa de gobierno**: propietarios, permisos diferenciados sobre Silver y sobre
  la cuarentena, y una ruta de publicación del contrato que exija revisión.

## El comité de revisión

Antes de que el trabajo llegue al jurado lo leen cinco revisores, cada uno desde el sitio por el que más fácil se rompe: la plataforma, el método, la lectura del jurado, el estado de la práctica en la industria y la autoría del texto. Los briefs están en [`revision/comite/`](revision/comite/) y las actas de las seis rondas en [`revision/actas/`](revision/actas/), con la disposición de cada hallazgo: qué se aceptó, qué se discutió y con qué prueba quedó cerrado. Las rondas 2, 4, 5 y 6 encontraron, cada una, defectos que habían introducido las correcciones de la ronda anterior, y es la parte del registro que más dice del ciclo.

`make referencias` ejecuta sobre el informe construido la misma clase de compuerta que el artefacto aplica a las reglas del contrato: toda cita con entrada, toda entrada citada, una sola secuencia alfabética, letras consecutivas por autor y año, y ningún marcador de pendiente. Existe porque la ronda 5 encontró en la bibliografía del informe el mismo modo de fallo que el trabajo denuncia —una cita bien formada y falsa— y la ronda 6 encontró el segundo.


## Reproducibilidad

Todo resultado que aparezca en el informe sale de un target del `Makefile`. Toda aleatoriedad deriva de `GLOBAL_SEED`. Todo ledger lleva checksum SHA-256 y falla al cargarse si fue alterado. Todo contrato cita la huella SHA-256 del documento fuente. El job `determinismo` de CI verifica en cada push que dos ejecuciones limpias producen la misma huella.

Detalles de obtención de datos en [`docs/reproducibilidad.md`](docs/reproducibilidad.md).

## Taxonomía

Los fallos se clasifican por **procedencia de la expectativa**, es decir, por el artefacto del que debe extraerse la regla para poder enunciarla:
- la distribución observada;
- la definición instrumental de la variable;
- un catálogo de autoridad externa;
- la confrontación de dos definiciones del mismo hecho.

De ahí se sigue una predicción falsable: un mecanismo que induce reglas de los datos observados solo alcanza el primer nivel, por principio y no por implementación.

La clasificación distingue dos niveles. Una **forma** es la relación que se vulnera, con criterio explícito de pertenencia, independiente de las columnas. Una **instancia** es la regla concreta y es la unidad que el ledger mide.

No se afirma cobertura del espacio de fallos posibles. Se afirma cierre sobre el plano procedencia × alcance, con las veinte celdas declaradas una a una, y saturación relativa a una fuente documental declarada. `verificar_registro` lo comprueba en CI.

## Licencia

Apache-2.0. Ver `LICENSE`.
