"""Formats ajoutés par le recentrage du 29/11/2026 : conversion en Markdown des documents
ODT, RTF, HTML, EPUB (pandoc embarqué), TXT, CSV, et des anciens formats Office DOC, XLS, PPT,
PPS quand LibreOffice est présent sur le poste.

- pandoc : le binaire livré par le paquet `pypandoc-binary` (installé par uv sur les deux
  plateformes, aucun droit requis), appelé par son chemin, jamais celui du système. Sortie
  `gfm-raw_html` (aucun HTML brut recopié : script, formulaire, pixel de suivi), `--sandbox`
  (aucun accès au réseau ni à d'autres fichiers), chemin passé après `--` (un nom de fichier
  commençant par un tiret n'est jamais pris pour une option), images remplacées par leur
  texte alternatif (filtre `donnees/pandoc/sans-images.lua`).
- TXT : texte décodé (UTF-8, sinon Windows-1252), recopié sous le front matter ; MD : copie à
  l'identique, sans front matter (un front matter existant n'est pas doublé).
- CSV : tableau Markdown (séparateur détecté parmi « ; », « , », tabulation).
- DOC, XLS, PPT, PPS : convertis en .docx, .xlsx ou .pptx par LibreOffice (`soffice
  --headless`, profil temporaire) dans un dossier de travail, puis lus comme ces formats.
  Sans LibreOffice, ils restent « non pris en charge » avec un message clair.
"""

import csv
import functools
import io
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

from . import markdown_office
from .markdown_office import ResultatOffice, Tableau, Case, tableau_markdown
from .sorties import chemin_systeme

DELAI_PANDOC_S = 300
DELAI_LIBREOFFICE_S = 300
FORMATS_PANDOC = {"odt": "odt", "rtf": "rtf", "html": "html", "epub": "epub"}
ANCIENS_OFFICE = {"doc": "docx", "xls": "xlsx", "ppt": "pptx"}
MESSAGE_PANDOC_ABSENT = "convertisseur pandoc introuvable : relancer le script d'installation"
MESSAGE_LIBREOFFICE = "conversion par LibreOffice impossible : ouvrir le fichier dans son application, l'enregistrer au format récent, puis relancer"
FILTRE_SANS_IMAGES = pathlib.Path(__file__).parent / "donnees" / "pandoc" / "sans-images.lua"


class ErreurConversion(Exception):
    """Conversion impossible : message en français, pour le rapport."""


def _sans_console() -> dict:
    return {"creationflags": subprocess.CREATE_NO_WINDOW} if sys.platform == "win32" else {}


# ------------------------------------------------------------------------------ pandoc
def chemin_pandoc() -> pathlib.Path | None:
    """Pandoc embarqué par `pypandoc-binary`, ou None s'il manque."""
    try:
        import pypandoc
    except ImportError:
        return None
    nom = "pandoc.exe" if sys.platform == "win32" else "pandoc"
    chemin = pathlib.Path(pypandoc.__file__).parent / "files" / nom
    return chemin if chemin.is_file() else None


@functools.lru_cache(maxsize=1)
def version_pandoc() -> str:
    chemin = chemin_pandoc()
    if chemin is None:
        return "absent"
    try:
        r = subprocess.run([str(chemin), "--version"], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=60, **_sans_console())
        return r.stdout.splitlines()[0].split()[-1] if r.returncode == 0 and r.stdout else "inconnue"
    except (OSError, subprocess.SubprocessError):
        return "inconnue"


def convertir_pandoc(chemin, type_source: str, *, arret=None, **_options) -> ResultatOffice:
    pandoc = chemin_pandoc()
    if pandoc is None:
        raise ErreurConversion(MESSAGE_PANDOC_ABSENT)
    commande = [str(pandoc), "-f", FORMATS_PANDOC[type_source], "-t", "gfm-raw_html", "--wrap=none", "--sandbox",
                f"--lua-filter={FILTRE_SANS_IMAGES}", "--", chemin_systeme(chemin)]
    try:
        r = subprocess.run(commande, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=DELAI_PANDOC_S, **_sans_console())
    except subprocess.TimeoutExpired:
        raise ErreurConversion(f"conversion interrompue après {DELAI_PANDOC_S} s : document trop volumineux ou "
                               "endommagé") from None
    if r.returncode != 0:
        raise ErreurConversion(f"document {type_source.upper()} endommagé ou illisible : l'ouvrir dans son "
                               "application, l'enregistrer de nouveau, puis relancer")
    corps = r.stdout.strip()
    return ResultatOffice(corps=corps + "\n" if corps else "", pages=None, moteur_md=f"pandoc {version_pandoc()}")


# ------------------------------------------------------------------------------ texte et CSV
def lire_texte(chemin) -> str:
    """Contenu d'un fichier texte : UTF-8 (avec ou sans BOM), sinon Windows-1252."""
    with open(chemin_systeme(chemin), "rb") as f:
        brut = f.read()
    try:
        return brut.decode("utf-8-sig")
    except UnicodeDecodeError:
        return brut.decode("cp1252", errors="replace")


def convertir_txt(chemin, **_options) -> ResultatOffice:
    texte = lire_texte(chemin).replace("\r\n", "\n").replace("\r", "\n").strip()
    return ResultatOffice(corps=texte + "\n" if texte else "", pages=None, moteur_md="texte")


def convertir_csv(chemin, *, lignes_max: int = 2000, **_options) -> ResultatOffice:
    texte = lire_texte(chemin)
    echantillon = texte[:20000]
    try:
        dialecte = csv.Sniffer().sniff(echantillon, delimiters=";,\t")
    except csv.Error:
        class dialecte(csv.excel):  # séparateur le plus fréquent, à défaut de détection
            delimiter = ";" if echantillon.count(";") >= echantillon.count(",") else ","
    lignes = [l for l in csv.reader(io.StringIO(texte), dialecte) if any(c.strip() for c in l)]
    if not lignes:
        return ResultatOffice(corps="", pages=None, moteur_md="csv")
    tronque = len(lignes) > lignes_max
    lignes = lignes[:lignes_max]
    largeur = max(len(l) for l in lignes)
    t = Tableau([[Case(c.strip()) for c in l + [""] * (largeur - len(l))] for l in lignes])
    corps = tableau_markdown(t)
    if tronque:
        corps += f"\n\n*(tableau tronqué aux {lignes_max} premières lignes)*"
    return ResultatOffice(corps=corps + "\n", pages=None, moteur_md="csv")


# ------------------------------------------------------------------------------ LibreOffice
def _candidats_libreoffice() -> list[pathlib.Path]:
    if sys.platform == "win32":
        racines = [os.environ.get(v) for v in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA")]
        return [pathlib.Path(r) / sous / "LibreOffice" / "program" / "soffice.exe"
                for r in racines if r for sous in ("", "Programs")]
    if sys.platform == "darwin":
        return [pathlib.Path(r) / "LibreOffice.app" / "Contents" / "MacOS" / "soffice"
                for r in ("/Applications", pathlib.Path.home() / "Applications")]
    return []


@functools.lru_cache(maxsize=1)
def libreoffice() -> pathlib.Path | None:
    """LibreOffice installé sur le poste (détection automatique), ou None. La variable
    d'environnement OCR_MD_LIBREOFFICE peut désigner un autre `soffice`."""
    impose = os.environ.get("OCR_MD_LIBREOFFICE")
    if impose:
        return pathlib.Path(impose) if pathlib.Path(impose).is_file() else None
    for nom in ("soffice", "libreoffice"):
        trouve = shutil.which(nom)
        if trouve:
            return pathlib.Path(trouve)
    return next((c for c in _candidats_libreoffice() if c.is_file()), None)


def convertir_ancien_office(chemin, type_source: str, **options) -> ResultatOffice:
    soffice = libreoffice()
    if soffice is None:
        raise ErreurConversion(MESSAGE_LIBREOFFICE)
    cible = ANCIENS_OFFICE[type_source]
    with tempfile.TemporaryDirectory(prefix="ocr-md-lo-") as dossier:
        dossier = pathlib.Path(dossier)
        source = dossier / f"source.{type_source}"  # nom neutre : aucun caractère spécial pour soffice
        shutil.copyfile(chemin_systeme(chemin), source)
        profil = (dossier / "profil").as_uri()
        commande = [str(soffice), f"-env:UserInstallation={profil}", "--headless", "--norestore", "--nologo",
                    "--convert-to", cible, "--outdir", str(dossier / "sortie"), str(source)]
        try:
            subprocess.run(commande, capture_output=True, timeout=DELAI_LIBREOFFICE_S, check=False,
                           **_sans_console())
        except (OSError, subprocess.TimeoutExpired):
            raise ErreurConversion(MESSAGE_LIBREOFFICE) from None
        converti = dossier / "sortie" / f"source.{cible}"
        if not converti.is_file():
            raise ErreurConversion(MESSAGE_LIBREOFFICE)
        if cible != "xlsx":
            options.pop("lignes_max", None)
        r = markdown_office.CONVERTISSEURS[cible](converti, **options)
    r.moteur_md = f"LibreOffice, puis {r.moteur_md}"
    return r


# ------------------------------------------------------------------------------ aiguillage
def convertisseur(type_source: str):
    if type_source in FORMATS_PANDOC:
        return lambda chemin, **o: convertir_pandoc(chemin, type_source, **o)
    if type_source in ANCIENS_OFFICE:
        return lambda chemin, **o: convertir_ancien_office(chemin, type_source, **o)
    return {"txt": convertir_txt, "csv": convertir_csv}[type_source]
