"""Independent expectations for titles assembled from the game's noun forms."""

import collections
import re

from common import BUILD, REP, dec, enc, read, to_tsv, write
from test_grammar import lua_init


def check():
    _,_,G,T=lua_init()
    # A book or verse can use a reviewed literary sense that differs
    # from the ordinary noun supplied to a procedural religious office.
    from omegat_project import pairs
    reviewed={word.removeprefix('The '):ru for kind,word,ru in pairs() if kind in ('book','topic')}
    expected={'m':'священный','f':'священная','n':'священное','p':'священные'}
    path=BUILD/'df-ru/adaptation/bookforms.tsv'
    records=[s.split('\t') for s in read(path).splitlines() if s.startswith('N\t')]
    stats=collections.Counter()
    errors=[]
    def expect(section,src,found,answer):
        stats[section]+=1
        if found!=answer:
            errors.append((section,src,found,answer))
    def rank(s):return dec(G[b'legend_office'](enc(s)))
    ranks={
        'sacred':'священный священная священное священные',
        'exalted':'возвышенный возвышенная возвышенное возвышенные',
        'most exalted':'возвышеннейший возвышеннейшая возвышеннейшее возвышеннейшие',
        'high':'высший высшая высшее высшие',
        'highest':'высший высшая высшее высшие',
        'holiest':'святейший святейшая святейшее святейшие',
        'most holy':'святейший святейшая святейшее святейшие',
        'most sacred':'святейший святейшая святейшее святейшие',
        'first':'первый первая первое первые',
        'absolute':'абсолютный абсолютная абсолютное абсолютные',
    }
    offices={en:ru for kind,en,ru in pairs() if kind=='occupation'}
    for _,word,n,gen,gender in records:
        for first in ('holy','священный'):
            source=first+' '+word.lower()
            expect('sacred titles',source,rank(source),expected[gender]+' '+n)
        for prefix,variants in ranks.items():
            source=prefix+' '+word.lower()
            modifier=variants.split()['mfnp'.index(gender)]
            reference=G[b'd'][b'office'][enc(source)]
            answer=dec(reference) if reference else offices.get(source,modifier+' '+n)
            expect('ranks',source,rank(source),answer)
    for k,v in [
        ('master','владыка'),('master of beasts','повелитель зверей'),
        ('overlord','повелитель'),('commander','командир'),('chief','вождь'),
        ('chief keeper of the seal','главный хранитель печати'),('leader','предводитель'),
        ('chieftess','предводительница'),('boss','главарь'),('ringleader','главарь'),
        ('soldier','солдат'),('chieftain','вожак'),('Глава','Глава'),('Святая земля','Святая земля'),
        ('most sacred safety','святейшая безопасность'),('absolute healing','абсолютное исцеление'),
        ('first law','первый закон'),('high ward','высший оберег'),('sacred helm','священный шлем'),
        ('most holy steel','святейшая сталь'),('exalted boulder','возвышенный валун'),
        ('first Unlisted','first Unlisted'),('High Personal Name','High Personal Name'),
    ]:
        expect('roles',k,rank(k),v)
    verbs={'You':'вы пели','I':'я пою','She':'она пела','He':'он пел',
           'It':'оно пело','We':'мы пели','They':'они пели'}
    for _,name,n,gen,gender in records:
        if not re.fullmatch('[A-Za-z]+',name):
            continue
        for pronoun in verbs:
            open_,close_=('«','»') if stats['songs']%2==0 else ('"','"')
            src=f'пишет сочинение «И {pronoun} пели: {open_}{name}!{close_}» в'
            result=dec(T[b'tale'](enc(src)))
            label=reviewed.get(name,n[0].upper()+n[1:])
            expect('songs',src,result,f'пишет сочинение «И {verbs[pronoun]}: "{label}!"» в')
    write(REP/'generated-miss.tsv',to_tsv(errors))
    print('Generated forms',dict(stats),'failures',len(errors))
    for line in errors[:5]:
        print(str(line)[:212])
    assert len(records)==3227 and stats['songs']==22561 and not errors
if __name__=='__main__':
    check()
