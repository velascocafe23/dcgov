#!/usr/bin/env python3
"""Publica el tablero generado en el espacio de trabajo, creando o actualizando.

    python observabilidad/publicar_tablero.py --warehouse <id>
    python observabilidad/publicar_tablero.py --warehouse <id> --carpeta /Users/yo/dcgov

Por que un guion y no un recurso del bundle: un recurso `dashboards` exige
`warehouse_id`, y no hay forma de darle un valor por omision razonable -el
identificador del almacen SQL es distinto en cada espacio de trabajo-. Metido en
`databricks.yml`, cualquier `bundle deploy` sin esa variable falla, y con el
fallaria el despliegue de los tres jobs que ya funcionan. El tablero se publica
aparte, con el identificador que esa instalacion tenga.

Si ya existe un tablero con el mismo nombre en la misma carpeta, se actualiza su
definicion en vez de crear un segundo: el enlace que se reparte sigue sirviendo.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PREDETERMINADO = "dcgov · resultados y frontera Bronze-Silver"


def publicar(serializado: str, nombre: str, warehouse: str, carpeta: str | None) -> str:
    """Crea o actualiza el tablero y devuelve su identificador."""
    from databricks.sdk import WorkspaceClient
    from databricks.sdk.service.dashboards import Dashboard

    ws = WorkspaceClient()
    existente = next(
        (
            d
            for d in ws.lakeview.list(show_trashed=False)
            if d.display_name == nombre and (carpeta is None or d.parent_path == carpeta)
        ),
        None,
    )
    if existente is not None:
        ws.lakeview.update(
            dashboard_id=existente.dashboard_id,
            dashboard=Dashboard(
                display_name=nombre, serialized_dashboard=serializado, warehouse_id=warehouse
            ),
        )
        return existente.dashboard_id
    creado = ws.lakeview.create(
        dashboard=Dashboard(
            display_name=nombre,
            serialized_dashboard=serializado,
            warehouse_id=warehouse,
            **({"parent_path": carpeta} if carpeta else {}),
        )
    )
    return creado.dashboard_id


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--warehouse", required=True, help="identificador del almacen SQL que ejecuta las consultas"
    )
    parser.add_argument("--fichero", default="observabilidad/resultados.lvdash.json")
    parser.add_argument("--nombre", default=PREDETERMINADO)
    parser.add_argument(
        "--carpeta", default=None, help="carpeta del espacio de trabajo, p. ej. /Users/yo/dcgov"
    )
    parser.add_argument(
        "--publicar", action="store_true", help="publicarlo ademas, para que lo vea quien no edita"
    )
    args = parser.parse_args(argv)

    ruta = Path(args.fichero)
    if not ruta.exists():
        print(f"falta {ruta}: corra primero `make tablero-resultados`", file=sys.stderr)
        return 1
    identificador = publicar(ruta.read_text(), args.nombre, args.warehouse, args.carpeta)
    print(f"tablero {identificador}")
    if args.publicar:
        from databricks.sdk import WorkspaceClient

        WorkspaceClient().lakeview.publish(dashboard_id=identificador, warehouse_id=args.warehouse)
        print("publicado: visible para quien tenga el enlace y permiso de lectura")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
