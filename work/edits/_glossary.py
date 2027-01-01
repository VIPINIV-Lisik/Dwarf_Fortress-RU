"""Shared terms. Resolve only in their declared context, never by Russian substring."""
from common import term_rows
from omegat_project import pairs


OCCUPATIONS = {key: value for group, key, value in pairs() if group == 'occupation'}


def office(t, key, default=None):
    """Use the editable title before a generated or legacy fallback."""
    label = OCCUPATIONS.get(key, default)
    if not label:
        raise ValueError(f'No occupation for {key!r} in legend_terms.tsv')
    t.domain('office', key, label)
    return label


def structures():
    path = 'structures.tsv'
    seen = set()
    for number, fields in enumerate(term_rows(path, 4), 1):
        if any(v != v.strip() for v in fields):
            raise ValueError(f'{path}:{number}: expected aliases, gender, name and action')
        raw, gender, name, action = fields
        keys = raw.split('|')
        if gender not in ('m', 'f', 'n', 'p'):
            raise ValueError(f'{path}:{number}: unknown gender {gender!r}')
        # A mixed-language message can contain the English key or the Russian name.
        for key in [*keys, name]:
            if not key or key != key.strip().lower() or key in seen:
                raise ValueError(f'{path}:{number}: invalid or ambiguous building {key!r}')
            seen.add(key)
        yield keys, gender, name, action


STRUCTURES = tuple(structures())
BUILDINGS = {key: name for keys, _, name, _ in STRUCTURES for key in keys}


def office_cases(t):
    """Only add paradigms for titles that the grammar cannot inflect by parts."""
    from edits.y_botany import write_cases
    labels = {row[3] for row in t.dprep if row[:2] == ['D', 'office']}
    path = 'office-cases.tsv'
    forms = {}
    for number, row in enumerate(term_rows(path, 6), 1):
        if row[0] not in labels:
            raise ValueError(f'{path}:{number}: expected one six-case entry for a known title')
        forms[row[0]] = row
    write_cases(t, forms)
