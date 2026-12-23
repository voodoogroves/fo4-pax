#!/usr/bin/env python3
"""The Sapper T-51 set's records, for build_plugin.py: so far one craftable piece, the torso with the Handy's pincer arm
(models/writesapper.py: PAX\\Armor\\SapperTorso.nif). Standard library.

It is the Cherry Bomb recipe pattern (build/cherrybomb.py `piece`): a copy of the vanilla T-51 torso with our model, the
name ("T-51" reads "Sapper"), a locked default combination (Kinetic Dynamo, Lining C) and no mod keywords but paint.
No effects yet. The recipe's extra part is a placeholder (connecting rods) until the owner picks one.
Ids `0x02000955` to `0x02000958`, never reused.
"""
import cherrybomb
import settext

TEXT = settext.read_text("sapper", parts=("torso",))      # add a part here when its piece is built

TORSO = (0x00140C51, 0x001739BC, (0x02000955, 0x02000956, 0x02000957, 0x02000958), "PAXSapperTorso",
         TEXT["torso"]["name"], r"PAX\Armor\SapperTorso.nif",
         TEXT["torso"]["description"])
cherrybomb.SLOT["PAXSapperTorso"] = 0x1D0331                      # Kinetic Dynamo
cherrybomb.EXTRAS["PAXSapperTorso"] = ((cherrybomb.CONNECTING_ROD, 3),)


def groups():
    """The set's records as (tag, [records]) groups, for build_plugin.build() to merge into its own."""
    cherrybomb.CLONED.clear()
    mods, armo, cobj, naming, _ = cherrybomb.piece(*TORSO, words=TEXT["general"])
    return [("INNR", [naming]), ("ARMO", [armo]), ("COBJ", [cobj]), ("OMOD", mods)]
