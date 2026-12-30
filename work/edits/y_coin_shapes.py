"""Only translate shape names inside an image, keeping player titles intact."""
import re

DESCRIPTOR='data/vanilla/vanilla_descriptors/objects/descriptor_shape_standard.txt'


def shapes(text):
    result={}
    for section in text.split('[SHAPE:')[1:]:
        key=section.partition(']')[0]
        names=re.search(r'\[NAME:([^:\]]+):([^\]]+)\]',section).groups()
        adjectives=re.findall(r'\[ADJ:([^\]]+)\]',section)
        assert key not in result
        result[key]=names,adjectives
    return result


def phrase(key,noun,adj,many):
    if not adj or key.startswith('PLATONIC_'):
        return noun
    if key.endswith('_CUT_GEM'):
        return noun+' '+adj
    if key.startswith('LONG_DIE_'):
        return ('длинные ' if many else 'длинная ')+noun
    if key=='SMOOTH_PEBBLE':
        return 'гладкие камешки' if many else 'гладкий камешек'
    if key=='MOON' and adj=='полумесяц':
        return 'лунные серпы' if many else 'лунный серп'
    if key=='MOON' and adj=='половинчатый':
        return 'половинки луны' if many else 'половина луны'
    assert adj.endswith(('ый','ий')),adj
    if many:
        return adj[:-2]+('ие' if adj.endswith('ий') else 'ые')+' '+noun
    if key in ('STAR','MOON'):
        return adj[:-2]+'ая '+noun
    if key=='SUN':
        assert adj.endswith('щий')
        return adj[:-2]+'ее '+noun
    return adj+' '+noun


def vocabulary(english,russian):
    original=shapes(english)
    translated=shapes(russian)
    assert len(original)==43 and original.keys()==translated.keys()
    entries={}
    for key,(old,mods) in original.items():
        new,adjectives=translated[key]
        for many,(en,ru) in enumerate(zip(old,new,strict=True)):
            # An old world may supply either half of the label in English.
            for src,adj in zip(['']+mods,['']+adjectives,strict=True):
                value=phrase(key,ru,adj,many)
                assert not re.search('[a-zA-Z]',value)
                for source in (src,adj):
                    labels=[en,ru]
                    if key=='SMOOTH_PEBBLE':
                        labels.append('гальки' if many else 'галька')
                    for name in labels:
                        label=(source+' '+name).strip()
                        assert entries.setdefault(label,value)==value,(label,value)
    return entries


def apply(t):
    original=(t.original/DESCRIPTOR).read_bytes().decode('cp437')
    entries=vocabulary(original,t.text(DESCRIPTOR))
    for label,value in sorted(entries.items()):
        t.domain('coin_shape',label,value)
    t.meta['coin_shape']=len(entries)
