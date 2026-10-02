# Orquestación

Un DAG de Airflow por fuente, con las cuatro tareas que fija [ADR-005](../docs/adr/ADR-005-arquitectura-de-operacion.md):

```
detectar carga ──> validar contrato ──> ejecutar en Databricks ──> publicar métricas
                        │                                                │
                   detiene el DAG                               alerta si la tasa de
                   si el contrato                               cuarentena supera
                   no es válido                                 el umbral de la fuente
```

El DAG no transforma datos: invoca el trabajo de Databricks que lo hace (`notebooks/pipeline_bronze_silver.py`, desplegado por el bundle). La unidad de ejecución sigue siendo el Lakehouse.

**La validación del contrato va antes de tocar los datos.** Un contrato con una regla sin procedencia no gobierna una carga, y el DAG falla ahí en lugar de escribir en Silver. La versión y la huella del contrato se fijan en esa tarea y acompañan a toda la ejecución, de modo que una carga nunca se valida con dos versiones distintas.

## Variables de entorno

| Variable | Para qué | Por defecto |
|---|---|---|
| `DCGOV_FUENTE` | Nombre de la fuente; da nombre al DAG y a las tablas | `eevv_2023` |
| `DCGOV_VOLUMEN` | Volumen de Unity Catalog con el contrato y la carga | `/Volumes/az_dbk_sva/dcgov/eevv` |
| `DCGOV_CONEXION_DATABRICKS` | Conexión de Airflow al workspace | `databricks_default` |
| `DCGOV_JOB_PIPELINE` | Id del job; si falta, se busca por nombre | *(vacío)* |
| `DCGOV_WAREHOUSE_ID` | SQL Warehouse para leer las métricas | *(requerido)* |
| `DCGOV_UMBRAL_CUARENTENA` | Tasa a partir de la cual se alerta | `0.05` |

## Para otra fuente

Copia el DAG, cambia `DCGOV_FUENTE` y apunta `CONTRATO` al contrato de esa fuente. Nada más del DAG depende del dominio: las tablas se derivan del nombre de la fuente y las reglas vienen del contrato.

## Requisitos

```bash
pip install "apache-airflow-providers-databricks>=6"
```
