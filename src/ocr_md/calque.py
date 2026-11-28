"""Calque texte invisible (EX-30) et adaptateur conforme à `ocr_function` (section 3.1).

Le texte reconnu est écrit en mode de rendu 3 (invisible) avec la police Noto Sans
embarquée, mot par mot quand le moteur fournit des mots (Windows), ligne par ligne sinon
(Apple Vision), positionné et étiré d'après la boîte englobante (PV-06). Les coordonnées
du moteur sont des pixels de l'image de la page telle qu'affichée (rotation appliquée) ;
elles sont converties vers le repère non pivoté de la page. Une page dont le texte a été
reconnu après rotation de l'image (recette du 28/11/2026) garde son orientation : le calque
est écrit dans le sens du texte, dans le repère de la page d'origine.
"""

import dataclasses
import functools
import importlib.resources

import pymupdf

from .ocr.base import Ligne, ResultatOcr

NOM_POLICE = "ocrmd-noto"
# Hauteur d'une boîte du moteur rapportée à la taille de police (PV-04 : 1,03 en moyenne
# sous Windows ; les boîtes de ligne de Vision sont du même ordre).
RAPPORT_HAUTEUR_TAILLE = 1.0
RELEVEMENT_LIGNE_DE_BASE = 0.2  # part de la hauteur de boîte sous la ligne de base


@functools.lru_cache(maxsize=1)
def police() -> pymupdf.Font:
    octets = (importlib.resources.files("ocr_md") / "donnees" / "polices" / "NotoSans-Regular.ttf").read_bytes()
    return pymupdf.Font(fontbuffer=octets)


def elements_a_ecrire(resultat):
    """[(texte, boîte en pixels, espace_finale)] : mots si le moteur les fournit, lignes
    sinon. Chaque mot non final d'une ligne est suivi d'une espace réelle : sans elle,
    l'extraction des cellules de tableau colle les mots (« MmeDurand »)."""
    if resultat.niveau_mots:
        return [(m.texte, m.boite, i < len(l.mots) - 1) for l in resultat.lignes for i, m in enumerate(l.mots)]
    return [(l.texte, l.boite, False) for l in resultat.lignes]


# ------------------------------------------------------------------------------ orientation
def redresser(resultat: ResultatOcr, rotation: int, largeur: int, hauteur: int) -> ResultatOcr:
    """Résultat obtenu sur l'image tournée de `rotation` degrés dans le sens antihoraire
    (Image.rotate de Pillow, avec agrandissement), ramené dans l'image d'origine
    (`largeur` x `hauteur` pixels) : boîtes converties, `rotation_texte` renseignée."""
    W, H = largeur, hauteur

    def point(u, v):
        if rotation == 90:
            return W - v, u
        if rotation == 180:
            return W - u, H - v
        if rotation == 270:
            return v, H - u
        return u, v

    def boite(b):
        (x0, y0), (x1, y1) = point(b[0], b[1]), point(b[2], b[3])
        return (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))

    lignes = tuple(Ligne(tuple(dataclasses.replace(m, boite=boite(m.boite)) for m in l.mots), l.confiance)
                   for l in resultat.lignes)
    return dataclasses.replace(resultat, lignes=lignes, largeur=W, hauteur=H, rotation_texte=rotation)


# ------------------------------------------------------------------------------ texte natif
def _surface(r) -> float:
    return max(0.0, r[2] - r[0]) * max(0.0, r[3] - r[1])


def ecarter_recouvrements(page, resultat: ResultatOcr, seuil: float) -> tuple[ResultatOcr, int]:
    """Écarte les mots reconnus dont la boîte est couverte, pour une part au moins égale à
    `seuil`, par un mot du texte déjà présent sur la page (texte natif d'une page mixte,
    mention ajoutée) : sans cela, ce texte figurerait deux fois dans le PDF consultable et
    le Markdown (recette du 28/11/2026). Renvoie le résultat et le nombre de mots écartés."""
    if seuil <= 0 or not resultat.lignes:
        return resultat, 0
    sx, sy = resultat.largeur / page.rect.width, resultat.hauteur / page.rect.height
    natifs = []
    for x0, y0, x1, y1, *_ in page.get_text("words"):
        r = pymupdf.Rect(x0, y0, x1, y1) * page.rotation_matrix  # repère affiché
        natifs.append((r.x0 * sx, r.y0 * sy, r.x1 * sx, r.y1 * sy))
    if not natifs:
        return resultat, 0
    ecartes = 0
    lignes = []
    for ligne in resultat.lignes:
        gardes = []
        for mot in ligne.mots:
            b = mot.boite
            aire = _surface(b)
            couverte = sum(_surface((max(b[0], n[0]), max(b[1], n[1]), min(b[2], n[2]), min(b[3], n[3])))
                           for n in natifs)
            if aire > 0 and couverte / aire >= seuil:
                ecartes += 1
            else:
                gardes.append(mot)
        if gardes:
            lignes.append(Ligne(tuple(gardes), ligne.confiance))
    if not ecartes:
        return resultat, 0
    return dataclasses.replace(resultat, lignes=tuple(lignes)), ecartes


# ------------------------------------------------------------------------------ calque
def _base_et_tailles(r, rotation: int):
    """(point de base, hauteur du texte, longueur du texte) d'une boîte affichée en points,
    selon le sens du texte : la ligne de base est relevée d'une part de la hauteur."""
    if rotation == 90:
        h = r.width
        return pymupdf.Point(r.x0 + RELEVEMENT_LIGNE_DE_BASE * h, r.y0), h, r.height
    if rotation == 180:
        h = r.height
        return pymupdf.Point(r.x1, r.y0 + RELEVEMENT_LIGNE_DE_BASE * h), h, r.width
    if rotation == 270:
        h = r.width
        return pymupdf.Point(r.x1 - RELEVEMENT_LIGNE_DE_BASE * h, r.y1), h, r.height
    h = r.height
    return pymupdf.Point(r.x0, r.y1 - RELEVEMENT_LIGNE_DE_BASE * h), h, r.width


def ecrire_calque(page, resultat) -> int:
    """Écrit le calque invisible du résultat d'OCR sur la page ; renvoie le nombre
    d'éléments écrits. L'image de la page n'est pas modifiée."""
    elements = [(t, b, e) for t, b, e in elements_a_ecrire(resultat) if t.strip()]
    if not elements:
        return 0
    f = police()
    page.insert_font(fontname=NOM_POLICE, fontbuffer=f.buffer)
    echelle = pymupdf.Matrix(page.rect.width / resultat.largeur, page.rect.height / resultat.hauteur)
    derotation = page.derotation_matrix
    rotation = page.rotation
    sens = getattr(resultat, "rotation_texte", 0) or 0
    # Une seule forme par page : tout le calque tient dans un flux de contenu unique, au lieu
    # d'un flux par mot (mémoire et poids du fichier, EX-59).
    forme = page.new_shape()
    for texte, boite, espace in elements:
        r = pymupdf.Rect(boite) * echelle  # repère affiché, en points
        if r.is_empty or r.height <= 0:
            continue
        base, hauteur, largeur = _base_et_tailles(r, sens)
        taille = max(hauteur / RAPPORT_HAUTEUR_TAILLE, 1.0)
        longueur = f.text_length(texte, fontsize=taille)
        etirement = largeur / longueur if longueur else 1.0
        base = base * derotation
        # L'étirement est calculé sur le mot seul : l'espace qui suit déborde de la boîte,
        # vers le mot suivant, sans décaler le mot lui-même. Le sens du texte (page reconnue
        # après rotation) s'ajoute à la rotation de la page.
        forme.insert_text(base, texte + (" " if espace else ""), fontname=NOM_POLICE, fontsize=taille, render_mode=3,
                          morph=(base, pymupdf.Matrix(etirement, 1) * pymupdf.Matrix(-sens) * pymupdf.Matrix(rotation)))
    forme.commit()
    # Le flux du calque (environ 300 octets par mot) est compressé tout de suite : il reste
    # sinon en clair en mémoire jusqu'à l'enregistrement du document (EX-59).
    xref = page.get_contents()[-1]
    page.parent.update_stream(xref, page.parent.xref_stream(xref), compress=True)
    return len(elements)


class AdaptateurOcr:
    """Fonction conforme au contrat `ocr_function` de PyMuPDF4LLM (PV-05) :
    exec_ocr(page, dpi=..., pixmap=None, language=..., keep_ocr_text=False).

    L'OCR a déjà été fait une fois par l'outil et inscrit dans le PDF consultable : la
    bibliothèque n'appelle cette fonction que pour une page sans texte (page vide ou page
    où le moteur n'a rien reconnu). L'adaptateur ne refait alors aucune reconnaissance,
    pour que le Markdown ne contienne que le texte du PDF consultable (EX-40), et garantit
    qu'aucun autre moteur (Tesseract, RapidOCR) n'est appelé (EX-08). Il compte ses appels."""

    def __init__(self):
        self.appels: list[int] = []

    def __call__(self, page, dpi=300, pixmap=None, language="fra", keep_ocr_text=False, **_kw):
        self.appels.append(page.number + 1)
