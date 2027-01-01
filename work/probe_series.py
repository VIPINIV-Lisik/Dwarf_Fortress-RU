import argparse
import json
import subprocess
import sys

from common import W, digest


def batch():
    a=argparse.ArgumentParser()
    a.add_argument('--run',type=int,required=True)
    a.add_argument('--tests',required=True)
    a.add_argument('--groups',default='ALL')
    a.add_argument('--config',default='minus')
    a.add_argument('--copy',default='test',choices=['original','test','build','raw','plugin'])
    a.add_argument('--luaretain',default='')
    args=a.parse_args()
    for i,func in enumerate(args.tests.split(',')):
        num=args.run+i
        seed,years=(int(o) for o in func.split('x'))
        command=[sys.executable,str(W/'probe.py'),'--copy',args.copy,'--config',args.config,'--groups',args.groups,'--years',str(years),'--seed',str(seed),'--run',str(num),'--limit','650']
        if args.luaretain:
            command+=['--luaretain',args.luaretain]
        p=subprocess.run(command,capture_output=True,encoding='utf8')
        if p.returncode!=0:
            print(p.stderr)
            sys.exit(1)
        res=json.loads((W/'trials'/str(num)/'result.json').read_bytes())
        d={'original':'vanilla-test','build':'portable'}.get(args.copy,args.copy+'-test')
        h=next((W/d).glob(f'region{num}-*world_history.txt'),None)
        print(num,func,res['rc'],res['elapsed'],digest(h)[:10] if h else '-',(W/d/'save'/f'region{num}'/'world.dat').is_file(),flush=True)
if __name__=='__main__':
    batch()

