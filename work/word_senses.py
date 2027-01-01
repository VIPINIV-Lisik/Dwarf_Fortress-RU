import re

from beast_forms import morph
from common import BUILD, REP, W, read, rows, to_tsv

cols=[0,2,6,18,16,16,16,10,14]
def senses():
    lex=rows('words',BUILD)
    verbs={112:'разбить лагерь',818:'стоять',1226:'не доверять'}
    out=[]
    for i,words in enumerate(lex):
        forms=[words[k] for k in cols]
        if i in verbs:
            forms[4]=verbs[i]
        elif forms[4]:
            verb,*tail=forms[4].split()
            opt=[v for v in morph.parse(verb) if v.tag.POS=='VERB' and '3per' in v.tag]
            if not opt:
                print(i,forms[4])
            else:
                forms[4]=' '.join([opt[0].normal_form]+tail)
        if forms[4]:
            verb,*tail=forms[4].split()
            opt=[v for v in morph.parse(verb) if v.tag.POS=='INFN']
            if opt:
                preferred=next((v for v in opt if 'impf' in v.tag),opt[0])
                past=preferred.inflect({'past','masc','sing'})
                if past:
                    forms[6]=' '.join([past.word]+tail)
            if i==112:
                forms[5],forms[6]='разбивает лагерь','разбил лагерь'
            if i==1226:
                forms[6]='не доверял'
            if forms[6]==forms[5]:
                print('fallback',i,forms[6])
        out.append([str(i)]+forms)
    return out
if __name__=='__main__':
    data=senses()
    print('count',len(data))
    (REP/'word-forms.tsv').write_text(to_tsv(data),encoding='utf8')
    wordsel=read(W/'screens/tryOrders1/nameWords.txt').splitlines()
    vals=[data[int(x[1])][int(x[3])+1] for x in (r.split('\t') for r in wordsel) if len(x)==5]
    print('checked',len(vals),'empty',vals.count(''),'latin',sum(1 for v in vals if re.search('[a-zA-Z]',v)),'max',max(map(len,vals)))

