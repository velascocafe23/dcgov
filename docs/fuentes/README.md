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

### El oráculo independiente · versionado el 7 de octubre de 2026

Dos documentos que la **Enmienda 3** del preregistro incorpora como fuente de
procedencia. El contraste de los tres documentos, variable por variable, está en
[`oraculo_independiente.md`](oraculo_independiente.md); sus nueve citas se
cotejaron contra estos ficheros el día que se versionaron.

| Fichero | SHA-256 | Fecha de consulta |
|---|---|---|
| `MINSALUD-RUAF-ND.pdf` | `f46f476e2d9e1173db24e4666344b9f7ca07933de7ea9ff20718720a49709f40` | 2026-10-07 |
| `DANE-EEVV-Metodologia.pdf` | `d7693b75e3464169a61848e191854dd9e695f2f3e580a62f1be9b8b1e2fa8edb` | 2026-10-07 |

| Fichero esperado | Documento | Origen |
|---|---|---|
| `MINSALUD-RUAF-ND.pdf` | Manual de usuarios del aplicativo web Registro Único de Afiliados, módulo de nacimientos y defunciones, RUAF-NDv2. Ministerio de Salud y Protección Social, **V3.0, junio de 2026**. | https://www.minsalud.gov.co/sites/rid/Lists/BibliotecaDigital/RIDE/VS/ED/GCFI/manual-usuario-ruafnd.pdf |
| `DANE-EEVV-Metodologia.pdf` | Metodología general de Estadísticas Vitales. DANE, Dirección de Censos y Demografía, septiembre de 2022. | https://bibliotecadoctecnica.dane.gov.co/static/documentos/DCD/EEVV/EEVV_Metodolog%C3%ADa.pdf |

Por qué importan, y en una línea cada uno. El manual del RUAF-ND declara los
rangos de la **captura** (y con ellos el dominio de `n_emb` y de `edad_padre`, que
el DDI no declara)  y el único cruce entre campos que un documento del productor
enuncia literalmente. La metodología declara en §2.3.8.1 el cruce de peso y talla
con el tiempo de gestación, que es la fuente que a `B4` le faltaba.

Las citas están verificadas contra el texto extraído de cada PDF con la misma
normalización que la compuerta de procedencia; `tests/test_oraculo.py` fija el
lado del DDI y comprueba que los dos ficheros están aquí con la huella declarada.

Localizador: **el número de variable**, impreso en el documento, y no la página.
Dos lecturas del mismo PDF devolvieron páginas distintas para `numconsul` y para
`peso_nac`.

## Vigencia

Si el DANE republica los microdatos o actualiza el DDI, la fundamentación de los
contratos cambia. El campo `version` de cada `Fuente` registra la versión
consultada precisamente para que esa divergencia sea detectable y no silenciosa.
