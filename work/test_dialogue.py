import collections
import re
import sys

from common import W, dec, enc, read
from evidence import Evidence
from test_grammar import lua_init

# These captures predate the expanded search vocabulary and the explicit
# separation of a creature's description from its name. Pin both versions.
ARCHIVES = {'tryTalk7', 'tryTalk8', 'playTalkB1', 'playTalkWideB1', 'playTalk114BS', 'playTalk114BW'}
HINTS = {
    2: ('торговля, обмен, сделка, долги, купить, продать',
        'торговля, обмен, сделка, долги, купить, продать, погасить'),
    94: ('обменять, обмен, дать, взять, показать, предложить',
         'обменять, обмен, дать, взять, показать, предложить, передать, вещи'),
    3: ('спутник, присоединиться, группа', 'спутник, присоединиться, отряд, группа, вместе'),
    104: ('владение, притязания, группа', 'владение, права, притязания, место, группа'),
    32: ('приключение, спутник', 'приключение, спутник, отряд'),
    33: ('проводник, место, дорога', 'проводник, проводить, место, дорога'),
    180: ('выступление, развлечь', 'выступление, труппа, развлечь'),
}
NAMED = {
    12: 'циклоп', 14: 'слепой пещерный огр', 16: 'динго', 18: 'динго', 20: 'троглодит',
    22: 'динго', 24: 'лунное создание', 26: 'теневая огрица', 28: 'теневая огрица',
    30: 'сумеречное создание', 32: 'невеста сумеречного создания', 34: 'муж лунного создания',
    38: 'минотавр', 40: 'ужас зла', 42: 'ночной урод', 44: 'мрачное чудище', 46: 'вечерний ужас',
    48: 'ночное создание', 50: 'ночное чудище', 52: 'теневое чудище', 54: 'рух',
}

def offline():
    _,_,_,tr=lua_init()
    rows_=[s.split('\t') for s in read(W/'screens/tryTalk2/choiceDataMeta.txt').splitlines() if s.startswith('values\t')]
    count=0
    for r in rows_:
        if r[3]!='198':
            continue
        source=r[8].replace('|',' ')
        v,n=map(int,r[4:6])
        label,keys,words=map(dec,tr[b'choice_option'](enc(source),198,v,n))
        remark='одобрение' if 'значение of ' in source else 'отрицание' if 'бесполезность of ' in source else 'оговорки'
        assert keys.endswith(remark),(source,keys)
        assert ('(не ваши ценности)' in source)==('(вопреки вашим убеждениям)' in label)
        assert len(label)<=80 and not re.search('[a-zA-Z]',label+keys+words)
        assert dec(tr[b'choice_option'](enc(label),198,v,n)[0])==label
        count+=1
    assert count==99
    print('Original labels checked',count)

def check(trial):
    test=Evidence(trial)
    ok,stats=test.expect,test.stats
    _,_,_,tr=lua_init()
    hdr={}
    choices,meta=collections.defaultdict(list),collections.defaultdict(list)
    for r in test.table('choiceDataMeta'):
        meta[r[0]].append(r)
    for r in test.table('choiceData'):
        if r[1]=='P':
            hdr[r[0]]=r
        elif r[1]=='C':
            choices[r[0]].append(r)
    visible=collections.defaultdict(set)
    # In region 20701 the starting character may know one patron, or
    # none. Determine that from creation, independently of the menu under test.
    patron = 'Ваше божество' in test.raw('hero')
    gods = [r for r in meta['ask'] if r[3]=='170' and 25<=int(r[4])<=31]
    ok(len(gods)==int(patron),'patron question',gods,patron)
    if gods:
        ok(gods[0][8].removeprefix('Спросить о ').split()[0] in test.raw('hero'),
           'wrong patron',gods[0][8])
    counts={'where':57,'rep':62+int(patron),'guide':57,'belief':100,'rumor':31}
    start={'where':'afterSearch','rep':'ask','guide':'guide','belief':'values','rumor':'rumors'}
    end={'where':'endWhere','rep':'endAsk','guide':'endGuide','belief':'endValues','rumor':'endRumors'}
    sections={}
    for name in counts:
        for tag in hdr:
            if tag in (start[name],end[name]) or re.fullmatch(name+r'\d+',tag):
                sections[tag]=name
    def signature(tag):
        return sorted(tuple(m[2:8]) for m in meta[tag])
    for tag,head in hdr.items():
        w,h,a=test.snap(tag)
        x=w//2-41
        info=choices[tag]
        n=len(info)
        ok(n==len(meta[tag])==int(head[4]),tag,'record count',len(meta[tag]),head)
        if not n:
            continue
        ok(sorted(int(r[3]) for r in info)==list(range(n)),tag,'missing action')
        group=sections.get(tag)
        if group:
            ok(n==counts[group],tag,'menu',n)
            ok(signature(tag)==signature(start[group]),tag,'changed action')
        if tag.startswith('q') or tag in ('pickCareer','pickRumor'):
            ok(signature(tag)==signature('topics'),tag,'filtered topics')
        if tag.startswith('v') or tag in ('clear','repeated'):
            ok(signature(tag)==signature('values'),tag,'filtered values')
        if head[5]:
            stats['queries']+=1
        total=sum(int(r[6])+2 for r in info)
        top=max(25,h-5-total)
        y=top-int(head[3])
        letter=0
        for r,m in zip(info,meta[tag]):
            key=int(r[3])
            kind=int(r[4])
            labels=[s.rstrip() for s in m[8].split('|')]
            ok((m[1],m[2],m[3])==(r[2],r[3],r[4]) and len(labels)==int(r[6]),tag,'identity',key)
            if top-1<=y<=h-6:
                ok(a[y][x-2]==chr(97+letter),tag,'shortcut',y,letter,a[y][x-2])
                letter+=1
            if top-1<=y and y+len(labels)<=h-6:
                if group:
                    visible[group].add(key)
                stats['visible']+=1
                for j,label in enumerate(labels):
                    shown=a[y+j][x:x+83].rstrip()
                    ok(shown==label and len(label)<=80,tag,key,'line',y+j,shown,label)
                title=' '.join(labels).strip()
                ok(not re.search(r'[a-zA-Z]|[.]{3}|\bо себя|не ваши ценности',title),tag,'title',key,title)
                if kind==198:
                    ok(('вопреки вашим убеждениям' in title)==(key>=33),tag,'conflict',key,title)
                args = kind, int(m[4]), int(m[5])
                translated=tr[b'choice_option'](enc(title), *args)
                if trial in ARCHIVES and kind == 78 and key in NAMED:
                    prefix = 'Узнать, где '+NAMED[key]+' '
                    name = title.removeprefix(prefix)
                    ok(title.startswith(prefix) and name[:1].isupper(), tag, 'recorded name', key, title)
                    title = prefix+'по имени '+name
                    ok(len(title) <= 80 and translated == tr[b'choice_option'](enc(title), *args),
                       tag, 'repeat named question', key, title)
                    stats['named'] += 1
                if isinstance(translated,tuple):
                    ok(title==dec(translated[0]),tag,'second pass',key,title,dec(translated[0]))
                    if translated[1]:
                        hint=a[y+len(labels)][x:x+81].rstrip()
                        keys = dec(translated[1])
                        recorded = keys
                        if trial in ARCHIVES and kind in HINTS:
                            recorded, current = HINTS[kind]
                            ok(keys == current, tag, 'current search words', kind, keys, current)
                            stats['expanded'] += 1
                        ok(hint=='Поиск  —  '+recorded and len('Поиск  —  '+keys)<=80,
                           tag,'hint',key,hint,keys)
                        stats['hints']+=1
                else:
                    ok(title==dec(translated),tag,'reentered label',key)
            y+=len(labels)+2
    if trial in ARCHIVES:
        ok(stats['expanded'] == 73 and stats['named'] in (27, 28), 'historical text coverage', stats)
    for group,n in counts.items():
        ok(visible[group]==set(range(n)),group,'not visible',set(range(n))-visible[group])
        stats[group]=len(visible[group])
    beliefs=set()
    contrary=0
    for r,m in zip(choices['clear'],meta['clear']):
        if r[4]!='198':
            continue
        v,level=map(int,m[4:6])
        label=r[7].strip()
        contrary+='вопреки вашим убеждениям' in label
        attitude=r[8].split('|')[0]
        ok(attitude==('value' if level>10 else 'worthlessness' if level< -10 else 'nuances'),'stance',v,level,attitude)
        beliefs.add((v,attitude))
    ok(len(beliefs)==99 and contrary==66,'values',len(beliefs),contrary)
    stats.update(warnings=contrary,stances=len(beliefs))
    for ix,k in enumerate([76,2,8,17,172,8,8,17,8,17,76]):
        ok(int(choices['q'+str(ix)][0][4])==k,'order',ix,k)
    for tag in ('q7','q9','clear'):
        ok([int(r[3]) for r in choices[tag]]==list(range(len(choices[tag]))),tag,'native order')
    ok(meta['v0'] and [r[2:8] for r in meta['v0']]==[r[2:8] for r in meta['v1']],'yo equivalence')
    ok([int(r[4]) for r in meta['v1'][:3]]==[23]*3,'labor')
    ok([int(r[4]) for r in meta['v2'][:3]]==[0]*3,'law')
    ok([int(r[4]) for r in meta['v3'][:3]]==[18]*3,'harmony')
    ok(test.raw('endValues')==test.raw('repeated'),'revisit')
    ok(choices['qAccepted'][0][4]=='76' and len(choices['afterSearch'])==57 and choices['afterSearch'][0][4]=='78','directions')
    ok(choices['pickRumor'][0][4]=='17' and len(choices['pickedRumor'])==31 and choices['pickedRumor'][0][4]=='13','rumor')
    ok(choices['pickCareer'][0][4]=='8' and hdr['afterCareer'][2]=='false' and 'Вы:' in test.raw('said'),'occupation')
    return test.result('dialogue')

if __name__=='__main__':
    offline()
    sys.exit(not all([check(k) for k in sys.argv[1:]]))
