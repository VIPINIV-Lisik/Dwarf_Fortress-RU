from common import *

def apply(t):
    # A colour named with a genitive phrase already has 'цвета' in its raw.
    # This rule is specific to lists of preferences.
    t.domain('pref','the color цвета {X}','цвет {X}')
    replacements={
        'the words of {X}':'стихи в жанре «{X}»',
        'the sound of {X}':'музыку в стиле «{X}»',
        'the sight of {X}':'танец «{X}»',
        'armor stands':'стойки для доспехов',
        'weapon racks':'стойки для оружия',
    }
    found=set()
    for r in t.tables['phrases']+t.dprep:
        if r[:2]==['D','pref'] and r[2] in replacements:
            t.change(r,3,replacements[r[2]],'D/pref',r[2])
            found.add(r[2])
    assert found==set(replacements)
