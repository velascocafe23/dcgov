# Reproducir, y adoptar

Dos cosas distintas, y conviene no confundirlas:

- **Reproducir** es volver a obtener las cifras de este trabajo. Lo hace quien
  evalúa el resultado: el jurado, un revisor, cualquiera que quiera comprobar
  que la tabla de la sustentación sale de donde dice.
- **Adoptar** es usar dcgov sobre otra fuente. Lo hace una organización que
  tiene sus propios datos, su propia documentación y ningún interés en EEVV
  Nacimientos 2023.

Las dos están abajo, y ninguna requiere pedirle nada al autor.

---

## 1 · Reproducir sin descargar nada

Lo que se puede comprobar en un entorno limpio, en minutos, sin datos y sin
cuenta en ninguna nube:

```bash
git clone <repositorio> && cd dcgov
make reproducir
```

Eso corre, en este orden: la suite de pruebas; las tres demostraciones
autocontenidas; el bloque de control; la compuerta de forma frente al banco
adversario; la validación del contrato contra ODCS v3.1.0 y el perfil de
procedencia; **la verificación contra el manifiesto**; la cota del criterio de
acierto; el entorno exacto en que corrió, para pegarlo en un acta; y, al final,
**el recálculo de la tabla comparativa publicada**.

El recálculo va último a propósito, y desde el 8 de octubre de 2026 **sale en verde**:
el paquete que lo hace posible (`make exportar-recalculo`, una sola vez, en la máquina
con los microdatos) está versionado en `docs/resultados/recalculo/` con su suma, y
recompone las 806 cifras de la tabla publicada sin descargar la fuente; desde el 15 de
octubre de 2026 lo mismo vale para el segundo caso de estudio (`make recalcular-defunciones`,
1.106 cifras, paquete en `docs/resultados/recalculo/defunciones/`). Está al final
para que lo que no depende de él (el manifiesto, la cota) llegue a verificarse antes
de que la compuerta corte.

Una advertencia sobre el entorno: `databricks-connect` sustituye a `pyspark` por
una compilación que solo abre sesiones remotas. Si el entorno lo trae (porque se
instaló para trabajar contra el espacio de Databricks), las pruebas que necesitan
Spark local se omiten diciéndolo en vez de fallar, y `make reproducir` termina en
verde sin ejercerlas. Para correrlas de verdad: `make spark-local`, que quita
`databricks-connect` y reinstala `pyspark`. Spark local necesita además un
Java 17 en la máquina (`sudo apt install -y openjdk-17-jre-headless` en Ubuntu
o WSL); sin Java las mismas pruebas se omiten diciéndolo.

Con contenedor, si lo que se quiere es descartar el entorno como explicación:

```bash
docker build -t dcgov . && docker run --rm dcgov
```

### Qué significa que termine en verde

Que el instrumento funciona, que **las entradas versionadas son las mismas** y
que **las cifras de la tabla comparativa se volvieron a calcular desde sus
insumos y salieron idénticas**, hasta la última celda del desglose por
instancia.

Lo que no significa: que se hayan vuelto a *producir* las detecciones. Ese
tramo —perfilar el corpus, pedirle reglas al modelo, aplicarlas con DQX— sí
necesita los microdatos, y está en la sección 2.

### El recálculo, por separado

```bash
make recalcular                 # primer caso, nacimientos (806 cifras)
make recalcular-defunciones     # segundo caso, defunciones no fetales (1.106 cifras)
```

Recompone la tabla comparativa y el desglose por instancia de cada línea desde
el ledger publicado sin microdato y las detecciones archivadas, y los compara
con lo publicado celda por celda. **Sin tolerancia**: las detecciones están
congeladas en el repositorio y la evaluación es determinista, de modo que una
cifra que se mueve un milésimo es un defecto. Qué se retiró del ledger para
poder publicarlo, y por qué solo eso, está en
[`docs/resultados/recalculo/README.md`](docs/resultados/recalculo/README.md).

## 2 · Reproducir las cifras del experimento

Hace falta el corpus. Son cuatro pasos y el primero es el único que no es una
orden.

**Obtener la fuente.** Catálogo 843 del Archivo Nacional de Datos del DANE,
archivo `BD-EEVV-Nacimientos-2023` (ZIP, requiere registro con correo).
Descomprimir en `data/raw/`. La suma esperada está en
[`data/README.md`](data/README.md) y la vuelve a comprobar `make prepare-eevv`:

```
e6db2a924c88d5b5a01f94714cabb0089eb9ac8e7aa7339e50ab5c154ff9da39
```

Si esa suma no coincide, pare. Todo lo que viene después mide algo distinto.

```bash
make reproduce-eevv      # verifica el .sav, censa, selecciona trampas e inyecta
make exportar-recalculo  # publica el ledger sin microdato, para que otros recalculen
make subir-eevv          # sube corpus, ledger y nativas al volumen
make lineas-base         # ejecuta L1-L5 en Databricks y deja los resultados
make recoger SALIDA=<marca de tiempo> DESTINO=docs/resultados/mi_corrida
make verificar-reproduccion
```

Los tres del medio piden un espacio de trabajo de Databricks con Unity Catalog
y la CLI autenticada. Los otros tres, no.

`make exportar-recalculo` es el paso que convierte una corrida propia en una
corrida que **otros** pueden recalcular: escribe en
[`docs/resultados/recalculo/`](docs/resultados/recalculo) el ledger sin las dos
columnas de microdato y la lista de violaciones nativas. Se versionan los dos y
se vuelve a escribir el manifiesto (`make manifiesto`), que ya los declara
entre sus entradas.

## 3 · Qué tiene que salir igual, y qué no puede

Esta es la parte que suele faltar en un paquete de replicación, y la que
decide si una diferencia es un hallazgo o es ruido.

| Línea | De dónde salen sus reglas | ¿Coincidencia exacta? |
|---|---|---|
| **L1** | perfilador de DQX sobre el corpus congelado | **sí** |
| **L3** | metadatos estructurales del DDI | **sí** |
| L2 | modelo de lenguaje con estadísticas de los datos | no, ±0,05 |
| L4 | dcgov: modelo + DDI + manual + citas + censo + revisión | no: ±0,07 en recall y ±3 instancias cubiertas (medido) |
| L5 | mismo modelo y mismos documentos, sin el proceso | no: ±0,07 en recall y ±3 instancias cubiertas (tomado de L4) |

L1 y L3 derivan de entradas versionadas por un camino sin azar: si a un tercero
le sale otro número, hay un defecto, y hay que buscarlo. L2, L4 y L5 le piden
reglas a un modelo de lenguaje, que no devuelve lo mismo dos veces ni con
temperatura cero, y cuya versión cambia bajo el mismo nombre. Exigirles
coincidencia exacta declararía irreproducible lo que funciona; no exigirles nada
declararía reproducible cualquier cosa. Para L4 la tolerancia está **medida**:
la iteración 3 se corrió dos veces con la misma entrada (`sesion10` y
`sesion10c`, misma huella) y las dos corridas difieren en tres instancias
cubiertas (24 frente a 21: B21, B9, B26 y B32 en una, B29 en la otra) y 0,069 de
recall, sin cambiar modelo ni temperatura. Esa es la única varianza estimada del
experimento y es la tolerancia que se declara; una repetición que se mueva más de
eso es un hallazgo. L5 se corrió una vez por iteración y hereda la tolerancia de
L4 por falta de medida propia. En sentido estricto L4 y L5 están documentadas
(entrada con huella, tope de salida, modelo y fecha) y no son repetibles
exactamente, y así se declara en el informe, que reporta L4 como el rango de las
dos corridas.

La tolerancia de ±0,05 es **declarada y no medida**: con una sola corrida de L2
no hay varianza estimada. Queda escrita para que se sepa contra qué se está
comparando, y para que la segunda corrida la corrija.

```bash
make verificar-reproduccion    # aplica exactamente esa tabla
```

El verificador informa **primero las entradas**. Una entrada distinta invalida
la comparación de todas las cifras que vengan después, y el ledger es la
primera de todas: dos corridas con sumas de ledger distintas no son la misma
medición repetida, son dos mediciones de cosas distintas.

## 4 · Adoptar dcgov sobre una fuente propia

Hace falta una cosa que no es técnica: **documentación de la fuente, en texto**.
Un diccionario de datos, una norma interna, una ficha técnica. Lo que importa es
que tenga localizadores estables —un identificador de variable, un número de
apartado— a los que una cita pueda apuntar y contra los que se pueda verificar
carácter por carácter. Un PDF escaneado sin capa de texto no sirve.

```bash
cp plantilla/fuente.ejemplo.yaml plantilla/mi_fuente.yaml
$EDITOR plantilla/mi_fuente.yaml
make adoptar FUENTE=plantilla/mi_fuente.yaml
```

Sale un armazón de contrato con el esquema de la tabla, la clave de fila y la
huella del documento; el texto exacto que recibiría la superficie de autoría; y
la lista de lo que falta, encabezada por los reproches del validador.

**El armazón no valida, y es lo correcto.** No tiene ninguna regla ejecutable, y
un contrato que no afirma nada no protege nada. Dejarlo pasar permitiría que una
fuente figurara como gobernada por estar declarada, que es la forma más común de
que un catálogo de datos mienta.

Lo que sigue son cuatro pasos, en este orden:

1. **Proponer.** `notebooks/autoria.py` con su documento, o a mano con
   `dcgov.contrato.perfil.construir_regla`. Cada regla cita el documento por
   cada variable que invoca.
2. **Censar.** `dcgov censar` ejecuta cada propuesta contra sus datos limpios.
   Lo que los datos refutan vuelve a revisión, **venga de donde venga**. Es una
   compuerta y no un informe.
3. **Revisar.** Alguien decide y firma. La decisión se escribe junto a la regla,
   y lo rechazado queda en el acta de la corrida.
4. **Desplegar.** `dcgov validar-contrato`, y el contrato al paso Bronze→Silver
   (`notebooks/pipeline_bronze_silver.py`).

### La primera regla que conviene escribir

No la más fácil: **una que relacione dos columnas**. Una regla de una sola
columna —no nula, dentro de un dominio, entre dos límites— la induce un
perfilador de los datos en un minuto y no necesita documento ni a usted. Las
que relacionan dos columnas son las que ninguna herramienta que mire solo los
datos puede proponer, porque la combinación que el proceso admite está en la
prosa de la norma y no en la tabla. En este experimento son 12 de 31 tipos de
fallo, y las tres líneas que no leen el documento cubren **0**.

### Y lo que no hay que hacer

No tome los dominios de los valores que aparecen en la muestra. Una regla así
dice «lo que hubo en enero» y no «lo que el proceso admite», y el primer valor
legítimo que no estaba en enero entra a cuarentena sin que nadie pueda explicar
por qué. Es el modo de fallo que L1 exhibe en este experimento: 0,92 % de falsos
positivos sobre filas que no tienen nada de malo.

## 5 · El tablero

```bash
make publicar-resultados                      # las corridas, a tablas Delta
make tablero-publicar WAREHOUSE=<id>          # crea o actualiza el tablero
```

Dos páginas: los resultados del experimento y la frontera en operación. Para
apuntarlo a otro catálogo:

```bash
make tablero-resultados CATALOGO=mi_catalogo ESQUEMA=gobierno
```

## 6 · Si algo no cuadra

- **`make verificar-reproduccion` señala una entrada.** Compare la suma; es un
  fichero distinto, no un resultado distinto.
- **`make recalcular` dice que falta el paquete de recálculo.** La corrida que
  verifica no es `sesion10` ni `sesion10c`, que lo llevan. Lo produce quien tenga
  los microdatos, con `make exportar-recalculo`, y no se puede reconstruir desde
  el repositorio.
- **`make recalcular` señala `ledger`.** El ledger exportado no sale de la
  corrida que se está verificando. Son dos mediciones distintas y ninguna cifra
  de abajo es comparable.
- **Señala una cifra de L1 o L3.** Es un defecto. Son deterministas.
- **Señala una cifra de L2, L4 o L5 fuera de ±0,05.** Mire primero la versión
  del modelo: `notas.json` de la corrida la registra junto a la huella del
  texto exacto que recibió.
- **`make prepare-eevv` rechaza el `.sav`.** El productor republica el archivo
  sin cambiar de nombre. Anote la suma que obtuvo y la fecha de descarga: es un
  hallazgo sobre la fuente, no sobre este código.
- **Falta un fichero de una corrida.** Las corridas publicadas están en
  `docs/resultados/`; `make recoger` trae una del volumen.

---

El anexo metodológico de reproducibilidad, redactado para la monografía, está en
[`docs/reproducibilidad.md`](docs/reproducibilidad.md). Este documento es el
operativo: ahí se explica el régimen, aquí se ejecuta.

El paquete de recálculo, la adjudicación de las fichas y la corrida corregida de
la iteración 3 están producidos y publicados (`docs/resultados/sesion10/recalculo`,
`docs/resultados/sesion10/adjudicacion`, `docs/resultados/sesion10c`). Lo que queda
por producir (la adjudicación humana externa, réplicas de L5 y una L5 con la
pasada de pares) está en [`docs/campana_de_medicion.md`](docs/campana_de_medicion.md)
y en el README. Este documento reproduce lo publicado; ese produce lo que falta.
