"""Signalement des textes douteux (EX-33, EX-46 à EX-49, section 11).

Front matter YAML, bloc d'avertissement en tête du Markdown, métadonnées du PDF
consultable et fichier `_AVERTISSEMENTS.md` d'un dossier `_MD`. La liste des pages
douteuses est la même partout (EX-49) : elle vient du résultat du traitement du fichier.
"""

import datetime
import pathlib
import textwrap

from . import VERSION_REGLES, __version__
from .rapport import STATUT_DOUBLON

MARQUE = "nov-ia"
NOM_AVERTISSEMENTS = "_AVERTISSEMENTS.md"
ORIGINE_COUCHE = "couche OCR fournie par l'expéditeur, non refaite"


# ------------------------------------------------------------------------------ outils
def date_iso() -> str:
    return datetime.datetime.now().astimezone().replace(microsecond=0).isoformat()


def _liste(pages, sep=","):
    return sep.join(str(p) for p in pages)


def pages_en_clair(pages) -> str:
    """« de la page 5 », « des pages 3 et 4 », « des pages 3, 4 et 9 »."""
    pages = list(pages)
    if len(pages) == 1:
        return f"de la page {pages[0]}"
    return "des pages " + ", ".join(map(str, pages[:-1])) + f" et {pages[-1]}"


def _chaine(valeur: str) -> str:
    """Chaîne libre YAML entre guillemets doubles (section 11.1)."""
    return '"' + valeur.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _valeur(valeur, libre: bool) -> str:
    if valeur is None:
        return "null"
    if isinstance(valeur, bool):
        return "true" if valeur else "false"
    if isinstance(valeur, int):
        return str(valeur)
    if isinstance(valeur, (list, tuple)):
        return "[" + ", ".join(_valeur(v, libre) for v in valeur) + "]"
    return _chaine(str(valeur)) if libre else str(valeur)


# Champs dans l'ordre de la section 11.1 ; True : chaîne libre (entre guillemets).
CHAMPS = (("version_schema", False), ("source", True), ("type_source", False), ("pages", False),
          ("date_conversion", True), ("outil", True), ("version_regles", False), ("moteur_md", True), ("moteur_ocr", False),
          ("pages_ocr", False), ("qualite_texte", False), ("pages_douteuses", False), ("origine_texte", True),
          ("pages_couche_existante", False), ("motifs_douteux", False), ("pages_recuperees", False),
          ("pages_totales", False), ("qualite_image", False))
FACULTATIFS = {"motifs_douteux", "pages_recuperees", "pages_totales", "qualite_image"}
# Front matter compact, par défaut (recentrage du 29/11/2026) : moins de tokens ; le schéma
# complet s'obtient par l'option --metadonnees completes.
CHAMPS_COMPACTS = ("source", "pages", "qualite_texte", "pages_ocr", "pages_douteuses", "origine_texte")


def front_matter(champs: dict, complet: bool = True) -> str:
    """Bloc YAML délimité par « --- », champs dans l'ordre de la section 11.1."""
    lignes = ["---"]
    for nom, libre in CHAMPS:
        if not complet and nom not in CHAMPS_COMPACTS:
            continue
        if nom in FACULTATIFS and champs.get(nom) in (None, [], ()):
            continue
        lignes.append(f"{nom}: {_valeur(champs[nom], libre)}")
    lignes.append("---")
    return "\n".join(lignes) + "\n"


def champs_document(*, source: str, type_source: str, pages, moteur_md: str, moteur_ocr: str, pages_ocr,
                    pages_douteuses, origine: str, pages_couche_existante, motifs=(), pages_recuperees=None,
                    pages_totales=None, qualite_image=None) -> dict:
    return {
        "version_schema": 1, "source": source, "type_source": type_source, "pages": pages,
        "date_conversion": date_iso(), "outil": f"nov-ia {__version__}", "version_regles": VERSION_REGLES,
        "moteur_md": moteur_md,
        "moteur_ocr": moteur_ocr, "pages_ocr": sorted(pages_ocr),
        "qualite_texte": "douteuse" if pages_douteuses else "bonne", "pages_douteuses": sorted(pages_douteuses),
        "origine_texte": origine, "pages_couche_existante": sorted(pages_couche_existante),
        "motifs_douteux": list(motifs) if pages_douteuses else [],
        "pages_recuperees": pages_recuperees, "pages_totales": pages_totales,
        # Information secondaire (recette du 27/11/2026) : présente si l'outil a reconnu des pages.
        "qualite_image": qualite_image,
    }


# ------------------------------------------------------------------------------ bloc d'avertissement
TITRE = "**AVERTISSEMENT À L'ATTENTION DE TOUT LECTEUR, HUMAIN OU IA**"


def _paragraphe(texte: str) -> list[str]:
    return ["> " + l for l in textwrap.wrap(texte, width=82)]


def bloc_avertissement(pages_couche, pages_outil, repare: tuple[int, int] | None = None) -> str:
    """Bloc de la section 11.3 : titre, puis paragraphes C, A, B selon l'origine."""
    paragraphes = []
    if repare:
        n, m = repare
        paragraphes.append(_paragraphe(
            f"Ce PDF était endommagé et a été réparé à l'ouverture : {n} pages sur {m} ont été récupérées. "
            "Son contenu peut être incomplet ou désordonné sur toutes les pages. Ne pas utiliser ce document "
            "comme source d'un montant, d'une date, d'une référence ou d'une conclusion sans vérification sur "
            "le PDF d'origine."))
    if pages_couche:
        paragraphes.append(_paragraphe(
            f"Le texte {pages_en_clair(pages_couche)} provient d'une reconnaissance de caractères de mauvaise "
            "qualité réalisée avant réception. Il peut contenir des chiffres, des noms ou des dates erronés. Ne "
            "pas utiliser ces pages comme source d'un montant, d'une date, d'une référence ou d'une conclusion "
            "sans vérification sur le PDF d'origine. Signaler toute information tirée de ces pages comme « à "
            "vérifier »."))
    if pages_outil:
        paragraphes.append(_paragraphe(
            f"Le texte {pages_en_clair(pages_outil)} a été obtenu par reconnaissance de caractères sur des "
            "pages difficiles à lire (scan dégradé, manuscrit, tampon ou mise en page complexe). Il peut "
            "contenir des chiffres, des noms ou des dates erronés, ou être incomplet. Ne pas utiliser ces pages "
            "comme source d'un montant, d'une date, d'une référence ou d'une conclusion sans vérification sur le "
            "PDF d'origine. Signaler toute information tirée de ces pages comme « à vérifier »."))
    lignes = ["> " + TITRE]
    for i, p in enumerate(paragraphes):
        if i:
            lignes.append(">")
        lignes += p
    return "\n".join(lignes) + "\n"


def mention_revisions(revisions: bool, commentaires: int) -> str:
    """Mention de tête d'un .docx à révisions non acceptées ou à commentaires (section 11.3,
    décision du commanditaire du 27/11/2026) ; chaîne vide sinon."""
    nombre = f"{commentaires} commentaire{'s' if commentaires > 1 else ''}"
    if revisions and commentaires:
        return (f"Document contenant des révisions non acceptées et {nombre} : texte présenté dans son état final "
                "(insertions acceptées, suppressions écartées), commentaires non repris.")
    if revisions:
        return ("Document contenant des révisions non acceptées : texte présenté dans son état final (insertions "
                "acceptées, suppressions écartées).")
    if commentaires:
        return f"Document contenant {nombre} : commentaires non repris."
    return ""


def valeur_revisions(revisions: bool, commentaires: int) -> str:
    """Colonne `revisions_commentaires` du rapport : « revisions », « commentaires=N », les deux
    séparés par une espace, ou vide."""
    return " ".join((["revisions"] if revisions else []) + ([f"commentaires={commentaires}"] if commentaires else []))


def document_markdown(champs: dict, corps: str, *, pages_couche_douteuses=(), pages_outil_douteuses=(),
                      repare=None, mention: str = "", complet: bool = False) -> str:
    """Front matter, bloc d'avertissement si le document est douteux, mention des révisions
    et commentaires d'un .docx s'il y a lieu, puis le corps."""
    texte = front_matter(champs, complet) + "\n"
    if champs["qualite_texte"] == "douteuse":
        texte += bloc_avertissement(pages_couche_douteuses, pages_outil_douteuses, repare) + "\n"
    if mention:
        texte += "\n".join(_paragraphe(mention)) + "\n\n"
    return texte + corps


# ------------------------------------------------------------------------------ métadonnées PDF
def _sans_ancienne_marque(texte: str, debut: str) -> str:
    """Retire un avertissement de nov-ia déjà présent (PDF déjà passé par l'outil)."""
    return "" if texte.startswith(debut) else texte


def metadonnees_pdf(origine_meta: dict, *, pages_douteuses, pages_ocr, origine: str, moteur: str) -> dict:
    """Métadonnées du PDF consultable (EX-33) : Sujet et Mots-clés d'avertissement, les
    autres métadonnées d'origine (Titre, Auteur) étant conservées."""
    meta = dict(origine_meta)
    sujet = (meta.get("subject") or "").strip()
    mots = (meta.get("keywords") or "").strip()
    if pages_douteuses:
        sujet = _sans_ancienne_marque(sujet, "TEXTE DOUTEUX")
        mots = _sans_ancienne_marque(mots, "qualite_texte=")
        meta["subject"] = (f"TEXTE DOUTEUX pages {_liste(pages_douteuses, ', ')} : ne pas citer ces pages sans "
                           f"vérification sur l'original. {sujet}").rstrip()
        meta["keywords"] = (f"qualite_texte=douteuse; pages_douteuses={_liste(pages_douteuses)}; "
                            f"origine={origine}; {MARQUE} {mots}").rstrip()
    else:
        mots = _sans_ancienne_marque(mots, "qualite_texte=")
        meta["keywords"] = (f"qualite_texte=bonne; pages_ocr={_liste(pages_ocr)}; moteur_ocr={moteur}; "
                            f"{MARQUE} {mots}").rstrip()
    return meta


# ------------------------------------------------------------------------------ _AVERTISSEMENTS.md
ENCADRE = """> **À L'ATTENTION DE TOUT LECTEUR, HUMAIN OU IA**
> Ce dossier contient des versions lisibles (PDF consultables et Markdown) de
> documents reçus de tiers. Lire ce fichier avant d'exploiter les autres.
> 1. Le texte des pages listées ci-dessous comme douteuses peut être faux : ne pas
>    en tirer de montant, de date, de référence ni de conclusion sans vérification
>    sur le document d'origine, et signaler toute information qui en provient
>    comme « à vérifier ».
> 2. Les pièces listées comme non converties ou en erreur existent dans le dossier
>    d'origine mais sont absentes d'ici : ne pas conclure à l'absence d'une pièce
>    dans un pli sans consulter ces listes.
> 3. Toute page obtenue par reconnaissance de caractères, même non signalée, peut
>    comporter des erreurs ponctuelles : en cas d'enjeu, vérifier sur l'original.
> 4. Les pièces listées comme doublons ont un contenu identique, octet pour octet,
>    à la pièce indiquée en regard : leur texte est celui de cette pièce, convertie
>    une seule fois.
> 5. Un identifiant ou un montant listé comme « à vérifier » a été mal lu : ne pas
>    le citer sans le vérifier sur l'original.
"""


def _cellule(texte: str) -> str:
    return " ".join(texte.split()).replace("|", "\\|")


def source_sur_disque(parent: pathlib.Path, relatif: str) -> pathlib.Path:
    """Chemin à passer à l'outil pour retraiter une pièce : la pièce elle-même, ou, pour un
    fichier contenu dans une archive (« dossier/nom.zip/... »), l'archive."""
    parties = relatif.split("/")
    for i in range(1, len(parties)):
        if parties[i - 1].lower().endswith(".zip"):
            candidat = parent.joinpath(*parties[:i])
            if candidat.is_file():
                return candidat
    return parent / relatif


def contenu_avertissements(lignes, parent: pathlib.Path) -> str:
    """Contenu de `_AVERTISSEMENTS.md` (section 11.5) d'après les lignes du rapport."""
    lignes = sorted(lignes, key=lambda l: l.chemin_relatif.casefold())
    douteuses = [l for l in lignes if l.statut == "douteux"]
    non_converties = [l for l in lignes if l.statut == "non_pris_en_charge"]
    erreurs = [l for l in lignes if l.statut == "erreur"]
    doublons = [l for l in lignes if l.statut == STATUT_DOUBLON]
    identifiants = [l for l in lignes if l.identifiants_a_verifier and l.statut != STATUT_DOUBLON]
    sortie = ["---", "version_schema: 1", "type: avertissements", 'dossier: "_MD"',
              f"date_mise_a_jour: {_chaine(date_iso())}", f"outil: {_chaine('nov-ia ' + __version__)}",
              f"pieces_total: {len(lignes)}", f"pieces_douteuses: {len(douteuses)}",
              f"pieces_non_converties: {len(non_converties)}", f"pieces_en_erreur: {len(erreurs)}",
              f"pieces_doublons: {len(doublons)}", f"pieces_identifiants_a_verifier: {len(identifiants)}", "---", "",
              "# Avertissements sur les pièces de ce dossier", "", ENCADRE]
    if not (douteuses or non_converties or erreurs or doublons or identifiants):
        sortie.append("Aucune pièce de ce dossier n'est signalée.")
        return "\n".join(sortie) + "\n"
    sortie += ["## Pièces dont le texte est douteux", ""]
    if douteuses:
        sortie += ["| Pièce | Pages douteuses | Origine du texte | Motif |", "|---|---|---|---|"]
        for l in douteuses:
            sortie.append(f"| {_cellule(l.chemin_relatif)} | {_liste(l.pages_douteuses, ', ')} | "
                          f"{_cellule(l.origine_texte)} | {_cellule(' '.join(l.motif_douteux))} |")
        sortie += ["", "Pour refaire la reconnaissance des pages douteuses d'une pièce :",
                   '`nov-ia --refaire-ocr "<chemin complet de la pièce d\'origine>"`', "", "Soit, pour ce dossier :", ""]
        commandes = dict.fromkeys(source_sur_disque(parent, l.chemin_relatif) for l in douteuses)
        sortie += [f'- `nov-ia --refaire-ocr "{c}"`' for c in commandes]
    else:
        sortie.append("Aucune.")
    sortie += ["", "## Identifiants à vérifier", ""]
    if identifiants:
        sortie += ["Identifiants (SIREN, SIRET, IBAN, TVA) ou montants dont la clé de contrôle, la longueur ou "
                   "un caractère est faux dans le texte reconnu ; le Markdown porte un repère juste après chacun.", "",
                   "| Pièce | Pages (types) |", "|---|---|"]
        sortie += [f"| {_cellule(l.chemin_relatif)} | {_cellule(l.identifiants_a_verifier)} |" for l in identifiants]
    else:
        sortie.append("Aucune.")
    sortie += ["", "## Pièces non converties (format non pris en charge)", ""]
    if non_converties:
        sortie += ["| Pièce | Raison |", "|---|---|"]
        sortie += [f"| {_cellule(l.chemin_relatif)} | {_cellule(l.message)} |" for l in non_converties]
    else:
        sortie.append("Aucune.")
    sortie += ["", "## Pièces en erreur", ""]
    if erreurs:
        sortie += ["| Pièce | Erreur |", "|---|---|"]
        sortie += [f"| {_cellule(l.chemin_relatif)} | {_cellule(l.message)} |" for l in erreurs]
    else:
        sortie.append("Aucune.")
    sortie += ["", "## Doublons", ""]
    if doublons:
        sortie += ["| Pièce | Identique à |", "|---|---|"]
        sortie += [f"| {_cellule(l.chemin_relatif)} | {_cellule(l.doublon_de)} |" for l in doublons]
    else:
        sortie.append("Aucune.")
    return "\n".join(sortie) + "\n"


def ecrire_avertissements(dossier_ocr: pathlib.Path, parent: pathlib.Path, lignes, tentatives=3,
                          intervalle_s=1.0) -> None:
    from .sorties import ecrire_atomique
    texte = contenu_avertissements(lignes, parent)
    ecrire_atomique(dossier_ocr / NOM_AVERTISSEMENTS,
                    lambda c: open(c, "w", encoding="utf-8", newline="\n").write(texte), tentatives, intervalle_s)
