# The Hat Man

A Skyrim Special Edition mod about reading the label.

![He is at the foot of the bed](docs/img/bedside.jpg)

One Potion of Cure Common Disease cures common disease. Drink five and the Hat Man comes to see what is keeping you up. He only hurries when you are not looking at him.

**[Download the latest release](https://github.com/rossgoodwin/hatman-skyrim/releases/latest)** | [Mod page](https://rossgoodwin.com/hatman-skyrim/) | [Report a problem](https://github.com/rossgoodwin/hatman-skyrim/issues)

> **Status: first public build.** Every script has been run against a simulated Skyrim, and every record, mesh and texture has been checked by a second program. It has not had a long play-through in the real game yet. Make a save first, and please file what you find.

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

Built with [nifly](https://github.com/ousnius/nifly), [papyrus-compiler](https://github.com/russo-2025/papyrus-compiler), [Blender](https://www.blender.org), the [xEdit](https://github.com/TES5Edit/TES5Edit) record definitions, [Mutagen FormKeys](https://github.com/Mutagen-Modding/Mutagen.Bethesda.FormKeys) and [PyNifly](https://github.com/BadDogSkyrim/PyNifly)'s notes on the file formats.

The Elder Scrolls V: Skyrim belongs to Bethesda Softworks. This is an unofficial fan project. All models, textures, sounds and text here are original. Potions in the mod are fictional; if you are taking real medicine, one dose means one dose.
