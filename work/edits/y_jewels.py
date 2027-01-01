"""Exact gem names and cuts used by item descriptions in 53.18."""

import re

from common import to_tsv
from edits.y_botany import write_cases


def shapes(data):
    for key,body in re.findall(r'\[SHAPE:([^\]]+)\](.*?)(?=\[SHAPE:|\Z)',data,re.S):
        if key.endswith(('_CUT_GEM','_CABOCHON')):
            yield key,re.search(r'\[ADJ:([^\]]+)\]',body)[1].lower()


def apply(t):
    folder='data/vanilla/vanilla_'
    raw=t.text(folder+'materials/objects/inorganic_stone_gem.txt')
    gems=re.findall(r'\[IS_GEM:([^:\]]+):([^:\]]+)',raw)
    assert len(gems)==len(dict(gems))==127
    for one,many in gems:
        t.domain('gem_pair',one,many)
    path=folder+'descriptors/objects/descriptor_shape_standard.txt'
    en=dict(shapes((t.original/path).read_bytes().decode('cp437')))
    ru=dict(shapes(t.text(path)))
    assert en.keys()==ru.keys() and len(set(ru.values()))==len(set(en.values()))==22
    for key,name in en.items():
        t.domain('gem_shape',name,ru[key])

    # The unqualified material occurs in task fragments. Keep the three
    # specific quartz types in their own raw entries.
    write_cases(t,{'кварц':'кварц кварца кварцу кварц кварцем кварце'.split(),
                   'кварцы':'кварцы кварцев кварцам кварцы кварцами кварцах'.split()})
    t.exe_rows('1737 Крупный самоцвет')
    path='df-ru/adaptation/names-en.tsv'
    labels=dict(line.split('\t') for line in t.extra[path].splitlines())
    updates={'quartz':'кварц','quartzes':'кварцы','large gem':'крупный самоцвет',
             'cut glass':'гранёное стекло'}
    # A cut glass gem is an item, distinct from glass as a raw material.
    # The generic glass noun used to produce «нужны гранёное стекло».
    tails={'':'','green glass':' из зелёного стекла','clear glass':' из прозрачного стекла',
           'crystal glass':' из хрусталя'}
    found=set()
    for row in t.tables['jobitems']:
        if row[0]!='N':
            continue
        match=re.fullmatch(r'cut (?:(.+) )?gems?',row[1])
        if not match or (match[1] or '') not in tails:
            continue
        en=row[1]
        tail=tails[match[1] or '']
        for i,v in enumerate(('огранённый самоцвет'+tail,'огранённые самоцветы'+tail,'m'),2):
            t.change(row,i,v,'jobitems',en)
        updates[en]=row[3] if row[5]=='1' else row[2]
        found.add(en)
    assert len(found)==8
    for en,ru in updates.items():
        if labels.get(en)!=ru:
            t.changes.append((t.mark,'names-en',en,labels.get(en,''),ru))
            labels[en]=ru
    t.extra[path]=to_tsv(sorted(labels.items()))
    t.meta['report_things']=len(labels)
    t.meta['gem_shapes']=len(en)
