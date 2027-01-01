"""Placement panels, tile restrictions and traps in the fortress build menu."""
from common import load_terms


def apply(t):
    def edit(key, label):
        assert key in t.data['exe_dict'] or key in t.data['dictionary'], key
        t.term(key, label, 'existing')

    # The instructions are separate lines in a fixed panel, 42 columns wide.
    for key, label in load_terms('placement-help.tsv').items():
        assert len(label) <= 42, (key, label)
        edit(key, label)

    for key, label in load_terms('placement.tsv').items():
        edit(key, label)
