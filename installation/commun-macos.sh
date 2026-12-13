# Fonctions communes aux scripts macOS de nov-ia (EX-69, EX-72, EX-73), chargées par « . ».
# Tout s'installe dans le profil de l'utilisateur, sans droits d'administrateur (EX-02).

# Étiquette installée : paramètre unique, à changer ici seulement pour passer d'une version
# candidate à la version finale (guide administrateur, section 4).
ETIQUETTE="v1.1.2"
# Source de distribution (EX-69) : archive de l'étiquette publiée sur GitHub, installée par uv
# sans Git (décision du commanditaire du 27/11/2026).
# Elle peut être remplacée par le premier argument du script (chemin d'un dossier ou d'un
# paquet « wheel », ou autre adresse) ou par la variable d'environnement NOV_IA_SOURCE.
SOURCE_PAR_DEFAUT="https://github.com/gie-novea/nov-ia/archive/refs/tags/${ETIQUETTE}.zip"
VERSION_PYTHON="3.12"

source_nov_ia() {
    if [ -n "${1:-}" ]; then echo "$1"
    elif [ -n "${NOV_IA_SOURCE:-}" ]; then echo "$NOV_IA_SOURCE"
    else echo "$SOURCE_PAR_DEFAUT"; fi
}

etape() {
    ETAPE="$1"
    printf '\n[%s] %s\n' "$1" "$2"
}

chemin_uv() {
    if [ -x "$HOME/.local/bin/uv" ]; then echo "$HOME/.local/bin/uv"
    elif command -v uv >/dev/null 2>&1; then command -v uv
    fi
}

installer_uv() {
    UV="$(chemin_uv)"
    if [ -n "$UV" ]; then
        echo "uv est déjà installé : $UV"
        return 0
    fi
    echo "Installation de uv dans le profil (astral.sh)..."
    curl -LsSf https://astral.sh/uv/install.sh | sh || return 1
    UV="$(chemin_uv)"
    [ -n "$UV" ] || { echo "uv n'a pas été installé (vérifier l'accès à astral.sh et à GitHub)"; return 1; }
    echo "uv installé : $UV"
}

installer_python() {
    # uv peut signaler une erreur alors que l'installation a réussi (observation du jalon 0) :
    # le résultat est vérifié par « uv python find » plutôt que par le seul code de retour.
    "$UV" python install "$VERSION_PYTHON"
    local code=$?
    local python
    python="$("$UV" python find "$VERSION_PYTHON" 2>/dev/null)" || {
        echo "Python $VERSION_PYTHON n'a pas pu être installé par uv (code $code)"; return 1; }
    if [ "$code" -ne 0 ]; then
        echo "uv a signalé une erreur, mais Python $VERSION_PYTHON est bien installé : $python"
    else
        echo "Python $VERSION_PYTHON disponible : $python"
    fi
}

chemin_nov_ia() {
    local bin
    bin="$("$UV" tool dir --bin 2>/dev/null)"
    if [ -n "$bin" ] && [ -x "$bin/nov-ia" ]; then echo "$bin/nov-ia"
    elif command -v nov-ia >/dev/null 2>&1; then command -v nov-ia
    fi
}

version_nov_ia() {
    [ -n "${1:-}" ] && [ -x "$1" ] && "$1" --version 2>/dev/null | head -n 1
}

retirer_ancien_ocr_md() {
    # Migration (1.1.0) : l'outil s'appelait ocr-md jusqu'à la 1.0.0. Son outil uv et son dossier
    # temporaire sont retirés ; ses Actions rapides et son application de dépôt, de mêmes noms,
    # sont recréées (ou retirées) par nov-ia ; sa configuration est reprise par nov-ia si celui-ci
    # n'en a pas encore (à l'installation), ou traitée avec celle de nov-ia (à la désinstallation,
    # premier argument « desinstallation »).
    local trouve="" ancienne nouvelle
    if [ -n "${UV:-}" ] && "$UV" tool list 2>/dev/null | grep -q '^ocr-md '; then
        "$UV" tool uninstall ocr-md || { echo "désinstallation d'ocr-md impossible"; return 1; }
        trouve=1
    fi
    if [ -d "$HOME/Library/Caches/ocr-md" ]; then
        rm -rf "$HOME/Library/Caches/ocr-md"
        trouve=1
    fi
    ancienne="$HOME/Library/Application Support/ocr-md"
    nouvelle="$HOME/Library/Application Support/nov-ia"
    if [ "${1:-}" != "desinstallation" ] && [ -d "$ancienne" ]; then
        if [ -e "$nouvelle" ]; then
            echo "Configuration d'ocr-md laissée en place ($ancienne) : nov-ia a déjà la sienne."
        else
            mv "$ancienne" "$nouvelle" || { echo "reprise de la configuration d'ocr-md impossible"; return 1; }
            echo "Configuration d'ocr-md reprise : $nouvelle"
        fi
        trouve=1
    fi
    if [ -n "$trouve" ]; then echo "Installation d'ocr-md (ancien nom de l'outil) retirée."
    else echo "Aucune installation d'ocr-md."; fi
}

actualiser_actions_rapides() {
    # macOS prend en compte les Actions rapides nouvelles ou recréées sans nouvelle session
    # (retour d'un premier utilisateur du 13/12/2026) ; sans effet si pbs est absent.
    if [ -x /System/Library/CoreServices/pbs ]; then
        /System/Library/CoreServices/pbs -update >/dev/null 2>&1 || true
        echo "Actions rapides signalées à macOS (pbs -update)."
    fi
}

verification() {
    "$1" verifier
    if [ $? -eq 3 ]; then
        printf '\nUn prérequis manque (voir les lignes [X] ci-dessus). L'"'"'outil est installé ; les fichiers qui n'"'"'ont pas besoin de ce prérequis restent traités.\n'
    fi
}

confirmer() {
    # $2 : « oui » ou « non » pour un lancement sans question (essais), vide pour demander.
    case "${2:-}" in oui|o) return 0 ;; non|n) return 1 ;; esac
    local reponse
    read -r -p "$1 (o/n) " reponse
    case "$reponse" in [oOyY]*) return 0 ;; *) return 1 ;; esac
}

attendre_fin() {
    if [ -z "${NOV_IA_SANS_PAUSE:-}" ]; then
        printf '\n'
        read -r -p "Appuyer sur Entrée pour fermer " _
    fi
}
