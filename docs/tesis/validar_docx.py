"""Que el .docx sea un .docx antes de intentar convertirlo.

Los guiones de construccion cortan y pegan XML por posicion de texto. Cuando un
corte cae mal -y uno cayo: el parrafo que se queria retirar vivia dentro de un
cuadro de texto, de modo que el patron de parrafo abarcaba desde el `<w:p>` que
envuelve el cuadro hasta el `</w:p>` de dentro- el archivo sale armado, pesa lo
que tiene que pesar y no sirve. Word lo rechaza y `soffice` dice «source file
could not be loaded», sin decir que parte ni donde.

Esta comprobacion lo dice en el sitio y con el nombre de la parte. Es barata y
corre en cada armado, que es lo que la hace util: el defecto aparecia cien lineas
mas abajo, en el guion que mide las paginas, y ahi ya no se parecia a su causa.
"""

from __future__ import annotations

import sys
import xml.dom.minidom
import zipfile
from pathlib import Path


def partes_invalidas(docx: Path) -> list[str]:
    z = zipfile.ZipFile(docx)
    malas = []
    for nombre in z.namelist():
        if not nombre.endswith(".xml"):
            continue
        try:
            xml.dom.minidom.parseString(z.read(nombre))
        except Exception as exc:  # noqa: BLE001 - cualquier fallo de forma vale
            malas.append(f"{nombre}: {exc}")
    return malas


if __name__ == "__main__":
    problemas = partes_invalidas(Path(sys.argv[1]))
    if problemas:
        sys.exit("XML invalido en el documento:\n  " + "\n  ".join(problemas))
    print("documento bien formado")
