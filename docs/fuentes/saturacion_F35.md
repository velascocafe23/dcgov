# Saturación documental · fichero F35

Inventario de las 21 variables de `nac2023` que la sesión 2 no recorrió. Generado del DDI versionado el 2026-09-18.

**Estado: borrador para decisión del autor.** La columna «relación candidata» señala dónde el documento sugiere una expectativa. Ninguna está registrada en la taxonomía. Registrarlas, descartarlas o marcarlas como celda vacía es decisión del autor, y cada decisión debe dejar rastro aquí.

| Var | Nombre | Etiqueta DDI | Lo que declara el DDI | Relación candidata | Decisión |
|---|---|---|---|---|---|
| V1782 | `areanac` | Área del Nacimiento | 4 categorías, 9 = sin información. | Con `sit_parto` y `aten_par`: el caso C3 ya la usa. Sin regla de exclusión en el DDI. | |
| V1784 | `otro_sit` | Otro sitio, ¿cuál? | Texto libre, 540 valores, incluye `"`. | Presencia condicional: solo debería traer valor si `sit_parto` = 3 (Otro). P1 × A1. | |
| V1787 | `talla_nac` | Talla del nacido vivo, al nacer | 7 categorías, 9 = sin información. | Con `peso_nac` y `t_ges`: misma familia que B4, hereda su falta de fuente. | |
| V1788 | `ano` | Año de la ocurrencia | Una sola categoría, 2023. | Constante del fichero. P1 × A0 trivial; relevante para A4 temporal entre cargas. | |
| V1789 | `mes` | Mes de la ocurrencia | 12 categorías. | Con `fecha_nacm`: el hijo anterior no puede haber nacido después del presente. P1 × A1, candidata para E05. | |
| V1795 | `mul_parto` | Multiplicidad del embarazo | 5 categorías, 9 = sin información. | Con `peso_nac`: el spike la usó. Sin regla documental. | |
| V1798 | `idhemoclas` | Hemoclasificación del nacido vivo: Grupo Sanguíneo | 5 categorías, 9 = sin información. | Sin relación con otra variable del fichero. | |
| V1799 | `idfactorrh` | Hemoclasificación del nacido vivo:   Factor RH | 3 categorías, 9 = sin información. | Sin relación con otra variable del fichero. | |
| V1800 | `idpertet` | De acuerdo con la cultura, pueblo o rasgos físicos, el nacido vivo es reconocido por sus padres como | 7 categorías, 9 = sin información. | Pertenencia étnica. Se propone no construir reglas sobre ella. | |
| V1802 | `est_civm` | Estado conyugal de la madre | 7 categorías, 9 = sin información. | Sin relación documentada. | |
| V1804 | `ultcurmad` | Ultimo año o grado aprobado de la madre | Solo el código 99. | Posible variable vacía en la publicación; verificar en el censo. | |
| V1805 | `codpres` | País de residencia habitual de la madre en el extranjero | 25 códigos de país, 170 = Colombia, incluye `"`. | Con `codptore`/`codmunre`: residencia en el extranjero excluye departamento colombiano. P1 × A1. El código de país remite a un catálogo externo (P2). | |
| V1806 | `codptore` | Departamento de residencia habitual de la madre | 34 categorías, incluye `"`. | Par con `codmunre` contra DIVIPOLA: segunda instancia de F5, idéntica en forma a B1. | |
| V1807 | `codmunre` | Municipio de residencia habitual de la madre | 581 códigos sin etiqueta, incluye `"`. | Ver `codptore`. | |
| V1808 | `area_res` | Área de residencia habitual de la madre | 5 categorías, incluye `"`. | Análoga a `areanac` para la residencia. | |
| V1810 | `fecha_nacm` | Fecha de nacimiento del anterior hijo nacido vivo | Sin categorías en el DDI. | Con `n_hijosv`: si es el primer hijo, no debería haber fecha del anterior. P1 × A1 (presencia condicional). Con `mes`/`ano`: orden temporal. | |
| V1814 | `edad_padre` | Edad del padre en años cumplidos a la fecha del nacimiento de este hijo | Solo el código 999. | Documentada solo por su faltante. Verificar en el censo. | |
| V1815 | `niv_edup` | Nivel educativo del padre, ultimo año de estudio que aprobó el padre | 14 categorías, mismo esquema no ordinal que `niv_edum`. | Hereda la advertencia de `niv_edum`: 13 = Ninguno está por encima de 12 = Doctorado. | |
| V1816 | `ultcurpad` | Ultimo año o grado aprobado del padre | Solo el código 99. | Posible variable vacía en la publicación. | |
| V1817 | `profesion` | Profesión de quien certifica el nacimiento | 5 categorías, incluye `"`; sin código 9. | Con `aten_par`: quien certifica no es necesariamente quien atiende. No se infiere exclusión. | |
| V1818 | `tipoformulario` | Fuente del Certificado | 3 categorías. | Metadato de la fuente del registro; 3 = recuperación por cruce con RNEC puede explicar campos faltantes. | |

## Hallazgos que afectan a instancias ya registradas

- `n_emb`, de la que depende `B8`, está recorrida pero el DDI solo documenta su código 99. Si en el `.sav` la variable es mayoritariamente 99, `B8` no tiene población evaluable. El censo de `make prepare-eevv` lo resuelve con cifras.
- Cuatro variables (`ultcurmad`, `edad_padre`, `ultcurpad`, `n_emb`) se documentan solo por su código de faltante. El DDI no declara su rango válido.
- Tres variables nuevas (`otro_sit`, `fecha_nacm`, `codpres`) sugieren una forma que la taxonomía no tiene: **presencia condicional**, un campo que debe estar vacío o lleno según el valor de otro. No encaja en F1 (no mira otro campo) ni en F6 (no compara categorías). Si se registra, es una forma nueva en P1 × A1.
