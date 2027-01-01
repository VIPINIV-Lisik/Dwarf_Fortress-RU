"""Verify organisations, buildings and surface regions against Legends captions."""

import collections
import re

from common import W, dec, enc, read
from staging.generator.survey import load
from test_bonds_live import PROBES
from test_grammar import lua_init
from test_subjects import name, records

HEADINGS={3:'playBook107D3',6:'playBook107D6',8:'playBook107D8',9:'playBook107D9'}
POSSESSIVES={
    (3,'lex7p239'):'Паучьи Кусочки',
    (6,'lex7p147'):'Паучьи Полководцы',
    (6,'lex8p61'):'Девичья Команда',
    (9,'lex8p3'):'Паучья Тыква',
}


# Changes verified against the old independent indices and the action
# slot of the corresponding word. No other part of the title may change.
ACTION_CAPTIONS={
    (3,'lex8p28'):('Наведение Мосты','Наведения Моста'),
    (3,'lex7p63'):('Ливени','Ливня'),
    (3,'lex7p200'):('Мыльная Пены','Мыльной Пены'),
    (3,'lex1p316'):('Мыльная Пены','Мыльной Пены'),
    (6,'lex7p135'):('Оползени','Оползня'),
    (6,'lex5p63'):('Глотока','Глотка'),
    (8,'lex1p51'):('Брызгиа','Брызг'),
    (8,'lex1p99'):('Прокладка Туннели','Прокладки Туннеля'),
    (9,'lex1p15'):('Градобойа','Градобоя'),
}


def action_caption(n,page,title):
    pair=ACTION_CAPTIONS.get((n,page))
    if not pair:
        return title
    old,new=pair
    assert title.endswith(' '+old),(n,page,title)
    return title[:-len(old)]+new


def check():
    L,_,g,_=lua_init()
    stats=collections.Counter()
    errors=[]
    for n,trial in HEADINGS.items():
        data=records(PROBES[n])
        labels={row[1]:row for row in data if row[0]=='entity'}
        _,objects,_,fetch=load(n)
        ids={row[3]:row[2] for row in fetch('properties') if row[:2]==['ui','entity']}
        headers={r[0]:r[-1] for r in (v.split('\t') for v in read(W/'screens'/trial/'pages.txt').split('\n') if v)}
        for (world,page),expected in POSSESSIVES.items():
            if world==n:
                assert headers[page].split('"')[1]==expected,(page,headers[page])
        originals={r[0]:r[-1] for r in (v.split('\t') for v in
                   read(W/'screens'/f'playBook103D{n}'/'pages.txt').split('\n') if v)}
        for world,page in ACTION_CAPTIONS:
            if world!=n:
                continue
            prefix,old,rest=originals[page].split('"',2)
            assert headers[page]==prefix+'"'+action_caption(n,page,old)+'"'+rest,(page,headers[page])
        regions={r[1]:r for r in data if r[0]=='region'}
        buildings={r[2].title():r for r in data if r[0]=='building'}
        for tag,title in headers.items():
            if not tag.startswith('lex8p'):
                continue
            native=title.partition(',')[0]
            row=buildings.get(native)
            if row is None:
                # The engine has already replaced simple kobold names in the caption.
                hits=[r for r in buildings.values() if r[6]=='-1' and
                      dec(g[b'simple_name'](name(L,r)) or b'')==native]
                assert len(hits)==1,(n,tag,title,hits)
                row=hits[0]
            expected=title.split('"')[1] if '"' in title else native
            record=name(L,row)
            result=dec(g[b'building_name'](record) or b'')
            if result!=expected:
                errors.append((n,tag,row[2],result,expected))
            record[b'nickname']=enc('Имя игрока')
            assert not g[b'building_name'](record)
            stats['buildings']+=1
        for r in data:
            if r[0]!='map':
                continue
            tag='lex5p'+r[1]
            record=name(L,regions[r[2]])
            expected=headers[tag].split('"')[1]
            result=dec(g[b'region_name'](record) or b'')
            if result!=expected:
                errors.append((n,tag,r[2],result,expected))
            record[b'nickname']=enc('Имя игрока')
            assert not g[b'region_name'](record)
            stats['regions']+=1
        for key,pos in ids.items():
            raw=labels[key]
            tag='lex7p'+pos
            expected=headers[tag].split('"')[1]
            assert raw[2]==objects['civ'][key][1]
            if re.search('[a-zA-Z]',raw[2]):
                assert raw[6]=='-1' and headers[tag].startswith(expected+',')
                stats['transliterated']+=1
            else:
                assert headers[tag].startswith(raw[2].title()+',')
            record=name(L,raw)
            result=dec(g[b'entity_name'](record) or b'')
            if result!=expected:
                errors.append((n,tag,key,result,expected))
            stats['single' if raw[6]=='-1' else 'generated']+=1
            record[b'nickname']=enc('Имя игрока')
            assert not g[b'entity_name'](record)
    print('Organisation, building and region names',dict(stats),'failures',len(errors))
    assert not errors,errors[:4]
    assert stats['single']+stats['generated']==592 and stats['transliterated']>0
    assert stats['regions']==233
    assert stats['buildings']==208


if __name__=='__main__':
    check()
