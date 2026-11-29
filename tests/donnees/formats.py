"""Fabrication de documents synthétiques dans les formats convertis par pandoc (ODT, RTF,
HTML, EPUB), écrits à la main (sans pandoc ni bibliothèque bureautique) pour que les tests
ne soient pas circulaires. Recentrage du 29/11/2026."""

import io
import zipfile
from xml.sax.saxutils import escape

PARAGRAPHES = [
    "Rapport annuel : synthèse des activités de l’exercice.",
    "Le présent document décrit les résultats, les contrats signés et les factures émises.",
    "Les montants sont exprimés en euros hors taxes ; la TVA applicable figure en annexe.",
]
TABLEAU = [["Poste", "Montant"], ["Études", "12 450,00 €"], ["Travaux", "98 000,00 €"]]


def odt(mot: str) -> bytes:
    """Document OpenDocument Texte : titre, paragraphes, tableau, mot unique."""
    paras = "".join(f"<text:p>{escape(p)}</text:p>" for p in PARAGRAPHES + [mot])
    lignes = "".join("<table:table-row>" + "".join(
        f"<table:table-cell office:value-type=\"string\"><text:p>{escape(c)}</text:p></table:table-cell>"
        for c in ligne) + "</table:table-row>" for ligne in TABLEAU)
    contenu = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
        'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" '
        'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" office:version="1.2">'
        '<office:body><office:text>'
        '<text:h text:outline-level="1">Rapport d’activité</text:h>'
        f'{paras}<table:table table:name="Budget"><table:table-column table:number-columns-repeated="2"/>'
        f'{lignes}</table:table></office:text></office:body></office:document-content>')
    manifeste = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.2">'
        '<manifest:file-entry manifest:full-path="/" manifest:media-type="application/vnd.oasis.opendocument.text"/>'
        '<manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/>'
        '<manifest:file-entry manifest:full-path="styles.xml" manifest:media-type="text/xml"/>'
        '</manifest:manifest>')
    tampon = io.BytesIO()
    with zipfile.ZipFile(tampon, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/vnd.oasis.opendocument.text")  # non compressé, en tête
        z.writestr("content.xml", contenu, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("styles.xml", STYLES_ODT, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("META-INF/manifest.xml", manifeste, compress_type=zipfile.ZIP_DEFLATED)
    return tampon.getvalue()


STYLES_ODT = ('<?xml version="1.0" encoding="UTF-8"?>'
              '<office:document-styles xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
              'office:version="1.2"><office:styles/></office:document-styles>')


def _rtf_texte(texte: str) -> str:
    sortie = []
    for c in texte:
        if c in "\\{}":
            sortie.append("\\" + c)
        elif ord(c) < 128:
            sortie.append(c)
        elif c.encode("cp1252", "ignore"):  # écriture de Word : \'hh en page de code 1252
            sortie.append("\\'" + c.encode("cp1252").hex())
        else:
            code = ord(c)
            sortie.append(f"\\u{code if code < 32768 else code - 65536}\\'3f")
    return "".join(sortie)


def rtf(mot: str) -> bytes:
    """Document RTF : titre en gras, paragraphes accentués, mot unique."""
    corps = "".join(f"\\pard {_rtf_texte(p)}\\par\n" for p in PARAGRAPHES + [mot])
    return ("{\\rtf1\\ansi\\ansicpg1252\\deff0{\\fonttbl{\\f0 Arial;}}\n"
            f"\\pard\\b {_rtf_texte('Contrat de prestation')}\\b0\\par\n{corps}}}\n").encode("ascii")


def html(mot: str, avec_script: bool = True) -> bytes:
    """Page HTML : titre, paragraphes, tableau, lien ; script et pixel de suivi qui ne doivent
    pas passer dans le Markdown."""
    lignes = "".join("<tr>" + "".join(f"<td>{escape(c)}</td>" for c in l) + "</tr>" for l in TABLEAU)
    pieges = ('<script>alert("ne pas recopier")</script>'
              '<img src="https://exemple.invalid/pixel.gif" width="1" height="1">') if avec_script else ""
    paras = "".join(f"<p>{escape(p)}</p>" for p in PARAGRAPHES + [mot])
    return (f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Facture</title></head><body>'
            f'<h1>Facture n° 2026-042</h1>{paras}<table>{lignes}</table>'
            f'<p><a href="https://exemple.invalid/conditions">Conditions générales</a></p>{pieges}</body></html>'
            ).encode("utf-8")


def epub(mot: str) -> bytes:
    """Livre EPUB 3 minimal : un chapitre XHTML."""
    paras = "".join(f"<p>{escape(p)}</p>" for p in PARAGRAPHES + [mot])
    chapitre = ('<?xml version="1.0" encoding="UTF-8"?><html xmlns="http://www.w3.org/1999/xhtml" lang="fr">'
                f'<head><title>Chapitre 1</title></head><body><h1>Guide de l’utilisateur</h1>{paras}</body></html>')
    opf = ('<?xml version="1.0" encoding="UTF-8"?>'
           '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="id">'
           '<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="id">urn:uuid:00000000-0000-4000-8000-000000000001</dc:identifier>'
           '<dc:title>Guide</dc:title><dc:language>fr</dc:language>'
           '<meta property="dcterms:modified">2026-11-29T00:00:00Z</meta></metadata>'
           '<manifest><item id="c1" href="chapitre1.xhtml" media-type="application/xhtml+xml"/>'
           '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/></manifest>'
           '<spine><itemref idref="c1"/></spine></package>')
    nav = ('<?xml version="1.0" encoding="UTF-8"?><html xmlns="http://www.w3.org/1999/xhtml" '
           'xmlns:epub="http://www.idpf.org/2007/ops"><head><title>Sommaire</title></head><body>'
           '<nav epub:type="toc"><ol><li><a href="chapitre1.xhtml">Chapitre 1</a></li></ol></nav></body></html>')
    conteneur = ('<?xml version="1.0" encoding="UTF-8"?><container version="1.0" '
                 'xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles>'
                 '<rootfile full-path="OEBPS/contenu.opf" media-type="application/oebps-package+xml"/>'
                 '</rootfiles></container>')
    tampon = io.BytesIO()
    with zipfile.ZipFile(tampon, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip")
        for nom, texte in (("META-INF/container.xml", conteneur), ("OEBPS/contenu.opf", opf),
                           ("OEBPS/chapitre1.xhtml", chapitre), ("OEBPS/nav.xhtml", nav)):
            z.writestr(nom, texte, compress_type=zipfile.ZIP_DEFLATED)
    return tampon.getvalue()


def csv_point_virgule(mot: str) -> bytes:
    """CSV à la française (point-virgule, UTF-8 avec BOM, décimales à virgule)."""
    lignes = [["Référence", "Libellé", "Montant"], ["F-001", "Études préalables", "12 450,00"],
              ["F-002", f"Travaux {mot}", "98 000,00"], ["F-003", "Libellé avec ; point-virgule", "1,50"]]
    texte = "\r\n".join(";".join(f'"{c}"' if ";" in c else c for c in l) for l in lignes) + "\r\n"
    return ("﻿" + texte).encode("utf-8")
