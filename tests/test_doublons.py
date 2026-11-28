"""Doublons d'un lot (EX-84, recette du 28/11/2026) : fichier 23 du jeu de test."""

import hashlib
import shutil

import pytest

from ocr_md import archives, avertissements, cli, config, interface, rapport, traitement
from tests import recalibrage


@pytest.fixture
def parametres(tmp_path):
    f = tmp_path / "essai.toml"
    f.write_text("intervalle_tentatives_s = 0\n", encoding="utf-8")
    return config.charger(f, fichier_utilisateur=tmp_path / "absent.toml")


def lancer(p, *arguments):
    bilan = traitement.BilanLot()
    code = traitement.executer(cli.analyser([str(a) for a in arguments]), p, bilan=bilan)
    return code, bilan


@pytest.fixture
def dossier_doublons(jeu_de_test, tmp_path):
    racine, m = jeu_de_test
    c = tmp_path / "P" / "doublons"
    shutil.copytree(racine / "doublons", c)
    return c, m["doublons"]


@pytest.fixture
def espion_extraction(monkeypatch):
    extraites = []
    origine = archives.developper

    def espion(element, *a, **k):
        extraites.append(element.relatif)
        return origine(element, *a, **k)

    monkeypatch.setattr(archives, "developper", espion)
    return extraites


@pytest.mark.exigence("EX-84", "EX-82", "EX-48", "EX-16")
def test_doublons_non_retraites(dossier_doublons, parametres):
    c, attendus = dossier_doublons
    code, bilan = lancer(parametres, "--sortie", "les-deux", "--sans-interface", c)
    assert code == traitement.SUCCES
    lignes = rapport.lire(c.parent / "_OCR")
    assert {k: (l.statut, l.doublon_de) for k, l in lignes.items()} == \
        {k: (v["statut"], v["doublon_de"]) for k, v in attendus.items()}
    ocr = c.parent / "_OCR"
    for rel, v in attendus.items():
        l = lignes[rel]
        assert len(l.sha256) == 64
        if v["statut"] == "doublon":
            # non retraité : aucune sortie, même empreinte que le fichier conservé
            assert l.sorties == () and l.pages is None and l.sha256 == lignes[v["doublon_de"]].sha256
            assert l.message == traitement.message_doublon(v["doublon_de"])
            assert not (ocr / f"{rel}.md").exists() and not (ocr / rel).exists()
        else:
            assert (ocr / f"{rel}.md").is_file()
    source = c / "Candidatures" / "Candidat A" / "DC1.pdf"
    assert lignes["doublons/Candidatures/Candidat A/DC1.pdf"].sha256 == hashlib.sha256(source.read_bytes()).hexdigest()
    # _AVERTISSEMENTS.md : rubrique « Doublons », triée par chemin
    texte = (ocr / avertissements.NOM_AVERTISSEMENTS).read_text(encoding="utf-8")
    assert "pieces_doublons: 3" in texte and "\n## Doublons\n" in texte
    rubrique = texte.split("\n## Doublons\n")[1]
    doublons = sorted((k for k, v in attendus.items() if v["statut"] == "doublon"), key=str.casefold)
    assert [l.split(" | ")[0].lstrip("| ") for l in rubrique.splitlines() if l.startswith("| doublons/")] == doublons
    # fenêtre de fin et journal
    b = rapport.bilan(bilan.lignes)
    assert b["doublons"] == 3 and b["traites"] == 3 and b["signales"] == 0
    assert "Fichiers en double dans le lot, non retraités : 3" in interface.texte_bilan(bilan)
    journal = (ocr / rapport.NOM_JOURNAL).read_text(encoding="utf-8")
    assert "doublons/Candidatures/Candidat C/DC1 recopié.pdf : doublon de doublons/Candidatures/Candidat A/DC1.pdf" \
        in journal


@pytest.mark.exigence("EX-84", "EX-52", "EX-83")
def test_relance_avec_doublons(dossier_doublons, parametres, espion_extraction):
    c, attendus = dossier_doublons
    lancer(parametres, "--sortie", "md", "--sans-interface", c)
    espion_extraction.clear()
    _, bilan = lancer(parametres, "--sortie", "md", "--sans-interface", c)
    # tout est à jour, doublons compris ; l'archive inchangée n'est pas extraite
    assert {l.action for l in bilan.lignes} == {"ignore_a_jour"}
    assert {l.chemin_relatif: l.statut for l in bilan.lignes} == {k: v["statut"] for k, v in attendus.items()}
    assert espion_extraction == []
    # le fichier conservé disparaît : sa copie du dossier est traitée, le membre de l'archive
    # devient le doublon de cette copie
    (c / "Candidatures" / "Candidat A" / "DC1.pdf").unlink()
    _, bilan = lancer(parametres, "--sortie", "md", "--sans-interface", c)
    lignes = {l.chemin_relatif: l for l in bilan.lignes}
    copie = "doublons/Candidatures/Candidat C/DC1 recopié.pdf"
    assert (lignes[copie].statut, lignes[copie].action) == ("natif", "traite")
    membre = lignes["doublons/Candidatures.zip/Candidatures/Candidat A/DC1.pdf"]
    assert (membre.statut, membre.doublon_de) == ("doublon", copie)
    assert espion_extraction == ["doublons/Candidatures.zip"]


@pytest.mark.exigence("EX-84")
def test_fichier_devenu_doublon_perd_ses_sorties(dossier_doublons, parametres):
    c, _ = dossier_doublons
    # l'archive seule : son contenu est traité
    lancer(parametres, "--sortie", "md", "--sans-interface", c / "Candidatures.zip")
    ocr = c / "_OCR" / "Candidatures.zip" / "Candidatures" / "Candidat A"
    assert (ocr / "DC1.pdf.md").is_file()
    # puis l'archive et son dossier frère, depuis le même parent : le dossier l'emporte
    lancer(parametres, "--sortie", "md", "--sans-interface", c / "Candidatures", c / "Candidatures.zip")
    lignes = rapport.lire(c / "_OCR")
    assert lignes["Candidatures.zip/Candidatures/Candidat A/DC1.pdf"].doublon_de == "Candidatures/Candidat A/DC1.pdf"
    assert not (ocr / "DC1.pdf.md").exists()
    assert (c / "_OCR" / "Candidatures.zip" / "Candidatures" / "Candidat B" / "Nouveau.pdf.md").is_file()


@pytest.mark.exigence("EX-84")
def test_forcer_ne_retraite_pas_un_doublon(dossier_doublons, parametres):
    c, attendus = dossier_doublons
    lancer(parametres, "--sortie", "md", "--sans-interface", c)
    _, bilan = lancer(parametres, "--sortie", "md", "--forcer", "--sans-interface", c)
    assert {l.chemin_relatif: l.statut for l in bilan.lignes} == {k: v["statut"] for k, v in attendus.items()}


# ------------------------------------------------------------------------------ recalibrage
def _journal(dossier, fichiers):
    lignes = []
    for rel, (inconnus, res) in fichiers.items():
        lignes += [f"2026-11-28 10:00:00 INFO {rel} : OCR par Windows.Media.Ocr, langue fr-FR",
                   f"2026-11-28 10:00:01 INFO {rel} : page 1 : image : résolution {res} dpi, part de gris 0.40, "
                   f"contraste 200, bruit 2.0 : bonne",
                   f"2026-11-28 10:00:02 INFO {rel} : page 1 : mots 120, évaluables 100, inconnus {inconnus}, "
                   f"aberrants 0.0, fragmentés 0.0, mélanges 0.0, densité 1.0 : bonne"]
    dossier.mkdir(parents=True, exist_ok=True)
    (dossier / rapport.NOM_JOURNAL).write_text("\n".join(lignes) + "\n", encoding="utf-8")


@pytest.mark.exigence("EX-84", "EX-76")
def test_recalibrage_sans_doublons(tmp_path, capsys):
    ocr = tmp_path / "_OCR"
    # journal antérieur à la détection : « x.zip/a.pdf » a les mêmes mesures que « a.pdf » ;
    # « c.pdf » est un doublon de « b.pdf » d'après le rapport, malgré des mesures différentes
    _journal(ocr, {"x.zip/a.pdf": (0.12, 150), "a.pdf": (0.12, 150), "b.pdf": (0.02, 300), "c.pdf": (0.03, 300)})
    rapport.ecrire(ocr, {"c.pdf": rapport.LigneRapport("c.pdf", "pdf", statut="doublon", doublon_de="b.pdf")},
                   intervalle_s=0)
    pages = recalibrage.lire_journal(ocr)
    assert recalibrage.doublons(ocr, pages) == {"x.zip/a.pdf": "a.pdf", "c.pdf": "b.pdf"}
    gabarit = tmp_path / "verite.csv"
    assert recalibrage.main(["gabarit", str(ocr), "--nombre", "10", "--sortie", str(gabarit)]) == 0
    assert "2 doublon(s) écarté(s)" in capsys.readouterr().out
    texte = gabarit.read_text(encoding="utf-8-sig")
    assert "x.zip/a.pdf" not in texte and "c.pdf" not in texte and "a.pdf" in texte
    gabarit.write_text("fichier;page;verdict\nx.zip/a.pdf;1;mauvais\na.pdf;1;mauvais\nc.pdf;1;correct\n",
                       encoding="utf-8")
    assert recalibrage.main(["calibrer", str(ocr), str(gabarit)]) == 0
    sortie = capsys.readouterr().out
    assert "doublon de a.pdf, compté une fois : x.zip/a.pdf page 1" in sortie
    assert "2 page(s) jugée(s)" in sortie  # a.pdf, et c.pdf reporté sur b.pdf
