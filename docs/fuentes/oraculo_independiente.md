# Oráculo independiente · contraste entre documentos de terceros

Este documento existe por un reproche de validez, y conviene enunciarlo antes que
el resultado. La taxonomía de fallos y las reglas del contrato de dcgov salen del
mismo documento (el DDI del DANE) y las escribe la misma persona. De ahí que una
cobertura alta de L4 admita la lectura de que coincide con el catálogo **por
construcción**: el oráculo que juzga el acierto y el instrumento juzgado tienen el
mismo autor. El propio trabajo lo declara en 5.1.9 y en las conclusiones.

Un oráculo independiente es un documento que declara expectativas sobre las mismas
variables y que **no escribió el autor**. Si una expectativa sale de ahí, su
cumplimiento o su incumplimiento no es atribuible a quien construyó el artefacto.

Lo que sigue es el contraste de los tres documentos, variable por variable. El
lado del DDI se deriva del fichero versionado en esta carpeta y se comprueba en
`tests/test_oraculo.py`; el lado de los otros dos se cotejó carácter por carácter
contra los PDF versionados el 7 de octubre de 2026, como dice la sección de estado.

## Los documentos

| | D1 | D2 | D3 |
|---|---|---|---|
| Documento | DDI `COL-DANE-EEVV-2023` | Manual de usuarios RUAF-ND | Metodología EEVV |
| Publica | DANE, Dirección de Censos y Demografía | Ministerio de Salud y Protección Social | DANE, DCD |
| Versión | codeBook v1.2.2 | V3.0, junio de 2026 | septiembre de 2022 |
| Describe | las variables **publicadas** | las variables **capturadas** | el proceso de producción |
| Autor es el de la tesis | no | no | no |

**D1 y D2 no describen las mismas variables, y esa es la primera cosa que hay que
entender para no usar el contraste al revés.** El RUAF-ND valida la captura y
declara valores continuos: el peso en gramos, la talla en centímetros, la
gestación en semanas, la edad en años. El DDI describe el fichero publicado, donde
esas mismas magnitudes llegan **agrupadas en bandas**: `peso_nac` trae nueve
categorías, de «Menos de 1.000» a «4.000 y más», y `t_ges` trae cinco, de «Menos
de 22» a «De 42 y más». Aplicar un rango del RUAF-ND como dominio de la variable
publicada sería un error de tipo: son la variable de origen y su derivada.

Donde el contraste sí vale es en tres sitios: cuando el dominio del DDI es
discreto y el del RUAF-ND también (`numconsul`, `apgar1`, `apgar2`, `n_hijosv`);
cuando las bandas del DDI tienen que **cubrir exactamente** el soporte que el
RUAF-ND declara (`edad_madre`, `t_ges`); y cuando el DDI **no declara dominio
alguno** y el RUAF-ND sí (`n_emb`, `edad_padre`).

## 1 · Corroboración: dos documentos independientes dicen lo mismo

| Variable | D1 · el DDI publicado | D2 · el RUAF-ND capturado | Veredicto |
|---|---|---|---|
| `numconsul` V1793 | 27 categorías: `00`–`25` y `99` = sin información | var. 13 · «Permite ingresar valores numéricos entre 0 y 25.» | **coincidencia exacta** |
| `apgar1` V1796 | 11 categorías: `01`–`10` y `99` | var. 16 · «…el resultado de la sumatoria de los criterios en un rango de 1 a 10.» | **coincidencia exacta** |
| `apgar2` V1797 | 11 categorías: `01`–`10` y `99` | var. 16 (misma variable de captura) | **coincidencia exacta** |
| `edad_madre` V1801 | bandas de `De 10-14 Años` a `De 50-54 Años`, soporte 10–54 | var. 24 · «…en un rango de edad entre los 10 y los 54 años.» | **coincidencia exacta del soporte** |
| `t_ges` V1791 | bandas `Menos de 22`, `De 22 a 27`, `De 28 a 37`, `De 38 a 41`, `De 42 y más` | var. 12 · «Permite registrar el dato en un rango entre la semana 20 y la 43.» | consistente: las bandas abiertas absorben 20–21 y 42–43 |

Esto no es un hallazgo espectacular y es lo que más peso tiene. Un dominio que
dos documentos de dos entidades distintas declaran igual deja de depender del
juicio del autor: la instancia de fallo que lo use tiene procedencia doble, y la
objeción de circularidad no se le aplica.

## 2 · Hueco que el DDI deja y el oráculo llena

El inventario de saturación de esta carpeta ya había encontrado el hueco:

> Cuatro variables (`ultcurmad`, `edad_padre`, `ultcurpad`, `n_emb`) se documentan
> solo por su código de faltante. El DDI no declara su rango válido.

El RUAF-ND declara el rango de **dos de las cuatro**:

| Variable | D1 · el DDI | D2 · el RUAF-ND | Qué cambia |
|---|---|---|---|
| `n_emb` V1811 | **solo** `99` = sin información. Ningún dominio. | var. 31 · «Permite ingresar valores entre 1 y 24» | `B8_hijos_vs_embarazos` cita hoy `var V1811 n_emb`, y V1811 **no declara nada** sobre su dominio: el localizador existe y la definición que lo fundaría, no. Con el RUAF-ND, `n_emb` tiene por primera vez un dominio citable. |
| `edad_padre` V1814 | solo `999`. El inventario la dejó sin instancia por eso. | var. 34 · «Este campo permite ingresar valores numéricos mayor o igual a 12.» | Habilita una instancia de dominio sobre `edad_padre`, que estaba descartada por falta de fuente y no por falta de expectativa. |

`ultcurmad` y `ultcurpad` siguen sin cubrir: el RUAF-ND describe sus variables
26 y 35 pero no se transcribió de ellas un rango citable.

## 3 · Conflicto: los dos documentos no dicen lo mismo

Uno, y es el que más interesa.

| Variable | D1 · el DDI publicado | D2 · el RUAF-ND capturado |
|---|---|---|
| `n_hijosv` V1809 | 23 categorías: `1` = 1 hijo … **`20` = 20 hijos, `21` = 21 hijos, `22` = 22 hijos**, y `99` | var. 29 · «Debe ser mayor o igual 1 y menor a 20.» |

El DDI publica tres categorías (20, 21 y 22 hijos nacidos vivos) que el sistema
de captura declara que no admite. Las lecturas posibles son tres y no son
equivalentes:

1. el fichero de 2023 **contiene** registros con 20 o más, y entonces la regla de
 captura no se aplicó a esos registros o se aplicó más laxa en 2023;
2. el fichero no los contiene y la lista de categorías del DDI es **declarada** y
 no observada, más ancha que el dato;
3. la cota del RUAF-ND cambió dentro de la versión 2.0 entre 2023 y 2025.

**Una sola consulta distingue la primera de las otras dos**, y de ahí sale la
predicción P9 que la Enmienda 3 del preregistro registra. Lo que importa para la
tesis es que la pregunta no la formula el autor a partir de su propia taxonomía:
la formula el desacuerdo entre dos documentos que él no escribió.

## 4 · Lo que el oráculo da a las instancias sin fuente

Cuatro de las diecisiete instancias multicampo de la taxonomía no tienen fuente
documental, y son las que la objeción de circularidad golpea más fuerte. El
contraste cubre una:

| Instancia | Campos | Estado antes | Con el oráculo |
|---|---|---|---|
| `B4_peso_vs_gestacion` | `t_ges`, `peso_nac` | sin fuente | **cubierta por D3.** Metodología EEVV §2.3.8.1: «El validador permite hacer cruces de valores lógicos relacionando variables como peso, talla del recién nacido, con tiempo de gestación, que tienen unos rangos válidos». Es el cruce exacto, declarado por el productor. |
| (nueva) talla × gestación | `t_ges`, `talla_nac` | descartada: «hereda la falta de fuente de B4» | **habilitada por D3**, que nombra la talla junto al peso en el mismo cruce. |
| `B5_controles_vs_gestacion` | `t_ges`, `numconsul` | sin fuente | sigue sin fuente del **cruce**. D2 declara los dos dominios por separado y ninguna relación entre ellos. |
| `B7_paridad_vs_edad` | `edad_madre`, `n_hijosv` | sin fuente | sigue sin fuente del **cruce**. D2 declara los dos dominios y ninguna relación. |
| `B10_apgar_caida_implausible` | `apgar1`, `apgar2` | sin fuente | sigue sin fuente del **cruce**. D2 declara el dominio común y nada sobre la caída entre el minuto y los cinco minutos. |
| `B30_fecha_anterior_con_hijo_unico` | `n_hijosv`, `fecha_nacm` | fuente en D1 | **corroborada por D2**: var. 30 · «Este dato solo se registra si en la variable número de hijos nacidos vivos es mayor a 1.» Procedencia doble, y es el único cruce entre campos que el RUAF-ND declara literalmente. |

Las tres que siguen sin cubrir se dejan así a propósito. Estirar una cita de
dominio para que parezca una cita de relación es el defecto que la compuerta de
procedencia existe para impedir, y el episodio B8 (una regla con procedencia
válida que los datos refutaron)  ya costó la lección de que una cita no hace cierta
una regla.

## 5 · Estado: documentos versionados y citas cotejadas

Los dos documentos están en esta carpeta desde el 7 de octubre de 2026, con las
huellas que el inventario de [`README.md`](README.md) registra, y las nueve citas de
las secciones 1 a 4 se cotejaron ese mismo día **carácter por carácter** contra el
texto extraído de cada PDF (`pdftotext`, orden de lectura sin disposición), con la
misma normalización que usa la compuerta de procedencia (`_cita_en_documento`:
minúsculas, sin acentos ni puntuación, tolerancia de formato y ninguna de
contenido). Las nueve aparecen literalmente: `numconsul` var. 13, `apgar1` var. 16,
`edad_madre` var. 24, `t_ges` var. 12, `n_emb` var. 31, `edad_padre` var. 34,
`n_hijosv` var. 29 y `fecha_nacm` var. 30 en el manual del RUAF-ND V3.0, y el cruce
de peso y talla con gestación en §2.3.8.1 de la metodología.

Dos cosas que el cotejo añadió y conviene anotar. La primera: el texto del manual
es una tabla de tres columnas (variable, descripción, validación), y una extracción
con disposición de página (`-layout`) entrelaza las columnas y parte las frases;
el cotejo se hace sobre el orden de lectura, y así debe hacerlo también quien
entregue el manual a un modelo. La segunda: la var. 30 añade, tras la frase citada,
«el formato es aaaa-mm-dd», que es el formato de **captura** de la fecha del hijo
anterior; el formato del fichero publicado no lo declara ningún documento y se
comprueba sobre el dato.

Lo que queda para que esto sea fuente registrada es el paso 3 de la campaña
(bloque B4): registrar en la taxonomía las fuentes de las secciones 2 y 4 y las dos
instancias nuevas, cada una por el camino normal: propuesta, censo, revisión. Y,
por la Enmienda 4, entregar el manual al modelo como segundo documento con
localizadores propios, cuando esa fase se preinscriba.

## 6 · La independencia que esto da, y la que no

Da que el **dominio** de varias variables y el **cruce** peso/talla × gestación
dejan de depender del juicio del autor. Eso responde a la objeción allí donde se
aplica a esas instancias.

No da independencia del oráculo **completo**. La verdad-terreno del experimento es
el plan de inyección, que se deriva de los predicados de la taxonomía; mientras una
instancia la formule el autor, la corrupción que la prueba también. El oráculo
independiente reduce la superficie de la objeción, no la elimina, y la única forma
de eliminarla es que **todo** predicado evaluado salga de un documento ajeno, lo
que con los tres documentos disponibles hoy no alcanza: ninguno publica una malla
de validación agrupada, y el RUAF-ND declara un solo cruce entre campos.

La vía que sí la eliminaría, y que queda como trabajo pendiente, es conseguir del
DANE el instrumento de edición y validación que su propia metodología declara en
§2.4.5 y describe en §2.3.8.1 sin publicarlo. Ese documento es, por su propia
descripción, una malla de validación escrita por el productor del dato.
