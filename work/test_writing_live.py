"""Cross-check authors, works, places, dedications and dreams in both Legends views."""

import re
import sys
from collections import Counter

from common import REP, W, dec, enc, read, savejson
from leg_corpus import Page
from staging.generator.survey import TRIALS, load
from test_chronicle_live import PREVIOUS, dates, links
from test_grammar import lua_init
from test_site_forms import places


def check(trial,n,sequence,old,canonical):
    props,objects,events,get=load(n)
    records={e['id']:e for e in events if e['kind']=='WRITTEN_CONTENT_COMPOSED'}
    index={(t[1],t[3]):t[2] for t in get('properties') if t[0]=='ui' and t[1] in ('hf','site')}
    labels=places(old,{k:v for (kind,k),v in index.items() if kind=='site'})
    here=W/'screens'
    folder=here/trial
    assert read(folder/'status.txt').strip().endswith('test finished')
    seen=set()
    pages={}
    bad=[]
    stats=Counter()
    def visit(typ,key):
        page=index[typ,key]
        filename=('lex1p' if typ=='hf' else 'lex2p')+page+'.txt'
        if filename not in pages:
            src=here/old/filename
            dest=folder/filename
            a,b=Page(src),Page(dest)
            assert len(a.paras)==len(b.paras) and links(src)==links(dest),(trial,filename)
            pages[filename]=(a,b)
        return pages[filename]
    def name(kind,key):return objects[kind][key][-2].title()
    def figure(identifier,at_site):
        label=name('hf',identifier)
        if at_site:
            race=objects['race'][objects['hf'][identifier][1]][1]
            label+=' ('+race+')'
        return label
    def where(place):
        return labels[place][1]+' '+name('site',place)
    def article(eid,u,v,content,why,mood,praise,subject):
        evt=records[eid]
        assert [u,v,content,why,mood]==[evt[x] for x in ('histfig','site','content','reason.type','circumstance.type')]
        assert (why=='51')==(praise!='-1')
        assert subject==(praise if mood in ('181','209') else '-1')
        _,author,original=objects['text'][content]
        assert author==u
        title=canonical(original).replace('«','"').replace('»','"')
        assert not re.search('[a-zA-Z]',title)
        date=dates(evt['y'],evt['s'])[1]
        female=objects['hf'][u][0]=='0'
        expected=Counter([('0',u),('1',v)])
        if praise!='-1':
            expected['0',praise]+=1
        if subject!='-1':
            expected['0',subject]+=1
        for site in (False,True):
            typ,key=('site',v) if site else ('hf',u)
            a,b=visit(typ,key)
            first=date+' '+figure(u,site)+' '
            if mood=='181':
                first+='после молитвы божеству по имени '+name('hf',subject)+' '
            if mood=='209':
                first+='после сна о божестве по имени '+name('hf',subject)+' '
            first+=('написала ' if female else 'написал ')
            book='сочинение «'+title+'»' if title else 'сочинение без названия'
            if praise!='-1':
                text=first+where(v)+' '+book+'. В нём прославляется '+name('hf',praise)+'.'
            else:
                text=first+book+' '+where(v)+'.'
            if mood in ('210','211'):
                text+=(' Её ' if female else ' Его ')+'вдохновил '+('сон.' if mood=='210' else 'кошмар.')
            candidates=[i for i,p in enumerate(b.paras) if p.text==text and p.links==expected]
            if len(candidates)!=1:
                similar=[p.text for p in b.paras if 'сочинение' in p.text and p.links==expected and re.search(r' '+evt['y']+r'[- ]',p.text)]
                bad.append((eid,typ,key,text,similar[:2]))
                continue
            i=candidates[0]
            assert a.paras[i].links==expected and a.paras[i].text.startswith(dates(evt['y'],evt['s'])[0]+' ')
            assert (typ,key,i) not in seen
            seen.add((typ,key,i))
            stats[typ]+=1
        stats[{'181':'prayer','209':'dream about a figure','210':'dream','211':'nightmare','-1':'ordinary'}[mood]]+=1
        if praise!='-1':
            stats['praise']+=1
        if not title:
            stats['untitled']+=1
    raw=read(here/f'tryGenAccess{sequence}/booklinks.txt')
    reported=set()
    for line in raw.split('\n'):
        if not line.startswith('entry\t'):
            continue
        row=line.split('\t')[1:]
        assert row[0] not in reported
        reported.add(row[0])
        article(*row)
    assert reported==set(records)
    print(trial,dict(stats),'failures',len(bad))
    for error in bad[:3]:
        print(error)
    savejson(REP/f'writing-{trial}.json',{'counts':dict(stats),'issues':bad})
    return not bad and stats['hf']==stats['site']==len(records)


if __name__=='__main__':
    args=sys.argv[1:]
    assert 1<=len(args)<=4
    _,_,g,_=lua_init()
    def canonical(s):return dec(g[b'booktitle'](enc(s)))
    assert all([check(trial,TRIALS[i][0],18+i,PREVIOUS[i],canonical) for i,trial in enumerate(args)])
