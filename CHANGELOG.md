# Journal des modifications

## [1.1.2] : 13/12/2026, Actions rapides macOS absentes du clic droit

Retour du premier utilisateur réel sur Mac : installation et application de dépôt conformes, mais les Actions rapides n'apparaissaient pas au clic droit dans le Finder. Aucun changement des conversions ni des sorties (version des règles inchangée).

### Corrections
- Actions rapides activées à l'installation. Diagnostic sur un Mac de l'intégration continue (macOS 26) : les lots `.workflow` étaient conformes (Info.plist avec NSServices, NSMenuItem, NSMessage `runWorkflowAsService`, NSSendFileTypes `public.item` ; `document.wflow` valide) et enregistrés par macOS (`pbs -dump`), mais non activés au clic droit, activation qu'Automator inscrit dans les préférences `pbs` de l'utilisateur. `nov-ia raccourcis --creer` l'inscrit désormais (clé `NSServicesStatus` des deux entrées, sans toucher aux autres services) et `--supprimer` la retire.
- `document.wflow` aligné sur une Action rapide enregistrée par Automator et limitée au Finder (application désignée dans les métadonnées, en accord avec l'Info.plist).

### Ajouts
- Fin de l'installation et de la mise à jour macOS : `/System/Library/CoreServices/pbs -update`, pour que macOS prenne en compte les Actions rapides sans nouvelle session.
- `nov-ia verifier` (macOS) : contrôle des `.workflow`, de leur Info.plist et de leur activation, avec la marche à suivre si une Action rapide n'apparaît pas.
- Guide macOS : rubrique « L'Action rapide n'apparaît pas » (Actions rapides, puis « Personnaliser… », puis nouvelle session). Guide administrateur : rubrique « Actions rapides (macOS) ».
- Intégration continue macOS : Info.plist des `.workflow` installés validé (`plutil -lint`, NSServices, NSMessage, NSSendFileTypes), enregistrement par macOS et activation vérifiés, activation retirée à la désinstallation.

### Choix tranchés par Claude Code (option la plus simple pour l'utilisateur)
- Activation inscrite pour le clic droit, le menu Services, l'aperçu du Finder et la Touch Bar, comme une case cochée dans « Personnaliser… ».
- Guide macOS ramené sous la limite d'une page (650 mots) : liste d'exemples de documents, rappel sur les dossiers `_OCR` et précisions de la rubrique de secours raccourcis.

### Écarts au cahier des charges
Aucun.

## [1.1.1] : 29/11/2026, avertissement de sécurité de Windows à l'installation

Documentation et installeur Windows seulement, après la recette de la migration sur un vrai poste Windows (conforme). Aucun changement de l'outil ni de ses sorties.

### Modifications
- Guide utilisateur Windows : capture de l'avertissement « Fichier ouvert - Avertissement de sécurité / L'éditeur n'a pas pu être vérifié » affiché au double-clic sur `installer-windows.cmd` (marque du Web, script non signé), consigne « Cliquez sur Exécuter » et remarque sur la case « Débloquer » de l'archive. Guide administrateur et fiche TM-10 (résultat de l'essai) mis à jour.
- Installeur et script de mise à jour Windows : fichiers du dossier extrait débloqués (`Unblock-File`, sans effet sur un fichier non marqué), pour que la désinstallation et les mises à jour ne redéclenchent pas l'avertissement ; vérifié par l'intégration continue.

### Choix tranchés par Claude Code (option la plus simple pour l'utilisateur)
- Le déblocage porte sur tout le dossier extrait de l'archive, seul emplacement d'où les scripts sont lancés (l'installeur ne copie aucun script ailleurs) ; le script de mise à jour le fait aussi, pour une archive de version ultérieure.

### Écarts au cahier des charges
Aucun.

## [1.1.0] : 29/11/2026, renommage en nov-IA

L'outil s'appelle désormais nov-IA, « préparateur de documents pour l'IA » : une nouvelle version des fichiers, pour l'IA. Aucun changement de verdict : la version des règles reste 7, et un dossier `_MD` déjà produit par ocr-md n'est pas retraité à la relance.

### Modifications
- Nom affiché : « nov-IA », suivi de « préparateur de documents pour l'IA » (README, guides, titre des fenêtres et des notifications, `--version`, notes de version, description du dépôt).
- Forme technique : `nov-ia` (dépôt `gie-novea/nov-ia`, commandes `nov-ia` et `nov-iaw`, paquet, dossiers de configuration et temporaire du profil, variables d'environnement `NOV_IA_…`) ; module Python `nov_ia`.
- Front matter et rapport : outil « nov-ia 1.1.0 » ; le schéma JSON accepte aussi « ocr-md … » pour les Markdown déjà produits.
- Adresses du dépôt mises à jour dans les scripts, les guides et le README (GitHub redirige les anciennes).
- Inchangés : entrées de menu « Convertir en Markdown » et « Convertir en Markdown + PDF consultable », dossier de sortie `_MD`, version des règles.

### Ajouts
- Migration automatique : l'installeur retire une installation d'ocr-md (outil `uv`, dossier temporaire ; raccourcis, Actions rapides et application de dépôt recréés pour nov-IA) et reprend sa configuration si nov-IA n'en a pas encore ; la désinstallation retire de même une installation d'ocr-md. Contrôle par l'intégration continue sur les trois plateformes (installation réelle d'ocr-md 1.0.0, puis de nov-IA par-dessus).
- Compatibilité des sorties d'ocr-md : état des archives extraites (`.ocr-md-archives.json`) relu à la première relance puis remplacé ; fichiers temporaires `.ocr-md-tmp-` laissés par une exécution interrompue nettoyés.
- Désinstallation décrite dans le guide administrateur pour un poste qui n'a plus l'archive.

### Choix tranchés par Claude Code (option la plus simple pour l'utilisateur)
- Noms visibles des raccourcis et de l'application de dépôt (« Convertir en Markdown ») inchangés, comme les entrées de menu : seuls leurs identifiants internes passent en `nov-ia`.
- Variables d'environnement renommées sans reprise des anciennes (`OCR_MD_…`) : aucune diffusion n'a eu lieu.
- `nov-ia --version` affiche « nov-IA 1.1.0 » puis « Préparateur de documents pour l'IA » ; le préfixe des messages d'erreur reste la commande, `nov-ia : …`.
- Les notes de la version v1.0.0 gardent leurs lignes d'installation : depuis le renommage, l'archive se décompresse dans un dossier `nov-ia-1.0.0`, que la ligne macOS de la 1.0.0 (`ocr-md-*`) ne trouve plus ; la note ajoutée en tête renvoie vers la 1.1.0.

### Écarts au cahier des charges
Aucun : le cahier est mis à jour (nom de l'outil, EX-69 et EX-73 pour la migration).

## [1.0.0] : 29/11/2026, première version stable

Identique à la 1.0.0rc4 (recentrage en convertisseur Markdown généraliste), publiée sans autre changement après une intégration continue verte sur les quatre plateformes (tests complets, installation réelle depuis l'étiquette sous Windows, macOS Apple Silicon et macOS Intel). Les guides et les scripts d'installation désignent l'étiquette `v1.0.0`. Les problèmes d'usage remontés donneront des versions 1.0.x.

### Documentation
- Gain en tokens mesuré par l'API Anthropic (`count_tokens`) sur trois PDF réels (natif, scanné, mixte ; 118 pages) : 2,4 fois moins de tokens au total, de 1,9 à 3,6 selon le profil ; part du signalement des incertitudes : 3,7 % du volume Markdown. Section « Gain mesuré » du README et notes de la version v1.0.0 sur GitHub, sans aucun nom de fichier ni de document. Aucun changement de code.
- Désinstallation décrite dans le README et les guides utilisateur (sous macOS, ligne à coller dans le Terminal, sur le modèle de l'installation) ; façon d'ouvrir le Terminal précisée.

### Écarts au cahier des charges
Aucun.

## [1.0.0rc4] : recentrage en convertisseur Markdown généraliste (29/11/2026)

ocr-md devient un « convertisseur Markdown ++ » généraliste : préparer en masse des documents de toute nature pour l'IA (moins de tokens et d'énergie, avec signalement des incertitudes), déployable sans droits d'administrateur sur PC et Mac. Les plis de consultation ne sont plus qu'un cas d'usage. Version des règles 7.

### Ajouts
- Formats ODT, RTF, HTML/HTM, EPUB, convertis par pandoc embarqué (paquet `pypandoc-binary`, installé par uv sur Windows et macOS, aucun droit requis) : sortie sans HTML brut, `--sandbox`, images remplacées par leur texte alternatif (pas de pixel de suivi), chemin passé après `--` ; essai `essais/pandoc/`.
- Formats TXT (UTF-8, sinon Windows-1252), MD (copié à l'identique) et CSV (tableau Markdown, séparateur détecté).
- DOC, XLS, PPT, PPS convertis par LibreOffice s'il est présent sur le poste (détection automatique, profil temporaire), sinon « non pris en charge » avec un message qui le dit.
- Raccourci « Convertir en Markdown » sur le Bureau (Windows), sur lequel on dépose fichiers et dossiers ; sous macOS, application de dépôt « Convertir en Markdown » compilée par `osacompile` dans `~/Applications`, avec un lien sur le Bureau.
- Option `--metadonnees compactes|completes`.
- Script `tests/recette/mesure_volume.py` (hors paquet) : volume des originaux et des Markdown, tokens estimés par une règle approximative (1 token pour 4 caractères), part du front matter, des repères et des avertissements ; totaux seulement.

### Modifications
- Sortie par défaut : Markdown seul (`--sortie md`) ; PDF consultable en option (`--sortie les-deux` ou `pdf`).
- Entrées de menu : « Convertir en Markdown » et « Convertir en Markdown + PDF consultable » ; les entrées « OCR - … » sont retirées à l'installation.
- Dossier de sortie renommé `_MD` ; un `_OCR` existant, sans `_MD` à côté, est renommé en `_MD` à la première relance (rapport, journal et sorties repris).
- Front matter compact par défaut : `source`, `pages`, `qualite_texte`, `pages_ocr`, `pages_douteuses`, `origine_texte` ; schéma complet avec `--metadonnees completes` ; le schéma JSON n'exige que les six champs compacts.
- Présentation : README, section 1 du cahier, guides utilisateur et administrateur, description du dépôt GitHub.
- Identifiants et montants invalides : signalement local seulement, la page ne devient plus douteuse ; colonne `identifiants_a_verifier` du rapport (21 colonnes) et rubrique « Identifiants à vérifier » de `_AVERTISSEMENTS.md`, sans les numéros.
- Critère d'acceptation des 30 % de pages OCR douteuses abandonné ; `texte_partiel` conservé (seuil 15).

### Corrections
- Champ de formulaire sans nom hors dictionnaire AcroForm sur une page tournée : la conversion Markdown levait encore « field name missing » (recette du 29/11/2026).

### Choix tranchés par Claude Code (option la plus simple pour l'utilisateur)
- Texte de la description GitHub : le message du commanditaire qui devait le fournir n'est pas parvenu ; description rédigée d'après la consigne de recentrage.
- Fichier .md : copié à l'identique, sans front matter ajouté (un front matter déjà présent n'est pas doublé) ; fichier .txt : front matter compact puis texte.
- Dossier `_OCR` d'une version antérieure : renommé en `_MD` plutôt que copié (rien n'est perdu, rien n'est dupliqué) ; s'il ne peut pas l'être, un `_MD` neuf est créé et `_OCR` laissé tel quel.
- Images des documents pandoc : remplacées par leur texte alternatif, jamais téléchargées ni extraites.
- Raccourci du Bureau et application de dépôt : Markdown seul (l'option PDF consultable reste dans les menus).
- macOS : l'application de dépôt lance l'outil en arrière-plan ; sa fenêtre de progression s'ouvre comme pour une Action rapide.
- Colonne `identifiants_a_verifier` ajoutée en fin de rapport (21 colonnes), pour qu'un rapport antérieur reste lisible.

### Écarts au cahier des charges
Aucun : le cahier est mis à jour (section 1.0, EX-11, EX-13, EX-18, EX-19, EX-36, EX-50, section 11.1, colonnes du rapport).

## [1.0.0rc3] : non publiée (critère des 30 % non tenu au retraitement du 29/11/2026), après la vérité terrain n° 2 du 28/11/2026

### Ajouts
- Contrôle des identifiants et des montants (EX-36) : SIREN, SIRET, IBAN FR, TVA FR (clé de contrôle, longueur, lettre O, I ou l à la place d'un chiffre) et montants (lettre à la place d'un chiffre) dans le texte reconnu ; page douteuse (motif `identifiant_invalide`) et repère `<!-- identifiant invalide (TYPE, CAUSE) : vérifier sur l'original -->` après l'identifiant dans le Markdown ; texte jamais corrigé ; fichier 27 du jeu de test.
- Indicateur `texte_partiel` (EX-35) : page reconnue dense dont moins de 15 caractères par cm² d'encre sont lus (`texte_partiel_rendement_max`, `texte_partiel_encre_min`), calibré sur la vérité terrain n° 2 ; `tests/recalibrage.py` en relit les mesures, y compris depuis un journal des règles 4 ; fichier 28 du jeu de test.
- Limites connues de la v1 documentées : chiffres sous tampons, signatures et cachets ; manuscrit non transcrit.

### Corrections
- Markdown d'une page reconnue qui répète ou colle des mots absents du calque (intitulés et valeurs dupliqués) : repris en texte simple (EX-40).
- `tests/recalibrage.py` : verdict « erreurs » admis comme « erreurs ponctuelles ».
- Version des règles 6.

### Écarts au cahier des charges
Aucun : le cahier est mis à jour (EX-35, EX-36, EX-40, sections 7.1, 8.1 et 11.4).

## [1.0.0rc2] : en préparation, après la recette du 27/11/2026

Seconde version candidate, non étiquetée : l'étiquette `v1.0.0-rc2` sera créée après le retour de la vérité terrain du commanditaire et le recalibrage des seuils. Les scripts d'installation et les guides désignent encore `v1.0.0-rc1`.

### Ajouts
- Archives .zip (EX-83) : extraction dans un dossier de travail du profil, jamais dans la source ; sorties dans `_OCR/…/nom.zip/…` ; garde-fous (taille décompressée bornée par `archive_taille_max_mo`, un niveau d'imbrication, noms cp850 sans indicateur UTF-8, chemins neutralisés, archives et fichiers chiffrés signalés `non_pris_en_charge`) ; fichier 22 du jeu de test.
- Classeurs .xlsm, lus comme des .xlsx (macros ignorées, jamais exécutées) ; fichier 8b du jeu de test.
- PDF que MuPDF juge endommagé : récupération des pages par pypdf avant de conclure à l'erreur (motif `pdf_repare`).
- Information secondaire `qualite_image` (`bonne` ou `mediocre`) au front matter et en colonne du rapport (17 colonnes).
- `tests/recalibrage.py` : gabarit CSV de vérité terrain prérempli depuis le journal, recalibrage des seuils de l'image et du texte sur ce gabarit ; gabarit vide `docs/gabarit-verite-terrain.csv`.
- `tests/perf/ventiler.py` : ventilation du temps de conversion d'un PDF par étape.
- Version des règles (EX-52) : constante incrémentée à chaque changement de verdict ou de format de sortie, en colonne `version_regles` du rapport (18 colonnes) et au front matter ; un fichier traité sous d'autres règles est retraité à la relance ; un rapport d'une version antérieure est relu.
- Repère léger des pages reconnues sur une image médiocre non douteuses : `<!-- page N : OCR sur image médiocre (150 dpi) ; vérifier chiffres et références sur l'original -->` (section 11.4).
- Archive .zip inchangée (taille, date, version des règles) ignorée en bloc à la relance, sans réextraction (EX-83).
- Doublons d'un lot (EX-84, recette du 28/11/2026) : un fichier identique octet pour octet (SHA-256) à un fichier déjà retenu du même dossier `_OCR` n'est pas retraité ; statut `doublon`, colonnes `doublon_de` et `sha256` du rapport (20 colonnes), rubrique « Doublons » de `_AVERTISSEMENTS.md`, ligne de la fenêtre de fin ; fichiers hors archive retenus avant le contenu des archives ; doublons exclus de l'échantillon et comptés une fois par `tests/recalibrage.py` ; version des règles 3 ; fichier 23 du jeu de test.
- Orientation (EX-25, vérité terrain du 28/11/2026) : page image dense très peu lue reconnue de nouveau après rotation de 90, 180 et 270 degrés ; orientation gardée selon les mots connus (puis la confiance) ; calque écrit dans le sens du texte, page inchangée ; Markdown de repli dans l'ordre de lecture ; rotation journalisée ; fichier 24 du jeu de test.
- Pages mixtes (EX-30) : mots reconnus recouvrant le texte natif de la page écartés du calque (`recouvrement_natif_min`), qualité mesurée sur le texte restant ; fichier 25 du jeu de test.
- Seconde passe à 400 puis 600 dpi des pages douteuses (PV-16), désactivée par défaut (`seconde_passe_dpi_max`) : sans gain net à l'essai ; `essais/pv16/essai_pv16.py`.
- Confusions de chiffres comptées dans `taux_melange_chiffres_lettres` (EX-36) : 1O0, 3OO, 2O24, N0, rn2 ; le texte n'est jamais corrigé.
- Repère `<!-- page N : texte issu d'OCR ; vérifier chiffres et références sur l'original -->` sur toute page non douteuse dont le texte est issu d'une reconnaissance (section 11.4) ; version des règles 4.
- PDF endommagés (EX-21, retraitement de la rc2 du 28/11/2026) : reconstruction de l'arbre des pages à partir des objets page restés lisibles, tentée avec pypdf ; la méthode qui rend le plus de pages est gardée ; pikepdf essayé et écarté (`essais/recuperation/`) ; fichier 13c du jeu de test.
- Doublons des fichiers en erreur (EX-84) : un fichier en erreur dont l'empreinte a été calculée est retenu ; sa copie identique est un doublon au lieu de retomber dans la même erreur ; empreinte inscrite au rapport des fichiers en erreur.
- Mesure préparatoire de l'indicateur `texte_partiel` (EX-35) : part d'encre de l'image reconnue et caractères reconnus par cm² d'encre, journalisées et relues par `tests/recalibrage.py`, sans effet sur le verdict avant calibrage.

### Corrections
- Règle de `qualite_image` : l'image seule ne rend une page douteuse qu'en dessous de 120 dpi (`image_resolution_severe_dpi`) ; une image médiocre ne le fait qu'avec un texte reconnu limite (`mots_inconnus_limite_windows` 0,10, `mots_inconnus_limite_vision` 0,055) ; résolution médiocre sous 200 dpi au lieu de 250. En recette, l'image seule signalait 494 pages sur 700 à tort.
- Fenêtre de fin et journal à la relance : les fichiers signalés et en erreur sont comptés d'après le rapport, y compris les fichiers ignorés car à jour.
- Tableaux natifs : détection par la méthode classique de PyMuPDF, sans relancer le modèle de mise en page déjà appliqué par PyMuPDF4LLM (environ 40 % de temps en moins sur un document riche en tableaux, mêmes tableaux sur le jeu de test).
- `ocr-md --version` donne l'adresse du code source (https://github.com/gie-novea/ocr-md) au lieu de « à définir » (EX-78).
- Lanceurs Windows : `PSModulePath` vidé avant d'appeler Windows PowerShell, pour que l'installation fonctionne aussi lancée depuis PowerShell 7.
- Champ de formulaire sans nom sur une page tournée : la conversion Markdown levait « field name missing » et le fichier tombait en erreur ; le champ reçoit un nom provisoire dans une copie en mémoire (EX-40) ; fichier 26 du jeu de test.
- Page native au texte couché rendue vide par PyMuPDF4LLM : reprise en texte simple (colonne `pages_texte_simple`) ; version des règles 5.

### Écarts au cahier des charges
Aucun : le cahier est mis à jour (EX-16, EX-18, EX-19, EX-21, EX-23, EX-35, EX-48, EX-52, EX-76, EX-82, EX-83, EX-84, EX-24, EX-25, EX-30, EX-36, EX-40, EX-41, PV-16, sections 7.1, 8.1, 11.1, 11.4 et 11.5).

## [1.0.0rc1] : 27/11/2026, version candidate pour la recette

Version candidate (étiquette `v1.0.0-rc1`, publiée en « pre-release »). La version 1.0.0 suivra la recette et le recalibrage des seuils (TM-08).

### Ajouts
- Jalon 1 : squelette du paquet (`pyproject.toml`, Python 3.12, lanceur sans console `ocr-mdw`), paramètres réglables par fichier TOML, ligne de commande en français avec codes de retour, interface des moteurs OCR et moteurs Windows (`Windows.Media.Ocr`) et macOS (Apple Vision), lexique français embarqué (Grammalecte 7.7, MPL 2.0), tests automatisés, intégration continue GitHub Actions (Windows, macOS Apple Silicon et Intel, Linux).
- Jalon 2 : générateur du jeu de test synthétique et de son manifeste (`tests/donnees/generer.py`), moteur OCR factice instrumenté (`ocr/factice.py`), tests des moteurs réels sur le jeu généré ; équivalence des ligatures typographiques (ﬁ, ﬂ...) dans les comparaisons.
- Jalon 3 : inventaire des entrées, contrôle des signatures, dossier miroir `_OCR`, nommage, règle de relance, écritures atomiques, rapport `ocr_rapport.csv`, journal, contrôles d'ouverture des PDF, annulation et robustesse du lot.
- Jalon 4 : classification des pages, OCR des seules pages-images, calque texte invisible (police Noto Sans embarquée), PDF consultable et métadonnées d'avertissement, conversion des images en PDF, PDF temporaire en sortie Markdown seule, PDF réparés partiellement récupérables, mémoire constante sur les gros documents.
- Jalon 5 : moteurs OCR natifs vérifiés de bout en bout, code de retour 3 lorsque le moteur OCR manque et qu'aucun fichier n'a pu être traité, mémoire rendue entre les fichiers d'un lot, CI Windows en deux passes (en-US à chaque envoi, fr-FR la nuit).
- Jalon 6 : Markdown des PDF et des images par PyMuPDF4LLM, repères de page, en-têtes et pieds conservés, tableaux fusionnés en HTML, repère des tableaux reconnus par OCR, repli en texte simple pour les pages reconnues mal restituées par la bibliothèque, boîtes par mot avec Apple Vision (PV-14).
- Avant le jalon 7 : correctif PyMuPDF4LLM isolé et testé, ticket préparé, ventilation du temps par page, colonne `pages_texte_simple` du rapport.
- Jalon 7 : évaluation de la qualité par page, seuils calibrés, reprise d'OCR (`--refaire-ocr`, `--pages`), front matter et schéma JSON, bloc d'avertissement, `_AVERTISSEMENTS.md`, reconstruction des PDF réparés, conversion plus rapide de l'image transmise à Vision.
- Avant le jalon 8 : seuils de qualité revenus aux valeurs du cahier (calibrage définitif en recette), correctif PyMuPDF4LLM non appliqué signalé au journal et par `verifier`.
- Jalon 8 : Markdown des fichiers .docx, .xlsx et .pptx (titres, listes, tableaux fusionnés, notes de bas de page, zones de texte, révisions en état final et commentaires signalés, valeurs en cache des classeurs et formules non calculées, feuilles et diapositives masquées, commentaires du présentateur) ; colonne `revisions_commentaires` du rapport ; message propre aux fichiers Office protégés par mot de passe.
- Après le jalon 8 : seuils de mots inconnus par origine du texte (couche existante, Windows, Vision), fichier 21 de pages moyennement dégradées, correction linguistique de Vision désactivée (PV-15).
- Jalon 9 : fenêtre de progression et de fin (tkinter) avec annulation, raccourcis « Envoyer vers » et Actions rapides du Finder, contrôle des raccourcis par `verifier`, vérification au premier lancement, signalement des sélections proches de la limite de la ligne de commande Windows, scripts d’installation, de mise à jour et de désinstallation, essai de ces scripts en CI.

### Reprise de l'existant
- Le code de l'outil existant (« Convertisseur MD », PC) a été fourni et lu. Aucun fichier n'en est copié et l'outil livré n'en dépend pas. Éléments de logique repris :
  - test d'écriture réel d'un dossier (sous Windows, `os.access` ignore les ACL) : `plateforme.dossier_inscriptible` ;
  - reconfiguration des flux en UTF-8 au démarrage ;
  - `defusedxml` déclaré pour protéger `openpyxl` des fichiers .xlsx piégés ;
  - lecture des .xlsx en valeurs calculées et en lecture seule, structure de conversion des .pptx (titres, niveaux de puces, tableaux, notes du présentateur) : repris au jalon 8 (`markdown_office`).
- Non repris, car contraires au cahier des charges : installation par droits d'administrateur, Tesseract, OCRmyPDF, pandoc, Ghostscript, écriture à côté de la source, repli sur le Bureau.
- Les mesures de sécurité de l'outil existant qui concernent un lanceur `.bat` (injection par nom de fichier) sont sans objet : les raccourcis d'ocr-md ciblent directement le lanceur `ocr-mdw.exe`, sans interpréteur de commandes.

### Écarts au cahier des charges
Tous décidés ou validés par le commanditaire et reportés dans le cahier ; détail par jalon dans `docs/avancement.md`.
- PyMuPDF, pymupdf4llm et pymupdf-layout figés en 1.28.2 (au lieu de 2.x), onnxruntime en 1.23.2, pour conserver le Mac Intel.
- Jeu de test : fichiers 6b, 13b, 18, 19, 20 et 21 ajoutés au tableau de la section 7.1.
- Tableaux : HTML des tableaux natifs fusionnés produit par l'outil (le rendu HTML de PyMuPDF4LLM perd les fusions) ; repère « tableau reconnu par OCR » sur les pages reconnues.
- Statut `couche_expediteur` ; PDF réparé partiellement récupérable traité et signalé (motif `pdf_repare`) ; relance d'un fichier qui passe en erreur ; code de retour 3 seulement si aucun fichier n'a pu être traité faute de moteur.
- Seuils de qualité : mots inconnus propres à l'origine du texte et limités à la dégradation grossière ; nouvel indicateur `qualite_image` (motif `image_faible_qualite`) pour la dégradation moyenne ; netteté mesurée par la part de gris du trait et non par la variance du laplacien, qui ne sépare pas les pages du jeu ; seuil de contraste limité à la dégradation grossière.
- Apple Vision : correction linguistique désactivée (PV-15) ; boîtes par mot obtenues de Vision (PV-14).
- Fichiers Office : mention des révisions et commentaires, colonne `revisions_commentaires` (rapport à 16 colonnes), message des fichiers Office protégés par mot de passe, valeurs des classeurs en écriture française.
- Distribution : archive de la version publiée sur GitHub (étiquette v1.0.0), installée par uv sans Git, au lieu de l'adresse Git ; installation macOS principale par une ligne à coller dans le Terminal.
- Guide utilisateur macOS : la ligne d'installation est la seconde commande admise, avec l'encadré « Refaire l'OCR » (EX-79).

### Recommandations non suivies
- REC-04 (quatrième entrée de menu « Refaire l'OCR des pages douteuses ») : non réalisée, hors du périmètre décidé ; la commande est donnée par le guide et par `_AVERTISSEMENTS.md`.
- REC-06 (OCR en parallèle) : `processus` borné à 1 en v1 ; le débit mesuré sur le lot type (231 pages par minute sous Windows) ne le justifie pas.
