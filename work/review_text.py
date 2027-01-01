import collections
import re

from common import BUILD, REP, rows, to_tsv, write

# common adds the optional work/deps directory to sys.path.
import pymorphy3


def sources():
    mapping={}
    for db in ('dictionary','exe_dict'):
        for i,(en,ru) in enumerate(rows(db,BUILD)):
            if (en,ru) in mapping:
                continue
            mapping[en,ru]=True
            yield db,i,en,ru
    for i,r in enumerate(rows('phrases',BUILD)):
        if r[0]=='T':
            en,ru=r[1:3]
        elif r[0]=='D':
            en,ru=r[2:4]
        else:
            continue
        if (en,ru) in mapping:
            continue
        mapping[en,ru]=True
        yield 'phrases-'+(r[1] if r[0]=='D' else 'T'),i,en,ru
def normal(s):
    return re.sub(r'\[[^]]+\]|\{.*?\}',lambda m:'' if m.group().startswith('[C:') else '~',s)
def check():
    known=pymorphy3.MorphAnalyzer()
    vocab=collections.defaultdict(list)
    suspicious=[]
    for db,i,en,ru in sources():
        s=normal(ru)
        for word in re.findall('[а-яё]{3,}',s.lower()):
            vocab[word].append((db,i,en,ru))
        tests={'init':r'^[а-яё]+ [А-ЯЁ][а-яё]+ [А-ЯЁ][а-яё]+','repeat':r'(?i)\b([а-яё]+) \1\b','punct':r'[а-яё][\.\?!,][а-яёА-ЯЁ]', 'joined':r'[а-яё][А-ЯЁ]', 'space':r'\w +[,\.!?](?=\w|$)', 'head':r'^(?:[А-ЯЁ][а-яё]+ ){2,}[А-ЯЁ][а-яё]+'}
        for tag,pattern in tests.items():
            if re.search(pattern,s):
                suspicious.append((tag,db,i,en,ru))
    missed=[]
    for w,occ in sorted(vocab.items(),key=lambda z:-len(z[1])):
        if not known.word_is_known(w):
            missed.append((w,len(occ),*occ[0]))
    write(REP/'check-uncommon.tsv',to_tsv(missed))
    write(REP/'check-typography.tsv',to_tsv(sorted(suspicious)))
    print('forms',len(vocab),'needs look',len(missed),'punctuation',collections.Counter(z[0] for z in suspicious))
if __name__=='__main__':
    check()

