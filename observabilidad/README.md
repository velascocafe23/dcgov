# Observabilidad

Dos cosas distintas viven aquí, y conviene no mezclarlas:

- **[`tablero.sql`](tablero.sql)** · la frontera en operación. Lo mira quien responde por los datos: qué pasó con las cargas reales.
- **[`resultados.sql`](resultados.sql)** · los resultados del experimento. Lo mira quien evalúa el trabajo: qué vio cada línea base contra la misma verdad-terreno.

El tablero AI/BI que las junta, en dos páginas, se genera y se publica:

```bash
make publicar-resultados                # las corridas, de ficheros a tablas Delta
make tablero-resultados                 # genera observabilidad/resultados.lvdash.json
make tablero-publicar WAREHOUSE=<id>    # lo crea o lo actualiza en el espacio de trabajo
```

El `.lvdash.json` se **genera** y no se escribe a mano porque lleva el catálogo y el esquema dentro de cada consulta, y el despliegue del bundle no sustituye variables dentro de un fichero de tablero. Para apuntarlo a otra instalación: `make tablero-resultados CATALOGO=mi_catalogo ESQUEMA=gobierno`.

## La frontera en operación

Seis vistas sobre las dos tablas que escribe cada ejecución del pipeline:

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

## Los resultados del experimento

Seis vistas sobre tres tablas que escribe `notebooks/publicar_resultados.py` desde la salida de cada corrida de líneas base:

| Vista | Responde |
|---|---|
| `v_comparativa` | La tabla de la sustentación: qué vio cada línea, por corrida y ledger |
| `v_cobertura_por_aridad` | **La que decide la hipótesis**: cobertura separada por cuántos campos relaciona la instancia |
| `v_matriz_de_cobertura` | Qué fallo concreto ve una herramienta y no ve otra |
| `v_instancias_sin_cubrir` | El hueco, nombrado: lo que hoy entra a Silver por cualquiera de las cinco vías |
| `v_evolucion_de_lineas` | Cómo se movió cada línea entre corridas, dentro del mismo ledger |
| `v_corridas` | Qué midió cada corrida: filas, modelo, huella de la entrada |

**Aquí la dimensión central no es el tiempo: es `ledger_checksum`.** Dos corridas con ledgers distintos midieron contra verdades-terreno distintas, y comparar su recall no es medir dos veces la misma cosa. Toda vista que agrega en el tiempo agrupa también por esa columna, de modo que una serie que cruza de un ledger a otro sale partida en vez de sugerir una mejora que nadie produjo.

Es el mismo criterio que `tablero.sql` aplica a `contrato_version`, aplicado al instrumento en vez de a las reglas.
