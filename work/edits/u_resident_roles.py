"""Caption vocabulary from the 53.18 unit list, for mixed-language descriptions."""

# The runtime may receive the DF caption in English or an already translated
# UI label. Restrict lookup to the profession enum, never the whole UI dictionary.
CAPTIONS = """
Miner|Woodworker|Carpenter|Bowyer|Woodcutter|Stoneworker|Stonecutter|Stone Carver
Engraver|Mason|Ranger|Animal Caretaker|Animal Trainer|Hunter|Trapper|Animal Dissector
Metalsmith|Furnace Operator|Weaponsmith|Armorer|Blacksmith|Metalcrafter|Jeweler
Gem Cutter|Gem Setter|Craftsman|Woodcrafter|Stonecrafter|Leatherworker|Bone Carver|Weaver
Clothier|Glassmaker|Potter|Glazer|Wax Worker|Strand Extractor|Fishery Worker|Fisherman
Fish Dissector|Fish Cleaner|Farmer|Cheesemaker|Milker|Cook|Thresher|Miller|Butcher|Tanner
Dyer|Planter|Herbalist|Brewer|Soap Maker|Potash Maker|Lye Maker|Wood Burner|Shearer
Spinner|Presser|Beekeeper|Engineer|Mechanic|Siege Engineer|Siege Operator|Pump Operator
Clerk|Administrator|Trader|Doctor|Diagnoser|Bone Doctor|Suturer|Surgeon|Merchant
Hammerman|Hammer Lord|Spearman|Spearmaster|Crossbowman|Elite Crossbowman|Wrestler
Elite Wrestler|Axeman|Axe Lord|Swordsman|Swordsmaster|Maceman|Mace Lord|Pikeman
Pikemaster|Bowman|Elite Bowman|Blowgunner|Master Blowgunner|Lasher|Master Lasher|Recruit
Hunting Animal|War Animal|Master Thief|Thief|Peasant|Child|Baby|Drunk|Monster slayer
Scout|Beast hunter|Snatcher|Mercenary|Gelder|Performer|Poet|Bard|Dancer|Sage|Scholar
Philosopher|Mathematician|Historian|Astronomer|Naturalist|Chemist|Geographer|Scribe
Papermaker|Bookbinder|Tavern Keeper|Criminal|Peddler|Prophet|Pilgrim|Monk|Messenger
"""

ALIASES = {'Diagnoser': 'Diagnostician', 'Swordsmaster': 'Swordmaster'}


def apply(t):
    seen = set()
    for line in CAPTIONS.strip().splitlines():
        for label in line.split('|'):
            key = ALIASES.get(label, label)
            text = t.value(key) or t.value(key.lower())
            assert text and label.lower() not in seen, key
            seen.add(label.lower())
            t.domain('profession', label.lower(), text.lower())
    assert len(seen) == 135
