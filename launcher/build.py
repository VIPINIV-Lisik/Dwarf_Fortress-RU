"""Offline build. Requires Windows x64, .NET Framework 4.8 and Python 3.10+."""
from pathlib import Path
import argparse, hashlib, os, struct, subprocess, zipfile, zlib
HERE=Path(__file__).resolve().parent
PROJECT=HERE.parent
BIN=HERE/'bin'
FRAME=Path(os.environ['WINDIR'])/'Microsoft.NET/Framework64/v4.0.30319'
CSC=FRAME/'csc.exe'
RELEASE=PROJECT/'outputs'/'DF-RU-Steam.exe'

# Original two-colour metalwork and emerald helmet in a 30x30 pixel grid.
# A hand-authored half sprite mirrors around the nose guard. Transparent pixels are dots.
C=['.............XX',
   '............XLL',
   '...........XLLG',
   '.........XXLGBB',
   '.X......XLLGBXL',
   '.LX....XLGBBXLW',
   '.LLX..XLGBBXLWC',
   '.XLLXXLGGBBGXWT',
   '..XLGLGBBBGGXLT',
   '..XGLGGGBGLGGBX',
   '...XBGGLGBXBGGL',
   '...XGLGXXLLLGBB',
   '....XLLLGGGGLLL',
   '....XGGBBXXXXBG',
   '....XBGXDDDDXXL',
   '....XLGXDDDDDXX',
   '....XLGXXWWTCXG',
   '....XLGGBXXDDXG',
   '....XLGXGBXDXXL',
   '....XLGXGBXXGLG',
   '.....XGXBGXGBXB',
   '.....XBXLGXGLXG',
   '......XXLGXGBXG',
   '........XGXBLXG',
   '.........XXGLXG',
   '..........XGBXG',
   '...........XXLG',
   '.............XG',
   '..............X',
   '...............']
PAL={'.':'00000000','X':'110F0CFF','D':'1A2B31FF','B':'975421FF',
     'G':'DF9939FF','L':'FFE39BFF','W':'C6FFF3FF','C':'5BE2D3FF','T':'159087FF'}
def sprite(n):
    rows=[r+r[::-1] for r in C]
    assert all(len(r)==30 for r in rows)
    def chunk(t,data):
        return struct.pack('>I',len(data))+t+data+struct.pack('>I',zlib.crc32(t+data))
    raw=b''.join(b'\0'+b''.join(bytes.fromhex(PAL[rows[(2*y+1)*15//n][(2*x+1)*15//n]]) for x in range(n)) for y in range(n))
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,6,0,0,0))+
            chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
def icon():
    sizes=[16,24,32,48,64,128,256]
    header=struct.pack('<HHH',0,1,len(sizes))
    images=b''
    for n in sizes:
        image=sprite(n)
        header+=struct.pack('<BBBBHHII',n%256,n%256,0,0,1,32,len(image),6+16*len(sizes)+len(images))
        images+=image
    (BIN/'sigil.ico').write_bytes(header+images)
    (BIN/'sigil.png').write_bytes(sprite(60))
def compile_app(lab=False):
    BIN.mkdir(exist_ok=True)
    icon()
    payload=HERE/'resources/ru.zip'
    with zipfile.ZipFile(payload) as z:
        assert not z.testzip()
        assert z.read('files/dfhack-config/init/dfhack.init')==b'ru-local\r\n'
        assert not any(n.lower().endswith(('.exe','.sav','.log','portable.txt')) for n in z.namelist())
    dst=BIN/('Lab.exe' if lab else 'DF-RU-Steam.exe')
    opts=[str(CSC),'/nologo','/utf8output','/optimize+','/platform:x64','/codepage:65001',
          '/r:System.IO.Compression.dll','/r:System.Xaml.dll','/win32icon:bin\\sigil.ico','/out:'+str(dst)]
    for dll in ('WindowsBase','PresentationCore','PresentationFramework'):
        opts.append('/r:'+str(FRAME/'WPF'/(dll+'.dll')))
    for src,key in [('resources/ru.zip','package'), ('Main.xaml','layout'), ('art/gate.png','art'),
                    ('bin/sigil.png','mark'), ('bin/sigil.ico','icon')]:
        opts.append('/resource:'+str(Path(src))+','+key)
    if lab:
        opts += ['/target:exe','/main:FortressRu.Lab','/define:TESTING','tests\\Lab.cs']
    else:
        opts += ['/target:winexe','/main:FortressRu.Program','/win32manifest:app.manifest']
    opts += [str(p.relative_to(HERE)) for p in sorted((HERE/'src').glob('*.cs'))]
    proc=subprocess.run(opts,cwd=HERE)
    if proc.returncode:raise SystemExit(proc.returncode)
    print(dst.name, dst.stat().st_size, hashlib.sha256(dst.read_bytes()).hexdigest())
    return dst
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--tests',action='store_true',help='Compile installation checks for disposable fixtures')
    ap.add_argument('--preview',action='store_true',help='Render the actual XAML to PNG without showing a window')
    ap.add_argument('--output-dir',type=Path,default=RELEASE.parent,help='Directory for the launcher and its checksum')
    args=ap.parse_args()
    RELEASE=args.output_dir.resolve()/RELEASE.name
    binary=compile_app()
    RELEASE.parent.mkdir(parents=True,exist_ok=True)
    if not RELEASE.exists() or RELEASE.read_bytes()!=binary.read_bytes():
        temp=RELEASE.with_suffix('.tmp')
        temp.write_bytes(binary.read_bytes())
        temp.replace(RELEASE)
    checksum=hashlib.sha256(RELEASE.read_bytes()).hexdigest()+'  '+RELEASE.name+'\n'
    RELEASE.with_suffix('.exe.sha256').write_bytes(checksum.encode('ascii'))
    if args.tests or args.preview:
        lab=compile_app(True)
        if args.preview:
            subprocess.run([lab,'preview','sample',str(HERE)],cwd=HERE,check=True)
