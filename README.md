# ocr-md

**Convertisseur Markdown pour l'IA, sur le poste de travail.** ocr-md prépare en masse des documents de toute nature pour une IA comme Claude : il les convertit en Markdown compact (moins de tokens, donc moins de coût et d'énergie qu'en donnant les originaux), et signale ce qui est incertain (pages mal reconnues, identifiants et montants mal lus). Il s'installe sans droits d'administrateur sur Windows et macOS, et aucun document ne quitte le poste.

Exemples d'usage : rapports annuels et études, contrats et avenants, factures et relevés, comptes rendus, archives .zip reçues par courriel, plis de candidature d'une consultation.

## Gain mesuré

Comptage par l'API Anthropic (`count_tokens`, modèle claude-opus-5-5, estimation fournie par l'API) sur trois PDF réels, transmis directement à Claude puis convertis par ocr-md 1.0.0 :

| Profil du document | Pages | PDF transmis tel quel | Markdown ocr-md | Rapport |
|---|---|---|---|---|
| PDF natif (rapport de programme) | 36 | 68 748 tokens | 19 324 tokens | 3,6 |
| PDF entièrement scanné (dossier administratif) | 62 | 97 621 tokens | 50 088 tokens | 1,9 |
| PDF mixte (formulaire et justificatifs scannés) | 20 | 44 043 tokens | 19 883 tokens | 2,2 |
| Total | 118 | 210 412 tokens | 89 295 tokens | 2,4 |

- Environ 2 à 3,5 fois moins de tokens selon le type de document.
- Le signalement des incertitudes (en-tête, repères de page, avertissements) représente 3,7 % du volume Markdown, mesuré sur un lot réel d'environ 4 000 pages.
- S'y ajoutent des gains non chiffrés ici : doublons écartés, conversion faite une fois puis réutilisée, et lecture complète des PDF de plus de 100 pages, au-delà desquels Claude ne lit plus que le texte d'un PDF (un scan long devient alors illisible).
- Mesure indicative sur un petit échantillon : le gain réel dépend de la nature des documents.

## Ce qu'il fait

- **Formats** : PDF natifs et scannés (reconnaissance par le moteur OCR du système : Apple Vision, `Windows.Media.Ocr`), images (JPEG, PNG, TIFF), Word, Excel, PowerPoint, OpenDocument Texte, RTF, HTML, EPUB (pandoc embarqué), texte, CSV, archives .zip ; anciens .doc, .xls, .ppt si LibreOffice est installé.
- **Sorties** : pour chaque document, un Markdown dans un dossier `_MD` créé à côté du dossier traité (même arborescence) ; en option, un PDF consultable (texte sélectionnable) pour les PDF et les images.
- **Signalement des incertitudes** : front matter compact (source, pages, qualité du texte, pages reconnues, pages douteuses, origine du texte), repères de page, avertissement en tête des documents douteux, repère après chaque identifiant (SIREN, SIRET, IBAN, TVA) ou montant mal lu ; pour le dossier, `_AVERTISSEMENTS.md` et un rapport CSV.
- **Relance** : seuls les fichiers nouveaux ou modifiés sont retraités ; les doublons ne sont convertis qu'une fois.

## Installation rapide

Dans le profil de l'utilisateur, sans droits d'administrateur.

- **Windows** : télécharger https://github.com/gie-novea/ocr-md/archive/refs/tags/v1.0.0.zip, l'extraire, double-cliquer sur `installation\installer-windows.cmd`.
- **macOS** : ouvrir le Terminal (touches Cmd et Espace, taper « Terminal », puis Entrée ; ou, dans le Finder : Applications, puis Utilitaires, puis Terminal), y coller la ligne suivante et appuyer sur Entrée :

  ```
  cd /tmp && rm -rf ocr-md-* && curl -LsSf https://github.com/gie-novea/ocr-md/archive/refs/tags/v1.0.0.zip -o ocr-md.zip && unzip -oq ocr-md.zip && bash ocr-md-*/installation/installer-macos.command
  ```

Ensuite : glisser des fichiers ou des dossiers sur l'icône « Convertir en Markdown » du Bureau, ou clic droit, puis « Envoyer vers » (Windows) ou « Actions rapides » (macOS), puis « Convertir en Markdown ».

Désinstaller (les dossiers `_MD` produits ne sont jamais touchés ; la configuration et `uv` ne sont supprimés qu'après confirmation) :

- **Windows** : dans le dossier extrait à l'installation (sinon, retélécharger et extraire la même archive), double-cliquer sur `installation\desinstaller-windows.cmd`.
- **macOS** : ouvrir le Terminal comme pour l'installation, y coller la ligne suivante, appuyer sur Entrée et répondre aux questions :

  ```
  cd /tmp && rm -rf ocr-md-* && curl -LsSf https://github.com/gie-novea/ocr-md/archive/refs/tags/v1.0.0.zip -o ocr-md.zip && unzip -oq ocr-md.zip && bash ocr-md-*/installation/desinstaller-macos.command
  ```

En ligne de commande : `ocr-md DOSSIER` (Markdown seul), `ocr-md --sortie les-deux DOSSIER` (Markdown et PDF consultable), `ocr-md --metadonnees completes DOSSIER` (front matter complet), `ocr-md --aide`.

## Documentation

- Utilisateurs : `docs/guide-utilisateur-windows.md`, `docs/guide-utilisateur-macos.md`.
- Référent : `docs/guide-administrateur.md` (installation, réseau, paramètres, messages, diagnostic), `docs/recette-manuelle.md`, `docs/calibrage.md`, `docs/verifications.md`.
- Format des sorties : `docs/specification-front-matter.md`, `schema/front-matter-v1.json`.
- Spécification : `docs/cahier-des-charges.md` ; avancement : `docs/avancement.md`.

## Développement

`uv sync` puis `uv run pytest` (moteur factice sur toutes les plateformes, moteur réel sous Windows et macOS). Documents générés (tableau des paramètres du guide administrateur, `tests/TRACABILITE.md`, `LICENCES-TIERCES.md`, spécification du front matter) : `uv run python outils/documentation.py`. Mesure du volume produit (totaux seulement) : `uv run python tests/recette/mesure_volume.py DOSSIER`.

## Licence

GNU AGPL-3.0 (fichier `LICENSE`), imposée par PyMuPDF et PyMuPDF4LLM ; le code source de chaque version est publié dans ce dépôt (adresse affichée par `ocr-md --version`). Pandoc embarqué (paquet `pypandoc-binary`) : GPL-2.0 ou ultérieure ; lexique embarqué : Grammalecte, MPL 2.0 ; police embarquée : Noto Sans, OFL 1.1. Inventaire des licences : `LICENCES-TIERCES.md`.
