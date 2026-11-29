# nov-IA sous Windows

nov-IA, préparateur de documents pour l'IA, prépare en masse des documents de toute nature (rapports, contrats, factures, archives .zip, plis de consultation…) pour une IA comme Claude : un Markdown compact, moins coûteux en tokens que les originaux, qui signale ce qui est incertain. Tout se passe sur le poste : aucun document n'est envoyé ailleurs.

**Installer (une fois).** Télécharger l'archive de l'outil indiquée par le référent, l'extraire, puis double-cliquer sur `installation\installer-windows.cmd`. Windows peut afficher cet avertissement :

![Avertissement de sécurité de Windows au lancement de l'installeur](captures/windows-avertissement-securite.png)

Cet avertissement est normal : le script n'est pas signé numériquement. Cliquez sur Exécuter. Attendre ensuite « Installation terminée ». Aucun droit d'administrateur n'est nécessaire ; une ancienne installation ocr-md est remplacée.

> Pour l'éviter, clic droit sur le zip téléchargé > Propriétés > cocher Débloquer, avant d'extraire.

**Lancer.** Deux façons :

- glisser des fichiers ou des dossiers sur l'icône **Convertir en Markdown** du Bureau ;
- ou, dans l'Explorateur, clic droit sur un dossier ou sur des fichiers, puis « Envoyer vers » (sous Windows 11 : d'abord « Afficher d'autres options »), puis **Convertir en Markdown** ou **Convertir en Markdown + PDF consultable** (ajoute, pour les PDF et les images, un PDF où le texte se sélectionne et se cherche).

[CAPTURE : icône « Convertir en Markdown » du Bureau, un dossier glissé dessus]

[CAPTURE : menu clic droit de l'Explorateur, sous-menu « Envoyer vers » montrant les deux entrées « Convertir en Markdown »]

Formats lus : PDF (natifs et scannés, reconnus par l'OCR de Windows), images, Word, Excel, PowerPoint, OpenDocument, RTF, HTML, EPUB, texte, CSV, archives .zip ; anciens .doc, .xls, .ppt si LibreOffice est installé. Une fenêtre montre le fichier et la page en cours ; « Annuler » arrête proprement après la page en cours.

**Où sont les résultats.** Dans un dossier `_MD` créé à côté du dossier traité, qui reprend son arborescence. Les originaux ne sont jamais modifiés. Relancer l'outil ne retraite que les fichiers nouveaux ou modifiés. Un dossier `_OCR` d'une version antérieure est renommé en `_MD` et repris.

**La fenêtre de fin** donne le nombre de fichiers traités, signalés, en erreur et déjà à jour, et un bouton « Ouvrir le dossier ».

[CAPTURE : fenêtre de fin avec des fichiers signalés et le bouton « Ouvrir le dossier »]

**Lire `_AVERTISSEMENTS.md` en premier** (à la racine de `_MD`). Il liste :

- les **pièces douteuses** : le texte de certaines pages peut être faux (scan de mauvaise qualité, tampon, photocopie, manuscrit). Ne citer aucun montant, aucune date ni aucun nom de ces pages sans le vérifier sur l'original ;
- les **identifiants à vérifier** : SIRET, IBAN, numéro de TVA ou montant mal lu ; dans le Markdown, la mention `identifiant invalide` suit chacun ;
- les **pièces non converties** (format inconnu, courriel…) et les **pièces en erreur** (PDF protégé, fichier endommagé, fichier kDrive non synchronisé…) : suivre la consigne indiquée, puis relancer ;
- les **doublons** : fichiers identiques à une autre pièce, convertis une seule fois.

[CAPTURE : fichier `_AVERTISSEMENTS.md` ouvert, rubrique « Pièces dont le texte est douteux »]

**Limites à connaître.** Un chiffre recouvert par un tampon, une signature ou un cachet est souvent perdu ou faux, même sur une page non signalée ; l'écriture manuscrite n'est pas transcrite.

**Que donner à Claude.** Le Markdown de chaque document utile, et **toujours** `_AVERTISSEMENTS.md` : il dit à Claude quelles pages vérifier.

> **Refaire l'OCR des pages douteuses** (facultatif, si un document important est signalé). Ouvrir le Terminal Windows et taper, en remplaçant le chemin par celui du document d'origine :
> `nov-ia --refaire-ocr "C:\chemin\vers\le document.pdf"`

**Désinstaller.** Dans le dossier extrait à l'installation (sinon, retélécharger et extraire l'archive https://github.com/gie-novea/nov-ia/archive/refs/tags/v1.1.1.zip), double-cliquer sur `installation\desinstaller-windows.cmd` et répondre aux questions (configuration, puis `uv` : répondre « n » en cas de doute). Les dossiers `_MD` produits ne sont pas touchés.
