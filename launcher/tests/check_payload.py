"""Read back every patch without touching any game or installation folders."""
import argparse
import collections
import hashlib
import io
import struct
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[2]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(condition,detail):
    if not condition:
        raise ValueError(f'Payload verification failed: {detail}')


def manifest(z):
    entries={}
    for line in z.read('manifest.tsv').decode('utf8').splitlines():
        kind,old,new,length,name=line.split('\t')
        path=PurePosixPath(name)
        require(path.parts and path.as_posix()==name and not path.is_absolute()
                and '..' not in path.parts and '\\' not in name and ':' not in name,name)
        require(path.parts[0].lower() not in ('save','prefs','user','mods','qa'),name)
        require(path.suffix.lower() not in ('.exe','.sav','.log') and 'ru-screen-test' not in name,name)
        require(kind in ('put','off','patch') and name not in entries,name)
        entries[name]=(kind,old,new,int(length))
    require(len(set(k.casefold() for k in entries))==len(entries),'duplicate path')
    expected=['manifest.tsv',*['files/'+n for n,e in entries.items() if e[0]!='off']]
    require(sorted(z.namelist())==sorted(expected),'archive entries differ from manifest')
    return entries


def patch(before,blob):
    stream=io.BytesIO(blob)
    result=bytearray()
    while stream.tell()<len(blob):
        start,length=struct.unpack('<ii',stream.read(8))
        require(start>=-1 and length>0,'invalid patch range')
        data=stream.read(length) if start==-1 else before[start:start+length]
        require(len(data)==length,'incomplete patch block')
        result.extend(data)
    return bytes(result)


def check(originals,archives,exe):
    build=ROOT/'work/build'
    bundle=ROOT/'launcher/resources/ru.zip'
    runtime=ROOT/'work/dfhack-test.zip'
    require(sha(runtime.read_bytes())=='8197508be6d953d569d46a4b67edc468d2f68b8858315136dcf9a4312b20a113',runtime.name)
    with ZipFile(bundle) as z,ZipFile(runtime) as hack:
        current=manifest(z)
        counts=collections.Counter()
        for name,(kind,old,new,size) in current.items():
            counts[kind]+=1
            if kind=='off':
                require(name in ('dfhooks_dfint.dll','dfhooks_dfint.ini') and old==new=='-' and size==0,name)
                continue
            content=z.read('files/'+name)
            if kind=='patch':
                original=(originals/name).read_bytes()
                require(sha(original)==old,'original '+name)
                content=patch(original,content)
            else:
                require(old=='-',name)
            require(len(content)==size and sha(content)==new,name)
            # The package installs DFHack's loader in front of DF-RU, so
            # dfhooks.dll comes from the pinned runtime, not the standalone build.
            if name in ('dfhooks.dll','dfhooks_dfhack.ini') or name.startswith('hack/') and name not in (
                    'hack/scripts/ru-view.lua','hack/scripts/ru-local.lua'):
                require(hack.read(name)==content,name)
                counts['matching runtime files']+=1
            elif (build/name).is_file():
                require((build/name).read_bytes()==content,name)
                counts['matching local files']+=1
            elif name.startswith('dfhack-config/init/'):
                require(content==(b'ru-local\r\n' if name.endswith('/dfhack.init') else b'# DF-RU. No gameplay changes.\r\n'),name)
            else:
                legal={'df-ru/AUTHORS.txt':ROOT/'work/AUTHORS.txt',
                       'df-ru/LICENSE-DF-RU.txt':ROOT/'LICENSE-DF-RU.txt'}
                require(name in legal and legal[name].read_bytes()==content,name)
        for file in build.rglob('*'):
            if not file.is_file() or file.suffix=='.log' or file.name.startswith('Обновление-'):
                continue
            rel=file.relative_to(build)
            if rel.as_posix() not in current:
                require(file.read_bytes()==(originals/rel).read_bytes(),rel)
        print('Reconstructed payload',dict(counts))
        print('Archive SHA-256',sha(bundle.read_bytes()))
    for earlier in archives:
        with ZipFile(earlier) as z:
            prior=manifest(z)
        shared=prior.keys() & current.keys()
        changed=[k for k in shared if prior[k]!=current[k]]
        print('Compared to',earlier.parent.name,'modified',len(changed),
              'new',len(current.keys()-prior.keys()),'removed',len(prior.keys()-current.keys()))
    if exe:
        data=exe.read_bytes()
        require(data[:2]==b'MZ' and data.count(bundle.read_bytes())==1,'embedded archive')
        digest,name=exe.with_suffix('.exe.sha256').read_text('utf8').split()
        require(digest.lower()==sha(data) and name==exe.name,'executable checksum')
        print('Embedded payload and executable checksum verified',digest)


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('english',type=Path)
    args.add_argument('--previous',action='append',default=[],type=Path)
    args.add_argument('--exe',type=Path)
    a=args.parse_args()
    check(a.english,a.previous,a.exe)
