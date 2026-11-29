"""Markdown des PDF, produit par PyMuPDF4LLM à partir du PDF consultable (EX-40 à EX-44).

- Conversion page par page (`page_chunks=True`), en-têtes et pieds de page conservés,
  aucune image exportée ni incorporée, adaptateur `ocr_function` de l'outil (aucune autre
  reconnaissance, aucun autre moteur : EX-08, EX-40).
- Repère `<!-- page N -->` (ou sa variante « TEXTE DOUTEUX ») avant chaque page, toutes
  pages comprises ; `*(page sans texte exploitable)*` pour une page sans texte (EX-41).
- Tableaux (EX-44) : tableau simple en Markdown ; tableau natif à cellules fusionnées ou à
  plusieurs lignes d'en-tête en HTML produit par l'outil (`colspan`, `rowspan`), car le
  rendu HTML de la bibliothèque perd les fusions (PV-13) ; sur une page reconnue par OCR,
  repère « tableau reconnu par OCR » avant chaque tableau.
"""

import collections
import contextlib
import html
import io
import re

import pymupdf

from . import correctifs, identifiants
from .calque import AdaptateurOcr

REPERE_TABLEAU_OCR = ("<!-- tableau reconnu par OCR : correspondance lignes/colonnes non garantie, "
                      "vérifier sur l'original avant de citer un montant -->")
PAGE_SANS_TEXTE = "*(page sans texte exploitable)*"
TAILLE_LOT = 50  # pages converties par appel (mémoire constante sur les gros documents)
# Part minimale des mots du calque d'une page reconnue que le Markdown de la bibliothèque doit
# restituer ; en dessous, repli de PV-05 (texte simple tiré du calque).
COUVERTURE_MIN_PAGE_OCR = 0.90


def repere_page(numero: int, douteuse: bool, image_mediocre: str | None = None, ocr: bool = False) -> str:
    """Repère de page (section 11.4). `image_mediocre` : causes abrégées d'une page reconnue
    sur une image médiocre mais non douteuse (« 150 dpi », « flou »...) : repère léger, sans
    bloc d'avertissement (décision du commanditaire du 27/11/2026 : les pages courtes, RIB,
    Kbis, attestations, n'atteignent pas 40 mots évaluables et portent les chiffres qui comptent).
    `ocr` : page dont le texte est issu d'une reconnaissance (par l'outil ou couche de
    l'expéditeur) : repère léger, même non douteuse (recette du 28/11/2026)."""
    if douteuse:
        return f"<!-- page {numero} : TEXTE DOUTEUX, ne pas citer sans vérification sur l'original -->"
    if image_mediocre:
        return (f"<!-- page {numero} : OCR sur image médiocre ({image_mediocre}) ; vérifier chiffres et "
                "références sur l'original -->")
    if ocr:
        return f"<!-- page {numero} : texte issu d'OCR ; vérifier chiffres et références sur l'original -->"
    return f"<!-- page {numero} -->"


# ------------------------------------------------------------------------------ tableaux
def _fusions(table) -> bool:
    """Le tableau comporte une cellule fusionnée (position couverte par une fusion)."""
    return any(c is None for ligne in table.rows for c in ligne.cells)


def table_html(page, table) -> str:
    """HTML d'un tableau natif détecté par find_tables, fusions comprises (PV-13)."""
    cellules = sorted({tuple(round(v, 1) for v in c) for c in table.cells if c}, key=lambda c: (c[1], c[0]))
    xs = sorted({c[0] for c in cellules} | {c[2] for c in cellules})
    ys = sorted({c[1] for c in cellules} | {c[3] for c in cellules})
    par_ligne: dict[int, list] = {}
    for c in cellules:
        par_ligne.setdefault(ys.index(c[1]), []).append(c)
    lignes_html = []
    for i in range(len(ys) - 1):
        cases = []
        for c in par_ligne.get(i, []):
            j = xs.index(c[0])
            colspan, rowspan = xs.index(c[2]) - j, ys.index(c[3]) - i
            texte = " ".join(page.get_textbox(pymupdf.Rect(c)).split())
            attributs = (f' colspan="{colspan}"' if colspan > 1 else "") + (f' rowspan="{rowspan}"' if rowspan > 1 else "")
            cases.append(f"<td{attributs}>{html.escape(texte, quote=False)}</td>")
        lignes_html.append("<tr>" + "".join(cases) + "</tr>")
    return "<table>" + "".join(lignes_html) + "</table>"


def _blocs_tableaux(lignes: list[str]) -> list[tuple[int, int]]:
    """Plages [début, fin) des tableaux du Markdown d'une page (lignes « | » ou <table>)."""
    blocs, i = [], 0
    while i < len(lignes):
        if lignes[i].startswith("|"):
            debut = i
            while i < len(lignes) and lignes[i].startswith("|"):
                i += 1
            blocs.append((debut, i))
        elif "<table" in lignes[i]:
            blocs.append((i, i + 1))
            i += 1
        else:
            i += 1
    return blocs


def _remplacer_tableaux(texte: str, rendus: list[str]) -> str:
    lignes = texte.split("\n")
    for (debut, fin), rendu in reversed(list(zip(_blocs_tableaux(lignes), rendus))):
        lignes[debut:fin] = [rendu]
    return "\n".join(lignes)


def _marquer_tableaux_ocr(texte: str) -> str:
    lignes = texte.split("\n")
    for debut, _fin in reversed(_blocs_tableaux(lignes)):
        lignes[debut:debut] = [REPERE_TABLEAU_OCR, ""]
    return "\n".join(lignes)


# ------------------------------------------------------------------------------ conversion
PREFIXE_CHAMP_SANS_NOM = "nov_ia_champ_sans_nom_"


def champs_sans_nom_nommes(chemin_pdf: str, pages: list[int]):
    """Copie en mémoire du PDF dont les champs de formulaire sans nom (/T absent) des pages
    tournées reçoivent un nom provisoire ; None s'il n'y a rien à corriger.

    La bibliothèque remet chaque page tournée à l'endroit (`remove_rotation`), ce qui réécrit
    chaque champ de la page et le valide : un champ sans nom lève alors « field name missing »
    et le fichier entier tombait en erreur (recette rc2 du 28/11/2026). Le nom provisoire ne
    sert qu'à la conversion : le PDF consultable n'est pas modifié."""
    doc = pymupdf.open(chemin_pdf)
    nommes = 0
    try:
        # Pas de filtre sur `is_form_pdf` : un champ peut figurer sur la page sans dictionnaire
        # AcroForm dans le catalogue (cas de la recette rc3 du 29/11/2026).
        for index in pages:
            page = doc[index]
            if not page.rotation:
                continue
            for champ in page.widgets():
                if not champ.field_name:
                    doc.xref_set_key(champ.xref, "T", pymupdf.get_pdf_str(f"{PREFIXE_CHAMP_SANS_NOM}{champ.xref}"))
                    nommes += 1
    except Exception:
        nommes = 0  # lecture des champs impossible : conversion du fichier tel quel
    if not nommes:
        doc.close()
        return None
    return doc


def _to_markdown(chemin_pdf: str, pages: list[int], adaptateur, **options) -> list[str]:
    import pymupdf4llm
    correctifs.appliquer()  # idempotent ; normalement déjà fait au lancement du lot
    silence = io.StringIO()
    copie = champs_sans_nom_nommes(chemin_pdf, pages)
    try:
        with contextlib.redirect_stdout(silence), contextlib.redirect_stderr(silence):
            morceaux = pymupdf4llm.to_markdown(
                copie if copie is not None else chemin_pdf, pages=pages, page_chunks=True,
                ocr_function=adaptateur, ocr_language="fra", header=True, footer=True, write_images=False,
                embed_images=False, show_progress=False, **options)
    finally:
        if copie is not None:
            copie.close()
    return [m["text"] for m in morceaux]


def _jetons(texte: str) -> list[str]:
    """Mots d'un texte, hors balisage, en minuscules, ponctuation de bord retirée."""
    texte = re.sub(r"<!--.*?-->", " ", texte, flags=re.S)
    texte = re.sub(r"<[^>]+>", " ", texte)
    texte = re.sub(r"[|*#`_]+", " ", texte)
    return [t for t in (m.strip(".,;:!?()«»\"'[]").lower() for m in texte.split()) if t and re.search(r"\w", t)]


def _decouper(jeton: str, vocabulaire, parties: int = 4) -> list[str] | None:
    """Jeton découpé en mots du vocabulaire (au plus `parties`), ou None."""
    if jeton in vocabulaire:
        return [jeton]
    if parties == 1:
        return None
    for i in range(len(jeton) - 1, 0, -1):
        if jeton[:i] in vocabulaire:
            reste = _decouper(jeton[i:], vocabulaire, parties - 1)
            if reste:
                return [jeton[:i]] + reste
    return None


def anomalies_markdown(markdown: str, calque: str) -> tuple[dict[str, int], list[str]]:
    """Mots que le Markdown d'une page reconnue répète plus souvent que le calque, et mots
    collés (plusieurs mots du calque réunis : « prénomsprénoms », « siègedu ») ; vérité
    terrain n° 2 du 28/11/2026. Le calque est la référence : un mot collé par le moteur
    lui-même s'y trouve tel quel et n'est pas compté."""
    reference = collections.Counter(_jetons(calque))
    colles, mots = [], []
    for jeton in _jetons(markdown):
        parties = _decouper(jeton, reference)
        if parties and len(parties) > 1:
            colles.append(jeton)
        mots += parties or [jeton]
    compte = collections.Counter(mots)
    repetes = {m: n - reference[m] for m, n in compte.items() if reference[m] and n > reference[m]}
    return repetes, colles


def _mots(texte: str) -> set[str]:
    texte = re.sub(r"<[^>]+>", " ", texte)
    texte = re.sub(r"[|*#`_]+", " ", texte)
    return {m.strip(".,;:!?()«»\"'").lower() for m in texte.split()} - {""}


# Ordre de lecture des lignes selon le sens du texte (vecteur « dir » de PyMuPDF, repère
# affiché, y vers le bas) : texte montant, la ligne suivante est à droite ; texte descendant,
# à gauche ; texte renversé, au-dessus.
_ORDRE_PAR_SENS = {
    (0, -1): lambda b: (b[0], -b[3]),
    (0, 1): lambda b: (-b[2], b[1]),
    (-1, 0): lambda b: (-b[3], -b[2]),
}


def _sens(direction) -> tuple[int, int]:
    """Sens du texte dans le repère affiché (vecteur « dir » de PyMuPDF, y vers le bas)."""
    return (round(direction[0]), round(direction[1]))


def texte_simple(page) -> str:
    """Repli de PV-05 : texte de la page, bloc par bloc, dans l'ordre de lecture. Une page
    dont le texte est majoritairement couché ou renversé (page reconnue après rotation,
    recette du 28/11/2026) est lue ligne par ligne dans le sens de ce texte."""
    lignes = [(_sens(l["dir"]), l["bbox"], "".join(s["text"] for s in l["spans"]))
              for b in page.get_text("dict")["blocks"] if b.get("type") == 0 for l in b["lines"]]
    sens = [s for s, _, t in lignes if t.strip()]
    dominant = max(set(sens), key=sens.count) if sens else (1, 0)
    if dominant not in _ORDRE_PAR_SENS:
        blocs = page.get_text("blocks", sort=True)
        return "\n\n".join(" ".join(b[4].split()) for b in blocs if b[6] == 0 and b[4].strip())
    cle = _ORDRE_PAR_SENS[dominant]
    retenues = sorted(((b, t) for s, b, t in lignes if s == dominant and t.strip()), key=lambda x: cle(x[0]))
    # Mots d'une même ligne : boîtes alignées sur l'axe perpendiculaire au texte.
    rangs: list[list] = []
    for boite, texte in retenues:
        axe = (boite[0] + boite[2]) / 2 if dominant[0] == 0 else (boite[1] + boite[3]) / 2
        epaisseur = (boite[2] - boite[0]) if dominant[0] == 0 else (boite[3] - boite[1])
        if rangs and abs(rangs[-1][0] - axe) <= epaisseur / 2:
            rangs[-1][1].append((boite, texte))
        else:
            rangs.append([axe, [(boite, texte)]])
    long_axe = {(0, -1): lambda b: -b[3], (0, 1): lambda b: b[1], (-1, 0): lambda b: -b[2]}[dominant]
    return "\n".join(" ".join(" ".join(t.split()) for _, t in sorted(r[1], key=lambda x: long_axe(x[0])))
                     for r in rangs)


def convertir(chemin_pdf: str, *, tableaux: str = "auto", pages_ocr=(), pages_douteuses=(), images_mediocres=None,
              adaptateur: AdaptateurOcr | None = None, arret=None, pages_repli: list | None = None) -> str:
    """Corps du Markdown (repères de page compris, sans front matter).

    pages_ocr : pages dont le texte vient d'une reconnaissance (outil ou expéditeur).
    pages_repli : si fournie, reçoit les pages converties par le repli de PV-05. La
    bibliothèque écarte le texte d'une page scannée qui porte aussi du texte visible (mention
    de dépôt) : l'image pleine page est prise pour une illustration qui absorbe le calque."""
    adaptateur = adaptateur or AdaptateurOcr()
    pages_ocr, pages_douteuses = set(pages_ocr), set(pages_douteuses)
    doc = pymupdf.open(chemin_pdf)
    nombre = doc.page_count
    sortie = []
    for debut in range(0, nombre, TAILLE_LOT):
        if arret is not None:
            arret()
        lot = list(range(debut, min(debut + TAILLE_LOT, nombre)))
        textes = _to_markdown(chemin_pdf, lot, adaptateur)
        for index, texte in zip(lot, textes):
            numero = index + 1
            texte = texte.strip()
            if numero in pages_ocr:
                # Repli si la bibliothèque perd du texte du calque, ou si elle en fabrique des
                # fragments (cellules fusionnées d'un tableau OCR coupées : « 40 0 » | « 00 »).
                calque = doc[index].get_text()
                calque_mots, md_mots = _mots(calque), _mots(texte)
                communs = len(md_mots & calque_mots)
                repetes, colles = anomalies_markdown(texte, calque)
                # Repli aussi si la bibliothèque répète ou colle des mots absents du calque
                # (intitulés et valeurs dupliqués, vérité terrain n° 2 du 28/11/2026).
                if calque_mots and (communs / len(calque_mots) < COUVERTURE_MIN_PAGE_OCR
                                    or communs / max(1, len(md_mots)) < COUVERTURE_MIN_PAGE_OCR
                                    or repetes or colles):
                    avait_tableau = bool(_blocs_tableaux(texte.split("\n")))
                    texte = texte_simple(doc[index])
                    if avait_tableau:  # le tableau est restitué en texte : l'avertissement reste dû
                        texte = REPERE_TABLEAU_OCR + "\n\n" + texte
                    if pages_repli is not None:
                        pages_repli.append(numero)
                else:
                    texte = _marquer_tableaux_ocr(texte)
            elif not texte and _mots(doc[index].get_text()):
                # Page native dont la bibliothèque ne rend rien alors qu'elle porte du texte
                # (texte couché d'une page tournée, recette rc2 du 28/11/2026) : repli de PV-05.
                texte = texte_simple(doc[index])
                if pages_repli is not None:
                    pages_repli.append(numero)
            elif tableaux != "md" and _blocs_tableaux(texte.split("\n")):
                texte = _rendre_tableaux_natifs(doc[index], texte, tableaux, chemin_pdf, index, adaptateur)
            if numero in pages_ocr:  # EX-36 : repère après chaque identifiant ou montant invalide
                texte = identifiants.annoter(texte)
            sortie.append(repere_page(numero, numero in pages_douteuses, (images_mediocres or {}).get(numero),
                                      ocr=numero in pages_ocr))
            sortie.append(texte if texte else PAGE_SANS_TEXTE)
        pymupdf.TOOLS.store_shrink(100)
    doc.close()
    return "\n\n".join(sortie) + "\n"


def tableaux_natifs(page) -> list:
    """Tableaux d'une page native par la détection classique de PyMuPDF (filets et alignements),
    sans le modèle de mise en page : la bibliothèque vient de l'appliquer à la page pour le
    Markdown, et `find_tables` le relançait (une seconde analyse par page à tableau, environ
    40 % du temps d'un document riche en tableaux ; recette du 27/11/2026). Sur le jeu de
    test, mêmes tableaux, mêmes dimensions et mêmes fusions, vingt fois plus vite. Le
    traitement est séquentiel (un fichier à la fois) : le retrait temporaire est sans risque."""
    modele = getattr(pymupdf, "_get_layout", None)
    pymupdf._get_layout = None
    try:
        return page.find_tables().tables
    finally:
        pymupdf._get_layout = modele


def _rendre_tableaux_natifs(page, texte, tableaux, chemin_pdf, index, adaptateur) -> str:
    """Règle de EX-44 pour une page native : HTML de l'outil pour toute la page dès qu'un
    tableau est complexe (ou si --tableaux html), Markdown sinon."""
    trouves = tableaux_natifs(page)
    complexe = any(_fusions(t) for t in trouves)
    if tableaux == "auto" and not complexe:
        return texte
    blocs = _blocs_tableaux(texte.split("\n"))
    if len(trouves) == len(blocs) and trouves:
        ordonnes = sorted(trouves, key=lambda t: (t.bbox[1], t.bbox[0]))
        return _remplacer_tableaux(texte, [table_html(page, t) for t in ordonnes])
    # Repli de EX-44 : correspondance impossible entre tableaux détectés et rendus ; rendu
    # HTML de la bibliothèque pour toute la page.
    return _to_markdown(chemin_pdf, [index], adaptateur, table_output="html")[0].strip()
