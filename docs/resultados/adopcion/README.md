# Estudio de adopción · el proceso sobre fuentes ajenas

Cada fila es una fuente pública que no es EEVV, con lo que cualquiera tiene a mano: un
fichero y su diccionario de datos. La superficie de autoría corrió sobre ella sin
intervención (el modelo propone, la compuerta de forma descarta, el censo contra la muestra
devuelve, la revisión acepta lo que el censo avala). Lo que se mide no es cuántos fallos
detecta, que exige una taxonomía y un corpus corrompido por fuente, sino si el proceso corre
y qué produce. Cada carpeta lleva el documento con sus localizadores, la entrada exacta del
modelo con su huella, las respuestas crudas, el acta, la cola de revisión, el contrato y los
reproches del validador. Los datos no se versionan; `meta.json` dice de dónde salieron, con
qué licencia y con qué huella.

| Fuente | Sector | Licencia | Filas | Columnas | Documentadas | Propuestas | Descartadas | Devueltas | Aceptadas | Entre campos | Columnas gobernadas | Contrato válido |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Inside Airbnb. listados de Bogotá | privado | CC BY 4.0 | 19.505 | 90 | 54 | 109 | 25 | 8 | 76 | 21 | 38 | sí |
| NYC TLC. viajes en taxi amarillo (enero 2026) | público | datos abiertos de NYC (sin licencia declarada en la página; términos de NYC Open Data) | 50.000 | 20 | 20 | 36 | 10 | 12 | 14 | 4 | 15 | sí |
| SECOP II. contratos electrónicos | público | CC BY-SA 4.0 | 50.000 | 95 | 95 | 90 | 26 | 12 | 52 | 22 | 46 | sí |

Motivos de descarte por fuente:

- **Inside Airbnb, listados de Bogotá**: la expresion no se puede ejecutar (9), repite la expresión de la propuesta 53 (1), repite la expresión de la propuesta 72 (1), repite la expresión de la propuesta 73 (1), repite la expresión de la propuesta 43 (1), repite la expresión de la propuesta 40 (1), repite la expresión de la propuesta 39 (1), repite la expresión de la propuesta 78 (1), repite la expresión de la propuesta 79 (1), repite la expresión de la propuesta 33 (1), repite la expresión de la propuesta 34 (1), repite la expresión de la propuesta 35 (1), repite la expresión de la propuesta 71 (1), repite la expresión de la propuesta 70 (1), repite la expresión de la propuesta 69 (1), repite la expresión de la propuesta 21 (1), la regla relaciona 5 columnas y cita 2 variables (1). Modelo `databricks-claude-sonnet-4-5`, censo en spark local, 145.8 s, huella de entrada `fba6cf61dd52…`.
- **NYC TLC, viajes en taxi amarillo (enero 2026)**: cita que no aparece en el documento (7), la regla relaciona 10 columnas y cita 2 variables (1), repite la expresión de la propuesta 2 (1), cita sin texto del documento (1). Modelo `databricks-claude-sonnet-4-5`, censo en spark local, 60.4 s, huella de entrada `70195a83b60a…`.
- **SECOP II, contratos electrónicos**: la expresión convierte tipos sin TRY_CAST (26). Modelo `databricks-claude-sonnet-4-5`, censo en spark local, 128.2 s, huella de entrada `8b132e123fbe…`.
