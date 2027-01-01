"""Prepare just the original inputs needed by the dictionary builder and Lab.

The Steam installation and its rollback store are read-only sources.
No previously built language package is needed.
"""

import re
import shutil
import zipfile
from pathlib import Path

from common import BASE, BASEHASH, DF, GAMEHASH, INPUTS, W, digest

STAGE = W / 'staging' / 'english'


def prepare_base():
    """Unpack the known upstream release on a clean checkout, never over edits."""
    src = W / 'DF-RU-1.3.0.zip'
    if not src.is_file() or digest(src) != BASEHASH:
        raise ValueError(f'Expected the original DF-RU 1.3.0 archive at {src} (SHA-256 {BASEHASH})')
    if BASE.resolve() != BASE:
        raise ValueError(f'Unexpected link at {BASE}')
    with zipfile.ZipFile(src) as z:
        if not BASE.exists():
            BASE.mkdir()
            z.extractall(BASE)
        expected = set(z.namelist())
        for name in sorted(expected):
            path = BASE / name
            if path.resolve() != path or not path.is_file() or path.read_bytes() != z.read(name):
                raise ValueError(f'Unexpected or missing DF-RU 1.3.0 file: {path}. Preserve local edits and move work/base before rebuilding.')
        extra = {p.relative_to(BASE).as_posix() for p in BASE.rglob('*') if p.is_file()} - expected
        if extra:
            raise ValueError(f'Unexpected file in DF-RU base: {min(extra)}')


def original_hashes():
    """Pinned English data, including the files requiring no patch in the release."""
    files = {'Dwarf Fortress.exe': GAMEHASH}
    for line in (INPUTS / 'originals.tsv').read_text('utf8').splitlines():
        sha, name = line.split('\t')
        if (not name.startswith('data/') or '\\' in name or ':' in name or
                any(part in ('', '.', '..') for part in name.split('/')) or
                name in files or not re.fullmatch('[a-f0-9]{64}', sha)):
            raise ValueError(f'Bad original file entry: {name}')
        files[name] = sha
    if len(files) != 179:
        raise ValueError('Incomplete original file list for DF 53.18')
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
