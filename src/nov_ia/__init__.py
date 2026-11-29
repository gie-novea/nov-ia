"""nov-IA, préparateur de documents pour l'IA : une nouvelle version des fichiers, en Markdown
annoté, pour l'analyse par IA.

Copyright (C) 2026 GIE NOVEA. Logiciel libre sous licence GNU AGPL-3.0 (fichier LICENSE).
"""

__version__ = "1.1.1"

# Version des règles (EX-52, décision du commanditaire du 27/11/2026) : incrémentée à chaque
# changement de verdict ou de format de sortie. Inscrite au rapport et au front matter ; un
# fichier dont la ligne du rapport porte une autre version est retraité à la relance. Un
# changement de version de l'outil sans changement des règles ne déclenche rien.
#   1 : version 1.0.0rc1 ;
#   2 : rc2 : règle de qualite_image (image médiocre et texte limite), champ et colonne
#       qualite_image, repère de page d'image médiocre, colonne et champ version_regles,
#       archives .zip, .xlsm, récupération par pypdf ;
#   3 : rc2 après la recette du 28/11/2026 : doublons d'un lot (statut « doublon », EX-84),
#       colonnes doublon_de et sha256 du rapport, rubrique « Doublons » de _AVERTISSEMENTS.md ;
#   4 : rc2 après la vérité terrain du 28/11/2026 : orientation des pages, mots reconnus
#       recouvrant le texte natif écartés, confusions de chiffres, repère des pages OCR ;
#   5 : rc2 après le retraitement du 28/11/2026 : champs de formulaire sans nom, page native
#       couchée reprise en texte simple, arbre des pages reconstruit, doublons des fichiers en
#       erreur (empreinte au rapport) ;
#   6 : rc3 après la vérité terrain n° 2 du 28/11/2026 : contrôle des identifiants et des
#       montants (motif identifiant_invalide, repère dans le Markdown), indicateur texte_partiel,
#       repli en texte simple d'un Markdown qui répète ou colle des mots absents du calque ;
#   7 : rc4, recentrage du 29/11/2026 : Markdown seul par défaut, dossier _MD, front matter
#       compact, nouveaux formats, identifiants signalés sans rendre la page douteuse.
VERSION_REGLES = 7

LICENCE = "GNU AGPL-3.0"
# Adresse du code source correspondant à la version installée (EX-78) : dépôt public, dont
# l'archive de l'étiquette de la version est la source de distribution (décision du jalon 9).
ADRESSE_CODE_SOURCE = "https://github.com/gie-novea/nov-ia"
