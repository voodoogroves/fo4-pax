# The King in Yellow: what the game files say

Looked up on the Deck, 2026-12-31, from `Fallout4.esm`, its archives and the script sources. **Read, not played.** The design is in [`notes.md`](notes.md).

## 1. The darts (the suit's effects and the rod)
Each dart is a potion record holding plain magic effects, with no script: one each, three in Mind Cloud. So they can go in our own spells, for the suit, and in our own darts, with our own numbers. What each piece does: [`notes.md`](notes.md), "The mechanics". Mind Cloud and Endangerol are there too.

| Effect on them | Dart | Effect | Strength, time | Never works on |
|---|---|---|---|---|
| Stare | Pax `00058AF7` | Calm `000644DA` | 999, 30 s | Poison-immune |
| Fear | Yellow Belly `00058B0E` | Demoralize `000628EA` | 95, 10 s (its text says 30) | Poison-immune |
| Frenzy | Berserk `00058AE9` | Frenzy `000628E7` | **10**, 120 s | Robots, synths, turrets, protected people, poison-immune, the player |
| Collapse | Lock Joint `00058AF4` | Paralyze `000628EB` | None, 10 s | Anyone in power armor, `ImmuneParalysis`, poison-immune, the player |

- **Level limit, might:** for calm, fear and frenzy the strength is probably the highest level affected, as in Skyrim. Then Pax works on everyone and Berserk hardly on anyone, and raising the limit is one number. Test Berserk's 10 against 999 on the same enemy.
- **"Poison-immune" is the perk `ImmuneToPoison` `000A2776`.** To reach more enemies, copy the effects and drop that condition.
- **Stare and fear do not rule out the player, companions or settlers.** Ours need their own check for enemies only.
- **Mind control has no dart.** It is Intimidation's command: `HoldupCommandEffect` `001C504F`, script `holdupCommandEffectScript`. It makes the target a teammate who takes orders, and undoes that when the effect ends. It holds one victim at a time, has its own chance roll, and plays a player voice line. For the rod's dart: our own short script doing the same without the scene.
- Still open: whether a shot ends the stare.

## 2. How Dunwich does its visions
Script `DN033_PlayerMoveScript`; cell `DunwichBorers01` `00049B72`. **Despite its name it never moves the player.**

1. A trigger box fires once. VATS is turned off and invisible walls are switched on.
2. A sound, a flash (image space modifier), 0.1 s, then the "past" group is switched on. The "present" group is tied to it as its opposite, so it goes away by itself.
3. Half a second later, a second, lasting screen warp.
4. After 10 s, or on leaving through a second trigger: sound, flash, everything back.

- Our plan (two groups, a flash, a switch) is the same thing. The first vision is small: 25 past objects, 46 present. The big chamber: 230 and 83, plus a second past group of 527.
- The suit in the doorway can be one more object in a switched group. Whether power armor switches on cleanly is still to test.
- **We have to add:** holding the player still. Dunwich only walls them in.
- The script is short enough to write our own.

## 3. Who calls you King
- **Spoken "Majesty" exists: Hancock, "So long, your Majesty."** `0012615B`, 1.9 s. **Piper: "So long, your Highness."** `00162DCB`, 1.7 s. Both are lines companions say to *enemies* as a fight starts, not to the player.
- Those are the only two base game lines that use a title this way. No "my king", "my queen", "my lord" or "my lady". The DLCs were not searched.
- Hancock also has "I'm your king now!" `0012615C`.
- **Codsworth has both names,** each in a file for a man and one for a woman: `sound\voice\fallout4.esm\robotmrhandy\king_m.fuz`, `king_f.fuz`, `queen_m.fuz`, `queen_f.fuz`. **Heard by the owner, 2026-12-31: "Mister King", "Miss King", "Mister Queen" and "Miss Queen".** So the title follows the player's sex and either name works for anyone. "Prince", "princess" and "sir" are there too.
- **They are loose files named by word, with no dialogue record,** so the `Say` script call cannot reach them. Hancock's and Piper's lines do have records.
- **To try for the whisper:** `Say` can play a line inside the player's head (`abSpeakInPlayersHead`). It takes a whole topic, and this one holds all of Hancock's fight lines, so we need a topic of our own that shares his line. If that fails, a sound record that points at the file. Neither tried.
- Listening copies: `work/audio/king/` in this worktree, never committed.

## 4. Maxson's cape
- Models `meshes/armor/knightunderarmor/mcapemaxon.nif`, `fcapemaxon.nif` and `capego.nif` (on the ground). One texture, `maxoncape_d.dds`, red outside, gray-brown lining. No armor, armor addon, material swap, static or misc record uses the models.
- **The clasp is its own piece,** not painted on the cloth: a small round brooch at the neck, tied to the chest, with its own disc on the texture. It can be repainted black with the gold Sign, or swapped for our own model.
- **There is a second emblem:** a belt round the ribs with a large round buckle. Also separate, so it can be left off.
- **The cloth is one texture area for the outside and one for the lining,** so dusty yellow is a recolor. The dirty, tattered hem is already painted in.
- It is tied to the human body's bones (chest, collarbones, upper arms, spine, pelvis) and cut for a person. Over power armor it has to be widened and tied again.

## Where this stands (2026-12-31)

**Decided (owner)**
- The King in Yellow is episode 3; episode 2 is Kaiju, Aegis and Mercury.
- The work was split into three sessions: these lookups, the crown and Sign, and the cloth over a T-60.

**Rejected:** nothing by the owner in this session.

**Proposed, not answered**
- Codsworth says "Mister King" or "Miss King", never Queen: the suit is the King, whoever wears it.
- Hancock's "So long, your Majesty" is the whisper from nowhere.

**Untested:** everything above, apart from the owner hearing Codsworth's four recordings. In particular:
- whether an effect's strength is a level cap (Berserk's 10 against 999)
- whether a shot ends the stare
- Command (mind control) from our own script, now for the rod's dart
- power armor switching on cleanly behind the player
- playing Hancock's or Codsworth's line from a script
- the cape recolored, widened and tied to power armor

**Next step:** the three tests in [`notes.md`](notes.md), "The mechanics", in the test mod `PAX3`. They replace the five-pulse aura test (2027-01-01).
