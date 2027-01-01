"""Fortress caravan notifications, negotiations and the trade depot."""
from common import load_terms


def apply(t):
    # Several responses span two game strings. The UI also looks up
    # their unpadded forms when the first or last portion wraps.
    def line(key, text):
        assert key in t.data['exe_dict'], key
        assert text and text == text.strip()
        lead = len(key)-len(key.lstrip())
        tail = len(key)-len(key.rstrip())
        t.term(key, ' '*lead+text+' '*tail, 'existing')
        if key.strip() != key and key.strip() in t.data['dictionary']:
            t.term(key.strip(), text, 'existing')

    for key, ru in load_terms('diplomacy.tsv').items():
        line(key, ru.strip())

    # The building shortcut is generated from structures.tsv in x_designations.
    for key, text in load_terms('caravans.tsv').items():
        line(key, text)
