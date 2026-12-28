# Big Brother (was Super T-45 until 2026-12-27): notes

Earlier notes: [`../sets/notes.md`](../sets/notes.md).

# From the roadmap (moved here word for word, 2026-12-23)

History and findings. Where it disagrees with [`sheet.md`](sheet.md), the sheet is right.

### T-45 (Super T45)
- State: built and played. Six pieces, shield, +1 STR each, full-set disguise.
- Planned, nothing built: disguise voice lines.
- Left out: wolf hood, bear arm.
- Needs: Far Harbor textures (cowl); Scorched Sierra CC only if its arm is used.
- **Balance pass plan (owner, 2026-12-22, planning only, nothing built; not yet logged).** Rule for the pass: the strong unique effects move to the torso or helmet; "mod" in the owner's shorthand means a special ability, a vanilla mod or a custom enchantment. Super T45 plan:
  - **Lock all six pieces** the Cherry Bomb way (strip every `ma_` keyword but T-45 and Material, no slots), **Lining C** fixed (+40 DR / ER a piece; full set about 740 / 550, from 500 / 310 at Lining A). Strength stays the one effect on the arms, legs and helmet (+1 each; owner is happy with that). Lost by locking: the Motion-Assist Servos option (+2 STR).
  - **Left arm:** Braced lining (own copy "Lining C, Braced", the Bulwark pattern in `build/sentry.py` `LINING_PLUS`) in place of the shield perk. **Torso:** gets the shield perk (while blocking: explosions x0.5, all damage x0.8) plus +1 STR. **Helmet:** the disguise (see below) plus +1 STR.
  - **Braced, read from the game files (2026-12-22):** vanilla `mod_armor_Universal_Lining_LimbArm_BetterBlocking` `0x1833A0` (the metal version is `0x194093`): enchantment `enchArmorBlockMod` with one effect, `ArmorBlockModEffect` `0x18330F`, magnitude 25; an actor value `0x18330E` set to 15; two float properties (0.25 and 0.2, same as the Lining F pair slot). Not measured in game: what 25 means in percent of blocked damage. Bulwark's left arm already uses it (Lining F plus these entries).
  - **Stacking risk:** the shield perk alone took a grenade to 0 while blocking (2026-12-01 test), so Braced on the arm plus the perk on the torso may be too much. Plan: measure Braced on the Bulwark arm first (block a known hit with and without), then trim the perk (all-damage x0.8, explosions x0.5) if needed.
  - **Disguise, how it works now (read 2026-12-22):** `PAX:SuperPiece` runs from an effect on every piece's enchantment and counts worn pieces in the global `0x8EE`; at six it adds the ability (`PAX:SuperDisguise`, spell `0x8EC`) and below six removes it. So the ability is already a full-set bonus, not tied to a piece. Helmet options were A (leave), B (helmet alone grants it), C; **owner chose C (2026-12-22):** keep the counter on all six but let only the helmet's effect add and remove the ability, so it needs the set and reads as the helmet's. Test values to settle before release: 20 s quiet time, the on-screen "PAX disguise" messages.
  - **Build work this implies (later):** the Super pieces are made with the older pattern (vanilla default combination, model mod swapped, `super_arm`/`SUPER_PIECES` in `build_plugin.py`); the lock needs the Cherry Bomb `piece()` pattern or an equivalent. Lining C and Braced costs go in the recipes (two perk checks at most). Names and text move to a new `docs/super/text.md` the build reads. Ids stay (never renumber); pieces already crafted keep old effects until crafted again, so test on a clean save.
  - **Still open from before:** paint leaves the green alone (stripping the mod keywords may settle it); companion hits on the disguise; save and reload with all six pieces.
