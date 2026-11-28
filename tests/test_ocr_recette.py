"""Corrections de l'OCR après la vérité terrain (recette du 28/11/2026) : orientation, texte
natif lu deux fois, seconde passe (PV-16), confusions de chiffres, repère des pages OCR."""

import shutil

import pymupdf
import pytest

from ocr_md import calque, cli, config, markdown_pdf, qualite, traitement
from ocr_md.ocr.base import Ligne, Mot, ResultatOcr
from ocr_md.ocr.factice import MoteurFactice
from ocr_md.traiteurs import pdf

REPERE_OCR = "texte issu d'OCR ; vérifier chiffres et références sur l'original"


def parametres_essai(tmp_path, **valeurs):
    f = tmp_path / "essai.toml"
    f.write_text("intervalle_tentatives_s = 0\n" + "".join(f"{k} = {v}\n" for k, v in valeurs.items()),
                 encoding="utf-8")
    return config.charger(f, fichier_utilisateur=tmp_path / "absent.toml")


def traiter(jeu_de_test, tmp_path, numero, parametres=None, *options):
    racine, m = jeu_de_test
    f = next(x for x in m["fichiers"] if x["numero"] == numero)
    source = tmp_path / "P" / pathlib_nom(f["chemin"])
    source.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(racine / f["chemin"], source)
    moteur = MoteurFactice(m["ocr_factice"])
    traitement.executer(cli.analyser(["--sortie", "les-deux", "--sans-interface", *options, str(source)]),
                        parametres or parametres_essai(tmp_path), moteur=moteur)
    ocr = tmp_path / "P" / "_OCR"
    corps = (ocr / f"{source.name}.md").read_text(encoding="utf-8").split("---", 2)[2]
    journal = (ocr / "ocr_journal.log").read_text(encoding="utf-8")
    return f, source, ocr, corps, journal, moteur


def pathlib_nom(chemin: str) -> str:
    return chemin.rsplit("/", 1)[-1]


# ------------------------------------------------------------------------------ orientation
@pytest.mark.exigence("EX-24", "EX-30")
def test_page_tournee_redressee_pour_l_ocr(jeu_de_test, tmp_path):
    f, source, ocr, corps, journal, moteur = traiter(jeu_de_test, tmp_path, "24")
    assert "rotation de 270° appliquée" in journal
    assert "orientation essayée sur 1 page(s) [1], rotation retenue sur 1 page(s) [1]" in journal
    assert "orientation : essayée sur 1 page(s), rotation retenue sur 1 page(s)" in journal
    assert moteur.appels[-1] == f["id_images"][0] and len(moteur.appels) == 4  # 0, 90, 180, 270 degrés
    # Markdown dans l'ordre de lecture du texte
    lignes = [l for l in corps.splitlines() if l.strip() and not l.startswith("<!--")]
    assert lignes[0] == f["mots_uniques"][0] and lignes[1].startswith("Mémoire technique")
    for mot in f["mots_uniques"]:
        assert mot in corps
    # PDF consultable : page d'origine inchangée (à l'italienne, sans rotation), calque couché
    page = pymupdf.open(ocr / source.name)[0]
    assert page.rotation == 0 and page.rect.width > page.rect.height
    boite = page.search_for(f["mots_uniques"][0])[0]
    assert boite.height > 3 * boite.width
    assert pymupdf.open(source)[0].get_images() == page.get_images()


@pytest.mark.exigence("EX-24")
def test_orientation_non_essayee_sur_une_page_lue(jeu_de_test, tmp_path):
    racine, m = jeu_de_test
    f = next(x for x in m["fichiers"] if x["numero"] == "2")
    _, _, _, _, journal, moteur = traiter(jeu_de_test, tmp_path, "2")
    assert len(moteur.appels) == f["pages"] and "rotations essayées" not in journal
    assert "orientation : essayée sur 0 page(s), rotation retenue sur 0 page(s)" in journal


@pytest.mark.exigence("EX-30")
@pytest.mark.parametrize("rotation", [0, 90, 180, 270])
def test_calque_dans_le_sens_du_texte(rotation):
    W, H = 1000, 1400
    lignes = []
    for i, phrase in enumerate(["un deux trois", "quatre cinq six", "sept huit neuf"]):
        mots, x = [], 100
        for m in phrase.split():
            mots.append(Mot(m, (x, 100 + 60 * i, x + 30 * len(m), 140 + 60 * i)))
            x += 30 * len(m) + 20
        lignes.append(Ligne(tuple(mots)))
    droit = ResultatOcr(tuple(lignes), W, H)
    w, h = (W, H) if rotation in (0, 180) else (H, W)
    page = pymupdf.open().new_page(width=w / 2, height=h / 2)
    calque.ecrire_calque(page, droit if not rotation else calque.redresser(droit, rotation, w, h))
    assert " ".join(markdown_pdf.texte_simple(page).split()) == "un deux trois quatre cinq six sept huit neuf"
    assert all(page.rect.contains(pymupdf.Rect(b[:4])) for b in page.get_text("words"))


# ------------------------------------------------------------------------------ texte natif
@pytest.mark.exigence("EX-30", "EX-40", "EX-36")
def test_texte_natif_non_lu_deux_fois(jeu_de_test, tmp_path):
    f, source, ocr, corps, journal, _ = traiter(jeu_de_test, tmp_path, "25")
    for mot in f["mots_natifs"]:
        assert corps.count(mot) == 1, mot
        assert len(pymupdf.open(ocr / source.name)[0].search_for(mot)) == 1, mot
    assert "mot(s) reconnu(s) écarté(s), déjà présents en texte natif" in journal
    # qualité mesurée sur le texte reconnu sans le texte natif : autant de mots que la page source
    mots = int(journal.split(": page 1 : mots ")[1].split(",")[0])
    assert mots == len(f["texte_reference"][0].split())
    assert f["mots_uniques"][0] in corps


@pytest.mark.exigence("EX-30")
def test_recouvrement_seuil(tmp_path):
    page = pymupdf.open().new_page(width=100, height=100)
    page.insert_text((10, 20), "Natif", fontsize=10)
    x0, y0, x1, y1 = page.search_for("Natif")[0]
    dedans = Mot("Natif", (x0 * 10, y0 * 10, x1 * 10, y1 * 10))
    moitie = Mot("Moitie", (x0 * 10, y0 * 10, (x1 + (x1 - x0)) * 10 + 1, y1 * 10))
    ailleurs = Mot("Ailleurs", (500, 500, 700, 600))
    r = ResultatOcr((Ligne((dedans, moitie, ailleurs)),), 1000, 1000)
    garde, ecartes = calque.ecarter_recouvrements(page, r, 0.5)
    assert ecartes == 1 and [m.texte for m in garde.lignes[0].mots] == ["Moitie", "Ailleurs"]
    assert calque.ecarter_recouvrements(page, r, 0)[1] == 0


# ------------------------------------------------------------------------------ seconde passe (PV-16)
@pytest.mark.exigence("EX-25")
def test_seconde_passe_sur_page_douteuse(jeu_de_test, tmp_path):
    racine, m = jeu_de_test
    f = next(x for x in m["fichiers"] if x["numero"] == "5")
    p = parametres_essai(tmp_path, seconde_passe_dpi_max=600)
    _, _, _, _, journal, moteur = traiter(jeu_de_test, tmp_path, "5", p)
    douteuses = len(f["pages_douteuses"])
    assert len(moteur.appels) == f["pages"] + 2 * douteuses  # 400 puis 600 dpi
    assert journal.count("seconde passe (PV-16)") == douteuses


@pytest.mark.exigence("EX-25")
def test_seconde_passe_desactivee_par_defaut(jeu_de_test, tmp_path):
    racine, m = jeu_de_test
    f = next(x for x in m["fichiers"] if x["numero"] == "5")
    _, _, _, _, journal, moteur = traiter(jeu_de_test, tmp_path, "5")
    assert config.charger().seconde_passe_dpi_max == 0
    assert "seconde passe" not in journal and len(moteur.appels) >= f["pages"]


# ------------------------------------------------------------------------------ confusions de chiffres
@pytest.mark.exigence("EX-36")
@pytest.mark.parametrize("mot, confusion", [
    ("1O0", True), ("3OO", True), ("2O24", True), ("N0", True), ("rn2", True), ("25rn2", True), ("100l", True),
    ("2024", False), ("DC1", False), ("RE2020", False), ("12m", False), ("25m2", False), ("1er", False),
    ("Il", False), ("O5", False)])
def test_confusions_de_chiffres(mot, confusion):
    assert qualite._melange_chiffres_lettres(mot) == confusion


@pytest.mark.exigence("EX-36")
def test_confusions_comptees_sans_corriger_le_texte():
    texte = "Montant : 1O0 000 € et 3OO € pour 2O24 , N0 12 , surface 25rn2"
    ind = qualite.calculer(texte, qualite.Lexique())
    assert ind.taux_melange_chiffres_lettres == pytest.approx(5 / len(texte.split()))


# ------------------------------------------------------------------------------ repère
@pytest.mark.exigence("EX-41")
def test_repere_des_pages_ocr():
    assert markdown_pdf.repere_page(3, False, ocr=True) == f"<!-- page 3 : {REPERE_OCR} -->"
    assert "image médiocre (150 dpi)" in markdown_pdf.repere_page(3, False, "150 dpi", ocr=True)
    assert "TEXTE DOUTEUX" in markdown_pdf.repere_page(3, True, "150 dpi", ocr=True)
    assert markdown_pdf.repere_page(3, False) == "<!-- page 3 -->"


@pytest.mark.exigence("EX-41")
def test_repere_sur_les_pages_mixtes(jeu_de_test, tmp_path):
    racine, m = jeu_de_test
    f = next(x for x in m["fichiers"] if x["numero"] == "3")
    _, _, _, corps, _, _ = traiter(jeu_de_test, tmp_path, "3")
    reperes = [l for l in corps.splitlines() if l.startswith("<!-- page ")]
    ocr = [n for n, c in enumerate(f["categories"], 1) if c == "image"]
    for n, l in enumerate(reperes, 1):
        assert (REPERE_OCR in l) == (n in ocr), l
    assert pdf.ROTATIONS == (90, 180, 270)
