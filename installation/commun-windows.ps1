# Fonctions communes aux scripts Windows de nov-ia (EX-69, EX-72, EX-73).
# Tout s'installe dans le profil de l'utilisateur, sans droits d'administrateur (EX-02).

# Étiquette installée : paramètre unique, à changer ici seulement pour passer d'une version
# candidate à la version finale (guide administrateur, section 4).
$Etiquette = "v1.1.1"
# Source de distribution (EX-69) : archive de l'étiquette publiée sur GitHub, installée par uv
# sans Git (décision du commanditaire du 27/11/2026).
# Elle peut être remplacée par le paramètre -Source (chemin d'un dossier ou d'un paquet
# « wheel », ou autre adresse) ou par la variable d'environnement NOV_IA_SOURCE.
$SourceParDefaut = "https://github.com/gie-novea/nov-ia/archive/refs/tags/$Etiquette.zip"
$VersionPython = "3.12"

# « Continue » : sous Windows PowerShell 5.1, avec « Stop », un message de uv sur la sortie
# d'erreur deviendrait une erreur bloquante ; chaque étape vérifie donc son résultat.
$ErrorActionPreference = "Continue"
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch { }

function Get-SourceNovIa([string]$Source) {
    if ($Source) { return $Source }
    if ($env:NOV_IA_SOURCE) { return $env:NOV_IA_SOURCE }
    return $SourceParDefaut
}

function Unblock-Archive {
    # Marque du Web (recette du 29/11/2026) : un fichier extrait d'une archive téléchargée
    # déclenche, au double-clic, l'avertissement « L'éditeur n'a pas pu être vérifié » (script
    # non signé). Les fichiers du dossier extrait (dont les scripts de désinstallation et de mise
    # à jour) sont débloqués pour que leurs lancements suivants ne le redéclenchent pas. Sans
    # effet sur un fichier non marqué ; un échec n'interrompt pas l'installation.
    $racine = Split-Path $PSScriptRoot
    $n = 0
    foreach ($f in Get-ChildItem -LiteralPath $racine -Recurse -File -ErrorAction SilentlyContinue) {
        if (Get-Item -LiteralPath $f.FullName -Stream Zone.Identifier -ErrorAction SilentlyContinue) {
            Unblock-File -LiteralPath $f.FullName -ErrorAction SilentlyContinue
            $n++
        }
    }
    if ($n) { Write-Host "Fichiers de l'archive débloqués (marque du Web) : $n" }
}

function Write-Etape([int]$Numero, [string]$Texte) {
    Write-Host ""
    Write-Host "[$Numero] $Texte" -ForegroundColor Cyan
}

function Get-CheminUv {
    $local = Join-Path $env:USERPROFILE ".local\bin\uv.exe"
    if (Test-Path $local) { return $local }
    $commande = Get-Command uv.exe -ErrorAction SilentlyContinue
    if ($commande) { return $commande.Source }
    return $null
}

function Install-Uv {
    $uv = Get-CheminUv
    if ($uv) {
        Write-Host "uv est déjà installé : $uv"
        return $uv
    }
    Write-Host "Installation de uv dans le profil (astral.sh)..."
    $script = Invoke-RestMethod -Uri "https://astral.sh/uv/install.ps1" -UseBasicParsing -ErrorAction Stop
    Invoke-Expression $script
    $uv = Get-CheminUv
    if (-not $uv) { throw "uv n'a pas été installé (vérifier l'accès à astral.sh et à GitHub)" }
    Write-Host "uv installé : $uv"
    return $uv
}

function Install-PythonNovIa([string]$Uv) {
    # uv peut afficher une erreur alors que l'installation a réussi (observation du jalon 0) :
    # le résultat est vérifié par « uv python find » plutôt que par le seul code de retour.
    & $Uv python install $VersionPython
    $codeInstallation = $LASTEXITCODE
    $python = & $Uv python find $VersionPython 2>$null
    if ($LASTEXITCODE -ne 0 -or -not $python) {
        throw "Python $VersionPython n'a pas pu être installé par uv (code $codeInstallation)"
    }
    if ($codeInstallation -ne 0) {
        Write-Host "uv a signalé une erreur, mais Python $VersionPython est bien installé : $python"
    } else {
        Write-Host "Python $VersionPython disponible : $python"
    }
}

function Get-CheminNovIa([string]$Uv) {
    $bin = & $Uv tool dir --bin 2>$null
    if ($LASTEXITCODE -eq 0 -and $bin) {
        $chemin = Join-Path ($bin | Select-Object -First 1).Trim() "nov-ia.exe"
        if (Test-Path $chemin) { return $chemin }
    }
    $commande = Get-Command nov-ia.exe -ErrorAction SilentlyContinue
    if ($commande) { return $commande.Source }
    return $null
}

function Get-VersionNovIa([string]$NovIa) {
    if (-not $NovIa -or -not (Test-Path $NovIa)) { return $null }
    $sortie = & $NovIa --version 2>$null
    if ($LASTEXITCODE -ne 0 -or -not $sortie) { return $null }
    return ($sortie | Select-Object -First 1).Trim()
}

function Remove-AncienOcrMd([string]$Uv, [switch]$Desinstallation) {
    # Migration (1.1.0) : l'outil s'appelait ocr-md jusqu'à la 1.0.0. Son outil uv et son dossier
    # temporaire sont retirés ; ses raccourcis, de mêmes noms, sont recréés (ou retirés) par
    # nov-ia ; sa configuration est reprise par nov-ia si celui-ci n'en a pas encore (à
    # l'installation), ou traitée avec celle de nov-ia (à la désinstallation).
    $trouve = $false
    if ($Uv) {
        $outils = & $Uv tool list 2>$null
        if ($outils | Where-Object { $_ -match '^ocr-md\s' }) {
            & $Uv tool uninstall ocr-md
            if ($LASTEXITCODE -ne 0) { throw "désinstallation d'ocr-md impossible (code $LASTEXITCODE)" }
            $trouve = $true
        }
    }
    $cache = Join-Path $env:LOCALAPPDATA "ocr-md"
    if (Test-Path $cache) {
        Remove-Item -LiteralPath $cache -Recurse -Force -ErrorAction SilentlyContinue
        $trouve = $true
    }
    $ancienne = Join-Path $env:APPDATA "ocr-md"
    $nouvelle = Join-Path $env:APPDATA "nov-ia"
    if (-not $Desinstallation -and (Test-Path $ancienne)) {
        if (Test-Path $nouvelle) {
            Write-Host "Configuration d'ocr-md laissée en place ($ancienne) : nov-ia a déjà la sienne."
        } else {
            Move-Item -LiteralPath $ancienne -Destination $nouvelle -ErrorAction Stop
            Write-Host "Configuration d'ocr-md reprise : $nouvelle"
        }
        $trouve = $true
    }
    if ($trouve) { Write-Host "Installation d'ocr-md (ancien nom de l'outil) retirée." }
    else { Write-Host "Aucune installation d'ocr-md." }
}

function Invoke-Verification([string]$NovIa) {
    & $NovIa verifier
    if ($LASTEXITCODE -eq 3) {
        Write-Host ""
        Write-Host "Un prérequis manque (voir les lignes [X] ci-dessus). L'outil est installé ; les fichiers qui n'ont pas besoin de ce prérequis restent traités." -ForegroundColor Yellow
    }
}

function Confirm-Choix([string]$Question, [string]$Reponse) {
    # $Reponse : « oui » ou « non » pour un lancement sans question (essais), vide pour demander.
    if ($Reponse -match '^\s*(oui|o)\s*$') { return $true }
    if ($Reponse -match '^\s*(non|n)\s*$') { return $false }
    $r = Read-Host "$Question (o/n)"
    return $r -match '^\s*[oOyY]'
}

function Wait-Fin {
    if (-not $env:NOV_IA_SANS_PAUSE) {
        Write-Host ""
        Read-Host "Appuyer sur Entrée pour fermer"
    }
}
