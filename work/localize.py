from common import *
import importlib, difflib

def game_scripts():
    """Validate the exact game-encoded bytes before replacing any build files."""
    try:
        from lupa.lua53 import LuaRuntime
    except ModuleNotFoundError:
        # Source-only builds without the local QA dependencies still work.
        check=None
        print('Lua syntax check skipped (no local lupa.lua53)')
    else:
        check=LuaRuntime(encoding=None).eval(b'function(code,name) assert(load(code,name,"t")) end')
    scripts={}
    for path in sorted((W/'adaptation').glob('*.lua')):
        if path.name=='entry.lua':
            target=BUILD/'hack/scripts/ru-local.lua'
        elif path.name=='ru-view.lua':
            target=BUILD/'hack/scripts/ru-view.lua'
        else:
            target=BUILD/'df-ru/adaptation'/path.name
        data=enc(path.read_text('utf8'))
        if check:check(data,b'@'+path.name.encode('utf8'))
        scripts[target]=data
    if check:print('Lua scripts checked:',len(scripts))
    return scripts

def table_bytes(name, records):
    original=(BASE/'df-ru'/(name+'.txt')).read_bytes()
    text=to_tsv(records)
    if not original.endswith(b'\n'):text=text.rstrip('\n')
    if b'\r\n' in original:text=text.replace('\n','\r\n')
    data=enc(text)
    if [line.split('\t') for line in dec(data).splitlines()]!=records:
        raise ValueError(f'Cannot round-trip table {name}')
    return data

def extra_bytes(name, text):
    original=BASE/name
    if (name=='data/credits.txt' or name.endswith('/info.txt')
            or (original.is_file() and b'\r\n' in original.read_bytes())):
        text=text.replace('\r\n','\n').replace('\n','\r\n')
    return enc(text)

def write_changed(dest, data):
    if dest.is_file() and dest.read_bytes()==data:return
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(data)

class Translation:
    def __init__(self,game=DF):
        from originals import prepare
        self.original = prepare(game)
        self.lang={}
        self.changes=[]
        self.mark=''
        self.extra={}
        self.tables={}
        self.data={}
        self.tprep=[]
        self.dprep=[]
        self.lex={}
        self.events=[]
        self.targets=[]
        self.meta={}
        self.labels={}
        self.flagged=[]
        self.ranges={}
        self.source={}
        self.seen={}
        self.recheck=[]
        for tag in ('dictionary','exe_dict','wrap','agree','words','phrases','jobitems','short_ui','exe_sites','dates','capitalize'):
            self.tables[tag]=rows(tag)
        for tag in ['dictionary','exe_dict']:
            self.data[tag]={k:[r for r in grp] for k,grp in itertools.groupby(sorted(self.tables[tag],key=lambda r:r[0]),key=lambda r:r[0])}
        self.wrapkeys=collections.defaultdict(list)
        for r in self.tables['wrap']:self.wrapkeys[r[2]].append(r)
        self.tkeys=collections.defaultdict(list)
        for r in self.tables['phrases']:
            if r[0]=='T':self.tkeys[r[1]].append(r)
        self.parsed='\n'.join(r[-2] for r in self.tables['phrases'] if r[0] in ('T','D'))
    def value(self,k,tag='dictionary'):
        return self.data[tag][k][0][1] if k in self.data[tag] else None
    def change(self,rr,i,v,t,key):
        if rr[i]!=v:
            self.changes.append((self.mark,t,key,rr[i],v))
            rr[i]=v
    def term(self,en,ru,layer='both',*,replace=True):
        if not (en and ru and '\n' not in en+ru and '\t' not in en+ru):
            raise ValueError([en,ru])
        enc(en);enc(ru)
        for kind,name in [('ui','dictionary'),('exe','exe_dict')]:
            if layer in ('both',kind,'existing'):
                if en not in self.data[name]:
                    if layer=='existing':continue
                    r=[en,ru]
                    self.tables[name].append(r)
                    self.data[name][en]=[r]
                    self.changes.append((self.mark,name,en,'',ru))
                elif replace:
                    for r in self.data[name][en]: self.change(r,1,ru,name,en)
        if layer in ('both','existing') and replace:
            for r in self.wrapkeys.get(en,[]):self.change(r,3,ru,'wrap',en)
            for r in self.tkeys.get(en,[]):
                if '{' not in en+ru and not '{' in r[2]:self.change(r,2,ru,'T',en)
    def lines(self,s,layer='both',**kwargs):
        for line in s.strip('\n').splitlines():
            if not line.strip() or line.startswith('##'):continue
            k,v=line.split('|',1)
            self.term(k,v,layer,**kwargs)
    def exe_rows(self,s,layer='existing'):
        seq=rows('exe_dict')
        i=-1
        for l in s.strip('\n').splitlines():
            if not l or l.startswith('##'):continue
            if re.match(r'^\d+ ',l):
                n,l=l.split(' ',1)
                i=int(n)
            assert i>=0
            en,old=seq[i]
            i+=1
            if l=='-':continue
            l=l.replace('#','[C:7:0:0]')
            l=re.sub(r'\[(\d)(\d)\]',r'[C:\1:0:\2]',l)
            if l.startswith('~'):ru=l[1:]
            else:ru=' '*(len(en)-len(en.lstrip()))+l.strip()+' '*(len(en)-len(en.rstrip()))
            self.term(en,ru,layer)
            # The UI also renders snippets without their padding.
            if layer=='existing' and en.strip()!=en and len(en.strip())>10:
                self.term(en.strip(),ru.strip(),'existing')
    def pattern(self,en,ru,front=True,promote=False):
        assert en and ru and '\n' not in en+ru and '\t' not in en+ru
        if en in self.tkeys:
            for r in self.tkeys[en]:
                self.change(r,2,ru,'T',en)
                if promote and r in self.tables['phrases']:
                    self.tables['phrases'].remove(r)
                    self.tprep.append(r)
            return
        r=['T',en,ru]
        self.tkeys[en]=[r]
        if front:self.tprep.append(r)
        else:self.tables['phrases'].append(r)
        self.changes.append((self.mark,'T',en,'',ru))
    def domain(self,group,en,ru):
        r=['D',group,en,ru]
        self.dprep.append(r)
        self.changes.append((self.mark,'D/'+group,en,'',ru))
    def text(self,name):
        if name in self.extra:return self.extra[name]
        if (BASE/name).is_file():return read(BASE/name)
        return (self.original/name).read_bytes().decode('cp437').replace('\r\n','\n')
    def updatefile(self,name,txt):
        prev=self.text(name)
        if prev==txt:return
        self.extra[name]=txt
        for line in difflib.ndiff(prev.splitlines(),txt.splitlines()):
            if line.startswith('+ '):self.changes.append((self.mark,'data',name,'',line[2:]))
    def add_indexed(self,name,mapping,layer='both',src='review'):
        source=self.source
        if src not in source:
            source[src]={int(x):y for x,y in (r.split('\t',1) for r in (REP/('base-'+src+'.txt')).read_text('utf8').splitlines())}
        c=0
        for line in mapping.strip('\n').splitlines():
            if not line.strip() or line.startswith('##'):continue
            if re.match(r'^\d+ ',line): a,line=line.split(' ',1);c=int(a)
            if not c:raise RuntimeError('No index specified')
            target=source[src][c]
            if line!='-':
                if (src,c) in self.seen: raise ValueError(f'duplicate {src} {c}')
                self.seen[src,c]=name
                l=len(target)-len(target.lstrip())
                r=len(target)-len(target.rstrip())
                if line.startswith('~'):ru=line[1:]
                else:ru=' '*l+line.strip(' ')+' '*r
                target_layer=layer
                if layer=='both' and target in self.parsed and target not in self.data['exe_dict']:
                    target_layer='ui'
                self.term(target,ru,target_layer)
                self.recheck.append((src,c,target,ru,target_layer))
                if target.strip() and ru.strip() and len(target.strip())>2 and layer=='both':
                    self.term(target.strip(),ru.strip(),'ui',replace=False)
            c+=1
    def output_tables(self):
        # Front-loaded overrides must occur exactly once, even on a second emit.
        ph=self.tables['phrases']
        i=next(i for i,r in enumerate(ph) if r[0]=='T')
        j=next(i for i,r in enumerate(ph) if r[0]=='D')
        phrases=ph[:j]+self.dprep+ph[j:i]+self.tprep+ph[i:]
        return {**self.tables,'phrases':phrases}

    def emit(self):
        tables=self.output_tables()
        # Resolve all overrides before writing, so a base file never replaces
        # its translated version temporarily during incremental builds.
        outputs={BUILD/'df-ru'/(name+'.txt'):table_bytes(name,rows)
                 for name,rows in tables.items()}
        outputs.update({BUILD/name:extra_bytes(name,text) for name,text in self.extra.items()})
        outputs.update(game_scripts())
        for p in BASE.rglob('*'):
            r=p.relative_to(BASE)
            if r.parts[0] not in ('df-ru','data','dfhooks.dll','dfhooks_dfru.dll'):continue
            if BUILD/r not in outputs and p.is_file():write_changed(BUILD/r,p.read_bytes())
        for dest,data in outputs.items():write_changed(dest,data)
        self.write_reports(tables)

    def write_reports(self,tables):
        stats=collections.Counter(kind for mark,kind,key,old,new in self.changes)
        print('Changes:',len(self.changes),stats)
        write(REP/'changes.tsv',to_tsv(self.changes))
        write(REP/'indexed.tsv',to_tsv(self.recheck))
        savejson(REP/'table-counts.json',{name:len(r) for name,r in tables.items()})
        savejson(REP/'groups.json',dict(collections.Counter(m for m,*_ in self.changes)))
        savejson(REP/'meta.json',self.meta)
def build(game=DF):
    t=Translation(game)
    for p in sorted((W/'edits').glob('*.py')):
        if p.name.startswith('_'): continue
        t.mark=p.stem
        importlib.import_module('edits.'+p.stem).apply(t)
    t.emit()
    return t
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description='Build DF-RU from checked original files on the local bench.')
    parser.add_argument('--game',type=Path,default=DF,help='Steam game folder, clean or managed by DF-RU')
    build(parser.parse_args().game)
