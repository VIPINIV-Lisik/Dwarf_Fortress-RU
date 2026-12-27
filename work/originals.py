"""Prepare just the original inputs needed by the dictionary builder and Lab.

The Steam installation and its rollback store are read-only sources. The
previously shipped package, not the current contents of Steam, pins the hashes
of every English file we patch.
"""
from common import BASE, DF, GAMEHASH, ROOT, W, Path, digest, re, shutil, zipfile

STAGE = W / 'staging' / 'english'
PAYLOAD = ROOT / 'launcher' / 'resources' / 'ru.zip'


def original_hashes():
    with zipfile.ZipFile(PAYLOAD) as archive:
        rows = archive.read('manifest.tsv').decode('utf8').splitlines()
    files = {'Dwarf Fortress.exe': GAMEHASH}
    for row in rows:
        kind, sha, _, _, name = row.split('\t')
        if kind != 'patch':
            continue
        if (not name.startswith('data/') or '\\' in name or ':' in name or
                '..' in name.split('/') or not re.fullmatch('[a-f0-9]{64}', sha)):
            raise ValueError(f'Bad original file entry: {name}')
        files[name] = sha
    # A few files in the DF-RU base are identical to the English originals
    # and thus have no entry in the patch manifest.
    for path in (BASE/'data').rglob('*'):
        name = path.relative_to(BASE).as_posix()
        if path.is_file() and name not in files and path.name not in ('ru.lua', 'ru_data.lua'):
            files[name] = digest(path)
    return files


def prepare(game=DF):
    files = original_hashes()
    if STAGE.resolve() != STAGE or STAGE == game.resolve():
        raise ValueError('Expected a separate local staging folder')
    restored = 0
    for name, sha in files.items():
        src, dest = game/name, STAGE/name
        if not src.is_file() or digest(src) != sha:
            src = game/'.df-ru-restore'/'objects'/sha
            if name == 'Dwarf Fortress.exe' or not src.is_file() or digest(src) != sha:
                raise ValueError(f'No verified original for {name} ({sha})')
            restored += 1
        if dest.resolve() != dest or (dest.exists() and dest.stat().st_nlink != 1):
            raise ValueError(f'Unexpected link in local staging folder: {dest}')
        if not dest.is_file() or digest(dest) != sha:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest)
            if digest(dest) != sha:
                raise ValueError(f'Original changed during copy: {name}')
    print(f'Checked {len(files)} English inputs ({restored} from rollback store)')
    return STAGE


if __name__ == '__main__':
    import sys
    print(prepare(Path(sys.argv[1]) if len(sys.argv) > 1 else DF))
