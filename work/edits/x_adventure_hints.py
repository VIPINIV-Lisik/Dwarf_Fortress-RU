"""Short help for skills and attributes in the Adventure character creator."""
from common import load_terms


def apply(t):
    # Charging in this panel is a running attack. The combat panel calls
    # it "натиск". The strength tooltip also covers armour encumbrance.
    for source,label in load_terms('skill-hints.tsv').items():
        assert source in t.data['exe_dict'],source
        t.term(source,label,'existing')
