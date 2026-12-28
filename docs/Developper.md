# Développer et vérifier Les quatre lanternes

Pour jouer, suis le [guide d’installation](Installation.md). Le ZIP de la bêta contient le jeu et son module déjà compilé. Pour travailler sur le projet, clone le dépôt sur un volume avec plusieurs gigaoctets libres. Toutes les commandes ci-dessous partent de sa racine.

## Contrôler le téléchargement

Dans la version du dépôt correspondant à la bêta 1, cette commande compare l’archive à l’empreinte publiée, ouvre les deux paquets en mémoire et confronte chaque ressource du jeu à sa copie du dépôt. Elle requiert seulement Python 3.13. Remplace le chemin du ZIP par celui du téléchargement.

```sh
python3 tools/verify_release.py dist/Emberburrow-Triforge-v1.0.0-beta.1.zip
```

Pour comparer également le module, utilise le [script de reproduction](../scripts/check-release.sh) de la branche `main` avec le SDK indiqué ci-dessous. Il recompile dans un répertoire séparé et contrôle l’égalité du binaire avec le fichier téléchargé.

```sh
./scripts/check-release.sh dist/Emberburrow-Triforge-v1.0.0-beta.1.zip
```

Le code du module livré correspond au tag [v1.0.0-beta.1](https://github.com/speccy88/Emberburrow-Triforge/tree/v1.0.0-beta.1). Lors de la fabrication, le SDK a inscrit dans `AssemblyInformationalVersion` la révision de travail `c4a25c1` qui précédait l’enregistrement du changement audio. Une compilation ordinaire depuis le tag inscrit le nouvel identifiant Git et produit une empreinte différente. Le script de reproduction restaure uniquement la chaîne de version initiale pour contrôler tous les octets de la DLL. Il compile les sources du dépôt ouvert.

Après avoir configuré les [parties natives](#rejouer-la-campagne-sur-mac), ajoute `--play` ou `--play-en` à la commande. [Le test de la version téléchargée](../tools/release_play.py) vérifie d’abord le ZIP et le module recompilé. Il installe ensuite les deux paquets de l’archive dans un espace isolé avec les outils de Triforge. La partie utilise la DLL installée depuis le téléchargement. Le test compare le trajet et l’état final avec le relevé de référence.

## Vérifier le dépôt et compiler Valbois

L’environnement de référence est un Mac Apple Silicon avec [Triforge 1.0.6](https://github.com/Lejiww/Triforge/releases/tag/v1.0.6) dans `/Applications`, le SDK .NET 9.0.321, Python 3.13, ImageMagick 7, FFmpeg et ffprobe. Les scripts utilisent les bibliothèques de l’application installée. Les outils de capture et de son emploient les exécutables `magick`, `ffmpeg` et `ffprobe` dans le PATH.

```sh
source scripts/env.sh
python3 -m venv .work/venv
source .work/venv/bin/activate
python3 -m pip install --no-cache-dir -r requirements.txt
./scripts/check.sh
```

Le script contrôle les ressources et les liaisons des cartes, exécute les tests Python et compile `dist/Mods/Valbois/Valbois.dll`. Cette étape fonctionne avec les fichiers du dépôt et les bibliothèques de Triforge. Les caches, les profils d’essai et les paquets locaux restent dans `.work/` ou `dist/`. Git ignore ces répertoires.

### Où modifier quoi

| Dossier | Rôle |
| --- | --- |
| [data](../data) | Projet de la bêta, avec les trois livres JSON, les tuiles et la base de ressources. Les données de base nécessaires au moteur restent chez le joueur. |
| [forge](../forge) | Génération des cartes, des personnages, de la progression, des dialogues et de la bande-son. |
| [assets](../assets) | Dessins, sons, sources fixes et notices. Voir les [illustrations](illustrations.md) et les [crédits](../assets/credits/Valbois.md). |
| [mod](../mod) | Code C# du chaton, des deux rives, de l’équipement, des combats, des interfaces et des mécanismes. |
| [tests](../tests) | Tests unitaires, contrôleurs de test et suites d’entrées enregistrées. Le module de distribution exclut les contrôleurs de test. |
| [tools](../tools) | Contrôle, parties natives, lecture de l’éditeur, analyse sonore et préparation des fichiers de partage. |

Les indices des cartes commencent à zéro. Le champ `Id` vaut l’indice plus un et l’adresse d’un événement prend la forme `map:` suivie de cet identifiant en hexadécimal.

| Région | Rive de lumière | Rive de cendres |
| --- | --- | --- |
| Villages | 0 | 17 |
| Mine et cryptes | 1 à 16 | 18 à 33 |
| Terres et abbaye | 34 à 37 | 38 à 41 |
| Refuges | 42 à 45 | 46 à 49 |
| Ateliers | 50 à 54 | 55 à 59 |

Le module lit les positions des événements, les comportements de tuiles et les changements de texte des emplacements connus. Conserve les identifiants et la séparation `français || English` des répliques bilingues. Pour de nouvelles cartes, des récompenses ou des conditions supplémentaires, synchronise aussi le générateur, les métadonnées de `zelda3_database/valbois.json` et le module. Un changement de géométrie peut rendre une séquence d’entrées obsolète.

## Rejouer la campagne sur Mac

Importe le projet dans un profil distinct selon le [guide](Installation.md). Dans `~/Library/Application Support/Triforge/LauncherData/roms/`, repère le répertoire dont le fichier `rom.json` nomme le projet Emberburrow importé et indique `edited` à vrai. Affecte son nom de 40 caractères hexadécimaux à `VALBOIS_PROJECT_ID` dans ton terminal. Le nom est privé. Évite de le mettre dans une commande versionnée.

```sh
export VALBOIS_PROJECT_ID="remplacer_par_le_nom_du_dossier_importé"
./scripts/check.sh --native
```

Sur le poste de fabrication, les outils peuvent aussi lire `project-id.txt` ou `local-project-id.txt`, tous deux exclus de Git. Le test emprunte au projet dérivé ses fichiers de fonctionnement locaux `.dat` et `.tables`. Il utilise la copie de travail de `data/` et le module recompilé. Les parties se déroulent dans de nouveaux profils sous `.work/runs/`. Les essais de boutique et d’échos reprennent uniquement des copies des sauvegardes de test.

Voici comment produire les captures et le mixage pour les contrôles détaillés. Utilise des noms d’essais neufs à chaque passage. Pour un second parcours complet en anglais, ajoute `--lang en` et change le nom du dossier.

```sh
python3 tools/replay.py essai --title --hide-counter --wav --shots 100,815,1049,50424,51811
python3 tools/mix.py .work/runs/essai
python3 tools/sync.py .work/runs/essai
python3 tools/keys.py clavier data
python3 tools/workcheck.py ateliers data
```

Le parcours se termine par une sauvegarde, un déplacement et un rechargement. Vérifie `verified.json`, les captures dans `rgb/` et le journal du module dans `profile/Mods/mods.log`. Les parties accélérées servent à contrôler la progression. Pour mesurer la fluidité, exécute une seule partie en vitesse normale. Les [mesures de la bêta](Validation.md) précisent les conditions et les limites des essais.

## Tester les cartes sans modifier une partie

Sur le Mac de fabrication, ferme la partie avant d’ouvrir `Ouvrir-Editeur.command`. L’éditeur travaille sur le projet installé. Sauvegarde tes changements sur disque puis ouvre `Tester-Carte.command`. Tu peux aussi lancer `./Tester-Carte.command 57 --language en`. Cette commande essaie une copie temporaire avec Valbois actif. Commencer sur une carte éloignée ne débloque pas ses quêtes. Le bouton de test intégré à l’éditeur peut créer un profil sans le module.

Les commandes suivantes vérifient la lecture et la réécriture dans deux copies séparées. La seconde change une case, un personnage et une réplique avant l’essai en jeu.

```sh
python3 tools/readback.py editeur data
python3 tools/readback.py modifie data --mutation
python3 tools/editor_play.py lecture modifie
```

Pour les six autotests internes de l’éditeur, place les [sources de Triforge 1.0.6](https://github.com/Lejiww/Triforge/tree/1fc5ae5f115aa3e73233d30bf5be7b5fe5d00c73) dans `.work/triforge` et lance `python3 tools/editor_test.py suites` après un premier essai natif. Le script contrôle l’empreinte de la tuile d’exemple avant de l’utiliser. Consulte les rapports individuels sous `.work/editor/suites/`.

## Fabriquer les deux fichiers de partage

Une fois la campagne `essai` réussie, utilise la même version de `data/` et du module pour produire les fichiers de partage. Chaque commande s’arrête si les contrôles requis échouent.

```sh
python3 tools/bundle.py essai --data data --photos .work/runs/essai
python3 tools/install.py .work/bundles/essai --stage local-essai --data data --photo .work/runs/essai/rgb/shot_100.png
python3 tools/preview_check.py puits local-essai --index 57
python3 tools/distribute.py essai --out dist/essai
(cd dist/essai && shasum -a 256 -c SHA256SUMS.txt)
```

Le premier outil reconstruit le projet avec la bibliothèque de partage officielle et compare chaque fichier. Le deuxième teste l’installation dans un lanceur isolé. Le dernier assemble les deux paquets, le guide et les notices. La liste des fichiers est contrôlée avant l’archivage. Les paquets générés à des dates différentes peuvent porter des métadonnées différentes.

## Régénérer les dessins, les cartes et les sons

Cette étape facultative requiert aussi les sources privées d’Emberburrow. Les [empreintes du manifeste](origine.json) identifient les entrées utilisées. Définis `EMBER_SOURCE` avec le chemin du répertoire `emberburrow/.sites-checkout/public` de la copie de travail d’origine, conservée en lecture seule.

```sh
./scripts/check.sh --rebuild
```

Le générateur utilise la graine 4105 et un nouveau dossier sous `.work/`, puis compare le résultat à `data/` octet par octet. Pour examiner une variante, choisis un répertoire vide dans le dépôt avec `python3 build_project.py --src "$EMBER_SOURCE" --out .work/variante --seed 4105`. Conserve séparément les modifications manuelles de l’éditeur avant de fusionner ta variante.

## Enregistrer les extraits

Les extraits sont des parties natives montées par [highlights.py](../tools/highlights.py). Sur le Mac de test, l’enregistreur de la version 1.0.6 fermait deux fois le flux audio. [film.py](../tools/film.py) recompile uniquement pour cette capture une copie de la bibliothèque de présentation en retirant la fermeture redondante. L’application installée et les bibliothèques des essais restent intactes. Cette copie de présentation reste dans `.work/` et ne fait partie d’aucun paquet.

Après avoir préparé les sources de Triforge ci-dessus et la campagne `essai`, exécute les commandes suivantes. Le premier clip sert à initialiser et vérifier l’enregistreur.

```sh
python3 tools/sideplay.py achats essai shops
python3 tools/film.py calibration --data data
python3 tools/highlights.py extraits --data data --host calibration --postgame achats
python3 tools/highlights.py extraits --join evidence/Emberburrow-Deux-Rives.mp4
```
