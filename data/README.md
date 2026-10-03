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
