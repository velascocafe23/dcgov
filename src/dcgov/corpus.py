"""Corpus sintetico fiel al esquema que declara el DDI de EEVV 2023.

El microdato oficial no esta en el repositorio -`data/` no se versiona- y
tampoco se puede redistribuir. Este modulo construye, solo con el DDI
versionado en `docs/fuentes/`, un corpus con los mismos nombres de columna y
las mismas categorias que el fichero F35, para que el arnes, el bloque de
control y su auditoria se puedan ejercer y verificar sin descargar nada.

QUE ES FIEL Y QUE NO. Fiel al **esquema**: las 39 variables del fichero, sus
categorias declaradas y su representacion. No fiel a la **distribucion
conjunta** de los nacimientos: cada variable se muestrea uniformemente sobre
sus categorias salvo los grupos cuya correspondencia fija el propio documento.
De ahi la unica regla de lectura que importa: una frecuencia medida sobre este
corpus no es una estimacion de nada, y la poblacion real de cada familia del
bloque de control la mide `experiments/eevv_2023/prepare.py` sobre el `.sav`.

POR QUE HAY ACOPLES. Con 39 columnas independientes, el 99,3 % de las filas
viola alguna instancia de la taxonomia de forma nativa; el censo las retira
todas y no queda nada que corromper ni nada que proteger. Cada acople de aqui
reproduce una definicion de la fuente y va anotado con la instancia que la
expresa. Lo que no se acopla queda declarado: la pareja departamento-municipio,
que exige DIVIPOLA, y una fraccion de la correspondencia de gestacion, para que
el corpus conserve violaciones nativas que el censo tenga que encontrar.

El corpus de `tests/conftest.py` es otro y seguira siendo otro: alli las
columnas son independientes a proposito, porque lo que esa fixture prueba es
que el motor no confunde una violacion nativa con una corrupcion inyectada.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from .fuentes import variables_ddi
from .seeds import rng

DDI_EEVV_2023 = Path(__file__).resolve().parents[2] / "docs/fuentes/COL-DANE-EEVV-2023.xml"
FICHERO_EEVV_2023 = "F35"

PARES_GES = ((1, 1), (2, 2), (3, 3), (3, 4), (4, 4), (5, 5))
"""Correspondencias admisibles entre `t_ges` y `t_ges_agru_cie` (B3).

Sus cortes difieren en la semana 37 -«De 28 a 37» frente a «De 37 a 41»-, de
modo que (3,4) es legitimo y es la familia C7 del bloque de control.
"""

PARES_REGIMEN = ((1, 1), (2, 2), (3, 5), (4, 4), (5, None), (9, 9))
"""Combinaciones de `seg_social` e `idclasadmi` que el instrumento admite (B2,
B26, B27, B28). El par (5, None) es la familia C10: quien no esta asegurada no
tiene entidad administradora que declarar."""

FRACCION_GES_ROTA = 0.05
"""Filas que rompen la correspondencia de gestacion a proposito, para que el
censo tenga violaciones nativas que retirar antes de formar el bloque C."""


def _texto(valor: object) -> str | None:
    return None if valor is None else str(valor)


def eevv_conforme(
    n: int = 50_000,
    etiqueta: str = "corpus:eevv_conforme",
    ddi: str | Path = DDI_EEVV_2023,
    fichero: str = FICHERO_EEVV_2023,
) -> pd.DataFrame:
    """Corpus del esquema F35 conforme con las definiciones cruzadas del DDI.

    Args:
        n: filas.
        etiqueta: etiqueta de la que se deriva la semilla. La misma etiqueta da
            exactamente el mismo corpus, aqui y en otra maquina.
        ddi: documento del que se leen las variables y sus categorias.
        fichero: fichero del DDI (F35 es nacimientos 2023).
    """
    g = rng(etiqueta)
    datos: dict[str, list] = {}
    for var in variables_ddi(ddi, fichero):
        codigos = [c for c, _ in var.categorias if c and c != '"']
        if len(codigos) >= 2:
            datos[var.nombre] = [str(int(c)) if c.isdigit() else c for c in g.choice(codigos, size=n)]
        else:
            datos[var.nombre] = [None] * n
    frame = pd.DataFrame(datos)

    # Paridad, multiplicidad y embarazos. El DDI solo etiqueta el codigo de
    # faltante de n_emb, de modo que no hay categorias de las que muestrear. La
    # paridad se concentra en los primeros valores; uniforme sobre 1-22 dejaria
    # a B8 y a la familia C8 sin primeros embarazos, que es donde ambas viven.
    hijos = pd.Series(g.geometric(0.45, size=n)).clip(upper=22).to_numpy()
    multiples = g.choice([1, 1, 1, 1, 1, 1, 1, 1, 2, 3], size=n)
    primeros = g.random(n) < 0.4
    # B8: en un primer embarazo los hijos nacidos vivos no superan la
    # multiplicidad del parto presente, porque no hay historia previa.
    hijos = [int(m) if p else int(h) for h, m, p in zip(hijos, multiples, primeros)]
    frame["mul_parto"] = [str(int(m)) for m in multiples]
    frame["n_hijosv"] = [str(h) for h in hijos]
    frame["n_emb"] = [
        "1" if p else str(h + int(d)) for h, p, d in zip(hijos, primeros, g.integers(0, 3, size=n))
    ]

    ges = g.integers(0, len(PARES_GES), size=n)
    rota = g.random(n) < FRACCION_GES_ROTA
    frame["t_ges"] = [str(PARES_GES[i][0]) for i in ges]
    frame["t_ges_agru_cie"] = [
        str(1 if r and PARES_GES[i][1] != 1 else PARES_GES[i][1]) for i, r in zip(ges, rota)
    ]

    regimen = g.integers(0, len(PARES_REGIMEN), size=n)
    frame["seg_social"] = [str(PARES_REGIMEN[i][0]) for i in regimen]
    frame["idclasadmi"] = [_texto(PARES_REGIMEN[i][1]) for i in regimen]

    # B29, B30 y B31: el campo que precisa el sitio solo se diligencia cuando el
    # sitio es "Otro"; el departamento de residencia, cuando el pais es
    # Colombia; la fecha del hijo anterior, cuando hay hijo anterior. Fuera de
    # esos casos la celda vacia es la respuesta correcta y no un dato faltante.
    frame["otro_sit"] = [t if s == "3" else None for s, t in zip(frame["sit_parto"], frame["otro_sit"])]
    en_colombia = g.random(n) < 0.97
    frame["codpres"] = ["170" if c else p for c, p in zip(en_colombia, frame["codpres"])]
    frame["codptore"] = [d if c else None for c, d in zip(en_colombia, frame["codptore"])]
    frame["fecha_nacm"] = [None if h <= 1 else "15/06/2019" for h in hijos]

    # B4, B5, B6, B7, B9 y B10: cada una niega una combinacion concreta, y el
    # corpus no la produce. El valor de reemplazo es el primero admisible, no
    # uno al azar, para que el acople no introduzca azar sin declarar.
    frame["peso_nac"] = [
        "5" if int(t) in (1, 2) and p == "8" else p for t, p in zip(frame["t_ges"], frame["peso_nac"])
    ]
    frame["numconsul"] = [
        "3" if int(t) == 1 and 18 <= int(c) < 99 else c for t, c in zip(frame["t_ges"], frame["numconsul"])
    ]
    frame["aten_par"] = [
        "1" if (tp, ap, sp) == ("2", "5", "2") else ap
        for tp, ap, sp in zip(frame["tipo_parto"], frame["aten_par"], frame["sit_parto"])
    ]
    frame["edad_madre"] = [
        "3" if int(e) in (1, 2) and h >= 6 else e for e, h in zip(frame["edad_madre"], hijos)
    ]
    frame["niv_edum"] = [
        "3" if int(e) == 1 and int(nv) in (11, 12) else nv
        for e, nv in zip(frame["edad_madre"], frame["niv_edum"])
    ]
    frame["apgar2"] = [
        "9" if int(a1) != 99 and int(a1) >= 8 and int(a2) != 99 and int(a2) <= 2 else a2
        for a1, a2 in zip(frame["apgar1"], frame["apgar2"])
    ]

    frame.insert(0, "row_id", range(n))
    frame.index = frame["row_id"].to_numpy()
    return frame
