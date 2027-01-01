import itertools
import re

from survey import HERE, TRIALS, load
from common import W
from history_rows import glob_pages
from leg_corpus import Page


def index(n,world,base):
 props,obs,ev,get=load(n)
 table={row[2]:row[3] for row in get('properties') if row[:2]==['ui','hf']}
 keys=sorted(glob_pages(W/'screens'/base, 'lex1p*.txt'))
 assert len(keys)==len(table)
 count=0
 with (HERE/f'rows{n}.tsv').open('w',encoding='utf8') as out:
    for key in keys:
        pi=key.stem[5:]
        who=table[pi]
        p=Page(key)
        for idx,a in enumerate(p.paras):
            refs=[]
            for (ref,typ,lid),group in itertools.groupby(a.bag,lambda p:p[5:8]):
                if ref!='-1':
                    refs.append(typ+'_'+lid)
            first=a.raw.split('{',1)[0].strip()
            nums=re.findall(r'\d+',first)
            year=nums[0] if nums else '-'
            print(pi,who,idx,year,'/'.join(refs),a.raw.replace('\t',' '),sep='\t',file=out)
            count+=1
 print(n,world,base,len(keys),count,flush=True)
if __name__=='__main__':
 for r in TRIALS:
  index(*r)
