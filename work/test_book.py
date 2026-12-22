"""One complete Legends world. Compare navigation, text, links and numbers."""
from evidence import Evidence
from leg_corpus import *

COUNTS=(0,346,18,1,2,20,12,21,4,2)
MODES={6:12,7:6}
def navigation(t,counts=COUNTS,partial=False):
    listing={}
    for s in t.raw('pages').split('\n'):
        if not s:continue
        k,kind,ordinal,mode,index,words,title=s.split('\t',6)
        position=int(k[3])
        t.expect(kind==mode==str(MODES.get(position,position)) and
                 ordinal==index==k[5:] and k not in listing and int(words)>0,
                 'wrong tab or position',k,mode,index,words)
        listing[k]=title
    target={f'lex{i}p{j}' for i,n in enumerate(counts) for j in range(n)}
    t.expect((set(listing)<=target if partial else set(listing)==target),'incomplete index',len(listing),len(target))
    t.stats['positions']=len(listing)
    return listing

def compare(trial,reference,counts=COUNTS):
    src,t=Evidence(reference),Evidence(trial)
    expected=navigation(src,counts)
    titles=navigation(t,counts)
    assert src.result('book_reference') and titles.keys()==expected.keys()
    verify(trial,reference)
    summary=json.loads((REP/trial/'summary.json').read_text('utf8'))
    t.stats.update({k:summary[k] for k in ('pages','paragraphs','links')})
    for k in ('linkdiffs','tagleaks','mismatchlen','headlatin','overflow','latin','unique_miss','missing_reference'):
        t.expect(summary.get(k,0)==0,k,summary.get(k))
    for k,a in files(trial):
        b=Page(src.path/a.file.name)
        t.expect(a.title==titles[k] and b.title==expected[k] and len(a.paras)==len(b.paras),
                 'unexpected page',k,a.title,b.title)
        for i,(after,before) in enumerate(zip(a.paras,b.paras)):
            r,e=after.text,before.text
            ok=t.expect
            tag=f'{k}.{i}'
            ok(r and not re.search(r'[a-zA-Z]|\s[.](?: |$)|« | »',r),'text',tag,r)
            for x,y in ['()','[]','«»']:
                ok(r.count(x)==r.count(y),'punctuation',tag,r)
            digits=collections.Counter(re.findall(r'\d+',e))
            ok(not digits-collections.Counter(re.findall(r'\d+',r)),'numbers',tag,e,r)
            ok(re.findall('[♂♀]',r)==re.findall('[♂♀]',e),'sex',tag,e,r)
            t.stats['source numbers']+=sum(digits.values())
            t.stats['sex marks']+=len(re.findall('[♂♀]',e))
            if matched:=re.search(r' was (?:a|an) (.+?) born in (\d+)\. (He|She) was (.+?)\.',e):
                kind,year,sex,parentage=matched.groups()
                owner,pronoun=('Его','Он') if sex=='He' else ('Её','Она')
                ok(f' — {kind}. Год рождения — {year}. {owner} родители' in r,'birth year',tag,e,r)
                t.stats['years of birth']+=1
                if parentage=='of unknown parentage':
                    ok(f'{owner} родители неизвестны.' in r,'unknown',tag,r)
                    t.stats['unknown parents']+=1
                else:
                    found=re.fullmatch(r'the (.*?) of (.+?) and (.+)',parentage)
                    if found:
                        rank,one,two=found.groups()
                        ok(f'{owner} родители — {one} и {two}. {pronoun} их {rank}.' in r,'family',tag,e,r)
                        t.stats['parent pairs']+=1
                    else:ok(False,'unexpected relationship',tag,parentage)
            for raw,part,metric in [
                ('became lovers','влюбляются друг в друга','romances'),
                ('broke up','расстаются','breakups'),
                ('became childhood friends','ещё детьми становятся друзьями','childhood'),
                ('cemented a bond of friendship','скрепляют дружбу','battle friends'),
                ('shared love of athletics','общей любви к спорту','shared interests'),
                ('became infatuated with','влюбляется в','infatuation'),
                ('master of beasts','повелитель зверей','master of beasts'),
                ('(master,','(владыка,','standalone master'),
                ('(chief keeper of the seal,','(главный хранитель печати,','keepers'),
                ('and others were added to','и других погибших','short lists'),
                ('fooled','вводит в заблуждение','identities'),
                (' was shot and killed by ','гибнет от выстрела','passive shot'),
                (' was murdered by ','гибнет от руки убийцы','passive murder'),
                (' after a dream.','вдохновляет сон.','dreams'),
                (' after a nightmare.','вдохновляет кошмар.','nightmares'),
                ('was most often depicted as','Этот образ связывали','depictions'),
                ('recruited монахs','привлекает монахов','recruits')]:
                if raw not in e:continue
                ok(part in r,metric,tag,r)
                t.stats[metric]+=1
            if 'сражается в ' in e:
                battle=re.search(r'сражается в (.+?)( in | в защиту |, нападение на )',e)
                ok(battle and 'в сражении «'+battle[1]+'»'+{' in ':' в ',' в защиту ':', защищая ',', нападение на ':', нападая на '}[battle[2]] in r,'campaign',tag,r)
                t.stats['battles']+=1
            if race:=re.search(r'There were (\d+) competitors including (.+?)\.',e):
                ok('Число участников — '+race[1]+'. Среди них — '+race[2]+'.' in r,'participants',tag,e,r)
                t.stats['competitions']+=1
    return t

def run(tag):
    t=compare(tag,'tryBook5')
    checks={'positions':426,'paragraphs':9563,'links':17342,'source numbers':7023,'sex marks':100,
            'years of birth':147,'parent pairs':135,'unknown parents':12,'battles':169,
            'romances':132,'breakups':34,'competitions':86,'childhood':128,'battle friends':14,
            'infatuation':2,'shared interests':8,'identities':12,'passive shot':7,'passive murder':4,
            'master of beasts':23,'standalone master':2,'keepers':3,'depictions':16,
            'short lists':19,'dreams':4,'nightmares':2,'recruits':3}
    for key,n in checks.items():
        t.expect(t.stats[key]==n,'coverage',key,n,t.stats[key])
    return t.result('book')

if __name__=='__main__':
    assert len(sys.argv)>1
    assert all([run(tag) for tag in sys.argv[1:]])
