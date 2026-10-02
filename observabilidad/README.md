# Observabilidad

El tablero de dcgov sobre Databricks SQL ([ADR-005](../docs/adr/ADR-005-arquitectura-de-operacion.md)). Seis vistas sobre las dos tablas que escribe cada ejecución del pipeline:

| Vista | Responde |
|---|---|
| `v_estado_actual` | ¿Cómo salió la última carga de cada fuente? |
| `v_tasa_en_el_tiempo` | ¿La tasa de cuarentena sube o baja, y bajo qué versión del contrato? |
| `v_reglas_mas_incumplidas` | ¿Qué reglas se incumplen más, y en qué parte del documento se sustentan? |
| `v_efecto_de_version` | La versión nueva del contrato, ¿detectó más o solo molestó más? |
| `v_cola_de_remediacion` | ¿Qué espera decisión humana en la cuarentena? |
| `v_cobertura_de_columnas` | ¿Qué columnas gobierna el contrato y cuáles quedan sin regla? |

**La versión del contrato es la dimensión central de todas.** Sin ella, un cambio en los datos y un cambio en las reglas producen la misma curva, y la pregunta que el responsable de gobierno necesita responder —cuál de los dos cambió— no tiene respuesta.

## Montarlo

```sql
-- En un editor SQL de Databricks, con los parámetros catalogo y esquema
```

```bash
databricks sql query create --file observabilidad/tablero.sql
```

O sustituye `${catalogo}` y `${esquema}` y pega el archivo en un editor SQL. Las vistas quedan en el mismo esquema que las tablas, de modo que el tablero se construye arrastrándolas.

## De dónde salen los datos

`notebooks/pipeline_bronze_silver.py` escribe en cada ejecución:

- `validaciones`: una fila por ejecución, con las filas de entrada, las conformes, las desviadas, las advertidas y la tasa;
- `incumplimientos`: una fila por regla incumplida, con sus localizadores documentales;
- `<fuente>_cuarentena`: las filas desviadas, con la regla, el mensaje y la versión del contrato.
