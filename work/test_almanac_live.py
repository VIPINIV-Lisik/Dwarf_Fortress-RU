"""Follow all cached entries and their visible rows, including scrolled pages."""

import collections
import re
import sys

from common import W, dec, enc
from evidence import Evidence
from test_adventure_text import initial, run_panel

SECTIONS={'events':'adventure_log_event','entities':'entity_entry','people':'histfig_entry',
          'sites':'site_entry','subregions':'subregion_entry','bestiary':'bestiary_entry'}


def grid(test):
    seen=collections.defaultdict(dict)
    sizes=set()
    for prefix in SECTIONS:
        for path in sorted(test.path.glob(prefix+'[0-9]*.txt')):
            w,h,rows=test.snap(path.stem)
            sizes.add((w,h))
            test.expect('Личности' in rows[0],path.stem,'tab clipping')
            for pos in range(2,62,5):
                block=rows[pos:pos+5]
                label=re.search(r'(\d+)/(\d+)',block[0][49:62])
                if not label:
                    continue
                idx,total=map(int,label.groups())
                cells=[r[:54 if prefix=='bestiary' and n>0 else 50].strip() for n,r in enumerate(block)]
                seen[prefix][idx-1]=cells
                test.expect(not re.search('[a-zA-Z]',''.join(cells)),path.stem,idx,'mixed rows',cells)
    assert len(sizes)==1
    return seen,sizes.pop()


def entries(test):
    result=collections.defaultdict(dict)
    for category,i,name,title,body in test.table('whole'):
        result[category][int(i)]=(name,title,body.rstrip('|'))
    return result


def check(trial):
    test=Evidence(trial)
    visible,size=grid(test)
    raw=entries(test)
    reference=entries(Evidence('playAlmanacN2'))
    expected={'events':30,'entities':7,'people':len(raw['histfig_entry']),
              'sites':24,'subregions':23,'bestiary':150}
    test.expect(expected['people'] in (37,38),'character count',expected['people'])
    for section,group in SECTIONS.items():
        labels=raw[group]
        test.expect(set(visible[section])==set(labels)==set(range(expected[section])),
                    'missing pages',section,len(visible[section]),len(labels))
        for i,(name,title,body) in labels.items():
            test.expect(body and not re.search('[a-zA-Z]',name+title+body),'cached entry',section,i,body)
            test.expect(all(len(row)<=51 for row in body.split('|')),'width',section,i,body)
            test.stats[section]+=1
    for i,(name,title,body) in raw['adventure_log_event'].items():
        old=reference['adventure_log_event'][i]
        expected=old[0].replace('Похищение ','Похищение — ',1)
        current=name.replace('Место встречи — ', 'Место пребывания — ', 1)
        test.expect(current==expected.replace('Место встречи — ', 'Место пребывания — ', 1)
                    and body==old[2],'event',i,name)
        n=len(title.split('|')) if title else 1
        test.expect(' '.join(visible['events'][i][:n])==name,'displayed name',i,name)
    test.expect('В центре' in test.raw('events0'),'map centre')
    test.expect(raw['site_entry'][15][2]=='Крепость||Столица цивилизации «Праведное Золото».||Под властью сообщества «Заботливая Арена».','capital')
    test.expect('Столица цивилизации «Праведное Золото».' in visible['sites'][15],'capital tile')
    test.expect(raw['subregion_entry'][19][2]=='Горы','mountains')
    for _,_,person in raw['histfig_entry'].values():
        if 'Вы почитаете это божество' in person:
            test.expect(re.match('Божество в облике [а-яё-]+(?: [а-яё-]+)*[.]',person),'deity',person)
        test.expect('Это барон,' not in person,'baron',person)
    revised=dict(r.split('\t') for r in (W/'edits/field_species.tsv').read_text('utf8').splitlines() if r)
    used=set()
    for i,(_,_,v) in raw['bestiary_entry'].items():
        orig=reference['bestiary_entry'][i][2].split('||')[0].replace('|',' ').strip()
        used.add(orig)
        text=v.split('||')[0].split('|')
        test.expect(' '.join(text)==revised[orig],'changed description',i,text)
        test.expect(len(text)<=3 and visible['bestiary'][i][1:1+len(text)]==text,'visible creature',i,text)
        if i in (44,45,60,61):
            test.expect('Места обитания — Гранитный Холм и Охряный Гребень.' in v,'habitat',i)
        if orig!=revised[orig]:
            test.stats['revised']+=1
    test.expect(used==set(revised),'coverage',len(used))
    assert test.result('almanac')
    return size


def vocab():
    lua,g,h,_=initial()
    table=g[b'd'][b'species_intro']
    index=[line.split('\t') for line in (W/'edits/field_species.tsv').read_text('utf8').splitlines() if line]
    assert len(index)==74 and sum(src!=dst for src,dst in index)==67
    assert len(list(table.keys()))==1257
    update = dict(line.split('\t') for line in (W/'edits/release120_species.tsv').read_text('utf8').splitlines())
    for src,dst in index:
        dst=update.get(dst,dst)
        if src==dst:
            continue
        assert dec(table[enc(src)])==dst
        for width in (51,53):
            shown,_=run_panel(lua,h,'unit_health',src,[(src,71)],width)
            assert shown==dst,(width,src,shown)
    en={dec(k):dec(v) for k,v in table.items() if re.search('[a-zA-Z]',dec(k))}
    assert len(en)==947
    assert en['A small mammalian carnivore. It is usually domestic and hunts vermin.'] == (
        'Небольшой хищный зверь, чаще всего домашний. Ловит мелких вредителей.')
    # An edited or custom description never matches the full text key.
    assert not table[enc(index[0][0]+' По прозвищу Серебро.')]


if __name__=='__main__':
    vocab()
    sizes={check(s) for s in sys.argv[1:]}
    if len(sys.argv)>2:
        assert sizes=={(160,66),(192,67)}
