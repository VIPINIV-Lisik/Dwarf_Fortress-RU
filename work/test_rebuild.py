"""Small offline checks for the clean rebuild, without game originals or a compiler."""

import struct
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from launcher import build, rebuild
from launcher.tests import check_payload


def rejects(error, function, *args):
    try:
        function(*args)
    except error:
        return
    raise AssertionError(f'{function.__name__} accepted invalid input')


def inputs(root):
    for pattern in rebuild.SOURCES + rebuild.LAUNCHER:
        p = root / pattern.replace('**/', '').replace('*', 'sample')
        p.parent.mkdir(parents=True, exist_ok=True)
        p.touch()
    for name in ('work/reports/base-dictionary.txt', 'work/build/df-ru/phrases.txt',
                 'work/screens/page.txt', 'work/upstream/LICENSE', 'launcher/resources/ru.zip'):
        p = root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.touch()
    files = rebuild.sources(root, True)
    assert len(files) == len(rebuild.SOURCES) + len(rebuild.LAUNCHER)
    assert Path('launcher/build.py') not in rebuild.sources(root, False)
    (root / 'LICENSE-DF-RU.txt').unlink()
    rejects(FileNotFoundError, rebuild.sources, root, False)
    pins = root / 'requirements.txt'
    pins.write_text('df-ru-missing-package==0.0\n', 'utf8')
    rejects(ValueError, rebuild.dependencies, pins)


def versions(root):
    source = root / 'src/Package.cs'
    source.parent.mkdir()
    template = root / 'app.manifest'
    template.write_text('<assemblyIdentity version="@VERSION@"/>', 'utf8')
    output = root / 'bin'
    output.mkdir()
    for version in ('2.3.4', '2.3.4-local'):
        source.write_text(f'internal const string Release="{version}";', 'utf8')
        build.version_files(root, output)
        attributes = (output / 'Version.cs').read_text('ascii')
        assert attributes.count('"2.3.4.0"') == 2 and f'"{version}"' in attributes
        assert 'version="2.3.4.0"' in (output / 'app.manifest').read_text('utf8')
    for version in ('2', '2.0.x', '2.0.65535', '1.0.0-'):
        source.write_text(f'internal const string Release="{version}";', 'utf8')
        rejects(ValueError, build.version_files, root, output)
    source.write_text('internal const string Release="2.0.1";', 'utf8')
    template.write_text('<assemblyIdentity version="0.0.0.0"/>', 'utf8')
    rejects(ValueError, build.version_files, root, output)


def matching(root):
    archive = root / 'ru.zip'
    archive.write_bytes(b'package')
    files = {'ru.zip': archive}
    report = {'inputs': {'a': '1'}, 'originals': {'game': '2'}, 'translation': {'b': '3'},
              'artifacts': {'ru.zip': rebuild.sha(archive)}}
    rebuild.compare(report, report)
    for group in report:
        name, = report[group]
        for values in ({}, {name: 'different'}, {**report[group], 'extra': 'new'}):
            rejects(ValueError, rebuild.compare, report, {**report, group: values})
    dest = root / 'output'
    rebuild.export(root / 'first', dest, report, files)
    rebuild.export(root / 'second', dest, report, files)
    assert (dest / 'ru.zip').read_bytes() == archive.read_bytes()
    (dest / 'ru.zip').write_bytes(b'keep me')
    rejects(FileExistsError, rebuild.export, root / 'third', dest, report, files)
    assert (dest / 'ru.zip').read_bytes() == b'keep me'


def payload(root):
    valid = struct.pack('<ii', 1, 2) + struct.pack('<ii', -1, 1) + b'!'
    assert check_payload.patch(b'abc', valid) == b'bc!'
    rejects(ValueError, check_payload.patch, b'abc', valid[:-1])
    rejects(ValueError, check_payload.patch, b'abc', struct.pack('<ii', 1, 3))
    for name in ('save/test', '../test', 'bad.exe'):
        with ZipFile(root / 'bad.zip', 'w') as archive:
            archive.writestr('manifest.tsv', f'put\t-\t-\t0\t{name}\n')
            archive.writestr('files/' + name, b'')
            rejects(ValueError, check_payload.manifest, archive)


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        inputs(folder)
        versions(folder)
        matching(folder)
        payload(folder)
    print('Clean inputs, pin checks, build comparison, safe export and payload guards passed.')
