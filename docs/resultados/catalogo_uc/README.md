# Verificación del reflejo del contrato en Unity Catalog

`verificacion.json` es la salida de `notebooks/verificar_catalogo.py` (`make verificar-catalogo`),
ejecutada el 14 de octubre de 2026 en el espacio de trabajo `az_dbk_sva` después de la corrida del
pipeline Bronze → Silver del 8 de octubre con el contrato de L4, versión 1.0.0.

Lee de vuelta del catálogo real, sin confiar en lo que el código dice que escribió:

| Comprobación | Resultado |
|---|---|
| Propiedades `dcgov.*` de Silver (contrato, versión, huella, ejecución) | iguales al contrato aplicado |
| Propiedades `dcgov.*` de la cuarentena | iguales al contrato aplicado |
| Etiqueta `dcgov_reglas` en las columnas que el contrato gobierna | 39 de 39, sin faltantes ni sobrantes |
| Linaje de tablas Bronze → Silver y Bronze → cuarentena | presente |
| Linaje de columnas desde Bronze en las columnas gobernadas | 39 de 39 |

El linaje se leyó de la API `lineage-tracking` del espacio de trabajo porque la cuenta no tiene
`USE SCHEMA` sobre `system.access`; el informe lo declara en el campo `fuente` de cada comprobación.
