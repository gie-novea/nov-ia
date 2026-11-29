"""Traiteurs par type de fichier : interface commune et choix selon le type.

L'orchestrateur (`traitement`) fournit à chaque traiteur un `Contexte` ; le traiteur lit la
source, produit ses sorties par `contexte.ecrivain.preparer(...)` et renvoie un
`ResultatTraitement`. Il vérifie `contexte.arret` entre deux pages et lève `Annulation`
si l'arrêt est demandé. Toute autre exception met le fichier en erreur (EX-60).

PDF et images : `pdf` ; fichiers Office (Markdown seul) : `office`.
"""

import dataclasses
import pathlib
import threading

from ..inventaire import ErreurFichier


class Annulation(Exception):
    """Arrêt demandé par l'utilisateur : le fichier en cours n'est pas terminé."""


@dataclasses.dataclass
class ResultatTraitement:
    statut: str
    pages: int | None = None
    pages_ocr: tuple[int, ...] = ()
    pages_douteuses: tuple[int, ...] = ()
    motifs: tuple[str, ...] = ()
    origine: str = ""
    pages_texte_simple: tuple[int, ...] = ()
    revisions_commentaires: str = ""
    qualite_image: str = ""            # « bonne », « mediocre », ou vide si aucune page reconnue
    message: str = ""
    orientation_essayee: int = 0       # pages reconnues de nouveau après rotation (journal du lot)
    pages_tournees: int = 0            # pages dont une rotation a été retenue
    identifiants: str = ""             # colonne identifiants_a_verifier du rapport


@dataclasses.dataclass
class Contexte:
    element: object                    # inventaire.Element
    prevues: dict[str, pathlib.Path]   # sorties demandées : {"pdf": ..., "md": ...}
    options: object                    # cli.Options
    parametres: object                 # config.Parametres
    ecrivain: object                   # sorties.Ecrivain
    journal: object                    # rapport.Journal
    arret: threading.Event
    moteur: object | None = None       # FournisseurMoteur : moteur OCR obtenu à la demande
    suivi: object | None = None        # suivi.Suivi : progression (page en cours)

    def verifier_arret(self) -> None:
        if self.arret.is_set():
            raise Annulation()


class Traiteur:
    def traiter(self, contexte: Contexte) -> ResultatTraitement:  # pragma: no cover - interface
        raise NotImplementedError


class TraiteurNonRealise(Traiteur):
    """Conversion pas encore réalisée : le fichier est signalé en erreur avec un message clair."""

    def __init__(self, jalon: int, quoi: str):
        self.message = f"{quoi} : fonction réalisée au jalon {jalon}"

    def traiter(self, contexte: Contexte) -> ResultatTraitement:
        raise ErreurFichier(self.message)


def traiteurs_par_defaut() -> dict[str, Traiteur]:
    from .office import TraiteurCopie, TraiteurOffice
    from .pdf import TraiteurImage, TraiteurPdf
    traiteurs = {"pdf": TraiteurPdf(), "image": TraiteurImage(), "md": TraiteurCopie()}
    for type_ in ("docx", "xlsx", "pptx", "odt", "rtf", "html", "epub", "txt", "csv", "doc", "xls", "ppt"):
        traiteurs[type_] = TraiteurOffice(type_)
    return traiteurs
