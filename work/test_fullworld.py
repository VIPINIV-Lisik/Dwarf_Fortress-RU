"""Paired Legends captures of entire worlds including every filtered index."""
from test_book import Evidence, navigation
from leg_corpus import *

INDEX={
    'tryWorldBook1':((0,911,87,2,9,58,75,111,30,1),20456,33345,13618,403),
    'tryWorldBook3':((0,2397,165,2,42,60,76,251,91,1),72856,120750,53473,1123),
    'tryWorldBook4':((0,2942,148,12,60,95,75,209,83,1),91794,151629,70361,1320),
}

def inspect(trial,reference):
    counts,paras,links,numbers,marks=INDEX[reference]
    raw,ru=Evidence(reference),Evidence(trial)
    source=navigation(raw,counts)
    target=navigation(ru,counts)
    assert raw.result('world_reference') and source.keys()==target.keys()
    seen=set()
    ok=ru.expect
    def visit(key,after,before):
        seen.add(key)
        ok(before and after.title==target.get(key) and before.title==source.get(key),
           'page title mismatch',key,after.title)
        if not before:return
        for i,(a,b) in enumerate(zip(after.paras,before.paras)):
            r,e=a.text,b.text
            ok(r and not re.search(r'\s[.](?: |$)|« | »',r),'spacing',key,i,r)
            for x,y in ['()','[]','«»']:
                ok(r.count(x)==r.count(y),'punctuation',key,i,r)
            d=re.findall(r'\d+',e)
            ok(not collections.Counter(d)-collections.Counter(re.findall(r'\d+',r)),'numbers',key,i,e,r)
            sex=re.findall('[♂♀]',e)
            ok(re.findall('[♂♀]',r)==sex,'sex',key,i,e,r)
            ru.stats['numbers']+=len(d)
            ru.stats['sex']+=len(sex)
    verify(trial,reference,visit)
    summary=json.loads((REP/trial/'summary.json').read_text('utf8'))
    ru.stats.update({k:summary[k] for k in ('pages','paragraphs','links')})
    for k in ('linkdiffs','tagleaks','mismatchlen','headlatin','overflow','latin','unique_miss','missing_reference'):
        ok(summary.get(k,0)==0,k,summary.get(k))
    ok(seen==set(source),'missing or extra pages',len(seen),len(source))
    for k,v in [('pages',sum(counts)),('paragraphs',paras),('links',links),('numbers',numbers),('sex',marks)]:
        if v is not None:ok(ru.stats[k]==v,'coverage',k,v,ru.stats[k])
    return ru.result('world')

if __name__=='__main__':
    assert len(sys.argv)>1 and len(sys.argv)%2
    assert all([inspect(k,ref) for k,ref in zip(sys.argv[1::2],sys.argv[2::2])])
