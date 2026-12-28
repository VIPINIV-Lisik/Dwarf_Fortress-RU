"""Assemble a redistributable overlay from the translator's local build.
Only needed by maintainers refreshing the bundled payload. build.py works offline.
"""
from pathlib import Path
import argparse, hashlib, io, struct, sys, zipfile

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
WORK = PROJECT / 'work'
sys.path.insert(0, str(WORK))
from runtime import runtime_file

GAME = 'c96dc70f29d7dbeca8956694c94a59cb82606cb651b33ed235b6145fe4141deb'
HACK = '8197508be6d953d569d46a4b67edc468d2f68b8858315136dcf9a4312b20a113'
HOOK = '18318e68438886e66de405152aa7db2a0c725d11cf60a5489c0caadda79db56c'
def sha(blob):
    return hashlib.sha256(blob).hexdigest()

def changes(old, new):
    # Copy runs of unchanged lines by offset from the owner's original file.
    # A negative offset introduces the new language data for a changed run.
    source = {}
    pos = 0
    for line in old.splitlines(keepends=True):
        source.setdefault(line, pos)
        pos += len(line)
    chunks = []
    pos = 0
    for line in new.splitlines(keepends=True):
        start = pos if old[pos:pos+len(line)] == line else source.get(line, -1)
        if chunks and ((start == -1 and chunks[-1][0] == -1) or
                       (start >= 0 and chunks[-1][0]>=0 and chunks[-1][0]+chunks[-1][1] == start)):
            chunks[-1][1] += len(line)
            if start == -1:
                chunks[-1][2].extend(line)
        else:
            chunks.append([start, len(line), bytearray(line if start == -1 else b'')])
        if start >= 0:
            pos = start+len(line)
    assert b''.join(old[a:a+b] if a >= 0 else c for a,b,c in chunks) == new
    return b''.join(struct.pack('<ii', a, b) + c for a,b,c in chunks)

def zipfile_data(z, name, payload):
    item = zipfile.ZipInfo(name, (2026,1,1,0,0,0))
    item.create_system = 0
    item.compress_type = zipfile.ZIP_DEFLATED
    z.writestr(item, payload, compresslevel=7)

def make(game):
    from originals import original_hashes
    for name, expected in original_hashes().items():
        if not (game/name).is_file() or sha((game/name).read_bytes()) != expected:
            raise ValueError(f'Expected an English original for {name}. Run work/originals.py and use work/staging/english.')
    source = WORK / 'build'
    runtime = WORK / 'dfhack-test.zip'
    assert sha((game/'Dwarf Fortress.exe').read_bytes()) == GAME
    assert sha(runtime.read_bytes()) == HACK
    assert sha((source/'dfhooks_dfru.dll').read_bytes()) == HOOK
    payload, entries = {}, {}
    def add(name, data, kind='put', original='-'):
        assert name not in entries and '\\' not in name and '..' not in name
        assert name.split('/')[0] in ('data','df-ru','hack','dfhack-config','dfhooks_dfhack.ini',
            'dfhooks.dll','dfhooks_dfru.dll','dfhooks_dfint.dll','dfhooks_dfint.ini')
        assert not name.lower().endswith(('.exe','.sav','.log')) and 'ru-screen-test' not in name
        if kind == 'off':
            entries[name] = ('off','-','-',0)
            return
        if kind == 'patch':
            if data == original:
                return
            payload[name] = changes(original, data)
            original = sha(original)
        else:
            payload[name] = data
        entries[name] = (kind, original, sha(data), len(data))

    for f in source.rglob('*'):
        if not f.is_file() or f.name.startswith('Обновление-') or f.suffix=='.log':
            continue
        name = f.relative_to(source).as_posix()
        if name.startswith('data/'):
            if (game/name).is_file():
                add(name,f.read_bytes(),'patch',(game/name).read_bytes())
            else:
                assert name in ('data/vanilla/vanilla_procedural/scripts/generators/ru.lua',
                                'data/vanilla/vanilla_procedural/scripts/generators/ru_data.lua')
                add(name,f.read_bytes())
        elif (name.startswith('df-ru/') or name in ('dfhooks_dfru.dll','dfhack-config/overlay.json',
              'hack/scripts/ru-view.lua','hack/scripts/ru-local.lua')) and name not in ('df-ru/AUTHORS.txt','df-ru/LICENSE-DF-RU.txt'):
            add(name,f.read_bytes())
    with zipfile.ZipFile(runtime) as z:
        for i in z.infolist():
            if not i.is_dir() and runtime_file(i.filename):
                assert i.filename.split('/')[0] in ('hack','dfhooks.dll','dfhooks_dfhack.ini')
                add(i.filename,z.read(i))
    for k in ('dfhack','default.dfhack','default.onLoad','default.onMapLoad'):
        add('dfhack-config/init/'+k+'.init',b'ru-local\r\n' if k=='dfhack' else b'# DF-RU. No gameplay changes.\r\n')
    add('df-ru/LICENSE-DF-RU.txt',(WORK/'upstream/LICENSE').read_bytes())
    add('df-ru/AUTHORS.txt',(WORK/'AUTHORS.txt').read_bytes())
    for name in ('dfhooks_dfint.dll','dfhooks_dfint.ini'):
        add(name,None,'off')
    assert all(x in entries for x in ('hack/dfhack.dll','df-ru/phrases.txt',
        'df-ru/adaptation/chapters.lua','df-ru/adaptation/chronicle.lua','df-ru/adaptation/annals.lua',
        'df-ru/adaptation/long_history.lua','df-ru/adaptation/intrigue.lua',
        'df-ru/adaptation/english.lua','df-ru/adaptation/bestiary.lua','df-ru/adaptation/inscriptions.lua',
        'df-ru/adaptation/encounters.lua','df-ru/adaptation/aim.lua','df-ru/adaptation/sheets.lua',
        'df-ru/adaptation/inventory.lua','df-ru/adaptation/conversation.lua','df-ru/adaptation/tasks.lua',
        'df-ru/adaptation/battles.lua','df-ru/adaptation/incidents.lua','df-ru/adaptation/manuscripts.lua',
        'df-ru/adaptation/festivals.lua','df-ru/adaptation/festival_stories.lua',
        'df-ru/adaptation/roads.lua',
        'df-ru/adaptation/log.lua','df-ru/adaptation/help.lua','df-ru/adaptation/field.lua',
        'df-ru/adaptation/orders.lua','df-ru/adaptation/roster.lua','df-ru/adaptation/venues.lua',
        'df-ru/adaptation/harvest.lua','df-ru/adaptation/gemstones.lua','df-ru/adaptation/pack.lua',
        'df-ru/adaptation/arena_gear.lua','df-ru/adaptation/arena_options.lua','df-ru/adaptation/title_options.lua',
        'df-ru/adaptation/notification_settings.lua','df-ru/adaptation/placement.lua','df-ru/adaptation/uniform.lua',
        'df-ru/adaptation/reports.tsv','df-ru/adaptation/fortress.lua',
        'df-ru/adaptation/winter.lua',
        'df-ru/adaptation/wayfarer.lua',
        'df-ru/adaptation/legend_terms.tsv','df-ru/adaptation/name_roots.tsv',
        'hack/scripts/ru-local.lua','hack/scripts/ru-view.lua','dfhooks.dll'))
    blob = io.BytesIO()
    with zipfile.ZipFile(blob,'w') as z:
        manifest = '\n'.join('\t'.join(map(str, (*entries[k], k))) for k in sorted(entries))+'\n'
        zipfile_data(z,'manifest.tsv',manifest.encode())
        for k in sorted(payload):
            zipfile_data(z,'files/'+k,payload[k])
    with zipfile.ZipFile(blob) as z:
        assert not z.testzip()
    dest = HERE / 'resources/ru.zip'
    dest.parent.mkdir(exist_ok=True)
    temp=dest.with_suffix('.tmp')
    temp.write_bytes(blob.getvalue())
    temp.replace(dest)
    print('Payload:',len(payload),'files,',sum(t[0]=='patch' for t in entries.values()),'patches,',dest.stat().st_size,'bytes',sha(blob.getvalue()))

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    make(parser.parse_args().game.resolve(strict=True))
