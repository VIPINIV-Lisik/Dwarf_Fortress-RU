import re

from common import INPUTS, W, to_tsv


def apply(t):
    # The Russian word table has infinitives and participles of both tenses.
    t.terms_tsv('name-editor.tsv', layer='both')
    t.extra['dfhack-config/overlay.json']=(W/'overlay-config.json').read_text('ascii')


def editor(t):
    # The actual row may be an English word, its general UI translation,
    # or the specific sense used in a name. Read the final UI dictionary
    # after all editing passes, including changes to homographs.
    lines = (INPUTS / 'word-forms.tsv').read_text('utf8').splitlines()
    senses = [line.split('\t') for line in lines if line]
    en=t.text('data/vanilla/vanilla_languages/objects/language_words.txt').split('[WORD:')[1:]
    if len(senses)!=len(en) or any(len(row)!=10 or row[0]!=str(i) for i,row in enumerate(senses)):
        raise ValueError('word-forms.tsv must follow the word IDs of DF 53.18')
    out=[]
    for i,chunk in enumerate(en):
        forms={}
        for typ,s in re.findall(r'\[(NOUN|ADJ|PREFIX|VERB):([^\]]+)\]',chunk):
            for word,pos in zip(s.split(':'),{'NOUN':[0,1],'ADJ':[2],'PREFIX':[3],'VERB':[4,5,6,7,8]}[typ]):
                if word and word!='NONE':
                    forms[pos]=word
        for pos,src in forms.items():
            val=t.name_adjectives.get((i,pos),senses[i][pos+1])
            if not val:
                continue
            inferred={'dress':'платье','led':'во главе','over':'свыше','scourge':'кистень','skirt':'юбка','tax':'налог'}
            local=t.value(src) or t.value(src,'exe_dict') or inferred.get(src) or src
            out.append((str(i),str(pos),val,src,local))
    t.extra['df-ru/adaptation/names.tsv']=to_tsv(out)

