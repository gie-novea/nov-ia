#!/bin/bash
# Installation de nov-ia sous macOS (EX-69) : idempotente, dans le profil, sans droits
# d'administrateur. Lancer par double-clic. Argument facultatif : source de distribution.
ICI="$(cd "$(dirname "$0")" && pwd)"
. "$ICI/commun-macos.sh"
SOURCE="$(source_nov_ia "${1:-}")"
ETAPE=0

installer() {
    echo "Installation de nov-ia (source : $SOURCE)"
    etape 1 "Installation de uv" && installer_uv || return 1
    etape 2 "Installation de Python $VERSION_PYTHON géré par uv" && installer_python || return 1
    etape 3 "Retrait d'une installation d'ocr-md (ancien nom de l'outil)" && retirer_ancien_ocr_md || return 1
    etape 4 "Installation de l'outil"
    "$UV" tool install --python "$VERSION_PYTHON" "$SOURCE" || { echo "uv tool install a échoué"; return 1; }
    NOVIA="$(chemin_nov_ia)"
    [ -n "$NOVIA" ] || { echo "la commande nov-ia est introuvable après l'installation"; return 1; }
    etape 5 "Création des Actions rapides et de l'application de dépôt"
    "$NOVIA" raccourcis --creer || { echo "création des Actions rapides impossible"; return 1; }
    actualiser_actions_rapides
    etape 6 "Vérification des prérequis"
    verification "$NOVIA"
    printf '\nInstallation terminée : %s. Glisser des fichiers ou des dossiers sur l'"'"'icône « Convertir en Markdown » du Bureau, ou clic droit dans le Finder, puis « Actions rapides », puis « Convertir en Markdown ».\n' "$(version_nov_ia "$NOVIA")"
}

if installer; then CODE=0; else
    printf '\nÉchec de l'"'"'installation à l'"'"'étape %s.\n' "$ETAPE"
    CODE=1
fi
attendre_fin
exit $CODE
