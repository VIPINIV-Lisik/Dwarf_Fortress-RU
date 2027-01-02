"""Compare every written artefact against its original title and live links."""

import collections
import json
import re
import sys

from common import REP, W, dec, enc
from evidence import Evidence
from leg_corpus import verify
from test_book import navigation
from test_grammar import lua_init
from test_subjects import populate, records

# Each pair was obtained by opening the same immutable 250-year save.
CASES={
    1:(52,'classicBooks1',1993),
    2:(53,'classicRef2',1298),
    3:(54,'classicRef3',1085),
    4:(55,'classicRef4',144),
    5:(56,'classicRef5',3051),
    6:(57,'classicRef6',2483),
}
SHORT=re.compile(r'(?<![A-Za-z])(?:is an?|the)(?![A-Za-z])',re.I)

# The 1.1.0 screen captures contain the previous wording. Check both texts
# against the same saved work, including books whose cover was already Russian.
def revised_titles():
    pairs={}
    def add(key,prior,current):
        assert prior!=current
        original,last=pairs.get(key,(prior,prior))
        assert last==prior, (key,last,prior)
        pairs[key]=original,current
    # Five titles were revised in both releases. Keep the original capture
    # and check that each later revision starts with the previous wording.
    for version,count in [('120',141),('121',78)]:
        rows=(W/f'testplans/saved-books-{version}.tsv').read_text('utf8').splitlines()
        assert len(rows)==len({r.split('\t')[0] for r in rows})==count
        for row in rows:
            add(*row.split('\t'))
    add('Заблуждения. the Trenches','Заблуждения. Траншеи','Заблуждения о траншеях')
    add('Заблуждения. Foraging Behavior','Заблуждения. Пищевое поведение','Заблуждения о пищевом поведении')
    add('Заблуждения. the City','Заблуждения. Город','Заблуждения о городе')
    return pairs


OLD_TITLES=revised_titles()
assert len(OLD_TITLES)==217
CHANGED_COPIES=(95,49,48,5,23,19)


def inspect(which,trial):
    case,reference,n=CASES[which]
    raw,ru=Evidence(reference),Evidence(trial)
    source=navigation(raw,(0,0,0,0,n))
    target=navigation(ru,(0,0,0,0,n))
    assert raw.result('original_books') and set(target)==set(source)
    rows={r[1]:r for r in raw.table('artRows') if r[0]=='4'}
    assert len(rows)==n and len({row[2] for row in rows.values()})==n
    data=records(case)
    names={r[1]:r[3] for r in data if r[0]=='artifact'}
    works={r[1]:r[2] for r in data if r[0]=='book'}
    copies=collections.defaultdict(list)
    for r in data:
        if r[0]=='copy':
            copies[r[1]].append((r[2],r[3]))
    L,_,g,h=lua_init()
    populate(L,g,case)
    seen=set()
    ok=ru.expect

    def visit(key,after,before):
        seen.add(key)
        ok(before and after.title==target.get(key) and before.title==source.get(key),
           'wrong index title',key,after.title,source.get(key))
        if not before:
            return
        for i,(p,q) in enumerate(zip(after.paras,before.paras)):
            r,e=p.text,q.text
            if SHORT.search(e):
                ru.stats['source with short words']+=1
            ok(r and not SHORT.search(r),'short English words',key,i,r)
            ok(not re.search(r'\s[.](?: |$)|« | »',r),'spacing',key,i,r)
            for x,y in ['()','[]','«»']:
                ok(r.count(x)==r.count(y),'punctuation',key,i,r)
            numbers=collections.Counter(re.findall(r'\d+',e))
            ok(not numbers-collections.Counter(re.findall(r'\d+',r)),'lost number',key,i,e,r)
            ok(re.findall('[♂♀]',r)==re.findall('[♂♀]',e),'sex',key,i,e,r)
            ru.stats['numbers']+=sum(numbers.values())
        row=rows[key[5:]]
        ru.stats[row[4]]+=1
        if row[4]=='SLAB':
            return  # Its inscription and its name need not coincide.
        ok(len(after.paras)>2,'incomplete book',key)
        if len(after.paras)<3:
            return
        # A scroll may have had a garbled phonetic label stored by the
        # original world. Use its actual written work by ID, never the label.
        pair,=copies[row[2]]
        content,cover=pair
        title=works[content]
        ok(not cover or cover==title,'different title on cover',key,cover,title)
        if names.get(row[2],'')!=title:
            ru.stats['distinct artifact labels']+=1
        body=after.paras[2].text
        lead=after.paras[0].text
        if not title:
            ru.stats['untitled']+=1
            ok(after.title.startswith('Без названия, ') and 'без названия' in body,
               'missing original name',key,row[2],after.title,body)
            return
        expected=dec(g[b'booktitle'](enc(title))).replace('«','"').replace('»','"')
        full='«'+expected+'»'
        ok(not re.search('[a-zA-Z]',expected),'untranslated source title',key,title,expected)
        if trial==f'playLibrary110Q{which}' and title in OLD_TITLES:
            previous,current=OLD_TITLES[title]
            ok(expected==current,'current title differs',key,title,current,expected)
            full='«'+previous+'»'
            ru.stats['revised titles']+=1
        ok(after.title.startswith(full+', '),'header differs',key,title,full,after.title)
        ok(full in lead,'opening differs',key,title,full,lead)
        ok(full in body,'work differs',key,title,full,body)
        ru.stats['titled']+=1

    verify(trial,reference,visit)
    report=json.loads((REP/trial/'summary.json').read_text('utf8'))
    ru.stats.update({k:report[k] for k in ('pages','paragraphs','links')})
    for k in ('linkdiffs','tagleaks','mismatchlen','headlatin','overflow','latin','unique_miss','missing_reference'):
        ok(report.get(k,0)==0,k,report.get(k))
    ok(seen==set(source),'missing or extra pages',len(seen),len(source))
    if trial==f'playLibrary110Q{which}':
        ok(ru.stats['revised titles']==CHANGED_COPIES[which-1],'changed title count',trial)
    return ru.result('saved_books')


if __name__=='__main__':
    assert len(sys.argv)>1
    assert all([inspect(int(i),trial) for i,trial in (arg.split(':') for arg in sys.argv[1:])])
