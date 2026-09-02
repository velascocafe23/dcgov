# Fuentes documentales

Documentación instrumental de las fuentes de datos empleadas. Estos archivos no
son artefactos generados por el proyecto: son documentos publicados por terceros
y se versionan porque constituyen la evidencia de procedencia de los contratos.

Cada instancia de la taxonomía declara un `Fuente` con documento, versión,
localizador y fecha de consulta. Los localizadores refieren a los archivos de
esta carpeta. Sin ellos, la afirmación de saturación documental no es
verificable por un tercero.

## Inventario

### `COL-DANE-EEVV-2023.xml`

Metadatos DDI (codeBook v1.2.2) del Archivo Nacional de Datos del DANE para la
operación Estadísticas Vitales 2023.

| | |
|---|---|
| Origen | https://microdatos.dane.gov.co/index.php/catalog/843 |
| Identificador | `COL-DANE-EEVV-2023` |
| Productor | Dirección de Censos y Demografía (DCD), DANE |
| Fecha del metadato | 2025-09-12 |
| Última modificación de la ficha | 2025-09-16 |
| Fecha de consulta | 2026-09-02 |
| Ficheros descritos | F35 `nac2023` (39 variables), F38 `nofetal2023`, F39 `fetal2023` |

El proyecto emplea únicamente el fichero **F35**, correspondiente a nacimientos.

Contiene, por variable: etiqueta, universo, unidad de respuesta y el conjunto de
categorías con sus valores y significados. Es la única fuente de semántica
disponible: el archivo `.sav` distribuido junto a estos metadatos **no incorpora
etiquetas de valor**, de modo que los códigos carecen de significado dentro del
artefacto de datos.

Advertencias sobre el documento, verificadas al parsearlo:

- Los bloques `qstn` aparecen desalineados respecto de la variable que los
  contiene y arrastran el texto de la pregunta precedente. No se usan como
  localizador; se emplean `labl` y `catgry`, que sí son consistentes.
- La variable `idclasadmi` declara una categoría malformada, un código `"` sin
  etiqueta. La documentación autoritativa tiene su propio defecto de calidad.
- `cod_munic` enumera 536 códigos sin etiqueta y sin relación declarada con
  `cod_dpto`. El documento remite a DIVIPOLA sin incluirlo, lo que confirma que
  la validación del par territorial requiere un catálogo externo.

## Vigencia

Si el DANE republica los microdatos o actualiza el DDI, la fundamentación de los
contratos cambia. El campo `version` de cada `Fuente` registra la versión
consultada precisamente para que esa divergencia sea detectable y no silenciosa.
