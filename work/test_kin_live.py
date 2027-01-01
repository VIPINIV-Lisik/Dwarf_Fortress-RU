"""Follow the live family, friendship, conflict, teacher and settlement links."""

import sys

from evidence import Evidence
from leg_corpus import Page
from staging.generator.survey import load

# Link slot, kind and historical figure or site id from the original biographies.
TARGETS=[
    (0,0,172),(1,0,176),(3,0,351),(7,0,350),(9,0,350),(17,1,29),(19,0,540),(21,1,74),
    (0,0,326),(1,0,151),(2,0,102),(7,0,461),(8,0,500),(10,0,515),(13,1,28),(18,0,307),(20,1,40),(22,1,40),
]


def inspect(trial,width):
    _,objects,_,_=load(3)
    t=Evidence(trial)
    clicks=t.table('followed')
    assert len(clicks)==len(TARGETS)
    for i,(expected_slot,k,n) in enumerate(TARGETS,1):
        parent='350' if i<=8 else '412'
        before=Page(t.path/f'source{i}.txt')
        after=Page(t.path/f'target{i}.txt')
        assert before.title.startswith(objects['hf'][parent][-2].title()+',')
        title=objects['site' if k else 'hf'][str(n)][-2].title()
        slot,kind,target,x,y=map(int,clicks[i-1][:5])
        assert (slot,kind,target)==(expected_slot,k,n)
        hitting=[r for p in before.paras for r in p.bag if int(r[5])==expected_slot and r[8]]
        selected=' '.join(r[8] for r in hitting)
        assert all(tuple(map(int,r[6:8]))==(k,n) for r in hitting)
        want={4:'Луло Бетатафу',5:'Луло Бетатафой'}.get(i,title)
        t.expect(want in selected,'name in sentence',expected_slot,want,selected)
        w,h,screen=t.snap('before'+str(i))
        assert w==width
        word=clicks[i-1][5]
        t.expect(any(int(r[0])+3==x and int(r[1])+9==y and r[8]==word for r in hitting)
                 and screen[y][x-1:x-1+len(word)]==word,'click',x,y,word)
        w,h,screen=t.snap('after'+str(i))
        t.expect(after.title.startswith(title+',') and after.title==screen[7].strip() and after.paras,
                 'destination',title,after.title,screen[7])
        t.stats['sites' if k else 'people']+=1
    assert t.result('kin')


if __name__=='__main__':
    assert len(sys.argv)==3
    for trial,width in zip(sys.argv[1:],(160,192)):
        inspect(trial,width)
