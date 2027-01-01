import collections
import re
import sys

from common import BASE, BUILD, W, dec, enc, rows
from evidence import Evidence
from raw120_fixtures import after_plurals, plural_capture, records

# Verify the fully written files against the unmodified Russian data, including
# non-text fields and all original positions of the display-name parameters.
def offline():
    txt=(W/'edits/plurals.tsv').read_text('utf8')
    data=dict(row.split('\t') for row in txt.splitlines())
    assert len(data)==len(txt.splitlines())==664
    words=collections.defaultdict(dict)
    counts=collections.Counter()
    paths=[]
    def translate(m):
        source=m[0]
        parts=source[1:-1].split(':')
        j=3 if parts[0]=='BP' else 2
        assert j<len(parts) and parts[j]=='STP'
        singular=parts[j-1]
        plural=data[singular]
        assert plural.strip() and not re.search(r'[a-zA-Z:\[\]\t\n]',plural)
        counts[parts[0]]+=1
        words[parts[0]][singular]=plural
        return source.replace(':STP',':'+plural,1)
    for path in (BASE/'data/vanilla').rglob('*.txt'):
        if b':STP' not in path.read_bytes():
            continue
        rel=path.relative_to(BASE)
        paths.append(rel)
        source=dec(path.read_bytes())
        expected=re.sub(r'\[[^\]\n]*:STP(?=[:\]])[^\]\n]*\]',translate,source)
        expected=expected.replace('[BODYGLOSS:MAW:рот:пасть:рты:пасти]',
                                  '[BODYGLOSS:MAW:рот:пасть:ротовые отверстия:пасти]')
        if path.name=='plant_standard.txt':
            for name in ('ивы','капока','красного дерева','сагуаро','мангра'):
                token=f'[GROWTH_NAME:плод {name}:плод {name}]'
                assert expected.count(token)==1
                expected=expected.replace(token,f'[GROWTH_NAME:плод {name}:плоды {name}]')
        assert enc(after_plurals(path.name,expected))==(BUILD/rel).read_bytes(),rel
    assert len(paths)==9
    assert data['рот']=='ротовые отверстия'
    assert data['четвёртый глаз'].replace(data['рот'],'пасти')=='четвёртые глаза'
    assert not any('пастие' in v for v in data.values())
    assert counts=={'BP':811,'INDIVIDUAL_NAME':26,'TISSUE_NAME':4,'GROWTH_NAME':237,'IS_GEM':117}
    assert set().union(*(set(d) for d in words.values()))==set(data)
    for singular,plural in (
        ('правое плечо','правые плечи'),('левое предплечье','левые предплечья'),('веко','веки'),
        ('первый верхний правый резец','первые верхние правые резцы'),('перо','перья'),
        ('цветок гречихи','цветки гречихи'),('абрикос','абрикосы'),('жёлудь','жёлуди'),
        ('синий алмаз','синие алмазы'),('кружевной агат','кружевные агаты'),('манго','манго')):
        assert data[singular]==plural,(singular,data[singular])
    old={r[2]:r[3] for r in rows('phrases',BUILD) if r[:2]==['D','food']}
    mixed={s+'s':p for s,p in words['GROWTH_NAME'].items()}
    for previous,key,value in records('raw120-food.tsv'):
        assert previous in mixed
        mixed[previous]=mixed[key]=value
    assert all(old[key]==p for key,p in mixed.items())
    print('Plural fields',counts,'verified against unmodified data in',len(paths),'files')
    return words

def runtime(tag,words):
    words=plural_capture(tag,words)
    t=Evidence(tag)
    seen=collections.defaultdict(set)
    empty=collections.defaultdict(set)
    for r in t.table('plurals'):
        if len(r)!=3 or r[0] not in words:
            continue
        group,key,value=r
        t.expect('пастие' not in value and 'пастьов' not in value,'partial substitution',key,value)
        if key not in words[group]:
            continue
        # DF can expose an empty plural field for a material tissue in a
        # loaded world, even if a translated plural exists in the source.
        # Report it separately and never count it as a tested runtime form.
        if group=='TISSUE_NAME' and value=='':
            empty[group].add(key)
            continue
        t.expect(words[group][key]==value,'in-game',group,key,words[group][key],value)
        seen[group].add(key)
    for group,d in words.items():
        t.stats[group]=len(seen[group])
    t.stats['empty tissue']=len(empty['TISSUE_NAME'])
    for group in ('GROWTH_NAME','IS_GEM','INDIVIDUAL_NAME'):
        t.expect(seen[group]==set(words[group]),'coverage',group,set(words[group])-seen[group])
    t.expect(len(seen['BP'])>=265 and seen['TISSUE_NAME']|empty['TISSUE_NAME']==set(words['TISSUE_NAME']),'body data')
    t.expect('абрикос' in seen['GROWTH_NAME'],'fruit absent')
    t.expect('правое плечо' in seen['BP'],'shoulder absent')
    t.expect('синий алмаз' in seen['IS_GEM'],'gem absent')
    return t.result('plurals')

if __name__=='__main__':
    words=offline()
    if sys.argv[1:]:
        sys.exit(not all([runtime(tag,words) for tag in sys.argv[1:]]))
