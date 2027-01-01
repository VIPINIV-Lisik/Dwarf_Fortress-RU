import collections
import re

from common import REP, W, dec, to_tsv, write


def views(path):
    for f in path.glob('*.txt'):
        if f.stat().st_size>61000:
            continue
        with f.open('rb') as src:
            first=dec(src.readline(600))
            if not re.match(r'\d+ x \d+  ',first):
                continue
            yield f.stem,first.strip().split('  ',1)[1] if '  ' in first.strip() else '-',dec(src.read()).replace('\r\n','\n').splitlines()
english=re.compile(r'(?<![a-zA-Z])(?:the|is|an|are|was|were|has|have|he|she|it|his|her|its|as|to|on|of|by|in|at|or|and|with|for|from|into|you|we|my|a)(?![a-zA-Z0-9])',re.I)
article=re.compile(r'\b(?:is|was|as|has|of|in|on|to|by|for|with)\s+(?:the|an?)\b',re.I)
def phrases(lines):
    """Keep offsets for the real grid. Join wraps only across a phrase boundary."""
    for y,line in enumerate(lines):
        pieces=re.split('   +',line.strip())
        for i,piece in enumerate(pieces):
            if not english.search(piece):
                continue
            if i==len(pieces)-1 and y+1<len(lines):
                continuation=re.split('   +',lines[y+1].strip(),maxsplit=1)[0]
                if article.fullmatch(piece.split()[-1]+' '+(continuation.split() or [''])[0]):
                    piece+=' '+continuation
            # Keep lone keyboard shortcuts in the full report only.
            if re.match('^[aA] ',piece) and not english.search(piece,2):
                continue
            if article.search(piece) or re.search('[а-яёА-ЯЁ]',piece):
                yield y,piece

def audit(ds,output='screen-english',minimum=1):
    issues=collections.Counter()
    details={}
    count=0
    catalog=collections.Counter()
    pattern=re.compile('[a-zA-Z]{'+str(minimum)+'}')
    fragments=collections.Counter()
    examples={}
    for d in ds:
        for name,focus,lines in views(W/'screens'/d):
            count+=1
            catalog[focus]+=1
            for y,s in phrases(lines):
                key=(focus,re.sub('[0-9]+','0',s))
                fragments[key]+=1
                examples[key]=[d,name,y,s]
            for y,line in enumerate(lines):
                if not pattern.search(line):
                    continue
                for text in re.split('   +',line.strip()):
                    if not pattern.search(text):
                        continue
                    key=(focus,re.sub('[0-9]+','0',text))
                    issues[key]+=1
                    details[key]=[d,name,y,text]
    rows_=[[n,k[0],*details[k]] for k,n in issues.most_common()]
    write(REP/(output+'.tsv'),to_tsv(rows_))
    write(REP/(output+'-catalog.tsv'),to_tsv(catalog.most_common()))
    write(REP/(output+'-phrases.tsv'),to_tsv([n,k[0],*examples[k]] for k,n in fragments.most_common()))
    print('captures',count,'interfaces',len(catalog),'suspect',len(issues),'lines',sum(issues.values()),'phrases',len(fragments))
    print(collections.Counter(r[2] for r in rows_).most_common(27))
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description='Inspect visible cells, including one-letter words.')
    parser.add_argument('trials',nargs='*')
    parser.add_argument('--regression',action='store_true',help='Include captures used by tests-resume.txt')
    parser.add_argument('--output',default='screen-english')
    args=parser.parse_args()
    trials=set(args.trials)
    if args.regression:
        trials.update(re.findall(r'(?:try|rerun|theatre)[a-zA-Z]*\d+',(W/'tests-resume.txt').read_text('utf8')))
    if not trials or not re.fullmatch('[a-zA-Z0-9_-]+',args.output):
        parser.error('Specify trials or --regression and a safe output prefix.')
    audit(sorted(trials),args.output)
