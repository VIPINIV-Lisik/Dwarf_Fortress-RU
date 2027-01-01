"""Offline build. Requires Windows x64, .NET Framework 4.8 and Python 3.10+."""

import argparse
import hashlib
import os
import re
import struct
import subprocess
import zipfile
import zlib
from pathlib import Path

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
    if len(rows)!=30 or any(len(r)!=30 for r in rows):
        raise ValueError('Expected a 30x30 icon')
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
def version_files(folder, output):
    source=(folder/'src/Package.cs').read_text('utf-8-sig')
    releases=re.findall(r'^\s*internal const string Release\s*=\s*"([^"]+)";',source,re.M)
    match=re.fullmatch(r'(\d+)\.(\d+)\.(\d+)(?:-[A-Za-z0-9.-]+)?',releases[0]) if len(releases)==1 else None
    if not match or any(int(part)>65534 for part in match.groups()):
        raise ValueError('Expected one valid Package.Release in src/Package.cs')
    version='.'.join(str(int(part)) for part in match.groups())+'.0'
    template=(folder/'app.manifest').read_text('utf8')
    if template.count('@VERSION@')!=1:
        raise ValueError('Missing or repeated @VERSION@ in app.manifest')
    (output/'app.manifest').write_bytes(template.replace('@VERSION@',version).encode('utf8'))
    (output/'Version.cs').write_bytes((
        'using System.Reflection;\n'
        f'[assembly: AssemblyVersion("{version}")]\n'
        f'[assembly: AssemblyFileVersion("{version}")]\n'
        f'[assembly: AssemblyInformationalVersion("{releases[0]}")]\n').encode('ascii'))

def compile_app(lab=False,roslyn=None):
    BIN.mkdir(exist_ok=True)
    version_files(HERE,BIN)
    icon()
    # WPF resolves a font URI through the assembly's .g.resources stream.
    subprocess.run([FRAME/'MSBuild.exe','resources.proj','/nologo','/verbosity:quiet'],cwd=HERE,check=True)
    payload=HERE/'resources/ru.zip'
    with zipfile.ZipFile(payload) as z:
        bad=z.testzip()
        if bad is not None:
            raise ValueError('Bad package entry: '+bad)
        if z.read('files/dfhack-config/init/dfhack.init')!=b'ru-local\r\n':
            raise ValueError('Unexpected dfhack.init')
        for name in z.namelist():
            if name.lower().endswith(('.exe','.sav','.log','portable.txt')):
                raise ValueError('Unexpected package entry: '+name)
    dst=BIN/('Lab.exe' if lab else 'DF-RU-Steam.exe')
    opts=[str(roslyn.resolve() if roslyn else CSC),'/nologo','/utf8output','/optimize+',
          '/platform:x64','/codepage:65001','/win32icon:bin\\sigil.ico','/out:'+str(dst)]
    if roslyn:
        # Ignore the compiler's local csc.rsp and target the same Framework as WPF.
        opts.extend(['/noconfig','/nostdlib+','/deterministic+'])
        for dll in ('mscorlib','System','System.Core','System.Xml','System.IO.Compression','System.Xaml'):
            opts.append('/r:'+str(FRAME/(dll+'.dll')))
    else:
        opts.extend(['/r:System.IO.Compression.dll','/r:System.Xaml.dll'])
    for dll in ('WindowsBase','PresentationCore','PresentationFramework'):
        opts.append('/r:'+str(FRAME/'WPF'/(dll+'.dll')))
    for src,key in [('resources/ru.zip','package'), ('Main.xaml','layout'), ('art/gate.png','art'),
                    ('bin/sigil.png','mark'), ('bin/sigil.ico','icon'),
                    ('bin/launcher.g.resources',dst.stem+'.g.resources')]:
        opts.append('/resource:'+str(Path(src))+','+key)
    if lab:
        opts += ['/target:exe','/main:FortressRu.Lab','/define:TESTING','tests\\Lab.cs']
    else:
        opts += ['/target:winexe','/main:FortressRu.Program','/win32manifest:bin\\app.manifest']
    opts.append('bin\\Version.cs')
    opts += [str(p.relative_to(HERE)) for p in sorted((HERE/'src').glob('*.cs'))]
    proc=subprocess.run(opts,cwd=HERE)
    if proc.returncode:
        raise SystemExit(proc.returncode)
    print(dst.name, dst.stat().st_size, hashlib.sha256(dst.read_bytes()).hexdigest())
    return dst
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--tests',action='store_true',help='Compile installation checks for disposable fixtures')
    ap.add_argument('--preview',action='store_true',help='Render the actual XAML to PNG without showing a window')
    ap.add_argument('--roslyn',type=Path,help='Path to Roslyn csc.exe for deterministic compilation')
    ap.add_argument('--output-dir',type=Path,default=RELEASE.parent,help='Directory for the launcher and its checksum')
    args=ap.parse_args()
    RELEASE=args.output_dir.resolve()/RELEASE.name
    binary=compile_app(roslyn=args.roslyn)
    RELEASE.parent.mkdir(parents=True,exist_ok=True)
    if not RELEASE.exists() or RELEASE.read_bytes()!=binary.read_bytes():
        temp=RELEASE.with_suffix('.tmp')
        temp.write_bytes(binary.read_bytes())
        temp.replace(RELEASE)
    checksum=hashlib.sha256(RELEASE.read_bytes()).hexdigest()+'  '+RELEASE.name+'\n'
    RELEASE.with_suffix('.exe.sha256').write_bytes(checksum.encode('ascii'))
    if args.tests or args.preview:
        lab=compile_app(True,roslyn=args.roslyn)
        if args.preview:
            subprocess.run([lab,'preview','sample',str(HERE)],cwd=HERE,check=True)
