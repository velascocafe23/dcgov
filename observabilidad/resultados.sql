-- Vistas del tablero de resultados del experimento
--
-- Tres tablas las sostienen, y las escribe `notebooks/publicar_resultados.py`
-- desde la salida de cada corrida de lineas base:
--
--   <catalogo>.<esquema>.resultados_corridas    una fila por corrida
--   <catalogo>.<esquema>.resultados_lineas      una fila por linea y corrida
--   <catalogo>.<esquema>.resultados_instancias  una fila por instancia, linea y corrida
--
-- La dimension central aqui no es el tiempo: es `ledger_checksum`. Dos corridas
-- con ledgers distintos midieron contra verdades-terreno distintas, y comparar
-- su recall no es medir dos veces la misma cosa. Toda vista que agrega en el
-- tiempo agrupa tambien por esa columna, de modo que una serie que cruza de un
-- ledger a otro sale partida en vez de sugerir una mejora que nadie produjo.
--
-- Es el mismo criterio que `tablero.sql` aplica a `contrato_version`: sin la
-- columna que identifica el instrumento, un cambio en el instrumento y un
-- cambio en lo medido dibujan la misma curva.
--
-- Sustituya ${catalogo} y ${esquema} al crear el tablero, o use los parametros
-- del mismo nombre en Databricks SQL.

-- ------------------------------------------------------------- 1. La tabla de la sustentacion
-- La comparativa de la ultima corrida de cada ledger. Es la tabla que se
-- proyecta en la defensa, y sale del tablero y no de un CSV pegado a mano.
CREATE OR REPLACE VIEW ${catalogo}.${esquema}.v_comparativa AS
SELECT
    l.linea,
    l.origen_reglas,
    l.recall,
    l.precision,
    l.fp_filas_limpias,
    l.fp_trampas,
    l.instancias_cubiertas,
    l.instancias_totales,
    l.detecciones,
    l.corrida,
    l.ledger_checksum
FROM (
    SELECT *, row_number() OVER (PARTITION BY ledger_checksum, linea ORDER BY corrida DESC) AS reciente
    FROM ${catalogo}.${esquema}.resultados_lineas
) l
WHERE l.reciente = 1
ORDER BY l.ledger_checksum, l.linea;

-- -------------------------------------------------------- 2. El resultado que decide la hipotesis
-- La cobertura separada por cuantos campos relaciona la instancia. El
-- preregistro fija que las lineas que inducen de los datos no alcanzan las
-- instancias de dos o mas campos; esta vista es la que lo muestra o lo refuta.
CREATE OR REPLACE VIEW ${catalogo}.${esquema}.v_cobertura_por_aridad AS
SELECT
    linea,
    corrida,
    ledger_checksum,
    CASE
        WHEN campos_que_relaciona IS NULL THEN 'sin declarar'
        WHEN campos_que_relaciona <= 1 THEN 'un campo'
        ELSE 'dos o mas campos'
    END AS aridad,
    count(*) AS instancias,
    sum(CASE WHEN cubierta THEN 1 ELSE 0 END) AS cubiertas,
    round(avg(recall), 4) AS recall_medio
FROM ${catalogo}.${esquema}.resultados_instancias
GROUP BY 1, 2, 3, 4
ORDER BY corrida DESC, linea, aridad;

-- ----------------------------------------------------------------- 3. Quien cubre que
-- La matriz instancia x linea de la ultima corrida. Responde la pregunta que
-- ninguna media responde: que fallo concreto ve una herramienta y no ve otra.
CREATE OR REPLACE VIEW ${catalogo}.${esquema}.v_matriz_de_cobertura AS
WITH ultima AS (
    SELECT max(corrida) AS corrida FROM ${catalogo}.${esquema}.resultados_instancias
)
SELECT
    i.instancia,
    i.campos_que_relaciona,
    i.linea,
    i.inyectadas,
    i.detectadas,
    i.recall,
    i.cubierta
FROM ${catalogo}.${esquema}.resultados_instancias i
JOIN ultima u ON i.corrida = u.corrida
ORDER BY i.campos_que_relaciona DESC NULLS LAST, i.instancia, i.linea;

-- ------------------------------------------------------- 4. Las instancias que nadie alcanza
-- El hueco, nombrado. Una instancia que ninguna linea cubre en la ultima
-- corrida es un fallo que hoy entra a Silver por cualquiera de las cinco vias.
CREATE OR REPLACE VIEW ${catalogo}.${esquema}.v_instancias_sin_cubrir AS
WITH ultima AS (
    SELECT max(corrida) AS corrida FROM ${catalogo}.${esquema}.resultados_instancias
)
SELECT
    i.instancia,
    i.campos_que_relaciona,
    max(i.inyectadas) AS inyectadas,
    count(DISTINCT i.linea) AS lineas_que_la_intentaron,
    max(i.recall) AS mejor_recall
FROM ${catalogo}.${esquema}.resultados_instancias i
JOIN ultima u ON i.corrida = u.corrida
GROUP BY 1, 2
HAVING max(CASE WHEN i.cubierta THEN 1 ELSE 0 END) = 0
ORDER BY campos_que_relaciona DESC NULLS LAST, instancia;

-- ------------------------------------------------------------ 5. La serie, partida por ledger
-- Como se movio cada linea entre corridas, dentro del mismo ledger. Un salto
-- aqui es un cambio en la herramienta; un salto entre ledgers no es un salto.
CREATE OR REPLACE VIEW ${catalogo}.${esquema}.v_evolucion_de_lineas AS
SELECT
    ledger_checksum,
    linea,
    corrida,
    momento,
    recall,
    precision,
    instancias_cubiertas,
    recall - lag(recall) OVER (PARTITION BY ledger_checksum, linea ORDER BY corrida) AS delta_recall,
    precision - lag(precision) OVER (PARTITION BY ledger_checksum, linea ORDER BY corrida) AS delta_precision
FROM ${catalogo}.${esquema}.resultados_lineas
ORDER BY ledger_checksum, linea, corrida;

-- --------------------------------------------------------------- 6. Que midio cada corrida
-- El encabezado de la serie: contra que verdad-terreno, cuantas filas, que
-- lineas llegaron a medirse y cuales dejaron nota de error.
CREATE OR REPLACE VIEW ${catalogo}.${esquema}.v_corridas AS
SELECT
    corrida,
    momento,
    ledger_checksum,
    n_filas,
    lineas_medidas,
    instancias_totales,
    get_json_object(notas, '$.modelo_l2') AS modelo_l2,
    get_json_object(notas, '$.L5.modelo') AS modelo_l5,
    get_json_object(notas, '$.L5.huella_entrada') AS huella_entrada_l5
FROM ${catalogo}.${esquema}.resultados_corridas
ORDER BY corrida DESC;
