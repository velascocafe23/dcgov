# Cómo se ejecutó la adjudicación, y qué no se puede repetir de ella

La ronda 10 del comité señaló que `acuerdo.json` registra el acuerdo y la
resolución, pero no con qué modelos, con qué encargo ni con qué grado de
independencia se adjudicaron las fichas. Esto es lo que hubo.

## Quiénes

Dos agentes de modelo de lenguaje de la familia Claude (Anthropic), ejecutados el
8 de octubre de 2026 en una sesión de trabajo de Claude Code dirigida por el
autor. La sesión estaba configurada con el identificador de modelo
`claude-fable-5-1`; el modelo que sirvió cada turno puede diferir del
configurado y no quedó registrado por separado. **No fueron personas.** Son de
la misma familia que el modelo proponente de L2, L4 y L5 (`databricks-claude-sonnet-4-5`
a través de Databricks), y el informe lo declara como amenaza en 7.3.

- **Primer adjudicador.** El asistente de la sesión, que ya había trabajado sobre
  el repositorio. Recibió `docs/adjudicacion.md`, las cuatro fichas en blanco
  (`ficha_L1.csv`, `ficha_L2.csv`, `ficha_L4.csv`, `ficha_L5.csv`), el DDI
  (`docs/fuentes/COL-DANE-EEVV-2023.xml`), el manual RUAF-ND (`docs/fuentes/MINSALUD-RUAF-ND.nacimientos.txt`), las reglas de cada
  corrida (`docs/resultados/sesion10/*/reglas_*.yaml` y el contrato de L4) y un
  evaluador que ejecuta la regla candidata sobre la fila de la ficha. Escribió
  `veredicto` y `nota` en cada ficha; es el commit `b31dcec`.
- **Segundo adjudicador.** Un agente nuevo, lanzado desde la misma sesión con un
  encargo propio, que recibió el mismo material y **copias de las fichas con la
  columna `veredicto` vacía**, sin acceso a los veredictos ni a las notas del
  primero. Devolvió sus veredictos como `veredictos_L*.json` (con su nota por
  caso), y `acuerdo.json` los compara con la ficha del primero.

## Qué no quedó registrado

El texto literal del encargo del segundo adjudicador no se conservó: la sesión
se compactó antes de versionarlo, y reconstruirlo de memoria sería presentar
como registro lo que no lo es. Lo que sí se puede afirmar es lo que recibió (la
lista de arriba), el vocabulario que debía usar (los cuatro veredictos del
protocolo), que no vio al primero, y que cada veredicto suyo lleva la nota que
lo sostiene. Una repetición del protocolo con otro modelo, u otra persona, no
reproduce estos veredictos: los rehace, y `acuerdo.json` es la medida que
permite compararlos.

## Los 14 desacuerdos

Todos en L5, todos sobre filas limpias sin anotación del ledger, todos sobre la
familia de reglas hijos × embarazos × fecha del hijo anterior (9 en `fecha_nacm`,
5 en `n_hijosv`). El primero los juzgó `nativa` (violación real del fichero
oficial); el segundo, `falso_positivo` (la regla exige lo que el manual no
exige: la regla R30 del manual es una condición de habilitación, no una
obligación). El autor los resolvió a favor del segundo, es decir, en contra de
la línea comparadora. Con la lectura del primero, la precisión ajustada de L5
sería 0,603 (IC 95 % de 0,574 a 0,639) en vez de 0,556 (0,536 a 0,586); el
intervalo de L4 (0,975 a 1,000) no se toca en ningún caso.

## Lo que la adjudicación de L4 es y no es

De las 857 detecciones inválidas de L4, 817 caen en filas que otra instancia
corrompió: ahí la atribución a la columna gemela de una regla de dos columnas se
verifica por programa y los 30 veredictos `atribucion` de la muestra son
mecánicos. Las 40 restantes, sobre 20 filas limpias (`sin_anotacion` en
`ficha_L4.csv.meta.json`), son el único lugar donde cabría un falso positivo
auténtico; la muestra adjudicó una (`nativa`). Aun si las 40 fueran falsos
positivos, la precisión por fila sería 3.783/3.823 = 0,990. Adjudicar esas 40
completas, y someter las 297 fichas a un lector humano ajeno al trabajo, es lo
que el informe deja como trabajo pendiente.
