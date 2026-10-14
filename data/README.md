# Datos

**El contenido de esta carpeta no se versiona.** `data/` está en `.gitignore`.
Aquí solo viven este README y los checksums.

## Obtención

### EEVV Nacimientos 2023

1. Ficha del estudio: https://microdatos.dane.gov.co/index.php/catalog/843
2. Pestaña *Obtener Microdatos*, archivo `BD-EEVV-Nacimientos-2023` (ZIP, 32,66 MB).
   Requiere registro con correo.
3. Descomprimir en `data/raw/`. El ZIP contiene `.csv`, `.dta` y `.sav`.
4. Verificar la integridad antes de usarlo:

```bash
sha256sum -c data/raw/CHECKSUMS.txt
```

| Archivo | SHA-256 | Registros | Variables |
|---|---|---|---|
| `BD-EEVV-Nacimientos-2023.sav` | `e6db2a924c88d5b5a01f94714cabb0089eb9ac8e7aa7339e50ab5c154ff9da39` | 515.549 | 39 |

Fecha de descarga: 2026-09-02. Archivo fechado por el productor el 2025-01-15.

### EEVV Defunciones no fetales 2023 (segundo caso de estudio)

Misma ficha (catálogo 843), archivo `BD-EEVV-Defunciones-2023`. El ZIP trae
`nofetal2023` y `fetal2023` en `.csv`, `.dta` y `.sav`; el proyecto usa solo el
`.sav` de las no fetales, con el nombre con que el DANE lo distribuye:

| Archivo | SHA-256 | Registros | Variables |
|---|---|---|---|
| `BD-EEVV-Defuncionesnofetales-2023.sav` | `9d4d59056c3367a4e36572d8c1b46365aeae04d776c1a3b18878186d6467baa2` | 268.411 | 59 |

Fecha de descarga: 2026-10-14. La huella está también en
`experiments/eevv_defunciones_2023/config.yaml`, que es donde `prepare` la lee.

### DIVIPOLA (catálogo de departamentos y municipios)

El segundo caso sí cuenta con el catálogo oficial, que el primero no tuvo (allí
B1 quedó fuera del experimento). Se descargó del geoportal del DANE el
2026-10-14 y se transforma con `scripts/divipola_desde_dane.py` a la forma de
dos columnas que `cargar_contexto` lee:

| Archivo | SHA-256 | Contenido |
|---|---|---|
| `divipola_dane_original.csv` (DANE: `DIVIPOLA-_Códigos_municipios_20261014.csv`) | `8da58b8abaabad77f7e7c55c3e6de161d37097096263ecbd274547432b8eede0` | 1.122 municipios, 33 departamentos, con nombre, tipo y coordenadas |
| `divipola.csv` | `c05b8b6433a0a68a6ae11e25123b3ccf22bbbb8463e02df992a7f4a7037bbf0d` | `cod_dpto`, `cod_munic`: 1.122 pares |

Los 1.111 pares departamento-municipio observados en las defunciones de 2023
están todos en el catálogo. Con él, el ledger del segundo caso tiene checksum
`6c25167e9e2c85cdc0f55b221ba5981851ddbe7f2468e0cb1be73342f1b92fe5`.

La documentación instrumental correspondiente está en
[`docs/fuentes/`](../docs/fuentes/README.md) y sí se versiona.

## Qué sí se publica, y qué se le quita antes

La verdad-terreno de la corrida —el ledger— **se versiona en cuanto se exporte**
(`make exportar-recalculo`, una vez, en la máquina con los microdatos), en
[`docs/resultados/recalculo/`](../docs/resultados/recalculo/README.md), y sin
las dos columnas que transcriben celdas de este archivo: `original_value` e
`injected_value`. Sin ellas, un tercero recalcula todas las cifras publicadas
sin descargar nada; con ellas, el fichero redistribuiría microdato obtenido bajo
registro. Las seis columnas que quedan no vienen de la fuente: `row_id` es el
índice posicional que asigna este proyecto y las demás salen del plan de
inyección y del registro de la taxonomía. El argumento columna por columna está
en `COLUMNAS_DE_MICRODATO` (`src/dcgov/injection/ledger.py`) y hay una prueba
que falla si una de las dos prohibidas vuelve a colarse.

## Nota sobre nombres de columna

Las columnas del archivo vienen en **minúscula** (`peso_nac`, `t_ges`,
`cod_dpto`). La documentación las presenta en mayúscula. El registro de la
taxonomía declara los nombres tal como vienen en la fuente.
