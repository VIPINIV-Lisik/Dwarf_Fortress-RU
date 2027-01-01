"""Refresh shared captions after the final UI and job edits."""
from collections import defaultdict

from common import load_terms, to_tsv
from edits.j_gloss import valid_label
from edits.w_jobs import JOBS


# j_gloss also feeds material and item generators earlier in the build.
# Only these complete labels have the same meaning in an old report and
# the UI. A noun, job or phrase in another case keeps its own log entry.
LABELS = (
    'Millstone', 'Depot', 'Trade Depot', 'Chief Medical Dwarf', 'ribald',
    'Fertilize field', 'Set to fertilize', 'Not set to fertilize', 'Leave fallow',
    'Meeting area', 'Meeting Location Building', 'Unnamed meeting hall',
    'Attend Meeting', 'Conduct Meeting', 'official meeting without room',
    'Recognize priesthood', 'Recognize high priest', 'Priesthood needs recognized',
    'Priesthood unit count', 'High priesthood unit count', 'entity temple recognition',
    'Value of temple', 'Value of temple complex', 'Value of guildhall', 'Value of grand guildhall',
    'guildhall', 'grand guildhall', 'Guildhall Offices', 'Guildhall Storage',
    'seek sanctuary', 'turned child away from sanctuary',
    'Need trigger type', 'Creature trigger settings', 'Creatures do not trigger',
    'Citizens trigger', 'Citizens do not trigger', 'Magma does not trigger',
    'Water does not trigger', 'Minecarts do not trigger', 'Link a building to trigger',
    'No target building', 'No mechanism for target', 'No trigger', 'No mechanism for trigger',
    'Handling dangerous creature', 'values romance',
) + tuple(f'{building} petition {status}' for building in ('temple', 'guildhall')
          for status in ('accepted', 'rejected', 'ignored'))


# These are complete captions. Leave the names of individual materials,
# generic actions (Drop) and nouns (frame) to their own report lexicons.
SHARED = (
    'Link building to trigger', 'Pull lever', 'Pull the lever', 'Disengaged',
    'Seek Ladder to Move', 'Seek Ladder to Climb', 'Place Ladder', 'meal container', 'food storage',
    'display object', 'folded sheet protector', 'heavy object hauler', 'liquid cooking',
    'liquid scoop', 'meat boning', 'meat carving', 'meat cleaving', 'meat slicing',
    'meat-carving holder', 'offering placement', 'sheet roller', 'writing container',
    'Allow Demonic Experiments', 'Allow Divination', 'Allow Mythical Healing',
    'Allow Necromancer Experiments', 'Number of Demon Types', 'Number of Night Troll Types',
    'Number of Nightmare Types', 'Number of Bogeyman Types', 'Number of Disturbance Interaction Types',
    'Number of Evil Cloud Types', 'Number of Evil Rain Types', 'Number of Regional Interaction Types',
    'Number of Secret Types', 'Use Creature Seed', 'Use History Seed', 'Use Name Seed', 'Use Seed',
    'Only in Finder', 'Periodically Erode Extreme Cliffs', 'Reclaim/unretire',
    'Cataract Surgery', 'the Shape of the World', 'Double Caged Unit',
    'Cannot climb', 'Empty a container', 'Holding terrain', 'No item to contain',
    'No item to drop', 'Put into a container', 'Releasing hold on terrain', 'Stop leading animal',
    'Take out of a container', 'View engraving', 'You draw', 'You given emergency tactical control',
    'You unyield', 'Throwing item', 'Standing Up', 'Immobilize break', 'Seek Patient for Immobilize Break',
    'must first be activated', 'must first be completed', 'Will do available tasks anywhere',
    'a guide agreement', 'a sabotage plot', 'after being recognized and arrested', 'an abduction plot',
    'an assassination plot', 'and refused', 'bound service', 'distrusted', 'felt no loyalty to',
    'had no respect for', 'pulled rank', 'was unafraid of', 'a foiled bribery conspiracy',
    'a foiled corruption conspiracy', 'a foiled embezzlement conspiracy',
)


def refresh(t, keys, required=(), include=()):
    # Log keys are lower-case. "Agile" is an attribute heading, while
    # "agile" is a predicate. Never promote one over the other by accident.
    pinned = load_terms('log-glossary.tsv')
    wanted = {k.lower() for k in keys if k == k.strip()} - pinned.keys()
    variants = defaultdict(set)
    for name in ('dictionary', 'exe_dict'):
        for key, text in t.tables[name]:
            lower = key.lower()
            if lower in wanted:
                variants[lower].add(text.lower())
    shared = {}
    for key, texts in variants.items():
        if len(texts) == 1:
            text, = texts
            if valid_label(text):
                shared[key] = text
    # Keep the explicitly reviewed pairs mandatory, including exceptions
    # in which uppercase and lowercase have different senses.
    path = 'df-ru/adaptation/names-en.tsv'
    labels = {}
    for key in required:
        text = t.value(key) or t.value(key, 'exe_dict')
        if not text:
            raise ValueError(f'No caption for {key!r}')
        labels[key.lower()] = text.lower()

    rows = [line.split('\t') for line in t.extra[path].splitlines()]
    for row in rows:
        key = row[0]
        if key in labels:
            t.change(row, 1, labels.pop(key), 'names-en', key)
        elif key in shared:
            t.change(row, 1, shared[key], 'names-en', key)
    if labels:
        raise ValueError(f'Missing report keys: {sorted(labels)}')
    # Some jobs only gain a valid caption after j_gloss has run. Add
    # these known activities, without exporting other late UI fragments.
    if include:
        missing = {key.lower() for key in include} - {row[0] for row in rows}
        for key in sorted(missing & shared.keys()):
            t.changes.append((t.mark, 'names-en', key, '', shared[key]))
            rows.append([key, shared[key]])
        rows.sort()
        t.meta['report_things'] = len(rows)
    t.extra[path] = to_tsv(rows)


def apply(t):
    keys = set(SHARED)
    keys.update(JOBS)
    keys.update(load_terms('spelling.tsv'))
    keys.discard('Easier')  # Degree of comparison in prose, a difficulty level in the UI.
    # DF 53.18 lists movement goals from Lay Egg/Nest Box through Seek
    # Heist Master. They can appear after a job in the activity log.
    goals = t.tables['exe_dict'][12273:12481]
    if goals[0][0] != 'Lay Egg/Nest Box' or goals[-1][0] != 'Seek Heist Master':
        raise ValueError('Unexpected movement goal block')
    keys.update(key for key, _ in goals)
    activities = keys.copy()
    for name in ('roster', 'fortress-reasons', 'justice', 'missions', 'save-menu', 'world-events', 'ailments'):
        keys.update(load_terms(name + '.tsv'))
    keys -= {'NEW', 'Prof', 'VACANT', 'Frame', 'frame', 'retrieve'}
    for key in load_terms('fortress.tsv'):
        if key.lower().startswith(('automate ', 'automatically ', 'do not automate ', 'no automatic ',
                                   'announce ', 'start pump', 'stop pump', 'mix similar foods')):
            keys.add(key)
    refresh(t, keys, LABELS, activities)
