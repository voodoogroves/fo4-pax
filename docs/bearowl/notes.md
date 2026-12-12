# Pack Bear-Owl (X-01 chassis)

Owner's look, 2026-12-11. Built as a test mod (`build/test/bearowl.sh`, MO2 mod "PAX BearOwl Test", PAX profile): `models/writebearowl.py --piece rarm|larm|body|lleg|rleg` merges fur and feather cards into the vanilla X-01 models; `models/mockup_bearowl.py` is the flat-colour mockup.

## Settled by playing

- Cutout fur and feather cards (the Pack's own shader, copied) work on a power armor mesh. Spike 2 is passed.
- Light fur (25 cards per 100 square units) looks the same as full (70); the light one is the one kept. Arm adds about 12k triangles, the back about 9.5k, a leg about 6.8k.
- Test profiles need loose files switched on (`bInvalidateOlderFiles=1`, empty `sResourceDataDirsFinal`), or custom meshes do not load.
- Each piece needs its own naming rule (INNR) to read "Bear-Owl ..."; the game names pieces from the rule, not from the record's name.

## Built (all played 2026-12-11; owner: "looks good")

- Right and left arm: fur on forearm, dome and elbow; layered feather fan on the shoulder band, fur fringe over their tops.
- Torso: fur on the neck cowl, feathers hanging from the back plate; a front collar of the mask's curved crest feathers rooted low on the chest (`COLLAR_*` in the writer) under a small fur scarf. The necklace was tried and dropped.
- Legs: fur on the red shell, each card on the nearest shell vertex's bone; three claws per foot (four were laid, the outermost hung off the foot).
- Helmet: the Pack bird mask leaned back 14 degrees and set so its eyes meet the helmet's (`MASK_AT`), three layers of feathers pressed onto the crown with a fur fringe over their roots. The helmet face is not chopped; nothing pokes through.
- The ids 0x0100091C-0x0100091F are the helmet; the next free test id is 0x01000920.

## Owner's list, still to do

- Claws on the arms and a punching-damage bonus.
- **Jump height bonus** (owner, 2026-12-11, "because reasons"): not designed yet.
- The beak sticks out below the chin line in the mockup; the owner has not asked to shorten it in game.
- **A new name** may replace "Bear-Owl" (owner is researching names and overlap); it lives in the naming rules and piece names only.
- Frame rate on the Deck is not measured yet (the set adds about 50k triangles, plus about 6k for the helmet and collar).
- Fur dark patches (a few cards lit as if facing inward): left for now, owner is fine with it.
