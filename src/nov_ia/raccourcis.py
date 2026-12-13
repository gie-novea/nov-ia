"""Raccourcis de l'outil (EX-13, EX-15, EX-70), créés et retirés sans droits d'administrateur.

Entrées de menu (décision du 29/11/2026) : « Convertir en Markdown » (principale, Markdown
seul) et « Convertir en Markdown + PDF consultable ».
- Windows : fichiers `.lnk` dans `%APPDATA%\\Microsoft\\Windows\\SendTo` (« Envoyer vers »),
  cible = lanceur sans console de l'outil (`nov-iaw.exe`, chemin absolu) suivi de
  `--sortie …` ; plus un raccourci « Convertir en Markdown » sur le Bureau, sur lequel on
  dépose des fichiers ou des dossiers (glisser-déposer). Le `.lnk` est écrit par l'objet COM
  `WScript.Shell`, appelé depuis Windows PowerShell (PV-02 : aucune dépendance, aucun droit).
- macOS : Actions rapides (lots `.workflow` dans `~/Library/Services`) recevant « fichiers ou
  dossiers » dans le Finder et appelant l'outil par son chemin absolu (`"$@"`) ; plus une
  application de dépôt « Convertir en Markdown » compilée par `osacompile` (outil du système)
  dans `~/Applications`, avec un lien sur le Bureau : on y dépose des fichiers ou des dossiers.
  Le Finder est prévenu par `pbs -update`.
Les entrées « OCR - … » des versions antérieures sont retirées à l'installation.
"""

import dataclasses
import os
import pathlib
import plistlib
import shutil
import subprocess
import sys
import tempfile
import uuid

ENTREES = (("md", "Convertir en Markdown"), ("les-deux", "Convertir en Markdown + PDF consultable"))
LIBELLE_DEPOT = "Convertir en Markdown"  # raccourci du Bureau (Windows), application de dépôt (macOS)
ANCIENS_LIBELLES = ("OCR - Rendre lisible (PDF)", "OCR - Convertir en Markdown", "OCR - Les deux")
FICHIER_CIBLE = "nov-ia-cible.txt"  # dans l'application de dépôt : cible et sortie, pour `etat`
FINDER = "/System/Library/CoreServices/Finder.app"


class ErreurRaccourcis(Exception):
    """Création ou suppression impossible : message en français."""


@dataclasses.dataclass(frozen=True)
class Raccourci:
    genre: str          # « menu », « bureau » ou « application »
    sortie: str
    libelle: str
    chemin: pathlib.Path


# ------------------------------------------------------------------------------ emplacements
def lanceur() -> pathlib.Path:
    """Chemin absolu du lanceur appelé par les raccourcis : lanceur sans console sous Windows
    (`nov-iaw.exe`), commande `nov-ia` sous macOS, dans l'installation courante."""
    nom = "nov-iaw.exe" if sys.platform == "win32" else "nov-ia"
    voisin = pathlib.Path(sys.executable).parent / nom
    if voisin.is_file():
        return voisin
    trouve = shutil.which(nom)
    if trouve:
        return pathlib.Path(trouve).resolve()
    raise ErreurRaccourcis(f"lanceur {nom} introuvable : relancer le script d'installation")


def dossier_raccourcis() -> pathlib.Path:
    """Dossier des entrées de menu : « Envoyer vers » (Windows), Services (macOS)."""
    if sys.platform == "win32":
        return pathlib.Path(os.environ.get("APPDATA", pathlib.Path.home() / "AppData" / "Roaming")) / \
            "Microsoft" / "Windows" / "SendTo"
    return pathlib.Path.home() / "Library" / "Services"


def bureau() -> pathlib.Path:
    """Bureau de l'utilisateur (sous Windows, dossier réel, éventuellement redirigé vers OneDrive)."""
    if sys.platform == "win32":
        r = _powershell("[Environment]::GetFolderPath('Desktop')")
        chemin = r.stdout.strip()
        if r.returncode == 0 and chemin:
            return pathlib.Path(chemin)
    return pathlib.Path.home() / "Desktop"


def dossier_applications() -> pathlib.Path:
    """Applications de l'utilisateur (macOS), sans droits d'administrateur."""
    return pathlib.Path.home() / "Applications"


def liste() -> list[Raccourci]:
    """Raccourcis de l'outil sur cette plateforme."""
    if sys.platform == "win32":
        menus = [Raccourci("menu", s, l, dossier_raccourcis() / f"{l}.lnk") for s, l in ENTREES]
        return menus + [Raccourci("bureau", "md", LIBELLE_DEPOT, bureau() / f"{LIBELLE_DEPOT}.lnk")]
    menus = [Raccourci("menu", s, l, dossier_raccourcis() / f"{l}.workflow") for s, l in ENTREES]
    application = dossier_applications() / f"{LIBELLE_DEPOT}.app"
    return menus + [Raccourci("application", "md", LIBELLE_DEPOT, application),
                    Raccourci("bureau", "md", LIBELLE_DEPOT, bureau() / f"{LIBELLE_DEPOT}.app")]


def chemins() -> dict[str, pathlib.Path]:
    """Entrées de menu : {sortie: chemin}."""
    return {r.sortie: r.chemin for r in liste() if r.genre == "menu"}


def _anciens() -> list[pathlib.Path]:
    extension = ".lnk" if sys.platform == "win32" else ".workflow"
    return [dossier_raccourcis() / f"{l}{extension}" for l in ANCIENS_LIBELLES]


# ------------------------------------------------------------------------------ Windows
def _powershell(script: str) -> subprocess.CompletedProcess:
    options = {"creationflags": subprocess.CREATE_NO_WINDOW} if sys.platform == "win32" else {}
    return subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
                           "-Command", script], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=60, **options)


def _ps(valeur) -> str:
    return "'" + str(valeur).replace("'", "''") + "'"


def _creer_lnk(chemin: pathlib.Path, cible: pathlib.Path, arguments: str) -> None:
    r = _powershell(
        "$s = New-Object -ComObject WScript.Shell; "
        f"$l = $s.CreateShortcut({_ps(chemin)}); $l.TargetPath = {_ps(cible)}; "
        f"$l.Arguments = {_ps(arguments)}; $l.WorkingDirectory = {_ps(pathlib.Path.home())}; "
        f"$l.Description = {_ps('nov-ia ' + arguments)}; $l.WindowStyle = 7; $l.Save()")
    if r.returncode != 0 or not chemin.is_file():
        raise ErreurRaccourcis(f"création du raccourci {chemin.name} impossible : {r.stderr.strip()[:300]}")


def lire_lnk(chemin: pathlib.Path) -> tuple[str, str] | None:
    """(cible, arguments) d'un raccourci .lnk, ou None s'il est illisible."""
    r = _powershell("$s = New-Object -ComObject WScript.Shell; "
                    f"$l = $s.CreateShortcut({_ps(chemin)}); Write-Output $l.TargetPath; Write-Output $l.Arguments")
    lignes = r.stdout.splitlines()
    return (lignes[0].strip(), lignes[1].strip()) if r.returncode == 0 and len(lignes) >= 2 else None


# ------------------------------------------------------------------------------ macOS : Actions rapides
def script_action(cible: pathlib.Path, sortie: str) -> str:
    return f'"{cible}" --sortie {sortie} "$@"\n'


def _document_wflow(cible: pathlib.Path, sortie: str) -> dict:
    """Description Automator d'une Action rapide « Exécuter un script shell », entrée des
    fichiers ou dossiers du Finder transmise comme arguments (inputMethod 1)."""
    return {
        "AMApplicationBuild": "523", "AMApplicationVersion": "2.10", "AMDocumentVersion": "2",
        "actions": [{"action": {
            "AMAccepts": {"Container": "List", "Optional": True, "Types": ["com.apple.cocoa.string"]},
            "AMActionVersion": "2.0.3", "AMApplication": ["Automator"], "AMParameterProperties": {
                "COMMAND_STRING": {}, "CheckedForUserDefaultShell": {}, "inputMethod": {}, "shell": {},
                "source": {}},
            "AMProvides": {"Container": "List", "Types": ["com.apple.cocoa.string"]},
            "ActionBundlePath": "/System/Library/Automator/Run Shell Script.action",
            "ActionName": "Exécuter un script shell",
            "ActionParameters": {"COMMAND_STRING": script_action(cible, sortie), "CheckedForUserDefaultShell": True,
                                 "inputMethod": 1, "shell": "/bin/zsh", "source": ""},
            "BundleIdentifier": "com.apple.RunShellScript", "CFBundleVersion": "2.0.3",
            "CanShowSelectedItemsWhenRun": False, "CanShowWhenRun": True, "Category": ["AMCategoryUtilities"],
            "Class Name": "RunShellScriptAction", "InputUUID": str(uuid.uuid5(uuid.NAMESPACE_URL, f"e{sortie}")).upper(),
            "Keywords": ["Shell", "Script", "Command", "Run", "Unix"],
            "OutputUUID": str(uuid.uuid5(uuid.NAMESPACE_URL, f"s{sortie}")).upper(),
            "UUID": str(uuid.uuid5(uuid.NAMESPACE_URL, f"a{sortie}")).upper(),
            "UnlocalizedApplications": ["Automator"], "arguments": {}, "isViewVisible": 1,
            "location": "309.000000:253.000000", "nibPath": "/System/Library/Automator/Run Shell Script.action/"
                                                            "Contents/Resources/Base.lproj/main.nib"},
            "isViewVisible": 1}],
        "connectors": {},
        # Comme une Action rapide enregistrée par Automator et limitée au Finder (« dans :
        # Finder »), en accord avec le NSRequiredContext de l'Info.plist.
        "workflowMetaData": {"applicationBundleID": "com.apple.finder",
                             "applicationBundleIDsByPath": {FINDER: "com.apple.finder"},
                             "applicationPath": FINDER, "applicationPaths": [FINDER],
                             "inputTypeIdentifier": "com.apple.Automator.fileSystemObject", "outputTypeIdentifier":
                             "com.apple.Automator.nothing", "presentationMode": 15, "processesInput": False,
                             "serviceApplicationBundleID": "com.apple.finder", "serviceApplicationPath": FINDER,
                             "serviceInputTypeIdentifier": "com.apple.Automator.fileSystemObject",
                             "serviceOutputTypeIdentifier": "com.apple.Automator.nothing",
                             "serviceProcessesInput": False, "systemImageName": "NSActionTemplate",
                             "useAutomaticInputType": False, "workflowTypeIdentifier":
                             "com.apple.Automator.servicesMenu"},
    }


def _info_plist(libelle: str) -> dict:
    return {"NSServices": [{"NSBackgroundColorName": "background", "NSIconName": "NSActionTemplate",
                            "NSMenuItem": {"default": libelle}, "NSMessage": "runWorkflowAsService",
                            "NSRequiredContext": {"NSApplicationIdentifier": "com.apple.finder"},
                            "NSSendFileTypes": ["public.item"]}]}


def _creer_workflow(chemin: pathlib.Path, libelle: str, cible: pathlib.Path, sortie: str) -> None:
    if chemin.exists():
        shutil.rmtree(chemin)
    contenu = chemin / "Contents"
    contenu.mkdir(parents=True)
    with open(contenu / "Info.plist", "wb") as f:
        plistlib.dump(_info_plist(libelle), f)
    with open(contenu / "document.wflow", "wb") as f:
        plistlib.dump(_document_wflow(cible, sortie), f)


def lire_workflow(chemin: pathlib.Path) -> str | None:
    """Script shell d'une Action rapide, ou None si elle est illisible."""
    try:
        with open(chemin / "Contents" / "document.wflow", "rb") as f:
            return plistlib.load(f)["actions"][0]["action"]["ActionParameters"]["COMMAND_STRING"]
    except (OSError, KeyError, IndexError, plistlib.InvalidFileException):
        return None


def defaut_info_plist(chemin: pathlib.Path, libelle: str) -> str | None:
    """Défaut de l'Info.plist d'une Action rapide (retour d'un premier utilisateur du
    13/12/2026 : Actions rapides absentes du clic droit), ou None s'il est conforme : service
    NSServices au libellé attendu, message runWorkflowAsService, fichiers et dossiers reçus."""
    try:
        with open(chemin / "Contents" / "Info.plist", "rb") as f:
            services = plistlib.load(f).get("NSServices")
    except FileNotFoundError:
        return "Info.plist absent"
    except (OSError, plistlib.InvalidFileException, AttributeError):
        return "Info.plist illisible"
    if not isinstance(services, list) or not services or not isinstance(services[0], dict):
        return "Info.plist sans NSServices"
    s = services[0]
    if (s.get("NSMenuItem") or {}).get("default") != libelle:
        return "Info.plist : NSMenuItem inattendu"
    if s.get("NSMessage") != "runWorkflowAsService":
        return "Info.plist : NSMessage inattendu"
    if "public.item" not in (s.get("NSSendFileTypes") or []):
        return "Info.plist : NSSendFileTypes ne couvre pas fichiers et dossiers"
    return None


RAPPEL_ACTIONS_RAPIDES = ("si une Action rapide n'apparaît pas au clic droit : Actions rapides, puis "
                          "« Personnaliser… », cocher les entrées « Convertir en Markdown », sinon fermer "
                          "la session puis la rouvrir")


def _actualiser_services() -> None:
    pbs = pathlib.Path("/System/Library/CoreServices/pbs")
    if pbs.exists():
        subprocess.run([str(pbs), "-update"], capture_output=True, timeout=60, check=False)


# Activation des Actions rapides (13/12/2026). Diagnostic sur macOS 26 : un lot .workflow
# déposé par un script est enregistré par macOS (`pbs -dump`) mais n'est activé ni au clic
# droit du Finder ni dans le menu Services tant que l'utilisateur ne le coche pas dans
# « Personnaliser… ». Automator, lui, inscrit cette activation dans les préférences « pbs »
# de l'utilisateur (NSServicesStatus, clé « (null) - libellé - runWorkflowAsService ») ; l'outil
# l'inscrit de même à la création et la retire à la suppression, sans toucher aux autres.
STATUT_ACTIVE = {"enabled_context_menu": True, "enabled_services_menu": True,
                 "presentation_modes": {"ContextMenu": True, "FinderPreview": True, "ServicesMenu": True,
                                        "TouchBar": True}}


def cle_statut(libelle: str) -> str:
    return f"(null) - {libelle} - runWorkflowAsService"


def statuts_modifies(preferences: dict, libelles_actifs, libelles_retires) -> dict:
    """Préférences « pbs » où les Actions rapides de l'outil sont activées (libelles_actifs) ou
    retirées (libelles_retires) ; les autres entrées sont conservées telles quelles."""
    nouvelles = dict(preferences)
    statuts = dict(nouvelles.get("NSServicesStatus") or {})
    for libelle in libelles_retires:
        statuts.pop(cle_statut(libelle), None)
    for libelle in libelles_actifs:
        statuts[cle_statut(libelle)] = STATUT_ACTIVE
    nouvelles["NSServicesStatus"] = statuts
    return nouvelles


def _lire_preferences_pbs() -> dict:
    sortie = subprocess.run(["defaults", "export", "pbs", "-"], capture_output=True, timeout=60, check=False)
    try:
        return plistlib.loads(sortie.stdout) if sortie.returncode == 0 and sortie.stdout else {}
    except plistlib.InvalidFileException:
        return {}


def _ecrire_statuts(libelles_actifs, libelles_retires) -> None:
    """Inscrit l'activation par `defaults import` (préférences relues par macOS) ; un échec
    n'empêche pas l'installation : l'utilisateur peut cocher l'Action rapide lui-même."""
    preferences = statuts_modifies(_lire_preferences_pbs(), libelles_actifs, libelles_retires)
    subprocess.run(["defaults", "import", "pbs", "-"], input=plistlib.dumps(preferences),
                   capture_output=True, timeout=60, check=False)


def actions_rapides_activees() -> bool:
    statuts = _lire_preferences_pbs().get("NSServicesStatus") or {}
    return all((statuts.get(cle_statut(l)) or {}).get("enabled_context_menu") for _, l in ENTREES)


# ------------------------------------------------------------------------------ macOS : application de dépôt
def _chaine_applescript(texte: str) -> str:
    return '"' + texte.replace("\\", "\\\\").replace('"', '\\"') + '"'


def script_depot(cible: pathlib.Path, sortie: str) -> str:
    """AppleScript de l'application de dépôt : les éléments déposés sont passés à l'outil,
    lancé en arrière-plan (sa fenêtre de progression s'ouvre) ; ouverte par un double-clic,
    l'application explique comment s'en servir."""
    return (
        "on open lesElements\n"
        '\tset arguments to ""\n'
        "\trepeat with unElement in lesElements\n"
        '\t\tset arguments to arguments & " " & quoted form of (POSIX path of unElement)\n'
        "\tend repeat\n"
        f"\tdo shell script quoted form of {_chaine_applescript(str(cible))} & \" --sortie {sortie}\" & arguments"
        ' & " >/dev/null 2>&1 &"\n'
        "end open\n"
        "on run\n"
        '\tdisplay dialog "Déposez des fichiers ou des dossiers sur cette icône pour les convertir en Markdown." '
        f'buttons {{"OK"}} default button "OK" with title {_chaine_applescript(LIBELLE_DEPOT)}\n'
        "end run\n")


def _creer_application(chemin: pathlib.Path, cible: pathlib.Path, sortie: str) -> None:
    if chemin.exists():
        shutil.rmtree(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as dossier:
        source = pathlib.Path(dossier) / "depot.applescript"
        source.write_text(script_depot(cible, sortie), encoding="utf-8")
        r = subprocess.run(["osacompile", "-o", str(chemin), str(source)], capture_output=True, text=True,
                           timeout=120, check=False)
    if r.returncode != 0 or not chemin.is_dir():
        raise ErreurRaccourcis(f"création de l'application {chemin.name} impossible : {r.stderr.strip()[:300]}")
    (chemin / "Contents" / "Resources" / FICHIER_CIBLE).write_text(f"{cible}\n--sortie {sortie}\n", encoding="utf-8")


def lire_application(chemin: pathlib.Path) -> tuple[str, str] | None:
    """(cible, arguments) d'une application de dépôt, ou None si elle est illisible."""
    try:
        lignes = (chemin / "Contents" / "Resources" / FICHIER_CIBLE).read_text(encoding="utf-8").splitlines()
    except OSError:
        return None
    return (lignes[0], lignes[1]) if len(lignes) >= 2 else None


def _creer_lien(chemin: pathlib.Path, cible: pathlib.Path) -> None:
    if chemin.is_symlink() or chemin.exists():
        _retirer(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    os.symlink(cible, chemin)


# ------------------------------------------------------------------------------ commandes
def _retirer(chemin: pathlib.Path) -> bool:
    if chemin.is_symlink() or chemin.is_file():
        chemin.unlink()
        return True
    if chemin.is_dir():
        shutil.rmtree(chemin)
        return True
    return False


def creer() -> list[pathlib.Path]:
    """Crée (ou recrée, sans doublon) les raccourcis ; retire ceux des versions antérieures ;
    renvoie les chemins créés."""
    if sys.platform not in ("win32", "darwin"):
        raise ErreurRaccourcis("raccourcis disponibles sous Windows et macOS seulement")
    cible = lanceur()
    for ancien in _anciens():
        _retirer(ancien)
    crees = []
    racs = liste()
    application = next((r.chemin for r in racs if r.genre == "application"), None)
    for r in racs:
        r.chemin.parent.mkdir(parents=True, exist_ok=True)
        if sys.platform == "win32":
            _creer_lnk(r.chemin, cible, f"--sortie {r.sortie}")
        elif r.genre == "menu":
            _creer_workflow(r.chemin, r.libelle, cible, r.sortie)
        elif r.genre == "application":
            _creer_application(r.chemin, cible, r.sortie)
        else:
            _creer_lien(r.chemin, application)
        crees.append(r.chemin)
    if sys.platform == "darwin":
        _ecrire_statuts([l for _, l in ENTREES], ANCIENS_LIBELLES)
        _actualiser_services()
    return crees


def supprimer() -> list[pathlib.Path]:
    """Retire les raccourcis de l'outil (et ceux des versions antérieures), et eux seuls ;
    renvoie les chemins retirés."""
    retires = [p for p in [r.chemin for r in liste()] + _anciens() if _retirer(p)]
    if sys.platform == "darwin":
        _ecrire_statuts([], [l for _, l in ENTREES] + list(ANCIENS_LIBELLES))
        if retires:
            _actualiser_services()
    return retires


def etat() -> tuple[bool, str]:
    """Contrôle de `verifier` (EX-71) : les raccourcis existent et pointent vers
    l'installation courante."""
    if sys.platform not in ("win32", "darwin"):
        return False, "raccourcis disponibles sous Windows et macOS seulement"
    try:
        cible = lanceur()
    except ErreurRaccourcis as e:
        return False, str(e)
    racs = liste()
    for r in racs:
        if not (r.chemin.exists() or r.chemin.is_symlink()):
            return False, f"raccourci « {r.libelle} » ({r.genre}) absent : relancer le script d'installation"
        if sys.platform == "win32":
            lu = lire_lnk(r.chemin)
            bon = lu is not None and pathlib.Path(lu[0]) == cible and lu[1] == f"--sortie {r.sortie}"
        elif r.genre == "menu":
            defaut = defaut_info_plist(r.chemin, r.libelle)
            if defaut:
                return False, (f"Action rapide « {r.libelle} » : {defaut} : relancer le script d'installation ; "
                               f"{RAPPEL_ACTIONS_RAPIDES}")
            bon = lire_workflow(r.chemin) == script_action(cible, r.sortie)
        elif r.genre == "application":
            bon = lire_application(r.chemin) == (str(cible), f"--sortie {r.sortie}")
        else:
            bon = r.chemin.is_symlink() and lire_application(r.chemin.resolve()) == (str(cible), f"--sortie {r.sortie}")
        if not bon:
            return False, (f"raccourci « {r.libelle} » ({r.genre}) ne pointe pas vers l'installation courante : "
                           "relancer le script d'installation")
    message = f"{len(racs)} raccourcis présents (menu {dossier_raccourcis()}, Bureau {bureau()})"
    if sys.platform == "darwin" and not actions_rapides_activees():
        return False, ("Actions rapides présentes mais non activées au clic droit : relancer le script "
                       f"d'installation ; {RAPPEL_ACTIONS_RAPIDES}")
    if sys.platform == "darwin":
        message += f" ; Actions rapides et leur Info.plist conformes ; {RAPPEL_ACTIONS_RAPIDES}"
    return True, message
