"""El paquete de la entrega, armado desde lo que el repositorio versiona.

    make entrega        # escribe dist/dcgov-<version>-entrega.zip y dist/dcgov-<version>-codigo.zip

Sale de `git archive HEAD` y no del arbol de trabajo: lo que no esta confirmado
no entra, y dos personas que corran esto sobre el mismo commit obtienen el mismo
contenido. El arbol tiene que estar limpio.

El paquete ordena las seis piezas de docs/entrega.md en carpetas numeradas, con
un LEEME.md que dice que abrir primero en cada una. La carpeta 02_codigo lleva el
repositorio entero en ese commit, salvo las versiones anteriores del informe, que
siguen en el historial de git y en los releases anteriores.

Sale en dos ficheros para que cada uno quepa en los limites habituales de
adjuntos (30 MB): `-entrega.zip` con el informe y las carpetas 03 a 07, y
`-codigo.zip` con la carpeta 02. Descomprimidos en el mismo sitio forman una
sola carpeta. El informe va una sola vez, en 01, y no repetido dentro del codigo.
"""

# ruff: noqa: E501  (la tabla del LEEME es markdown y va en una linea por fila)
from __future__ import annotations

import io
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DIST = RAIZ / "dist"


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=RAIZ, check=True, capture_output=True, text=True).stdout


def version() -> str:
    m = re.search(r'^version = "([^"]+)"', (RAIZ / "pyproject.toml").read_text(encoding="utf8"), re.M)
    if not m:
        raise SystemExit("pyproject.toml no declara la version")
    return m.group(1)


def informe_vigente(repo: Path) -> str:
    """El sufijo de la version mas alta del informe que el commit trae (V1_9)."""
    versiones = []
    for p in (repo / "docs" / "tesis").glob("Informe_Final_MCD_UPB_Velasco_V*.pdf"):
        m = re.search(r"_V(\d+)_(\d+)\.pdf$", p.name)
        if m:
            versiones.append((int(m.group(1)), int(m.group(2))))
    if not versiones:
        raise SystemExit("el commit no trae ningun informe")
    mayor, menor = max(versiones)
    return f"V{mayor}_{menor}"


def copiar(repo: Path, destino: Path, *rutas: str) -> None:
    for ruta in rutas:
        origen = repo / ruta
        if not origen.exists():
            raise SystemExit(f"falta en el commit: {ruta}")
        final = destino / origen.name
        if origen.is_dir():
            shutil.copytree(origen, final, dirs_exist_ok=True)
        else:
            final.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(origen, final)


LEEME = """# dcgov {version} · paquete de entrega

Trabajo de grado de la Maestría en Ciencia de Datos, Universidad Pontificia
Bolivariana. Autor: Sebastián Velasco Ardila.

Repositorio: https://github.com/velascocafe23/dcgov (commit `{commit}`, etiqueta `v{version}`).
Este paquete se arma con `make entrega` desde ese commit; nada en él está escrito a mano.

## Qué abrir primero

| Carpeta | Pieza | Qué abrir |
|---|---|---|
| `01_documento_final` | El informe | `Informe_Final_MCD_UPB_Velasco_{informe}.pdf` (y el `.docx` editable) |
| `02_codigo` | El código completo (viene en `dcgov-{version}-codigo.zip`; descomprímalo en este mismo sitio) | `dcgov-{version}/README.md`; para reproducir, `dcgov-{version}/REPRODUCIR.md` |
| `03_tablero_de_resultados` | El tablero | `autocontenido/index.html` en un navegador, sin instalar nada; `databricks/` trae la definición del tablero AI/BI y las capturas del tablero publicado |
| `04_carga_de_datos_nuevos` | El artefacto para fuentes nuevas | `portal/index.html` (el taller, con un ejemplo cargable) y `adopcion.md` (la guía paso a paso sobre los taxis de Nueva York) |
| `05_mesa_de_gobierno` | Decidir si un dato en cuarentena está bien | `gobierno.html` en un navegador, con `cuarentena_de_ejemplo.csv`; `gobierno.md` explica el circuito hasta `dcgov remediar` |
| `06_anexo_de_pruebas` | Las pruebas | el Anexo C del informe; aquí, los ficheros de los que sale (`pruebas.csv`, `junit.xml`, el banco adversario y el bloque de control) |
| `07_acompanamiento` | Lo que respalda lo anterior | actas del panel de validez, manifiesto firmado, preregistro, declaración de uso de IA y la presentación |

## Cómo se comprueba

Desde `02_codigo/dcgov-{version}`, con Python 3.9 o superior:

    make install
    make reproducir

corre la suite, las demostraciones, el banco adversario, la validación de
contratos, la verificación contra el manifiesto y el recálculo de las cifras del
capítulo 7. Lo que necesita los microdatos del DANE o un espacio de trabajo de
Databricks lo dice `REPRODUCIR.md`, con el paso que hay que dar.

## Lo que no viene

Los microdatos del DANE (se descargan del catálogo del DANE con la orden que
indica `REPRODUCIR.md`) y las versiones anteriores del informe, que están en el
historial del repositorio y en sus releases. El informe vigente va en
`01_documento_final` y no se repite dentro de `02_codigo/dcgov-{version}/docs/tesis`,
donde están sus fuentes (`informe.md` y los guiones que lo construyen).
"""


def main() -> int:
    if git("status", "--porcelain").strip():
        raise SystemExit("el arbol no esta limpio: confirme antes de empaquetar")
    v = version()
    commit = git("rev-parse", "--short", "HEAD").strip()

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        repo = tmp / f"dcgov-{v}"
        crudo = subprocess.run(
            ["git", "archive", "--format=tar", f"--prefix=dcgov-{v}/", "HEAD"],
            cwd=RAIZ,
            check=True,
            capture_output=True,
        ).stdout
        with tarfile.open(fileobj=io.BytesIO(crudo)) as t:
            t.extractall(tmp)  # noqa: S202 · el tar sale de git archive de este repositorio

        informe = informe_vigente(repo)
        for p in (repo / "docs" / "tesis").glob("Informe_Final_MCD_UPB_Velasco_V*"):
            if f"_{informe}." not in p.name:
                p.unlink()

        paquete = tmp / f"dcgov-{v}-entrega"
        d = {
            n: paquete / n
            for n in (
                "01_documento_final",
                "02_codigo",
                "03_tablero_de_resultados",
                "04_carga_de_datos_nuevos",
                "05_mesa_de_gobierno",
                "06_anexo_de_pruebas",
                "07_acompanamiento",
            )
        }
        for carpeta in d.values():
            carpeta.mkdir(parents=True)

        copiar(
            repo,
            d["01_documento_final"],
            f"docs/tesis/Informe_Final_MCD_UPB_Velasco_{informe}.pdf",
            f"docs/tesis/Informe_Final_MCD_UPB_Velasco_{informe}.docx",
        )

        # 03 · el tablero: autocontenido y el de Databricks
        auto = d["03_tablero_de_resultados"] / "autocontenido"
        auto.mkdir()
        copiar(repo, auto, "docs/tablero/index.html", "docs/tablero/README.md")
        (auto / "capturas").mkdir()
        dbx = d["03_tablero_de_resultados"] / "databricks"
        (dbx / "capturas").mkdir(parents=True)
        for p in sorted((repo / "docs/tablero/capturas").glob("*.png")):
            shutil.copy2(p, (dbx if p.name.startswith("databricks-") else auto) / "capturas" / p.name)
        copiar(
            repo,
            dbx,
            "observabilidad/resultados.lvdash.json",
            "observabilidad/tablero.sql",
            "observabilidad/resultados.sql",
            "observabilidad/generar_tablero.py",
            "observabilidad/publicar_tablero.py",
            "observabilidad/README.md",
            "notebooks/publicar_resultados.py",
            "notebooks/pipeline_bronze_silver.py",
            "databricks.yml",
        )

        # 04 · cargar una fuente nueva
        copiar(repo, d["04_carga_de_datos_nuevos"], "docs/portal", "docs/adopcion.md", "plantilla")
        shutil.copytree(
            repo / "docs/resultados/adopcion", d["04_carga_de_datos_nuevos"] / "corridas_de_adopcion"
        )

        # 05 · la mesa de gobierno
        copiar(
            repo,
            d["05_mesa_de_gobierno"],
            "docs/portal/gobierno.html",
            "docs/gobierno.md",
            "src/dcgov/operacion/gobierno.py",
            "tests/test_gobierno.py",
        )
        shutil.copy2(
            repo / "docs/resultados/operacion/cuarentena.csv",
            d["05_mesa_de_gobierno"] / "cuarentena_de_ejemplo.csv",
        )
        shutil.copy2(
            repo / "docs/portal/capturas/gobierno.png",
            d["05_mesa_de_gobierno"] / "captura_mesa_de_gobierno.png",
        )

        # 06 · las pruebas
        copiar(
            repo,
            d["06_anexo_de_pruebas"],
            "docs/resultados/pruebas",
            "docs/resultados/compuerta",
            "docs/resultados/sesion10/bloque_de_control.csv",
            "docs/resultados/defunciones/bloque_de_control.csv",
        )

        # 07 · acompanamiento
        copiar(
            repo,
            d["07_acompanamiento"],
            "revision/actas",
            "docs/resultados/manifiesto.json",
            "docs/preregistro.md",
            "docs/preregistro_defunciones.md",
            "docs/tesis/declaracion-ia.md",
            "docs/presentacion",
            "docs/entrega.md",
            "REPRODUCIR.md",
            "CITATION.cff",
        )

        # 02 · el repositorio entero, al final para no copiar desde lo que ya se movio;
        # sin el informe, que ya va en 01
        for p in (repo / "docs" / "tesis").glob(f"Informe_Final_MCD_UPB_Velasco_{informe}.*"):
            p.unlink()
        shutil.move(str(repo), d["02_codigo"] / repo.name)

        (paquete / "LEEME.md").write_text(
            LEEME.format(version=v, commit=commit, informe=informe), encoding="utf8"
        )

        DIST.mkdir(exist_ok=True)
        partes = {
            DIST / f"dcgov-{v}-entrega.zip": lambda rel: rel.parts[1] != "02_codigo",
            DIST / f"dcgov-{v}-codigo.zip": lambda rel: rel.parts[1] in ("02_codigo", "LEEME.md"),
        }
        for salida, entra in partes.items():
            salida.unlink(missing_ok=True)
            n = 0
            with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                for p in sorted(paquete.rglob("*")):
                    rel = p.relative_to(paquete.parent)
                    if p.is_file() and "__pycache__" not in p.parts and entra(rel):
                        z.write(p, rel)
                        n += 1
            print(
                f"{salida.relative_to(RAIZ)}: {salida.stat().st_size / 2**20:.1f} MiB, {n} ficheros, "
                f"commit {commit}, informe {informe}"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
