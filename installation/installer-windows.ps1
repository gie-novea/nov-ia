# Installation de nov-ia sous Windows (EX-69) : idempotente, dans le profil, sans droits
# d'administrateur. Lancer par double-clic sur installer-windows.cmd.
param([string]$Source = "")

. (Join-Path $PSScriptRoot "commun-windows.ps1")
$source = Get-SourceNovIa $Source
$etape = 0
try {
    Write-Host "Installation de nov-ia (source : $source)"
    Unblock-Archive
    $etape = 1; Write-Etape 1 "Installation de uv"
    $uv = Install-Uv
    $etape = 2; Write-Etape 2 "Installation de Python $VersionPython géré par uv"
    Install-PythonNovIa $uv
    $etape = 3; Write-Etape 3 "Retrait d'une installation d'ocr-md (ancien nom de l'outil)"
    Remove-AncienOcrMd $uv
    $etape = 4; Write-Etape 4 "Installation de l'outil"
    & $uv tool install --python $VersionPython $source
    if ($LASTEXITCODE -ne 0) { throw "uv tool install a échoué (code $LASTEXITCODE)" }
    $novia = Get-CheminNovIa $uv
    if (-not $novia) { throw "la commande nov-ia est introuvable après l'installation" }
    $etape = 5; Write-Etape 5 "Création des raccourcis (Envoyer vers, Bureau)"
    & $novia raccourcis --creer
    if ($LASTEXITCODE -ne 0) { throw "création des raccourcis impossible (code $LASTEXITCODE)" }
    $etape = 6; Write-Etape 6 "Vérification des prérequis"
    Invoke-Verification $novia
    Write-Host ""
    Write-Host "Installation terminée : $(Get-VersionNovIa $novia). Glisser des fichiers ou des dossiers sur l'icône « Convertir en Markdown » du Bureau, ou clic droit, puis « Envoyer vers » (sous Windows 11 : « Afficher d'autres options »), puis « Convertir en Markdown »." -ForegroundColor Green
    $code = 0
} catch {
    Write-Host ""
    Write-Host "Échec de l'installation à l'étape $etape : $($_.Exception.Message)" -ForegroundColor Red
    $code = 1
}
Wait-Fin
exit $code
