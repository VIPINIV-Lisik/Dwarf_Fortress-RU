"""Fortress migrant notifications. Keep one arrival distinct from a group."""
from common import load_terms


def apply(t):
    for source, value in load_terms('migrants.tsv').items():
        assert source in t.data['exe_dict'] and source in t.data['dictionary']
        assert len(value) <= 80
        t.term(source, value, 'existing')
