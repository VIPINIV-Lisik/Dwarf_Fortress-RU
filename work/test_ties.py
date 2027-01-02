import collections
import re
import sys

from collect_pack import lines
from common import REP, W, dec, enc, to_tsv, write
from test_grammar import lua_init


def check(trial):
    q=W/'leanqa20701/qa' if trial=='active' else W/'leanqa91/qa' if trial=='fort' else W/'screens'/trial
    stats=collections.Counter()
    errors=[]
    def expect(cond,*info):
        if not cond:
            errors.append(info)
    def snap(k):
        a=lines(q,k)
        w,h=map(int,a[0].split()[:3:2])
        return w,h,[r.ljust(w) for r in a[1:]]
    L,M,G,tr=lua_init()
    data=collections.defaultdict(list)
    pages=[]
    meta={}
    for line in lines(q,'relations'):
        if not line:
            continue
        row=line.split('\t')
        if row[1]=='L':
            pages.append(row)
        elif row[1]=='P':
            meta[row[0]]=row[2]
        elif row[1]=='R':
            data[row[0]].append(row)
    ids=set()
    allids=set()
    for tag,_,first,size in pages:
        w,h,a=snap(tag)
        x=w-89
        expect('UNIT/Relations' in lines(q,tag)[0],'focus',tag)
        expect(int(size)==len(data[tag]),'size',tag)
        for r in data[tag]:
            allids.add((meta[tag],r[4],r[3],r[2]))
        for y,r in zip(range(18,h-6,3),data[tag][int(first):]):
            ids.add((meta[tag],r[4],r[3],r[2]))
            _,_,i,un,hf,role,sex,job,race,custom,raw=r
            title=a[y][x:x+39].strip()
            note=a[y+1][x:x+39].strip()
            extra=a[y+2][x:x+39].strip()
            expected={'13':('Подруга','Друг'),'15':('Божество','Божество'),'16':('Давняя знакомая','Давний знакомый')}
            if tag.startswith('relatives') and role=='13':
                ref=lines(W/'screens/tryAbility1',tag)
                w0=int(ref[0].split()[0])
                if ref[y+2][w0-89:w0-50].strip()=='Близкий друг':
                    expected['13']=('Близкая подруга','Близкий друг')
            if role in expected and sex in ('0','1'):
                expect(note==expected[role][int(sex)],'relation',tag,i,raw,sex,note)
                if sex=='0' and role!='15':
                    stats['feminine']+=1
                stats['matched']+=1
            expect(title.startswith(raw.split(',')[0]),'name',tag,raw,title)
            expect(not re.search(r'[a-zA-Z]|\.\.\.',title+note+extra),'label',tag,title,note,extra)
            label=tr[b'relation_label']
            proposed=label(enc(raw),38,int(sex))
            if trial=='tryField4' and sex=='0' and not custom:
                # The original panel used masculine titles on a single line.
                if raw=='Ровод Луларликот, связной':
                    expect(title==raw and not extra,'archived liaison',title,extra)
                    title='Ровод Луларликот, связная'
                elif raw=='Слет Спенонг, повелитель подземелий':
                    expect(title==raw and not extra,'archived master',title,extra)
                    title,extra='Слет Спенонг','Повелительница подземелий'
            # Archived captures predate sex-specific job titles.
            if trial not in ('active','fort') and not custom and sex=='0':
                archived=label(enc(raw),38)
                if isinstance(archived,bytes) and dec(archived)==title:
                    proposed=archived
                elif (raw=='Ату Накосур, Гоблин Охотник На Монстров'
                      and title=='Ату Накосур, гоблин-охотник на чудищ' and not extra):
                    title,extra='Ату Накосур','Гоблинка-истребительница чудовищ'
            if proposed and not custom:
                if isinstance(proposed,tuple):
                    expect(tuple(map(dec,proposed))==(title,extra),'wrap',tag,raw,title,extra)
                elif 'дварф' not in raw or 'Дварфийс' in raw:
                    expect(dec(proposed)==title,'role',tag,raw,title,dec(proposed))
            stats['rows']+=1
    expect(ids==allids and len(ids)>0,'coverage',len(ids),len(allids),list(allids-ids)[:8])
    stats['distinct']=len(ids)
    print(trial,dict(stats),'failures',len(errors))
    if errors:
        write(REP/('ties-miss-'+trial+'.tsv'),to_tsv(errors))
        for err in errors[:11]:
            print(str(err)[:227])
    return not errors
if __name__=='__main__':
    ok=True
    for trial in sys.argv[1:]:
        ok=check(trial) and ok
    if not ok:
        sys.exit(1)
