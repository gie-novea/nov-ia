"""Essai de récupération des PDF endommagés (recette rc2 du 28/11/2026).

Un PDF du lot de recette reste en erreur alors qu'un autre outil en extrait des pages.
L'essai compare, sur des PDF synthétiques endommagés de plusieurs façons, le nombre de
pages dont le texte est retrouvé par :
- MuPDF seul (ouverture avec réparation automatique) ;
- pypdf en mode tolérant (récupération déjà livrée, recette du 27/11/2026) ;
- pikepdf (qpdf), s'il est installé : `uv run --with pikepdf python ...` ;
- reconstruction de l'arbre des pages : objets /Type /Page repérés dans le fichier réparé
  par MuPDF, rattachés à un nouvel arbre des pages (aucune dépendance nouvelle).

Usage, depuis la racine du dépôt :
    uv run --with pikepdf python essais/recuperation/essai_recuperation.py
Résultat : essais/recuperation/resultat.json.
"""

import io
import json
import logging
import pathlib
import re
import sys

import pymupdf

pymupdf.TOOLS.mupdf_display_errors(False)
logging.getLogger("pypdf").setLevel(logging.CRITICAL)
ICI = pathlib.Path(__file__).parent
PAGES = 6


def document(objstm: bool, noeuds: bool = False) -> bytes:
    doc = pymupdf.open()
    for i in range(1, PAGES + 1):
        p = doc.new_page()
        p.insert_text((72, 100), f"MOTPAGE{i:02d} Memoire technique, page {i}", fontname="helv", fontsize=12)
        for k in range(25):
            p.insert_text((72, 130 + 20 * k), f"Ligne {k} de la page {i} : contenu de controle.", fontname="helv",
                          fontsize=11)
    if noeuds:  # arbre à deux nœuds intermédiaires de trois pages chacun
        racine = int(doc.xref_get_key(doc.pdf_catalog(), "Pages")[1].split()[0])
        feuilles = [doc[i].xref for i in range(PAGES)]
        intermediaires = []
        for k, lot in enumerate((feuilles[:3], feuilles[3:])):
            x = doc.get_new_xref()
            kids = " ".join(f"{f} 0 R" for f in lot)
            doc.update_object(x, f"<</Type/Pages/Noeud{k} true/Parent {racine} 0 R/Count 3/Kids[{kids}]>>")
            for f in lot:
                doc.xref_set_key(f, "Parent", f"{x} 0 R")
            intermediaires.append(x)
        doc.xref_set_key(racine, "Kids", "[" + " ".join(f"{x} 0 R" for x in intermediaires) + "]")
    return doc.tobytes(garbage=4, deflate=True, no_new_id=True, use_objstms=1 if objstm else 0)


def objet(octets: bytes, motif: bytes) -> tuple[int, int]:
    """Début et fin de l'objet indirect dont le dictionnaire contient motif."""
    for m in re.finditer(rb"\d+ 0 obj", octets):
        fin = octets.index(b"endobj", m.end()) + 6
        if motif in octets[m.start():fin]:
            return m.start(), fin
    raise ValueError(motif)


def brouiller(octets: bytes, debut: int, fin: int) -> bytes:
    return octets[:debut] + b"%" * (fin - debut) + octets[fin:]


def cas() -> dict[str, bytes]:
    simple = document(False)
    compresse = document(True)
    a, b = objet(simple, b"/Type/Pages")
    c, d = objet(simple, b"/Type/Catalog")
    arbre = document(False, noeuds=True)
    e, f = objet(arbre, b"/Noeud0 true")
    milieu = len(simple) // 2
    return {
        "arbre_des_pages_detruit": brouiller(simple, a, b),
        "catalogue_detruit": brouiller(simple, c, d),
        "noeud_intermediaire_detruit": brouiller(arbre, e, f),
        "catalogue_et_arbre_detruits": brouiller(brouiller(simple, a, b), c, d),
        "zone_mise_a_zero_10_pourcent": simple[:milieu] + b"\0" * (len(simple) // 10) + simple[milieu + len(simple) // 10:],
        "tronque_60_pourcent": simple[: int(len(simple) * 0.6)],
        "flux_objets_table_xref_tronquee": compresse[: int(len(compresse) * 0.97)],
        "flux_objets_tronque_60_pourcent": compresse[: int(len(compresse) * 0.6)],
    }


def compter(doc) -> list[int]:
    trouvees = []
    for n, page in enumerate(doc, 1):
        try:
            texte = page.get_text()
        except Exception:
            continue
        m = re.search(r"MOTPAGE(\d\d)", texte)
        if m:
            trouvees.append(int(m.group(1)))
    return trouvees


def par_mupdf(octets):
    try:
        return compter(pymupdf.open(stream=octets, filetype="pdf"))
    except Exception as e:
        return f"échec : {type(e).__name__}"


def par_pypdf(octets):
    import pypdf
    try:
        lecteur = pypdf.PdfReader(io.BytesIO(octets), strict=False)
        ecrivain = pypdf.PdfWriter()
        for i in range(len(lecteur.pages)):
            try:
                ecrivain.add_page(lecteur.pages[i])
            except Exception:
                ecrivain.add_blank_page(595, 842)
        tampon = io.BytesIO()
        ecrivain.write(tampon)
        return compter(pymupdf.open(stream=tampon.getvalue(), filetype="pdf"))
    except Exception as e:
        return f"échec : {type(e).__name__}"


def par_pikepdf(octets):
    try:
        import pikepdf
    except ImportError:
        return "non installé"
    try:
        with pikepdf.open(io.BytesIO(octets)) as pdf:
            tampon = io.BytesIO()
            pdf.save(tampon)
        return compter(pymupdf.open(stream=tampon.getvalue(), filetype="pdf"))
    except Exception as e:
        return f"échec : {type(e).__name__}"


def par_reconstruction(octets):
    """Objets /Type /Page repérés parmi tous les objets du fichier réparé par MuPDF, dans
    l'ordre des numéros d'objet, rattachés à un nouvel arbre des pages."""
    try:
        doc = pymupdf.open(stream=octets, filetype="pdf")
    except Exception as e:
        return f"échec : {type(e).__name__}"
    pages = []
    for x in range(1, doc.xref_length()):
        try:
            if doc.xref_get_key(x, "Type") == ("name", "/Page"):
                pages.append(x)
        except Exception:
            continue
    if not pages:
        return []
    arbre = doc.get_new_xref()
    doc.update_object(arbre, f"<</Type/Pages/Count {len(pages)}/Kids[{' '.join(f'{x} 0 R' for x in pages)}]>>")
    for x in pages:
        doc.xref_set_key(x, "Parent", f"{arbre} 0 R")
        if doc.xref_get_key(x, "MediaBox")[0] == "null":
            doc.xref_set_key(x, "MediaBox", "[0 0 595 842]")
    catalogue = doc.get_new_xref()
    doc.update_object(catalogue, f"<</Type/Catalog/Pages {arbre} 0 R>>")
    doc.xref_set_key(-1, "Root", f"{catalogue} 0 R")
    erreur = None
    for nettoyage in (0, 1):  # 1 : objets non référencés (illisibles compris) laissés de côté
        try:
            return compter(pymupdf.open(stream=doc.tobytes(garbage=nettoyage), filetype="pdf"))
        except Exception as e:
            erreur = e
    return f"échec : {type(erreur).__name__}"


def main():
    import pypdf
    versions = {"python": sys.version.split()[0], "pymupdf": pymupdf.__version__, "pypdf": pypdf.__version__}
    try:
        import pikepdf
        versions["pikepdf"] = pikepdf.__version__
        versions["qpdf"] = str(pikepdf.__libqpdf_version__)
    except ImportError:
        versions["pikepdf"] = "non installé"
    resultats = {}
    for nom, octets in cas().items():
        resultats[nom] = {m.__name__.removeprefix("par_"): m(octets)
                          for m in (par_mupdf, par_pypdf, par_pikepdf, par_reconstruction)}
        print(nom, {k: (len(v) if isinstance(v, list) else v) for k, v in resultats[nom].items()})
    (ICI / "resultat.json").write_text(json.dumps({"versions": versions, "pages": PAGES, "resultats": resultats},
                                                  ensure_ascii=False, indent=1), encoding="utf-8")
    print(versions)


if __name__ == "__main__":
    main()
