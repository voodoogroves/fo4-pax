# Pack Bear-Owl (X-01 chassis)

Owner's look, 2026-12-11. Built as a test mod (`build/test/bearowl.sh`, MO2 mod "PAX BearOwl Test", PAX profile): `models/writebearowl.py --piece rarm|larm|body|lleg|rleg` merges fur and feather cards into the vanilla X-01 models; `models/mockup_bearowl.py` is the flat-colour mockup.

## Settled by playing

- Cutout fur and feather cards (the Pack's own shader, copied) work on a power armor mesh. Spike 2 is passed.
- Light fur (25 cards per 100 square units) looks the same as full (70); the light one is the one kept. Arm adds about 12k triangles, the back about 9.5k, a leg about 6.8k.
- Test profiles need loose files switched on (`bInvalidateOlderFiles=1`, empty `sResourceDataDirsFinal`), or custom meshes do not load.
- Each piece needs its own naming rule (INNR) to read "Bear-Owl ..."; the game names pieces from the rule, not from the record's name.

## Built (played unless noted)

- Right and left arm: fur on forearm, dome and elbow; layered feather fan on the shoulder band, fur fringe over their tops. Back: fur on the neck cowl, feathers hanging from the top of the back plate.
- Legs: fur on the red shell, each card on the bone of the nearest shell vertex (not yet played).

## Owner's list, still to do

- Claws on the feet (no fur on the feet), claws on the arms and a punching-damage bonus.
- **Jump height bonus** (owner, 2026-12-11, "because reasons"): not designed yet.
- Bird mask on the helmet (may be larger; chop the helmet back so nothing pokes through).
- Feather necklace on the collar; **fur under the necklace** (owner's idea, to try).
- The beak sticks out below the chin line in the mockup; offered to shorten it.
- Frame rate on the Deck is not measured yet (suit adds about 34k triangles with both arms and the back).
- Fur dark patches (a few cards lit as if facing inward): left for now, owner is fine with it.
