# ocr-md sous macOS : convertir des documents en Markdown pour l'IA

ocr-md prépare en masse des documents de toute nature (rapports, contrats, factures, comptes rendus, archives .zip, plis de consultation…) pour une IA comme Claude : un Markdown compact, moins coûteux en tokens que les originaux, qui signale ce qui est incertain. Tout se passe sur le Mac : aucun document n'est envoyé ailleurs.

**Installer (une fois).** Ouvrir le Terminal (Cmd + Espace, taper « Terminal », Entrée), coller la ligne transmise par le référent, appuyer sur Entrée et attendre le message « Installation terminée ». Aucun mot de passe administrateur n'est demandé :

`cd /tmp && rm -rf ocr-md-* && curl -LsSf https://github.com/gie-novea/ocr-md/archive/refs/tags/v1.0.0.zip -o ocr-md.zip && unzip -oq ocr-md.zip && bash ocr-md-*/installation/installer-macos.command`

En secours : double-cliquer sur `installation/installer-macos.command` dans l'archive extraite ; si macOS refuse (« développeur non identifié »), faire clic droit sur le fichier, puis « Ouvrir », puis « Ouvrir ».

**Lancer.** Deux façons :

- glisser des fichiers ou des dossiers sur l'icône **Convertir en Markdown** du Bureau (application installée dans le dossier Applications de votre compte) ;
- ou, dans le Finder, clic droit sur un dossier ou sur des fichiers, puis « Actions rapides », puis **Convertir en Markdown** ou **Convertir en Markdown + PDF consultable** (ajoute, pour les PDF et les images, un PDF où le texte se sélectionne et se cherche).

[CAPTURE : icône « Convertir en Markdown » du Bureau, un dossier glissé dessus]

[CAPTURE : menu clic droit du Finder, sous-menu « Actions rapides » montrant les deux entrées « Convertir en Markdown »]

Formats lus : PDF (natifs et scannés, reconnus par l'OCR du Mac), images, Word, Excel, PowerPoint, OpenDocument, RTF, HTML, EPUB, texte, CSV, archives .zip ; anciens .doc, .xls, .ppt si LibreOffice est installé. Au premier traitement d'un dossier, macOS peut demander l'autorisation d'y accéder : l'accepter. Une fenêtre montre le fichier et la page en cours ; « Annuler » arrête proprement après la page en cours.

**Où sont les résultats.** Dans un dossier `_MD` créé à côté du dossier traité, qui reprend son arborescence. Les originaux ne sont jamais modifiés. Relancer l'outil ne retraite que les fichiers nouveaux ou modifiés. Un dossier `_OCR` d'une version antérieure est renommé en `_MD` et repris.

**La fenêtre de fin** donne le nombre de fichiers traités, signalés, en erreur et déjà à jour, et un bouton « Ouvrir le dossier ».

[CAPTURE : fenêtre de fin avec des fichiers signalés et le bouton « Ouvrir le dossier »]

**Lire `_AVERTISSEMENTS.md` en premier** (à la racine de `_MD`). Il liste les **pièces douteuses** (texte de certaines pages peut-être faux : ne citer aucun montant, aucune date ni aucun nom de ces pages sans vérifier l'original), les **identifiants à vérifier** (SIRET, IBAN, numéro de TVA ou montant mal lu, suivi dans le Markdown de la mention `identifiant invalide`), les **pièces non converties** et les **pièces en erreur** (suivre la consigne indiquée, puis relancer), et les **doublons** (fichiers identiques à une autre pièce, convertis une seule fois).

[CAPTURE : fichier `_AVERTISSEMENTS.md` ouvert dans TextEdit, rubrique « Pièces dont le texte est douteux »]

**Limites à connaître.** Un chiffre recouvert par un tampon, une signature ou un cachet est souvent perdu ou faux, même sur une page non signalée ; l'écriture manuscrite n'est pas transcrite.

**Que donner à Claude.** Le Markdown de chaque document utile, et **toujours** `_AVERTISSEMENTS.md` : il dit à Claude quelles pages vérifier.

> **Refaire l'OCR des pages douteuses** (facultatif, si un document important est signalé). Dans le Terminal, taper `ocr-md --refaire-ocr ` (avec l'espace final), glisser le document d'origine dans la fenêtre, puis appuyer sur Entrée.

**Désinstaller.** Coller dans le Terminal la ligne suivante (en cas de doute, répondre « n » ; les dossiers `_MD` restent) :

`cd /tmp && rm -rf ocr-md-* && curl -LsSf https://github.com/gie-novea/ocr-md/archive/refs/tags/v1.0.0.zip -o ocr-md.zip && unzip -oq ocr-md.zip && bash ocr-md-*/installation/desinstaller-macos.command`
