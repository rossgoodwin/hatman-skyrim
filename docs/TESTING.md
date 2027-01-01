# Test route (ten minutes)

> [!CAUTION]
> This mod may scare you to death. In rare cases, a sudden scare can trigger a heart attack or a dangerous heart rhythm. This mod has sudden loud sounds, flashing images and camera shake. Do not play it if you have a heart condition or photosensitive epilepsy. Stop if you feel unwell, and get medical help if you have chest pain, faint or have a seizure. Read the [full warning](../README.md) first. Bring salt.

Make a save first. Open the console with `~`.

1. **Load in.** After about ten seconds: "Someone has left medicine in your pack. And a handbill." Check Potions (6) and Books (1). Look at the bottle and the handbill in the inventory: are they upright and readable?
2. **Drink one at a time**, five in all. Messages change each time. On the fourth, someone tall stands ahead of you and is gone.
3. **Fifth.** Fade to black, then he is in front of you with a message box. Pick any answer. You get controls back and a calling card with a journal marker.
4. **Watch him,** then **turn your back** for a few seconds. He should be closer each time, and the footstep should come from him. Let him catch you once.
5. **Sleep** in any bed. He is there when you wake, then leaves.
6. **The Narrow Door:** follow the marker to the Guardian Stones, or use "Take me there" in the handbill. Console shortcut: `coc HatManDispensary`.
7. **The Dispensary:** pick up at least five Sacred Syrup, cross the gallery, use the bowl.
8. **The shout:** `Vul Mun Hat`, in a fight. Save before this one.

## What to look for

| Thing | Why it matters |
| --- | --- |
| He floats or sinks more than a few inches | he is placed at your height, not snapped to terrain |
| He faces the wrong way | heading sign |
| Too dark, too bright, too pink | lights and image space are guesses until seen in the engine |
| Loading screen shows his back or crops the hat | loading screen camera is the least certain part |
| You can walk through or get stuck on anything in the Dispensary | collision is a set of convex blocks |
| The Narrow Door outside is buried, floating or in someone's way | its spot is a vanilla marker |

If something fails, Papyrus logging helps: in `Skyrim.ini` under `[Papyrus]` set `bEnableLogging=1` and `bEnableTrace=1`, then attach `Documents/My Games/Skyrim Special Edition/Logs/Script/Papyrus.0.log` to an issue.
