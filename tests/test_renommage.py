"""Renommage en nov-IA (version 1.1.0) : un dossier _MD produit par ocr-md (nom de l'outil
jusqu'à la 1.0.0) est repris sans retraitement ni fichier résiduel."""

import json

from nov_ia import config, sorties, traitement


def test_etat_des_archives_d_ocr_md_relu_puis_remplace(tmp_path):
    ancien = tmp_path / traitement.NOM_ETAT_ARCHIVES_ANCIEN
    ancien.write_text(json.dumps({"lot.zip": {"taille": 12}}), encoding="utf-8")
    assert traitement.lire_etat_archives(tmp_path) == {"lot.zip": {"taille": 12}}
    traitement.ecrire_etat_archives(tmp_path, {"lot.zip": {"taille": 13}}, config.charger(fichier_utilisateur=tmp_path / "absent.toml"))
    assert not ancien.exists()
    assert traitement.lire_etat_archives(tmp_path) == {"lot.zip": {"taille": 13}}


def test_etat_des_archives_de_nov_ia_prioritaire(tmp_path):
    (tmp_path / traitement.NOM_ETAT_ARCHIVES_ANCIEN).write_text('{"a": 1}', encoding="utf-8")
    (tmp_path / traitement.NOM_ETAT_ARCHIVES).write_text('{"b": 2}', encoding="utf-8")
    assert traitement.lire_etat_archives(tmp_path) == {"b": 2}


def test_temporaires_d_ocr_md_nettoyes(tmp_path):
    (tmp_path / "piece.pdf.md.ocr-md-tmp-123").write_text("x", encoding="utf-8")
    (tmp_path / "piece.pdf.md.nov-ia-tmp-456").write_text("x", encoding="utf-8")
    (tmp_path / "piece.pdf.md").write_text("x", encoding="utf-8")
    assert sorties.nettoyer_temporaires(tmp_path) == 2
    assert [f.name for f in tmp_path.iterdir()] == ["piece.pdf.md"]
