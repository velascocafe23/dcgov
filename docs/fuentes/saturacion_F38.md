# Saturación documental · fichero F38

Inventario de las 59 variables de `nofetal2023` (defunciones no fetales), recorridas en el DDI versionado y en el certificado de defunción del manual del RUAF-ND (`MINSALUD-RUAF-ND.defunciones.txt`, localizadores D1 a D58) para el segundo caso de estudio. Generado el 2026-10-14.

**Estado: decisiones registradas el 2026-10-14, con el censo sobre el archivo completo (268.411 registros) a la vista.** Cada variable tiene una decisión: registrada en una instancia, descartada con motivo, o sin instancia por decisión. Lo que el DDI de F38 no declara y el manual sí (las secciones condicionales del certificado) es lo que distingue este inventario del de F35.

| Var | Nombre | Etiqueta DDI | Lo que declara el DDI | Decisión |
|---|---|---|---|---|
| V1921 | `cod_dpto` | Departamento donde ocurrió la defunción | 33 categorías, con código de sin información. | Registrada: interviene en B1 (par contra DIVIPOLA). |
| V1922 | `cod_munic` | Municipio donde ocurrió la defunción | 576 categorías. | Registrada: interviene en B1. 576 códigos sin etiqueta; el DDI remite a DIVIPOLA sin incluirla. |
| V1923 | `a_defun` | Área donde ocurrió la defunción | 4 categorías, con código de sin información. | Registrada: B10. |
| V1924 | `sit_defun` | Sitio donde ocurrió la defunción | 7 categorías, con código de sin información. | Registrada: B11; interviene en B26 (otro sitio), B35 (hora obligatoria en institución) y C3, C12. |
| V1925 | `otrsitiode` | Otro sitio, ¿cúal? | Sin categorías. | Registrada en B26: presencia condicional al sitio 6, declarada por el manual (D4). |
| V1926 | `tipo_defun` | Tipo de defunción | 1 categorías. | Constante del fichero (2). Interviene en B6: con `mu_parto` 1 o 2 contradice la definición de no fetal (D6, D26). |
| V1927 | `ano` | Año en que ocurrió la defunción | 1 categorías. | Registrada: B23. |
| V1928 | `mes` | Mes en que ocurrió la defunción | 12 categorías. | Registrada: B22; campo de A3. |
| V1929 | `hora` | Hora en que ocurrió la defunción | 27 categorías, con código de sin información, incluye `"`. | Registrada: B20; interviene en B35 y B36. Los microdatos traen nulo donde el DDI declara 98 y 99. |
| V1930 | `minutos` | Minutos en que ocurrió la defunción | 63 categorías, con código de sin información, incluye `"`. | Registrada: B21; interviene en B36. |
| V1931 | `sexo` | Sexo del fallecido | 3 categorías. | Registrada: A2; interviene en B29 (sección de mujeres en edad fértil) y C4. |
| V1932 | `est_civil` | Estado conyugal del fallecido | 7 categorías, con código de sin información. | Registrada: B12. El manual (D15) la declara obligatoria en la no fetal; el censo no halló nulos. |
| V1933 | `gru_ed1` | Agrupación de edades, según la edad del fallecido | 30 categorías. | Registrada: B13; campo de A1; interviene en B7 (anidada en gru_ed2) y B30 (edad fértil). |
| V1934 | `gru_ed2` | Agrupación de edades, según la edad del fallecido | 7 categorías. | Registrada: B14; interviene en B7, B27, B28. |
| V1935 | `nivel_edu` | Último nivel de estudios que aprobó el fallecido | 14 categorías, con código de sin información. | Registrada: B15; interviene en B38 (rango del grado por nivel, D17). 13 = Ninguno por encima de 12 = Doctorado: no ordinal. |
| V1936 | `ultcurfal` | Ultimo año o grado aprobado por el fallecido | Sin categorías. | Registrada en B38 (F16). El DDI solo declara el rango 0-99; el rango por nivel lo declara el manual (D17). |
| V1937 | `muerteporo` | La ocupación pudo ser causa o estar asociada con la defunción | 4 categorías, con código de sin información, incluye `"`. | Registrada en B33: la clase de relación laboral solo aplica si la ocupación fue causa (D18). |
| V1938 | `simuertepo` | Accidente de trabajo o enfermedad profesional | 4 categorías, con código de sin información, incluye `"`. | Registrada en B33. |
| V1939 | `ocupacion` | ¿Cúal fue la última ocupación habitual del fallecido? | 389 categorías, incluye `"`. | Sin instancia: 389 códigos CIUO sin relación declarada con otra variable; catálogo externo que el DDI no incluye. |
| V1940 | `idpertet` | De acuerdo con la cultura, pueblo o rasgos físicos, el fallecido era o se reconocia como | 7 categorías, con código de sin información. | Sin instancia, por decisión: la misma del primer caso. No hay expectativa de calidad que justifique reglas sobre pertenencia étnica. |
| V1941 | `codpres` | País de residencia habitual del fallecido, cuando residía en un  país diferente a Colombia  (para muerte fetal o de menor de un año el de la madre) | 51 categorías, incluye `"`. | Registrada: B37 (ISO 3166-1); interviene en B34 y C10. |
| V1942 | `codptore` | Departamento de residencia habitual del fallecido (para muerte fetal o de menor de un año el de la madre) | 34 categorías, con código de sin información, incluye `"`. | Sin instancia propia: el par con `codmunre` contra DIVIPOLA repetiría B1 (K18 del primer caso). Nulo en residentes en el extranjero, como el manual prescribe. |
| V1943 | `codmunre` | Municipio de residencia habitual del fallecido (para muerte fetal o de menor de un año el de la madre) | 579 categorías, incluye `"`. | Ver `codptore`. |
| V1944 | `area_res` | Área de residencia habitual del fallecido (para muerte fetal o de menor de un año la el de la madre) | 5 categorías, con código de sin información, incluye `"`. | Registrada en B34: deshabilitada cuando el país de residencia no es Colombia (D21). |
| V1945 | `seg_social` | Régimen de seguridad social del fallecido (para muerte fetal, o de menor de un año el de la madre ) | 6 categorías, con código de sin información. | Registrada en B2 a B5 (pares con `idadmisalud`) y C6. |
| V1946 | `idadmisalud` | Entidad Administradora en Salud, a la que pertenecía el fallecido  (para muerte fetal, o de menor de un año la entidad administradora a la que pertenecía la madre) | 7 categorías, con código de sin información, incluye `"`. | Registrada en B2 a B5. Los 2.535 no asegurados traen nulo. |
| V1947 | `p_pman_iris` | Probable manera de muerte | 9 categorías, con código de sin información. | Registrada: B16; interviene en B32 (lugar del hecho solo en muerte no natural) y C5. El DDI salta el código 7. |
| V1948 | `cons_exp` | Certificado de defunción expedido por | 7 categorías, con código de sin información. | Registrada: B17. Candidata descartada: su correspondencia con `idprofcer` (quién expide frente a su profesión) no está declarada y el censo halló 9 pares cruzados nativos más 2.105 recuperados por cruce con RNEC. |
| V1949 | `mu_parto` | La muerte fetal o del menor de un año ocurrió con relación al parto | 6 categorías, con código de sin información, incluye `"`. | Registrada en B6; interviene en C1. Solo menores de un año (D26). |
| V1950 | `t_parto` | Tipo de parto - el feto o el menor de un año fallecido nació por parto | 6 categorías, con código de sin información, incluye `"`. | Sin instancia: dominio declarado con cinco categorías y sin relación documentada con otra variable; el bloque F12 ya cubre la forma con catorce variables. |
| V1951 | `tipo_emb` | Multiplicidad - el feto o el menor de un año fallecido nació de un embarazo | 7 categorías, con código de sin información, incluye `"`. | Sin instancia: igual que `t_parto`. La celda P3 × A2 (vínculo entre fallecidos de un mismo parto múltiple) queda vacía porque no hay identificador. |
| V1952 | `t_ges` | Número de semanas tiempo de gestación | 7 categorías, con código de sin información. | Registrada en B8 (doble codificación) y B9 (peso por gestación, metodología §2.3.8.1). |
| V1953 | `t_ges_agru_cie` | Tiempo de gestación del nacido vivo ajustado a la agrupación sugerida por la CIE | 8 categorías, con código de sin información, incluye `"`. | Registrada en B8. |
| V1954 | `peso_nac` | Peso al nacer del feto o del menor de un año | 10 categorías, con código de sin información. | Registrada en B9 y B27 (solo aplica a menores de un año: categoría 0 = N/A en el DDI; D30). |
| V1955 | `edad_madre` | Edad de la madre del feto o del menor de un año fallecido | 10 categorías, con código de sin información. | Registrada en B28 (solo menores de un año, D35). |
| V1956 | `n_hijosv` | Número de hijos nacidos vivos de la madre (incluyendo el presente) | 2 categorías, con código de sin información. | Registrada: B25 (mínimo 1, incluye al presente). La cota de D36 (vivos más muertos menor que 20) se descartó: el DDI reparte el conteo en dos variables y el censo no permite decidir si el tope aplica a la suma. |
| V1957 | `n_hijosm` | Número de hijos nacidos muertos de la madre (incluyendo el presente) | 2 categorías, con código de sin información. | Sin instancia propia; ver `n_hijosv`. |
| V1958 | `est_civm` | Estado conyugal de la madre | 8 categorías, con código de sin información, incluye `"`. | Sin instancia: sin relación documentada (misma decisión que en el primer caso). |
| V1959 | `niv_edum` | Último nivel de estudios que aprobó de la madre | 15 categorías, con código de sin información, incluye `"`. | Registrada en B39 (F16, D38). |
| V1960 | `ultcurmad` | Ultimo año o grado aprobado de la madre | 1 categorías, con código de sin información. | Registrada en B39. El DDI la documenta solo por su código de faltante, como en F35; aquí el manual aporta el rango por nivel. |
| V1961 | `emb_fal` | Estaba embarazada cuando falleció? | 4 categorías, con código de sin información, incluye `"`. | Registrada en B29, B30, B31 y C2. D41 es una sola pregunta que el DDI reparte en tres variables en cascada. |
| V1962 | `emb_sem` | Estuvo embarazada en las últimas 6 semanas? | 4 categorías, con código de sin información, incluye `"`. | Registrada en B31. |
| V1963 | `emb_mes` | Estuvo embarazada en las últimos 12 meses? | 4 categorías, con código de sin información, incluye `"`. | Interviene en C2. La cascada emb_sem → emb_mes repetiría B31; se registra una sola instancia por forma de la cascada. |
| V1964 | `codocur` | Departamento de ocurrencia del hecho cuando es muerte violencia | 34 categorías, con código de sin información, incluye `"`. | Registrada en B32 (solo muerte no natural) y C5. |
| V1965 | `codmunoc` | Municipio de ocurrencia del hecho cuando es muerte violencia | 556 categorías, incluye `"`. | Sin instancia propia: par con `codocur` contra DIVIPOLA, repetiría B1. |
| V1966 | `c_muerte` | Como determino la causa de muerte - A | 2 categorías, incluye `"`. | Sin instancia: las siete variables `c_muerte*` son casillas de respuesta múltiple (1 o nulo). Candidata descartada: «sin información» (G) junto a otro método tuvo 0 violaciones pero ningún documento la declara excluyente. |
| V1967 | `c_muerteb` | Como determino la causa de muerte - B | 2 categorías, incluye `"`. | Ver `c_muerte`. |
| V1968 | `c_muertec` | Como determino la causa de muerte - C | 2 categorías, incluye `"`. | Ver `c_muerte`. |
| V1969 | `c_muerted` | Como determino la causa de muerte - D | 2 categorías, incluye `"`. | Ver `c_muerte`. |
| V1970 | `c_muertee` | Como determino la causa de muerte - E | 2 categorías, incluye `"`. | Ver `c_muerte`. |
| V1971 | `c_muertef` | Como determino la causa de muerte - F | 2 categorías, incluye `"`. | Ver `c_muerte`. |
| V1972 | `c_muerteg` | Como determino la causa de muerte - G | 2 categorías, incluye `"`. | Ver `c_muerte`. |
| V1973 | `asis_med` | Recibió asistencia médica durante el proceso que lo llevo a la muerte? | 4 categorías, con código de sin información. | Registrada: B18. |
| V1974 | `causa_mult` | Códigos de causa múltiple para causas antecedentes | Sin categorías. | Sin instancia: texto libre de códigos CIE-10 separados por «/»; su validación exige el catálogo CIE-10 completo, que el DDI no incluye. Celda P2 × A1 vacía con esta justificación. |
| V1975 | `c_bas1` | Código de la causa Básica de la defunción | Sin categorías. | Sin instancia: código CIE-10 de la causa básica; mismo caso que `causa_mult`. Candidata de trabajo futuro: causas incompatibles con el sexo o la edad (tablas de la OPS). |
| V1976 | `causa_667` | Causa agrupada con base en la Lista 6/67 de la OPS (CIE-10) | 67 categorías. | Sin instancia: recodificación de `c_bas1` a la lista 6/67 de la OPS. Su consistencia con `c_bas1` exige la tabla de correspondencia, externa al DDI. |
| V1977 | `idprofcer` | Profesión de quien certifica la defunción | 7 categorías, con código de sin información. | Registrada: B19. Ver `cons_exp`. |
| V1978 | `cau_homol` | Causa básica agrupada con base en la Lista 105 Colombia | 105 categorías. | Sin instancia: recodificación de `c_bas1` a la lista 105 de Colombia; mismo caso que `causa_667`. |
| V1979 | `tipoformulario` | Fuente del Certificado | 3 categorías. | Registrada: B24. |

## Lo que el censo agrega

- Las secciones condicionales (D26 a D40 menores de un año; D41 y D42 mujeres de 10 a 54 años; D43 a D45 muertes no naturales) se cumplen en el archivo completo sin excepción, salvo 112 muertes naturales con departamento del hecho (B32, 0,05 %). Los microdatos traen nulo, no código de faltante, en toda variable de una sección que no aplica.
- `hora` y `minutos` traen nulo donde el DDI declara 98 «sin establecer» y 99: 7.556 registros, siempre los dos a la vez. La obligatoriedad en institución de salud (D8) se incumple en 1.336 registros (0,78 %), la tasa nativa más alta del registro.
- El rango del último grado aprobado por nivel educativo (D17, D38) se cumple en 164.157 fallecidos y 3.660 madres sin excepción. Es la regla que abre la forma F16.
- `gru_ed1` y `gru_ed2` son consistentes en los 268.411 registros; `t_ges` y `t_ges_agru_cie` en los 5.157 evaluables, con 485 pares (3,4).
- 225 duplicados exactos en el archivo completo; 9 en la muestra de 50.002.
