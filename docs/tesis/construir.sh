#!/bin/sh
# El informe se construye en un orden y no en otro: cada guion busca parrafos por
# su texto, de modo que uno que corra antes de tiempo no encuentra lo que viene a
# corregir. Las figuras van al final porque anclan en parrafos que las rondas
# anteriores reescriben.
#
# Los guiones se ejecutan DESDE EL REPOSITORIO, que es donde se editan. La version
# anterior los copiaba a un directorio de trabajo, y una copia en el sentido
# equivocado se llevo por delante una tarde de correcciones sin que la
# construccion fallara: salio un documento entero, correcto y viejo.
#
# Y se construye DOS VECES. La tabla de contenido no se puede escribir antes de
# saber cuantas paginas ocupa cada capitulo, y eso solo se sabe con el PDF hecho:
# la primera pasada mide, la segunda escribe los numeros medidos. Un indice que
# diga la pagina 67 donde hay la 127 no es una errata de formato, es el primer
# defecto que el jurado encuentra sin leer una linea.
#
#   uso:  docs/tesis/construir.sh V1_4 [directorio de trabajo]
set -e
V="$1"
GUIONES=$(cd "$(dirname "$0")" && pwd)
TRABAJO="${2:-/home/claude/v08}"
PY=/home/claude/dcgov/.venv/bin/python
cd "$TRABAJO"
DOCX="Informe_Final_MCD_UPB_Velasco_$V.docx"
PDF="Informe_Final_MCD_UPB_Velasco_$V.pdf"

# El documento se comprueba ANTES de convertirlo. Los guiones cortan XML por
# posicion de texto, y un corte mal puesto produce un archivo que pesa lo que debe
# y no abre: `soffice` dice «source file could not be loaded», sin decir que parte
# ni donde, y la construccion falla cien lineas mas abajo, en el guion que mide las
# paginas, donde ya no se parece a su causa.
armar() {
    rm -f "$DOCX" "$PDF"
    (cd un && zip -q -r "../$DOCX" . -x '.*')
    "$PY" "$GUIONES/validar_docx.py" "$DOCX"
    soffice --headless --convert-to pdf "$DOCX" >/dev/null 2>&1
    test -s "$PDF" || { echo "soffice no produjo el PDF"; exit 1; }
}

rm -rf un && mkdir -p un && (cd un && unzip -q ../base.docx)
python "$GUIONES/texto.py"   >/dev/null
python "$GUIONES/ronda3.py"  >/dev/null
python "$GUIONES/ronda4.py"  >/dev/null
python "$GUIONES/ronda5.py"  >/dev/null
python "$GUIONES/anexo_c.py"
python "$GUIONES/figuras.py"

# Las paginas en blanco, y va aqui y no mas abajo. La regla es estructural -un
# parrafo vacio pegado a un salto de pagina no hace nada- y por tanto pertenece a
# la construccion de la base, junto a los demas guiones de ronda. Puesta despues de
# ronda6 separaba el documento del markdown en cuarenta y un parrafos, y el cotejo
# los informaba como correcciones sin aplicar: tenia razon, y el sitio estaba mal.
"$PY" "$GUIONES/espaciado.py" limpiar un/word/document.xml

# Los rotulos sin figura. El documento arrastraba un «Ilustración 1» cuya imagen
# ya no esta, numerado ademas en una serie distinta de la de las cuarenta figuras.
"$PY" "$GUIONES/listas.py" huerfanas un/word/document.xml

# Los datos del director, desde portada.yaml y no desde el binario. Un campo vacio
# se queda como [Completar] y la higiene lo rechaza: el guion no inventa nada.
"$PY" "$GUIONES/portada.py" un/word/document.xml
"$PY" "$GUIONES/forma.py" un/word/document.xml

# Las correcciones hechas sobre el markdown. Va DESPUES de figuras.py y ANTES de
# la tabla de contenido, y las dos cosas por la misma razon: el markdown se
# extrajo del documento terminado, de modo que la correspondencia parrafo a
# parrafo solo vale cuando las figuras ya estan puestas; y los numeros de pagina
# hay que medirlos sobre el documento ya recortado, no sobre el anterior.
"$PY" "$GUIONES/ronda6.py" un/word/document.xml "$GUIONES/informe.md"
"$PY" "$GUIONES/forma.py" un/word/document.xml --solo-referencias

# Cada ruta del repositorio que el texto nombra, convertida en enlace directo a
# GitHub. Va despues de ronda6 porque es sobre el texto definitivo, y antes de la
# tabla de contenido porque no cambia ninguna pagina.
"$PY" "$GUIONES/enlaces.py" un/word/document.xml

python "$GUIONES/tabla_de_contenido.py" ajustes un/word/settings.xml

armar                                                      # pasada 1: medir
python "$GUIONES/tabla_de_contenido.py" paginas un/word/document.xml "$PDF"
"$PY" "$GUIONES/listas.py" paginas un/word/document.xml "$PDF"
armar                                                      # pasada 2: con los numeros
python "$GUIONES/tabla_de_contenido.py" comprobar un/word/document.xml "$PDF"

# Las compuertas de salida. Se corren TODAS y se informa al final, en lugar de
# cortar en la primera: con `set -e` la higiene tapaba al cotejo, de modo que cada
# construccion revelaba un defecto, se corregia, y la siguiente revelaba el que
# habia detras. Son dos minutos de construccion cada vuelta.
FALLOS=""
compuerta() {   # compuerta <nombre> <orden...>
    local nombre="$1"; shift
    echo "--- $nombre"
    if ! "$@"; then FALLOS="$FALLOS $nombre"; fi
}

# Higiene del texto. El trabajo aplica compuertas a la bibliografia, a la tabla
# de contenido y a las figuras, y no aplicaba ninguna a su propio texto: la V1.4
# salio con cinco [Completar] en la portada, un [PENDIENTE] donde va la
# contribucion y «sesion 13» en mitad del apartado de metricas. Un jurado no
# necesita leer mas que eso para juzgar el acabado.
compuerta higiene "$PY" "$GUIONES/higiene.py" un/word/document.xml

# El cotejo. Ya no vuelca el texto del documento sobre el markdown: el markdown es
# ahora la superficie editable, y volcarlo encima borraria las correcciones que
# ronda6 no supo aplicar. Coteja, informa el residuo y corta.
compuerta cotejo "$PY" "$GUIONES/extraer.py" "$DOCX" comparar "$GUIONES/informe.md"

# Las paginas en blanco, medidas sobre el PDF y no supuestas.
compuerta espaciado "$PY" "$GUIONES/espaciado.py" comprobar "$PDF"

# Que cada entrada de la lista de figuras y de tablas anuncie la pagina en que
# esta, medida sobre el PDF y no supuesta.
compuerta listas "$PY" "$GUIONES/listas.py" comprobar un/word/document.xml "$PDF"

# La bibliografia, contra el texto que de verdad salio y no contra el markdown.
compuerta bibliografia "$PY" "$GUIONES/verificar_referencias.py" "$GUIONES/informe.md"

if [ -n "$FALLOS" ]; then
    echo
    echo "compuertas en rojo:$FALLOS"
    echo "$DOCX queda construido, y no se entrega asi."
    exit 1
fi
echo
echo "$DOCX: todas las compuertas en verde."
