"""Script de mesure du volume (recentrage du 29/11/2026) : totaux seulement."""

import subprocess
import sys
import pathlib

RACINE = pathlib.Path(__file__).resolve().parents[1]


def test_mesure_volume(tmp_path):
    (tmp_path / "P" / "_MD" / "sous").mkdir(parents=True)
    (tmp_path / "P" / "sous").mkdir()
    (tmp_path / "P" / "sous" / "secret-nom.pdf").write_bytes(b"x" * 4000)
    texte = ("---\nsource: \"sous/secret-nom.pdf\"\npages: 1\n---\n\n"
             "<!-- page 1 : texte issu d'OCR ; vérifier chiffres et références sur l'original -->\n\n"
             + "Texte du document. " * 20 + "\n")
    (tmp_path / "P" / "_MD" / "sous" / "secret-nom.pdf.md").write_text(texte, encoding="utf-8")
    (tmp_path / "P" / "_MD" / "_AVERTISSEMENTS.md").write_text("non compté", encoding="utf-8")
    r = subprocess.run([sys.executable, str(RACINE / "tests" / "recette" / "mesure_volume.py"), str(tmp_path / "P")],
                       capture_output=True, text=True, encoding="utf-8", env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    assert r.returncode == 0, r.stderr
    assert "Markdown mesurés : 1 (originaux introuvables : 0)" in r.stdout
    assert "règle approximative" in r.stdout and "dont front matter" in r.stdout and "dont repères" in r.stdout
    assert "secret-nom" not in r.stdout and "Texte du document" not in r.stdout
