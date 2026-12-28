# Emberburrow · Les quatre lanternes

Bêta 1 pour [Triforge 1.0.6](https://github.com/Lejiww/Triforge/releases/tag/v1.0.6), API 14.5. Essais effectués sur Mac Apple Silicon. Le module porte la version 1.0.0.

## Sur le Mac où Valbois est déjà installé

Branche le SSD. Lance **Emberburrow - Les quatre lanternes** dans Triforge ou double-clique sur **Play-Valbois.command** dans le dossier du projet. Si le lanceur était ouvert pendant l’installation, quitte-le puis rouvre-le. Conserve le SSD branché pendant la partie et la sauvegarde. Le profil **Emberburrow - Valbois** reste celui du prototype.

## Depuis l’archive de la version

Triforge a besoin de tes propres données de base pour **A Link to the Past, édition USA correspondante**. Il les prépare à partir de ton exemplaire. L’archive contient le projet et son module. La ROM, les données de base et le moteur restent à part.

1. Décompresse l’archive. Ouvre Triforge et vérifie que ton jeu de base est disponible dans **Game data**.
2. Crée un **nouveau profil** consacré à Emberburrow. Garde ce profil sélectionné pendant les étapes suivantes.
3. Dans **Game data**, sélectionne **Add a shared game…** et choisis `Emberburrow-Valbois.tfgame`. Accepte **Play it here** pour le nouveau profil. Si tu as fermé la boîte de dialogue, choisis **Emberburrow - Les quatre lanternes** comme données de ce profil.
4. Dans **My mods**, choisis **+ Add a .tfmod** et ouvre `Valbois-1.0.0.tfmod`. Installe **Valbois** sur ce même profil et vérifie qu’il est activé. Il fournit le chaton, les combats, le miroir, l’atlas et les textes bilingues.
5. Lance la partie avec **Play**. Le titre doit afficher le chaton et les quatre lanternes. Pour retrouver les réglages testés, choisis **Fast**, 16:9, 720p, 60 images/s maximum. Le profil local utilise une fenêtre de 1 280 × 720, le remplissage, la synchronisation verticale désactivée et le volume à 65 %. Le jeu dispose de son propre atlas. Dans les effets HD, la carte du monde peut rester sur **Original**.
6. Dans les raccourcis de sauvegarde de Triforge, associe **Save and quit** à **Ctrl gauche + Q** si tu veux retrouver le raccourci du profil fourni sur le Mac.

Les deux fichiers de jeu doivent provenir de la même version. Si les menus ou le héros ne correspondent pas, retourne au lanceur et vérifie le jeu sélectionné et le module actif avant de sauvegarder.

## Pour démarrer

Appuie sur **Entrée** et choisis une case libre. Le nom par défaut est **EMBER**. Marche vers Léon et parle-lui avec **X**. Utilise **D** pour passer à Valcendre, parle à Miette et reviens vers le pont. **Z** frappe, **Entrée** ouvre le sac et **A** utilise l’objet équipé. **J** puis gauche donne l’indice du lieu. **H** ouvre le guide et **L** change la langue.

Fais une sauvegarde avant de fermer la fenêtre. La sauvegarde classique reprend sur la place. **Maj gauche + F1** mémorise l’état en cours et **F1** le restaure sur place. Sur certains claviers Apple, maintiens aussi **Fn**. Le profil local a l’enregistrement automatique désactivé.

[Guide de jeu](https://github.com/speccy88/Emberburrow-Triforge/blob/main/docs/Jouer.md) · [Solutions avec révélations](https://github.com/speccy88/Emberburrow-Triforge/blob/main/docs/Solutions.md)

## English setup

Use Triforge 1.0.6 with your own matching US game data. The base game and engine are separate. Unzip the release. Create and select a fresh profile, then use **Game data → Add a shared game…** to import `Emberburrow-Valbois.tfgame`. Select **Play it here** for the new profile. Open **My mods → + Add a .tfmod**, add `Valbois-1.0.0.tfmod` and enable Valbois on the same profile. The title shows the kitten. Press **L** for English.

Press **Enter** to start. Face Léon and use **X**, then press **D** to cross the mirror. Press **H** for help or **J**, then left, for a hint. Bind **Save and quit** to **Left Ctrl + Q** to match the Mac profile. Save before closing. **Left Shift + F1** and **F1** save and restore a quick state. On some Mac keyboards, hold **Fn** too.

[English playing guide](https://github.com/speccy88/Emberburrow-Triforge/blob/main/docs/Playing.md)

## Crédits et intégrité

Les notices d’origine et les ajouts sont rassemblés dans `credits/Valbois.md` dans l’archive et [dans le dépôt](https://github.com/speccy88/Emberburrow-Triforge/tree/main/assets/credits). Depuis le répertoire décompressé, la commande `shasum -a 256 -c SHA256SUMS.txt` contrôle les fichiers sur macOS.
