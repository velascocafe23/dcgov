# Catálogo de figuras del informe

Las figuras del documento, en SVG y PNG, con el índice en `indice.csv`. Ninguna
lleva cifras escritas a mano: todas se construyen desde lo que dejaron las
corridas, de modo que repetir el experimento repite las figuras.

Para regenerarlas:

```bash
make demo-pipeline   # la ejecución real de Bronze a Silver (Spark + DQX)
make catalogo        # el banco adversario y las 37 figuras
```

## Qué contiene cada bloque

| Bloque | Figuras | De dónde salen las cifras |
|---|---|---|
| **A · El problema** | `a01`–`a08` | El registro de la taxonomía: formas, instancias, facetas, bloque de control |
| **B · Las líneas base** | `b01`–`b12` | Las tablas por instancia y la comparativa de `docs/resultados/sesion4/` |
| **C · La autoría** | `c01`–`c06` | La corrida de `run_autoria.py` y el banco adversario de `dcgov.autoria.banco` |
| **D · La operación** | `d01`–`d06` | La ejecución real de `run_pipeline.py` sobre 50.000 filas |
| **E · El rigor** | `e01`–`e05` | El preregistro, la suite de pruebas y la verificación de la paleta |

## Dos figuras que conviene leer juntas

- **`b09`** y **`b10`** son el resultado central: de las 12 instancias que
  relacionan dos o más campos, ninguna línea sin documentación cubre ninguna.
- **`d04`** verifica el enrutamiento contra el ledger en vez de suponerlo: lo
  que mide no es la calidad de las reglas sino la del motor que las aplica.

## Accesibilidad

La paleta se verifica con `make paleta`, sobre todos los pares de la serie y
bajo las tres dicromacias. Las tres primeras series pasan la verificación
estricta; la cuarta y la quinta llevan trama, porque sin ella no pasarían. El
estado de una celda nunca se codifica solo con color: siempre lleva marca.
