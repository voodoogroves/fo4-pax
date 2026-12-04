# PAX future options (not core)

Owner, 2026-12-02: five ideas to keep as **future options, not core for now**. None is planned for the first release (two to three sets plus the advanced training; see the handoff). Shared goal and rules: [`../common.md`](../common.md). Tags: *(search)* from web search results only, no mod page opened; *(proven)* done here; *(inferred)* reasoning from the notes and the game's records, untested. Rough order, easiest first: 2, 3, 1, 5, 4.

## 1. A mine that spawns a temporary turret
- **Idea (owner):** deployed like a mine, but instead of exploding it creates a turret that lives until its health runs out or its time does.
- **Prior art** *(search)*: a throwable spawner that makes a turret about 5 seconds after landing, 18 types ([Nexus 91563](https://nexusmods.com/fallout4/mods/91563)); Deployable Turret Pack 2, portable turrets thrown like mines, retrievable and redeployable ([11465](https://www.nexusmods.com/fallout4/mods/11465?tab=description)); turret grenades in a grenade pack ([47301](https://www.nexusmods.com/fallout4/mods/47301?tab=description)); a Nuka-World grenade that summons an alien turret with a tesla rifle ([58469](https://www.nexusmods.com/fallout4/mods/58469)). An expiring turret was not described in the snippets.
- **How** *(inferred)*: a mine or grenade record whose use places the turret actor; a script timer removes it when the time is up; its own health ends it otherwise. A few turrets at once should cost little.
- **Open:** which turret actor and faction; whether it draws ammo; cooldown or cost so it is not spammed.

## 2. A device that shoots on its own in combat
- **Idea (owner):** a worn device that, in combat, occasionally fires without the player's control.
- **We already have the pattern** *(proven)*: the Scrappy torso's volley (`PAX:TorsoVolley`) runs while worn, watches for a block every 0.1 s and fires a fan of pellets from invisible points; shots from the points give the wearer no XP, so one more is fired by the wearer (Alexandria `fo4-papyrus`).
- **How** *(inferred)*: check for combat about once a second, pick a target, fire. A one-second check is cheap; the costs are spawning objects and many shots at once, so make the firing points beforehand and delete what is spawned.
- **Care:** friendly fire (companions, settlers), who gets XP, save bloat from left-over references.

## 3. Mounted guns
- **Two patterns.** Equippable weapons that look shoulder-mounted *(search)*: a shoulder machine gun ([87191](https://nexusmods.com/fallout4/mods/87191)), a shoulder M2 Browning ([59277](https://www.nexusmods.com/fallout4/mods/59277); its author calls burst fire in third-person power armor an engine limit that needs custom animations), an autocannon ([92509](https://www.nexusmods.com/fallout4/mods/92509)). How they are held or animated was not in the snippets. And the pattern used here *(proven)*: guns that are only model parts of a piece, with a script firing a hidden weapon (the Scrappy rack).
- The grenade-slot and shoulder-weapon ideas are already in [`../secondary-weapons/notes.md`](../secondary-weapons/notes.md); this is the same family.

## 4. Animations inside power armor
- **Idea (owner):** an out-of-armor action (stepping forward to use a crafting station, kneeling like the power armor station move) done inside the armor.
- **Why it is hard** *(inferred, search)*: power armor has its own skeleton (`PowerArmorRace`, Alexandria `fo4-power-armor`), so human animations do not carry over; new ones would have to be made for it. A forum thread says third-person animation is a complex system of many files and that some vanilla animations crash when converted ([thread](https://forums.nexusmods.com/topic/5702952-alternate-power-armor-animations)).
- **What exists** *(search)*: a Blender power armor animation rig and guide, updated through 2025 ([81279](https://www.nexusmods.com/fallout4/mods/81279)); an idle that plays only in power armor ([51380](https://www.nexusmods.com/fallout4/mods/51380)); quicker enter and exit animations and a "heroic" empty idle ([4408](https://nexusmods.com/fallout4/mods/4408)).
- **Not tried:** authoring or playing an animation. Treat as unproven.

## 5. Slimmer, skin-tight power armor
- **Idea (owner):** an Assaultron-style suit closer to a second skin.
- **Prior art** *(search)*: TALOS Exoskeleton Redux, an alternative that slims the frame ([62003](https://www.nexusmods.com/fallout4/mods/62003?tab=description)); a custom skeleton mod ([51180](https://www.nexusmods.com/fallout4/mods/51180?tab=posts)); Skin Armor Craft, which changes how parts look and keeps their stats ([24800](https://www.nexusmods.com/fallout4/mods/24800)). No skin-tight Assaultron-style suit turned up.
- **Why it is big** *(inferred)*: the bulk is in the frame model and the skeleton's proportions, so a slim suit needs a new frame and new pieces. That is modelling new geometry, not kit-bashing existing shapes as the Scrappy and Super T45 sets do. Feasible; a separate project.
