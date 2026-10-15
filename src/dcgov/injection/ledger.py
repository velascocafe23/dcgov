"""Ledger de verdad-terreno.

Registra, para cada corrupcion aplicada, que registro se toco, que columna, que
valor tenia y cual quedo. Sin este archivo no hay evaluacion posible: es lo que
convierte un dataset sucio en un instrumento de medicion.

Cada anotacion lleva dos identificadores que responden preguntas distintas
(ADR-002):

- `strategy`: el mecanismo de corrupcion (`E06_desplazamiento_de_categoria`).
  Es agnostico al dominio. Con el se argumenta la validez interna: que la
  corrupcion se produjo de forma controlada y reproducible.
- `instance`: la expectativa del dominio que la corrupcion viola
  (`B3_ges_doble_codificacion`). Con ella se mide la cobertura. Puede ir vacia
  cuando el plan inyecta sin declarar expectativa, como en el demo.

Incluye ademas el bloque de trampas: registros legitimos, raros pero correctos,
que NO fueron corrompidos. Toda deteccion sobre ellos es un falso positivo.

Esquema v2 (sesion 3). El v1 tenia una sola columna `error_type` que mezclaba
ambas nociones; `load` lo sigue leyendo para no invalidar ledgers archivados.

Y una tercera forma, la publicable: el mismo ledger sin las dos columnas que
transcriben celdas del archivo del DANE. Existe porque sin ella nadie ajeno al
autor puede recalcular una sola cifra publicada, y con ella se recalculan todas
sin descargar la fuente. `exportar_publicable` la escribe y `load` la reconoce
sola; `COLUMNAS_DE_MICRODATO` argumenta por que son esas dos y no otras.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import pandas as pd

SCHEMA_VERSION = 2

LEDGER_COLUMNS = [
    "row_id",
    "column",
    "strategy",
    "instance",
    "original_value",
    "injected_value",
    "is_trap",
    "rationale",
]

_COLUMNAS_V1 = [
    "row_id",
    "column",
    "error_type",
    "original_value",
    "injected_value",
    "is_trap",
    "rationale",
]

ROW_LEVEL = "*"
"""Columna comodin: la anotacion refiere a la fila entera (duplicados, trampas)."""

COLUMNAS_DE_MICRODATO = ("original_value", "injected_value")
"""Las unicas dos columnas del ledger que llevan microdato de la fuente.

Importa poder sostener esta frase columna por columna, porque de ella depende
que el ledger se pueda publicar, y publicarlo es lo que permite a un tercero
recalcular las cifras sin pedirle nada al autor ni al DANE.

Llevan microdato:

- `original_value` transcribe literalmente la celda que traia el archivo
  oficial. No hay nada que argumentar.
- `injected_value` lo reconstruye cuando la estrategia es invertible: E06
  desplaza la categoria un paso dentro de un dominio que el DDI publica, de
  modo que con el valor desplazado y el dominio se despeja el original. E03
  suma sobre el valor que habia. Publicar el sustituto y no el original seria
  publicar el original en clave.

No llevan microdato, y por eso se quedan:

- `row_id` es el indice posicional que asigna este proyecto
  (`frame.insert(0, "row_id", range(len(frame)))` en `prepare.py`, leido luego
  por `frame.itertuples(index=True)` en `preparacion.py`). Apunta a una
  posicion del archivo del DANE, no a su contenido: sin el archivo delante no
  dice nada, y con el archivo delante no dice nada que el archivo no diga.
- `column`, `strategy`, `instance` e `is_trap` salen del plan de inyeccion
  (`experiments/eevv_2023/config.yaml`) y del registro de la taxonomia, los dos
  versionados en este repositorio.
- `rationale` se construye solo con literales del plan -`condition_column`,
  `condition_value`, `referencia`- o con un `row_id` del proyecto. Ninguna de
  sus formas lee una celda.

Retirar estas dos columnas es una condicion de uso de la fuente (ver
`data/README.md`), no una preferencia de formato: `tests/test_recalculo.py`
falla si una de ellas vuelve a aparecer en la exportacion.
"""

COLUMNAS_PUBLICABLES = ("row_id", "column", "strategy", "instance", "is_trap", "rationale")
"""Lista de permitidos, escrita a mano y no derivada por resta.

Derivarla como «todo lo que no esta en `COLUMNAS_DE_MICRODATO`» haria que una
columna nueva del esquema se publicara por omision, y el error que importa
evitar no es publicar poco: es publicar una celda de la fuente sin que nadie lo
haya decidido. Con dos listas explicitas, una columna nueva no cae en ninguna y
`exportar_publicable` se niega a escribir hasta que alguien la clasifique.
"""


@dataclass
class Entry:
    """Una anotacion de verdad-terreno."""

    row_id: Any
    column: str
    strategy: str
    original_value: Any = None
    injected_value: Any = None
    is_trap: bool = False
    rationale: str = ""
    instance: str = ""
    # `instance` va al final para no desplazar los argumentos posicionales del
    # esquema v1. El orden de columnas del CSV lo fija LEDGER_COLUMNS, no este.

    @property
    def unidad(self) -> str:
        """Unidad contra la que se mide la cobertura: instancia si existe."""
        return self.instance or self.strategy


def _fichero_fuente(run_label: str) -> str:
    """El fichero del DANE del que el ledger transcribe celdas, por el run_label."""
    if "defunciones" in run_label:
        return "BD-EEVV-Defuncionesnofetales-2023.sav"
    return "BD-EEVV-Nacimientos-2023.sav"


class Ledger:
    """Coleccion de anotaciones con serializacion verificable."""

    def __init__(
        self,
        entries: list[Entry] | None = None,
        metadata: dict | None = None,
        sin_microdato: bool = False,
    ):
        self.entries: list[Entry] = list(entries or [])
        self.metadata: dict = dict(metadata or {})
        self.sin_microdato: bool = sin_microdato
        """Si viene de una exportacion publicable, y por tanto sus columnas de
        valor estan vacias. Lo lleva el objeto y no solo el fichero porque un
        ledger al que le faltan los valores sirve para evaluar -`evaluate` no
        los mira- y no sirve para reinyectar, y quien lo reciba tiene que poder
        distinguir las dos cosas sin releer el CSV."""

    def add(self, entry: Entry) -> None:
        self.entries.append(entry)

    def extend(self, entries: list[Entry]) -> None:
        self.entries.extend(entries)

    @property
    def corruptions(self) -> list[Entry]:
        return [e for e in self.entries if not e.is_trap]

    @property
    def traps(self) -> list[Entry]:
        return [e for e in self.entries if e.is_trap]

    def to_frame(self) -> pd.DataFrame:
        if not self.entries:
            return pd.DataFrame(columns=LEDGER_COLUMNS)
        frame = pd.DataFrame([asdict(e) for e in self.entries])
        return frame[LEDGER_COLUMNS]

    def checksum(self) -> str:
        """Huella estable del contenido, independiente del orden de insercion.

        Se niega a firmar un ledger publicable. La firma saldria, y seria la de
        un ledger con las dos columnas de valor vacias: un numero con la forma
        de la huella de la corrida que no es la huella de la corrida. Toda la
        cadena de verificacion compara `ledger_checksum` contra esa huella, de
        modo que devolverlo convertiria una comparacion imposible en una
        comparacion que falla por la razon equivocada. La huella de la corrida
        viaja en la exportacion, en `checksum_ledger_completo`.
        """
        if self.sin_microdato:
            raise ValueError(
                "este ledger viene de una exportacion publicable y no puede firmarse como "
                "el completo: use checksum_publicable(), o el checksum_ledger_completo "
                "que la exportacion dejo en su .meta.json"
            )
        return _firmar(self.to_frame(), LEDGER_COLUMNS)

    def checksum_publicable(self) -> str:
        """Huella de lo que la exportacion publica, y solo de eso.

        Es una firma distinta de `checksum` a proposito: cubre seis columnas y
        no ocho, de modo que detecta la alteracion del fichero publicado sin
        depender de los valores que ese fichero ya no tiene.
        """
        return _firmar(self.to_frame(), list(COLUMNAS_PUBLICABLES))

    def save(self, path: str | Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.to_frame().to_csv(path, index=False)
        sidecar = path.with_suffix(path.suffix + ".meta.json")
        sidecar.write_text(
            json.dumps(
                {
                    # La metadata de la corrida va PRIMERO y las sumas despues,
                    # no al reves. Un ledger que viene de `load` trae en su
                    # metadata el `checksum_sha256` del fichero que leyo, y
                    # splatearlo al final sobreescribia la suma recien calculada
                    # con la del origen: el fichero quedaba firmado por otro.
                    **self.metadata,
                    "schema_version": SCHEMA_VERSION,
                    "checksum_sha256": self.checksum(),
                    "n_corruptions": len(self.corruptions),
                    "n_traps": len(self.traps),
                },
                indent=2,
                ensure_ascii=False,
                default=str,
            ),
            encoding="utf-8",
        )
        return path

    def exportar_publicable(self, path: str | Path) -> Path:
        """Escribe el ledger sin las dos columnas de microdato, con su propia suma.

        Es el fichero que hace falta para que las cifras publicadas sean
        recalculables por un tercero. `evaluate` no lee `original_value` ni
        `injected_value` -compara pares (fila, columna) contra detecciones-, de
        modo que retirarlas no le quita nada a la medicion y le quita a la
        exportacion lo unico que no se puede redistribuir.

        Lo que la exportacion NO permite, y conviene que se lea aqui y no se
        descubra despues: reconstruir el corpus corrompido. Para eso hace falta
        `injected_value`, que es justo lo que se retira. Un tercero recalcula la
        tabla desde las detecciones archivadas; volver a producir las
        detecciones exige la fuente.

        El `.meta.json` lleva dos sumas y no una. `checksum_sha256` firma lo
        publicado y detecta que alguien lo edito. `checksum_ledger_completo`
        firma el ledger entero, y es el que ata esta exportacion a la corrida:
        es el mismo valor que `notas.json` publica como `ledger_checksum`, de
        modo que se puede comprobar que la exportacion sale del ledger que
        produjo las cifras y no de otro.
        """
        sin_clasificar = [
            c for c in LEDGER_COLUMNS if c not in COLUMNAS_PUBLICABLES and c not in COLUMNAS_DE_MICRODATO
        ]
        if sin_clasificar:
            raise ValueError(
                f"el esquema del ledger trae columnas sin clasificar: {sin_clasificar}. "
                "Decida en ledger.py si cada una lleva microdato de la fuente antes de "
                "publicar nada: una columna sin clasificar no se puede publicar ni omitir "
                "sin que la decision la tome el descuido"
            )
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.to_frame()[list(COLUMNAS_PUBLICABLES)].to_csv(path, index=False)
        sidecar = path.with_suffix(path.suffix + ".meta.json")
        sidecar.write_text(
            json.dumps(
                {
                    # Como en `save`: la metadata primero, las sumas al final, o
                    # el `checksum_sha256` que el ledger arrastra desde su origen
                    # sobreescribe el de la exportacion.
                    **self.metadata,
                    "schema_version": SCHEMA_VERSION,
                    "sin_microdato": True,
                    "columnas_retiradas": list(COLUMNAS_DE_MICRODATO),
                    # El fichero se nombra por el run_label y no a mano: el segundo
                    # caso exportaba un ledger de defunciones diciendo que
                    # transcribia nacimientos.
                    "motivo_del_retiro": (
                        f"transcriben celdas de {_fichero_fuente(self.metadata.get('run_label', ''))}, "
                        "que se obtiene bajo registro y no se redistribuye (data/README.md)"
                    ),
                    "checksum_sha256": self.checksum_publicable(),
                    "checksum_ledger_completo": self.checksum(),
                    "n_corruptions": len(self.corruptions),
                    "n_traps": len(self.traps),
                },
                indent=2,
                ensure_ascii=False,
                default=str,
            ),
            encoding="utf-8",
        )
        return path

    @classmethod
    def load(cls, path: str | Path) -> Ledger:
        """Lee las tres formas del fichero: v2, v1 y la publicable.

        La forma publicable se reconoce por su cabecera y no por el
        `.meta.json`, de modo que un fichero suelto se lee bien aunque haya
        perdido su acompanante. `dcgov evaluate --ledger <exportacion>` funciona
        por esta rama, que es la razon de que exista.
        """
        # dtype=str evita que pandas convierta codigos categoricos ("1") en
        # flotantes (1.0) al releer, lo que rompia el checksum en el roundtrip.
        frame = pd.read_csv(path, dtype=str, keep_default_na=False)
        meta_path = Path(str(path) + ".meta.json")
        metadata = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
        expected = metadata.get("checksum_sha256")
        if "error_type" in frame.columns and "strategy" not in frame.columns:
            # Esquema v1: se verifica con su firma original y luego se migra.
            if expected and expected != _firmar(frame, _COLUMNAS_V1):
                raise ValueError(f"Checksum del ledger v1 no coincide: {path}")
            expected = None
            frame = frame.rename(columns={"error_type": "strategy"})
            frame["instance"] = ""
        sin_microdato = any(c not in frame.columns for c in COLUMNAS_DE_MICRODATO)
        for columna in COLUMNAS_DE_MICRODATO:
            if columna not in frame.columns:
                frame[columna] = ""
        entries = []
        for row in frame.to_dict(orient="records"):
            row["is_trap"] = str(row.get("is_trap", "")).lower() == "true"
            for key in COLUMNAS_DE_MICRODATO:
                if row.get(key) == "":
                    row[key] = None
            entries.append(Entry(**{k: row.get(k, "") for k in LEDGER_COLUMNS}))
        ledger = cls(entries, metadata, sin_microdato=sin_microdato)
        # Cada forma se verifica contra la firma que le corresponde. Firmar una
        # exportacion publicable con las ocho columnas daria una discrepancia
        # garantizada y el mensaje acusaria de alteracion a un fichero intacto.
        obtenido = ledger.checksum_publicable() if sin_microdato else ledger.checksum()
        if expected and expected != obtenido:
            raise ValueError(
                f"Checksum del ledger no coincide. Esperado {expected}, "
                f"obtenido {obtenido}. El archivo fue modificado."
            )
        return ledger

    def __len__(self) -> int:
        return len(self.entries)


def _firmar(frame: pd.DataFrame, columnas: list[str]) -> str:
    frame = frame[columnas].astype(str)
    # None en memoria y NaN leido de CSV son el mismo hecho: normalizar antes
    # de firmar, o el ledger no sobrevive a su propio viaje de ida y vuelta.
    frame = frame.replace({"nan": "", "None": "", "<NA>": "", "NaT": ""})
    payload = frame.sort_values(columnas).to_csv(index=False).encode()
    return hashlib.sha256(payload).hexdigest()
