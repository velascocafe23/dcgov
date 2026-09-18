# Anexo · Protocolo de reproducibilidad

Este anexo documenta las condiciones bajo las cuales los resultados reportados en el presente trabajo pueden ser reproducidos por un tercero. Está redactado para incorporarse como anexo de la monografía y como sección de disponibilidad de datos y código del artículo derivado.

## Disponibilidad del artefacto

El código fuente del framework, los guiones de experimentación y los archivos de configuración se encuentran disponibles bajo licencia Apache-2.0 en el repositorio público del proyecto. La versión exacta empleada para producir los resultados reportados queda identificada mediante una etiqueta de versión y un identificador de objeto digital (DOI) asignado por Zenodo en el momento del depósito.

## Requisitos de entorno

La reproducción del resultado principal requiere Python en versión 3.9 o superior y no exige acceso a plataforma en la nube alguna. Las dependencias se instalan de forma automática mediante el objetivo `make install`, que construye un entorno virtual aislado e instala la distribución en modo editable. La reproducción de las líneas base ejecutadas sobre la plataforma Databricks requiere adicionalmente credenciales de un espacio de trabajo con Unity Catalog habilitado, y se instala mediante el objetivo `make install-databricks`.

## Obtención de los datos

El corpus primario corresponde a los microdatos de Estadísticas Vitales, componente de Nacimientos, correspondientes al año 2023, publicados por el Departamento Administrativo Nacional de Estadística (DANE) en su Archivo Nacional de Datos, catálogo 843. El archivo se obtiene en formato SPSS (`.sav`) y debe depositarse en el directorio `data/raw/` con el nombre `eevv_nacimientos_2023.sav`. Los datos crudos no se versionan en el repositorio, en atención tanto a su volumen como a las condiciones de uso establecidas por la fuente.

Se advierte una restricción técnica documentada: la biblioteca `pyreadstat`, empleada para la lectura del formato SPSS, requiere Python 3.10 o superior a partir de su versión 1.3 y no declara esa exigencia en sus metadatos. El archivo de configuración del proyecto la resuelve mediante marcadores de entorno, de modo que en Python 3.9 se instala la última versión compatible y en versiones posteriores la vigente, sin intervención de quien reproduce (ADR-000, enmienda del 2026-09-18). Se documenta asimismo que las exportaciones en formato SPSS y JSON del portal no incorporan las etiquetas de valor de las variables, las cuales deben obtenerse de la exportación en formato DDI XML.

## Procedimiento de reproducción

La reproducción se ejecuta mediante tres órdenes sucesivas. La primera, `make test`, verifica la integridad de la implementación mediante la suite de pruebas automatizadas. La segunda, `make demo`, ejecuta una versión reducida y autocontenida del instrumento de medición sobre un corpus sintético, sin requerir descarga alguna, y permite verificar en menos de un minuto que el arnés experimental opera correctamente. La tercera, `make reproduce-eevv`, prepara los microdatos y ejecuta el plan de inyección completo, previa disponibilidad del archivo fuente. La preparación verifica el SHA-256 del archivo, comprueba que todo campo nombrado por la taxonomía exista en él, censa las violaciones ya presentes en los datos oficiales y selecciona el bloque de registros legítimos que ninguna regla debe marcar.

## Régimen de determinismo

La totalidad de los procesos estocásticos del proyecto —muestreo estratificado, selección de registros para corrupción y elección de valores sustitutos— deriva de una semilla maestra única mediante una función de derivación determinista. Cada etapa recibe un generador aislado, de modo que la modificación de una etapa no altera el comportamiento de las restantes. La derivación emplea una función de resumen criptográfico en lugar de la función de dispersión nativa del lenguaje, la cual está aleatorizada por proceso y comprometería la estabilidad entre ejecuciones.

## Integridad de la verdad-terreno

Cada corrupción introducida en el corpus queda registrada en un ledger que documenta el registro afectado, la columna, el tipo de fallo conforme a la taxonomía, el valor original y el valor sustituido. El ledger incorpora además el bloque de registros legítimos pero infrecuentes que operan como verdad-negativa, respecto de los cuales toda detección constituye un falso positivo. El archivo se acompaña de un resumen criptográfico SHA-256 que se verifica en cada carga: la alteración del ledger produce un error explícito en lugar de métricas silenciosamente incorrectas.

## Comparabilidad de las líneas base

Todas las herramientas evaluadas se miden mediante una única función de evaluación, sobre el mismo corpus y contra el mismo ledger. El acierto se contabiliza a nivel de celda, entendida como el par ordenado de identificador de registro y nombre de columna, de manera que la detección del registro correcto por una columna distinta de la corrompida no se contabiliza como acierto. Los identificadores de registro se normalizan a representación textual antes de la comparación, en tanto las distintas herramientas los emiten en formatos numéricos heterogéneos según la vía de exportación empleada. Esta normalización previene diferencias de medición atribuibles al formato de intercambio y no al desempeño de la herramienta.

## Verificación continua

El repositorio incorpora un flujo de integración continua que, ante cada modificación, ejecuta la suite de pruebas sobre tres versiones del intérprete, verifica el cumplimiento de un umbral mínimo de cobertura y ejecuta el experimento de demostración en dos entornos limpios e independientes, comparando los resúmenes criptográficos resultantes. La divergencia entre ambas ejecuciones interrumpe el flujo, lo que garantiza que la pérdida de determinismo se detecte en el momento en que se introduce y no en la fase de redacción de resultados.
