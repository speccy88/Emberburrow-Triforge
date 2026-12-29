# Emberburrow · Les quatre lanternes

**Une aventure en vue de dessus pour Triforge 1.0.6 · Français et anglais · Version 1.0.2**

Lio n’est jamais remonté de la mine. À Valbois, son équipe cherche quatre lanternes. À Valcendre, de l’autre côté du miroir, une petite chatte attend près du même puits. Les deux villages ont les mêmes rues. Ils n’ont plus les mêmes ponts.

[**Télécharger le jeu**](https://github.com/speccy88/Emberburrow-Triforge/releases/tag/v1.0.2) · [**Voir les deux rives en vidéo (bêta)**](https://github.com/speccy88/Emberburrow-Triforge/releases/download/v1.0.0-beta.1/Emberburrow-Deux-Rives.mp4) · [Installation](docs/Installation.md) · [Jouer en français](docs/Jouer.md) · [English guide](docs/Playing.md) · [Essais et limites](docs/Validation.md)

![Le chaton d’Emberburrow sur l’écran titre de Triforge](docs/images/titre.png)

## La première traversée

[Installe les deux fichiers](docs/Installation.md) sur un même profil avec tes propres données de jeu compatibles, édition USA. Le jeu démarre en anglais. Appuie sur **L** à l’écran titre pour passer au français.

1. Depuis le titre, appuie sur **Entrée**. Sur un profil neuf, quatre pressions espacées gardent le nom **EMBER**.
2. Remonte la place et parle à Léon avec **X**. Il te confie le miroir.
3. Appuie sur **D**. Retrouve Miette à Valcendre. Une fois sa conversation terminée, retraverse pour franchir le pont au nord.

| La place de Valbois | Le même lieu à Valcendre |
| --- | --- |
| ![Léon sur la place ensoleillée de Valbois](docs/images/valbois.png) | ![Miette attend le chaton dans les cendres](docs/images/valcendre.png) |

**Un miroir sombre indique que tu ne peux pas apparaître à cet endroit.** Avec **S** puis **D**, regarde le passage sur l’autre rive sans te déplacer. Avec **J** puis **gauche**, lis l’indice du lieu.

## Une seule aventure sur deux rives

Les **30 lieux** ont chacun une carte de lumière et une carte de cendres. Un mécanisme actionné sur une rive peut changer le chemin sur l’autre. Le chaton emporte ses outils, ses blessures et ses trouvailles en traversant.

| Dans les ateliers | Dans les refuges |
| --- | --- |
| ![Wagon livré entre deux réseaux de rails](docs/images/wagon.png) | ![Le reflet du chaton maintient une dalle enfoncée](docs/images/reflet.png) |
| Un wagon circule sur des rails horizontaux au soleil et verticaux dans les cendres. Il faut changer de rive pour négocier les virages. | Traverse sur une dalle. Ton reflet reste dessus pendant que tu cours chercher la jumelle. Chaque résident sauvé t’apprend un pouvoir. |

| Le fanal du marais | La crypte aux prismes |
| --- | --- |
| ![Le rayon quitte le marais par un puits](docs/images/lueur.png) | ![Le faisceau continue son trajet dans la crypte](docs/images/prismes.png) |
| Un rayon entre dans un puits, disparaît et traverse la rivière hors de ta vue. | Oriente les glaces du haut dans le reflet pour ramener la lumière au bon endroit. |

Les **16 étages** de la mine traversent les galeries de bois, les aqueducs, les cavernes de cristal et la fonderie. Tous les quatre étages, retrouve une flamme et rapporte-la à Léon. L’arc, le bâton et l’éclat de givre ouvrent aussi des chemins au verger, au moulin et au marais.

| Chez Éloi | Dans les profondeurs |
| --- | --- |
| ![Le forgeron améliore la lame du puits](docs/images/forge.png) | ![Une onde de feu quitte le gardien de la crypte](docs/images/brasier.png) |

Il y a 12 missions de village, 16 pages du carnet de Lio, 16 stèles, quatre refuges, quatre salles d’échos, un train et deux fins. **Continue après la quatrième lanterne** pour dénouer l’histoire de Miette. Les [solutions détaillées](docs/Solutions.md) révèlent les énigmes et la fin de l’abbaye.

## Commandes essentielles

| Touche | Action |
| --- | --- |
| Flèches · X | Marcher, parler et interagir |
| Z | Attaquer. Maintenir jusqu’à l’éclair, puis relâcher pour la vrille |
| D | Changer de rive |
| Entrée · A · V | Ouvrir le sac, utiliser un objet, passer au suivant |
| E | Équipement et commerce |
| S · J · H | Carte, journal et aide |
| L | Français / English |

**Pense à sauvegarder.** Dans le profil local, **Ctrl gauche + Q** sauvegarde et revient au choix des parties. Associe ce raccourci à **Save and quit** sur un nouveau profil. **Maj gauche + F1** puis **F1** permettent de reprendre sur place. Sur certains claviers Apple, ajoute **Fn**. L’enregistrement automatique est désactivé dans ce profil.

## Pour les anglophones

The two worlds share progress. Change shores to open paths, move a cart, turn water wheels and direct a beam of light through two maps. [Install the two Triforge files](docs/Installation.md#english-setup), then follow the [playing guide](docs/Playing.md).

## Fabriquer et vérifier le jeu

Le projet est une adaptation indépendante de l’univers d’Emberburrow. Les combats, les distances, les énigmes et les deux villages ont été conçus pour la vue de dessus de Triforge. Les parties de la version Web, de DevilutionX et du prototype ne sont pas importées.

- [Guide de développement et de reproduction](docs/Developper.md) pour les cartes, les scripts, le module C# et les outils de test.
- [Validation native](docs/Validation.md) pour les parties de contrôle, les rechargements, l’éditeur, les mesures de fluidité et le contenu des paquets.
- [Contrôler le téléchargement](docs/Developper.md#contrôler-le-téléchargement) pour vérifier les deux fichiers et rejouer le contenu installé depuis GitHub.
- [Illustrations](docs/illustrations.md), [planches originales](assets/original), [crédits et licences](assets/credits/Valbois.md) et [empreintes des sources Emberburrow](docs/origine.json).

Le dépôt contient les ressources du projet et son code. [Triforge](https://github.com/Lejiww/Triforge/releases/tag/v1.0.6) et les données de base requises restent à fournir séparément. Les notices d’origine s’appliquent aux éléments correspondants.

## Licence

Le [code](LICENSE) est sous licence MIT. Les illustrations, les textes, les cartes et les sons font l’objet de [droits distincts](CREDITS.txt).
