from test_grammar import lua_init
from common import *

def check():
    _,_,G,_=lua_init()
    src=rows('words')
    now=rows('words',BUILD)
    ui=read(BUILD/'df-ru/adaptation/names.tsv').splitlines()
    table={(int(i),int(slot)):(word,en,raw) for i,slot,word,en,raw in (r.split('\t') for r in ui)}
    general=dict(r[:2] for r in rows('dictionary',BUILD))
    exe=dict(r[:2] for r in rows('exe_dict',BUILD))
    groups={r[2]:r[3:] for r in rows('phrases',BUILD) if r[:2]==['W','a']}
    mods={r[1]:r for r in [s.split('\t') for s in read(BUILD/'df-ru/adaptation/modifiers.tsv').splitlines()]}
    assert len(table)==len(ui)==7618 and len(src)==len(now)==2196
    stats=collections.Counter()
    for (i,slot),(word,en,raw) in table.items():
        assert word and not re.search('[a-zA-Z]',word) and len(word)<=23,(word,i)
        assert raw==(general.get(en) or exe.get(en) or raw),(i,en,raw)
        stats['labels']+=1
    assert [table[i,p][0] for i,p in [(1043,0),(1067,4),(1098,0),(1035,4),(1503,0)]]==['остриё','указывать','глашатай','узорить','забава']
    for i,(before,after) in enumerate(zip(src,now)):
        assert len(after)==20
        assert before[0]==after[0] and before[2]==after[2] and before[4:6]==after[4:6] and before[14:]==after[14:],i
        for col,slot in ((6,2),(10,7)):
            base=before[col]
            if not base:continue
            entries=after[col:col+4]
            assert table[i,slot][0]==entries[0],(i,entries,table[i,slot])
            assert len(set(entries))==4 and all(entries),(i,entries)
            stats['adjectives']+=1
            if ' ' not in base and not base.endswith('ся'):
                assert entries==before[col:col+4],i
                continue
            stats['families']+=1
            for j,word in enumerate(entries):
                forms=groups[word]
                assert word==forms[0] and len(forms)==6 and mods[word]==['mfnp'[j],*forms],(word,forms)
                got=dec(G[b'agree'](enc(entries[0]),j+1))
                assert got==word,(i,word,got)
                assert dec(G[b'gen'](enc(word)))==forms[1],(i,word,forms)
                assert bool(G[b'plural_group'](enc(word.capitalize()+' Долины')))==(j==3),word
                for c,dest in enumerate(forms,1):
                    inflected=dec(G[b'inflect'](enc(word),c))
                    assert inflected==dest,(i,word,c,inflected,dest)
                    if base.endswith('ся'):assert dest.endswith('ся'),(base,dest)
                    stats['cases']+=1
    assert stats['families']==78 and stats['adjectives']==1547
    samples={
        'обнесённая стеной крепость':['обнесённой стеной крепости','обнесённой стеной крепости','обнесённую стеной крепость','обнесённой стеной крепостью','обнесённой стеной крепости'],
        'Прокравшийся Песок':['Прокравшегося Песка','Прокравшемуся Песку','Прокравшийся Песок','Прокравшимся Песком','Прокравшемся Песке'],
        'сужающиеся реки':['сужающихся рек','сужающимся рекам','сужающиеся реки','сужающимися реками','сужающихся реках'],
        'Обнесённое Стеной Братство':['Обнесённого Стеной Братства','Обнесённому Стеной Братству','Обнесённое Стеной Братство','Обнесённым Стеной Братством','Обнесённом Стеной Братстве'],
        'томящаяся собака':['томящейся собаки','томящейся собаке','томящуюся собаку','томящейся собакой','томящейся собаке'],
    }
    for key,expected in samples.items():
        for i,value in enumerate(expected,2):
            actual=dec(G[b'inflect'](enc(key),i))
            assert actual==value,(key,i,actual,value)
            stats['examples']+=1
    print('Name forms',dict(stats))
if __name__=='__main__':check()
