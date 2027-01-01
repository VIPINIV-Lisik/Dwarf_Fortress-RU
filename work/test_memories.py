import collections
import re
import sys

from common import BUILD, dec, enc, rows
from evidence import Evidence

# Resolve the recorded English phrases independently, keeping English tags
# and grammar keys out of the expected display text.
def gender(text,i):
    def gendered(m):
        parts=m[1].split('|')
        return parts[i] if len(parts)>i else parts[0]
    return re.sub(r'\{([^{}]*\|[^{}]*)\}',gendered,text)

def sections():
    parts=collections.defaultdict(dict)
    for r in rows('phrases',BUILD):
        if r[0]=='D' and r[1] in ('emo_is','emo_feels','emo_in','experience','circ','recall','memory'):
            parts[r[1]][r[2]]=r[3]
    return parts

def offline():
    parts=sections()
    assert len(parts['circ'])==928 and sum(len(parts[k]) for k in ('emo_is','emo_feels','emo_in'))==127
    labels=0
    for category,d in parts.items():
        for en,ru in d.items():
            assert ru.strip() and ru==ru.rstrip() and enc(ru)==enc(dec(enc(ru)))
            if category=='circ':
                assert ru.startswith((' ', ', ')),ru
            for i in range(3):
                value=gender(ru,i)
                value=re.sub(r'\{[XY](?::(?:acc|ins|pre|gen))?\}','Пример',value)
                assert not re.search('[a-zA-Z{}|]|полона |полоно |прокрадывании|услышав слух|чьи-то чьи-то|мёртвый труп',value),(en,ru)
                labels+=1
    assert set(parts['recall'])>=set(parts['circ'])
    assert all(v.startswith(('о ','об ')) for v in parts['recall'].values())
    assert all(en in parts['memory'] and en.capitalize() in parts['memory']
               for k in ('emo_is','emo_feels','emo_in') for en in parts[k])
    assert parts['memory']['Love']=='Любовь'
    assert parts['memory']['Fondness']=='Симпатия'
    assert parts['memory']['Tenderness']=='Нежность'
    assert parts['recall']['a new romance']=='о новом романе'
    assert parts['recall']['talking with a friend']=='о разговоре с другом'
    assert parts['emo_feels']['fondness']=='симпатию'
    assert parts['experience']['fondness']=='симпатию'
    assert all(parts['emo_feels'][k]==v and not v.startswith('себя ') for k,v in parts['experience'].items())
    assert parts['emo_feels']['tenderness']=='нежность'
    assert gender(parts['emo_is']['disgusted'],1)=='полна отвращения'
    assert gender(parts['circ']['when caught in the rain'],0).endswith('попал под дождь')
    assert gender(parts['circ']['when caught in the rain'],1).endswith('попала под дождь')
    assert parts['circ']['after hearing a rumor']==parts['circ']['hearing a rumor']
    assert 'зала гильдии' in parts['circ']['after the establishment of a guildhall for {X}']
    assert 'помощи другим' not in parts['circ']['after being unable to help anybody for too long']
    rules=prepare()
    for source, expected in (
        ('She felt love as she was caught up in a new romance.',
         'Она испытывала любовь, когда у неё завязался новый роман.'),
        ('He feels fondness talking with a friend.',
         'Он испытывает симпатию во время разговора с другом.'),
        ('He felt fondness remembering talking with a friend.',
         'Он испытывал симпатию при воспоминании о разговоре с другом.'),
        ('She feels free talking with a friend.',
         'Она чувствует себя свободной во время разговора с другом.'),
    ):
        assert render(source,rules)[0]==expected,source
    print('Circumstances 928, emotions 127, memory keys',len(parts['recall']),len(parts['memory']),'variants',labels)

def prepare():
    parts=sections()
    forms={}
    for i,(p,pos) in enumerate([('He','his'),('She','her'),('It','its')]):
        for key,ru in parts['circ'].items():
            en=key.replace('{p}',p.lower()).replace('{pos}',pos)
            forms[p,en]=gender(ru,i)
    return parts,forms
def render(s,rules):
    parts,forms=rules
    en=' '.join(re.sub(r'\[C:\d+:\d+:\d+\]','',s).removesuffix('.').split())
    pron,content=en.split(' ',1)
    if pron in ('Spring','Summer','Autumn','Fall','Winter') and content.isdecimal():
        return {'Spring':'Весна','Summer':'Лето','Autumn':'Осень','Fall':'Осень','Winter':'Зима'}[pron]+' '+content+' года',''
    if ' remembering ' in en and pron not in ('He','She','It'):
        emotion,why=en.split(' remembering ',1)
        feeling=parts['memory'][emotion]
        return feeling+' при воспоминании '+parts['recall'][why]+'.',feeling
    i={'He':0,'She':1,'It':2}[pron]
    subject=['Он','Она','Оно'][i]
    for pattern,k,start in (
        ("doesn't feel anything ",'','ничего не чувствует'),
        ("didn't feel anything ",'','ничего не {чувствовал|чувствовала|чувствовало}'),
        ('is in ','emo_in',''),('was in ','emo_in','{был|была|было} '),
        ('is ','emo_is',''),('was ','emo_is','{был|была|было} '),
        ('feels ','emo_feels','чувствует '),('felt ','emo_feels','{чувствовал|чувствовала|чувствовало} ')):
        if not content.startswith(pattern):
            continue
        rest=content[len(pattern):]
        if k:
            found=next((x for x in sorted(parts[k],key=len,reverse=True) if rest.startswith(x+' ')),None)
            if not found:
                continue
            rest=rest[len(found)+1:]
            feeling=gender(parts[k][found],i)
            if k=='emo_feels' and found in parts['experience']:
                start='испытывает ' if pattern=='feels ' else '{испытывал|испытывала|испытывало} '
        else:
            feeling=''
        memory=rest.startswith('remembering ')
        if memory:
            tail=' при воспоминании '+parts['recall'][rest.removeprefix('remembering ')]
        else:
            tail=forms.get((pron,rest))
        if not tail:
            continue
        return subject+' '+gender(start,i)+feeling+tail+'.',feeling
    raise AssertionError(en)

def check(tag):
    t=Evidence(tag)
    rules=prepare()
    ok,stats=t.expect,t.stats
    info={}
    thoughts=collections.defaultdict(list)
    memories=collections.defaultdict(list)
    for row in t.table('mindLog'):
        if row[1]=='P':
            info[row[0]]=row
        elif row[1]=='T':
            thoughts[row[0]].append(row)
        elif row[1]=='M' and row[3]:
            memories[row[0]].append(row)
    ok('no display match' not in t.raw('status'),'navigation')
    seen=set()
    sexes=set()
    phrases=set()
    for i in range(7):
        a,b,c,d=[k+str(i) for k in ['Face','Now','Mem','Again']]
        if any(k not in info for k in [a,b,c,d]):
            ok(False,i,'missing panel')
            continue
        unit,sex=info[a][2:4]
        seen.add(unit)
        sexes.add(sex)
        ok(info[c][4]=='1' and info[b][4]==info[d][4]=='0','tabs',i)
        ok(info[b][2]==info[c][2]==info[d][2]==unit,'unit changed')
        ok(t.raw(b)==t.raw(d),'redisplay',i)
        ok(t.raw(c).find('Воспоминания')!=-1,'memories',i)
        w,h,page=t.snap(a)
        quote=' '.join(s[w-98:w-42].strip() for s in page[45:47])
        ok(not re.search('[a-zA-Z]{2}',quote),'first person',i,quote)
        for name,group,kind in [(b,thoughts[b],'thoughts'),(c,memories[c],'memories'),(d,thoughts[d],'redisplay')]:
          w,h,page=t.snap(name)
          visible=' '.join(s[w-96:w-36].strip() for s in page[20:h-5] if s[w-96:w-36].strip())
          expected=[]
          for r in group:
            try:
                value,feeling=render(r[3],rules)
            except (AssertionError,ValueError,KeyError):
                ok(False,i,'unrecognised',r[3])
                continue
            expected.append(value)
            phrases.add(value)
            if r[4]:
                actual=r[4].replace('|',' ')
                ok(actual==value,'value',r[3],value,actual)
                colors=bytes.fromhex(r[5].replace('|',''))
                ok(len(r[4].replace('|',''))==len(colors),'color length',i)
                tags=[int(a)+int(b)*8+int(c)*64 for a,b,c in re.findall(r'\[C:(\d+):(\d+):(\d+)\]',r[3])]
                if 'remembering ' in r[3] and tags:
                    plain=r[4].replace('|','')
                    segments=[(feeling or 'ничего',tags[-3]),('при воспоминании',tags[-2]),(plain[-1],tags[-1])]
                    for j,(word,color) in enumerate(segments):
                        pos=plain.find(word) if j<2 else len(plain)-1
                        ok(pos>=0 and colors[pos]==color,'wrong color',name,word,color,colors.hex())
                    stats['remembering']+=1
                elif kind=='memories' and tags:
                    ok(set(colors)=={tags[0]},'date color',name)
                    stats['dates']+=1
                stats['colors']+=1
            stats[kind]+=1
          joined=' '.join(expected)
          ok((expected or kind=='memories') and joined==visible,'screen',name,joined,visible)
          ok(not re.search('[a-zA-Z]{2}|[{}]',visible),'Latin or token',name,visible)
    ok(len(seen)==7 and sexes=={'0','1'},'residents',seen,sexes)
    stats['residents']=len(seen)
    stats['different']=len(phrases)
    return t.result('thoughts')

if __name__=='__main__':
    offline()
    if sys.argv[1:]:
        sys.exit(not all([check(k) for k in sys.argv[1:]]))
