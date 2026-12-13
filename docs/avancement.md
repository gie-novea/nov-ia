# Avancement de ocr-md

Plan de référence : `docs/plan-v1.md`. Résultats détaillés des points PV : `docs/verifications.md` (non dupliqués ici).

## Jalon -1 : plan (26/11/2026)

Fait :
- plan de réalisation validé et versionné (`docs/plan-v1.md`), avec les réponses du commanditaire.

Écarts au cahier des charges (corrections demandées par le commanditaire, appliquées dans `docs/cahier-des-charges.md`) :
- section 11.1 : chaînes libres entre guillemets, valeurs énumérées sans guillemets ; exemples 11.7 et 11.5 alignés. `origine_texte` reste entre guillemets (ses valeurs contiennent « : », invalide en YAML sans guillemets) ;
- EX-23, EX-82, section 11.2 : nouveau statut `couche_expediteur`, qui prime sur `natif`, `ocrise` et `mixte`, et cède devant `douteux`. Interprétation à confirmer : le front matter ne reçoit pas de nouveau champ ; le cas s'y lit par `pages_couche_existante` non vide et par `origine_texte`, et la consigne au socle des skills est renforcée ;
- EX-82 : guillemets seulement si nécessaire (`QUOTE_MINIMAL`), exemple corrigé ;
- EX-41 : une page douteuse sans texte reçoit le repère douteux et la ligne « page sans texte exploitable ».

Questions ouvertes :
- EX-01 : code de l'outil existant (avant le jalon 1) ;
- source de distribution (avant le jalon 9) ;
- PC SODEB et versions de macOS du parc.

## Jalon 0 : essais de faisabilité (26/11/2026)

Détail des résultats, versions et décisions : `docs/verifications.md`. Scripts : `essais/`.

Fait :
- PV-05 levé : point d'entrée `pymupdf4llm.to_markdown` (code livré par PyMuPDF 2.2) ; texte invisible repris ; `ocr_function` jamais appelée sur une page déjà dotée d'un calque ; repli inutile ;
- PV-06 levé sous Windows : calque invisible en Noto Sans (OFL), écriture par mot, pages droites, inclinées, pivotées et rognées correctes, rendu et images inchangés ;
- PV-04 levé : projection PyWinRT retenue, liste des paquets `winrt-*` établie, 0,1 à 0,2 s par page, réduction A0 et lancement sans console validés ;
- PV-03 levé pour ce poste, PV-11 levé sous Windows, PV-13 levé avec repli ;
- PV-02 (Windows) et PV-09 : scripts prêts, essais manuels à faire ;
- fonctions de fabrication synthétique communes (`essais/commun/fabrication.py`), à reprendre au jalon 2.

Points à trancher par le commanditaire (arrêt B) :
- PV-04 : le moteur Windows rend « oe », « ae » et l'apostrophe droite au lieu de œ, æ et ’. Le CA (a) de EX-30 et l'objectif de 95 % (section 7.3) ne sont atteints qu'en comparant avec ces équivalences (98,8 % alors). Recommandation : critères avec équivalences, sans corriger le texte reconnu ;
- PV-13 : le rendu HTML de PyMuPDF4LLM ne restitue pas les fusions ; l'outil produira lui-même le HTML des tableaux natifs fusionnés ; pas de garantie sur les tableaux scannés ;
- PV-12 : autoriser le téléchargement du lexique de Grammalecte (MPL 2.0), recommandé, ou de Lexique 3 (CC BY-SA 4.0).

Reste à faire avant ou pendant les jalons suivants :
- tests manuels PV-02 (SendTo, 30 et 200 fichiers) et PV-09 (dossier kDrive de test) ;
- PV-06 (b) et PV-08 par la CI macOS (jalon 1) ;
- PV-01, PV-10 en recette ;
- comportement trompeur de `uv python install` à reproduire au jalon 9.

Écarts au cahier des charges constatés :
- section 3.4 et PV-05 : `pymupdf4llm` et `pymupdf-layout` 2.2 sont des paquets vides ; le code vient de `pymupdf` 2.2 ; `onnxruntime` (MIT) devient une dépendance transitive ;
- EX-44 : `table_output="html"` ne conserve pas les fusions (voir PV-13) ;
- EX-30 et 7.3 : voir PV-04.

Décisions du commanditaire sur le jalon 0 (26/11/2026) :
- interprétations validées : `origine_texte` entre guillemets ; pas de nouveau champ de front matter pour `couche_expediteur` ;
- équivalences `œ`/`oe`, `æ`/`ae`, `’`/`'` admises dans les critères (EX-30 a, 7.3) et appliquées avant la recherche dans le lexique (EX-36) ; texte reconnu inchangé ; fichier 18 ajouté au jeu de test ;
- tableaux : HTML des tableaux natifs fusionnés produit par l'outil ; repère « tableau reconnu par OCR » devant tout tableau d'une page reconnue par OCR (EX-44 et 11.4 mis à jour) ; DPGF et cadre de décomposition des honoraires ajoutés au fichier 6, version scannée 6b ajoutée ;
- lexique : Grammalecte (MPL 2.0).

## Jalon 1 : squelette, configuration, ligne de commande, CI (26/11/2026)

Fait :
- EX-01 : outil existant fourni et lu ; éléments repris consignés dans le CHANGELOG (« Reprise de l'existant ») ; aucune dépendance à l'exécution ;
- `pyproject.toml` (Python `>=3.12,<3.13`, dépendances propres à chaque plateforme par marqueurs `sys_platform`, lanceur sans console `ocr-mdw`), `uv.lock` versionné, licence AGPL-3.0 (`LICENSE`), `README.md`, `CHANGELOG.md`, `LICENCES-TIERCES.md` (données embarquées) ;
- `config` : 24 paramètres avec valeur par défaut, bornes et description ; fichier TOML du profil puis `--config` ; paramètre inconnu ou valeur invalide : erreur d'usage (EX-67) ;
- `cli` : interface complète de EX-11 en français, codes de retour (EX-12), `--qualite` renvoyant 2 avec le message de la v1.1, `--version` (versions, moteur, licence, adresse du code source), `verifier` (système, moteur OCR et langues, dossiers du profil) ; le traitement des fichiers lui-même arrive aux jalons 3 à 8 ;
- `ocr` : interface commune, moteur Windows (`Windows.Media.Ocr`, attente de l'opération WinRT sans `asyncio`) et moteur macOS (Apple Vision par `ocrmac`), choisis à l'exécution ;
- `qualite` : lexique embarqué (PV-12 levé) et normalisation des équivalences ;
- tests : 63 tests (réseau neutralisé pour tous, EX-03), dont tests d'architecture (EX-07, EX-08) et tests des moteurs réels (niveau 2). Sous Windows : 60 réussis, 3 sautés (propres à macOS). Mots de référence retrouvés par `Windows.Media.Ocr` : 97,6 % ; page à ligatures : 100 %, moins de 10 % de mots inconnus ;
- CI GitHub Actions (`.github/workflows/tests.yml`) : Windows, macOS Apple Silicon, macOS Intel (`macos-15-intel`), Linux ; Python géré par uv ; sous macOS, OCR Apple Vision réel et test de la convention des boîtes (PV-06 b, PV-08 a). **Non exécutée : aucun envoi vers un dépôt distant sans accord.**

Reste à faire :
- premier passage de la CI après envoi vers GitHub (à autoriser) : confirmer la convention des boîtes de Vision, la présence de fr-FR sous macOS, le fonctionnement sur Mac Intel et la disponibilité du module OCR français sur l'image Windows de GitHub ;
- PV-02 : essai à 200 éléments ; supprimer le journal `essais/pv02/sortie/journal_arguments.jsonl`, qui contient des chemins réels ;
- PV-09 : dossier kDrive de test.

Écarts et précisions :
- `--pages` implique la reprise d'OCR des pages listées, avec ou sans `--refaire-ocr` (lecture de EX-39) ;
- la sous-commande `raccourcis` répond « fonction réalisée au jalon 9 » (code 2) d'ici là ; le traitement renvoie 1 avec un message d'ici le jalon 3 ;
- paramètres ajoutés, marqués « proposition » dans le code : `page_blanche_ecart_type_max` (8), `intervalle_tentatives_s` (1 s) ; `processus` borné à 1 en v1 (REC-06) ;
- sous macOS, Vision ne donnant que des lignes, les boîtes des mots sont estimées au prorata des caractères (écriture du calque par ligne, voir PV-06).

## Entre les jalons 1 et 2 (26/11/2026)

- PV-02 : générateur `essais/pv02/generer_lot200.py` (200 fichiers vides aux noms longs, ligne de commande estimée à 30 800 caractères, sous la limite de 32 767) ; le lot produit (`essais/pv02/lot200/`) n'est pas versionné. Le journal du premier essai, qui contenait des chemins réels, a été supprimé par le commanditaire.
- Audit de l'historique avant le premier envoi : aucun nom, chemin ni référence issu du journal PV-02 ; mentions de kDrive uniquement génériques. L'auteur et le committer des trois premiers commits ont été remplacés par l'adresse noreply GitHub du commanditaire (historique local réécrit avant tout envoi) ; `user.email` réglé localement dans ce dépôt.
- Décision pour le jalon 9 : le guide utilisateur recommandera d'envoyer un dossier plutôt qu'une sélection de fichiers. Si une sélection approche la limite de longueur de la ligne de commande Windows, l'outil le signalera dans la fenêtre de fin et dans le rapport, plutôt que de traiter une liste éventuellement tronquée.

## Premier passage de la CI et décision Mac Intel (26/11/2026)

- Résultats détaillés : `docs/verifications.md`, rubrique « Premier passage de la CI GitHub Actions ». PV-06 (b) et PV-08 (a) levés sur macOS Apple Silicon ; défaut de détection de Windows Server corrigé.
- Écart au cahier des charges (décision du commanditaire) : PyMuPDF, pymupdf4llm et pymupdf-layout figés en 1.28.2 sur toutes les plateformes, et onnxruntime en 1.23.2, pour conserver la prise en charge du Mac Intel (PyMuPDF 2.x n'y est plus publié). Le « README version 1.28.x » cité en préparation correspond donc à la version retenue. Toute montée de version future devra vérifier la publication pour macOS Intel.
- Coût constaté : l'installation du module OCR français sur l'image Windows de GitHub prend environ 15 minutes par passage.

## Jalon 2 : jeu de test synthétique et moteur factice (26/11/2026)

Fait :
- `tests/donnees/generer.py` (EX-74) : jeu reproductible (graine 2026), 30 fichiers décrits, 30 images, environ 23 Mo, généré en 14 s, non versionné (`tests/donnees/jeu/`). Contenu : fichiers 1 à 15 du cahier, 6b (tableaux scannés), 18 (ligatures), plus deux fichiers ajoutés : 19 (PDF scanné portant une mention de dépôt en texte natif, EX-22) et 20 (couche OCR d'expéditeur saine, statut `couche_expediteur`) ; les sept statuts sont représentés. Le fichier 6 comporte un tableau simple, un tableau fusionné à double en-tête, une DPGF et un cadre de décomposition des honoraires. Fichiers 16 (chemin long) et 17 (1 000 pages) générés à la demande (`--chemin-long`, `--volumineux`).
- `manifeste.json` : vérité terrain par fichier (type, pages, catégorie de chaque page, texte de référence, mots uniques, pied de page attendu, pages douteuses, statut, origine, valeurs des tableaux, rendu attendu, phrases sentinelles, messages attendus) et, pour chaque image, le résultat attendu du moteur factice (mots, boîtes, confiance).
- `ocr/factice.py` : moteur factice déterministe. Chaque image du jeu porte un marqueur de 18 cases dans sa marge supérieure ; le moteur le lit (à toute résolution, vérifié à 72, 150 et 300 dpi, après redressement EXIF et pour chaque trame d'un TIFF) et renvoie les données du manifeste ; compteur d'appels ; mode sans confiance qui imite Windows ; activable par la variable `OCR_MD_MOTEUR_FACTICE` pour les tests en sous-processus.
- Fonctions de fabrication communes (`tests/donnees/fabrication.py`), reprises des essais.
- Tests : 83 réussis, 4 sautés sous Windows. Sur les fichiers 2, 3, 10 et 18 générés, `Windows.Media.Ocr` retrouve 97,8 % à 100 % des mots de référence par page (avec les équivalences) ; page illisible du fichier 5 : 8,9 %.

Constats :
- le rendu HTML de PyMuPDF produit des ligatures typographiques (« ﬂuides ») ; elles existent aussi dans des PDF réels. `forme_comparable` développe désormais ﬀ, ﬁ, ﬂ, ﬃ, ﬄ, ﬅ et ﬆ (même principe que œ et æ) ;
- la police Noto Sans n'a pas de glyphe pour U+FFFD ni pour la zone d'usage privé : la couche dégradée du fichier 4 utilise des lettres cyrilliques comme caractères aberrants (catégorie prévue par EX-36) ;
- openpyxl n'écrit pas de valeurs calculées en cache : le classeur du fichier 8 ne contient que des valeurs saisies ; le cas « formule avec valeur en cache » sera couvert au jalon 8 par un fichier construit autrement, si nécessaire.

Écarts : fichiers 19 et 20 ajoutés au tableau de 7.1 (non prévus au cahier, nécessaires à EX-22 et EX-23) ; la PDF « faux PDF » (fichier texte renommé, CA de EX-18) est rangée avec les erreurs.

## Jalon 3 : inventaire, dossier miroir, rapport, relance, robustesse (26/11/2026)

Fait :
- `inventaire` : parcours récursif trié, exclusions (dossiers `_OCR`, fichiers cachés y compris par attribut Windows, `~$`, `.DS_Store`, `Thumbs.db`, `desktop.ini`), dédoublonnage des fichiers atteints deux fois, regroupement par dossier parent, type par extension (insensible à la casse) confirmé par la signature (PDF, JPEG, PNG, TIFF, conteneur Office avec son dossier `word/`, `xl/` ou `ppt/`), messages des formats non pris en charge (EX-14, EX-18, EX-19) ; détection des fichiers en ligne uniquement (attributs Windows, `SF_DATALESS` et blocs alloués sous macOS) et lecture avec délai (EX-64) ;
- `sorties` : dossier miroir, nommage, règle de relance, écritures atomiques groupées par fichier (aucune sortie d'un fichier n'est publiée tant que toutes ne sont pas prêtes), nettoyage des temporaires au lancement, nouvelles tentatives sur verrou, forme étendue `\?\` des chemins longs sous Windows (EX-50 à EX-53, EX-63, EX-65) ;
- `rapport` : `ocr_rapport.csv` au format de EX-82, fusion avec le rapport existant, réécriture atomique après chaque fichier ; journal avec rotation à 5 Mo, sans texte de document (EX-61, EX-66, EX-82) ; calcul des nombres de la fenêtre de fin (EX-16) ;
- `traitement` : orchestration du lot, fichier Office avec `--sortie pdf` (EX-20), erreurs isolées (EX-60), annulation (EX-17), parent non inscriptible (EX-50) ;
- `traiteurs` : interface commune ; contrôles d'ouverture des PDF (protégé, endommagé, signé : EX-21, le point « À VÉRIFIER » sur la détection de signature est levé par `get_sigflags`) ; les conversions renvoient « fonction réalisée au jalon N » d'ici leur jalon ;
- tests : 112 réussis, 4 sautés sous Windows (dont le chemin de sortie de 300 caractères, EX-63) ; les exigences du jalon sont vérifiées avec un traiteur d'essai qui recopie la source.

Interprétations et écarts (à valider) :
- EX-05 et EX-50 : pour un fichier sélectionné isolément, le dossier `_OCR` est créé dans son dossier, qui est un dossier source. Je lis EX-05 comme « aucun fichier nouveau dans les dossiers sources, hormis le dossier `_OCR` prévu par EX-50 ». Le test d'intégrité vérifie cela ;
- PDF endommagé (EX-21) : PyMuPDF répare sans erreur un fichier tronqué. Règle retenue : endommagé si l'ouverture échoue, s'il n'y a aucune page, si une page est illisible, ou si le document a été réparé et qu'aucune page ne contient plus ni texte, ni image, ni dessin. Une réparation qui laisse un contenu lisible est admise ;
- un fichier passé en erreur lors d'une relance perd ses anciennes sorties, pour qu'aucune sortie périmée ne subsiste à côté d'une ligne « erreur » ;
- fichier annulé (EX-17) : sa ligne garde les informations de la ligne précédente, s'il y en a une, avec `action` à `annule` ;
- `chemin_relatif` est écrit en forme NFC (EX-62), y compris pour un fichier dont le nom est stocké en NFD ;
- une ligne n'est marquée `ignore_a_jour` que si le rapport en contient déjà une pour ce fichier ; à défaut (rapport supprimé), le fichier est retraité ;
- `--refaire-ocr` rend « concernés » les PDF et les images (portée `tout`) ;
- question : EX-12 prévoit le code 3 quand le moteur OCR manque alors qu'un OCR est nécessaire, mais le CA de EX-71 attend le code 1 dans ce cas (les autres fichiers étant traités). Proposition : code 3 seulement si aucun fichier n'a pu être traité faute de moteur, code 1 sinon. À trancher avant le jalon 5.

Constat : le guillemet droit est interdit dans les noms de fichiers sous Windows ; le CA de EX-82 (nom avec point-virgule et guillemet) est vérifié sur un vrai fichier pour le point-virgule et sur le format CSV pour le guillemet.

Décisions du commanditaire sur les jalons 2 et 3 (26/11/2026) :
- EX-05 : interprétation validée (seul le dossier `_OCR` peut apparaître dans un dossier source) ;
- PDF réparé à l'ouverture : 0 page avec contenu, erreur ; au moins une page récupérée, traitement normal et signalement (motif `pdf_repare`, statut `douteux`, message du rapport) ; cahier mis à jour (EX-21, EX-23, 7.1 fichier 13b, 11.1 champs `pages_recuperees` et `pages_totales`, 11.3 paragraphe C) ;
- relance d'un fichier qui passe en erreur : anciennes sorties supprimées seulement si la source est plus récente ; sinon conservées et signalées dans le rapport ; cahier mis à jour (EX-52, EX-60) ;
- codes de retour : 3 si aucun fichier n'a pu être traité faute de moteur OCR, 1 sinon ; cahier mis à jour (EX-12, EX-71) ; réalisation au jalon 5 ;
- jalon 8 (obligatoire) : classeur de test avec formules et valeurs en cache, écrit directement en XML ; une formule sans valeur en cache s'écrit `[formule non calculée : =…]`.

## Jalon 4 : analyse des pages, calque invisible, PDF consultable (26/11/2026)

Fait :
- `analyse_pdf` : classification des pages d'après le texte tracé (mode de rendu invisible), la surface couverte par les images (union exacte des rectangles) et la densité de texte, règle des mentions ajoutées par les plateformes ; statut du document et `origine_texte` (EX-22, EX-23, section 11.2) ; classification égale à la vérité terrain sur toutes les pages du jeu ;
- `calque` : calque invisible en Noto Sans embarquée (`donnees/polices/`, OFL 1.1), mot par mot ou ligne par ligne, pages pivotées comprises ; adaptateur conforme à `ocr_function` (sans effet, compteur d'appels), utilisé au jalon 6 ;
- `traiteurs/pdf.py` : OCR des seules pages-images, une fois (EX-24), réduction de résolution sous la dimension maximale du moteur avec mention au journal (EX-25), copie à l'identique des PDF sans page reconnue ni douteuse (EX-32), métadonnées d'avertissement (EX-33), enregistrement sans recompression des images (EX-29), PDF temporaire dans le profil en sortie Markdown seule, supprimé dans tous les cas (EX-28), PDF réparé partiellement récupérable ;
- `images` : une page par image ou trame, dimensions d'après la résolution, plafond A3, orientation EXIF ; JPEG intégré sans recompression (rotation à l'insertion) (EX-34) ;
- moteur OCR obtenu à la première page qui en a besoin ; s'il manque, seuls les fichiers à reconnaître passent en erreur avec le message de EX-71 ;
- mémoire (EX-59) : le cache de MuPDF est vidé après chaque page reconnue, le calque d'une page est écrit en un seul flux de contenu (une `Shape`) au lieu d'un flux par mot, et ce flux est compressé dès son écriture (1,3 Ko au lieu d'environ 45 Ko pour 150 mots) ; pic mesuré de 162 Mo pour 100 pages et de 161 Mo pour 1 000 pages (moteur factice renvoyant du texte, 100 dpi). Le premier passage de la CI du jalon 4 avait montré une croissance d'environ 0,1 Mo par page sur Windows et macOS (59 à 149 Mo), due à ces deux causes ;
- CI : Poppler (`pdftotext`, `pdfinfo`) installé sur les quatre plateformes ;
- tests : 135 réussis, 4 sautés sous Windows.

Provisoire : le Markdown est pour l'instant le texte du PDF consultable avec repères de page ; la conversion par PyMuPDF4LLM, les tableaux, le front matter et les avertissements arrivent aux jalons 6 et 7. L'évaluation de la qualité (pages douteuses des fichiers 4 et 5) arrive au jalon 7 : en attendant, le fichier 4 sort en `couche_expediteur` et le fichier 5 en `ocrise`.

Interprétations :
- PDF réparé : le signalement `pdf_repare` ne s'applique que si des pages ont été perdues (N < M) ; un PDF réparé dont toutes les pages ont un contenu est traité normalement, car de nombreux PDF réels sont réparés sans perte à l'ouverture ;
- `doc.subset_fonts()` est appliqué au PDF consultable dès qu'une page a été reconnue : il réduit aussi les polices d'origine non réduites, sans changer leur rendu ni le texte extrait (EX-29 et EX-31 vérifiés) ;
- un PDF réparé refuse parfois le nettoyage des objets inutilisés à l'enregistrement : il est alors enregistré sans nettoyage.

Constat : Tesseract est installé sur le poste de développement (`AppData\Local\Programs\Tesseract-OCR`, dans le `PATH`). L'outil ne l'utilise pas ; le test de EX-08 sur la conversion Markdown (jalon 6) le vérifiera sur ce poste même.

## Avant le jalon 5 : mémoire, CI Windows, PV-06 (b) et PV-08 (26/11/2026)

- Mémoire (EX-59) : cause de la croissance d'environ 55 Ko par page identifiée (résultats complets du moteur conservés jusqu'à la fin du fichier) et corrigée (résumé compact par page) ; nouveau test `tests/test_memoire_lot.py` montrant que la mémoire est rendue entre les fichiers d'un lot ; détail dans `docs/verifications.md`. Le seuil de EX-59 n'a pas été modifié.
- CI : à chaque envoi, moteur factice et moteur Windows réel en en-US (seuil de fonctionnement de 50 %, la qualité en français n'étant pas mesurable sans le module) ; chaque nuit, sur les étiquettes v* et à la demande, installation du module fr-FR, tests réels en français et lot mémoire de 20 fichiers de 500 pages.
- PV-06 (b) et PV-08 (a, b, c) levés avec les résultats de la CI (`docs/verifications.md`).

## Jalon 5 : moteurs OCR natifs (26/11/2026)

Fait :
- moteurs Windows (`Windows.Media.Ocr`, projection PyWinRT) et macOS (Apple Vision par `ocrmac`, niveau « accurate », français et anglais) derrière l'interface commune, choisis à l'exécution ; moteur factice pour les tests (EX-07, EX-26, EX-27) ; aucun moteur tiers (EX-08) ;
- langue et résolution au journal, réduction de résolution sous `MaxImageDimension` (EX-25), vérifiée avec le moteur Windows réel sur une page A0 ;
- `ocr-md verifier` : système, moteur et langues disponibles, dossiers du profil (EX-71 ; contrôle des raccourcis au jalon 9) ;
- moteur indisponible : fichiers à reconnaître en erreur avec le message de EX-71, autres fichiers traités ; code de retour 3 si aucun fichier n'a pu être traité faute de moteur, 1 sinon (EX-12, décision du commanditaire) ;
- tests de bout en bout avec le moteur réel (`tests/test_chaine_reelle.py`) : PDF consultables des fichiers 2, 3, 10 et 18 relus par `pdftotext`.

Vérification sur le poste de développement (module fr-FR, Windows 11) : 97,8 % à 100 % des mots de référence retrouvés par `pdftotext` dans les PDF consultables, page par page ; suite complète : 138 tests réussis, 4 sautés (propres à macOS).

CI du jalon 5 (run 45893116911), verte sur les quatre plateformes : PDF consultables relus par `pdftotext`, Apple Vision 95,6 % à 99,3 % (Mac Intel) et 98,5 % à 100 % (Apple Silicon) ; `Windows.Media.Ocr` en en-US 72,6 % à 93,2 % (passe courante, seuil de fonctionnement). Point d'attention : sur Mac Intel, la page 3 du fichier 2 est à 95,6 %, proche de l'objectif de 95 % (calque par ligne sous Vision).

Remarques :
- sous macOS, Vision ne fournit que des lignes : le calque est écrit ligne par ligne (les boîtes des mots sont estimées au prorata des caractères pour l'évaluation) ; la recherche et l'extraction sont exactes, la surbrillance de sélection d'un mot isolé est approximative (repli prévu par PV-06) ;
- `Windows.Media.Ocr` n'accepte qu'une langue par moteur : la langue secondaire n'est pas utilisée sous Windows.
- TM-04 (poste sans module français, puis installation par l'administrateur) reste un test manuel de recette.

## Jalon 6 : Markdown des PDF et des images (26/11/2026)

Fait :
- `markdown_pdf` : conversion par `pymupdf4llm.to_markdown` depuis le PDF consultable, par lots de 50 pages, sortie de la bibliothèque rendue silencieuse, `page_chunks=True`, en-têtes et pieds de page conservés, aucune image exportée, adaptateur `ocr_function` de l'outil (EX-08, EX-40 à EX-43) ;
- repères de page `<!-- page N -->` (variante « TEXTE DOUTEUX » prête pour le jalon 7), entourés de lignes vides, et mention « page sans texte exploitable » (EX-41) ;
- tableaux (EX-44) : tableau simple en Markdown ; tableau natif fusionné ou à double en-tête en HTML produit par l'outil (`colspan`, `rowspan`), toutes les valeurs des tableaux du fichier 6 (dont DPGF et cadre d'honoraires) restituées exactement ; repère « tableau reconnu par OCR » sur les pages reconnues ; `--tableaux md` et `--tableaux html` ;
- calque : chaque mot non final d'une ligne est suivi d'une espace réelle (sans elle, les cellules de tableau issues de l'OCR collaient les mots) ;
- PV-14 : moteur macOS réécrit avec appel direct de Vision et boîte de chaque mot ; mesure en CI ; résultats dans `docs/verifications.md`.

Constats sur PyMuPDF4LLM 1.28.2 (consignés aussi dans `docs/verifications.md`, PV-05) :
- en Markdown, l'extraction d'une cellule de tableau retire les espaces autour de chaque fragment de texte ; le calque écrivant un fragment par mot, les mots étaient collés (« MmeDurand »). Correctif ciblé : une cellule dont tout le texte est invisible (calque OCR) est extraite en texte simple. La version de la bibliothèque étant figée, le correctif est vérifié par les tests à chaque montée de version ;
- une page scannée qui porte aussi du texte visible (mention de dépôt d'une plateforme, fichier 19) n'est plus considérée par la bibliothèque comme une page OCR : l'image pleine page devient une « illustration » qui absorbe le calque, et le Markdown ne contenait que la mention. Repli de PV-05 appliqué aux seules pages reconnues : si le Markdown de la bibliothèque restitue moins de 90 % des mots du calque, ou s'il contient plus de 10 % de mots absents du calque, la page est reprise en texte simple, bloc par bloc, depuis le PDF consultable (journalisé) ;
- sur les tableaux scannés à cellules fusionnées, la bibliothèque coupe les cellules et les nombres (« Total | 40 0 | 00 » pour 40 000) : le même critère fait basculer ces pages en texte simple, précédé du repère « tableau reconnu par OCR » ; les montants restent intacts, la grille est perdue (pages 2 à 4 du fichier 6b) ;
- objectif de recouvrement de EX-40 (98 %) : tenu sur toutes les pages du jeu ; seuil de 90 % retenu pour une page dont un tableau OCR reste en Markdown (cas prévu par le CA de EX-40).

Tests : 149 réussis, 5 sautés sous Windows (module fr-FR du poste de développement).

CI du jalon 6 (run 45897735605), verte sur les quatre plateformes : 149 tests réussis sur les deux Mac, 148 sous Windows (en-US), 142 sous Linux. Pic mémoire 100 / 1 000 pages : Windows 57 / 71 Mo, Mac Intel 58 / 74 Mo, Mac Apple Silicon 68 / 84 Mo. PV-14 levé (voir `docs/verifications.md`).

## Avant le jalon 7 (26/11/2026)

- PV-14 validé par le commanditaire (boîtes Vision par défaut, prorata en repli) ; essai de recette TM-11 ajouté (recherche de montants dans Aperçu sur une DPGF scannée réelle).
- Correctif de PyMuPDF4LLM isolé dans `correctifs.py`, avec contrôle de version, journalisation et tests ; ticket prêt dans `docs/ticket-pymupdf4llm-espaces-cellules.md`.
- Ventilation du temps par page (rendu, reconnaissance, calque) au journal, débit global en fin de lot (EX-57).
- Rapport : nouvelle colonne `pages_texte_simple` (pages du Markdown reprises en texte simple), insérée après `motif_douteux` ; EX-82 mis à jour (15 colonnes). Un rapport existant à 14 colonnes n'est plus relu : les fichiers concernés sont retraités à la relance suivante.

## Jalon 7 : qualité du texte, front matter et avertissements (27/11/2026)

Fait :
- `qualite` : indicateurs de EX-36 (mots inconnus après normalisation des équivalences et des élisions, caractères aberrants, mots fragmentés, mélanges chiffres et lettres hors références et unités, densité) et de EX-35 (confiance moyenne pondérée et part de texte peu sûr sous Vision ; `aucun_texte_reconnu` sur une page non blanche) ; verdict par page, motifs au rapport, nombres seuls au journal ;
- calibrage (EX-76) : `tests/calibrage.py`, tableau dans `docs/calibrage.md` ; zéro erreur de verdict sur le jeu avec le moteur factice et avec `Windows.Media.Ocr` réel ; seuils par défaut fixés aux valeurs de marge maximale : mots inconnus 0,19, caractères aberrants 0,06, mots fragmentés 0,19, densité minimale 0,11 (les autres inchangés) ;
- pas d'OCR d'office sur une couche existante (EX-38) ; `--refaire-ocr` (pages douteuses), `--refaire-ocr=tout` et `--pages` (EX-39) : page remplacée dans la copie par son image rendue à `ocr_dpi` (JPEG qualité 90), reconnue puis réévaluée ;
- front matter (EX-46, section 11.1) conforme au schéma `schema/front-matter-v1.json`, champs dans l'ordre, chaînes libres entre guillemets et énumérations sans guillemets ; bloc d'avertissement (EX-47, paragraphes A, B et C) ; repères de page douteux (EX-41) ; métadonnées (EX-33) ; `_AVERTISSEMENTS.md` régénéré depuis le rapport après chaque fichier (EX-48), avec la commande de reprise pour chaque pièce douteuse ; cohérence des six emplacements vérifiée (EX-49) ;
- PDF réparé partiellement récupérable : reconstruit page par page à l'ouverture (sans quoi le PDF consultable ne se relisait pas) ; une page qui ne se recopie pas est rendue en image puis reconnue ;
- macOS : image transmise à Vision en niveaux de gris et PNG rapide (voir `docs/verifications.md`, temps par page) ;
- test mémoire de lot : seule une hausse de la mémoire entre fichiers est refusée (macOS rend la mémoire de façon différée : 180 puis 146 Mo sur Apple Silicon) ;
- tests : 168 réussis, 6 sautés sous Windows (fr-FR) ; verdicts vérifiés avec le moteur réel (fichier 5 page 2 douteuse, fichiers 2 et 18 sains).

Interprétations et points d'attention :
- seuils calibrés plus sévères que les valeurs de départ du cahier, sur un jeu synthétique très propre : risque de pages signalées à tort sur des documents réels ; recalibrage prévu en recette (TM-08) avec `tests/calibrage.py` ;
- PDF réparé : toutes ses pages sont douteuses ; le bloc d'avertissement ne contient que le paragraphe C (il ne cite pas de pages) ;
- les motifs de toutes les pages douteuses d'un document sont réunis (colonne `motif_douteux`, champ `motifs_douteux`) ;
- `_AVERTISSEMENTS.md` liste, en plus du modèle, la commande `--refaire-ocr` avec le chemin réel de chaque pièce douteuse (REC-04) ;
- `--pages` hors du document : pages ignorées et signalées au journal.

CI du jalon 7 (run 45945692381), verte sur les quatre plateformes (169 tests réussis sur chaque Mac, 166 sous Windows en en-US, 159 sous Linux). Temps de reconnaissance par page sous macOS : 1,48 s (Apple Silicon, moins 52 %) et 2,59 s (Intel, moins 27 %), taux de mots retrouvés inchangés. Mémoire du lot de 10 x 200 pages stable sur toutes les plateformes ; son niveau de départ a monté (160 à 233 Mo selon la plateforme) avec le chargement du lexique de 476 000 formes, une fois par processus.

## Point de reprise (27/11/2026, changement de session ; état à la fin du jalon 7, mis à jour par les rubriques suivantes)

### État exact

- Jalon 7 terminé, CI verte (run 45945692381 sur le commit `5eb26aa`, poussé). Le jalon 7 n'a pas encore été validé explicitement par le commanditaire.
- Commits locaux non poussés : `1fd4879` (résultats de CI du jalon 7, temps de reconnaissance sous macOS) et le commit qui ajoute cette rubrique. Ils partiront avec le jalon 8.
- Arbre de travail propre ; branche `main`, remote `origin` = `github.com/gie-novea/ocr-md` (public).
- Dernière question posée au commanditaire, sans réponse : « Je lance le jalon 8 (fichiers Office, classeur avec formules en cache) ? ».

### Décisions prises et non encore consignées plus haut

- Distribution (Q10) : la source de distribution est le dépôt GitHub `gie-novea/ocr-md` ; installation par uv depuis l'adresse Git. Cette adresse est celle affichée par `ocr-md --version` (obligation AGPL).
- Outil existant (EX-01) : `C:\Users\Thibaud\Desktop\Outils\Convertisseur MD`. Pour le jalon 8, en reprendre la lecture des classeurs (`data_only`, `read_only`) et des présentations (avec les notes).
- Envois vers le dépôt distant : autorisés depuis le premier passage de la CI ; l'usage est de pousser à chaque jalon. Toute autre action distante reste soumise à accord.
- Identité Git : auteur et committer de chaque commit `Thibaud PROST <311419768+pro-st@users.noreply.github.com>`, réglée par `user.email` local (pas global). L'adresse professionnelle ne doit apparaître dans aucun commit.
- kDrive : le commanditaire créera un dossier de test dédié et ajoutera une exception limitée à ce seul dossier dans `CLAUDE.md` et `settings.json`. D'ici là, ne rien lire sous `F:\`.
- Journal PV-02 : supprimé par le commanditaire ; ne jamais reproduire les chemins ni les noms qu'il contenait.
- Ticket PyMuPDF4LLM : le commanditaire le dépose lui-même ; ne rien publier sur le dépôt de PyMuPDF4LLM.
- PV-14 : pas de mesure supplémentaire demandée.

### Travaux demandés, faits mais non encore confirmés par le commanditaire

- Encadrement du correctif PyMuPDF4LLM (commit `b547ee9`, poussé, CI verte) :
  - module isolé `src/ocr_md/correctifs.py`, appliqué au lancement par `correctifs.appliquer()`, sans copie modifiée de la bibliothèque ;
  - n'agit que si la version installée est 1.28.2 ; sinon il n'est pas appliqué et la raison (`ETAT.raison`) est journalisée ;
  - `tests/test_correctifs.py` échoue si le défaut disparaît (correctif devenu inutile) ou si le correctif n'agit plus ;
  - texte du ticket, en anglais, avec exemple minimal reproductible : `docs/ticket-pymupdf4llm-espaces-cellules.md`.
- Colonne `pages_texte_simple` (commit `b547ee9`) : 15e colonne du rapport, après `motif_douteux` ; EX-82 mis à jour ; un rapport existant à 14 colonnes n'est plus relu (fichiers retraités à la relance).
- Ventilation du temps par page sous Mac et proposition d'optimisation : faite et mesurée (PNG en niveaux de gris, compression rapide) ; résultats dans `docs/verifications.md`.
- Essai de recette TM-11 ajouté au cahier.

### Travaux demandés et non faits

- Jalon 8 (voir prochaine étape).
- Jalon 9 :
  - signaler dans la fenêtre de fin et dans le rapport une sélection qui approche la limite de longueur de la ligne de commande Windows ;
  - vérifier que `uv python install` a réellement réussi (il peut afficher une erreur en réussissant).
- Jalon 10 : performance, guides, `LICENCES-TIERCES.md` généré, `TRACABILITE.md`, fiches de recette ; puis arrêt obligatoire de fin de v1.
- Essais manuels : PV-02 (SendTo, 200 éléments), PV-09 et PV-10 (dossier kDrive de test, à fournir).
- Questions ouvertes : Q14 (PC SODEB sous compte standard, versions de macOS du parc).

### Pièges et constats utiles

- PyMuPDF4LLM 1.28.2 :
  - les cellules de tableau perdent les espaces entre fragments : d'où une espace réelle après chaque mot non final du calque et le correctif de `correctifs.py` ;
  - une page scannée portant du texte visible voit son calque absorbé par l'« illustration » : repli en texte simple si le Markdown garde moins de 90 % des mots du calque ou contient plus de 10 % de mots absents du calque ; pages concernées dans `pages_texte_simple` ;
  - tableaux scannés fusionnés : nombres coupés, même repli ;
  - le HTML de la bibliothèque ne garde pas les fusions : l'outil produit lui-même le HTML des tableaux natifs fusionnés.
- Versions : PyMuPDF, pymupdf4llm et pymupdf-layout figés en 1.28.2 et onnxruntime en 1.23.2 pour garder le Mac Intel ; toute montée de version doit vérifier la publication macOS Intel et relancer `tests/test_correctifs.py`.
- Seuils de qualité : revenus aux valeurs du cahier avant le jalon 8 (voir la rubrique suivante) ; recalibrage en recette (TM-08) avec `tests/calibrage.py`.
- Mémoire : le lexique (476 000 formes) porte la mémoire de base à 160 à 233 Mo ; stable d'un fichier à l'autre. Ne pas assouplir EX-59 : corriger si la marge passe sous 20 %. Le test de lot ne refuse qu'une hausse (macOS rend la mémoire en différé).
- CI Windows : moteur réel en en-US à chaque envoi (seuil de fonctionnement 50 %) ; installation du module fr-FR (environ 15 min), tests réels en français et lot de 20 x 500 pages la nuit, sur les étiquettes `v*` et à la demande. Le module fr-FR reste vérifié sur le poste du commanditaire à chaque jalon.
- WinRT : attendre l'opération par `threading.Event`, pas par `asyncio` (qui ouvre des sockets, interdits pendant les tests).
- Noto Sans n'a pas de glyphe U+FFFD : caractères aberrants du jeu de test en cyrillique.
- openpyxl n'écrit pas de valeurs en cache : le classeur à formules du jalon 8 doit être écrit directement en XML.
- Écriture de code : éviter les heredocs Python avec échappements `\n` dans le shell ; utiliser les outils d'édition de fichiers.

### Prochaine étape : jalon 8 (fichiers Office, EX-45)

- Conversion .docx, .xlsx, .pptx par python-docx, openpyxl et python-pptx ; les traiteurs Office renvoient encore `TraiteurNonRealise(8, ...)`.
- Classeur de test (obligatoire) avec formules et valeurs en cache, XML écrit directement ; une formule sans valeur en cache s'écrit `[formule non calculée : =…]`, jamais une cellule vide.
- Repères `<!-- feuille N : "Nom" -->` et `<!-- diapositive N -->`, plafond `xlsx_lignes_max`, feuilles masquées signalées, notes des diapositives, front matter Office (`pages: null` pour docx et xlsx).
- En fin de jalon : tests verts, mise à jour de ce fichier, commit, envoi avec `1fd4879`, suivi de la CI.

## Avant le jalon 8 (27/11/2026)

Décisions du commanditaire : le calibrage sur un jeu synthétique très propre ne justifie pas d'abaisser les seuils ; plan du jalon 8 validé avec ajustements (voir la rubrique du jalon 8).

Fait :
- seuils (EX-36, EX-76) : pour chaque indicateur, écart entre la page saine la plus défavorable et la page dégradée la plus favorable (parmi celles que l'indicateur déclenche), consigné dans `docs/calibrage.md`. Valeur du cahier retenue quand elle tombe dans l'écart : mots inconnus 0,35, mots fragmentés 0,25, caractères aberrants 0,03 ; densité minimale : 0,2 hors de l'écart (un tableau sain clairsemé est à 0,164), milieu 0,108 retenu (0,11, inchangé) ; mélanges 0,10 et confiance 0,70 inchangés. Toujours zéro erreur de verdict avec le moteur factice et avec `Windows.Media.Ocr`. Calibrage définitif en recette (TM-08) ;
- `docs/calibrage.md` ne contient plus les messages de MuPDF (environ 130 lignes « MuPDF error » dues aux PDF réparés du jeu) : `tests/calibrage.py` les coupe ;
- correctif PyMuPDF4LLM : s'il n'est pas appliqué (version différente), le journal l'inscrit en avertissement et `ocr-md verifier` l'affiche (ligne « [!] Correctifs ») sans changer le code de retour ; test ajouté ;
- rapport : test qu'un rapport aux colonnes d'une version précédente n'est pas relu (fichiers retraités, rapport réécrit) ;
- lexique : déjà chargé à la première recherche d'un mot seulement ; test qu'un lot de PDF natifs ne le charge pas. La mémoire de départ plus haute du test de lot vient de ce que ce lot est fait de pages scannées, qui l'utilisent.

Tests : 171 réussis, 6 sautés sous Windows (fr-FR).

## Jalon 8 : fichiers Office (27/11/2026)

Décisions du commanditaire (27/11/2026), reportées dans le cahier (EX-45, 7.1, 11.3, 11.4, 11.6, EX-82) :
- .xlsx : virgule décimale, 12 chiffres significatifs (artefacts de virgule flottante retirés sans perte des centimes), pourcentage quand le format de la cellule contient « % », dates ISO, VRAI et FAUX, erreurs telles quelles ;
- .docx : révisions présentées dans leur état final, signalées avec le nombre de commentaires par une mention en tête du Markdown et par une nouvelle colonne du rapport, sans statut douteux ;
- zones de texte à leur point d'ancrage, sinon en fin de document avec un repère ; diapositive masquée convertie et signalée.

Fait :
- `markdown_office` (python-docx, openpyxl, python-pptx) et traiteur `traiteurs/office.py` : Markdown seul, front matter avec `moteur_ocr: aucun`, `pages: null` pour .docx et .xlsx, nombre de diapositives pour .pptx, statut `natif` ;
- .docx : titres (styles de titre, niveaux hiérarchiques), listes à puces et numérotées, tableaux (fusions horizontales et verticales, lignes d'en-tête répétées), notes de bas de page et de fin, révisions (insertions retenues, suppressions écartées), commentaires comptés, zones de texte à leur ancrage précédées de `<!-- zone de texte -->` (la variante VML de repli d'une forme moderne n'est pas lue, sinon le texte serait doublé) ;
- .xlsx : lecture en continu (lecture seule, valeurs en cache, seconde lecture des formules pour repérer celles sans valeur en cache), fusions lues dans le XML de la feuille, bords vides retirés, feuille vide signalée, troncature au-delà de `xlsx_lignes_max` avec le nombre de lignes de la feuille, feuilles masquées listées en fin de document ;
- .pptx : titres, textes dans l'ordre de lecture (formes groupées comprises), puces des zones de contenu, tableaux fusionnés, commentaires du présentateur, diapositive masquée signalée ;
- tableaux (EX-44) : l'unité de la règle 3 est le document .docx, la feuille ou la diapositive ;
- rapport : colonne `revisions_commentaires` (16 colonnes) ; un rapport à 15 colonnes n'est plus relu, les fichiers sont retraités à la relance ;
- fichier Office endommagé : `erreur` avec un message clair, détail au journal ;
- jeu de test : fichiers 7 et 9 enrichis, fichier 8 écrit directement en XML (formule avec et sans valeur en cache, fusions, pourcentages, artefacts, date, booléen, erreur, feuille masquée) ;
- tests : `tests/test_office.py` (32 tests, dont mémoire bornée sur un classeur de 60 000 lignes) ; suite complète : 203 réussis, 6 sautés sous Windows (fr-FR).

Ajout à valider (non demandé explicitement) : un .docx, .xlsx ou .pptx chiffré par mot de passe (conteneur CFB portant « EncryptedPackage ») reçoit le message « fichier Office protégé par mot de passe : l'enregistrer sans mot de passe dans son application, puis relancer », au lieu de « le contenu du fichier ne correspond pas à son extension ».

Interprétations :
- titres : le style « Titre » du document et « Titre 1 » donnent tous deux `#`, « Titre N » donne N dièses ;
- repère de feuille : N est le rang parmi les feuilles visibles (numérotation continue) ;
- zones de texte : le paragraphe d'ancrage est toujours connu dans le XML, y compris pour une zone flottante ; le repli en fin de document n'a pas eu à servir sur le jeu de test ;
- non repris : en-têtes et pieds de page des .docx, graphiques et SmartArt des .pptx, feuilles de graphique des .xlsx (non demandés par EX-45).

Reste à faire : envoi des commits locaux et suivi de la CI ; jalon 9.

## Après le jalon 8 : seuils par origine et PV-15 (27/11/2026)

Décisions du commanditaire : jalon 8 validé, y compris le message « fichier Office protégé par mot de passe » ; seuil des mots inconnus propre à l'origine du texte.

Fait :
- trois paramètres : `mots_inconnus_max_couche_existante` 0,35 (dans l'écart 0,000 à 0,383), `mots_inconnus_max_windows` 0,35 (aucune page dégradée du jeu lue par Windows n'a 40 mots évaluables : pas d'écart mesurable, valeur du cahier conservée), `mots_inconnus_max_vision` 0,165 (milieu de l'écart propre à Vision sur les deux Mac, 0,040 à 0,290) ; tout autre moteur (moteur factice) prend le seuil de Windows. EX-36, configuration et `docs/calibrage.md` mis à jour ;
- `tests/calibrage.py` : pages saines et dégradées tirées du manifeste, écarts par origine du texte. Avec cette méthode, l'écart des autres indicateurs est souvent sans objet (chaque page dégradée n'en éprouve que certains) ; leurs seuils restent ceux du 27/11/2026 ;
- CI : test mémoire du lot corrigé (pic comparé à la mémoire d'avant le fichier ; macOS rend la mémoire en différé) ; calibrage avec Apple Vision ajouté sous macOS ; CI verte sur les quatre plateformes (run 45980728997) ;
- PV-15 : essai de diagnostic de Vision (niveau, révision, confiance, correction linguistique), résultats et recommandation dans `docs/verifications.md`. Le niveau « accurate », révision 3, est bien appliqué sur Intel ; la confiance vaut 1,0 sur Intel quand la correction linguistique est active.

À décider avant le jalon 9 : correction linguistique de Vision (recommandation : la désactiver par défaut, après vérification en CI).

## Correction linguistique de Vision et fichier 21 (27/11/2026)

Décisions du commanditaire : correction linguistique de Vision désactivée après vérification en CI ; confiance 0,70 conservée ; pages moyennement dégradées ajoutées au jeu avant de figer les seuils ; PV-15 levé.

Fait :
- fichier 21 du jeu de test : trois pages lisibles en partie, avec montants (scan 150 dpi légèrement flou, tampon superposé au texte, photocopie de photocopie) ; vérité terrain du moteur factice tirée de la page sans tampon ;
- Vision : correction linguistique désactivée par défaut (EX-26 mis à jour), vérifiée en CI (EX-30 a, PV-14, calibrage) ;
- seuils de mots inconnus recalculés par origine avec le fichier 21 : couche existante 0,35, Windows 0,064, Vision 0,055 (milieux des écarts propres à chaque moteur ; détail et points d'attention dans `docs/calibrage.md`) ; EX-36 et 7.1 mis à jour ;
- tests : 204 réussis, 7 sautés sous Windows.

Point d'attention : les seuils de Windows et de Vision ont des marges étroites sur le jeu synthétique (Vision : 0,050 à 0,061) ; leur recalibrage est la priorité de la recette (TM-08), avec la confiance.

CI du 27/11/2026 (run 45991048588) : verte sous Windows, Linux et Mac Intel ; sur Apple Silicon, un seul échec, sans lien avec les seuils : `test_reproductible` comparait au octet près la taille du PDF chiffré du jeu, qui varie de quelques octets (chiffrement aléatoire) ; tolérance de 64 octets ajoutée. Calibrage avec Vision : aucune erreur de verdict sur les deux Mac avec le seuil de 0,055.

## Jalon 9 : interface, raccourcis, installation (27/11/2026)

Fait :
- suivi de la progression (`suivi.py`) : fichier en cours, rang sur le total, page en cours pendant l'OCR ; console avec `--sans-interface` (EX-17) ;
- fenêtre tkinter (`interface.py`, REC-02) : progression, bouton « Annuler » (arrêt après la page en cours ; fermer la fenêtre vaut annulation), puis fenêtre de fin avec les nombres de EX-16 recalculés depuis le rapport, les dossiers `_OCR` et un bouton « Ouvrir le dossier » ; elle ne se ferme pas seule s'il y a des fichiers signalés, en erreur ou annulés, ou un message (sinon après 20 s). Repli sans affichage : notification du système et `_EN_COURS.txt` dans le dossier `_OCR` pendant le lot ;
- fenêtre par défaut, y compris depuis un terminal ; `--sans-interface` pour la console ; `ocr-mdw` (lanceur sans console) montre aussi une erreur d'usage dans une notification ;
- raccourcis (`raccourcis.py`, EX-13, EX-15, EX-70) : « OCR - Rendre lisible (PDF) », « OCR - Convertir en Markdown », « OCR - Les deux » (préfixe de REC-01) ; Windows : `.lnk` dans SendTo vers `ocr-mdw.exe` (WScript.Shell par Windows PowerShell, PV-02) ; macOS : Actions rapides `.workflow` dans `~/Library/Services` (script shell, chemin absolu, `"$@"`), Finder prévenu par `pbs -update` ; recréation sans doublon ; suppression des trois entrées et d'elles seules ;
- `ocr-md verifier` contrôle aussi les raccourcis (présents et pointant vers l'installation courante ; « [!] » sans effet sur le code de retour) ; vérification complète au premier lancement après installation ou mise à jour, échecs montrés dans la fenêtre de fin (EX-71) ;
- sélection proche de la limite de la ligne de commande Windows (au-delà de 90 % de 32 767 caractères, mesurée par `GetCommandLineW`) : signalée dans la fenêtre de fin et dans le message de chaque ligne du rapport, sans changer le code de retour (décision du 26/11/2026) ;
- scripts `installation/` (EX-69, EX-72, EX-73) : installer, mettre à jour, désinstaller, pour Windows (`.cmd` qui lance le `.ps1` avec `-ExecutionPolicy Bypass`) et macOS (`.command`) ; idempotents, dans le profil, sans droits ; Python vérifié par `uv python find` (observation du jalon 0) ; désinstallation avec confirmation pour la configuration et proposition, non imposée, de retirer uv ; dossiers `_OCR` jamais touchés ;
- CI : installation réelle depuis l'archive GitHub du commit, seconde installation sans doublon, mise à jour et désinstallation, sous Windows et macOS ;
- tests : `tests/test_interface.py` (13 tests : fenêtre, annulation, fenêtre de fin maintenue ouverte, traitement réel avec fenêtre, repli, raccourcis réels dans un dossier temporaire, raccourci obsolète détecté, premier lancement, ligne de commande longue) ; suite complète : 217 réussis, 7 sautés sous Windows.

À valider (écart de mise en œuvre) :
- source de distribution : archive zip du dépôt GitHub (`https://github.com/gie-novea/ocr-md/archive/refs/heads/main.zip`) plutôt que l'adresse Git (`git+https://...`), car uv a besoin du programme Git pour une adresse Git, absent des postes ordinaires ; même dépôt, paramètre en tête de script (ou `OCR_MD_SOURCE`). Une étiquette de version (`archive/refs/tags/v1.0.0.zip`) pourra remplacer `main` à la livraison.

Reste à faire (recette) : TM-01 à TM-03 sur postes réels (clic droit, Windows 11 « Afficher d'autres options », Finder et Gatekeeper pour les `.command` téléchargés, icône dans le Dock), essai à 200 éléments (PV-02).

CI du jalon 9 (run 45997091630, commit 56ca92a), verte sur les quatre plateformes : 215 tests réussis sous Windows, 219 sur chaque Mac, 201 sous Linux. Installation réelle depuis l'archive GitHub du commit, seconde installation sans doublon, mise à jour et désinstallation réussies sous Windows, macOS Apple Silicon et macOS Intel. Calibrage avec Vision : aucune erreur de verdict sur les deux Mac. Deux corrections en cours de CI : test de la fenêtre rendu indépendant des délais (Mac Intel lent) ; objets tkinter libérés dans le fil principal avant le lancement du fil de traitement (sinon plantage de Tcl quand plusieurs fenêtres se succèdent dans un même processus, cas des tests).

Prochaine étape : jalon 10 (performance, guides, `LICENCES-TIERCES.md` et `TRACABILITE.md` générés, fiches de recette), puis arrêt obligatoire de fin de v1.

## Avant le jalon 10 : indicateur qualite_image (27/11/2026)

Décisions du commanditaire : jalon 9 validé ; source par l'archive GitHub d'une étiquette de version (v1.0.0) ; adresses github.com et codeload.github.com au guide administrateur ; seuils lexicaux limités à la dégradation grossière (couche existante 0,35, Windows 0,35, Vision 0,21) ; nouvel indicateur `qualite_image` calibré au milieu des écarts ; installation macOS principale par une ligne Terminal.

Fait :
- `qualite_image` (EX-35) : mesuré sur l'image transmise au moteur, avant l'OCR (Pillow, histogramme) : résolution effective (calculée sur l'aire, indépendante de la rotation), part de gris du trait (netteté), contraste, bruit du fond ; motif `image_faible_qualite`, causes en clair au journal et dans le message du rapport ; schéma du front matter, EX-35, EX-36 et 11.1 mis à jour ;
- calibrage étendu aux fichiers images (fichier 10) ; seuils : résolution 250 dpi, part de gris 0,50, contraste 183, bruit 3,75 ; aucune erreur de verdict sur 33 pages avec le moteur factice et avec Windows ; CI : verdicts de Vision vérifiés (fichier 21 douteux par l'image, fichiers 2 et 18 sains) ;
- tests : mesures et causes sur images construites, fichier 21 signalé avec ses causes et le paragraphe B, verdicts du moteur réel étendus au fichier 21.

Écarts et points d'attention (consignés dans `docs/calibrage.md`) :
- netteté : la variance du laplacien demandée a été mesurée mais ne sépare pas les pages du jeu (le bruit la gonfle ; les pages peu encrées se confondent avec les pages floues) ; remplacée par la part de gris du trait ;
- contraste : écart brut dégénéré (pages saines synthétiques toutes à 255, milieu 254,5) ; seuil pris entre les pages saines et la page illisible (183), dégradation grossière seulement ;
- résolution : le seuil de 250 dpi signale les scans à 200 dpi, réglage courant des copieurs ; à vérifier en priorité en recette.

## Jalon 10 : performance, guides, licences, recette (27/11/2026)

Fait :
- `tests/perf/lot_type.py` (EX-58) : lot type synthétique (50 plis, 500 pages dont 300 scannées à 300 dpi), traitement, relance, relevé JSON ; sur le PC de développement (Windows 11, moteur réel fr-FR) : 2 min 10 s, 231 pages par minute, relance 0,4 s, 413 Mo ; objectifs tenus. Relevés des Mac : passe complète de la CI (étape ajoutée) ;
- guides utilisateur Windows et macOS (une page, cinq emplacements de capture ; installation macOS par une ligne Terminal, secours par double-clic et « clic droit, puis Ouvrir ») ; EX-79 adapté ;
- guide administrateur : prérequis, installation, mise à jour, désinstallation, adresses réseau (astral.sh, github.com, codeload.github.com, objects et release-assets.githubusercontent.com, pypi.org, files.pythonhosted.org), emplacements, tableau des paramètres généré, calibrage, diagnostic, chaque message de l'outil avec sa cause et son remède, licence, vérifications, performance et poids ;
- `docs/recette-manuelle.md` : fiches TM-01 à TM-11 à cocher ;
- `outils/documentation.py` génère le tableau des paramètres, `tests/TRACABILITE.md`, `LICENCES-TIERCES.md` (depuis `uv.lock`, toutes plateformes : aucune licence inconnue ni incompatible avec l'AGPL-3.0 ; PyMuPDF Layout est sous la même double licence AGPL ou commerciale que PyMuPDF) et `docs/specification-front-matter.md` (section 11 du cahier) ; `outils/messages.py` extrait les 40 messages de l'outil ;
- `tests/test_livrables.py` : arborescence (EX-77), documents générés à jour, traçabilité complète (EX-75), licences (EX-78), messages présents dans le guide (EX-80), guides (EX-79), CHANGELOG (EX-81), script de performance (EX-58) ;
- scripts d'installation pointés sur l'étiquette v1.0.0 ; README réécrit ; CHANGELOG : écarts au cahier des charges et recommandations non suivies ;
- tests : 227 réussis, 8 sautés sous Windows.

Reste à faire à la livraison (actions du commanditaire ou à autoriser) : passer la version à 1.0.0 (`pyproject.toml`, `src/ocr_md/__init__.py`, CHANGELOG), créer et envoyer l'étiquette `v1.0.0` (les scripts et les guides la désignent) ; recette TM-01 à TM-11 ; captures des guides.

CI du jalon 10 (passe complète, run 46013581544), verte sur les quatre plateformes : 228 tests réussis sous Windows (fr-FR), 230 sur chaque Mac, 212 sous Linux ; Vision : aucune erreur de verdict sur 33 pages. Lot type (EX-58), objectifs tenus partout : Windows Server 1 min 40 s (300 pages par minute, 404 Mo) ; Mac Apple Silicon 8 min 36 s (58 pages par minute, 714 Mo) ; Mac Intel 13 min 55 s (36 pages par minute, 530 Mo) ; relance sous 0,3 s. Poids de l'installation : 340 à 410 Mo dans le profil. Lot mémoire de 20 fichiers de 500 pages : stable. Correction en cours de CI : l'inventaire des licences dépend des métadonnées installées sur la plateforme ; il est généré sous Windows et, ailleurs, seules ses listes de paquets et de versions sont vérifiées.

## Fin de la v1 : arrêt obligatoire (27/11/2026)

Les jalons 0 à 10 sont réalisés ; la CI est verte sur Windows, macOS Apple Silicon et Intel, Linux. Reste, hors du périmètre de Claude Code ou à autoriser :
- livraison : version 1.0.0 dans `pyproject.toml`, `src/ocr_md/__init__.py` et le CHANGELOG, puis étiquette `v1.0.0` créée et envoyée (les scripts et les guides la désignent) ;
- recette TM-01 à TM-11 par le référent (`docs/recette-manuelle.md`), dont le recalibrage des seuils sur documents réels (TM-08) et les captures des guides ;
- points à vérifier ouverts : PV-01 (poste de la SODEB), PV-02 (200 éléments, Finder), PV-08 d (versions de macOS du parc), PV-09 et PV-10 (dossier kDrive de test) ; question Q14.

## Version candidate 1.0.0rc1 (27/11/2026)

v1 validée par le commanditaire ; pas de 1.0.0 avant la recette et le recalibrage.

Fait :
- version `1.0.0rc1` (`pyproject.toml`, `src/ocr_md/__init__.py`, `uv.lock`) ; CHANGELOG titré « version candidate pour la recette » ; le test du journal lit la version du paquet au lieu d'une valeur figée ;
- étiquette `v1.0.0-rc1` (commit f5379ae), publiée sur GitHub en « pre-release » : https://github.com/gie-novea/ocr-md/releases/tag/v1.0.0-rc1 ; notes : CHANGELOG et points de recette ouverts (TM-08, PV-01, PV-02, PV-08 d, PV-09, PV-10, Q14) ;
- étiquette installée : paramètre unique en tête de `installation/commun-windows.ps1` (`$Etiquette`) et de `installation/commun-macos.sh` (`ETIQUETTE`) ; guides, guide de recette (TM-01) et README désignent `v1.0.0-rc1` ;
- guide administrateur, section 4 : procédure « Passer d'une version candidate à la version finale » (version, seuils recalibrés, CHANGELOG, étiquette dans les scripts, guides et README, étiquette et publication sans « pre-release », mise à jour des postes de recette) ; une rc2 suit les mêmes étapes ;
- TM-08 : mesure du temps et de la mémoire de pointe sur un vrai Mac (comparée aux relevés de la CI) et question sur la mémoire vive des Mac du parc (8 Go ou plus) ;
- nouveau flux de CI `installation-etiquette.yml` (à chaque étiquette `v*` et à la demande) : sur des machines sans uv, installe depuis l'archive de l'étiquette, vérifie la version et les trois raccourcis, puis désinstalle. Sous macOS, la ligne d'installation est lue dans le guide et exécutée telle quelle ; sous Windows, l'archive est extraite et `installer-windows.cmd` est lancé par `cmd.exe`, comme un double-clic.

Vérification de l'installation depuis l'étiquette :
- macOS Apple Silicon et Intel : la ligne du guide installe ocr-md 1.0.0rc1 (uv installé depuis astral.sh), trois Actions rapides, désinstallation propre ;
- Windows : premier essai en échec, les scripts ayant été lancés depuis PowerShell 7 : l'installateur de uv, exécuté par Windows PowerShell 5.1, héritait de `PSModulePath` et ne chargeait pas `Microsoft.PowerShell.Security`. Ce cas ne se produit pas par double-clic depuis l'Explorateur, mais peut se produire si un administrateur lance le `.cmd` depuis PowerShell 7. Correctif (commit abedb8c, sur main, hors de l'étiquette rc1) : les trois `.cmd` vident `PSModulePath` avant d'appeler `powershell.exe`. Second essai (run 46025260229), rc1 lancée par `cmd.exe` : installation de ocr-md 1.0.0rc1, trois raccourcis « Envoyer vers », désinstallation propre ;
- passe complète des tests sur l'étiquette (run 46024178669), verte : 228 réussis sous Windows, 230 sur chaque Mac, 212 sous Linux ; Vision : aucune erreur de verdict sur 33 pages.

Écart : aucun nouveau. Le correctif `PSModulePath` partira avec la prochaine étiquette (rc2 ou 1.0.0) ; l'étiquette publiée n'a pas été réécrite.

Reste à faire : recette TM-01 à TM-11 depuis v1.0.0-rc1 (recalibrage TM-08, captures des guides) ; PV-01, PV-02, PV-08 d, PV-09, PV-10 ; Q14 ; puis 1.0.0 selon la procédure du guide administrateur.

## Retour de recette et préparation de la rc2 (27/11/2026)

Retour du commanditaire sur un lot réel (507 fichiers, environ 4 000 pages, 700 pages reconnues) : robustesse très bonne, signalement inutilisable. Aucun nom ni chemin réel n'est repris dans le dépôt.

Fait :
- `qualite_image` : nouvelle règle (EX-35). L'image médiocre est une information secondaire (champ `qualite_image` du front matter, colonne du rapport, sans bloc d'avertissement). L'image seule ne rend la page douteuse que sous `image_resolution_severe_dpi` (120). Sinon, il faut aussi un texte limite : `mots_inconnus_limite_windows` (0,10) ou `mots_inconnus_limite_vision` (0,055), sur au moins 40 mots évaluables. Résolution médiocre sous 200 dpi au lieu de 250. Règle commune à l'outil et à `tests/calibrage.py` (`qualite.verdict_image`). Jeu de test : 0 erreur de verdict avec le moteur factice et `Windows.Media.Ocr` sur ce poste ; Vision à confirmer par la CI ;
- `tests/recalibrage.py` : `gabarit` (échantillon de pages tiré du journal, CSV `fichier;page;verdict`) et `calibrer` (seuils de l'image et du texte qui minimisent les erreurs par rapport au jugement, descente par paramètre puis par paires, extrait TOML) ; gabarit vide `docs/gabarit-verite-terrain.csv` ; procédure au guide administrateur (section 9) et en TM-08 ;
- archives .zip (nouvelle exigence EX-83) : extraction dans un dossier de travail du profil, sorties dans `_OCR/…/nom.zip/…`, garde-fous (taille bornée et contrôlée pendant l'extraction, un niveau d'imbrication, noms cp850, chemins neutralisés, chiffrement), relance comparée à la date de l'archive, commande de `_AVERTISSEMENTS.md` pointant l'archive ; fichier 22 du jeu de test ; le .zip factice du fichier 11 devient un .rar ;
- .xlsm lu comme un .xlsx (fichier 8b du jeu de test) ;
- PDF endommagé : récupération des pages par pypdf (nouvelle dépendance, licence BSD) avant de conclure à l'erreur ; le fichier est alors signalé `pdf_repare` ;
- fenêtre de fin et journal : signalés et erreurs comptés d'après le statut des lignes, y compris les fichiers ignorés car à jour (EX-16) ;
- performance des PDF natifs, mesurée sur ce poste (36 pages synthétiques) : texte seul, 3,6 s, dont 3,5 s pour le modèle de mise en page (une analyse par page, inévitable sans changer de voie de conversion : la voie classique de PyMuPDF4LLM, sans modèle, n'est pas plus rapide sur ces pages) ; pages à tableaux fusionnés, 12,9 s, car `find_tables` relançait le modèle sur chaque page à tableau. Correctif : détection des tableaux natifs sans le modèle (mêmes tableaux et mêmes fusions sur le jeu de test), 7,7 s (moins 40 %). Le fichier de recette (28,6 s pour 36 pages) n'a pas été lu ici : `tests/perf/ventiler.py FICHIER.pdf` en donne la ventilation sur le poste du référent, sans afficher de texte ;
- cahier des charges mis à jour (EX-16, EX-18, EX-19, EX-21, EX-35, EX-76, EX-82, EX-83, sections 7.1 et 11.1) ; guide administrateur (messages, recalibrage), guides utilisateur (archives), `calibrage.md`, TM-08, CHANGELOG ; version 1.0.0rc2 dans le paquet.

Points tranchés ou proposés, à confirmer par le commanditaire :
- règle « image médiocre et texte limite » et ses seuils de départ (proposition de Claude Code), à recalibrer sur la vérité terrain ;
- seuil limite de Vision 0,055 : valeur refusée comme seuil général, retenue parce qu'elle ne joue que sur une image médiocre ;
- archives : extraction brute dans un dossier de travail du profil (supprimé ensuite), seules les sorties étant dans `_OCR/…/nom.zip/…` ; une archive incluse dans une archive est extraite, la suivante non ;
- tableaux natifs détectés sans le modèle de mise en page (optimisation appliquée, réversible).

Reste à faire :
- vérité terrain du commanditaire (une vingtaine de pages), puis recalibrage par `tests/recalibrage.py` et report des seuils ;
- étiquette `v1.0.0-rc2` après ce retour : `$Etiquette`, `ETIQUETTE`, guides, README et TM-01 à passer à rc2 (procédure du guide administrateur, section 4) ;
- ventilation du temps sur le fichier de recette de 36 pages (`tests/perf/ventiler.py`), pour confirmer la cause ;
- recette TM-01 à TM-11, PV-01, PV-02, PV-08 d, PV-09, PV-10, Q14.

Écarts au cahier des charges : aucun nouveau (cahier mis à jour).

### Ajouts demandés pour la rc2 (27/11/2026, suite)

- Version des règles (EX-52) : constante `VERSION_REGLES` (2 pour la rc2, 1 pour la rc1), colonne `version_regles` du rapport (18 colonnes) et champ du front matter. Un fichier dont la ligne porte une autre version, ou aucune, est retraité à la relance ; un changement de version de l'outil seul ne déclenche rien. Un rapport d'une version antérieure est désormais relu (colonnes connues), au lieu d'être ignoré : ses fichiers sont retraités, ses autres lignes conservées.
- Repère léger (section 11.4) : `<!-- page N : OCR sur image médiocre (150 dpi) ; vérifier chiffres et références sur l'original -->` pour une page reconnue sur une image médiocre et non douteuse ; causes abrégées : résolution, `flou`, `bruit`, `contraste faible`.
- Archive inchangée (EX-83) : état des archives extraites dans `_OCR/.ocr-md-archives.json` (taille, date, version des règles, lignes du contenu) ; archive de même taille, même date et mêmes règles, dont le contenu est à jour pour la sortie demandée : ignorée en bloc, sans extraction.
- Détection des tableaux sans le modèle de mise en page : acceptée par le commanditaire, à vérifier sur un lot d'offres réel.
- Correction trouvée en passant : `ocr-md --version` affichait « Code source : à définir » ; il affiche https://github.com/gie-novea/ocr-md (EX-78).

### Doublons d'un lot (28/11/2026)

Défaut constaté en recette : une archive .zip qui reproduit un dossier du lot faisait tout traiter deux fois.

Fait :
- nouvelle exigence EX-84 : empreinte SHA-256 de chaque fichier pris en charge, calculée après les contrôles préalables ; un fichier identique à un fichier déjà retenu du même dossier `_OCR` n'est pas retraité. Statut `doublon`, colonne `doublon_de` (chemin du fichier retenu) et colonne `sha256` du rapport (20 colonnes), message « contenu identique à CHEMIN : non retraité », aucune sortie (celles d'un traitement précédent sont supprimées) ;
- ordre de rétention : les fichiers hors archive passent avant le contenu des archives, de sorte que les fichiers du dossier sont convertis et ceux de l'archive sont les doublons. Un fichier en erreur, non pris en charge ou doublon n'est jamais retenu ;
- relance : un fichier à jour dont l'empreinte (lue au rapport, sans relire la source) est déjà retenue devient doublon ; un doublon est relu et reste `ignore_a_jour` tant que son fichier retenu existe avec la même empreinte. Une archive inchangée reste ignorée en bloc si ses doublons et ses fichiers retenus restent valables ;
- `_AVERTISSEMENTS.md` : rubrique « Doublons » (pièce, pièce identique), champ `pieces_doublons`, quatrième élément de l'encadré ; fenêtre de fin : ligne « Fichiers en double dans le lot, non retraités » ; bilan du journal : nombre `doublons` ;
- `tests/recalibrage.py` : doublons exclus de l'échantillon du gabarit ; au calcul, jugement d'une copie reporté sur le fichier retenu et compté une fois. Reconnaissance par le rapport (statut, empreinte) et, pour un journal antérieur à la détection (cas du lot de recette traité par la rc2), par des mesures identiques sur toutes les pages ;
- version des règles 3 : un dossier traité par la rc2 est retraité à la relance, ce qui y détecte les doublons ;
- fichier 23 du jeu de test (dossier `Candidatures`, copie interne, archive `Candidatures.zip`) et `tests/test_doublons.py` ; cahier (EX-16, EX-23, EX-48, EX-52, EX-76, EX-82, EX-84, sections 7.1, 8.1 et 11.5), guides, TM-08, CHANGELOG.

Points tranchés par Claude Code, à confirmer par le commanditaire :
- périmètre du lot : les fichiers d'un même dossier `_OCR` (un rapport commun). Deux éléments de parents différents, sélectionnés ensemble, ne sont pas comparés entre eux : le chemin du fichier retenu serait relatif à un autre rapport ;
- fichier retenu : le premier hors archive dans l'ordre alphabétique des chemins, puis le premier des archives. Dans un même dossier, « Offre - copie.pdf » précède « Offre.pdf » et serait donc retenu ;
- une archive .zip identique à une autre n'est pas elle-même marquée doublon : elle est extraite et chacun de ses fichiers devient doublon (coût d'extraction seul, aucun retraitement) ;
- le gabarit de vérité terrain en cours de remplissage reste utilisable : un jugement porté sur une copie est reporté sur le fichier retenu.

Reste à faire : inchangé (vérité terrain, recalibrage, étiquette `v1.0.0-rc2`).

Écarts au cahier des charges : aucun (cahier mis à jour).

### Corrections de l'OCR après la vérité terrain (28/11/2026)

Vérité terrain reçue ; recalibrage des seuils différé à la demande du commanditaire, trois défauts de l'OCR passant avant. Aucun nom ni chemin réel n'est repris dans le dépôt.

Fait :
- orientation (EX-25) : une page reconnue qui donne moins de 15 mots connus (`orientation_mots_connus_min`) alors que son image est dense (au moins 2 % de pixels sombres, `orientation_encre_min`) est reconnue de nouveau après rotation de 90, 180 et 270 degrés ; l'orientation retenue est celle qui donne le plus de mots connus du lexique, puis la meilleure confiance (Vision). Les mots connus, et non les mots reconnus, départagent les sens : sur le fichier 24, Windows lit 1, 7, 0 et 75 mots connus selon le sens. Boîtes ramenées dans l'image d'origine, calque écrit dans le sens du texte (page non tournée), Markdown de repli lu dans ce sens ; essais et rotation retenue journalisés ;
- pages mixtes (EX-30) : mots reconnus dont la boîte est couverte à 50 % au moins (`recouvrement_natif_min`) par un mot du texte natif de la page écartés avant le calque ; qualité mesurée sur le texte restant. Sur le fichier 25 : 15 mots écartés avec le moteur factice, 17 avec Windows ; titre et mention présents une seule fois ;
- PV-16 (essai avant le code) : seconde passe à 400 puis 600 dpi sans gain net sur des scans bitonaux synthétiques (au mieux 2,4 points de mots retrouvés, jusqu'à 21 points perdus, 39 % et 123 % de temps en plus) ; codée, désactivée par défaut (`seconde_passe_dpi_max` à 0). Détail dans `docs/verifications.md` ;
- confusions de chiffres (EX-36) : `1O0`, `3OO`, `2O24`, `100l`, `N0`, `rn2` comptés dans `taux_melange_chiffres_lettres`, même s'ils ressemblent à une référence ou à un nombre suivi d'une unité ; texte jamais corrigé ;
- repère `texte issu d'OCR` (section 11.4) sur toute page non douteuse dont le texte vient d'une reconnaissance, la variante « image médiocre » primant ;
- doublons par SHA-256 : déjà livrés (EX-84, commit précédent) ;
- version des règles 4 ; fichiers 24 et 25 du jeu de test ; `tests/test_ocr_recette.py` ; cahier (EX-24, EX-25, EX-30, EX-36, EX-41, PV-16, sections 7.1 et 11.4), CHANGELOG.

Points tranchés par Claude Code, à confirmer par le commanditaire :
- « mots reconnus » de la consigne d'orientation compris comme mots connus du lexique ; seuils de déclenchement 15 mots connus et 2 % d'encre (proposition) ;
- recouvrement : part de la boîte du mot reconnu couverte par les mots natifs, seuil 0,5 ;
- critère de la seconde passe : le plus de mots connus, puis la meilleure confiance ; passe initiale gardée à égalité ;
- repère « texte issu d'OCR » posé aussi sur les pages à couche OCR de l'expéditeur jugées bonnes (texte issu d'OCR lui aussi).

Reste à faire : mesure de PV-16 sous Apple Vision ; retraitement local du lot de recette et liste des pages de l'échantillon dont le texte a changé ; recalibrage ; étiquette `v1.0.0-rc2`.

Écarts au cahier des charges : aucun (cahier mis à jour).

### Suite de la recette du 28/11/2026

- Fichiers de recette hors du dépôt : `verite-terrain*.csv` et `*-remplie.csv` ignorés par Git (le gabarit vide de `docs/` reste suivi) ; aucun fichier de recette n'a jamais été suivi (historique vérifié).
- `tests/recette/pages_changees.py` : empreintes du texte des pages de l'échantillon avant et après un retraitement, liste des pages changées, sans afficher de texte ; test `tests/test_pages_changees.py`.
- Journal : par fichier, pages où l'orientation a été essayée et où une rotation a été retenue ; en fin de lot, les deux totaux.
- Choix confirmés par le commanditaire : seuil d'orientation (15 mots connus, 2 % de pixels sombres) ; repère « texte issu d'OCR » aussi sur les couches d'expéditeur jugées bonnes.
- PV-16, essai complémentaire du lissage (flou gaussien de 1 pixel) : défavorable (moins 5,3 points en moyenne, jusqu'à moins 32 points sur les petits corps), non retenu.
- CI du Mac Intel (run 46148540429) : annulation non due à un réglage `concurrency` (le workflow n'en a pas) ni à l'envoi suivant (la passe réduite du même commit est verte sur ce Mac) ; cause non visible dans le journal (« The operation was canceled. » juste après le test PV-14), sans doute du côté de l'exécuteur GitHub. Aucun changement de la CI.

### Retraitement de la rc2 (règles 4) : corrections (28/11/2026)

Retour du commanditaire : 162 pages douteuses sur 796 pages OCR (contre 610 sur 700), 514 doublons écartés, 83 pages redressées. Trois points traités ; aucun nom ni chemin réel n'est repris dans le dépôt.

Fait :
- champ de formulaire sans nom : cause établie sur un PDF synthétique. Ce n'est pas la lecture des signatures : PyMuPDF4LLM remet chaque page tournée à l'endroit (`remove_rotation`), ce qui réécrit et valide chaque champ de la page ; un champ AcroForm sans `/T` lève « field name missing ». Avant la conversion, ces champs reçoivent un nom provisoire dans une copie en mémoire (PDF consultable inchangé). Constaté au passage : une page native au texte couché était rendue vide par la bibliothèque ; elle est reprise en texte simple. Fichier 26 du jeu de test ;
- PDF endommagé : essai isolé (`essais/recuperation/`, détail dans `docs/verifications.md`) sur huit endommagements synthétiques. La reconstruction de l'arbre des pages (objets page rattachés à un nouvel arbre, MuPDF seul) fait au moins aussi bien que MuPDF, pypdf et pikepdf partout, et seule elle récupère un catalogue ou un arbre des pages détruit. Codée, sans dépendance nouvelle ; tentée avec pypdf, la meilleure est gardée. Fichier 13c du jeu de test. Le fichier réel n'a pas été examiné : s'il reste en erreur, son endommagement est d'une autre nature (objets page perdus, par exemple) ;
- doublons des fichiers en erreur : empreinte calculée avant l'ouverture (et après un contrôle de signature en échec), inscrite au rapport ; un fichier en erreur est retenu, sa copie identique est un doublon ;
- texte partiel : mesure seulement (part d'encre de l'image reconnue, caractères reconnus par cm² d'encre), journalisée par page et relue par `tests/recalibrage.py`, qui en donne la répartition par jugement. Aucun verdict n'en dépend ;
- version des règles 5 ; `tests/test_recette_rc2.py` ; cahier (EX-21, EX-35, EX-40, EX-84, section 7.1), guide administrateur, CHANGELOG.

Points tranchés par Claude Code, à confirmer par le commanditaire :
- pikepdf non ajouté (aucun gain à l'essai) ;
- ordre des pages reconstruites : celui des numéros d'objet (ordre non garanti, dit dans le message) ;
- un fichier en erreur n'est retenu que si son empreinte a été calculée : pas pour un fichier non disponible localement ou illisible ;
- mesure du texte partiel : caractères reconnus par cm² d'encre (pixels sous 128 de l'image en niveaux de gris rapportés à la surface de la page). Sur une page mixte, l'encre du texte natif compte alors que ses mots sont écartés : le rendement y est sous-estimé.

Reste à faire : vérité terrain des formulaires redressés, puis seuil et motif `texte_partiel` ; recalibrage ; étiquette `v1.0.0-rc2`.

Écarts au cahier des charges : aucun (cahier mis à jour).

### rc3 : vérité terrain n° 2 (28/11/2026)

Vérité terrain n° 2 reçue (12 pages jugées ; orientation correcte sur les 6 pages redressées). Le compte rendu annoncé n'est pas arrivé : les constats sont tirés du CSV rempli, lu sur le poste sans rien en recopier. Le rapport du lot porte les règles 4 : le point « field name missing » relevé à ce retraitement était déjà corrigé dans le commit précédent (règles 5, fichier 26, test `test_champ_sans_nom_sur_page_tournee`). CI de ce commit verte sur les quatre systèmes.

Fait :
- contrôle des identifiants et des montants (EX-36) : module `identifiants.py` ; SIREN et RCS, SIRET (mot clé ou forme groupée), IBAN FR, TVA FR, montants ; motif `identifiant_invalide`, repère dans le Markdown après l'identifiant, journal sans numéro ; aucune fausse alerte sur le jeu de test ; sur des pages synthétiques lues par `Windows.Media.Ocr`, le capital « 10 OOO,OO Euros » est bien signalé ;
- `texte_partiel` (EX-35) : rendement de l'encre (caractères reconnus par cm² d'encre) inférieur à 15 sur une page d'au moins 2 % d'encre. Calibré sur la vérité terrain n° 2 : pages mauvaises 6,4, 7,8 et 11,7 ; pages correctes 27,9, 30,0 et 33,3 (rendement déduit du journal des règles 4 : densité divisée par la part d'encre journalisée à l'essai d'orientation). Verdicts recalculés : lignes 2 à 4 douteuses, lignes 1, 5 et 6 bonnes. Sur le lot, 73 des 105 pages bonnes à encre connue basculent (groupe des formulaires peu lus) ; les autres pages seront mesurées au retraitement ;
- Markdown (EX-40) : répétitions non reproduites sur cinq mises en page synthétiques (moteur factice et Windows) ; collage de mots reproduit avec les deux moteurs. Garde-fou : une page reconnue dont le Markdown répète ou colle des mots absents du calque est reprise en texte simple ; aucune page du jeu de test touchée ; défaut simulé dans le test ;
- limites connues de la v1 (chiffres sous tampons, signatures et cachets ; manuscrit) : cahier (section 8.1), guide administrateur, guides utilisateur ;
- version des règles 6 ; fichiers 27 et 28 du jeu de test ; `tests/test_rc3.py`.

Points tranchés par Claude Code, à confirmer par le commanditaire :
- SIREN contrôlé seulement après « SIREN » ou « RCS », SIRET après « SIRET » ou sous forme groupée : une suite de 9 chiffres sans mot clé n'est pas contrôlée (fausses alertes) ;
- montant : nombre suivi de « € », « EUR » ou « euros » ; un mot de tête fait de I ou l (« Il 100 € ») n'en fait pas partie ;
- seuil `texte_partiel` à 15, avec une marge au-dessus des pages mauvaises (aucune page jugée entre 11,7 et 27,9) ;
- repli en texte simple dès un mot répété ou collé ; la structure d'un tableau reconnu est alors perdue (repère de tableau OCR conservé).

Reste à faire : retraitement du lot par le commanditaire (règles 6), puis mesure du nombre de pages basculées par `texte_partiel` et `identifiant_invalide` ; étiquette `v1.0.0-rc3` si tout est vert.

Écarts au cahier des charges : aucun (cahier mis à jour).

### rc3 : retraitement du 29/11/2026 (règles 6) et décisions

Retraitement du lot de recette par le commanditaire : 840 pages OCR, 340 douteuses (40,5 %) ; motifs : texte_partiel 172, image_faible_qualite 150, identifiant_invalide 92, densite_anormale 55, aucun_texte_reconnu 36, taux_mots_inconnus 24, taux_mots_fragmentes 2 ; pages basculées par ce seul motif : texte_partiel 84, identifiant_invalide 46 ; une erreur (« field name missing », champ sans nom hors dictionnaire AcroForm : correction de la rc2 incomplète, corrigée). Remonter le seuil de texte_partiel augmente le nombre de pages douteuses (seuil 20 : 41,3 %) ; même désactivé, 30,5 %. La rc3 n'est pas publiée.

Décisions du commanditaire (29/11/2026) : critère des 30 % abandonné ; texte_partiel conservé (seuil 15) ; identifiant_invalide ne rend plus la page douteuse (repère local, colonne `identifiants_a_verifier` du rapport, rubrique « Identifiants à vérifier » de `_AVERTISSEMENTS.md`, sans les numéros). Gel levé et changement de cap : l'outil devient un convertisseur Markdown généraliste (rc4, puis v1.0.0), développé en autonomie complète.

Fait (étape A) : signalement local des identifiants ; schéma du front matter sans le motif ; fichier 27 du jeu de test en statut `ocrise` ; cahier (EX-36, section 7.1, colonnes du rapport), guide administrateur, CHANGELOG.

### rc4 : recentrage en convertisseur Markdown généraliste (29/11/2026)

Décision du commanditaire : convertisseur Markdown généraliste, développement en autonomie complète (aucun arrêt de validation ; tests synthétiques et CI quatre plateformes ; étiquette seulement si la CI est verte).

Fait :
- étape A (commit a2f28e8) : identifiants signalés localement ; critère des 30 % abandonné ; correctif « field name missing » (commit e6756c4) ;
- sortie par défaut Markdown seul ; dossier `_MD`, reprise d'un `_OCR` existant par renommage ; inventaire qui ne parcourt jamais `_MD` ni `_OCR` ;
- raccourcis : deux entrées de menu, raccourci de dépôt sur le Bureau (Windows), application de dépôt `osacompile` et lien sur le Bureau (macOS) ; anciennes entrées retirées ; installateurs, désinstallateurs et CI mis à jour ;
- formats : essai `essais/pandoc/` (pandoc 3.9 embarqué par `pypandoc-binary` 1.17 : roues pour Windows, macOS Intel et Apple Silicon, Linux ; ODT, RTF, HTML, EPUB convertis en 40 ms environ ; aucun script ni pixel distant après filtre) ; module `formats.py` ; TXT, MD, CSV ; DOC, XLS, PPT, PPS par LibreOffice (détection automatique ; test réel sur ce poste, test simulé partout) ; dossier `formats/` du jeu de test (documents fabriqués à la main, sans pandoc) ; `tests/test_formats.py` ;
- front matter compact par défaut, `--metadonnees completes` ; schéma JSON réduit aux six champs obligatoires ;
- `tests/recette/mesure_volume.py` et son test ;
- présentation : README, cahier (section 1.0 et exigences touchées), guides, CHANGELOG ; version 1.0.0rc4, règles 7.

Points tranchés : voir CHANGELOG, rubrique « Choix tranchés par Claude Code ».

Reste à faire : CI verte sur les quatre plateformes, étiquette `v1.0.0-rc4` en préversion ; puis `v1.0.0` si aucune régression n'apparaît.

Écarts au cahier des charges : aucun (cahier mis à jour).

### v1.0.0 (29/11/2026)

Fait : rc4 envoyée (58ece6a, puis 41e0eb6 : apostrophe non échappée dans le message de fin de l'installateur macOS, relevée par la CI) ; CI verte sur Windows, macOS Apple Silicon, macOS Intel et Linux ; étiquette `v1.0.0-rc4` : passe complète des tests et installation réelle depuis l'étiquette vertes ; préversion GitHub publiée. Aucune régression : version 1.0.0, guides, README et scripts sur l'étiquette `v1.0.0`.

Limites connues de la v1 : chiffres sous tampons, signatures et cachets ; écriture manuscrite non transcrite (seul `texte_partiel` signale une page dense peu lue) ; identifiants contrôlés seulement sous leur forme attendue ; répétitions du Markdown de PyMuPDF4LLM non reproduites (garde-fou par repli en texte simple) ; anciens formats Office seulement si LibreOffice est installé ; application de dépôt macOS vérifiée par la CI (compilation, installation) mais pas par un dépôt réel à la souris.

Reste à faire : retours d'usage (versions 1.0.x) ; mesure du volume sur le lot de recette par le commanditaire (`tests/recette/mesure_volume.py`).

Écarts au cahier des charges : aucun.

Gain en tokens (29/11/2026, sans changement de code ni nouvelle version) : mesure fournie par le commanditaire (API Anthropic, `count_tokens`, trois PDF réels de 118 pages au total : 2,4 fois moins de tokens, de 1,9 à 3,6 selon le profil ; signalement des incertitudes : 3,7 % du volume Markdown sur un lot d'environ 4 000 pages). Ajoutée au README (« Gain mesuré »), au CHANGELOG (1.0.0, « Documentation ») et aux notes de la version v1.0.0 sur GitHub, sans aucun nom de fichier ni de document.

Désinstallation (29/11/2026, documentation seule) : README et guides utilisateur décrivent la désinstallation (ligne à coller dans le Terminal sous macOS, double-clic sur `installation\desinstaller-windows.cmd` sous Windows) et la façon d'ouvrir le Terminal sur Mac.

## Version 1.1.0 : renommage en nov-IA (29/11/2026)

Fait : renommage demandé par le commanditaire (nom affiché nov-IA, « préparateur de documents pour l'IA » ; forme technique nov-ia ; module nov_ia) ; migration automatique d'une installation ocr-md par l'installeur et la désinstallation (configuration reprise) ; compatibilité des dossiers `_MD` produits par ocr-md (état des archives, fichiers temporaires) ; schéma JSON tolérant l'ancien nom ; documentation, cahier (nom, EX-69, EX-73) et fiche TM-10 (migration) mis à jour ; contrôle de migration ajouté à l'intégration continue (job « migration depuis ocr-md »). Version des règles inchangée (7).

Reste à faire : recette de la migration sur un vrai poste (fiche TM-10, point 3) ; retours d'usage (versions 1.1.x).

Écarts au cahier des charges : aucun.

Étiquette v1.1.0 : tests complets verts sur les quatre plateformes ; migration depuis ocr-md verte sur Windows, macOS Apple Silicon et macOS Intel ; installation réelle verte sous Windows, en échec sous macOS par un défaut du seul workflow (la ligne de désinstallation ajoutée au guide macOS était lue avec celle d'installation, d'où une désinstallation immédiate). Workflow corrigé sur main et contrôle relancé sur l'étiquette v1.1.0 (déclenchement manuel), sans la déplacer.

Publication (29/11/2026) : dépôt renommé gie-novea/nov-ia (description mise à jour) ; contrôle relancé sur l'étiquette v1.1.0 : installation réelle et migration depuis ocr-md vertes sur Windows, macOS Apple Silicon et macOS Intel ; version v1.1.0 publiée (Latest) ; note « Renommé nov-IA à partir de la 1.1.0 » en tête des versions v1.0.0 et v1.0.0-rc4.

## Version 1.1.1 : avertissement de sécurité de Windows (29/11/2026)

Fait : recette de la migration sur un vrai poste Windows conforme, consignée dans la fiche TM-10 ; capture de l'avertissement « L'éditeur n'a pas pu être vérifié » et consignes dans le guide utilisateur Windows (650 mots, limite d'une page tenue) ; déblocage récursif du dossier extrait par l'installeur et le script de mise à jour ; contrôle ajouté à l'intégration continue (marque du Web posée sur les scripts de désinstallation et de mise à jour, absente après installation).

Reste à faire : migration sur un vrai Mac (fiche TM-10, point 3).

Écarts au cahier des charges : aucun.

Publication (29/11/2026) : intégration continue verte sur b2291ac ; étiquette v1.1.1 : tests complets, installation réelle (déblocage compris) et migration depuis ocr-md verts sur Windows, macOS Apple Silicon et macOS Intel ; version v1.1.1 publiée (Latest).

## Tests et CI sans Poppler, Mac Intel non bloquant (13/12/2026)

Contexte : la passe nocturne échouait chaque nuit sur tests (macos-15-intel), à l'installation de Poppler par Homebrew (plus de paquets précompilés pour macOS Intel, recompilation de gobject-introspection en échec). L'outil n'était pas en cause.

Fait : les contrôles de texte des PDF consultables (EX-30 : calque restitué et caractères exigés ; EX-40 : fidélité du Markdown) relisent le fichier écrit par l'extraction de texte de PyMuPDF au lieu de pdftotext ; pour EX-40, les champs de formulaire et les annotations sont d'abord intégrés au contenu des pages (`bake`), comme pdftotext les restitue. Le contrôle facultatif par `pdfinfo` (EX-33) reste sauté quand l'outil est absent. Étapes d'installation de Poppler retirées du workflow (Linux, macOS, Windows). Job macos-15-intel non bloquant (`continue-on-error`), résultat écrit dans le résumé du run ; GitHub retire ces machines en 2027, le job sera alors supprimé. Aucune nouvelle version de l'outil.

Écarts au cahier des charges : les critères d'acceptation de EX-30 et EX-40 citent `pdftotext` ; ils sont contrôlés par l'extraction de PyMuPDF depuis le fichier écrit (décision du commanditaire du 13/12/2026).

## Version 1.1.2 : Actions rapides macOS (13/12/2026)

Contexte : premier utilisateur réel sur Mac ; installation et application de dépôt conformes, Actions rapides absentes du clic droit du Finder.

Diagnostic (Mac de l'intégration continue, macOS 26.7, branche jetable supprimée ensuite) : Info.plist et document.wflow conformes ; services enregistrés par macOS (`pbs -dump`) ; préférences `pbs` sans aucune activation pour eux (seules les actions du système y figurent). Cause retenue : activation au clic droit absente, qu'Automator inscrit et qu'un dépôt par script n'inscrit pas.

Fait : activation inscrite par `raccourcis --creer` et retirée par `--supprimer` ; métadonnées de `document.wflow` alignées sur Automator ; `pbs -update` en fin d'installation et de mise à jour ; contrôle dans `verifier` ; rubriques des guides ; contrôles de l'intégration continue (Info.plist, enregistrement, activation, retrait).

Reste à faire : confirmation par l'utilisateur, sur son Mac, après mise à jour en 1.1.2 (l'apparition au clic droit ne se vérifie pas sur une machine d'intégration continue, sans Finder interactif) ; migration sur un vrai Mac (fiche TM-10, point 3).

Écarts au cahier des charges : aucun.

Publication (13/12/2026) : intégration continue verte sur 199299f ; étiquette v1.1.2 : tests complets, installation réelle (Actions rapides enregistrées et activées) et migration depuis ocr-md verts sur Windows, macOS Apple Silicon et macOS Intel ; version v1.1.2 publiée (Latest). Passe nocturne sans Poppler lancée à la main le même jour : verte sur les quatre plateformes.
