import collections
import json
import re

from common import REP, W, read, to_tsv, write


class Evidence:
    def __init__(self,trial):
        self.trial=trial
        self.path=W/'screens'/trial
        self.stats=collections.Counter()
        self.errors=[]
        status=self.raw('status')
        self.expect(status.strip().endswith('test finished') and 'ERROR' not in status and 'timed out' not in status, 
                    'incomplete trial', [s for s in status.splitlines() if 'ERROR' in s])
        self.expect(json.loads((self.path/'summary.json').read_text('utf8'))['rc']==666,'unexpected stop')
        log=read(self.path/'stderr.log')
        self.expect(not re.search('ru-local:|ru-view:|stack traceback:',log),'Lua error')
    def raw(self,tag):
        return read(self.path/(tag+'.txt'))
    def table(self,tag):
        return [s.split('\t') for s in self.raw(tag).splitlines() if s]
    def snap(self,tag):
        a=self.raw(tag).splitlines()
        w,h=map(int,a[0].split()[:3:2])
        self.expect(len(a)==h+1,'height',tag)
        self.stats['screens']+=1
        return w,h,[r.ljust(w) for r in a[1:]]
    def expect(self,ok,*why):
        if not ok:
            self.errors.append(why)
    def result(self,key):
        write(REP/(key+'-miss-'+self.trial+'.tsv'),to_tsv(self.errors))
        print(self.trial,dict(self.stats),'failures',len(self.errors))
        for err in self.errors[:9]:
            print(str(err)[:245])
        return not self.errors
