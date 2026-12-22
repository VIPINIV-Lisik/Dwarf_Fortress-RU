from test_grammar import *
def check():
    L,m,G,tr=lua_init()
    rows=[r.split('\t') for r in read(BUILD/'df-ru/adaptation/reports.tsv').splitlines() if '\t' in r]
    examples={'X':'Урист','A':'кирка','B':'каменщик'}
    def sample(m):
        return examples[m[1]]
    def expected(m):
        return {'A:acc':'кирку','A:ins':'киркой','A:gen':'кирки','A:pre':'кирке'}.get(m[1],examples[m[1][0]])
    miss=[]
    out=[]
    for src,ru in rows:
        s=re.sub('{([XAB])}',sample,src)
        goal=re.sub('{([^}]+)}',expected,ru)
        goal=goal[0].upper()+goal[1:]
        result=dec(tr[b'translate_report'](enc(s)) or b'')
        out.append((s,goal,result))
        if result!=goal:miss.append((s,goal,result))
    (REP/'reports-ui.tsv').write_text(to_tsv(out),'utf8')
    print('templates',len(out),'test mismatches',len(miss),'latin',sum(bool(re.search('[a-zA-Z]',x[-1])) for x in out))
    for src,e,r in miss[:7]:print(src[:87],e[:70],r[:69])
    assert rows and not miss and all(not re.search('[a-zA-Z]',r[-1]) for r in out)
def trial(tag):
    p=W/'screens'/tag
    L,m,G,tr=lua_init()
    result=[]
    if (p/'groupAll.txt').exists():
        a=[s.split('\t') for q in sorted(p.glob('sent[0-9]*.txt'),key=lambda f:int(f.stem[4:])) for s in read(q).splitlines()]
        b=read(p/'groupAll.txt').splitlines()
        shown=[]
        for line in b:
            if '\t' not in line:continue
            k,value=line.split('\t',1)
            if not k.isdigit():continue
            if int(k)%3==0:shown.append(value.strip())
            elif value:shown[-1]=(shown[-1]+' '+value.strip()).strip()
        for i,(idx,temp,inp) in enumerate(reversed(a)):
            expected=dec(tr[b'translate_report'](enc(inp)) or b'')
            actual=shown[i] if i<len(shown) else ''
            result.append((idx,inp,expected,actual))
    for q in sorted(p.glob('psent[0-9]*.txt'),key=lambda f:int(f.stem[5:])):
        nn=q.stem[5:]
        a=[s.split('\t') for s in read(q).splitlines()]
        b=read(p/('win'+nn+'.txt')).splitlines()
        shown=[]
        for line in b:
            if '\t' not in line:continue
            k,value=line.split('\t',1)
            if not k.isdigit():continue
            if int(k)%3==0:shown.append(value.strip())
            elif value:shown[-1]=(shown[-1]+' '+value.strip()).strip()
        for i,(idx,temp,inp) in enumerate(reversed(a)):
            expected=dec(tr[b'translate_report'](enc(inp)) or b'')
            actual=shown[i] if i<len(shown) else ''
            result.append((idx,inp,expected,actual))
    for q in sorted(p.glob('sent[0-9]*.txt'),key=lambda f:int(f.stem[4:])):
        nn=q.stem[4:]
        a=[s.split('\t') for s in read(q).splitlines()]
        b=read(p/('msg'+nn+'.txt')).splitlines()
        shown=[b[i-1][6:125].rstrip() for i,s in enumerate(b) if s[6:11] in ('Date:','Дата:')]
        for i,(idx,temp,inp) in enumerate(reversed(a)):
            expected=dec(tr[b'translate_report'](enc(inp)) or b'')
            actual=shown[i] if i<len(shown) else ''
            result.append((idx,inp,expected,actual))
    failures=[x for x in result if x[-2]!=x[-1]]
    print(tag,'actual',len(result),'mismatch',len(failures),'latin',sum(bool(re.search('[a-zA-Z]',x[-1])) for x in result))
    (REP/(tag+'-qa.tsv')).write_text(to_tsv(result),'utf8')
    (REP/(tag+'-bad.tsv')).write_text(to_tsv(failures),'utf8')
    for k,i,j,l in failures[:14]:print(k,l[:90])
    assert result and not failures and all(r[-1] and not re.search('[a-zA-Z]',r[-1]) for r in result)
if __name__=='__main__':
    check()
    for tag in sys.argv[1:]:trial(tag)

