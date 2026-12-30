"""Tools for a reversible localization edit. English lookup keys retain original bytes."""
from pathlib import Path
from history_rows import page_file
import collections, sys, re, json, os, hashlib, csv, io, shutil, itertools, zipfile
W = Path(__file__).resolve().parent
sys.path.insert(0,str(W/'deps'))
ROOT = W.parent
DF = Path(r'C:\Program Files (x86)\Steam\steamapps\common\Dwarf Fortress')
BASE = W/'base'
RU = BASE/'df-ru'
S = W/'source'
BUILD = W/'build'
TEST = W/'portable'
REP = W/'reports'
OUT = ROOT/'outputs'
for _d in [S,REP]:_d.mkdir(exist_ok=True)
GAMEHASH = 'c96dc70f29d7dbeca8956694c94a59cb82606cb651b33ed235b6145fe4141deb'
# Own game font replaces CP866 0xae,0xaf with quotes, uses 0xf2..0xf5 for Ёёоп.
chmap=list(bytes(range(256)).decode('cp866'))
for n,c in zip([174,175,196,242,243,244,245], '«»—Ёёоп'):chmap[n]=c
chmap[240]='\ue0f0'
chmap[241]='\ue0f1'
mapping=''.join(chmap)
def dec(b):
    return b.decode('latin1').translate(mapping)
T_ENC={ord(c):chr(i) for i,c in enumerate(mapping)}
def enc(s):
    if any(ord(c)>127 and ord(c) not in T_ENC for c in set(s)):
        raise ValueError(f'Cannot display in game font {sorted(set(s)-set(mapping))}')
    b=s.translate(T_ENC).encode('latin1')
    if dec(b)!=s:raise ValueError('bad encoding')
    return b
def read(p):
    return dec(page_file(p).read_bytes()).replace('\r\n','\n')
def rows(name,root=BASE):
    return [l.split('\t') for l in read(root/'df-ru'/(name+'.txt')).splitlines()]
def plain(s):
    return re.sub(r'\[/?[A-Z]+[:\w#+*-]*\]|\{[^{}]*\}', '', s)
def digest(p):
    return hashlib.sha256(page_file(p).read_bytes()).hexdigest()
def write(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(s.encode('utf8'))
def savejson(p,x):write(p,json.dumps(x,ensure_ascii=False,indent=2))
def to_tsv(paths):return ''.join('\t'.join(map(str,row))+'\n' for row in paths)
def intext(p):
    return (p.suffix in ('.txt','.lua') and p.name not in ('exe_nolang.txt','DFHooks-LICENSE.txt','УСТАНОВКА.txt','Обновление-53.18.txt'))
def unpack():
    assert digest(W/'DF-RU-1.3.0.zip')=='0a542a131446cf194703a204bbcadea5710561ccf048959b13d77266792c9614'
    assert digest(DF/'Dwarf Fortress.exe')==GAMEHASH
    checked=0
    for name,oid in json.loads((W/'github-tree.json').read_text('utf8')).items():
        if name.startswith('translation/'):p=BASE/name[12:]
        elif name in ('LICENSE','README.md'):p=W/'upstream'/name
        else:continue
        b=p.read_bytes()
        assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==oid,name
        checked+=1
    print('Git checked',checked)
    n=0
    for p in BASE.rglob('*'):
        if intext(p):
            assert enc(dec(p.read_bytes()))==p.read_bytes(),p
            write(S/p.relative_to(BASE),read(p))
            n+=1
    print('Font codec roundtrip checks',n)
if __name__=='__main__':unpack()
