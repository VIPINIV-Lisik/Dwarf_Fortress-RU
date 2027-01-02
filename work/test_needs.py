import collections
import re
import sys

from common import BUILD, dec, enc, rows
from evidence import Evidence
from test_memories import gender
from test_sheets import readpanels


def entries():
    parts=collections.defaultdict(dict)
    for r in rows('phrases',BUILD):
        if r and r[0]=='D' and r[1] in ('needplus','needcause','needlack','lostfocus','needlvl','needsum'):
            parts[r[1]][r[2]]=r[3]
    assert set(parts['needplus']).isdisjoint(set(parts['needlack']))
    assert set(parts['needplus'])|set(parts['needlack'])==set(parts['needcause'])
    assert len(parts['needplus'])==len(parts['needlack'])==31
    assert len(parts['needlvl'])==len(parts['needsum'])==7
    return parts

def english(src):
    return ' '.join(re.sub(r'\[C:\d+:\d+:\d+\]|\[P\]','',src).removesuffix('.').split())

def sentence(src,parts):
    text=english(src)
    if text.startswith('Overall, '):
        p,key=text[9:].split(' is ',1)
        return gender(parts['needsum'][key],['he','she','it'].index(p))+'.','summary',key
    p,why=text.split(' is ',1)
    i=['He','She','It'].index(p)
    for form,kind in [('needlack','lostfocus'),('needplus','needlvl')]:
        for level,status in parts[kind].items():
            if not why.startswith(level+' '):
                continue
            rest=why[len(level)+1:]
            key=rest
            deity=''
            for pattern in parts[form]:
                if not pattern.endswith('{X}') or not rest.startswith(pattern[:-3]):
                    continue
                key=pattern
                deity=rest[len(key)-3:]
                break
            if key not in parts[form]:
                continue
            prefix=parts[form][key].replace('{X}',deity)
            if form=='needplus':
                prefix+=' '+['он','она','оно'][i]
            else:
                prefix+=','
            return prefix+' '+gender(status,i)+'.',form,key
    raise AssertionError(text)

def offline(parts):
    examples = {
        'He is not distracted after being unable to practice a craft.':
            'Нет возможности заниматься ремеслом, но ему это не мешает.',
        'She is level-headed after staying occupied.':
            'После того как удалось занять себя делом, она мыслит ясно.',
        'He is untroubled after acquiring something.':
            'После приобретения новой вещи он спокоен.',
        'She is not distracted after being unable to argue.':
            'Не доводится спорить, но ей это не мешает.',
        'He is unfocused after a lack of trouble-making.':
            'Не удаётся пошалить, и ему трудно собраться.',
        'She is distracted after being away from family.':
            'Живёт вдали от родных, и это её отвлекает.',
        'He is badly distracted after being unable to pray to Литаст.':
            'Не удаётся помолиться божеству «Литаст», и он почти не может сосредоточиться.',
        'She is level-headed after communing with Литаст.':
            'После общения с божеством «Литаст» она мыслит ясно.',
    }
    for source, expected in examples.items():
        actual = sentence(source, parts)[0]
        assert actual == expected, (source, expected, actual)
    labels=set()
    for pron in ['He','She','It']:
        for form,kind in [('needlack','lostfocus'),('needplus','needlvl')]:
            for key in parts[form]:
                for level in parts[kind]:
                    en=f'{pron} is {level} {key}.'.replace('{X}','Литаст')
                    ru,domain,_=sentence(en,parts)
                    assert form==domain and (('Литаст' in ru)==('{X}' in key)),(en,ru)
                    assert not re.search('[a-zA-Z{}|]|  |по имени|без помощи другим|поупражнявшись в навыке|послушав красноречие',ru),(en,ru)
                    assert enc(ru)==enc(dec(enc(ru)))
                    # The game attaches a full stop after laying out the
                    # last word. Don't let it occupy a 54th cell in a 53-wide
                    # row in a fixed phrase the game can actually generate.
                    if '{X}' not in key and (form=='needlack' or level not in parts['lostfocus']):
                        assert len(enc(ru))!=54,(en,ru)
                    labels.add(ru)
        for key in parts['needsum']:
            ru,_,_=sentence(f'Overall, {pron.lower()} is {key}.',parts)
            assert not re.search('[a-zA-Z{}|]',ru)
    print('Needs: 31 unfulfilled, 31 fulfilled, 7 summaries, 7 levels,',len(labels),'different phrases')

def captured_needs(trial,parts):
    # These four captures predate the edits to the need descriptions.
    # Keep the generated table intact for offline checks and fresh captures.
    if trial not in ('resCardFull1','resCardFull2','resCardAllFocus3','resCardAllFocus4'):
        return parts
    return {**parts,
        'needlack':{**parts['needlack'],
            'after being unable to make romance':'Нет романтических отношений',
            'after a lack of decent meals':'Не хватает хорошей еды',
            'after being unable to practice a craft':'Ремесло пришлось отложить'},
        'needplus':{**parts['needplus'],
            'after staying occupied':'Пока есть чем заняться,',
            'after acquiring something':'Обзаведясь новой вещью,'}}


def check(trial,parts):
    t=Evidence(trial)
    parts=captured_needs(trial,parts)
    ok,stats=t.expect,t.stats
    meta={r[0]:r[2:] for r in t.table('sheetLog') if r[1]=='P'}
    residents=set()
    seen=set()
    for i in range(7):
        a,b,c,d,e,f=[name+str(i) for name in ['Traits','Values','Likes','Needs','More','Back']]
        unit,sex=meta[a][:2]
        residents.add(unit)
        ok(t.raw(d)==t.raw(f),'redisplay',i)
        ok(t.raw('raw'+d)==t.raw('raw'+f),'colour redisplay',i)
        for tab,name in enumerate((a,b,c,d,e,f)):
            u,g,cur,offset,nbox,nneeds=meta[name]
            ok((u,g)==(unit,sex) and int(cur)==min(3,tab),'panel',name,meta[name])
            w,h,screen=t.snap(name)
            boxes=list(readpanels(t.path/('raw'+name+'.txt')))
            ok(len(boxes)==int(nbox)>0,'box count',name)
            lines=[]
            total=0
            for j,width,kind,raw,panel_rows in boxes:
                ok(width>0 and kind==b'personality','body type',name,width,kind)
                en=dec(raw)
                text=' '.join(dec(s) for s,_ in panel_rows if s)
                for s,col in panel_rows:
                    ok(len(s)<=width and len(s)==len(col),'width',name,j,dec(s))
                    lines.append(dec(s))
                if not en:
                    continue
                ok(text and not re.search(r'[a-zA-Z{}|\[\]]',text),'Latin text',name,j,text[:120])
                if name==c:
                    for part,ru in [('the words of ','стихи в жанре '),('the sound of ','музыку в стиле '),('the sight of ','танец ')]:
                        if part in en:
                            title=en.split(part,1)[-1].split(' and ')[0].split(', ')[0].split('.')[0].strip()
                            ok(ru+'«'+title+'»' in text,name,'art form',part,title,text)
                            stats['art forms']+=1
                    if 'the color цвета ' in en:
                        ok('цвет жжёной умбры' in text and 'цвета жжёной умбры цвет' not in text,'colour name',name,text)
                        stats['genitive colour']+=1
                    if 'абрикос' in en:
                        ok('абрикосы' in en and 'абрикосы' in text,'saved plural',name,text)
                        stats['saved fruit']+=1
                if name!=d:
                    continue
                total+=1
                try:
                    value,form,key=sentence(en,parts)
                except (AssertionError,ValueError,KeyError):
                    ok(False,name,'unrecognised',en)
                    continue
                ok(value==text,'meaning',name,en,text,value)
                seen.add(key)
                stats[form]+=1
                initial=re.match(r'\[C:(\d+):(\d+):(\d+)\]',en)
                if initial:
                    x,y,z=map(int,initial.groups())
                    ok(set(b''.join(c for _,c in panel_rows))=={x+8*y+64*z},'colour',name,en)
                stats['paragraphs']+=1
            if name==d:
                ok(total==1+int(nneeds),'need count',name,total,nneeds)
            visible=[s[w-96:w-36].rstrip() for s in screen[20:h-5]]
            expected=lines[int(offset):int(offset)+len(visible)]
            expected+=['']*(len(visible)-len(expected))
            stats['lines']+=sum(bool(s) for s in visible)
            stats['scrolls']+=int(int(offset)>0)
            for y,(s,r) in enumerate(zip(visible,expected)):
                ok(s==r,'screen',name,y+20,s,r)
            if name==e:
                ok(len(lines)-int(offset)<=len(visible),'missing end',name,len(lines),offset)
    ok(len(residents)==7,'resident count',residents)
    ok(stats['genitive colour']==stats['saved fruit']==1 and stats['art forms']>=12,'preference coverage')
    stats['different']=len(seen)
    return t.result('needs')

if __name__=='__main__':
    data=entries()
    offline(data)
    if sys.argv[1:]:
        sys.exit(not all([check(tag,data) for tag in sys.argv[1:]]))
