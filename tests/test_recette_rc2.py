"""Corrections après le retraitement de la rc2 (recette du 28/11/2026) : champ de formulaire
sans nom, PDF dont l'arbre des pages est détruit, doublons des fichiers en erreur, mesure
préparatoire de l'indicateur texte_partiel (non appliquée)."""

import shutil

import pymupdf
import pytest

from ocr_md import cli, config, markdown_pdf, rapport, traitement
from ocr_md.traiteurs import pdf
from tests import recalibrage
from tests.test_ocr_recette import traiter


@pytest.fixture
def parametres(tmp_path):
    f = tmp_path / "essai.toml"
    f.write_text("intervalle_tentatives_s = 0\n", encoding="utf-8")
    return config.charger(f, fichier_utilisateur=tmp_path / "absent.toml")


def fichier(m, numero):
    return next(x for x in m["fichiers"] if x["numero"] == numero)


# ------------------------------------------------------------------------------ champ sans nom
@pytest.mark.exigence("EX-40", "EX-60")
def test_champ_sans_nom_sur_page_tournee(jeu_de_test, tmp_path):
    f, source, ocr, corps, journal, _ = traiter(jeu_de_test, tmp_path, "26")
    ligne = rapport.lire(ocr)[source.name]
    assert ligne.statut == "natif" and ": erreur" not in journal
    for mot in f["mots_uniques"]:
        assert mot in corps, mot
    # page 2 : texte couché que la bibliothèque ne rend pas, repris en texte simple
    assert ligne.pages_texte_simple == (2,)


@pytest.mark.exigence("EX-40")
def test_champ_nomme_dans_une_copie_seulement(jeu_de_test):
    racine, m = jeu_de_test
    chemin = str(racine / fichier(m, "26")["chemin"])
    copie = markdown_pdf.champs_sans_nom_nommes(chemin, [0, 1])
    assert copie is not None
    assert next(copie[0].widgets()).field_name.startswith(markdown_pdf.PREFIXE_CHAMP_SANS_NOM)
    copie.close()
    assert not next(pymupdf.open(chemin)[0].widgets()).field_name  # fichier inchangé
    assert markdown_pdf.champs_sans_nom_nommes(str(racine / fichier(m, "1")["chemin"]), [0]) is None


# ------------------------------------------------------------------------------ arbre des pages
@pytest.mark.exigence("EX-21")
def test_arbre_des_pages_reconstruit(jeu_de_test, tmp_path):
    racine, m = jeu_de_test
    f = fichier(m, "13c")
    source = racine / f["chemin"]
    assert pymupdf.open(source).page_count == 0 and pdf.recuperer_par_pypdf(source) is None
    _, source, ocr, corps, journal, _ = traiter(jeu_de_test, tmp_path, "13c")
    ligne = rapport.lire(ocr)[source.name]
    assert ligne.statut == "douteux" and ligne.motif_douteux[0] == pdf.MOTIF_REPARE
    assert ligne.message == f["message_attendu"]
    assert ligne.pages_douteuses == tuple(f["pages_douteuses"])
    for mot in f["mots_uniques"]:
        assert mot in corps, mot
    assert "récupérée(s) par reconstruction de l'arbre des pages" in journal


@pytest.mark.exigence("EX-21")
def test_reconstruction_garde_les_attributs_herites(tmp_path):
    """Objets page sans MediaBox ni Resources propres (hérités de l'arbre détruit)."""
    doc = pymupdf.open()
    for i in range(2):
        doc.new_page(width=400, height=300).insert_text((50, 100), f"MOTHERITE{i}", fontname="helv")
    racine = int(doc.xref_get_key(doc.pdf_catalog(), "Pages")[1].split()[0])
    page0 = doc[0].xref
    doc.xref_set_key(racine, "MediaBox", doc.xref_get_key(page0, "MediaBox")[1])
    doc.xref_set_key(racine, "Resources", doc.xref_get_key(page0, "Resources")[1])
    for page in doc:
        doc.xref_set_key(page.xref, "MediaBox", "null")
        doc.xref_set_key(page.xref, "Resources", "null")
    chemin = tmp_path / "herite.pdf"
    doc.save(chemin)
    recupere, info = pdf.recuperer_par_reconstruction(chemin)
    assert info.par_reconstruction and info.pages_avec_contenu == 2
    assert recupere[0].rect == pymupdf.Rect(0, 0, 400, 300)
    assert "MOTHERITE0" in recupere[0].get_text() and "MOTHERITE1" in recupere[1].get_text()


# ------------------------------------------------------------------------------ doublons en erreur
@pytest.mark.exigence("EX-84", "EX-21", "EX-18")
def test_doublons_des_fichiers_en_erreur(jeu_de_test, tmp_path, parametres):
    racine, m = jeu_de_test
    lot = tmp_path / "L"
    lot.mkdir()
    for nom in ("a_tronque.pdf", "b_tronque.pdf"):
        shutil.copyfile(racine / "erreurs" / "13_tronque.pdf", lot / nom)
    for nom in ("c_faux.pdf", "d_faux.pdf"):
        shutil.copyfile(racine / "erreurs" / "faux_pdf.pdf", lot / nom)
    traitement.executer(cli.analyser(["--sortie", "les-deux", "--sans-interface", str(lot)]), parametres)
    lignes = {k.removeprefix("L/"): v for k, v in rapport.lire(tmp_path / "_OCR").items()}
    assert (lignes["a_tronque.pdf"].statut, lignes["c_faux.pdf"].statut) == ("erreur", "erreur")
    assert lignes["b_tronque.pdf"].statut == rapport.STATUT_DOUBLON
    assert lignes["b_tronque.pdf"].doublon_de == "L/a_tronque.pdf"
    assert lignes["d_faux.pdf"].statut == rapport.STATUT_DOUBLON and lignes["d_faux.pdf"].doublon_de == "L/c_faux.pdf"
    for nom in lignes:
        assert len(lignes[nom].sha256) == 64, nom


# ------------------------------------------------------------------------------ texte partiel
@pytest.mark.exigence("EX-35")
def test_mesure_texte_partiel_journalisee(jeu_de_test, tmp_path):
    f, source, ocr, corps, journal, _ = traiter(jeu_de_test, tmp_path, "2")
    assert journal.count(" : texte partiel : ") == f["pages"]
    assert rapport.lire(ocr)[source.name].statut == f["statut"]
    pages = recalibrage.lire_journal(ocr)
    mesures = [pages[(source.name, n)].rendement_encre for n in range(1, f["pages"] + 1)]
    assert all(r is not None and r > 0 for r in mesures)


def test_rendement_encre():
    assert pdf.rendement_encre(600, 0.05, 600) == pytest.approx(20.0)
    assert pdf.rendement_encre(10, 0.0, 600) is None


@pytest.mark.exigence("EX-40", "EX-60")
def test_champ_sans_nom_hors_acroform(tmp_path):
    """Recette rc3 (29/11/2026) : champ sans nom posé sur une page tournée d'un PDF dont le
    catalogue n'a pas de dictionnaire AcroForm (`is_form_pdf` faux) : même erreur."""
    doc = pymupdf.open()
    page = doc.new_page()
    page.set_rotation(90)
    m = page.derotation_matrix
    page.insert_text(pymupdf.Point(72, 100) * m, "Formulaire MOTHORSFORM", fontname="helv", fontsize=12, rotate=90)
    champ = pymupdf.Widget()
    champ.field_type = pymupdf.PDF_WIDGET_TYPE_TEXT
    champ.field_name = "provisoire"
    champ.field_value = "valeur"
    champ.rect = pymupdf.Rect(72, 150, 300, 170) * m
    page.add_widget(champ)
    doc.xref_set_key(next(page.widgets()).xref, "T", "null")
    doc.xref_set_key(doc.pdf_catalog(), "AcroForm", "null")
    chemin = tmp_path / "hors_acroform.pdf"
    doc.save(chemin)
    relu = pymupdf.open(chemin)
    assert not relu.is_form_pdf and not next(relu[0].widgets()).field_name
    assert "MOTHORSFORM" in markdown_pdf.convertir(str(chemin))
