"""Tools for a reversible localization edit. English lookup keys retain original bytes."""

import hashlib
import json
import re
import sys
from pathlib import Path

# Older offline surveys and the local installer checks still import these names here.
import collections as collections
import csv as csv
import shutil as shutil
import zipfile as zipfile

from history_rows import page_file

W = Path(__file__).resolve().parent
sys.path.insert(0, str(W / 'deps'))
ROOT = W.parent
DF = Path(r'C:\Program Files (x86)\Steam\steamapps\common\Dwarf Fortress')
BASE = W / 'base'
INPUTS = W / 'edits' / 'inputs'
RU = BASE / 'df-ru'
S = W / 'source'
BUILD = W / 'build'
TEST = W / 'portable'
REP = W / 'reports'
OUT = ROOT / 'outputs'
PAYLOAD_COMPRESSION = 7
for _d in [S, REP]:
    _d.mkdir(exist_ok=True)
GAMEHASH = 'c96dc70f29d7dbeca8956694c94a59cb82606cb651b33ed235b6145fe4141deb'
BASEHASH = '0a542a131446cf194703a204bbcadea5710561ccf048959b13d77266792c9614'
# Own game font replaces CP866 0xae,0xaf with quotes, uses 0xf2..0xf5 for Ёёоп.
chmap = list(bytes(range(256)).decode('cp866'))
for n, c in zip([174, 175, 196, 242, 243, 244, 245], '«»—Ёёоп'):
    chmap[n] = c
chmap[240] = '\ue0f0'
chmap[241] = '\ue0f1'
mapping = ''.join(chmap)


def dec(b):
    return b.decode('latin1').translate(mapping)


T_ENC = {ord(c): chr(i) for i, c in enumerate(mapping)}


def enc(s):
    if any(ord(c) > 127 and ord(c) not in T_ENC for c in set(s)):
        raise ValueError(f'Cannot display in game font {sorted(set(s) - set(mapping))}')
    b = s.translate(T_ENC).encode('latin1')
    if dec(b) != s:
        raise ValueError('bad encoding')
    return b


def read(p):
    return dec(page_file(p).read_bytes()).replace('\r\n', '\n')


def rows(name, root=BASE):
    return [line.split('\t') for line in read(root / 'df-ru' / (name + '.txt')).splitlines()]


def term_rows(name, columns):
    """Read an ordered TSV with unique keys, without trimming significant spaces."""
    path = W / 'edits' / 'terms' / name
    seen = set()
    for number, line in enumerate(path.read_text('utf-8-sig').splitlines(), 1):
        fields = line.split('\t')
        if len(fields) != columns or not all(fields):
            raise ValueError(f'{path}:{number}: expected {columns} non-empty tab-separated fields')
        key = fields[0]
        if key in seen:
            raise ValueError(f'{path}:{number}: duplicate key {key!r}')
        seen.add(key)
        yield fields


def load_terms(name):
    """Resolve a shared spelling by exact key. Targets must contain literal text."""
    terms = {}
    sources = {}
    for number, (key, value) in enumerate(term_rows(name, 2), 1):
        if value.startswith('@term'):
            match = re.fullmatch(r'@term ([a-z0-9_-]+\.tsv)', value)
            if not match:
                raise ValueError(f'{name}:{number}: bad reference {value!r}')
            target = match[1]
            if target not in sources:
                try:
                    sources[target] = dict(term_rows(target, 2))
                except FileNotFoundError as exc:
                    raise ValueError(f'{name}:{number}: missing table {target}') from exc
            value = sources[target].get(key)
            if not value or value.startswith('@term'):
                raise ValueError(
                    f'{name}:{number}: expected literal translation of {key!r} in {target}'
                )
        terms[key] = value
    return terms


def report_terms(name):
    """Keep the slots understood by reports.lua, allowing case changes and reordering."""
    terms = load_terms(name)
    source = re.compile(r'\{([A-Z])\}')
    target = re.compile(r'\{([A-Z])(?::(?:gen|dat|acc|ins|pre))?\}')
    for number, (key, value) in enumerate(terms.items(), 1):
        if sorted(source.findall(key)) != sorted(target.findall(value)) or re.search(
            r'[{}]', source.sub('', key) + target.sub('', value)
        ):
            raise ValueError(f'{name}:{number}: invalid report slots for {key!r}')
    return terms


def plain(s):
    return re.sub(r'\[/?[A-Z]+[:\w#+*-]*\]|\{[^{}]*\}', '', s)


def digest(p):
    return hashlib.sha256(page_file(p).read_bytes()).hexdigest()


def write(p, s):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(s.encode('utf8'))


def savejson(p, x):
    write(p, json.dumps(x, ensure_ascii=False, indent=2))


def to_tsv(paths):
    return ''.join('\t'.join(map(str, row)) + '\n' for row in paths)


def intext(p):
    return p.suffix in ('.txt', '.lua') and p.name not in (
        'exe_nolang.txt',
        'DFHooks-LICENSE.txt',
        'УСТАНОВКА.txt',
        'Обновление-53.18.txt',
    )


def unpack():
    assert digest(W / 'DF-RU-1.3.0.zip') == BASEHASH
    assert digest(DF / 'Dwarf Fortress.exe') == GAMEHASH
    checked = 0
    for name, oid in json.loads((W / 'github-tree.json').read_text('utf8')).items():
        if name.startswith('translation/'):
            p = BASE / name[12:]
        elif name in ('LICENSE', 'README.md'):
            p = W / 'upstream' / name
        else:
            continue
        b = p.read_bytes()
        assert hashlib.sha1(f'blob {len(b)}\0'.encode() + b).hexdigest() == oid, name
        checked += 1
    print('Git checked', checked)
    n = 0
    for p in BASE.rglob('*'):
        if intext(p):
            assert enc(dec(p.read_bytes())) == p.read_bytes(), p
            write(S / p.relative_to(BASE), read(p))
            n += 1
    print('Font codec roundtrip checks', n)


if __name__ == '__main__':
    unpack()
