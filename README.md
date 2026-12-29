# Emberburrow · The Four Lanterns

**Download both files for v1.0.2** · [Shared game (.tfgame)](https://github.com/speccy88/Emberburrow-Triforge/releases/download/v1.0.2/Emberburrow-Valbois.tfgame) · [Valbois mod (.tfmod)](https://github.com/speccy88/Emberburrow-Triforge/releases/download/v1.0.2/Valbois-1.0.2.tfmod) · [Checksums](https://github.com/speccy88/Emberburrow-Triforge/releases/download/v1.0.2/SHA256SUMS.txt) · [Lire en français](README.fr.md)

Lio never came back from the mine. The four lanterns that guided the miners home have gone out. In the village square, a voice calls from the well. A kitten with a mirror can answer.

| Valbois | Valcendre |
| --- | --- |
| ![The kitten in the sunny village square with Léon and the well](docs/images/store/01-Valbois.png) | ![Miette waits by the same well in a village of ash and blue lanterns](docs/images/store/02-Valcendre.png) |

Cross the mirror and you’ll land in the same spot in the other world. A bridge may be gone. A rail may run the other way. Each of the **30 locations** has two maps, and what you do on one can open a path on the other.

## Play in Triforge

Start with [Triforge 1.0.6](https://github.com/Lejiww/Triforge/releases/tag/v1.0.6) and your own matching **USA edition of A Link to the Past**. Set up the base game in **Game data**. The engine and base game are supplied separately.

1. Create a fresh profile for Emberburrow. Keep it selected for both files.
2. In **Game data → Add a shared game…**, open `Emberburrow-Valbois.tfgame` and choose **Play it here**.
3. In **My mods → + Add a .tfmod**, open `Valbois-1.0.2.tfmod`. Enable **Emberburrow · The Four Lanterns** (mod ID `Valbois`) on that same profile. If you already installed it through Browse, check that it’s enabled here.
4. Choose **Play**. Press **Enter** at the title and pick an empty save slot. The game starts in English. Press **L** for French.

## Your first crossing

Walk north with the arrow keys. Face **Léon** in the square and press **X** to talk. When the mirror appears under your portrait, press **D** to meet **Miette** by the well. If the mirror goes dim, something blocks your landing. Move a few steps and try again.

Press **Z** to swing your sword, **Enter** to open your bag and **A** to use an item. Try **S** then **D** to compare maps, or **J** then **Left** for a hint.

| Prism Crypt | Alder Aviary |
| --- | --- |
| ![A beam of light bounces between two mirrors over the water](docs/images/store/07-Prism-Crypt.png) | ![The kitten and a blue reflection near a golden paw tile](docs/images/store/08-Alder-Aviary.png) |

Follow the rails down **16 mine floors**, fight the guardians and bring the flames home. Back in the village, take on **12 quests** and look for the missing pages of Lio’s notebook.

[English playing guide](docs/Playing.md) · [Guide de jeu en français](docs/Jouer.md) · [Credits and licenses](CREDITS.txt)

## Verify the downloads

Tested on Apple Silicon using Triforge 1.0.6 and API 14.5. With both packages in one directory, run `python3 tools/verify_release.py /path/to/downloads` from the [v1.0.2 source tree](https://github.com/speccy88/Emberburrow-Triforge/tree/v1.0.2). This checks the [published hashes](docs/validation/store-1.0.2.json), every game file and the mod contents. The [developer guide in French](docs/Developper.md) covers building the mod and replaying the campaign.

## Changes in 1.0.2

If the companion game is missing, an in-game notice shows where to download it and how to select it for your profile. The [MIT license](https://github.com/speccy88/Emberburrow-Triforge/blob/v1.0.2/LICENSE) covers the code only. The [credits](https://github.com/speccy88/Emberburrow-Triforge/blob/v1.0.2/CREDITS.txt) describe separate terms for artwork, music, sound effects, maps and text.
