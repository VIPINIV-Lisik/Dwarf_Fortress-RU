"""Use the final predicates, including the revisions in zz120_people.py."""
from common import load_terms
from edits.h_names import editor
from edits.z_report_terms import refresh


def apply(t):
    # A standalone predicate has no access to the subject. Character.lua
    # renders the inflected version if a pronoun or a full clause is present.
    neutral = load_terms('personality-ui.tsv')
    manners = {
        'will often touch others when greeting them': 'при встрече часто касается собеседника',
        "will frequently ramble on with stories that don't have any point or even conclusion":
            'часто рассказывает длинные истории без всякого смысла, а то и без конца',
        'has a habit of interrupting speakers': 'часто перебивает собеседников',
        'tends to speak very deliberately': 'обычно говорит неспешно, обдумывая каждое слово',
        'has a habit of staring at others': 'обычно пристально смотрит на окружающих',
        'commonly winks as a form of greeting': 'при встрече обычно подмигивает в знак приветствия',
        'has a very distinct laugh': 'смеётся на свой особый лад',
    }
    captions = {}
    predicates = ('facet', 'value', 'dream', 'mact', 'body', 'mind')
    groups = predicates + ('shift', 'needcause', 'needlvl', 'needsum')
    for row in t.tables['phrases'] + t.dprep:
        if row[0] != 'D' or row[1] not in groups:
            continue
        _, group, key, ru = row
        if key not in t.data['exe_dict'] or key not in t.data['dictionary']:
            continue
        # Two keys double as a general adjective or an attribute name.
        # Only interpret the native text as a predicate inside a list.
        if (group, key) in (('body', 'strong'), ('mind', 'willpower')):
            t.domain(group, t.value(key), ru)
            continue
        if group == 'mact' and key in manners:
            ru = manners[key]
            t.change(row, 3, ru, 'D/mact', key)
        if '{' in ru:
            plain = neutral.pop(key)
            # A native Russian fragment may precede an English conjunction.
            # Recognize its complete text, never an isolated adjective.
            if group in predicates:
                t.domain(group, plain, ru)
        else:
            plain = ru
        # Only the full "is currently" pattern establishes a temporary
        # change. The same standalone comparison can refer to an earlier one.
        if group == 'shift':
            plain = plain.removesuffix(', чем обычно').removesuffix(' обычного')
        captions[key] = plain
    if neutral:
        raise ValueError(f'Unused character descriptions: {list(neutral)}')

    for key, text in load_terms('trait-changes.tsv').items():
        if key in captions or key not in t.data['exe_dict'] or key not in t.data['dictionary']:
            raise ValueError(f'Unexpected character change: {key!r}')
        t.domain('shift', key, text)
        captions[key] = text
    for key, text in captions.items():
        t.term(key, text, 'existing')

    # The report glossary predates these edits. Share only unambiguous
    # captions already used there, keeping dedicated journal wording.
    refresh(t, captions)
    # The name editor matches the native caption before displaying a name
    # component. Its lookup must include the final character predicates.
    editor(t)
