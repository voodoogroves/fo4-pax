"""The vanilla perk chart, so a SPECIAL point that holds up a perk is never traded away (owner, 2026-12-28). Used by training.py.

CHART: for each stat, the first rank of the perk at 1 to 10, as (editor id, name); where men and women get different records, both, men's first.
forms() finds the records and stops the build if one does not ask for that stat at that level. Perks added by other mods are not known here.
"""
import struct

CHART = {
    0x2C2: (("IronFist01", "Iron Fist"), ("BigLeagues01", "Big Leagues"), ("Armorer01", "Armorer"), ("Blacksmith01", "Blacksmith"), ("HeavyGunner01", "Heavy Gunner"),
            ("StrongBack01", "Strong Back"), ("SteadyAim01", "Steady Aim"), ("Basher01", "Basher"), ("Rooted01", "Rooted"), ("PainTrain01", "Pain Train")),
    0x2C3: (("Pickpocket01", "Pickpocket"), ("Rifleman01", "Rifleman"), ("Awareness", "Awareness"), ("Locksmith01", "Locksmith"), ("DemolitionExpert01", "Demolition Expert"),
            ("NightPerson01", "Night Person"), ("Refractor01", "Refractor"), ("Sniper01", "Sniper"), ("Penetrator01", "Penetrator"), ("ConcentratedFire01", "Concentrated Fire")),
    0x2C4: (("Toughness01", "Toughness"), ("LeadBelly01", "Lead Belly"), ("LifeGiver01", "Life Giver"), ("ChemResistant01", "Chem Resistant"),
            ("Aquaboy01", "Aquaboy", "Aquagirl01", "Aquagirl"), ("RadResistant01", "Rad Resistant"), ("AdamantiumSkeleton01", "Adamantium Skeleton"),
            ("Cannibal01", "Cannibal"), ("Ghoulish01", "Ghoulish"), ("SolarPowered01", "Solar Powered")),
    0x2C5: (("CapCollector01", "Cap Collector"), ("LadyKiller01", "Lady Killer", "BlackWidow01", "Black Widow"), ("LoneWanderer01", "Lone Wanderer"), ("AttackDog01", "Attack Dog"),
            ("AnimalFriend01", "Animal Friend"), ("LocalLeader01", "Local Leader"), ("PartyBoy01", "Party Boy", "PartyGirl01", "Party Girl"), ("Inspirational01", "Inspirational"),
            ("WastelandWhisperer01", "Wasteland Whisperer"), ("Intimidation01", "Intimidation")),
    0x2C6: (("VANS", "V.A.N.S."), ("Medic01", "Medic"), ("GunNut01", "Gun Nut"), ("Hacker01", "Hacker"), ("Scrapper01", "Scrapper"), ("Science01", "Science!"),
            ("Chemist01", "Chemist"), ("RoboticsExpert01", "Robotics Expert"), ("NuclearPhysicist01", "Nuclear Physicist"), ("NerdRage01", "Nerd Rage!")),
    0x2C7: (("Gunslinger01", "Gunslinger"), ("Commando01", "Commando"), ("Sneak01", "Sneak"), ("MisterSandman01", "Mister Sandman"), ("ActionBoy01", "Action Boy", "ActionGirl01", "Action Girl"),
            ("MovingTarget01", "Moving Target"), ("Ninja01", "Ninja"), ("QuickHands01", "Quick Hands"), ("Blitz01", "Blitz"), ("GunFu01", "Gun Fu")),
    0x2C8: (("FortuneFinder01", "Fortune Finder"), ("Scrounger01", "Scrounger"), ("BloodyMessPerk01", "Bloody Mess"), ("MysteriousStranger01", "Mysterious Stranger"), ("IdiotSavant01", "Idiot Savant"),
            ("BetterCriticals01", "Better Criticals"), ("CriticalBanker01", "Critical Banker"), ("GrimReaperSprint01", "Grim Reaper's Sprint"), ("FourLeafClover01", "Four Leaf Clover"), ("Ricochet01", "Ricochet")),
}


def forms():
    """{stat: [ten rows of [(form, name), ...]]}, read from the game and checked."""
    from cherrybomb import GAME, esp, vanilla
    ids = {esp.edid(f): i for _, i, f in esp.records(str(GAME), {"PERK"})}
    out = {}
    for stat, rows in CHART.items():
        if len(rows) != 10:
            raise SystemExit("FAIL: the perk chart needs ten perks for %X" % stat)
        for level, row in enumerate(rows, 1):
            here = [(ids[edid], name) for edid, name in zip(row[::2], row[1::2])]
            for form, name in here:
                asks = [d for t, d in vanilla("PERK", form) if t == "CTDA"]
                if not any(d[0] & 0xE0 == 0x60 and struct.unpack_from("<f", d, 4)[0] == level and struct.unpack_from("<H", d, 8)[0] == 277 and struct.unpack_from("<I", d, 12)[0] == stat for d in asks):
                    raise SystemExit("FAIL: %s does not ask for %d of %X" % (name, level, stat))
            out.setdefault(stat, []).append(here)
    return out
