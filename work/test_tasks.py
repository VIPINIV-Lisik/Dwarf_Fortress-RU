import re
import sys

from common import BUILD, REP, W, dec, enc, rows, to_tsv, write
from test_grammar import lua_init


def data():
    d=rows('phrases',BUILD)
    tasks=[]
    fill={
      'Make':'wooden bucket','Forge':'iron spear','Smelt':'hematite','Mill':'cave wheat','Process':'pig tail',
      'Milk':'cow','Shear':'sheep','Extract from':'fish','Interrogate':'the goblin','Release':'the dwarf',
      'Cage':'the dog','Slaughter':'the cow','Geld':'the bull','Tame':'the elephant','Chain':'the war dog',
      'Cut':'emerald','Polish':'marble','Mint':'gold coins','Train':'the dog','Assemble':'table',
      'Mix':'dye','Sew':'leather bag','Decorate with':'bone','Stud with':'silver','Pit/pond':'the fish',
      'Pen/pasture':'the yak','Bait trap with':'raw fish','Handle':'the pony','Encrust':'iron sword','Tint':'cloth'}
    for r in d:
        if r[:2]==['D','job']:
            tasks.append(r[2].replace('{X}',fill.get(r[2].replace(' {X}',''),'iron spear')))
    why=[]
    for r in d:
        if r[:2]!=['D','reason']:
            continue
        x='empty buckets' if r[2].startswith('Need') else 'alligator' if ' an ' in r[2] else 'goblin'
        why.append(r[2].replace('{X}',x))
    return list(dict.fromkeys(tasks)),list(dict.fromkeys(why))
def fixture(lean=False):
    from screens import folder
    j,c=data()
    lines=[f'Урист, Miner cancels {k}: {c[i%len(c)]}.' for i,k in enumerate(j)]
    lines+=[f'Урист, Mason cancels Make rock door: Needs {k}.' for k in sorted(set(r[1] for r in rows('jobitems',BUILD) if r[0]=='N'))]
    print('fixture',len(lines),'max',max(map(len,lines)))
    bench=W/'leanqa91' if lean else folder(91)
    (bench/'qa/tasks.in').write_bytes(enc('\n'.join(lines)+'\n'))
def check():
    L,m,G,tr=lua_init()
    errors=0
    def call(f,s):
        v=tr[enc(f)](enc(s))
        return dec(v if v else b'')
    jobs,causes=data()
    for k,key in [('job',jobs),('cause',causes)]:
        method={'job':'work_label','cause':'cancel_cause'}[k]
        parsed=[(s,call(method,s)) for s in key]
        write(REP/('handled-'+k+'.tsv'),to_tsv(parsed))
        bad=[r for r in parsed if not r[1] or re.search('[a-zA-Z{}]',r[1])]
        errors+=len(bad)
        print(k,len(parsed),'bad',len(bad),bad[:6])
    nouns=sorted(set(r[1] for r in rows('jobitems',BUILD) if r[0]=='N'))
    stores=[(s,'Needs '+s,call('cancel_cause','Needs '+s)) for s in nouns]
    write(REP/'handled-request.tsv',to_tsv(stores))
    bad=[r for r in stores if not r[-1] or re.search('[a-zA-Z{}]',r[-1])]
    errors+=len(bad)
    print('stores',len(stores),'bad',len(bad),bad[:5])
    matrix=[]
    for j in jobs:
        for c in causes:
            src=f'Урист, Miner cancels {j}: {c}.'
            v=call('translate_report',src)
            matrix.append((j,c,v))
    bad=[r for r in matrix if not r[-1] or re.search('[a-zA-Z{}]',r[-1])]
    print('matrix',len(matrix),'bad',len(bad),'width 80+',sum(len(r[-1])>80 for r in matrix),'width 120+',sum(len(r[-1])>120 for r in matrix),'max',max(len(r[-1]) for r in matrix))
    write(REP/'handled-matrix.tsv',to_tsv(matrix))
    if bad:
        print(bad[0])
    examples=[
      ('Урист, Miner cancels Dig: Interrupted by a giant cave spider.','Шахтёр Урист отменяет задание «Копка». Помеха — гигантский пещерный паук.'),
      ('The miner cancels Make rock door: Needs logs.','Шахтёр отменяет задание «Изготовить каменную дверь». Нужны брёвна.'),
      ('The carpenter cancels Make bed: Needs log.','Плотник отменяет задание «Изготовить кровать». Нужно бревно.'),
      ('The dwarf cancels Make rock door: Needs 3 empty bags.','Дварф отменяет задание «Изготовить каменную дверь». Нужно 3 пустых мешка.'),
      ('You cancel Dig: Stunned.','Вы отменяете задание «Копка». Оглушение.'),
      ('Урист, Carpenter cancels Make bed: Needs log in linked stockpile.','Плотник Урист отменяет задание «Изготовить кровать». На связанном складе нужно бревно.'),
      ('The goblin loses hold of the iron spear!','Гоблин выпускает из рук железное копьё!'),
      ('You mount the horse.','Вы садитесь верхом на лошадь.'),
      ('The dwarf dismounts from the horse.','Дварф слезает с лошади.'),
    ]
    failed=[]
    for s,target in examples:
        a=call('translate_report',s)
        if target!=a:
            failed.append((s,a))
    print('manual',len(examples),'failed',len(failed),failed[:3])
    return errors+len(bad)+len(failed)
if __name__=='__main__':
    if 'fixture' in sys.argv:
        fixture('--lean' in sys.argv)
    sys.exit(bool(check()))

