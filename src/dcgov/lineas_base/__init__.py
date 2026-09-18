"""Lineas base comparativas (sesion 4).

Todas las lineas base ejecutan sus reglas en el mismo motor, DQX, salvo L5 que
usa Great Expectations. Lo que varia entre L1 y L4 es el origen de la
especificacion, que es la variable de la tesis:

    L1  perfilador de DQX                       reglas inducidas de los datos
    L2  generacion asistida por IA de DQX       un LLM que solo ve estadisticas
    L3  contrato ODCS del esquema, via DQX      contrato sin procedencia
    L4  contrato de dcgov, via DQX              especificacion con procedencia
    L5  Great Expectations, reglas manuales     un experto con tiempo acotado

Este paquete separa la extraccion de detecciones (Python puro, probado en CI)
de la orquestacion en Spark (solo corre en Databricks).
"""
