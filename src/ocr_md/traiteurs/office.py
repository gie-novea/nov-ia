"""Traiteur des documents (EX-45) : Office (.docx, .xlsx, .pptx), et depuis le recentrage du
29/11/2026 ODT, RTF, HTML, EPUB (pandoc embarqué), TXT, CSV, et DOC, XLS, PPT par LibreOffice
(module formats). Markdown seul (pas de PDF consultable, EX-20, réglé par l'orchestrateur),
front matter avec `moteur_ocr: aucun`, `pages: null` sauf pour .pptx (nombre de diapositives).
Un .md est recopié à l'identique (TraiteurCopie)."""

import shutil

from .. import avertissements, formats, markdown_office
from ..sorties import chemin_systeme
from ..inventaire import ErreurFichier
from . import Annulation, ResultatTraitement, Traiteur

ORIGINE_NATIF = "texte natif du document"
MESSAGE_ILLISIBLE = ("fichier Office endommagé ou illisible : l'ouvrir dans son application, l'enregistrer de "
                     "nouveau, puis relancer")


def _ecrire(texte: str):
    def ecrire(chemin):
        with open(chemin, "w", encoding="utf-8", newline="\n") as f:
            f.write(texte)
    return ecrire


class TraiteurOffice(Traiteur):
    def __init__(self, type_source: str):
        self.type_source = type_source

    def traiter(self, ctx) -> ResultatTraitement:
        convertir = markdown_office.CONVERTISSEURS.get(self.type_source) or formats.convertisseur(self.type_source)
        options = {"tableaux": ctx.options.tableaux, "arret": ctx.verifier_arret}
        if self.type_source in ("xlsx", "xls", "csv"):
            options["lignes_max"] = ctx.parametres.xlsx_lignes_max
        try:
            r = convertir(ctx.element.source, **options)
        except formats.ErreurConversion as e:
            raise ErreurFichier(str(e)) from e
        except (Annulation, ErreurFichier, MemoryError):
            raise
        except Exception as e:  # paquet Office endommagé : message clair, détail au journal
            ctx.journal.erreur(ctx.element.relatif, e)
            raise ErreurFichier(MESSAGE_ILLISIBLE) from e
        revisions = avertissements.valeur_revisions(r.revisions, r.commentaires)
        if revisions:
            ctx.journal.info(f"{ctx.element.relatif} : {revisions} (texte en état final, commentaires non repris)")
        if "md" in ctx.prevues:
            champs = avertissements.champs_document(
                source=ctx.element.relatif, type_source=self.type_source, pages=r.pages, moteur_md=r.moteur_md,
                moteur_ocr="aucun", pages_ocr=(), pages_douteuses=(), origine=ORIGINE_NATIF,
                pages_couche_existante=())
            texte = avertissements.document_markdown(
                champs, r.corps, mention=avertissements.mention_revisions(r.revisions, r.commentaires),
                complet=ctx.options.metadonnees == "completes")
            ctx.ecrivain.preparer(ctx.prevues["md"], _ecrire(texte))
        return ResultatTraitement("natif", pages=r.pages, origine=ORIGINE_NATIF, revisions_commentaires=revisions)


class TraiteurCopie(Traiteur):
    """Fichier Markdown : copié à l'identique (aucun front matter ajouté, pour ne pas doubler
    celui qu'il peut déjà porter ; recentrage du 29/11/2026)."""
    type_source = "md"

    def traiter(self, ctx) -> ResultatTraitement:
        if "md" in ctx.prevues:
            source = ctx.element.source
            ctx.ecrivain.preparer(ctx.prevues["md"], lambda chemin: shutil.copyfile(chemin_systeme(source), chemin))
        return ResultatTraitement("natif", origine=ORIGINE_NATIF)
