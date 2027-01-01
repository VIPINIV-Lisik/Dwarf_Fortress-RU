"""Gem names, cut styles, workshop notices and native Stocks / Item sheets."""

import collections
import re
import sys

from common import BUILD, W, dec, enc, read, rows
from test_grammar import lua_init


def reports():
    for line in """
rough rubies|Нужны неогранённые рубины
1 rough rubies|Нужен 1 неогранённый рубин
2 rough rubies|Нужно 2 неогранённых рубина
5 rough rubies|Нужно 5 неогранённых рубинов
rough red spinel|Нужна неогранённая красная шпинель
22 rough red spinels|Нужно 22 неогранённые красные шпинели
12 cut red spinels|Нужно 12 огранённых красных шпинелей
1 rough milk quartz|Нужен 1 неогранённый молочный кварц
rough rose quartz|Нужен неогранённый розовый кварц
21 large smoky quartzes|Нужен 21 крупный дымчатый кварц
1 large tiger iron|Нужен 1 крупный образец тигрового железа
2 cut rock crystals|Нужно 2 огранённых кристалла горного хрусталя
5 rough turquoise|Нужно 5 неогранённых образцов бирюзы
2 rough blue garnets|Нужно 2 неогранённых синих граната
rough cat's eyes|Нужны неогранённые кошачьи глаза
rough green glass|Нужно необработанное зелёное стекло
rough clear glass|Нужно необработанное прозрачное стекло
rough crystal glass|Нужен необработанный хрусталь
cut glass|Нужно гранёное стекло
large green glass gem|Нужен крупный самоцвет из зелёного стекла
2 large clear glass gems|Нужно 2 крупных самоцвета из прозрачного стекла
11 large crystal glass gems|Нужно 11 крупных самоцветов из хрусталя
1 cut crystal glass gems|Нужен 1 огранённый самоцвет из хрусталя
cut green glass gems|Нужны огранённые самоцветы из зелёного стекла
2 rough gems|Нужно 2 необработанных самоцвета
3 cut gems|Нужно 3 огранённых самоцвета
4 large gems|Нужно 4 крупных самоцвета
грубый рубины|Нужны неогранённые рубины
large красная шпинель|Нужна крупная красная шпинель
5 rough quartzes|Нужно 5 неогранённых кварцев
""".strip().splitlines():
        src,dest=line.split('|')
        yield ('Урист, Gem Cutter cancels Cut gems: Needs '+src+'.',
               'Огранщик Урист отменяет задание «Огранить самоцветы». '+dest+'.')


def fixture(qa):
    (qa/'qa/facets.in').write_bytes(enc(''.join(src+'\n' for src,dst in reports())))


def record(root,name):
    return [s.split('\t') for s in read(root/(name+'.txt')).splitlines()]


def frame(root,name):
    size,*text=read(root/(name+'.txt')).splitlines()
    w,_,h,*rest=size.split()
    assert len(text)==int(h) and int(w) in (160,192),size
    return int(w),text


def check(trials):
    lua,_,G,tr=lua_init()
    def apply(func,text):
        return dec(tr[func](enc(text)) or b'')
    def item(s):return apply(b'thing',s)
    def need(s):return apply(b'cancel_cause','Needs '+s)
    def gem(raw,kind,cap=None):
        output=G[b'gem_name'](enc(raw),enc(kind),cap)
        assert output,(raw,kind,cap)
        label,g=output
        assert g in range(1,5) and (not cap or len(label)<=cap),output
        return dec(label)

    for src,want in reports():
        actual=apply(b'translate_report',src)
        assert actual==want,(src,want,actual)
    assert item('rough wall')=='грубая стена'
    assert item('rough iron')=='грубое железо'
    assert item('rough quartz')=='неогранённый кварц'
    assert need('cut gems')=='нужны огранённые самоцветы'
    assert apply(b'work_label','Cut gems')=='Огранить самоцветы'
    for title in ('грубый гранит','грубая стена','большой щит','large marble','rare jade',
                  'неизвестной огранки рубины','огранки «иная» изумруды','огранки «роза» кожи'):
        assert not G[b'gem_name'](enc(title)),title
    assert not G[b'gem_name'](enc('large рубин'),b'PANTS')
    assert not apply(b'item_desc','These are unusual samples.')
    for src,dest in [
        ('These are грубый рубины.','Это неогранённые рубины.'),
        ('These are рубины.','Это огранённые рубины.'),
        ('Это пачка 5 рубины.','Здесь 5 огранённых рубинов.'),
        ('These are грубые кошачьи глаза.','Это неогранённые кошачьи глаза.'),
        ('These are грубое зелёное стекло.','Это необработанное зелёное стекло.'),
        ('These are огранки «роза» красные шпинели.','Это красные шпинели огранки «роза».'),
        ('These are овальный рубин кабошоны.','Это овальные кабошоны из рубина.'),
        ('This is a large овальный красная шпинель кабошон.','Это крупный овальный кабошон из красной шпинели.'),
        ('This is a large зелёное стекло gem.','Это крупный самоцвет из зелёного стекла.'),
        ('This is a large хрусталь gem.','Это крупный самоцвет из хрусталя.'),
        ('This is a шедевральный large огранки «роза» бирюза создан Урист.',
         'Это крупная бирюза огранки «роза» мастерской работы. Создатель — Урист.'),
    ]:
        assert apply(b'item_desc',src)==dest,(src,dest,apply(b'item_desc',src))

    # A parenthesized label and its count are separate decorations.
    # Verify an unopened group and its corresponding item independently.
    wrapped=lua.eval(b"""function(group,row,raw)
        local olddf,oldhack=df,dfhack
        df={item_type={ROUGH='ROUGH'}}
        dfhack={items={getDescription=function() return raw end}}
        local item={getType=function() return 'ROUGH' end}
        local ui={current_type='ROUGH',scroll_position_item=0,current_type_i_list={},
            current_type_a_amount={1},current_type_a_expanded={false}}
        local result={}
        local function text() return '('..raw..')' end
        local function paint(x,y,old,new) result[#result+1]=new end
        group(ui,160,66,text,paint)
        row(item,69,6,36,text,paint)
        df,dfhack=olddf,oldhack
        return result
    end""")
    out=wrapped(tr[b'gem_stock'],tr[b'gem_row'],enc('грубый рубины'))
    assert [dec(out[i]) for i in (1,2)]==['(Неогранённые рубины)','(неогранённые рубины)']
    base=BUILD/'data/vanilla'
    stones=read(base/'vanilla_materials/objects/inorganic_stone_gem.txt')
    gems={}
    for part in stones.split('[INORGANIC:')[1:]:
        pair=re.search(r'\[IS_GEM:([^:\]]+):([^:\]]+)',part)
        if pair:
            gems['INORGANIC:'+part.split(']')[0]]=pair.groups()
    assert len(gems)==127
    glass={'GLASS_GREEN':('зелёное стекло','зелёного стекла'),
           'GLASS_CLEAR':('прозрачное стекло','прозрачного стекла'),
           'GLASS_CRYSTAL':('хрусталь','хрусталя')}
    shapes=read(base/'vanilla_descriptors/objects/descriptor_shape_standard.txt')
    cuts={i:re.search(r'\[ADJ:([^\]]+)\]',part)[1] for i,part in enumerate(shapes.split('[SHAPE:')[1:])
          if part.split(']')[0].endswith(('_CUT_GEM','_CABOCHON'))}
    assert sorted(cuts)==list(range(13,35))
    phrases=rows('phrases',BUILD)
    table={r[1]:r[1:] for r in phrases if r[0]=='C'}
    for s in read(BUILD/'df-ru/adaptation/nouns.tsv').splitlines():
        forms=s.split('\t')
        if len(forms)==6:
            table.setdefault(forms[0],forms)
    assert {tuple(r[2:]) for r in phrases if r[:2]==['D','gem_pair']}==set(gems.values())
    words=read(BUILD/'df-ru/adaptation/names-en.tsv')
    names={b:a for a,b in (r.split('\t') for r in words.splitlines())}

    def sex(one):
        if one.endswith(('а','я','шпинель')):
            return 2
        if one.endswith('о'):
            return 3
        return 1
    def agree(adj,g):
        return adj[:-2]+['ый','ая','ое','ые','ых'][g-1]

    checked=0
    for one,many in gems.values():
        g=sex(one)
        units=many.startswith(('кристаллы ','образцы '))
        if units:
            simple=many.replace('образцы ','образец ').replace('кристаллы ','кристалл ')
            few=many.replace('образцы ','образца ').replace('кристаллы ','кристалла ')
        else:
            simple=one
            prefix=many if g==2 else table[many][1]
            few=' '.join(prefix.split()[:-1]+[table[one][1].split()[-1]])
        for label in (one,many):
            for src,adj in [('rough','неогранённый'),('cut','огранённый'),('large','крупный')]:
                term=src+' '+names[label]
                plain=agree(adj,g if label==one else 4)+' '+label
                assert item(term)==plain,(term,plain,item(term))
                for n in (0,1,2,4,5,11,12,14,21,22,25,101,111,114):
                    single=n%10==1 and n%100!=11
                    small=n%10 in (2,3,4) and n%100 not in (12,13,14)
                    natural=1 if units else g
                    gender=natural if single else 4 if small and natural==2 else 5
                    body=simple if single else few if small else table[many][1]
                    verb=['нужен','нужна','нужно'][natural-1] if single else 'нужно'
                    want=f'{verb} {n} {agree(adj,gender)} {body}'
                    actual=need(f'{n} {term}')
                    assert actual==want,(term,want,actual)
                    checked+=1
    print('Gem labels',2*len(gems),'counted requests',checked,'manual notices',len(list(reports())))

    def form(token,kind,shape):
        big=kind=='GEM'
        if token in glass:
            one,gen=glass[token]
            body='самоцвет из '+gen if big else one
            g=1
        else:
            one,many=gems[token]
            gen=table[one][1]
            body=one if big else many
            g=sex(one)
        if shape<17:
            return ('крупный '+cuts[shape]+' кабошон из ' if big else cuts[shape][:-2]+'ые кабошоны из ')+gen
        return (agree('крупный',g)+' ' if big else '')+body+' '+cuts[shape]

    def header(token,kind):
        if token in glass:
            one,gen=glass[token]
            if kind=='GEM':
                return 'крупный самоцвет из '+gen
            adj='необработанный' if kind=='ROUGH' else 'огранённый'
            return agree(adj,1 if token=='GLASS_CRYSTAL' else 3)+' '+one
        one,many=gems[token]
        if kind=='GEM':
            return agree('крупный',sex(one))+' '+one
        return ('неогранённые ' if kind=='ROUGH' else 'огранённые ')+many

    from screens import verify_finished, verify_overlay
    for trial in trials:
        root=W/'screens'/trial
        verify_finished(root)
        verify_overlay(root)
        orders=record(root,'stones')
        found={int(r[2]):r for r in orders}
        assert len(found)==len(orders) and len(orders) in (18,27,390)
        piles=len(orders)==18
        observed=collections.Counter()
        for token,kind,i,raw in record(root,'stonesCuts'):
            i=int(i)
            assert kind in ('SMALLGEM','GEM')
            observed[token,kind,i]+=1
            want=form(token,kind,i)
            assert gem(raw,kind)==want,(token,kind,i,raw,gem(raw,kind),want)
            label=gem(raw,kind,34)
            assert not re.search('[a-zA-Z]|\u2026|\\.\\.\\.',label) and len(label)<=34
            sentence=('These are ' if kind=='SMALLGEM' else 'This is a ')+raw+'.'
            result=apply(b'item_desc',sentence)
            assert result=='Это '+want+'.',(token,sentence,result,want)
        assert set(observed.values())=={2 if piles else 1}
        assert sum(observed.values())==len(found)//3*44
        print(trial,'in-game shape combinations',len(observed))

        def visible(i,cap,shown):
            tok,kind,idx,count,grade,plain,decorated,_=found[int(i)]
            suffix=f' [{count}]' if count!='1' else ''
            assert plain.endswith(suffix)
            pre,hit,post=decorated.partition(plain)
            assert hit and pre==post,(i,plain,decorated)
            if grade=='5':
                assert pre=='\x0f'
                pre=post=''
                # Masterwork stars occupy two graphic cells. A natively
                # inflected cabochon can use more cells than the raw noun.
                available=max(len(plain),len(shown)) if plain.endswith(' кабошон') else len(plain)
                cap=min(cap-2,available)
            title=gem(plain.removesuffix(suffix),kind,cap-len(pre+post+suffix))
            want=pre+title+suffix+post
            assert shown==want,(trial,i,tok,plain,shown,want)
            assert not re.search('[a-zA-Z]|груб|\\.\\.\\.',shown),shown

        if (root/'rROUGH0.txt').exists():
            seen=set()
            for kind in ('ROUGH','SMALLGEM','GEM'):
                for offset in [*range(0,721,48),732]:
                    key=kind+str(offset)
                    ids=record(root,'r'+key)
                    w,data=frame(root,'p'+key)
                    x=w//3-3
                    assert len(ids)==130
                    for j,(group,n,expanded,idx) in enumerate(ids):
                        assert (int(group),n,expanded)==(j,'1','1')
                        token,cat,*rest=found[int(idx)]
                        assert kind==cat
                        y=10+j*6-offset
                        if 10<=y<=58:
                            group=data[y][x:w-42].strip()
                            want=header(token,kind)
                            assert group==want[0].upper()+want[1:],(trial,idx,group,want)
                        if 10<=y+3<=58:
                            shown=data[y+3][x+5:w-42].strip()
                            visible(idx,w-57-x,shown)
                            seen.add(int(idx))
            assert seen==found.keys() and len(seen)==390
            print(trial,'stock groups and rows',len(seen))
        if (root/'sent0.txt').is_file():
            from test_reports import trial as check_view
            sent=[row[2] for n in range(2) for row in record(root,'sent'+str(n))]
            assert sent==[source for source,want in reports()]
            check_view(trial)
        if (root/'card119.txt').exists():
            samples=record(root,'cardmemory')
            assert len(samples)==120 and len({(r[1],r[3]) for r in samples})==1
            phases=collections.Counter()
            for index,(card,idx,width,src,memory) in enumerate(samples):
                assert card=='card'+str(index) and width in ('0','54')
                assert found[int(idx)][:2]==['INORGANIC:TURQUOISE','GEM']
                w,data=frame(root,card)
                visible(idx,36,data[6][w-91:w-43].strip())
                shown=' '.join(s[w-96:w-40].strip() for s in data[10:15]).strip()
                expected=apply(b'item_desc',src)
                assert shown==expected and 'мастерской работы. Создатель — ' in shown,(card,shown,expected)
                phases[width]+=1
            print(trial,'steady item frames',len(samples),'native widths',dict(phases))
        elif (root/'cardmemory.txt').exists():
            seen=set()
            qualities=set()
            for index,(card,idx,width,src,memory) in enumerate(record(root,'cardmemory')):
                assert card=='card'+str(index) and width=='54'
                tok,kind,_,count,q,plain,*rest=found[int(idx)]
                assert int(idx) not in seen
                seen.add(int(idx))
                qualities.add(int(q))
                groups=record(root,'list'+str(index))
                w,data=frame(root,'stock'+str(index))
                x=w//3-3
                if piles:
                    assert groups[index%6][1]==idx,(card,idx,groups)
                    y=int(groups[index%6][2])
                    for j in range(3):
                        token=found[int(groups[2*j][1])][0]
                        total=sum(int(found[int(row[1])][3]) for row in groups[2*j:2*j+2])
                        label=header(token,kind)
                        if kind=='GEM':
                            label='крупные '+(gems[token][1] if token in gems else 'самоцветы из '+glass[token][1])
                        group=data[10+9*j][x:w-42].strip()
                        assert group==label[0].upper()+label[1:]+f' [{total}]',(idx,label,group)
                else:
                    assert groups[index%9][-1]==idx,(card,idx,groups)
                    y=13+min(index%9,7)*6
                visible(idx,w-57-x,data[y][x+5:w-42].strip())
                w,data=frame(root,card)
                visible(idx,36,data[6][w-91:w-43].strip())
                actual=' '.join(s[w-96:w-40].strip() for s in data[10:15]).strip()
                want=apply(b'item_desc',src)
                captured=' '.join(line.strip() for line in memory.split('|')).strip()
                # On a native rebuild the box may still hold the original.
                # The overlay must already be showing the translated text.
                assert want==actual and captured in (want,src.strip()),(card,src,actual,captured,want)
                assert not re.search('[a-zA-Z]|груб|\\.\\.\\.',actual),actual
                if count=='1':
                    assert want.startswith('Это ') and gem(plain,kind) in want,(card,plain,want)
                else:
                    totals={
                        0:'Здесь 3 неогранённые красные шпинели.',
                        2:'Здесь 5 неогранённых рубинов.',
                        3:'Здесь 2 неогранённых рубина.',
                        4:'Здесь 7 заготовок из прозрачного стекла.',
                        6:'Здесь 3 красные шпинели овальной огранки.',
                        8:'Здесь 5 рубинов огранки «роза».',
                        9:'Здесь 2 овальных кабошона из рубина.',
                        10:'Здесь 7 самоцветов из прозрачного стекла огранки «суженный багет».',
                    }
                    assert actual==totals[index],(index,actual)
                if q=='5':
                    maker=re.search(r'(?: создан | created by )(.+?)\.\s*$',src)
                    assert maker and actual.endswith('. Создатель — '+maker[1]+'.'),(src,actual)
            assert seen==found.keys() and len(seen)==(18 if piles else 27) and qualities==set(range(6))
            print(trial,'stock and item sheet IDs, titles and body text',len(seen),'grades',len(qualities))

if __name__=='__main__':
    check(sys.argv[1:])
