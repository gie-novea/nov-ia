"""Essai de pypandoc-binary (recentrage du 29/11/2026) : pandoc embarqué installé par uv,
conversion en Markdown d'ODT, RTF, HTML et EPUB synthétiques (fabriqués à la main par
tests/donnees/formats.py), durée, absence de HTML brut et de script dans la sortie.

Usage, depuis la racine du dépôt :
    uv run --with pypandoc-binary python essais/pandoc/essai_pandoc.py
Résultat : essais/pandoc/resultat_<plateforme>.json.
"""

import json
import pathlib
import platform
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from tests.donnees import formats  # noqa: E402

ICI = pathlib.Path(__file__).parent


def pandoc_embarque() -> pathlib.Path:
    import pypandoc
    nom = "pandoc.exe" if sys.platform == "win32" else "pandoc"
    return pathlib.Path(pypandoc.__file__).parent / "files" / nom


def main():
    pandoc = pandoc_embarque()
    version = subprocess.run([str(pandoc), "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    resultats = {"plateforme": f"{sys.platform} {platform.machine()}", "pandoc": version, "formats": {}}
    with tempfile.TemporaryDirectory() as d:
        for ext, fabrique in (("odt", formats.odt), ("rtf", formats.rtf), ("html", formats.html),
                              ("epub", formats.epub)):
            mot = f"MOTESSAI{ext.upper()}"
            source = pathlib.Path(d) / f"essai.{ext}"
            source.write_bytes(fabrique(mot))
            t0 = time.perf_counter()
            filtre = pathlib.Path(__file__).resolve().parents[2] / "src" / "ocr_md" / "donnees" / "pandoc" / "sans-images.lua"
            r = subprocess.run([str(pandoc), "-t", "gfm-raw_html", "--wrap=none", f"--lua-filter={filtre}", "--",
                                str(source)],
                               capture_output=True, text=True, encoding="utf-8")
            duree = time.perf_counter() - t0
            md = r.stdout
            resultats["formats"][ext] = {
                "code": r.returncode, "duree_s": round(duree, 2), "mot_unique": mot in md,
                "accents": "activités" in md or "exercice" in md, "tableau": "|" in md and "Montant" in md,
                "script_ou_html": "<script" in md or "alert(" in md or "pixel.gif" in md,
                "erreur": r.stderr.strip()[:200], "debut": md[:300]}
            print(ext, {k: v for k, v in resultats["formats"][ext].items() if k != "debut"})
    (ICI / f"resultat_{sys.platform}.json").write_text(json.dumps(resultats, ensure_ascii=False, indent=1),
                                                         encoding="utf-8")
    print(version)


if __name__ == "__main__":
    main()
