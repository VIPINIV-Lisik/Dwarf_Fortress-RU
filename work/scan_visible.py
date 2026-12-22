from common import *
def views(path):
    for f in path.glob('*.txt'):
        if f.stat().st_size>61000:continue
        with f.open('rb') as src:
            first=dec(src.readline(600))
            if not re.match(r'\d+ x \d+  ',first):continue
            yield f.stem,first.strip().split('  ',1)[1] if '  ' in first.strip() else '-',dec(src.read()).replace('\r\n','\n').splitlines()
def audit(ds,output='screen-english',minimum=3):
    issues=collections.Counter()
    details={}
    count=0
    catalog=collections.Counter()
    for d in ds:
        for name,focus,lines in views(W/'screens'/d):
            count+=1
            catalog[focus]+=1
            for y,line in enumerate(lines):
                if not re.search('[a-zA-Z]{'+str(minimum)+'}',line):continue
                for text in re.split('   +',line.strip()):
                    if not re.search('[a-zA-Z]{'+str(minimum)+'}',text):continue
                    key=(focus,re.sub('[0-9]+','0',text))
                    issues[key]+=1
                    details[key]=[d,name,y,text]
    rows_=[[n,k[0],*details[k]] for k,n in issues.most_common()]
    write(REP/(output+'.tsv'),to_tsv(rows_))
    write(REP/(output+'-catalog.tsv'),to_tsv(catalog.most_common()))
    print('captures',count,'interfaces',len(catalog),'suspect',len(issues),'lines',sum(issues.values()))
    print(collections.Counter(r[2] for r in rows_).most_common(27))
if __name__=='__main__':audit(sys.argv[1:])
