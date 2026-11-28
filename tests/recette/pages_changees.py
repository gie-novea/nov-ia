"""Pages de l'échantillon de vérité terrain dont le texte du Markdown a changé entre deux
traitements (recette du 28/11/2026), pour les faire rejuger avant le recalibrage.

Le script relève une empreinte SHA-256 du texte de chaque page de l'échantillon (repères de
page exclus, espaces normalisés), avant puis après un retraitement, et compare. Il n'affiche
jamais de texte de document : seulement le fichier, la page et un état. Ses entrées et ses
sorties contiennent des noms de fichiers réels : elles restent hors du dépôt.

    uv run python tests/recette/pages_changees.py releve   DOSSIER_OCR GABARIT.csv AVANT.json
    uv run python tests/recette/pages_changees.py comparer DOSSIER_OCR GABARIT.csv AVANT.json
"""

import csv
import hashlib
import json
import pathlib
import re
import sys
import unicodedata

REPERE = re.compile(r"^<!-- page (\d+)\b.*-->$")


def pages_markdown(chemin: pathlib.Path) -> dict[int, str]:
    texte = chemin.read_text(encoding="utf-8")
    if texte.startswith("---"):
        texte = texte.split("---", 2)[2]
    pages, courant = {}, None
    for ligne in texte.splitlines():
        m = REPERE.match(ligne.strip())
        if m:
            courant = int(m.group(1))
            pages[courant] = []
        elif courant is not None:
            pages[courant].append(ligne)
    return {n: " ".join(" ".join(l).split()) for n, l in pages.items()}


def echantillon(gabarit: pathlib.Path) -> list[tuple[str, int]]:
    with open(gabarit, encoding="utf-8-sig", newline="") as f:
        return sorted({(unicodedata.normalize("NFC", l["fichier"].strip()), int(l["page"]))
                       for l in csv.DictReader(f, delimiter=";") if l.get("fichier")})


def releve(dossier_ocr: pathlib.Path, gabarit: pathlib.Path) -> dict:
    resultat = {}
    cache: dict = {}
    for fichier, page in echantillon(gabarit):
        md = dossier_ocr / (fichier + ".md")
        if fichier not in cache:
            cache[fichier] = pages_markdown(md) if md.is_file() else None
        pages = cache[fichier]
        cle = f"{fichier}|{page}"
        if pages is None:
            resultat[cle] = None
        else:
            resultat[cle] = hashlib.sha256(pages.get(page, "").encode("utf-8")).hexdigest()
    return resultat


def main(a) -> int:
    commande, dossier, gabarit, fichier = a[0], pathlib.Path(a[1]), pathlib.Path(a[2]), pathlib.Path(a[3])
    maintenant = releve(dossier, gabarit)
    if commande == "releve":
        fichier.write_text(json.dumps(maintenant, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{len(maintenant)} page(s) relevée(s), {sum(v is None for v in maintenant.values())} sans Markdown")
        return 0
    avant = json.loads(fichier.read_text(encoding="utf-8"))
    changees = [k for k in maintenant if avant.get(k) != maintenant[k]]
    for k in changees:
        f, p = k.rsplit("|", 1)
        etat = "Markdown absent" if maintenant[k] is None else ("absent avant" if avant.get(k) is None else "texte changé")
        print(f"{f} ; page {p} ; {etat}")
    print(f"{len(changees)} page(s) changée(s) sur {len(maintenant)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
