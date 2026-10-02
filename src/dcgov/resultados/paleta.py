"""Verificacion de la paleta de las figuras, calculada y no mirada.

Las figuras de este trabajo codifican informacion con color, y la pregunta de si
dos colores se distinguen no se responde mirandolos: se responde midiendo. Aqui
se mide.

El procedimiento es el habitual en accesibilidad de graficos: se pasa cada color
a OKLab, que es el espacio donde una distancia euclidiana se aproxima a una
diferencia percibida; se simula como lo ve una persona con deuteranopia y con
protanopia con la matriz de Vienot, Brettel y Mollon (1999); y se exige que cada
par de colores adyacentes de la serie siga separado despues de la simulacion.

El par verde-rojo, que es el primero que se le ocurre a cualquiera para «bien y
mal», falla esta prueba: bajo deuteranopia los dos convergen al mismo amarillo
pardo. Por eso no aparece en ninguna figura del informe, y por eso el estado de
una celda lleva siempre una marca ademas de un relleno.

    python -m dcgov.resultados.paleta
"""

from __future__ import annotations

from dataclasses import dataclass

# Umbrales. Los dos primeros acotan la banda de luminosidad y el croma minimo
# para que ningun color se lea como gris; los dos siguientes son las distancias
# minimas en OKLab x100 bajo vision normal y bajo CVD.
BANDA_L = (0.40, 0.72)
CROMA_MINIMO = 0.05
SEPARACION_NORMAL = 15.0
SEPARACION_CVD = 8.0
CONTRASTE_MINIMO = 3.0

# Con codificacion secundaria -trama, marca o rotulo directo- el color deja de
# ser el unico canal de identidad y el minimo baja, pero no desaparece.
SEPARACION_NORMAL_TRAMA = 12.0
SEPARACION_CVD_TRAMA = 6.0


def _lineal(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgb(hexa: str) -> tuple[float, float, float]:
    h = hexa.lstrip("#")
    return tuple(int(h[i : i + 2], 16) / 255 for i in (0, 2, 4))  # type: ignore[return-value]


def oklab(hexa: str) -> tuple[float, float, float]:
    """OKLab de un color en notacion hexadecimal (Bjorn Ottosson, 2020)."""
    r, g, b = (_lineal(c) for c in rgb(hexa))
    l_ = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m_ = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s_ = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (
        0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
        1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
        0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_,
    )


def croma(hexa: str) -> float:
    _, a, b = oklab(hexa)
    return (a * a + b * b) ** 0.5


def luminosidad(hexa: str) -> float:
    return oklab(hexa)[0]


def _hexa(r: float, g: float, b: float) -> str:
    def canal(c: float) -> int:
        c = max(0.0, min(1.0, c))
        s = 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
        return max(0, min(255, round(s * 255)))

    return f"#{canal(r):02X}{canal(g):02X}{canal(b):02X}"


# Matrices de simulacion en RGB lineal (Vienot, Brettel y Mollon, 1999).
_CVD = {
    "deuteranopia": ((0.625, 0.375, 0.0), (0.700, 0.300, 0.0), (0.0, 0.300, 0.700)),
    "protanopia": ((0.567, 0.433, 0.0), (0.558, 0.442, 0.0), (0.0, 0.242, 0.758)),
    "tritanopia": ((0.950, 0.050, 0.0), (0.0, 0.433, 0.567), (0.0, 0.475, 0.525)),
}


def simular(hexa: str, tipo: str) -> str:
    """El color tal como lo ve una persona con el tipo de dicromacia indicado."""
    r, g, b = (_lineal(c) for c in rgb(hexa))
    m = _CVD[tipo]
    return _hexa(*(fila[0] * r + fila[1] * g + fila[2] * b for fila in m))


def distancia(a: str, b: str) -> float:
    """Distancia euclidiana en OKLab, x100: la escala en la que 8 es el minimo util."""
    pa, pb = oklab(a), oklab(b)
    return 100 * sum((x - y) ** 2 for x, y in zip(pa, pb)) ** 0.5


def contraste(a: str, b: str) -> float:
    """Razon de contraste de WCAG entre dos colores."""

    def relativa(h: str) -> float:
        r, g, bl = (_lineal(c) for c in rgb(h))
        return 0.2126 * r + 0.7152 * g + 0.0722 * bl

    la, lb = relativa(a), relativa(b)
    claro, oscuro = max(la, lb), min(la, lb)
    return (claro + 0.05) / (oscuro + 0.05)


def _coma(texto: str) -> str:
    """Punto decimal a coma: el documento esta en castellano y la figura tambien."""
    return texto.replace(".", ",")


@dataclass(frozen=True)
class Comprobacion:
    nombre: str
    medida: str
    exigencia: str
    pasa: bool
    detalle: str = ""


def verificar(serie, superficie: str = "#FFFFFF", trama: bool = False) -> list[Comprobacion]:
    """Las siete comprobaciones, sobre *todos* los pares de la serie.

    Todos los pares y no solo los contiguos: una figura de cuatro series pinta
    la primera junto a la cuarta, y comprobar unicamente los pares vecinos fue
    exactamente el error que dejo pasar la paleta retirada.

    `trama=True` aplica los minimos relajados que admite una serie con
    codificacion secundaria. No es una excusa: la serie tiene que llevar trama de
    verdad, y `graficos.relleno_serie` es quien la pone.
    """
    from itertools import combinations

    ls = [luminosidad(c) for c in serie]
    cs = [croma(c) for c in serie]
    pares = list(combinations(serie, 2))
    normales = [distancia(a, b) for a, b in pares]
    contrastes = [contraste(c, superficie) for c in serie]
    min_normal = SEPARACION_NORMAL_TRAMA if trama else SEPARACION_NORMAL
    min_cvd = SEPARACION_CVD_TRAMA if trama else SEPARACION_CVD
    con_trama = " con trama" if trama else ""

    salida = [
        Comprobacion(
            "Banda de luminosidad",
            _coma(f"{min(ls):.2f} – {max(ls):.2f}"),
            _coma(f"dentro de {BANDA_L[0]:.2f} – {BANDA_L[1]:.2f}"),
            BANDA_L[0] <= min(ls) and max(ls) <= BANDA_L[1],
            "ningún color se lee como casi blanco ni como casi negro",
        ),
        Comprobacion(
            "Croma mínimo",
            _coma(f"{min(cs):.3f}"),
            _coma(f"≥ {CROMA_MINIMO:.2f}"),
            min(cs) >= CROMA_MINIMO,
            "ningún color de serie se confunde con el gris del texto",
        ),
        Comprobacion(
            "Separación en visión normal",
            _coma(f"{min(normales):.1f}"),
            f"≥ {min_normal:.0f}{con_trama}",
            min(normales) >= min_normal,
            f"el peor de los {len(pares)} pares de la serie, en OKLab ×100",
        ),
    ]
    for tipo in ("deuteranopia", "protanopia", "tritanopia"):
        ds = [distancia(simular(a, tipo), simular(b, tipo)) for a, b in pares]
        salida.append(
            Comprobacion(
                f"Separación bajo {tipo}",
                _coma(f"{min(ds):.1f}"),
                f"≥ {min_cvd:.0f}{con_trama}",
                min(ds) >= min_cvd,
                "simulación de Viénot, Brettel y Mollon (1999)",
            )
        )
    salida.append(
        Comprobacion(
            "Contraste con la superficie",
            _coma(f"{min(contrastes):.2f}:1"),
            _coma(f"≥ {CONTRASTE_MINIMO:.1f}:1"),
            min(contrastes) >= CONTRASTE_MINIMO,
            f"cada color contra {superficie}",
        )
    )
    return salida


PALETA_RETIRADA = ["#1F6FA8", "#D97706", "#7C4DA0", "#2C7D6B", "#A3365A"]
"""La paleta que este trabajo uso hasta que se escribio esta verificacion.

Se conserva porque es el contraejemplo mas honesto que hay a mano: fue elegida a
ojo, se dio por accesible, y la primera medicion la suspendio. Su azul y su
morado quedan a 13,4 de separacion en vision normal, por debajo del minimo de
15, y su verde azulado y su morado a 6,8 bajo dicromacia, por debajo de 8. El
error no era el color de ninguno de los cinco: era haber comprobado solo los
pares contiguos de la serie cuando una figura usa varios a la vez."""


def contraejemplo(superficie: str = "#FFFFFF") -> list[Comprobacion]:
    """La paleta retirada, para que la verificacion tenga mordida.

    Una comprobacion que nada suspende no comprueba nada. Esta suspende la
    paleta que el propio trabajo venia usando, que es la razon por la que hay
    paleta nueva.
    """
    return verificar(PALETA_RETIRADA, superficie)


def main() -> None:
    from . import graficos

    for titulo, serie in (
        ("Paleta sin trama (tres series)", graficos.SERIES_SEGURAS),
        ("Paleta con trama (cinco series)", graficos.SERIES),
        ("Contraejemplo: la paleta retirada", PALETA_RETIRADA),
    ):
        trama = serie is graficos.SERIES
        print(f"\n{titulo}: {', '.join(serie)}")
        for c in verificar(serie, trama=trama):
            print(f"  [{'ok  ' if c.pasa else 'FALL'}] {c.nombre:34} {c.medida:>14}  exige {c.exigencia}")


if __name__ == "__main__":
    main()
