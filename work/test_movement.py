import collections
import re
import sys

from collect_pack import lines
from common import REP, W, dec, enc, to_tsv, write
from test_grammar import lua_init


def check(trial):
    q=W/'screens'/trial if trial!='active' else W/'leanqa20701/qa'
    L,M,G,tr=lua_init()
    for mod in ('supplies','pack','coins','inventory'):
        for k,f in M(mod)(G).items():
            tr[k]=f
    errors=[]
    stats=collections.Counter()
    def expect(cond,*info):
        if not cond:
            errors.append(info)
    def rows0(out):return [line.split('\t') for line in lines(q,out) if line]
    def panel(out):
        raw=lines(q,out)
        w,h=map(int,raw[0].split()[:3:2])
        return [v[w//2-34:w//2+34].strip() for v in raw[1:]]
    keys=['DROP_ITEM','PICK_UP_ITEM','DROP_ITEM','DROP_ITEM','PICK_UP_ITEM','PICK_UP_ITEM','TAKE_OFF_ITEM','PUT_INTO_CONTAINER','TAKE_OUT_OF_CONTAINER','PUT_ON_ITEM']
    sample=rows0('lastMoves')
    actions=[r for r in sample if r[3] in keys]
    expect([r[3] for r in actions]==keys,'action types',[r[3] for r in actions])
    byid=collections.defaultdict(list)
    for t in rows0('moves'):
        if len(t)==6:
            byid[(t[0],t[3])].append(t)
    for i,r in enumerate(actions):
        src=r[5]
        dest=tr[b'inventory_report'](enc(src),False)
        if not dest:
            errors.append(('no translation',r[3],src))
            continue
        txt=dec(dest)
        expect(not re.search('[a-zA-Z]',txt),'mixed raw',txt)
        expect(sorted(re.findall(r'\d+',src))==sorted(re.findall(r'\d+',txt)),'numbers',src,txt)
        candidates=[' '.join(rec[-1].strip() for rec in group).strip() for (tag,id),group in byid.items() if id==r[1]]
        options={txt,dec(tr[b'inventory_report'](enc(src),True))}
        expect(any(v in options for v in candidates),'preview',i,txt,candidates)
        stats['messages']+=1
    for name in ['gatherEggChoices','gatherGoldChoices','gatherStoneChoices']:
        # A coin quantity prompt can remain visible during a brief transition.
        # A second drop and pickup of the same gem tests the settled menu.
        u=panel('retakeStone' if name=='gatherStoneChoices' and (q/'retakeStone.txt').exists() else name)
        opts=[s[2:] for s in u if re.match('^[a-z] ',s)]
        count=2 if name=='gatherGoldChoices' else 1
        expect(len([o for o in opts if o.startswith('Подобрать ')])==count,'ground',name,opts)
        expect(all(not re.search('[a-zA-Z]',o) for o in opts),'mixed list',name,opts)
        if name=='gatherEggChoices':
            expect('Подобрать яйцо орла' in opts,'wrong egg',opts)
        if name=='gatherGoldChoices':
            expect(any('золотые монеты' in o for o in opts),'wrong coin',opts)
        stats['ground-rows']+=len(opts)
        stats['ground-items']+=count
    dialog=panel('takeHowMany')
    expect(any(s.startswith('Сколько подобрать? (0-') for s in dialog),'amount',dialog[-18:])
    expect(any('золотые монеты' in s for s in dialog),'stack',dialog[-18:])
    print(trial,dict(stats),'failures',len(errors))
    if errors:
        write(REP/('moves-miss-'+trial+'.tsv'),to_tsv(errors))
        for err in errors[:6]:
            print(str(err)[:291])
    return not errors
if __name__=='__main__':
    ok=True
    for trial in sys.argv[1:]:
        ok=check(trial) and ok
    if not ok:
        sys.exit(1)
