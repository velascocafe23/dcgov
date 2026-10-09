# La entrega, pieza por pieza

Lo que se entrega con la tesis, dónde está cada cosa y cómo se comprueba. Todo
está en el repositorio en la versión `v1.9.0`, publicada como [release en GitHub](https://github.com/velascocafe23/dcgov/releases/tag/v1.9.0)
con el informe en Word y PDF y el paquete de entrega en dos partes,
`dcgov-1.9.0-entrega.zip` y `dcgov-1.9.0-codigo.zip` (`make entrega`), que
descomprimidas en el mismo sitio dejan las seis piezas en carpetas numeradas con un índice; nada de lo que
sigue requiere los microdatos del DANE salvo donde se dice.

| # | Pieza | Dónde | Cómo se comprueba |
|---|---|---|---|
| 1 | **Documento final** | `docs/tesis/Informe_Final_MCD_UPB_Velasco_V1_9.docx` y `.pdf` (173 páginas, 51 figuras, anexos A, B y C; las Figuras 43 a 51 son capturas del artefacto en uso) | la versión entregada es la firmada por el autor en Word; `sh docs/tesis/construir.sh V1_9 <dir>` reconstruye la misma, sin firma, desde `informe.md` y pasa sus compuertas (higiene, cotejo, espaciado, listas, bibliografía, tabla de contenido) |
| 2 | **Código** | este repositorio, etiqueta `v1.9.0`; `CITATION.cff`; paquete `dcgov` 1.9.0 | `make reproducir`: pruebas, demostraciones, banco adversario, validación de contratos, verificación contra el manifiesto y recálculo de las 806 cifras del capítulo 7 |
| 3 | **Tablero de resultados** | el AI/BI de Databricks (`observabilidad/`, `make tablero-publicar`; capturas del tablero publicado en `docs/tablero/capturas/databricks-*.png`) y su versión autocontenida con capturas (`docs/tablero/index.html`, `docs/tablero/capturas/`) | `make tablero-estatico`; las cifras salen de `docs/resultados/` |
| 4 | **Artefacto para cargar datos nuevos con su documentación** | la guía paso a paso sobre un caso corrido, `docs/adopcion.md`; el taller del portal (`docs/portal/index.html`); `make adopcion-preparar` y `make adopcion`; `plantilla/` | `docs/resultados/adopcion/` trae las tres corridas con su entrada, su acta y su contrato validado |
| 5 | **Mesa de gobierno** (¿este dato está bien o no?) | `docs/portal/gobierno.html` y `dcgov remediar`; `docs/gobierno.md` | `tests/test_gobierno.py`, de extremo a extremo sobre la cuarentena de la demostración |
| 6 | **Anexo de pruebas** | ANEXO C del informe, generado desde `docs/resultados/pruebas/` | `make anexo-pruebas` corre la suite (815 pruebas) y deja el resumen, el CSV por prueba y el junit |

## Lo que acompaña

- `revision/actas/ronda-10.md`: la última lectura del panel de validez (4,0 sobre 5)
  y lo que se corrigió.
- `docs/resultados/manifiesto.json`: las entradas, la evidencia y las cifras,
  firmadas; `make verificar-reproduccion` las compara con el árbol.
- `docs/presentacion/`: la presentación de la sustentación.
- El portal publicado, con el taller, la mesa de gobierno y el tablero.

## Lo que queda declarado como pendiente

En el capítulo 9 del informe y en el README: la adjudicación humana externa de
las 297 fichas, una segunda corrida de L5, la L5 con la pasada de pares, un
descubridor de restricciones de negación como sexta línea base, y el segundo caso
de estudio.
