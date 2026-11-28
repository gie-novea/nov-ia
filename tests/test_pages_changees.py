"""Script de recette tests/recette/pages_changees.py (recette du 28/11/2026)."""

import importlib.util
import pathlib

import pytest

CHEMIN = pathlib.Path(__file__).parent / "recette" / "pages_changees.py"


def module():
    spec = importlib.util.spec_from_file_location("pages_changees", CHEMIN)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def markdown(dossier, nom, pages):
    corps = "\n\n".join(f"<!-- page {n} : texte issu d'OCR ; vérifier -->\n\n{t}" for n, t in pages.items())
    (dossier / f"{nom}.md").write_text(f'---\nsource: "{nom}"\n---\n\n{corps}\n', encoding="utf-8")


@pytest.mark.exigence("EX-76")
def test_pages_changees_sans_afficher_de_texte(tmp_path, capsys):
    pc = module()
    ocr = tmp_path / "_OCR"
    (ocr / "Lot").mkdir(parents=True)
    markdown(ocr, "Lot/a.pdf", {1: "Montant 1O0 €", 2: "Texte stable"})
    gabarit = tmp_path / "verite.csv"
    gabarit.write_text("fichier;page;verdict\nLot/a.pdf;1;mauvais\nLot/a.pdf;2;correct\nLot/absent.pdf;1;correct\n",
                       encoding="utf-8-sig")
    avant = tmp_path / "avant.json"
    assert pc.main(["releve", str(ocr), str(gabarit), str(avant)]) == 0
    markdown(ocr, "Lot/a.pdf", {1: "Montant 100 €", 2: "Texte   stable"})  # espaces normalisés
    capsys.readouterr()
    assert pc.main(["comparer", str(ocr), str(gabarit), str(avant)]) == 0
    sortie = capsys.readouterr().out
    assert "Lot/a.pdf ; page 1 ; texte changé" in sortie and "page 2" not in sortie
    assert "1 page(s) changée(s) sur 3" in sortie
    assert "Montant" not in sortie and "stable" not in sortie
