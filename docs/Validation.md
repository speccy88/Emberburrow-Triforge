# Ce que la bêta a passé sur Mac

Essais des 27 et 28 décembre 2026 sur MacBook Air M2 16 Go, Triforge 1.0.6 ARM64 et API 14.5. Le moteur installé a été copié sans changement dans un espace de test sur SSD. Chaque partie a utilisé un profil temporaire distinct. Les fichiers de contrôle ci-dessous excluent les sauvegardes et les données de base.

## Résultats de jeu

Les parcours utilisent les entrées du jeu, y compris le titre, les fichiers, la marche, les coups et les dialogues. Une version de test du module a servi à enregistrer les commandes. Les relectures françaises et anglaises utilisent le module de distribution sans pilote. Les parties accélérées servent à vérifier la progression. Les mesures de fluidité sont séparées.

| Parcours | Cartes visitées | Traversées | Lanternes | Stèles | Missions annexes | Résultat |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Français](validation/aube-fr.json) | 60 | 131 | 4 | 16 | 12 | Épilogue au puits, niveau 17 |
| [Anglais depuis les deux paquets réinstallés](validation/final-en.json) | 60 | 131 | 4 | 16 | 12 | Même état final et même empreinte du trajet |
| [Copie enregistrée par l’éditeur](validation/readFinal.json) | 60 | 131 | 4 | 16 | 12 | Même empreinte du trajet |
| [Progression directe depuis les paquets](validation/short-final.json) | 34 | 52 | 4 | 0 | 0 | Première fin, niveau 13 |

Le nombre de traversées dépend du chemin. Les 63 360 pas de simulation du parcours long correspondent à 17 min 36 s à vitesse normale. Les commandes lisent les dialogues immédiatement et connaissent déjà les solutions. Cette durée ne prédit pas celle d’une première partie humaine.

Le [journal de la partie française](validation/parcours.txt) montre les changements de rive, les douze poussées du wagon, les vannes, le trajet du faisceau, les paires de dalles, puis les trois manches du Sonneur. Les deux sauvegardes du test long conservent la carte, les objets, les interrupteurs et les variables. Le chaton passe de (325, 377) à (369, 376), puis F1 le replace à (325, 377).

### Reprises et chemins alternatifs

- [Le clavier](validation/keys-final.json) a servi à changer la langue, ouvrir les menus, boire une potion, franchir le miroir, rencontrer un obstacle et recharger l’autre rive.
- [Les six reprises en cours d’épreuve](validation/trials-final.json) couvrent une braise expirée puis restaurée, une station refusée puis une station visitée, un wagon déjà poussé, deux clés, un rayon dans deux puits et le dernier bouclier du boss.
- [Le pont](validation/pont.json) et [les empreintes](validation/empreintes.json) reviennent à leur état antérieur après le chargement d’une ancienne sauvegarde. Les [quatre refuges](validation/refuges-final.json) se terminent aussi après la fin directe, sans débloquer le train.
- [Les boutiques](validation/shops-done.json) ont fait l’objet de 14 opérations d’équipement et de commerce. [Les quatre échos](validation/echoes-final.json) ont été résolus après une fausse note. Les tests des dons mesurent la [portée de la vrille](validation/amulette-spin.json), la [récupération de mana](validation/amulette-rose.json) et [l’absorption et le renvoi des tirs](validation/amulette-shield.json).
- [Coffre](validation/life60-chest.json), [sauvegarde classique](validation/life60-quit.json), [reprise après un nouveau lancement](validation/life60-cold.json) et [mort](validation/life60-death.json) ont chacun un essai dédié. Pour la copie et l’effacement de fichiers, le contrôle porte sur les écrans de confirmation et l’annulation.
- [Les mesures de texte](validation/textes.txt) portent sur les 409 dialogues et sur 138 passages de journal, d’atlas et de menus par langue. À 720p, les cadres ont accueilli tous les textes mesurés.

## Éditeur et structure

Le [contrôle des 60 cartes](validation/editeur.txt) utilise la fenêtre de l’éditeur Avalonia avec une copie isolée. Il compare les couches, les dimensions, les événements et les objets, vérifie le crayon, l’annulation et le rétablissement, sauvegarde et relit le projet. Dans un autre essai, le crayon change la case (19, 23), Corentin passe en (31, 21) et Léon dit « Le puits est ouvert. » ou « The well is open. ». La [capture de cette copie](images/essai-editeur.png) est distincte du jeu livré.

Les [six suites internes de l’éditeur](validation/autotests.txt) ont été exécutées séparément. Les 109 vérifications de couches et les 29 vérifications d’outils ont réussi. Les 324 écrans préparés par la suite de couches n’ont pas tous été joués. Le bouton de test de l’éditeur peut créer un profil dépourvu de Valbois. Le [test depuis la crypte](validation/apercu-editeur.json) a utilisé le lanceur d’essai du projet.

La validation des fichiers compte 91 757 tuiles personnalisées, 438 PNG, 463 événements de carte, 10 événements communs, 60 destinations distinctes de départ ou de transfert et 18 239 positions de traversée bidirectionnelles dans les paires de cartes. Les 20 tests unitaires contrôlent les conditions et les récompenses. Une seconde génération avec la graine 4105 reproduit le contenu de `data/` octet pour octet dans l’environnement de fabrication.

## Image et son

Les premières captures du prototype avaient un canal alpha presque entièrement nul. Les couleurs RVB étaient présentes. La conversion retire le canal inutilisé et vérifie que les trois canaux de couleur restent identiques pixel par pixel. Les images de la page d’accueil viennent de parties natives.

[Mesures à 720p](validation/mesures-720p.json) et [relevés du compteur](validation/compteurs.png) en mode Fast, fenêtre 1 280 × 720, un seul jeu lancé, vitesse normale et limite à 60. Sur le parcours des premiers étages, les 23 relevés à chaud vont de 27 à 61 images/s, avec une médiane à 55. Les 63 intervalles sans capture donnent 55,28 en médiane. Le processus a atteint 904,6 Mio de mémoire résidente et une médiane de 62,8 % CPU selon `ps`. Les autres activités du Mac n’ont pas été interrompues. La cadence varie. Un essai de réglage distinct a réduit la mémoire médiane de 1 174 à 607 Mio en laissant la carte du moteur sur Original. Le jeu utilise son propre atlas.

L’[analyse du mixage](validation/audio.json) retrouve les huit morceaux et les quatre remises de lanternes. Les 1 061,83 secondes du fichier, rechargement inclus, ont une crête de 22 640 sur 32 767 et aucun échantillon écrêté. Le [contrôle des actions sonores](validation/synchro.json) compare les ondes des effets à celles du mixage près des événements. Après préparation au démarrage, le train, l’écluse, les prismes et les douze poussées du wagon sont synchronisés à une image près dans la capture. Ce contrôle porte sur le mixage numérique du jeu.

## Paquet et statut

Le [rapport des paquets](validation/paquets.json) contient les empreintes des deux fichiers Triforge. La reconstruction produit 550 fichiers du projet, sans différence avec les originaux. Le correctif de données contient `TFPATCH1` et un compte nul. Aucun correctif de tables n’est inclus. Le programme d’installation de Triforge a accepté le module et le modèle du lanceur a [retrouvé le profil](validation/installation.txt). [Empreinte SHA-256 de l’archive](validation/archive.txt).

Cette bêta a été testée au clavier et avec des entrées logiques de manette. Elle reste à éprouver avec une manette physique, sur d’autres machines et avec des personnes découvrant le jeu sans les solutions. L’exploration exhaustive de tous les états de sauvegarde et de toutes les fonctions de l’éditeur reste hors de ces essais.

## Point de départ historique

Le prototype v0.1 est conservé sous le tag `valbois-0.1`. Sur sa copie de contrôle, deux événements automatiques de raccourci ont été retirés. Le test natif a parlé au guide, pris la lanterne de cuivre, obtenu la récompense et retrouvé le guide, puis sauvegardé et rechargé à Valbois. Il vérifie S1 à S3, V1 à 1, les 25 pièces et l’objet Project.Own1 équipé. [Test reproductible](../tools/first_quest.py) · [Investigation initiale](../TRIFORGE-INVESTIGATION.md)
