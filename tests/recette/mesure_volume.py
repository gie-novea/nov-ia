"""Mesure du volume (recentrage du 29/11/2026), hors paquet : volume des originaux et des
Markdown produits, tokens estimés, part due aux repères et au front matter. N'affiche que des
totaux (aucun nom de fichier, aucun texte).

Usage :
    uv run python tests/recette/mesure_volume.py DOSSIER_SOURCE [DOSSIER_MD]

DOSSIER_MD vaut par défaut DOSSIER_SOURCE/_MD, ou le _MD voisin si DOSSIER_SOURCE est un
sous-dossier traité. Les originaux comptés sont ceux dont un Markdown existe.

Tokens estimés : règle approximative d'un token pour quatre caractères (ordre de grandeur pour
un texte français avec les tokeniseurs courants ; le nombre réel dépend du modèle). Elle
n'est donnée que pour comparer des volumes entre eux, pas pour facturer.
"""

import argparse
import pathlib
import re
import sys

CARACTERES_PAR_TOKEN = 4
REPERE = re.compile(r"<!--.*?-->", re.S)
AVERTISSEMENT = re.compile(r"^> .*$", re.M)


def tokens(caracteres: int) -> int:
    return round(caracteres / CARACTERES_PAR_TOKEN)


def decouper(texte: str) -> tuple[str, str]:
    """(front matter, reste) ; front matter vide s'il n'y en a pas."""
    if texte.startswith("---\n"):
        fin = texte.find("\n---\n", 4)
        if fin >= 0:
            return texte[:fin + 5], texte[fin + 5:]
    return "", texte


def mesurer(dossier_md: pathlib.Path) -> dict:
    totaux = {"fichiers": 0, "octets_originaux": 0, "octets_markdown": 0, "caracteres_markdown": 0,
              "caracteres_front_matter": 0, "caracteres_reperes": 0, "caracteres_avertissements": 0,
              "originaux_absents": 0}
    for md in dossier_md.rglob("*.md"):
        if md.name.startswith("_") or md.name.startswith("."):
            continue  # _AVERTISSEMENTS.md, fichiers de travail
        # _MD reflète l'arborescence de son dossier parent : « _MD/a/b.pdf.md » vient de « a/b.pdf »
        original = dossier_md.parent / md.relative_to(dossier_md).with_suffix("")
        texte = md.read_text(encoding="utf-8", errors="replace")
        entete, reste = decouper(texte)
        totaux["fichiers"] += 1
        totaux["octets_markdown"] += md.stat().st_size
        totaux["caracteres_markdown"] += len(texte)
        totaux["caracteres_front_matter"] += len(entete)
        totaux["caracteres_reperes"] += sum(len(m) for m in REPERE.findall(reste))
        totaux["caracteres_avertissements"] += sum(len(m) + 1 for m in AVERTISSEMENT.findall(reste))
        if original.is_file():
            totaux["octets_originaux"] += original.stat().st_size
        else:
            totaux["originaux_absents"] += 1
    return totaux


def main(arguments=None) -> int:
    a = argparse.ArgumentParser(description="Volume des originaux et des Markdown (totaux seulement)")
    a.add_argument("dossier_source")
    a.add_argument("dossier_md", nargs="?")
    o = a.parse_args(arguments)
    source = pathlib.Path(o.dossier_source).resolve()
    dossier_md = pathlib.Path(o.dossier_md).resolve() if o.dossier_md else (
        source / "_MD" if (source / "_MD").is_dir() else source.parent / "_MD")
    if not dossier_md.is_dir():
        print(f"dossier de sortie introuvable : {dossier_md}", file=sys.stderr)
        return 1
    t = mesurer(dossier_md)
    if not t["fichiers"]:
        print("aucun Markdown trouvé", file=sys.stderr)
        return 1
    c = t["caracteres_markdown"]

    def part(n):
        return f"{100 * n / c:.1f} %" if c else "-"

    print(f"Markdown mesurés : {t['fichiers']} (originaux introuvables : {t['originaux_absents']})")
    print(f"Volume des originaux : {t['octets_originaux'] / 1e6:.1f} Mo")
    print(f"Volume des Markdown : {t['octets_markdown'] / 1e6:.1f} Mo "
          f"({100 * t['octets_markdown'] / max(1, t['octets_originaux']):.1f} % des originaux)")
    print(f"Tokens estimés des Markdown : {tokens(c):,} (règle approximative : 1 token pour "
          f"{CARACTERES_PAR_TOKEN} caractères)".replace(",", " "))
    print(f"dont front matter : {tokens(t['caracteres_front_matter']):,} ({part(t['caracteres_front_matter'])})".replace(",", " "))
    print(f"dont repères de page et d'identifiant : {tokens(t['caracteres_reperes']):,} "
          f"({part(t['caracteres_reperes'])})".replace(",", " "))
    print(f"dont blocs d'avertissement : {tokens(t['caracteres_avertissements']):,} "
          f"({part(t['caracteres_avertissements'])})".replace(",", " "))
    return 0


if __name__ == "__main__":
    sys.exit(main())
