"""Contacts, missions and diplomacy panels."""
from common import load_terms


def apply(t):
    # Only the mission labels are shared with the journal glossary.
    t.terms_tsv('missions.tsv', layer='existing')
    for key, label in load_terms('world-map.tsv').items():
        if key not in t.data['exe_dict'] and key not in t.data['dictionary']:
            raise ValueError(f'world-map.tsv: unknown key {key!r}')
        t.term(key, label, 'existing')
