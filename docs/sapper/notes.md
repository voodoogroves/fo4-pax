# Sapper: notes

# From the roadmap (moved here word for word, 2026-12-23)

History and findings. Where it disagrees with [`sheet.md`](sheet.md), the sheet is right.

### Railroad Engineer / Sapper (owner, 2026-12-10; on a second T-51 since 2026-12-13, Cherry Bomb has the first)
- Why: the game gives only the T-51 a Railroad paint (`PA_T51_Material_Railroad`, `Fallout4.esm`). The Railroad is the Commonwealth's hiding network and Pax is in hiding (an escaped synth, since 2026-12-29; never said in game), so this is the suit Pax kept ready to run in. The Railway Rifle is the Railroad's own spike gun.
- **Idea (owner):** a bonus to certain equipment only: tools. Nail guns, Railway Rifles, saw blade launchers, hammers, wrenches, tire irons.
- **Look (owner):** tools mounted on the armor in a usable way, **not haphazard like Scrappy**: strapped, looped and pouched like the Nuka-World **Operator** leg armor. Plus **two gantry/crane arms** like the ones on the Automatron robot workbench.
- **Tool weapons in the game:**
  - Base game player weapons: Pipe Wrench, Tire Iron, Lead Pipe, Sledgehammer, Anchor Hammer, Ripper, Railway Rifle, the pipe guns.
  - Creation Club `ccsbjfo4003-grenade.esl` (the grenade pack; the owner's "makeshift weapon pack", name not confirmed): **Nailgun**, **Saw Blade Launcher**, Pipe Grenade Launcher, Baseball Launcher, Piggy Bank Bomb and Mine, Chinese Grenade Launcher.
  - Robot-arm weapons only (nail guns and saws on Protectron, Handy and Gutsy bots): not player weapons.
  - Not the CC "Scavenger" pack (`ccrpsfo4001-scavenger.esl`): that is armor, a 12.7mm rifle and batons.
- **Bonus mechanism (open):** a perk entry with a weapon-tab condition. Keyword conditions are proven (`fo4-perks-and-damage`), but there is no "tool" keyword; the known keywords are broad (one-handed melee, two-handed melee, unarmed) and would include swords and bats. How to match specific weapons is unconfirmed; check the offline Creation Kit wiki, then test with a throwaway perk. Editing vanilla weapons to add a keyword is ruled out.
- **Strapped tools (rendered 2026-12-10):** the Operator light-armor legs (`meshes/dlc04/armor/operators/dlc04_clean_cut_set_lightarmor01_leg...`) carry a **sledgehammer strapped to a thigh plate** and a **wrench through a loop with a pouch**; the tool, straps and pouch look like separate shapes. Needs Nuka-World. Plan: lift tool, strap and pouch and fit each where it would hang (thigh, hip, back, forearm); the fitting method is in `fo4-fitting-to-the-player`. The strapped tools would be the weapons that get the bonus.
- **Crane arms (read and rendered 2026-12-10):** `BotStationArm_01` and `_02` in `dlc01/furniture/workstations/workbenchrobot/workbenchrobot.nif` (Automatron). The station is a round platform about 235 units wide with two jointed arms (a base plus links A to E, tool tips) and a hoist. Each arm is about 61 parts and 7,900 triangles, so trim or decimate; scale to about a third for a power armor torso. Rigid, mounted over the shoulders or back, holding the larger tools.
- **Pose (owner, 2026-12-10):** swan neck style: the arms come up from the back or shoulder, arch over, and the tool end hangs down a little (not held straight out).
- **Mr. Handy arms (owner idea, checked 2026-12-10):** two Handy arms on a back mount, one with a **blade** (saw hand) and one with a **pincer**, posed swan neck (the reverse of the Handy's hang-down-then-up curve). Source: `actors/robot/characterassets/mrhandy.nif`, shapes `Arms:0` and `Arms:1`. Segments are about 200 to 250 triangles each (workbench arms are about 7,900), each skinned 100% to one bone (`LArm_1`, `RArm_1`, `MArm_1`, `LArm_Palm`), so rebinding to power armor bones gives rigid parts. Saw records: `MrHandy_Hand_*_Saw`, `DLC01MrHandyBuzzBlade`. Pose is set at build time by re-seating the segments as a fixed chain.
  - Still to check: render the hand pieces to pick blade and pincer; confirm the arm shapes separate cleanly from the body (the mesh is posed oddly in bone space). Preferred over the workbench arms because of the triangle count.
- **Simpler arm options:**
  - `macmechtrackarmb01` (Automatron `mechanisttrackarm/`): 13 parts, 880 triangles; a pincer hand, not a whole arm. Best candidate for a hand on an arm we generate ourselves (cylinders for the links).
  - Heavier than the workbench arm: `macrobotarm01` (7,500 triangles), `macrobotarm02` (16,700), `indmachinerobotarm01` (11,900), `indmachinerobotarm02` (17,100), `macmechtrackarma01` (26,100). `macrobotarmgantry01` has the same counts as `macrobotarm01`.
  - Also named, not opened: the boat crane (`setdressing/boats/crane_01`), the Institute synth-lab arm (`inssynthproduction`), a forklift.
- Look ideas still open: signal lantern, dead-drop pouches, the Automatron Handy "construction" armor parts (`dlc01/robot/parts/handy/handyconstruction...`, not opened).
- **Brainstorm 2026-12-13 (owner, chat; nothing built, nothing checked in the game files yet):**
  - **Frame:** a second T-51 (Cherry Bomb has the first). Effects are tied to the single piece for now; if one proves too strong, tie it to the full set or add another limit.
  - **Look, neck:** a gorget-style neck guard patterned on the heavy combat armor's neck protector, to read as bomb protection. Source mesh not yet found.
  - **Look, arm (changes the "two arms" idea above):** ONE inverted Mr. Handy arm, swan neck, rising off the **left** back or shoulder. The owner thinks this came up in an earlier session; no record of it was found in past chats, so treat it as the owner's idea. Blade-or-pincer choice still open.
  - **Look, belts and legs:** tools and pouches on the belt and legs like the heavy Operator armor (the notes above name the Operator light-armor legs; the heavy set is not yet checked).
  - **Torso:** explosion damage reduction, dense and/or padded (the owner's words; whether these are real vanilla mods or something we write is unchecked). Either both on the torso, or one on the torso and one on an arm. Working lean: dense on the torso, padded on an arm (not confirmed).
  - **Arms:** the usual unarmed bonus is replaced by a damage bonus for tool-type weapons (the tool list in "Idea" above). Same open mechanism question: matching specific weapons by perk condition. Melee tools are likelier to group cleanly than the nail gun, Railway Rifle and saw blade launcher.
  - **Legs:** a **reduction** (not immunity) in incoming stagger. Another modder's work shows leg-plus-torso stagger effects are buildable, and the vanilla pneumatic torso mod reduces incoming stagger by 1; whether a power armor piece can use that effect is unchecked. Note in `compatibility.md` that stagger mods from others could overlap.
  - **Head:** undecided; the owner wants to read the game files first. Candidates: a visor that boosts hacking and lockpicking (Pack Pouncer already has Detect Life, so this keeps the helmets distinct), or a mine and trap highlight (feasibility unknown).
  - **Numbers:** none chosen (explosion reduction, damage bonus, stagger points).
- Perk idea (open): quiet and tidy; Suit Lockpick fits here.
- Caveat: the Railroad is a faction, though an off-center one. Alternative with no faction: a dockside rigger.
- Motion: see "Animation" in section B (rigid arms; idle motion is a post-1.0 question).
- Also on file: the Nuka-World T-51 ideas (Nuka radiation helmet mod, "Liquid Diet", Mr. Frosty propellers, Nuka boost); see Post-1.0.
- Needs: Automatron (arms), Nuka-World (Operator parts), the grenade CC (nail gun, saw blade launcher).

## Built 2026-12-26: what differs from the plans below (not played)
- **Tools are matched with `GetIsID` (function 72), one condition per weapon, joined with OR.** Nuka-World's Scav magazine perk (`DLC04_PerkMagPerkScav02`) does exactly this on the same entry point, so it is no longer a question. `IsInList` is used only for the Creation Club tools: the torso's script adds them to a list when the pack is there, so the pack is not a master and not required.
- **The sight's list starts from vanilla's own:** `terminalHackerTurretExplosives` (`0018BC50`: armed mines as their projectile records, trap bombs, a gas tank), which a hacked turret's script finds with `FindAllReferencesOfType`, the call the sight uses. The build adds everything whose destruction sets off a tank, gas or car explosion.
- The glow is a vanilla effect shader, one of three: `PowerArmorTargetingHUDFXS`, `DetectLifeHostileFXS`, `DetectLifePATargetFXS`. Whether a shader shows on a tank, a car or a mine is not known.
- The Railroad paint has a mod of its own with a bonus and a quest behind it. The suit does not use that mod, only its materials.
- `writesapper.py` read Mr. Handy from a file unpacked by hand in `work/`; it now reads the build's own. The torso came out byte for byte the same.

## Handy: longer throws (researched 2026-12-24, **dropped by the owner 2026-12-26**)

Built and played: the throws went farther, but the aiming arc still showed a normal one. Taken out; kept here so it is not tried again.

**One hidden perk on the torso, no script, no F4SE.** The perk multiplies the speed of what you throw; faster means farther.

- **Entry point 103, `Mod Actor Grenade Speed Mult`**, function 3 (multiply), **1 condition tab** (perk owner only). The number is from xEdit's source (`wbDefinitionsFO4.pas`); the tab from a modder's notes, below. xEdit's issue #215 lists it as unused in vanilla, so there is no vanilla perk to copy from.
- **Same chain as Super T-45's shield perk:** copy `super_arm_effects()` in `build/build_plugin.py` (perk, a copy of the vanilla add-perk effect, one constant enchantment on the armor record's `EITM`). Ids from Sapper's block in `build/MAP.md`.
- The perk's entry, in that style:

```python
GRENADE_SPEED, HANDY_THROW = 103, 1.4       # Mod Actor Grenade Speed Mult

body += [sub("PRKE", bytes((2, 0, 0))), sub("DATA", bytes((GRENADE_SPEED, 3, 1))),
         sub("EPFT", b"\x01"), sub("EPFB", struct.pack("<H", 0)),
         sub("EPFD", struct.pack("<f", HANDY_THROW)), sub("PRKF", b"")]
```

- The tool damage can be a second entry in the same perk, numbered 1 in `EPFB`. The torso's one worn enchantment holds everything it does.

**Start at 1.4.** By plain physics distance grows with the square of the speed: 1.25 is about 1.5 times as far, 1.4 about twice, 1.7 about three times. Not measured in game.

**Evidence**

| Source | Says | Trust |
|---|---|---|
| Modder's notes, fallout.wiki `User:Alegendv1` (search excerpt only; the page refuses automated reads) | The entry speeds up the thrown grenade, not the animation. Thrown far enough, it may never explode. Speed also changes the bounce | Good |
| Thorgosh's Perk Overhaul, Nexus 16765 | A perk that throws grenades 50% farther. Method not stated: open it in xEdit if ours fails | Good for the idea |
| Nexus forum topic 9532268 | A perk with this entry at 9999 threw very far, and still did after the mod was removed | Weak: VR, where throwing differs |

**To check in game**
- [ ] Farther than without the torso, from the same spot
- [ ] Torso off: back to normal, also after save and reload
- [ ] The fuse: does it blow up in the air before landing?
- [x] The aiming arc (Demolition Expert 2) still shows where it lands: **no** (played 2026-12-26). The perk only switches the arc on (entry point 133, set to 1); no game setting for it was found
- [ ] Mines and Molotovs: farther too?

If the entry does nothing, drop longer throws from Handy. A script that throws a faster copy is more work and more fragile than it is worth.

## Handy: tool damage, how to build it (2026-12-24, researched)

**A list of exact weapons, no script.** A second entry in Handy's perk: more attack damage (entry point 35, multiply, 3 condition tabs, as Scrappy's old arm perks), only when the weapon is on our list. Matching goes by the weapon's record, so mods and renaming do not matter.

- **Condition, proven 2026-12-26 on the two Creation Club guns (Pip-Boy: Saw Blade Launcher 97 to 121, Nail Gun 11 to 13):** `IsInList` (function 372) on the weapon tab (tab 1), pointing at our own form list (`FLST`). New Vegas perks do this. **Fallback:** one `GetIsID` (72) per weapon joined with OR, or `GetEquipped` (182) on the owner tab.
- **Start at +25%** (proposed).
- **Creation Club weapons go straight in the list,** which makes their pack a master and a requirement. That is allowed.
- Read each weapon's record before adding it. Uniques may be records of their own.

| Weapon | From | On the list |
|---|---|---|
| Pipe Wrench, Tire Iron, Lead Pipe, Sledgehammer, Railway Rifle | Base game | Yes |
| The Pack's sledgehammer (`DLC04_Sledgehammer_Pack`, `01046A29`): a record of its own, missed at first, found in play 2026-12-26 | Nuka-World | Yes |
| Anchor Hammer (check which file it is in) | See the tool list above | Yes |
| Nail Gun (its name in game; the record says Nailgun), Saw Blade Launcher | Creation Club grenade pack, `ccsbjfo4003-grenade.esl` | Yes |
| Ripper | Base game | No (owner) |
| Pipe guns | Base game | No (proposed): homemade, not tools, and too many |
| Super Sledge, Machete | Base game | No (owner, 2026-12-24): strong enough already |
| Pole Hook, Meat Hook, Harpoon Gun | Far Harbor | No (owner, 2026-12-24): strong enough already |
