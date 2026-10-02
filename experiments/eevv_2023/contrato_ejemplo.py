"""Genera el contrato de ejemplo del lenguaje de dcgov sobre EEVV 2023.

    python experiments/eevv_2023/contrato_ejemplo.py

ES UN EJEMPLO DEL LENGUAJE, NO EL CONTRATO EVALUADO. Muestra como se escribe
una regla con procedencia; sus reglas se tomaron de instancias ya registradas
y censadas en la sesion 3. El contrato de L4 lo produce la superficie de
autoria, sin acceso a la taxonomia (seccion 5.1.6 del informe).
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import yaml

from dcgov.contrato import PERFIL, construir_regla
from dcgov.fuentes import variables_ddi

DDI = Path("docs/fuentes/COL-DANE-EEVV-2023.xml")
SALIDA = Path("contratos/eevv_2023/ejemplo_lenguaje.odcs.yaml")
MUESTRA = "EEVV 2023, muestra estratificada de 50.001 registros (make prepare-eevv, sesion 3)"
REVISION = {"decision": "aceptada", "revisor": "Sebastián Velasco Ardila", "fecha": "2026-09-18"}
AUTORIA = {"origen": "manual"}


def url(var: str) -> str:
    return f"{DDI.as_posix()}#{var}"


def censo(evaluables: int, nativas: int, umbral: float = 0.01) -> dict:
    tasa = round(nativas / evaluables, 6)
    return {
        "muestra": MUESTRA,
        "evaluables": evaluables,
        "violacionesNativas": nativas,
        "tasa": tasa,
        "umbral": umbral,
        "veredicto": "revisar" if tasa > umbral else "aceptada",
    }


def main() -> None:
    columnas = ["row_id"] + [v.nombre for v in variables_ddi(DDI, "F35")]
    r001 = construir_regla(
        1,
        "Un parto por cesárea no puede haber sido atendido por una partera en un domicilio.",
        "consistency",
        {
            "function": "sql_expression",
            "arguments": {
                "expression": "NOT (tipo_parto = '2' AND aten_par = '5' AND sit_parto = '2')",
                "columns": ["tipo_parto", "aten_par", "sit_parto"],
            },
        },
        [
            (url("V1794"), "Tipo de parto de este nacimiento: 2 = Cesárea"),
            (url("V1790"), "El parto fue atendido por: 5 = Partera"),
            (url("V1783"), "Sitio de la Parto: 2 = Domicilio"),
        ],
        ["V1794", "V1790", "V1783"],
        censo(49535, 0),
        {
            **REVISION,
            "justificacion": (
                "Combinación de categorías que el instrumento no admite; censo sin violaciones."
            ),
        },
        AUTORIA,
    )
    r002 = construir_regla(
        2,
        "En un primer embarazo, los hijos nacidos vivos no pueden superar la multiplicidad del parto.",
        "consistency",
        {
            "function": "sql_expression",
            "arguments": {
                "expression": (
                    "NOT (n_emb = '1' AND mul_parto IN ('1', '2', '3') AND n_hijosv <> '99' "
                    "AND TRY_CAST(n_hijosv AS INT) > TRY_CAST(mul_parto AS INT))"
                ),
                "columns": ["n_hijosv", "n_emb", "mul_parto"],
            },
        },
        [
            (url("V1809"), "Número de hijos nacidos vivos que ha tenido la madre, incluido el presente"),
            (url("V1811"), "Número de embarazos, incluido el presente"),
            (url("V1795"), "Multiplicidad del embarazo: 1 = Simple, 2 = Doble, 3 = Triple"),
        ],
        ["V1809", "V1811", "V1795"],
        censo(20674, 37),
        {
            **REVISION,
            "justificacion": (
                "Reformulada tras el censo: la versión hijos <= embarazos fallaba en 615 "
                "registros por partos múltiples; "
                "esta versión solo juzga primeros embarazos."
            ),
        },
        AUTORIA,
    )
    r003 = construir_regla(
        3,
        "El mes de ocurrencia debe ser uno de los doce meses que declara el instrumento.",
        "conformity",
        {"function": "is_in_list", "arguments": {"column": "mes", "allowed": [str(m) for m in range(1, 13)]}},
        [(url("V1789"), "Mes de la ocurrencia: 01 = Enero a 12 = Diciembre")],
        ["V1789"],
        censo(50001, 0),
        {**REVISION, "justificacion": "Dominio declarado por el instrumento; censo sin violaciones."},
        AUTORIA,
    )
    propiedades = [
        {"name": c, "logicalType": "string", "physicalType": "STRING", "required": False} for c in columnas
    ]
    next(p for p in propiedades if p["name"] == "mes")["quality"] = [r003]
    contrato = {
        "apiVersion": "v3.1.0",
        "kind": "DataContract",
        "id": "urn-dcgov-eevv-nacimientos-2023-ejemplo",
        "name": "EEVV Nacimientos 2023 · ejemplo del lenguaje dcgov",
        "version": "0.1.0",
        "status": "draft",
        "domain": "estadisticas-vitales",
        "description": {
            "purpose": (
                "Ejemplo del perfil de procedencia de dcgov. No es el contrato evaluado en el experimento."
            ),
        },
        "customProperties": [
            {"property": "dcgovPerfil", "value": PERFIL},
            {
                "property": "dcgovFuente",
                "value": {
                    "documento": "DDI COL-DANE-EEVV-2023 (catálogo ANDA 843)",
                    "fichero": "F35",
                    "huella": hashlib.sha256(DDI.read_bytes()).hexdigest(),
                },
            },
        ],
        "schema": [
            {
                "name": "eevv_2023",
                "physicalType": "table",
                "description": (
                    "Nacimientos 2023, frontera Bronze→Silver. Todos los valores como texto, "
                    "códigos sin ceros a la izquierda."
                ),
                "quality": [r001, r002],
                "properties": propiedades,
            }
        ],
    }
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(
        "# Ejemplo del lenguaje de contratos de dcgov (perfil procedencia/1.0).\n"
        "# NO es el contrato evaluado en el experimento. Generado por\n"
        "# experiments/eevv_2023/contrato_ejemplo.py; no editar a mano.\n"
        + yaml.safe_dump(contrato, sort_keys=False, allow_unicode=True, width=110),
        encoding="utf-8",
    )
    print(f"-> {SALIDA}")


if __name__ == "__main__":
    main()
