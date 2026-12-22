"""Independent expectations for titles assembled from the game's noun forms."""
from test_grammar import lua_init
from common import *

def check():
    _,_,G,T=lua_init()
    expected={'m':'священный','f':'священная','n':'священное','p':'священные'}
    path=BUILD/'df-ru/adaptation/bookforms.tsv'
    records=[s.split('\t') for s in read(path).splitlines() if s.startswith('N\t')]
    stats=collections.Counter()
    errors=[]
    def expect(section,src,found,answer):
        stats[section]+=1
        if found!=answer:errors.append((section,src,found,answer))
    def rank(s):return dec(G[b'legend_office'](enc(s)))
    for _,word,n,gen,gender in records:
        for first in ('holy','священный'):
            source=first+' '+word.lower()
            expect('sacred titles',source,rank(source),expected[gender]+' '+n)
    for k,v in [
        ('master','владыка'),('master of beasts','повелитель зверей'),
        ('overlord','повелитель'),('commander','командир'),('chief','вождь'),
        ('chief keeper of the seal','главный хранитель печати'),('leader','предводитель'),
        ('chieftess','предводительница'),('boss','главарь'),('ringleader','главарь'),
        ('soldier','солдат'),('chieftain','вожак'),('Глава','Глава'),('Святая земля','Святая земля'),
    ]:expect('roles',k,rank(k),v)
    verbs={'You':'вы пели','I':'я пою','She':'она пела','He':'он пел',
           'It':'оно пело','We':'мы пели','They':'они пели'}
    for _,name,n,gen,gender in records:
        if not re.fullmatch('[A-Za-z]+',name):continue
        for pronoun in verbs:
            open_,close_=('«','»') if stats['songs']%2==0 else ('"','"')
            src=f'пишет сочинение «И {pronoun} пели: {open_}{name}!{close_}» в'
            result=dec(T[b'tale'](enc(src)))
            expect('songs',src,result,f'пишет сочинение «И {verbs[pronoun]}: "{n[0].upper()+n[1:]}!"» в')
    write(REP/'generated-miss.tsv',to_tsv(errors))
    print('Generated forms',dict(stats),'failures',len(errors))
    for line in errors[:5]:print(str(line)[:212])
    assert len(records)==3215 and stats['songs']>20000 and not errors
if __name__=='__main__':check()
