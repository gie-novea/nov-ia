"""Actions rapides macOS (retour d'un premier utilisateur du 13/12/2026 : absentes du clic
droit dans le Finder). Structure des lots .workflow écrits par l'outil, comparée à celle d'une
Action rapide enregistrée par Automator, et contrôle de `verifier`. Les fichiers sont des
listes de propriétés : ces tests tournent sur toutes les plateformes."""

import pathlib
import plistlib

import pytest

from nov_ia import raccourcis

CIBLE = pathlib.Path("/Users/essai/.local/bin/nov-ia")


@pytest.fixture
def action(tmp_path):
    chemin = tmp_path / "Convertir en Markdown.workflow"
    raccourcis._creer_workflow(chemin, "Convertir en Markdown", CIBLE, "md")
    return chemin


def lire(chemin, nom):
    with open(chemin / "Contents" / nom, "rb") as f:
        return plistlib.load(f)


@pytest.mark.exigence("EX-13", "EX-70")
def test_info_plist_comme_automator(action):
    service = lire(action, "Info.plist")["NSServices"][0]
    assert service["NSMenuItem"] == {"default": "Convertir en Markdown"}
    assert service["NSMessage"] == "runWorkflowAsService"
    assert service["NSSendFileTypes"] == ["public.item"]  # fichiers et dossiers
    assert service["NSRequiredContext"] == {"NSApplicationIdentifier": "com.apple.finder"}
    assert raccourcis.defaut_info_plist(action, "Convertir en Markdown") is None


@pytest.mark.exigence("EX-13", "EX-70")
def test_document_wflow_action_rapide_du_finder(action):
    doc = lire(action, "document.wflow")
    meta = doc["workflowMetaData"]
    assert meta["workflowTypeIdentifier"] == "com.apple.Automator.servicesMenu"
    assert meta["serviceInputTypeIdentifier"] == "com.apple.Automator.fileSystemObject"
    # Comme Automator pour une Action rapide limitée au Finder : application désignée.
    assert meta["serviceApplicationBundleID"] == "com.apple.finder"
    assert meta["applicationBundleIDsByPath"] == {"/System/Library/CoreServices/Finder.app": "com.apple.finder"}
    parametres = doc["actions"][0]["action"]["ActionParameters"]
    assert parametres["inputMethod"] == 1 and parametres["COMMAND_STRING"] == f'"{CIBLE}" --sortie md "$@"\n'


@pytest.mark.parametrize("contenu, attendu", [
    (None, "Info.plist absent"),
    (b"pas une liste de proprietes", "Info.plist illisible"),
    (plistlib.dumps({"CFBundleName": "x"}), "Info.plist sans NSServices"),
    (plistlib.dumps({"NSServices": [{"NSMenuItem": {"default": "Autre"}, "NSMessage": "runWorkflowAsService",
                                     "NSSendFileTypes": ["public.item"]}]}), "Info.plist : NSMenuItem inattendu"),
    (plistlib.dumps({"NSServices": [{"NSMenuItem": {"default": "Convertir en Markdown"}, "NSMessage": "autre",
                                     "NSSendFileTypes": ["public.item"]}]}), "Info.plist : NSMessage inattendu"),
    (plistlib.dumps({"NSServices": [{"NSMenuItem": {"default": "Convertir en Markdown"},
                                     "NSMessage": "runWorkflowAsService", "NSSendFileTypes": ["public.plain-text"]}]}),
     "Info.plist : NSSendFileTypes ne couvre pas fichiers et dossiers"),
])
def test_defaut_info_plist_detecte(tmp_path, contenu, attendu):
    chemin = tmp_path / "x.workflow"
    (chemin / "Contents").mkdir(parents=True)
    if contenu is not None:
        (chemin / "Contents" / "Info.plist").write_bytes(contenu)
    assert raccourcis.defaut_info_plist(chemin, "Convertir en Markdown") == attendu


@pytest.mark.exigence("EX-13", "EX-70")
def test_activation_inscrite_sans_toucher_aux_autres_services():
    autre = {"enabled_context_menu": False}
    prefs = {"FinderActive": {"APPEXTENSION-com.apple.finder.MarkupQuickAction": 1},
             "NSServicesStatus": {"(null) - Autre service - runWorkflowAsService": autre,
                                  "(null) - OCR - Les deux - runWorkflowAsService": {"enabled_context_menu": True}}}
    actifs = [l for _, l in raccourcis.ENTREES]
    apres = raccourcis.statuts_modifies(prefs, actifs, raccourcis.ANCIENS_LIBELLES)
    statuts = apres["NSServicesStatus"]
    assert statuts["(null) - Autre service - runWorkflowAsService"] == autre
    assert apres["FinderActive"] == prefs["FinderActive"]
    assert "(null) - OCR - Les deux - runWorkflowAsService" not in statuts
    for libelle in actifs:
        s = statuts[f"(null) - {libelle} - runWorkflowAsService"]
        assert s["enabled_context_menu"] and s["presentation_modes"]["ContextMenu"]
    retire = raccourcis.statuts_modifies(apres, [], actifs)
    assert set(retire["NSServicesStatus"]) == {"(null) - Autre service - runWorkflowAsService"}
    assert prefs["NSServicesStatus"]["(null) - OCR - Les deux - runWorkflowAsService"]  # entrée non modifiée en place
