# The Hat Man

![Warning: this mod may scare you to death. Procedural jump scare generator. The Hat Man is real. He will come for you. We warned you.](docs/img/warning.svg)

This mod is a procedural jump scare generator. The scares are not on a schedule. They depend on what you drink, where you look and how long you look away, so nobody can tell you when the next one is coming. That includes us.

**The Hat Man is real. He will come for you. We warned you.**

> [!CAUTION]
> **This part is not a joke.** In rare cases, a sudden scare can trigger a heart attack or a dangerous heart rhythm. This mod has sudden loud sounds, flashing images and camera shake. Do not play it if you have a heart condition or photosensitive epilepsy. Stop if you feel unwell, and get medical help if you have chest pain, faint or have a seizure.

**Required safety equipment.** Do not start this mod without all of the following. That is magick with a K.

- A crystal grid, fully charged, facing the door
- Salt, poured in one unbroken circle around your chair
- Backup salt
- A ritual knife (an athame: for pointing, never for cutting)
- Black tourmaline, one piece in each corner of the room
- Obsidian, one piece in each pocket
- A selenite wand
- A black mirror, covered
- A bell, to ring when he leaves
- A second bell, in case he takes the first one
- Frankincense, with a window open
- Rosemary, rue and mugwort, tied with red thread
- Three iron nails, older than you are
- Moon water, clearly labeled, so nobody drinks it
- A silver coin for the threshold
- A chalice
- A sigil you drew yourself
- A pendulum you trust
- A grimoire, open to the right page
- A familiar (cats preferred, dogs accepted)
- A spare hat, as a peace offering

**Missing anything? Do not download this mod. Have all of it? Consider not downloading it anyway.** None of this protects your heart or prevents a seizure. If the section above applies to you, the answer is no, with or without the crystals.

**Play at your own risk.** This mod is provided as is, with no warranty of any kind. To the fullest extent the law allows, its makers are not liable for anything that happens to you because you used it, including injury, death or a visit from the Hat Man.

A Skyrim Special Edition mod about reading the label.

## Notice of curse

![Official-looking notice from the fictional Bureau of Unscheduled Visitors, Office of Hats. Notice of curse. This mod is cursed. Do not play. Do not look away. Stamped: cursed.](docs/img/curse.svg)

1. **This mod is finished, because it is cursed.**
2. We played it once. It released the Hat Man into the crystal grid, and he will not come out.
3. We can't play it again, and we won't be working on it. You shouldn't play it either.
4. If you want to take over development, the code is yours under the [MIT license](LICENSE). So is he.

**Without the curse:** Version 0.1 is the only release, it has had almost no testing in the real game, and no updates are planned. Make a save first.

Signed,<br>████ ██████<br>Acting Director, Office of Hats<br>(The last Director looked away.)

*The Bureau of Unscheduled Visitors does not exist.*

---

![He is at the foot of the bed](docs/img/bedside.jpg)

One Potion of Cure Common Disease cures common disease. Drink five and the Hat Man comes to see what is keeping you up. He only hurries when you are not looking at him.

**[Download the latest release](https://github.com/rossgoodwin/hatman-skyrim/releases/latest)** | [Mod page](https://rossgoodwin.com/hatman-skyrim/) | [Report a problem](https://github.com/rossgoodwin/hatman-skyrim/issues)

> **Status: version 0.1, the first and last build.** Every script has been run against a simulated Skyrim, and every record, mesh and texture has been checked by a second program. It has had almost no testing in the real game. Make a save first. You can still file what you find, for whoever takes this over.

## What it adds

- **Potion of Cure Common Disease**, now the most common potion in Skyrim: shops, loot, and a cooking pot recipe (lavender, juniper berries, salt; makes three).
- **The Hat Man**, a fully custom rigged and animated model with three postures. You do not want to see the third.
- **The Dispensary**, a five-chamber dungeon with its own architecture, its own notes and a great deal of Sacred Syrup.
- **Vul Mun Hat**, a three-word shout that calls him to your side in battle. He hurts everyone nearby. You are nearby.
- Custom sound, six loading screens and a handbill in your pack that doubles as the settings menu.

## Install

You need Skyrim Special Edition or Anniversary Edition. Nothing else: no SKSE, no SkyUI, no DLC.

1. Download `HatMan.zip` from the [latest release](https://github.com/rossgoodwin/hatman-skyrim/releases/latest).
2. Install it with Vortex or Mod Organizer 2 (drag the zip in, enable it). By hand: unzip into `Skyrim Special Edition/Data` and tick `HatMan.esp` in the Creations or Mods menu.
3. Load any save, or start a new game. Within a few seconds a handbill and six bottles appear in your pack.

`HatMan.esp` is a light plugin, so it does not use up a load order slot. Load order does not matter. The mod edits no vanilla records, so it should not conflict with other mods.

**Followers** cannot walk around inside the Dispensary. Leave them outside. He only invited you.

**Uninstalling:** use "Make him leave" in the handbill, save, then remove the mod. As with any scripted mod, a save from before you installed it is the clean way back.

## Settings

Read the handbill (*Common Disease?*, under Books) to choose three, five or eight doses, to make him leave, or to go straight to the Dispensary. In the console, `set HatMan_HauntHours to 6` shortens a visit and `set HatMan_HoursPerDose to 2` makes doses wear off faster.

## How it was made

There is no Creation Kit in this project. The whole mod builds from the files here:

| Step | Where |
| --- | --- |
| SVG profile curves, which every model is generated from | `art/svg.py`, `art/svg/` |
| Sculpting, cloth, texture painting, rig and animation | `art/sdf.py`, `parts.py`, `tex.py`, `bake.py` |
| The Dispensary: geometry, collision, placement | `art/dungeon.py` |
| NIF and DDS export | `art/export.py`, `dexport.py`, `dds.py`, `tools/mknif.cpp` |
| Sound, synthesized from noise and sine waves | `art/audio.py` |
| Plugin (`HatMan.esp`) and all the words in it | `tools/esp.py`, `tools/content.py` |
| Scripts | `mod/source/scripts/` |
| A small Papyrus virtual machine and the play-through tests | `tools/pexvm.py`, `world.py`, `test.py` |

`mod/` is the finished Data folder. `./build.sh` rebuilds it on Linux. See [docs/TESTING.md](docs/TESTING.md) for a ten-minute test route.

## Credits

Models, scripts, sound and writing by Ross Goodwin, with Claude. The idea came from Ross's brother Graham. So did the hat. Graham and the Hat Man have never been seen in the same room.

The game logic is inspired by [*LSD: Dream Emulator*](https://www.ebay.com/sch/i.html?_nkw=LSD+Dream+Emulator+PlayStation) for the original PlayStation. That game is, fundamentally, about someone following you around. So is this mod.

Built with [nifly](https://github.com/ousnius/nifly), [papyrus-compiler](https://github.com/russo-2025/papyrus-compiler), [Blender](https://www.blender.org), the [xEdit](https://github.com/TES5Edit/TES5Edit) record definitions, [Mutagen FormKeys](https://github.com/Mutagen-Modding/Mutagen.Bethesda.FormKeys) and [PyNifly](https://github.com/BadDogSkyrim/PyNifly)'s notes on the file formats.

The Elder Scrolls V: Skyrim belongs to Bethesda Softworks. This is an unofficial fan project. All models, textures, sounds and text here are original. Potions in the mod are fictional; if you are taking real medicine, one dose means one dose.

## License

[MIT](LICENSE), copyright 2026 Ross Goodwin. It does not cover the song "The Hatman Cometh" and the web fonts on the mod page, which keep their own terms; and the script declarations in `tools/papyrus-headers/`, to the extent they belong to Bethesda. Skyrim itself belongs to Bethesda.
