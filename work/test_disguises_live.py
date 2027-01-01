"""Verify every alias in a Legends capture against event IDs and the old displayed first names."""
from history_rows import open_rows, page_file
from collections import Counter, defaultdict
import itertools
import re
import sys
from common import W, REP, read, savejson, to_tsv, write
from leg_corpus import Page
from test_chronicle_live import dates

# Pages in a classic English save cover people only. The other routes
# include settlements and organisations and can repeat a single event.
WORLDS={
    '3':('playBook103D3',233,94,53),
    '6':('playBook103D6',374,150,78),
    '8':('playBook103D8',17,7,4),
    '9':('playBook103D9',21,9,6),
    'classic':('classicPeople4',9456,5629,1808),
    'gold':('menuGold4',22873,8339,2147),
}
SPOKEN=re.compile(r'(?:as |believing (?:he|she|it) was )"the ([^"]+?) of [^"]+"')
GIVEN=re.compile(r'^(?:[^ ]+ the )?(?:истребитель чудовищ|охотник на монстров|охотник на чудовищ|бард|поэт|учёный|монах|паломник|'
                 r'наёмники|танцор|пророк|Разносчик|преступник|похититель|торговец) (\S+) ')
DISPLAY=re.compile(r'по имени ([А-ЯЁ][а-яё-]+ [А-ЯЁ][а-яё-]+)\b')
OBLIQUE=re.compile(r'\((?:женщин(?:е|ой)-волк[уо]|[^()]*-(?:некромант|вампир)[уао]|'
                   r'(?:(?:дварф|человек|эльф|гоблин|спутник|супруг)(?:ом|у)|мумией|супругой|жене|женой|мужем|дланью|ошибкой|воином)\b|'
                   r'[^()]+ (?:вурдалаком|мясником|охотником)\b)')


def survey(folder):
    """The test probe writes plain values before the first Legends page opens."""
    records=defaultdict(dict)
    events=defaultdict(list)
    for line in read(folder/'aliases.txt').split('\n'):
        fields=line.split('\t')
        if fields[0] in ('id','actor','site','group'):
            records[fields[0]][fields[1]]=fields
        if fields[0]!='event':
            continue
        _,kind,eid,values=fields
        e=dict(v.split('=',1) for v in values.split(';'))
        if kind=='ASSUME_IDENTITY':
            u,v,s=e['trickster'],e['target'],'-1'
            a,b=e['identity'],'-1'
            op='assume'
        elif kind=='HFS_FORMED_REPUTATION_RELATIONSHIP':
            if e['rep1']!='27' or e['rep2'] not in ('5','27'):
                continue
            u,v,s=e['histfig1'],e['histfig2'],e['site']
            a,b=e['identity1'],e['identity2']
            op='mutual' if e['rep2']=='27' else 'friend'
        elif kind in ('HFS_FORMED_INTRIGUE_RELATIONSHIP','FAILED_INTRIGUE_CORRUPTION'):
            u,v,s=e['corruptor_hf'],e['target_hf'],e['site']
            a,b=e['corruptor_identity'],e['target_identity']
            op='plot'
        else:
            continue
        aliases=tuple((person,i) for person,i in [(u,a),(v,b)] if i!='-1')
        if not aliases or v=='-1':
            continue
        stamp,date=dates(e['year'],e['seconds'])
        events[op,stamp,u,v,s].append((eid,aliases,date,kind))
    return records,events


def links(para):
    return [k for k,_ in itertools.groupby(para.bag,lambda w:tuple(w[5:8])) if k[0]!='-1']


def check(world,trial,partial=False):
    reference,count,total,unique=WORLDS[world]
    base=W/'screens'
    folder=base/trial
    assert read(folder/'status.txt').strip().endswith('test finished')
    records,events=survey(folder)
    stats=Counter()
    observed=set()
    by_id=defaultdict(set)
    problems=[]
    page=None
    with open_rows(REP/reference) as f:
        for line in f:
            pg,pos,old,en,_=line.rstrip('\n').split('\t',4)
            names=SPOKEN.findall(en)
            if not names:
                continue
            if partial and not page_file(folder/(pg+'.txt')).is_file():
                continue
            if pg!=page:
                prev,after=Page(base/reference/(pg+'.txt')),Page(folder/(pg+'.txt'))
                assert len(prev.paras)==len(after.paras) and prev.slots==after.slots
                page=pg
            before,now=prev.paras[int(pos)],after.paras[int(pos)]
            assert old==before.text
            refs=links(before)
            assert refs==links(now),(trial,pg,pos,'Russian links')
            op='assume' if 'believing' in en else 'mutual' if 'each used' in en else 'friend' if 'false friendship' in en else 'plot'
            stamp=re.match(r'^.+? \d+ (?:года|году)\b',old)[0]
            u,v=refs[0][2],refs[1][2]
            site=refs[2][2] if op!='assume' else '-1'
            given=[GIVEN.match(text)[1] for text in names]
            choices=events[op,stamp,u,v,site]
            if len(choices)>1:
                choices=[row for row in choices if [records['id'][n][9].split()[0].capitalize() for _,n in row[1]]==given]
            assert len(choices)==1,(trial,pg,pos,op,stamp,u,v,site,given)
            eid,aliases,date,kind=choices[0]
            observed.add(eid)
            stats[op]+=1
            text=now.text
            def expect(test,what):
                if not test:
                    problems.append((pg,pos,eid,what,old,text))
            expect(text.startswith(date+' ') and text.endswith('.'),'date and stop')
            expect(re.findall(r'\d+',text)==re.findall(r'\d+',en),'numbers')
            expect(not re.search(r'[a-zA-Z]|Вымышленная личность|под личиной|[ (]наёмники | [.,]',text),'mixed text')
            expect(all(text.count(a)==text.count(b) for a,b in ['()','«»']),'brackets')
            expect(not OBLIQUE.search(text),'role case')
            expect(not re.search(r'\((?:человек|дварф|эльф|гоблин) [а-яё]+ (?:создание|мясник|труп|охотник)\)',text),'role delimiter')
            # The first name is independently available in the original UI,
            # even if an old save stores it in a different encoding.
            displayed=DISPLAY.findall(text)
            expect(len(displayed)==len(given)==len(aliases),'number of aliases')
            for (owner,ident),first,actual in zip(aliases,given,displayed):
                raw=records['id'][ident]
                assert raw[2:4]==[ident,owner] and raw[12:15]==['','-1','3']
                surname=raw[9].split()[1].capitalize()
                expect(actual==first+' '+surname,'alias '+ident)
                by_id[ident].add(actual)
                stats['names']+=1
            female=records['actor'][u][2]=='0'
            if op=='assume':
                expect(('обманула' if female else 'обманул')+' представителей ' in text,'assumed name')
                home=records['id'][aliases[0][1]][8]
                if home!=v:
                    stats['different home']+=1
                    expect(' из религиозной общины «' in text and records['group'][home][2]=='5','faith')
            else:
                town=records['site'][site][3]
                if not re.search('[a-zA-Z]',town):
                    expect(town.title() in text,'place')
                if op=='mutual':
                    expect('притворились друзьями, чтобы выведать друг у друга тайны' in text,'reciprocal')
                if op=='friend':
                    expect(('втёрлась' if female else 'втёрся')+' в доверие к' in text,'confidant')
                    expect('друг у друга' not in text,'one-sided')
                if op=='plot':
                    failed=kind=='FAILED_INTRIGUE_CORRUPTION'
                    verb=('попыталась вовлечь' if female else 'попытался вовлечь') if failed else ('вовлекла' if female else 'вовлёк')
                    expect(verb+' в заговор' in text,'outcome')
                    for phrase in ('План сработал.', 'План провалился.', 'несмотря на', 'из уважения', 'из страха',
                                   'присвоенные деньги', 'в ход лесть', 'к угрозам', 'взятку'):
                        expect(old.count(phrase)==text.count(phrase),'motive or response '+phrase)
                    if 'возлюбленного' in old and records['actor'][v][2]=='0':
                        expect('свою возлюбленную' in text,'partner')
    stats.update({'events':len(observed),'identities':len(by_id)})
    mentions=sum(stats[k] for k in ('assume','mutual','friend','plot'))
    assert mentions
    if not partial:
        assert (mentions,len(observed))==(count,total)
        if not problems:
            assert len(by_id)==unique,(trial,len(by_id),unique)
    assert all(len(values)==1 for values in by_id.values()),[i for i,v in by_id.items() if len(v)>1][:10]
    write(REP/f'disguises-{trial}.tsv',to_tsv(problems))
    savejson(REP/f'disguises-{trial}.json',{'coverage':stats,'failures':len(problems)})
    print(trial,mentions,dict(stats),'failures',len(problems),flush=True)
    for r in problems[:2]:
        print(r[:4],r[5][:200])
    return not problems


if __name__=='__main__':
    args=sys.argv[1:]
    partial=args[:1]==['--partial']
    if partial:
        args=args[1:]
    assert args and all([check(*v.split(':'),partial) for v in args])
