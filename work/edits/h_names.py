from common import *
def apply(t):
    # The Russian word table has infinitives and participles of both tenses.
    t.lines("""
First Adjective|1-е прилагательное
Second Adjective|2-е прилагательное
Front Compound|Первая часть
Rear Compound|Вторая часть
Hyphen Compound|Через дефис
The X|Главное слово
Of X|Род. падеж
Present (1st)|Инфинитив
Present (3rd)|Глагол, 3-е лицо
Past Participle|Причастие
Present Participle|Название действия
Plural Noun|Сущ. во мн. числе
Singular Noun|Сущ. в ед. числе
Random|Случ.
""")
    t.extra['dfhack-config/overlay.json']=(W/'overlay-config.json').read_text('ascii')


def editor(t):
    # The actual row may be an English word, its general UI translation,
    # or the specific sense used in a name. Read the final UI dictionary
    # after all editing passes, including changes to homographs.
    senses=[l.split('\t') for l in (REP/'word-forms.tsv').read_text('utf8').splitlines() if l]
    assert len(senses)==2196
    en=t.text('data/vanilla/vanilla_languages/objects/language_words.txt').split('[WORD:')[1:]
    out=[]
    for i,chunk in enumerate(en):
        forms={}
        for typ,s in re.findall(r'\[(NOUN|ADJ|PREFIX|VERB):([^\]]+)\]',chunk):
            for word,pos in zip(s.split(':'),{'NOUN':[0,1],'ADJ':[2],'PREFIX':[3],'VERB':[4,5,6,7,8]}[typ]):
                if word and word!='NONE':forms[pos]=word
        for pos,src in forms.items():
            val=t.name_adjectives.get((i,pos),senses[i][pos+1])
            if not val:continue
            inferred={'dress':'платье','led':'во главе','over':'свыше','scourge':'кистень','skirt':'юбка','tax':'налог'}
            local=t.value(src) or t.value(src,'exe_dict') or inferred.get(src) or src
            out.append((str(i),str(pos),val,src,local))
    keys={(int(x),int(y)) for x,y,*_ in out}
    sample=read(W/'screens/tryOrders1/nameWords.txt').splitlines()
    misses=[x for x in (r.split('\t') for r in sample) if (int(x[1]),int(x[3])) not in keys]
    if misses:print('Missing word column',len(misses),misses[:4])
    t.extra['df-ru/adaptation/names.tsv']=to_tsv(out)

