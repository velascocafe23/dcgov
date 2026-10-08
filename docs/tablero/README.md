# El tablero, para quien no tiene el espacio de trabajo

`index.html` es el tablero de resultados en una sola página autocontenida: las dos
páginas del tablero AI/BI de `observabilidad/` (los resultados del experimento y la
frontera Bronze–Silver en operación), con los mismos widgets y en el mismo orden,
construidas desde los ficheros versionados en `docs/resultados/`. Se regenera con:

```bash
make tablero-estatico        # escribe docs/tablero/index.html
```

Ninguna cifra está escrita a mano: las tablas salen de `comparativa.csv`,
`por_instancia_*.csv`, `notas.json`, `adjudicacion/precision_ajustada.csv` y
`operacion/*`; las figuras son las del catálogo (`make catalogo`), que salen de los
mismos ficheros.

`capturas/` trae las dos páginas a pantalla completa (`resultados.png`,
`operacion.png`), para el usuario final que solo quiere ver el resultado.

Lo que esta versión no puede mostrar y el tablero real sí: la serie de la tasa de
cuarentena en el tiempo. Hay una sola ejecución de la frontera versionada (la
demostración con Spark y DQX del 2 de octubre de 2026), y una serie de un punto no
es una serie. El tablero real se publica con `make publicar-resultados` y
`make tablero-publicar WAREHOUSE=<id>` en un espacio de trabajo de Databricks; sus
capturas, cuando existan, van en esta misma carpeta como `databricks-*.png`.
