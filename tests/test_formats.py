"""Formats ajoutés par le recentrage du 29/11/2026 : ODT, RTF, HTML, EPUB (pandoc embarqué),
TXT, MD (copie), CSV ; DOC, XLS, PPT, PPS par LibreOffice s'il est présent."""

import shutil
import subprocess

import pytest

from nov_ia import avertissements, cli, config, formats, inventaire, rapport, traitement
from tests.donnees import formats as fabrication


@pytest.fixture
def parametres(tmp_path):
    f = tmp_path / "essai.toml"
    f.write_text("intervalle_tentatives_s = 0\n", encoding="utf-8")
    return config.charger(f, fichier_utilisateur=tmp_path / "absent.toml")


@pytest.fixture
def dossier_formats(jeu_de_test, tmp_path):
    racine, m = jeu_de_test
    shutil.copytree(racine / "formats", tmp_path / "P" / "formats")
    return tmp_path / "P", m["formats"]


def lire_md(chemin):
    texte = chemin.read_text(encoding="utf-8")
    _, entete, corps = texte.split("---", 2)
    return entete, corps


@pytest.mark.exigence("EX-45")
def test_pandoc_embarque_present():
    assert formats.chemin_pandoc() is not None and formats.chemin_pandoc().is_file()
    assert formats.version_pandoc().startswith("3.")


@pytest.mark.exigence("EX-45", "EX-40", "EX-08")
def test_formats_convertis(dossier_formats, parametres):
    lot, attendus = dossier_formats
    traitement.executer(cli.analyser(["--sans-interface", str(lot / "formats")]), parametres)
    lignes = rapport.lire(lot / "_MD")
    for rel, f in attendus.items():
        ligne = lignes[rel]
        assert ligne.statut == "natif" and ligne.type == f["type"], (rel, ligne.statut, ligne.message)
        md = lot / "_MD" / (rel + ".md")
        if f["type"] == "md":  # copie à l'identique, front matter existant non doublé
            assert md.read_bytes() == (lot / rel).read_bytes()
            continue
        entete, corps = lire_md(md)
        assert f["mot"] in corps, rel
        assert "origine_texte" in entete
    # HTML : ni script, ni image distante (pixel de suivi), ni HTML brut
    _, corps = lire_md(lot / "_MD" / "formats" / "facture.html.md")
    assert "alert(" not in corps and "pixel.gif" not in corps and "<script" not in corps
    assert "| Études" in corps and "Conditions générales" in corps
    # TXT en Windows-1252, CSV en tableau, accents ODT et RTF
    assert "Notes de réunion : décisions prises." in lire_md(lot / "_MD" / "formats" / "notes.txt.md")[1]
    csv_md = lire_md(lot / "_MD" / "formats" / "factures.csv.md")[1]
    assert "|Référence|Libellé|Montant|" in csv_md and "Libellé avec ; point-virgule" in csv_md
    for nom in ("rapport.odt", "contrat.rtf", "guide.epub"):
        assert "activités" in lire_md(lot / "_MD" / "formats" / f"{nom}.md")[1], nom
    assert "| Poste" in lire_md(lot / "_MD" / "formats" / "rapport.odt.md")[1]  # tableau ODT


@pytest.mark.exigence("EX-45", "EX-18")
def test_signature_des_nouveaux_formats(tmp_path, parametres):
    faux = tmp_path / "P" / "faux.odt"
    faux.parent.mkdir()
    faux.write_text("ceci n'est pas un ODT", encoding="utf-8")
    (tmp_path / "P" / "faux.rtf").write_text("pas un RTF", encoding="utf-8")
    traitement.executer(cli.analyser(["--sans-interface", str(tmp_path / "P")]), parametres)
    lignes = rapport.lire(tmp_path / "_MD")
    for nom in ("P/faux.odt", "P/faux.rtf"):
        assert lignes[nom].statut == "erreur" and lignes[nom].message == inventaire.MESSAGE_SIGNATURE


def test_nom_de_fichier_en_forme_d_option(tmp_path, parametres):
    """Un fichier nommé comme une option de pandoc n'est jamais pris pour une option."""
    piege = tmp_path / "P" / "--lua-filter=x.html"
    piege.parent.mkdir()
    piege.write_bytes(fabrication.html("MOTPIEGE", avec_script=False))
    r = formats.convertir_pandoc(piege, "html")
    assert "MOTPIEGE" in r.corps


# ------------------------------------------------------------------------------ anciens formats Office
@pytest.fixture
def sans_libreoffice(monkeypatch):
    monkeypatch.setattr(formats, "libreoffice", lambda: None)


@pytest.mark.exigence("EX-19")
def test_ancien_office_sans_libreoffice(tmp_path, parametres, sans_libreoffice):
    doc = tmp_path / "P" / "ancien.doc"
    doc.parent.mkdir()
    doc.write_bytes(inventaire.ENTETE_CFB + b"\0" * 512)
    traitement.executer(cli.analyser(["--sans-interface", str(doc)]), parametres)
    ligne = rapport.lire(tmp_path / "P" / "_MD")["ancien.doc"]
    assert ligne.statut == "non_pris_en_charge" and "installer LibreOffice" in ligne.message


@pytest.mark.exigence("EX-19", "EX-45")
def test_ancien_office_par_libreoffice_simule(jeu_de_test, tmp_path, parametres, monkeypatch):
    """LibreOffice simulé : la commande `soffice --convert-to docx` est remplacée par la copie
    d'un .docx du jeu de test ; vérifie l'aiguillage, la commande et la lecture du résultat."""
    racine, m = jeu_de_test
    docx = next(racine / f["chemin"] for f in m["fichiers"] if f["chemin"].endswith(".docx"))
    monkeypatch.setattr(formats, "libreoffice", lambda: tmp_path / "soffice")
    commandes = []
    vrai_run = subprocess.run

    def soffice(commande, **kw):
        if commande[0] != str(tmp_path / "soffice"):
            return vrai_run(commande, **kw)
        commandes.append(commande)
        sortie = commande[commande.index("--outdir") + 1]
        cible = commande[commande.index("--convert-to") + 1]
        __import__("os").makedirs(sortie, exist_ok=True)
        shutil.copyfile(docx, f"{sortie}/source.{cible}")
        return subprocess.CompletedProcess(commande, 0, b"", b"")

    monkeypatch.setattr(formats.subprocess, "run", soffice)
    doc = tmp_path / "P" / "ancien.doc"
    doc.parent.mkdir()
    doc.write_bytes(inventaire.ENTETE_CFB + b"\0" * 512)
    traitement.executer(cli.analyser(["--sans-interface", str(doc)]), parametres)
    ligne = rapport.lire(tmp_path / "P" / "_MD")["ancien.doc"]
    assert ligne.statut == "natif" and ligne.type == "doc", ligne.message
    assert "--headless" in commandes[0] and "docx" in commandes[0]
    assert any(a.startswith("-env:UserInstallation=") for a in commandes[0])
    entete, corps = lire_md(tmp_path / "P" / "_MD" / "ancien.doc.md")
    assert corps.strip() and 'source: "ancien.doc"' in entete


@pytest.mark.exigence("EX-19", "EX-45")
@pytest.mark.libreoffice
@pytest.mark.skipif(formats.libreoffice() is None, reason="LibreOffice absent du poste")
def test_ancien_office_par_libreoffice_reel(jeu_de_test, tmp_path):
    racine, m = jeu_de_test
    docx = next(racine / f["chemin"] for f in m["fichiers"] if f["chemin"].endswith(".docx"))
    d = tmp_path / "lo"
    subprocess.run([str(formats.libreoffice()), f"-env:UserInstallation={(tmp_path / 'profil').as_uri()}",
                    "--headless", "--convert-to", "doc", "--outdir", str(d), str(docx)], timeout=300, check=True)
    r = formats.convertir_ancien_office(next(d.glob("*.doc")), "doc")
    assert r.corps.strip() and r.moteur_md.startswith("LibreOffice")
