"""Fortress designations. Keep active jobs, blueprints and shortcuts in sync."""
from common import load_terms
from edits._glossary import BUILDINGS


def apply(t):
    def edit(key, label):
        assert key in t.data['exe_dict'] or key in t.data['dictionary'], key
        assert len(label) <= 52, (key, label)
        t.term(key, label, 'existing')

    # Four blueprint keys differ from the active tools, even before the suffix.
    blueprints = {
        'Smoothing rough floors and walls': 'Smoothing',
        'Engraving smoothed floors and walls': 'Engraving',
        'Carving tracks in floor': 'Track carving',
        'Carving fortifications through walls': 'Fortification carving',
    }
    for key, label in load_terms('designation-tools.tsv').items():
        edit(key, label)
        edit(blueprints.get(key, key)+' blueprint', 'План — '+label.lower())

    for work, back, label in [
        ('mining', 'mining to blueprint', 'раскопок'),
        ('chopping', 'to chopping blueprint', 'вырубки'),
        ('gathering', 'to gathering blueprint', 'сбора растений'),
        ('smoothing', 'to smoothing blueprint', 'обработки камня'),
    ]:
        edit('Converting '+work+' blueprint to regular', 'Утвердить план '+label)
        edit('Converting '+back, 'Перенести работы в план '+label)

    for key, label in load_terms('designations.tsv').items():
        edit(key, label)

    for key, label in load_terms('designation-keys.tsv').items():
        edit('Designate, '+key, 'Разметка — '+label)

    # Each D_HOTKEY slot opens a user-defined location on the fortress map.
    for i in range(1, 17):
        edit('Main: Hot Key '+str(i), 'Карта — быстрый переход '+str(i))
    for key, label in load_terms('fortress-keys.tsv').items():
        edit('Main: '+key, 'Крепость — '+label)
    edit('Add new recenter location', 'Добавить точку перехода')
    edit('Unnamed recenter location', 'Точка без названия')

    # These are display strings, not key bindings. In 53.18 Kennel opens
    # workshop subtype 18 and Wksp, Lavamill opens the magma forge.
    edit('Hotkey: Building, Trade Depot', 'Строительство — '+BUILDINGS['trade depot'])
    for key, label in load_terms('building-keys.tsv').items():
        edit('Hotkey: Building, '+key, 'Строительство — '+label)
