"""Rebuild DF-RU twice from clean inputs and export only matching artifacts."""
import argparse
import hashlib
import json
import os
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import zlib

ROOT = Path(__file__).resolve().parents[1]
DEPS = ROOT / 'work/deps'
EXE = 'DF-RU-Steam.exe'
SEEDS = (137, 85499)

# Never copy a previous build, the bundled ru.zip, test captures or reports.
SOURCES = (
    'requirements.txt', 'LICENSE-DF-RU.txt', 'work/AUTHORS.txt',
    'work/DF-RU-1.3.0.zip', 'work/dfhack-test.zip', 'work/overlay-config.json',
    'work/common.py', 'work/originals.py', 'work/localize.py', 'work/runtime.py',
    'work/check_translation.py', 'qa/reviewed.tsv',
    'work/history_rows.py', 'work/beast_forms.py', 'work/case_vocab.py',
    'work/music_lex.py', 'work/manager.py', 'work/omegat_project.py', 'work/compact_lua.py',
    'work/edits/**/*.py', 'work/edits/**/*.tsv', 'work/edits/**/*.txt',
    'work/adaptation/*.lua', 'launcher/rebuild.py', 'launcher/pack.py',
    'launcher/tests/check_payload.py',
)
LAUNCHER = (
    'launcher/build.py', 'launcher/resources.proj', 'launcher/Main.xaml',
    'launcher/app.manifest', 'launcher/art/gate.png', 'launcher/art/tiles.ttf',
    'launcher/src/*.cs',
)


def sources(root, with_launcher):
    files = []
    for pattern in SOURCES + (LAUNCHER if with_launcher else ()):
        found = [p.relative_to(root) for p in root.glob(pattern) if p.is_file()]
        if not found:
            raise FileNotFoundError(f'Missing build input: {pattern}')
        files.extend(found)
    return sorted(files)


def dependencies(requirements):
    """Check the exact pins and the Python marker used in requirements.txt."""
    versions = {}
    for line in requirements.read_text('utf8').splitlines():
        line = line.partition('#')[0].strip()
        if not line:
            continue
        pin, _, marker = line.partition(';')
        if marker.strip() == 'python_version >= "3.12"':
            if sys.version_info < (3, 12):
                continue
        elif marker:
            raise ValueError(f'Unsupported requirement: {line}')
        name, sep, expected = pin.strip().partition('==')
        if not sep or not expected or name in versions:
            raise ValueError(f'Expected a unique version pin: {line}')
        try:
            actual = version(name)
        except PackageNotFoundError:
            actual = 'missing'
        if actual != expected:
            raise ValueError(f'{name} is {actual}, expected {expected}. Check work/deps and requirements.txt.')
        versions[name] = actual
    return versions


def compiler(path):
    if path:
        return path.resolve(strict=True)
    for key in ('ProgramFiles(x86)', 'ProgramFiles'):
        if key in os.environ:
            vs = Path(os.environ[key]) / 'Microsoft Visual Studio/2022'
            for exe in sorted(vs.glob('*/MSBuild/Current/Bin/Roslyn/csc.exe')):
                if exe.is_file():
                    return exe
    raise FileNotFoundError('Specify --roslyn PATH to Roslyn csc.exe or use --package-only.')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot(folder):
    return {p.relative_to(folder).as_posix(): sha(p) for p in folder.rglob('*') if p.is_file()}


def compare(first, second):
    for group in ('inputs', 'originals', 'translation', 'artifacts'):
        a, b = first[group], second[group]
        changed = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
        if changed:
            raise ValueError(f'Different {group} ({len(changed)}): {", ".join(changed[:10])}')


def build(folder, seed, game, compact, roslyn):
    inputs = {}
    for rel in sources(ROOT, bool(roslyn)):
        path = folder / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, path)
        inputs[rel.as_posix()] = sha(path)

    env = dict(os.environ, PYTHONHASHSEED=str(seed), PYTHONPATH=str(DEPS))

    def run(*args):
        subprocess.run([sys.executable, '-B', '-X', 'utf8', *args], cwd=folder, env=env, check=True)

    print(f'Building from {len(inputs)} inputs with PYTHONHASHSEED={seed}', flush=True)
    options = ['--game', game] if game else []
    if compact:
        options.append('--compact-lua')
    run('work/localize.py', *options)
    run('work/check_translation.py', '--build', 'work/build')
    run('launcher/pack.py', 'work/staging/english')
    files = {'ru.zip': folder / 'launcher/resources/ru.zip'}
    check = ['launcher/tests/check_payload.py', 'work/staging/english']
    if roslyn:
        run('launcher/build.py', '--roslyn', roslyn)
        files[EXE] = folder / 'outputs' / EXE
        check.extend(['--exe', files[EXE]])
    run(*check)
    report = {
        'inputs': inputs,
        'originals': snapshot(folder / 'work/staging/english'),
        'translation': snapshot(folder / 'work/build'),
        'artifacts': {name: sha(path) for name, path in files.items()},
    }
    return report, files


def export(folder, destination, report, files):
    folder.mkdir()
    for name, path in files.items():
        shutil.copyfile(path, folder / name)
        digest = report['artifacts'][name]
        if sha(folder / name) != digest:
            raise ValueError(f'Export failed: {name}')
        (folder / (name + '.sha256')).write_bytes(f'{digest}  {name}\n'.encode('ascii'))
    text = json.dumps(report, sort_keys=True, indent=2, ensure_ascii=False)
    (folder / 'build.json').write_bytes((text + '\n').encode('utf8'))
    if destination.exists():
        if not destination.is_dir() or any(
                not (destination / p.name).is_file() or sha(destination / p.name) != sha(p)
                for p in folder.iterdir()):
            raise FileExistsError(f'Choose a new --output-dir to preserve {destination}')
    else:
        folder.rename(destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, help='Steam folder or verified English originals')
    parser.add_argument('--compact-lua', action='store_true')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--roslyn', type=Path, help='Roslyn csc.exe (default: Visual Studio 2022)')
    mode.add_argument('--package-only', action='store_true', help='Verify ru.zip without building the EXE')
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'outputs/DF-RU-reproducible')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Run without -O so dictionary checks remain enabled')
    sys.path.insert(0, str(DEPS))
    tools = {
        'python': sys.version.split()[0], 'implementation': sys.implementation.name,
        'zlib': zlib.ZLIB_RUNTIME_VERSION, 'dependencies': dependencies(ROOT / 'requirements.txt'),
    }
    roslyn = None if args.package_only else compiler(args.roslyn)
    if roslyn:
        tools['roslyn'] = subprocess.check_output([roslyn, '/version'], text=True).strip()
    game = args.game.resolve(strict=True) if args.game else None
    dest = args.output_dir.resolve()
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='df-ru-', dir=dest.parent) as temp:
        tmp = Path(temp)
        first, files = build(tmp / 'first', SEEDS[0], game, args.compact_lua, roslyn)
        second, _ = build(tmp / 'repeat', SEEDS[1], game, args.compact_lua, roslyn)
        compare(first, second)
        first.update(tools=tools, compact_lua=args.compact_lua, seeds=SEEDS)
        export(tmp / 'verified', dest, first, files)
        print(f"Matched {len(first['translation'])} translation files and {', '.join(files)}. Output: {dest}")


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
