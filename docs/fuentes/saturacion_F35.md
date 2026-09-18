# Saturación documental · fichero F35

Inventario de las 21 variables de `nac2023` que la sesión 2 no recorrió. Generado del DDI versionado el 2026-09-18.

**Estado: decisiones registradas en la sesión 3 (2026-09-18).** La columna «relación candidata» señala dónde el documento sugiere una expectativa. Ninguna está registrada en la taxonomía. Registrarlas, descartarlas o marcarlas como celda vacía es decisión del autor, y cada decisión debe dejar rastro aquí.

| Var | Nombre | Etiqueta DDI | Lo que declara el DDI | Relación candidata | Decisión |
|---|---|---|---|---|---|
| V1782 | `areanac` | Área del Nacimiento | 4 categorías, 9 = sin información. | Con `sit_parto` y `aten_par`: el caso C3 ya la usa. Sin regla de exclusión en el DDI. |Registrada: B11. |
| V1784 | `otro_sit` | Otro sitio, ¿cuál? | Texto libre, 540 valores, incluye `"`. | Presencia condicional: solo debería traer valor si `sit_parto` = 3 (Otro). P1 × A1. |Registrada: B29. |
| V1787 | `talla_nac` | Talla del nacido vivo, al nacer | 7 categorías, 9 = sin información. | Con `peso_nac` y `t_ges`: misma familia que B4, hereda su falta de fuente. |Sin instancia: la relación con peso y gestación hereda la falta de fuente de B4. |
| V1788 | `ano` | Año de la ocurrencia | Una sola categoría, 2023. | Constante del fichero. P1 × A0 trivial; relevante para A4 temporal entre cargas. |Registrada: B19; interviene en B32. |
| V1789 | `mes` | Mes de la ocurrencia | 12 categorías. | Con `fecha_nacm`: el hijo anterior no puede haber nacido después del presente. P1 × A1, candidata para E05. |Registrada: B18; interviene en B32. |
| V1795 | `mul_parto` | Multiplicidad del embarazo | 5 categorías, 9 = sin información. | Con `peso_nac`: el spike la usó. Sin regla documental. |Registrada: B14; interviene en B8 reformulada. |
| V1798 | `idhemoclas` | Hemoclasificación del nacido vivo: Grupo Sanguíneo | 5 categorías, 9 = sin información. | Sin relación con otra variable del fichero. |Registrada: B22. |
| V1799 | `idfactorrh` | Hemoclasificación del nacido vivo:   Factor RH | 3 categorías, 9 = sin información. | Sin relación con otra variable del fichero. |Sin instancia: sin relación con otra variable. |
| V1800 | `idpertet` | De acuerdo con la cultura, pueblo o rasgos físicos, el nacido vivo es reconocido por sus padres como | 7 categorías, 9 = sin información. | Pertenencia étnica. Se propone no construir reglas sobre ella. |Sin instancia, por decisión: no hay expectativa de calidad que justifique reglas sobre pertenencia étnica. |
| V1802 | `est_civm` | Estado conyugal de la madre | 7 categorías, 9 = sin información. | Sin relación documentada. |Sin instancia: sin relación documentada. |
| V1804 | `ultcurmad` | Ultimo año o grado aprobado de la madre | Solo el código 99. | Posible variable vacía en la publicación; verificar en el censo. |Candidata K15 descartada: el DDI solo documenta el 99, pero la variable trae grados reales en el 96 % de la muestra. |
| V1805 | `codpres` | País de residencia habitual de la madre en el extranjero | 25 códigos de país, 170 = Colombia, incluye `"`. | Con `codptore`/`codmunre`: residencia en el extranjero excluye departamento colombiano. P1 × A1. El código de país remite a un catálogo externo (P2). |Registrada: B25 (ISO 3166-1); interviene en B31. |
| V1806 | `codptore` | Departamento de residencia habitual de la madre | 34 categorías, incluye `"`. | Par con `codmunre` contra DIVIPOLA: segunda instancia de F5, idéntica en forma a B1. |Interviene en B31. K18 (par con codmunre contra DIVIPOLA) pendiente del catálogo. |
| V1807 | `codmunre` | Municipio de residencia habitual de la madre | 581 códigos sin etiqueta, incluye `"`. | Ver `codptore`. |K18 pendiente del catálogo DIVIPOLA. |
| V1808 | `area_res` | Área de residencia habitual de la madre | 5 categorías, incluye `"`. | Análoga a `areanac` para la residencia. |Sin instancia: análoga a areanac sin regla propia. |
| V1810 | `fecha_nacm` | Fecha de nacimiento del anterior hijo nacido vivo | Sin categorías en el DDI. | Con `n_hijosv`: si es el primer hijo, no debería haber fecha del anterior. P1 × A1 (presencia condicional). Con `mes`/`ano`: orden temporal. |Registrada en B30 y B32. Formato observado dd/mm/aaaa, 26.084 valores en la muestra. |
| V1814 | `edad_padre` | Edad del padre en años cumplidos a la fecha del nacimiento de este hijo | Solo el código 999. | Documentada solo por su faltante. Verificar en el censo. |Sin instancia: el DDI solo documenta el 999; la muestra trae edades en años. |
| V1815 | `niv_edup` | Nivel educativo del padre, ultimo año de estudio que aprobó el padre | 14 categorías, mismo esquema no ordinal que `niv_edum`. | Hereda la advertencia de `niv_edum`: 13 = Ninguno está por encima de 12 = Doctorado. |Sin instancia: sin variable de edad del padre utilizable para una regla análoga a B9. |
| V1816 | `ultcurpad` | Ultimo año o grado aprobado del padre | Solo el código 99. | Posible variable vacía en la publicación. |Sin instancia: el DDI solo documenta el 99; mismo caso que ultcurmad. |
| V1817 | `profesion` | Profesión de quien certifica el nacimiento | 5 categorías, incluye `"`; sin código 9. | Con `aten_par`: quien certifica no es necesariamente quien atiende. No se infiere exclusión. |Registrada: B21. |
| V1818 | `tipoformulario` | Fuente del Certificado | 3 categorías. | Metadato de la fuente del registro; 3 = recuperación por cruce con RNEC puede explicar campos faltantes. |Registrada: B20. |

## Hallazgos que afectan a instancias ya registradas

- `n_emb`, de la que depende `B8`, está recorrida pero el DDI solo documenta su código 99. Si en el `.sav` la variable es mayoritariamente 99, `B8` no tiene población evaluable. El censo de `make prepare-eevv` lo resuelve con cifras.
- Cuatro variables (`ultcurmad`, `edad_padre`, `ultcurpad`, `n_emb`) se documentan solo por su código de faltante. El DDI no declara su rango válido.
- Tres variables nuevas (`otro_sit`, `fecha_nacm`, `codpres`) sugieren una forma que la taxonomía no tiene: **presencia condicional**, un campo que debe estar vacío o lleno según el valor de otro. No encaja en F1 (no mira otro campo) ni en F6 (no compara categorías). Si se registra, es una forma nueva en P1 × A1.

## Resultado del censo de candidatas (sesión 3)

De las 25 reglas candidatas, 22 superaron el censo sobre la muestra de 50.001 registros sin violaciones nativas y el autor aprobó su registro (B11–B32). K15 se descartó. K16 y K18 esperan el catálogo DIVIPOLA. Las 39 variables del fichero quedan recorridas.

Lección que el censo agrega a la de B8: para las variables numéricas, el DDI solo etiqueta el código de faltante (`n_emb`, `ultcurmad`, `edad_padre`, `ultcurpad`). Leer sus categorías como dominio completo produce reglas falsas.
