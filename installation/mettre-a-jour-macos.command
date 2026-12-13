#!/bin/bash
# Mise à jour de nov-ia sous macOS (EX-72) : réinstalle la dernière version depuis la source de
# distribution, recrée les Actions rapides, relance la vérification, affiche l'ancienne et la
# nouvelle version. Le fichier de configuration de l'utilisateur est conservé.
ICI="$(cd "$(dirname "$0")" && pwd)"
. "$ICI/commun-macos.sh"
SOURCE="$(source_nov_ia "${1:-}")"
ETAPE=0

mettre_a_jour() {
    etape 1 "Recherche de l'installation"
    UV="$(chemin_uv)"
    [ -n "$UV" ] || { echo "uv est introuvable : lancer d'abord installer-macos.command"; return 1; }
    ANCIENNE="$(version_nov_ia "$(chemin_nov_ia)")"
    [ -n "$ANCIENNE" ] || { echo "nov-ia n'est pas installé : lancer d'abord installer-macos.command (qui reprend aussi une installation d'ocr-md)"; return 1; }
    echo "Version installée : $ANCIENNE"
    etape 2 "Installation de la dernière version (source : $SOURCE)"
    installer_python || return 1
    "$UV" tool install --force --reinstall --python "$VERSION_PYTHON" "$SOURCE" || { echo "uv tool install a échoué"; return 1; }
    NOVIA="$(chemin_nov_ia)"
    etape 3 "Recréation des Actions rapides"
    "$NOVIA" raccourcis --creer || { echo "création des Actions rapides impossible"; return 1; }
    actualiser_actions_rapides
    etape 4 "Vérification des prérequis"
    verification "$NOVIA"
    printf '\nMise à jour terminée : %s, puis %s.\n' "$ANCIENNE" "$(version_nov_ia "$NOVIA")"
}

if mettre_a_jour; then CODE=0; else
    printf '\nÉchec de la mise à jour à l'"'"'étape %s.\n' "$ETAPE"
    CODE=1
fi
attendre_fin
exit $CODE
