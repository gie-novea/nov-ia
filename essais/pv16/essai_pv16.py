"""PV-16 (recette du 28/11/2026) : seconde passe d'OCR à 400 puis 600 dpi sur les scans
bitonaux à petit corps.

Pages synthétiques : texte courant et montants en Noto Sans de 5,5 à 8 points, « scannées »
en noir et blanc pur (bitonal) à 200 et 300 dpi, avec ou sans grain, insérées comme image
pleine page. Chaque page est rendue à 300, 400 et 600 dpi, et à 300 dpi avec un lissage (flou gaussien de rayon
1 pixel, essai complémentaire), puis reconnue par le moteur du
système ; on relève la part des mots de référence retrouvés (comparaison exacte, après
équivalence des ligatures), le nombre de mots connus du lexique, le taux de mots inconnus,
le verdict de l'outil et la durée (rendu et reconnaissance).

Exécution, depuis la racine du dépôt, sous Windows (moteur Windows.Media.Ocr) ou macOS
(Apple Vision) :
    uv run python essais/pv16/essai_pv16.py [--sortie essais/pv16/sortie]
Résultat : tableau sur la sortie standard et `resultat_<moteur>.json`.
"""

import argparse
import collections
import io
import json
import pathlib
import sys
import time

import numpy as np
import pymupdf
from PIL import Image, ImageFilter

RACINE = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE / "src"))
sys.path.insert(0, str(RACINE))

from ocr_md import config, ocr, qualite  # noqa: E402
from ocr_md.traiteurs.pdf import rendre_page  # noqa: E402
from tests.donnees import fabrication as fab  # noqa: E402

LIGNES = fab.LIGNES_REFERENCE + fab.LIGNES_COURANTES + [
    "Total des honoraires : 248 730,40 € HT, soit 298 476,48 € TTC au taux de 20 %.",
    "Attestation n° 2024-118 du 12 mars 2024, valable jusqu’au 31 décembre 2025.",
    "Capital social : 150 000 € ; SIRET 512 345 678 00021 ; code APE 7112B.",
    "Surface de plancher : 1 245,5 m² ; coût prévisionnel des travaux : 3 120 000 € HT.",
]
CORPS = (4.5, 5.0, 5.5, 6.5, 8.0)
SCANS = ((150, 0.0), (150, 0.06), (200, 0.0), (200, 0.1), (300, 0.0), (300, 0.06))  # (dpi du scan, grain)
# (dpi de rendu, rayon du lissage en pixels) ; lissage : essai complémentaire du 28/11/2026
RENDUS = ((300, 0), (400, 0), (600, 0), (300, 1))


def page_source(corps: float):
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)
    page.insert_font(fontname=fab.NOM_POLICE, fontbuffer=fab.POLICE.buffer)
    y = 60
    while y < 780:
        for ligne in LIGNES:
            if y >= 780:
                break
            page.insert_text((40, y), ligne, fontname=fab.NOM_POLICE, fontsize=corps)
            y += corps * 1.5
    return doc


def scan_bitonal(page, dpi: int, grain: float, graine: int) -> bytes:
    pix = page.get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY)
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
    noir = a < 160
    if grain:
        rng = np.random.default_rng(graine)
        # grain de photocopie : quelques pixels isolés inversés au voisinage du trait
        bascule = rng.random(noir.shape) < grain * (a < 250)
        noir = noir ^ bascule
    img = Image.fromarray(np.where(noir, 0, 255).astype(np.uint8)).convert("1")
    tampon = io.BytesIO()
    img.save(tampon, "PNG", dpi=(dpi, dpi))
    return tampon.getvalue()


def mots(texte: str) -> list[str]:
    return [m.strip(".,;:!?()«»\"") for m in qualite.forme_comparable(texte).split() if m.strip(".,;:!?()«»\"")]


def main(arguments=None) -> int:
    a = argparse.ArgumentParser()
    a.add_argument("--sortie", default=str(RACINE / "essais" / "pv16" / "sortie"))
    o = a.parse_args(arguments)
    sortie = pathlib.Path(o.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    p = config.charger()
    moteur = ocr.moteur_systeme(p.langue_ocr, p.langue_ocr_secondaire)
    lexique = qualite.Lexique()
    lignes = []
    print(f"moteur : {moteur.description()}")
    print("| corps | scan | grain | rendu | lissage | mots retrouvés | mots connus | inconnus | verdict | durée (s) |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for corps in CORPS:
        src = page_source(corps)
        reference = collections.Counter(mots(src[0].get_text()))
        for dpi_scan, grain in SCANS:
            doc = pymupdf.open()
            page = doc.new_page(width=595, height=842)
            page.insert_image(page.rect, stream=scan_bitonal(src[0], dpi_scan, grain, int(corps * 10)))
            for rendu, lissage in RENDUS:
                t0 = time.perf_counter()
                image, dpi = rendre_page(page, rendu, moteur.dimension_max())
                if lissage:
                    image = image.filter(ImageFilter.GaussianBlur(lissage))
                resultat = moteur.reconnaitre(image)
                duree = time.perf_counter() - t0
                trouves = collections.Counter(mots(resultat.texte))
                rappel = sum((reference & trouves).values()) / sum(reference.values())
                ind = qualite.calculer(resultat.texte, lexique)
                connus = ind.mots_evaluables - round(ind.taux_mots_inconnus * ind.mots_evaluables)
                motifs = qualite.motifs_lexicaux(ind, p, True, moteur.nom)
                verdict = "douteuse" if motifs else "bonne"
                ligne = {"corps": corps, "scan_dpi": dpi_scan, "grain": grain, "rendu_dpi": dpi, "lissage_px": lissage, "rappel": round(rappel, 4),
                         "mots_connus": connus, "inconnus": round(ind.taux_mots_inconnus, 4), "verdict": verdict,
                         "motifs": motifs, "duree_s": round(duree, 3)}
                lignes.append(ligne)
                print(f"| {corps} | {dpi_scan} | {grain} | {dpi} | {lissage} | {rappel:.3f} | {connus} | "
                      f"{ind.taux_mots_inconnus:.3f} | {verdict} | {duree:.2f} |")
    (sortie.parent / f"resultat_{moteur.nom}.json").write_text(
        json.dumps({"moteur": moteur.description(), "mesures": lignes}, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
