"""Corrections de la rc3 après la vérité terrain n° 2 (28/11/2026) : contrôle des identifiants
et des montants, indicateur texte_partiel, Markdown qui répète ou colle des mots absents du
calque. Le champ de formulaire sans nom est couvert par tests/test_recette_rc2.py."""

import pathlib
import re

import pytest

from ocr_md import config, identifiants as ident, markdown_pdf, rapport
from ocr_md.traiteurs import pdf
from tests import recalibrage
from tests.donnees.generer import Generateur
from tests.test_ocr_recette import parametres_essai, traiter

LETTRE = ident.CAUSE_LETTRE
REPERE = re.compile(r"<!-- identifiant invalide \((\w+), ([^)]+)\) : vérifier sur l'original -->")


# ------------------------------------------------------------------------------ identifiants
@pytest.mark.exigence("EX-36")
@pytest.mark.parametrize("texte", [
    f"SIREN : 732 829 320", f"SIRET {Generateur.SIRET_VALIDE}", "SIRET : 732 829 320 00074 le",
    "732 829 320 00074", f"IBAN {Generateur.IBAN_VALIDE} BIC AGRIFRPP", f"TVA {Generateur.TVA_VALIDE}",
    "TVA FR 44 732 829 320", "RCS Besançon B 732 829 320 ou autre", "Capital : 10 000,00 €", "Il 100 € et la France",
    "SIRET 35600000000048", "téléphone 03 81 25 00 00", "lot 2 : 1 250 EUR HT"])
def test_identifiant_valide_jamais_signale(texte):
    assert ident.controler(texte) == []
    assert ident.annoter(texte) == texte


@pytest.mark.exigence("EX-36")
@pytest.mark.parametrize("texte, attendu", [
    ("SIRET 73282932000075", ("SIRET", ident.CAUSE_CLE)),
    ("SIREN 732 829 321", ("SIREN", ident.CAUSE_CLE)),
    ("SIREN 7328O9320", ("SIREN", LETTRE)),
    ("732 829 32O 00074", ("SIRET", LETTRE)),
    ("IBAN FR76 6000 0112 3456 7890 189 BIC", ("IBAN", ident.CAUSE_LONGUEUR)),
    ("IBAN FR76 3000 6000 0112 3456 7890 180", ("IBAN", ident.CAUSE_CLE)),
    ("IBAN FR76 3OOO 6000 0112 3456 7890 189", ("IBAN", LETTRE)),
    ("TVA FR45732829320", ("TVA", ident.CAUSE_CLE)),
    ("TVA FR44 7328293I0", ("TVA", LETTRE)),
    ("Capital social : 10 OOO,OO Euros", ("montant", LETTRE)),
    ("soit 1O0 000 €", ("montant", LETTRE)),
    ("total 1 25l,00 EUR", ("montant", LETTRE))])
def test_identifiant_invalide_signale(texte, attendu):
    anomalies = ident.controler(texte)
    assert [(a.type, a.cause) for a in anomalies] == [attendu]
    annote = ident.annoter(texte)
    assert annote.replace(" " + anomalies[0].repere, "") == texte  # texte jamais corrigé
    assert REPERE.search(annote).groups() == attendu


def test_cles():
    assert ident.luhn("732829320") and not ident.luhn("732829321")
    assert ident.iban_valide(Generateur.IBAN_VALIDE.replace(" ", ""))
    assert ident.cle_tva("732829320") == 44
    assert ident.siret_valide("35600000000048")  # La Poste : somme des chiffres multiple de 5


@pytest.mark.exigence("EX-36", "EX-41")
def test_fichier_identifiants(jeu_de_test, tmp_path):
    f, source, ocr, corps, journal, _ = traiter(jeu_de_test, tmp_path, "27")
    ligne = rapport.lire(ocr)[source.name]
    # signalement local (29/11/2026) : la page ne devient pas douteuse
    assert ligne.statut == "ocrise" and ligne.pages_douteuses == ()
    assert ligne.identifiants_a_verifier == f["identifiants_a_verifier"]
    avert = (ocr / "_AVERTISSEMENTS.md").read_text(encoding="utf-8")
    assert "## Identifiants à vérifier" in avert and f"| {source.name} | {f['identifiants_a_verifier']} |" in avert
    assert "732 829" not in avert
    pages = re.split(r"<!-- page \d+[^>]*-->", corps)[1:]
    assert REPERE.findall(pages[0]) == []
    for n, attendues in f["anomalies_attendues"].items():
        assert [list(x) for x in REPERE.findall(pages[int(n) - 1])] == attendues
    assert "732 829 32O 00074" in pages[2] and "10 OOO,00 €" in pages[2]  # tels que lus
    assert "identifiants invalides : SIRET (lettre O" in journal and "732 829" not in journal


# ------------------------------------------------------------------------------ texte partiel
@pytest.mark.exigence("EX-35")
def test_fichier_texte_partiel(jeu_de_test, tmp_path):
    f, source, ocr, corps, journal, _ = traiter(jeu_de_test, tmp_path, "28")
    ligne = rapport.lire(ocr)[source.name]
    assert ligne.statut == "douteux" and ligne.motif_douteux == (pdf.MOTIF_TEXTE_PARTIEL,)
    page = recalibrage.lire_journal(ocr)[(source.name, 1)]
    assert page.rendement_encre < config.charger().texte_partiel_rendement_max
    assert recalibrage.verdict(page, config.charger())[0] == "douteuse"


@pytest.mark.exigence("EX-35")
def test_texte_partiel_desactivable(jeu_de_test, tmp_path):
    p = parametres_essai(tmp_path, texte_partiel_rendement_max=0)
    _, source, ocr, _, _, _ = traiter(jeu_de_test, tmp_path, "28", p)
    assert rapport.lire(ocr)[source.name].statut == "ocrise"


@pytest.mark.exigence("EX-35")
def test_texte_partiel_calibrage_verite_terrain_2():
    """Mesures des six pages redressées de la vérité terrain n° 2 (caractères reconnus par cm²
    d'encre) : mauvaises 6,44, 11,67, 7,81 ; correctes à quelques erreurs près 30,00, 27,89, 33,27."""
    p = config.charger()
    assert all(pdf.texte_partiel(r, 0.03, p) for r in (6.44, 11.67, 7.81))
    assert not any(pdf.texte_partiel(r, 0.03, p) for r in (30.00, 27.89, 33.27))
    assert not pdf.texte_partiel(5.0, 0.01, p)  # page peu dense : non jugée


def test_recalibrage_deduit_le_rendement_d_un_journal_des_regles_4(tmp_path):
    journal = (
        "2026-11-28 10:00:00 INFO a.pdf : OCR par Windows.Media.Ocr, langue fr-FR (secondaire en-US), 300 dpi\n"
        "2026-11-28 10:00:01 INFO a.pdf : page 1 : peu de mots connus sur une page dense (encre 0.050) : rotations "
        "essayées, mots connus 0° : 0, 90° : 1, 180° : 1, 270° : 12 : rotation de 270° appliquée\n"
        "2026-11-28 10:00:02 INFO a.pdf : page 1 : image : résolution 300 dpi, part de gris 0.2, contraste 200, "
        "bruit 2.0 : bonne\n"
        "2026-11-28 10:00:02 INFO a.pdf : page 1 : mots 41, évaluables 20, inconnus 0.200, aberrants 0.000, "
        "fragmentés 0.000, mélanges 0.000, densité 0.322 : bonne\n")
    (tmp_path / "ocr_journal.log").write_text(journal, encoding="utf-8")
    page = recalibrage.lire_journal(tmp_path)[("a.pdf", 1)]
    assert page.rendement_encre == pytest.approx(6.44) and page.encre == 0.05
    assert recalibrage.verdict(page, config.charger())[0] == "douteuse"


# ------------------------------------------------------------------------------ Markdown
@pytest.mark.exigence("EX-40")
def test_anomalies_markdown():
    calque = "Adresse du siège 12 rue des Lilas Nom prénoms DUPONT Jean"
    assert markdown_pdf.anomalies_markdown("Adresse du siège 12 rue des Lilas Nom prénoms DUPONT Jean", calque) == ({}, [])
    repetes, colles = markdown_pdf.anomalies_markdown(
        "Adresse siègedu siègesiège 12 rue des Lilas Nom prénomsprénoms DUPONT Jean", calque)
    assert colles == ["siègedu", "siègesiège", "prénomsprénoms"]
    assert repetes == {"siège": 2, "prénoms": 1}
    # un mot collé par le moteur lui-même est dans le calque : non compté
    assert markdown_pdf.anomalies_markdown("DénominatiSOCIETE", "DénominatiSOCIETE") == ({}, [])


@pytest.mark.exigence("EX-40")
def test_repli_quand_le_markdown_repete_le_calque(jeu_de_test, tmp_path, monkeypatch):
    """La bibliothèque n'a pas reproduit le défaut sur les cas synthétiques : il est simulé en
    dupliquant un mot du Markdown qu'elle rend pour une page reconnue."""
    origine = markdown_pdf._to_markdown

    def dupliquer(chemin, pages, adaptateur, **options):
        textes = origine(chemin, pages, adaptateur, **options)
        return [re.sub(r"\b(Mémoire)\b", r"\1\1", t, count=1) for t in textes]

    monkeypatch.setattr(markdown_pdf, "_to_markdown", dupliquer)
    f, source, ocr, corps, _, _ = traiter(jeu_de_test, tmp_path, "2")
    assert "MémoireMémoire" not in corps
    assert rapport.lire(ocr)[source.name].pages_texte_simple == tuple(range(1, f["pages"] + 1))
