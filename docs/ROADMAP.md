# Plan de trabajo

Cada entrada es una sesión de trabajo con un entregable ejecutable y una sección
de documento. Ninguna cierra sin commit y sin párrafo escrito.

Eje de objetivos: **Versión A** (cobertura, falsos positivos y esfuerzo de
especificación). MTTD y MTTR permanecen en el planteamiento del problema como
evidencia del fenómeno, no como variables dependientes del experimento.

| # | Sesión | Código | Documento | Estado |
|---|---|---|---|---|
| 1 | Repositorio y entorno reproducible | paquete, semillas, ledger, métricas, CI, DAB | Anexo de reproducibilidad, ADR-000 | hecho |
| 2 | Taxonomía formal de fallos semánticos | `taxonomy.py` v1.0rc1 + registro EEVV | Marco conceptual | hecho |
| 3 | Arnés completo de inyección | 10 estrategias, preparación EEVV, trampas | Diseño experimental | |
| 4 | Líneas base comparativas | runners DQX, GX, datacontract-cli, monitoreo agéntico | Estado del arte con cifras | |
| 5 | Especificación del contrato | perfil ODCS con procedencia documental, JSON Schema | Capítulo de diseño, ADR-001 | |
| 6 | Compilador contrato → checks | backends DQX y GX | Arquitectura C4 | |
| 7 | Cuarentena y remediación trazable | aislamiento, metadata, linaje UC | Capítulo de diseño | |
| 8 | Observabilidad activa | freshness, volumen, KS, Chi², PSI, Wasserstein | Valida capítulo matemático | |
| 9 | Ciclo de vida del contrato y CI | versionado, clasificación de cambios, bloqueo de merge | Capítulo de diseño | |
| 10 | Capa de diseño asistida por LLM | generador de hipótesis desde documentación | Capítulo con el resultado negativo | |
| 11 | Preregistro y experimento principal (DANE) | corrida completa | Resultados | |
| 12 | Segundo caso de estudio (USAFacts, datos públicos) | corrida completa | Resultados | |
| 13 | Estudio de esfuerzo de especificación | protocolo cronometrado | Resultados | |
| 14 | Análisis estadístico | pruebas no paramétricas, bootstrap, sensibilidad | Resultados | |
| 15 | Redacción de resultados y discusión | — | Capítulos finales | |
| 16 | Artículo, DOI y sustentación | release etiquetado | Artículo, diapositivas | |

## Preámbulo para abrir cada sesión

> Tesis MCD UPB, autor único Sebastián Velasco Ardila. Framework de contratos de
> datos con observabilidad activa, Bronze–Silver en Databricks. Objetivos versión A.
> Repositorio `dcgov`, estado en `docs/ROADMAP.md`. Vamos por la sesión N: <título>.
> Entregable de código: <...>. Entregable de documento: <...>.


## Deuda abierta

Registrada en la sesión 2. Cada punto bloquea algo concreto.

- [ ] **ADR-002: estrategia de inyección frente a tipo de fallo.** Son capas
      distintas: la estrategia es un mecanismo de corrupción sin dominio
      (`E01`, `E06`), la instancia es una expectativa con procedencia (`B3`).
      El ledger de la sesión 3 debe registrar ambas columnas: la cobertura se
      mide contra instancias, la validez interna se argumenta con estrategias.
- [ ] **Retirar el puente `taxonomy.get()`.** Resuelve identificadores contra un
      registro global fijo, lo que ata el inyector a EEVV. Desaparece cuando el
      inyector reciba la instancia explícitamente (sesión 3).
- [ ] **Completar la saturación documental.** Se recorrieron 18 de las 39
      variables del fichero F35, solo las que intervienen en alguna instancia.
      Las 21 restantes pueden poblar celdas hoy vacías.
- [ ] **Fundamentar F8 y F9.** Dependen de una tasa máxima de ocurrencia que el
      DDI no establece. Afecta a `B4`, `B5`, `B7` y `B10`. Bloquea el paso a
      `1.0.0`: la compuerta falla mientras falte procedencia.
- [ ] **Revisar la excepción de `test_una_forma_no_mezcla_procedencias`.** Hoy
      tolera que `B9` esté fundamentada mientras `B5` y `B7` no, dentro de F8.
      O `B9` está fundamentada de más o las otras dos de menos.
- [ ] **`cli.py` sin pruebas** desde la sesión 1. El objetivo declarado en el
      anteproyecto es superar el 70 % con integración incluida.
