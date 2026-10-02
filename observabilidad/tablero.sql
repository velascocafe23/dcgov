-- Tablero de observabilidad de dcgov
--
-- Las consultas que alimentan el tablero de Databricks SQL (ADR-005). Dos
-- tablas las sostienen, y las escribe cada ejecucion del pipeline:
--
--   <catalogo>.<esquema>.validaciones     una fila por ejecucion
--   <catalogo>.<esquema>.incumplimientos  una fila por regla incumplida
--
-- La version del contrato es la dimension central de todas ellas. Sin esa
-- columna, un cambio en los datos y un cambio en las reglas producen la misma
-- curva y no hay forma de distinguirlos: es la pregunta que el responsable de
-- gobierno necesita responder antes que ninguna otra.
--
-- Sustituya ${catalogo}, ${esquema}, ${fuente} y ${clave} al crear el tablero, o use
-- los parametros del mismo nombre en Databricks SQL. `${clave}` es la columna que
-- identifica una fila de esa fuente, la que el contrato declara en dcgovClaveFila:
-- fijarla a `row_id` repetiria aqui el defecto que esa propiedad vino a cerrar.
--
-- La clave de la etiqueta de columna es `dcgov_reglas`, sin punto: las claves de
-- etiqueta de Unity Catalog no admiten `.`, de modo que la version anterior no
-- se podia crear (hallazgo T-03 de la ronda 1 del comite).

-- ---------------------------------------------------------------- 1. Estado actual
-- Una tarjeta por fuente con su ultima ejecucion. Es lo primero que se mira.
CREATE OR REPLACE VIEW ${catalogo}.${esquema}.v_estado_actual AS
SELECT
    fuente,
    contrato_version,
    filas_entrada,
    filas_conformes,
    filas_cuarentena,
    filas_con_advertencia,
    tasa_cuarentena,
    momento AS ultima_ejecucion
FROM (
    SELECT *, row_number() OVER (PARTITION BY fuente ORDER BY momento DESC) AS reciente
    FROM ${catalogo}.${esquema}.validaciones
)
WHERE reciente = 1;

-- ------------------------------------------------- 2. Tasa de cuarentena en el tiempo
-- La serie por fuente, con la version del contrato que la produjo. Un escalon
-- que coincide con un cambio de version señala al contrato; uno que ocurre
-- dentro de la misma version señala a los datos.
CREATE OR REPLACE VIEW ${catalogo}.${esquema}.v_tasa_en_el_tiempo AS
SELECT
    date_trunc('DAY', momento) AS dia,
    fuente,
    contrato_version,
    avg(tasa_cuarentena) AS tasa_media,
    sum(filas_entrada) AS filas,
    sum(filas_cuarentena) AS desviadas
FROM ${catalogo}.${esquema}.validaciones
GROUP BY 1, 2, 3
ORDER BY 1 DESC;

-- -------------------------------------------------------- 3. Reglas que mas incumplen
-- Con sus localizadores, para pasar de la regla al documento que la sustenta
-- sin salir del tablero.
CREATE OR REPLACE VIEW ${catalogo}.${esquema}.v_reglas_mas_incumplidas AS
SELECT
    fuente,
    contrato_version,
    dcgov_regla AS regla,
    dcgov_localizadores AS localizadores,
    sum(incumplimientos) AS incumplimientos,
    sum(filas) AS filas_afectadas,
    count(DISTINCT ejecucion) AS ejecuciones
FROM ${catalogo}.${esquema}.incumplimientos
GROUP BY 1, 2, 3, 4
ORDER BY incumplimientos DESC;

-- ------------------------------------------------ 4. Efecto de cambiar el contrato
-- Compara cada version con la anterior sobre la misma fuente. Responde la
-- pregunta del ciclo de vida: la version nueva, ¿detecto mas o solo molesto mas?
CREATE OR REPLACE VIEW ${catalogo}.${esquema}.v_efecto_de_version AS
WITH por_version AS (
    SELECT
        fuente,
        contrato_version,
        min(momento) AS desde,
        count(*) AS ejecuciones,
        sum(filas_entrada) AS filas,
        avg(tasa_cuarentena) AS tasa_media
    FROM ${catalogo}.${esquema}.validaciones
    GROUP BY 1, 2
)
SELECT
    fuente,
    contrato_version,
    desde,
    ejecuciones,
    filas,
    tasa_media,
    lag(tasa_media) OVER (PARTITION BY fuente ORDER BY desde) AS tasa_version_anterior,
    tasa_media - lag(tasa_media) OVER (PARTITION BY fuente ORDER BY desde) AS variacion
FROM por_version
ORDER BY fuente, desde DESC;

-- ------------------------------------------- 5. Cola de remediacion por fuente
-- Lo que espera decision humana. La cuarentena no se vacia sola: su remediacion
-- es una decision, y esta es su cola de trabajo.
--
-- Solo lo pendiente: sin el filtro por estado, la cola agregaba todo el
-- historico y crecia de forma monotona, de modo que nunca se podia cerrar
-- (hallazgo T-14 de la ronda 1 del comite). Sustituya ${fuente}: la vista es por
-- fuente, como la tabla.
CREATE OR REPLACE VIEW ${catalogo}.${esquema}.v_cola_de_remediacion_${fuente} AS
SELECT
    dcgov_regla AS regla,
    dcgov_localizadores AS localizadores,
    dcgov_version_contrato AS contrato_version,
    count(DISTINCT ${clave}) AS filas_pendientes,
    min(dcgov_detectado_en) AS desde,
    max(dcgov_mensaje) AS ejemplo_del_mensaje
FROM ${catalogo}.${esquema}.${fuente}_cuarentena
WHERE dcgov_estado = 'pendiente'
GROUP BY 1, 2, 3
ORDER BY filas_pendientes DESC;

-- ------------------------------------- 5b. Lo que se hizo con la cuarentena
-- El otro lado de la cola: sin esta vista, remediar no deja rastro y el ciclo de
-- ADR-005 no se puede auditar.
CREATE OR REPLACE VIEW ${catalogo}.${esquema}.v_remediacion_${fuente} AS
SELECT
    dcgov_estado AS estado,
    dcgov_version_contrato AS contrato_version,
    count(*) AS incumplimientos,
    -- `${clave}` y no `row_id`: esta vista tenia fijada la clave del caso de
    -- estudio, que es el defecto que dcgovClaveFila vino a cerrar y que la
    -- cabecera de este archivo advierte. Lo encontro la ronda 6.
    count(DISTINCT ${clave}) AS filas,
    min(dcgov_detectado_en) AS primera,
    max(dcgov_detectado_en) AS ultima
FROM ${catalogo}.${esquema}.${fuente}_cuarentena
GROUP BY 1, 2
ORDER BY estado, contrato_version;

-- ------------------------------------ 5c. El contrato frente a la carga que llega
-- El recenso: que reglas del contrato vigente dejaron de describir la fuente. Es
-- la unica vista que responde una pregunta sobre el *contrato* y no sobre los
-- datos, y la que distingue «la fuente cambio» de «el lote vino sucio»: una regla
-- aparece aqui solo cuando cambia de veredicto sobre las filas que no incumplen
-- ninguna otra regla.
--
-- Una regla cuya tasa empeoro respecto del censo con que se publico es una
-- candidata a enmienda, no un incidente de calidad. El orden lo refleja: primero
-- lo que no se puede evaluar -una columna que desaparecio-, despues lo que mas
-- empeoro.
CREATE OR REPLACE VIEW ${catalogo}.${esquema}.v_recenso AS
WITH ultimo AS (
    SELECT *, row_number() OVER (PARTITION BY fuente ORDER BY momento DESC) AS reciente
    FROM ${catalogo}.${esquema}.recensos
)
SELECT
    fuente,
    contrato_version,
    momento AS ultimo_recenso,
    regla,
    localizadores,
    tasa_original,
    tasa_ahora,
    agravamiento,
    cobertura_ahora,
    motivo
FROM ultimo
WHERE reciente = 1
  AND regla IS NOT NULL
ORDER BY tasa_ahora IS NULL DESC, agravamiento DESC;

-- 5d. Y la serie, para ver si una regla lleva desviada varias cargas o fue una.
-- Una desviacion que se repite es envejecimiento; una que aparece y se va era el
-- lote. El tablero no puede decidirlo por el responsable de gobierno, pero si
-- ponerle delante la diferencia.
CREATE OR REPLACE VIEW ${catalogo}.${esquema}.v_recenso_en_el_tiempo AS
SELECT
    fuente,
    regla,
    localizadores,
    count(*) AS recensos_desviada,
    min(momento) AS desde,
    max(momento) AS hasta,
    max(agravamiento) AS peor_agravamiento
FROM ${catalogo}.${esquema}.recensos
WHERE regla IS NOT NULL
GROUP BY 1, 2, 3
ORDER BY recensos_desviada DESC, peor_agravamiento DESC;

-- -------------------------------------------- 6. Columnas gobernadas del catalogo
-- Que columnas cubre el contrato y cuales no. Una columna sin regla no es un
-- error, pero conviene que la ausencia sea visible y deliberada.
CREATE OR REPLACE VIEW ${catalogo}.${esquema}.v_cobertura_de_columnas AS
SELECT
    c.table_name AS tabla,
    c.column_name AS columna,
    t.tag_value AS reglas,
    CASE WHEN t.tag_value IS NULL THEN 'sin regla' ELSE 'gobernada' END AS estado
FROM ${catalogo}.information_schema.columns c
LEFT JOIN ${catalogo}.information_schema.column_tags t
    ON t.schema_name = c.table_schema
   AND t.table_name = c.table_name
   AND t.column_name = c.column_name
   AND t.tag_name = 'dcgov_reglas'
WHERE c.table_schema = '${esquema}'
  AND c.table_name LIKE '%_silver'
ORDER BY estado, tabla, columna;
