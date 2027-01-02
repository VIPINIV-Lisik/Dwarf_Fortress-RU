import collections
import re

from common import BUILD, dec, enc, read, rows
from test_grammar import lua_init

# Pin the changed cells independently of the dictionary builder. The same
# action word can occupy several unrelated native indexes.
ACTION_SLOTS = {
    137:'броска', 140:'хлопка', 413:'прыжка', 617:'замысла', 653:'ливня',
    810:'прыжка', 880:'броска', 910:'рывка', 912:'кувырка', 1030:'мыльной пены',
    1123:'оползня', 1174:'рывка', 1244:'чутья', 1412:'брызг', 1607:'наведения моста',
    1611:'сдирания кожи', 1699:'зноя', 1718:'раскопок', 1759:'градобоя', 1775:'брызг',
    1797:'оттенка', 1809:'тычка', 1872:'плетения сетей', 1890:'палящего зноя',
    1923:'цепкой хватки', 1954:'мытья', 1984:'владения оружием', 2010:'прокладки туннеля',
    2043:'барабанной дроби', 2052:'глотка', 2066:'поисков',
}


def check_actions(lua,G,src,now):
    changed={i:r[15] for i,r in enumerate(now) if src[i][15]!=r[15]}
    assert changed==ACTION_SLOTS, changed
    generate=lua.execute(b"""
return function(fn,id,part,custom)
    local n={has_name=true,nickname=custom,first_name='',
        words={[0]=-1,-1,-1,-1,-1,id,part},
        parts_of_speech={[5]=0,[6]=8}}
    return fn(n)
end""")
    count=0
    for i,r in enumerate(now):
        if not r[14]:
            continue
        # The noun and action cells have separate grammar, even when both
        # halves of a name happen to reference the same dictionary record.
        value=generate(G[b'generated_name'],775,i,b'')
        assert dec(value)=='Улыбка '+r[15].title(),(i,dec(value),r[15])
        assert not generate(G[b'generated_name'],775,i,enc('Личное имя'))
        count+=1
    assert count==698
    assert dec(generate(G[b'generated_name'],1450,653,b''))=='Учение Ливня'
    assert dec(generate(G[b'generated_name'],775,1797,b''))=='Улыбка Оттенка'
    return count


def check():
    lua,_,G,_=lua_init()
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
    stats['actions']=check_actions(lua,G,src,now)
    for (i,slot),(word,en,raw) in table.items():
        assert word and not re.search('[a-zA-Z]',word) and len(word)<=23,(word,i)
        assert raw==(general.get(en) or exe.get(en) or raw),(i,en,raw)
        stats['labels']+=1
    assert [table[i,p][0] for i,p in [(1043,0),(1067,4),(1098,0),(1035,4),(1503,0)]]==['остриё','указывать','глашатай','узорить','забава']
    for i,(before,after) in enumerate(zip(src,now)):
        assert len(after)==20
        assert before[0]==after[0] and before[2]==after[2] and before[4:6]==after[4:6] and before[14]==after[14] and before[16:]==after[16:],i
        for col,slot in ((6,2),(10,7)):
            base=before[col]
            if not base:
                continue
            entries=after[col:col+4]
            assert table[i,slot][0]==entries[0],(i,entries,table[i,slot])
            assert len(set(entries))==4 and all(entries),(i,entries)
            stats['adjectives']+=1
            if base=='больший' or (' ' not in base and not base.endswith(('ся','щий','ший','чий','жий')) and base!='большой'):
                assert entries==before[col:col+4],i
                continue
            if base not in ('девичий','паучий') and ' ' not in base and not base.endswith('ся'):
                assert entries==before[col:col+4],i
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
                    if base.endswith('ся'):
                        assert dest.endswith('ся'),(base,dest)
                    stats['cases']+=1
    assert stats['families']==232 and stats['adjectives']==1547
    for form,want in [('Грезящая Кожа','Грезящей Кожи'),('Нырнувшая Порча','Нырнувшей Порчи'),
                      ('Девичья Гильдия','Девичьей Гильдии'),('Паучья Цепь','Паучьей Цепи'),
                      ('Большая Пещера','Большой Пещеры')]:
        assert dec(G[b'gen'](enc(form)))==want,form
    for primary,alias,female,forms in [
        ('Аси Итлудатру','Аси Ларетёмно-Бордовов',False,{'Аси Ларетёмно-Бордововым':'Аси Итлудатру'}),
        ('Кади Седаступрил','Кади Влажносеро-Коричневова',True,{'Кади Влажносеро-Коричневову':'Кади Седаступрил'}),
        ('Миструм Кандошал','Миструм Ученосиренова',True,{'Миструм Ученосиренову':'Миструм Кандошал','Миструм Ученосиреновой':'Миструм Кандошал'}),
        ('Данг Кутсмобстам','Данг Грозометков',False,{'Данга Грозометкова':'Данга Кутсмобстама','Дангом Грозометковым':'Дангом Кутсмобстамом'}),
        ('Ика Мелита','Ика Славодоспехова',True,{'Ики Славодоспеховой':'Ики Мелиты','Ику Славодоспехову':'Ику Мелиту'}),
        ('Уке Мелита','Уке Славодоспехова',True,{'Уке Славодоспеховой':None})]:
        change=G[b'person_forms'](enc(primary),enc(alias),female)
        assert dec(change[enc(alias)])==primary
        for key,value in forms.items():
            actual=change[enc(key)]
            assert (dec(actual) if actual else None)==value,(key,actual,value)
            stats['personal']+=1
    # A linked Russian name sometimes survives without a native name table.
    # Use the same surname rules on these old pages as in person_forms.
    for forms in [
        ('Мария Светлина','Марии Светлиной','Марии Светлиной','Марию Светлину',
         'Марией Светлиной','Марии Светлиной'),
        ('Юрий Болтобоев','Юрия Болтобоева','Юрию Болтобоеву','Юрия Болтобоева',
         'Юрием Болтобоевым','Юрии Болтобоеве'),
        ('Кади Влажносеро-Коричневова','Кади Влажносеро-Коричневовой','Кади Влажносеро-Коричневовой',
         'Кади Влажносеро-Коричневову','Кади Влажносеро-Коричневовой','Кади Влажносеро-Коричневовой'),
    ]:
        for i,expected in enumerate(forms,1):
            got=G[b'gloss_case'](enc(forms[0]),i)
            assert got and dec(got)==expected,(forms[0],i,expected,got)
            stats['linked gloss cases']+=1
    for label in ('Гешуд Атирстигил','Марии Светлиной','Данг «Грозометков»','Юрий Лесо--Боев'):
        assert not G[b'gloss_case'](enc(label),5),label
    assert not G[b'person_forms'](enc('Ика Мелита'),enc('Иное Имя'),True)
    for bad in ['Ика По-Словам-Игрока','Ика -Игрок','Ика Тёмно-','Ика Сине--Серая','Ика «Моя-Игра»']:
        assert not G[b'person_forms'](enc('Ика Мелита'),enc(bad),True),bad
    for primary,alias,female,style,lead,expected in [
        ('Тефин Алмефасо Бок','Тефин Осенелистов — Бодрый',False,'epithet','спасается от натиска','Тефина Алмефасо Бока'),
        ('Гозру Баксэгун Одот Суру','Гозру Кошмаростепов — Шайка Дозоров',False,'epithet','сражается с','Гозру Баксэгуном Одотом Суру'),
        ('Дастот Исуладил','Дастот Верообнесённый Стенова',True,'family','вступает в брак с','Дастот Исуладил'),
        ('Омон Экулалим','Омон Цепесимвол Веров',False,'family','вступает в брак с','Омоном Экулалимом'),
    ]:
        forms=G[b'person_forms'](enc(primary),enc(alias),female,enc(style))
        assert forms and dec(forms[enc(alias)])==primary,(primary,alias)
        assert dec(G[b'name_in_sentence'](forms,enc(alias),enc(lead)))==expected
        assert not G[b'person_forms'](enc(primary),enc(alias),female)
        assert not G[b'person_forms'](enc(primary),enc('Неверное '+alias.split(' ',1)[1]),female,enc(style))
        stats['extended names']+=1
    for primary,female,label,lead,want in [
        ('Луло Бетатафа',False,'Луло Сестродымова','нападает на','Луло Бетатафу'),
        ('Луло Бетатафа',False,'Луло Сестродымова','гибнет от руки','Луло Бетатафы'),
        ('Уке Мелита',True,'Уке Славодоспеховой','от руки','Уке Мелиты'),
        ('Уке Мелита',True,'Уке Славодоспеховой','вступает в брак с','Уке Мелитой'),
        ('Уке Мелита',True,'Уке Славодоспеховой','помогает','Уке Мелите'),
    ]:
        got=G[b'peer_label'](enc(primary),female,enc(label),None,enc(lead))
        assert got and dec(got)==want,(label,lead,got)
        stats['governed cases']+=1
    for primary,female,label,expected in [
        ('Кади Седаступрил',True,'человека Кади Влажносеро-Коричневову,','человека Кади Седаступрил,'),
        ('Аси Итлудатру',False,'Аси Ларетёмно-Бордововым.','Аси Итлудатру.'),
        ('Аси Итлудатру',False,'Аси Игрок--Бордовов',None),
        ('Аси Итлудатру',False,'Аси Тёмно-Игрок',None),
        ('Ика Мелита',True,'человека Ику Славодоспехову,','человека Ику Мелиту,'),
        ('Данг Кутсмобстам',False,'Дангом Грозометковым.','Дангом Кутсмобстамом.'),
        ('Данг Кутсмобстам',False,'Данга Грозометкова','Данга Кутсмобстама'),
        ('Уке Мелита',True,'Уке Славодоспеховой',None),
        ('Уке Мелита',True,'Уке Славодоспехова','Уке Мелита'),
        ('Уке Мелита',True,'Юке Славодоспехова',None),
        ('Данг Кутсмобстам',False,'Данг «Грозометков»',None),
        ('Данг Кутсмобстам',False,'Данг Грозометков — Буря',None),
        ('Данг Кутсмобстам',False,'Певец Данг Грозометков!','Певец Данг Кутсмобстам!'),
        ('Данг Кутсмобстам',False,'Данг Грозометкова',None),
        ('Данг Кутсмобстам',False,'Данг Серебряный',None),
        ('Данг Кутсмобстам',False,'Данг Кутсмобстам',None),
        ('Данг Кутсмобстам',False,'Данг Игрок',None),
        ('Данг Кутсмобстам',False,'Данг "Пользователь"',None),
        ('Данг Кутсмобстам',False,'The Player Данг Грозометков',None),
    ]:
        cache=G[b'peer_label']
        assert cache,'missing name formatter'
        got=cache(enc(primary),female,enc(label))
        assert (dec(got) if got else None)==expected,(label,got)
        if got:
            assert not cache(enc(primary),female,got)
        stats['cross references']+=1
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
if __name__=='__main__':
    check()
