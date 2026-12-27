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


def manifest(z):
    entries={}
    for line in z.read('manifest.tsv').decode('utf8').splitlines():
        kind,old,new,length,name=line.split('\t')
        path=PurePosixPath(name)
        assert not path.is_absolute() and '..' not in path.parts and '\\' not in name and ':' not in name
        assert path.parts[0] not in ('save','prefs','user','mods','qa')
        assert path.suffix.lower() not in ('.exe','.sav','.log') and 'ru-screen-test' not in name
        assert kind in ('put','off','patch') and name not in entries
        entries[name]=(kind,old,new,int(length))
    assert len(set(k.casefold() for k in entries))==len(entries)
    assert sorted(z.namelist())==sorted(['manifest.tsv',*['files/'+n for n,e in entries.items() if e[0]!='off']])
    return entries


def patch(before,blob):
    stream=io.BytesIO(blob)
    result=bytearray()
    while stream.tell()<len(blob):
        start,length=struct.unpack('<ii',stream.read(8))
        assert start>=-1 and length>0
        data=stream.read(length) if start==-1 else before[start:start+length]
        assert len(data)==length
        result.extend(data)
    return bytes(result)


def check(originals,archives,exe):
    build=ROOT/'work/build'
    bundle=ROOT/'launcher/resources/ru.zip'
    runtime=ROOT/'work/dfhack-test.zip'
    assert sha(runtime.read_bytes())=='8197508be6d953d569d46a4b67edc468d2f68b8858315136dcf9a4312b20a113'
    with ZipFile(bundle) as z,ZipFile(runtime) as hack:
        current=manifest(z)
        counts=collections.Counter()
        for name,(kind,old,new,size) in current.items():
            counts[kind]+=1
            if kind=='off':
                assert name in ('dfhooks_dfint.dll','dfhooks_dfint.ini') and old==new=='-' and size==0
                continue
            content=z.read('files/'+name)
            if kind=='patch':
                original=(originals/name).read_bytes()
                assert sha(original)==old,name
                content=patch(original,content)
            else:
                assert old=='-'
            assert len(content)==size and sha(content)==new,name
            # The package installs DFHack's loader in front of DF-RU, so
            # dfhooks.dll comes from the pinned runtime, not the standalone build.
            if name in ('dfhooks.dll','dfhooks_dfhack.ini') or name.startswith('hack/') and name not in (
                    'hack/scripts/ru-view.lua','hack/scripts/ru-local.lua'):
                assert hack.read(name)==content,name
                counts['matching runtime files']+=1
            elif (build/name).is_file():
                assert (build/name).read_bytes()==content,name
                counts['matching local files']+=1
            elif name.startswith('dfhack-config/init/'):
                assert content==(b'ru-local\r\n' if name.endswith('/dfhack.init') else b'# DF-RU. No gameplay changes.\r\n')
            else:
                legal={'df-ru/AUTHORS.txt':ROOT/'work/AUTHORS.txt',
                       'df-ru/LICENSE-DF-RU.txt':ROOT/'work/upstream/LICENSE'}
                assert name in legal and legal[name].read_bytes()==content,name
        for file in build.rglob('*'):
            if not file.is_file() or file.suffix=='.log' or file.name.startswith('Обновление-'):continue
            rel=file.relative_to(build)
            if rel.as_posix() not in current:assert file.read_bytes()==(originals/rel).read_bytes(),rel
        print('Reconstructed payload',dict(counts))
        print('Archive SHA-256',sha(bundle.read_bytes()))
    for earlier in archives:
        with ZipFile(earlier) as z:prior=manifest(z)
        shared=prior.keys() & current.keys()
        changed=[k for k in shared if prior[k]!=current[k]]
        print('Compared to',earlier.parent.name,'modified',len(changed),
              'new',len(current.keys()-prior.keys()),'removed',len(prior.keys()-current.keys()))
    if exe:
        data=exe.read_bytes()
        assert data[:2]==b'MZ' and data.count(bundle.read_bytes())==1
        digest,name=exe.with_suffix('.exe.sha256').read_text('utf8').split()
        assert digest.lower()==sha(data) and name==exe.name
        print('Embedded payload and executable checksum verified',digest)


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('english',type=Path)
    args.add_argument('--previous',action='append',default=[],type=Path)
    args.add_argument('--exe',type=Path)
    a=args.parse_args()
    check(a.english,a.previous,a.exe)
