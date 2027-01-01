import functools
import re

from beast_forms import match, names
from common import BASE, REP, rows, to_tsv

manual={x.split()[0]:x.split() for x in """
большая большой большой большую большой большой большие больших большим больших большими больших
курица курицы курице курицу курицей курице куры кур курам кур курами курах
глаз глаза глазу глаза глазом глазе глаза глаз глазам глаз глазами глазах
альпака альпаки альпаке альпаку альпакой альпаке альпаки альпак альпакам альпак альпаками альпаках
хватала хваталы хватале хваталу хваталой хватале хваталы хватал хваталам хватал хваталами хваталах
луноулитка луноулитки луноулитке луноулитку луноулиткой луноулитке луноулитки луноулиток луноулиткам луноулиток луноулитками луноулитках
стрекозка стрекозки стрекозке стрекозку стрекозкой стрекозке стрекозки стрекозок стрекозкам стрекозок стрекозками стрекозках
треска трески треске треску треской треске трески тресок трескам тресок тресками тресках
муравьечеловек муравьечеловека муравьечеловеку муравьечеловека муравьечеловеком муравьечеловеке муравьелюди муравьелюдей муравьелюдям муравьелюдей муравьелюдьми муравьелюдях
потроха потрохов потрохам потрохов потрохами потрохах потроха потрохов потрохам потрохов потрохами потрохах
парящие парящих парящим парящих парящими парящих парящие парящих парящим парящих парящими парящих
монарх монарха монарху монарха монархом монархе монарх монарха монарху монарха монархом монархе
парацератерий парацератерия парацератерию парацератерия парацератерием парацератерии парацератерии парацератериев парацератериям парацератериев парацератериями парацератериях
шлемозмей шлемозмея шлемозмею шлемозмея шлемозмеем шлемозмее шлемозмеи шлемозмеев шлемозмеям шлемозмеев шлемозмеями шлемозмеях
дунклеостей дунклеостея дунклеостею дунклеостея дунклеостеем дунклеостее дунклеостеи дунклеостеев дунклеостеям дунклеостеев дунклеостеями дунклеостеях
повозка повозки повозке повозку повозкой повозке повозки повозок повозкам повозки повозками повозках
""".strip().splitlines()}
@functools.lru_cache(None)
def forms(a,b):
    if a in manual and manual[a][6]==b:
        return manual[a]
    if a==b:
        return [a]*12
    if a.endswith('пёс'):
        base=a[:-3]+'пс'
        return [a,base+'а',base+'у',base+'а',base+'ом',base+'е',b,base+'ов',base+'ам',base+'ов',base+'ами',base+'ах']
    if (t:=match(a,b)):
        return t
    if a.endswith(('ый','ий','ая')) and b.endswith(('ые','ие')):
        stem=a[:-2]
        pl=b[:-2]
        soft=b.endswith('ие')
        if a.endswith('ая'):
            s=[a]+[stem+'ой']*2+[stem+'ую']+[stem+'ой']*2
        else:
            h='е' if stem[-1] in 'чшщж' else 'о'
            s=[a,stem+h+'го',stem+h+'му',stem+h+'го',stem+('им' if soft else 'ым'),stem+h+'м']
        p=pl+('и' if soft else 'ы')
        return s+[b,p+'х',p+'м',p+'х',p+'ми',p+'х']
    if a.endswith('ия'):
        h=a[:-1]
        return [a,b,b,h+'ю',h+'ей',b,b,h+'й',h+'ям',h+'й',h+'ями',h+'ях']
    if a.endswith('а'):
        h=a[:-1]
        return [a,b,h+'е',h+'у',h+('ей' if h.endswith('ц') else 'ой'),h+'е',b,h,h+'ам',h,h+'ами',h+'ах']
    if a.endswith('ь'):
        h=a[:-1]
        return [a,h+'я',h+'ю',h+'я',h+('ём' if a in ['луфарь','жуконетопырь','кротомарь'] else 'ем'),h+'е',b,h+'ей',h+'ям',h+'ей',h+'ями',h+'ях']
    assert a[-1] not in 'ьаяеуюийыоёэ',(a,b)
    gen=a+('ей' if a[-1] in 'шжчщ' else 'ов')
    return [a,a+'а',a+'у',a+'а',a+('ем' if a=='сасквоч' else 'ом'),a+'е',b,gen,a+'ам',gen,a+'ами',a+'ах']
def combine(aa,bb):
    def seg(q):
        return re.split('([- ])',q)
    whole=['']*12
    assert len(seg(aa))==len(seg(bb))
    for a,b in zip(seg(aa),seg(bb)):
        q=forms(a,b)
        assert len(q)==12 and q[0]==a and q[6]==b,(a,b,q)
        whole=[x+y for x,y in zip(whole,q)]
    return [whole[:6],whole[6:]]
def run():
    cur={r[1]:r[1:] for r in rows('phrases',BASE) if r[0]=='C'}
    new={}
    species=names(BASE)
    pairs=list(species.values())
    for k,(a,b) in species.items():
        if 'RAVEN' in k:
            pairs.append((a.replace('ворон','чёрный ворон'),b.replace('вороны','чёрные вороны')))
        if 'MONARCH' in k:
            pairs.append((a.replace('данаида монарх','данаида-монарх'),b.replace('данаиды монарх','данаиды-монархи')))
    for a,b in pairs:
        for record in combine(a,b):
            k=record[0]
            if new.get(k,record)!=record:
                assert k.endswith('вороны'),k
                continue
            new[k]=record
    for a,b in pairs:
        if not a.startswith('человек-'):
            continue
        for suffix,forms1 in [('женщина',('женщина','женщины','женщине','женщину','женщиной','женщине')),('мужчина',('мужчина','мужчины','мужчине','мужчину','мужчиной','мужчине'))]:
            for n,row,head in [(a,new[a],forms1),(b,new[b],('женщины','женщин','женщинам','женщин','женщинами','женщинах') if suffix=='женщина' else ('мужчины','мужчин','мужчинам','мужчин','мужчинами','мужчинах'))]:
                key=head[0]+'-'+n.split('-',1)[1]
                if key in cur or suffix=='женщина':
                    new[key]=[x+'-'+y.split('-',1)[1] for x,y in zip(head,row)]
    new['чернопёрая рифовая акула'],new['чернопёрые рифовые акулы']=combine('чернопёрая рифовая акула','чернопёрые рифовые акулы')
    assert all(r[0]==k and len(r)==6 for k,r in new.items())
    print('forms',len(new),'updated',sum(k in cur and cur[k]!=r for k,r in new.items()),'new',len(set(new)-set(cur)))
    (REP/'animal-cases.tsv').write_text(to_tsv(sorted(new.values())),encoding='utf8')
    (REP/'animals-diff.txt').write_text('\n'.join(k+' '+' '.join(str(i)+'='+u+'>'+v for i,(u,v) in enumerate(zip(cur[k],r)) if u!=v) for k,r in sorted(new.items()) if k in cur and cur[k]!=r),encoding='utf8')
    print('groups',len(pairs))
if __name__=='__main__':
    run()
