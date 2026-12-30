"""Проверка генератора в отдельной копии исходников. Сама игра не запускается."""
import argparse
from contextlib import nullcontext
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile


PACKAGE = Path(__file__).resolve().parent
PROJECT = PACKAGE.parent
PATCH = PACKAGE / 'legends.patch'
ALIASES = PACKAGE / 'aliases.patch'
COMPAT = ('creature-cases.patch', 'shell-test.patch')
NEW_TESTS = ('test_festivals', 'test_roads')
PREVIOUS = ('test_legend_events', 'test_annals', 'test_legacy_events', 'test_legacy_art',
            'test_legend_artifacts', 'test_legendgrammar')
FIXTURES = {
    'tryWorldBook13': ('lex1p412.txt', 'lex2p39.txt'),
    'tryWorldBook52': ('lex2p25.txt',),
    'tryGenAccess50': ('audit.json', 'status.txt', 'subjects.txt'),
    'tryGenAccess70': ('audit.json', 'status.txt', 'subjects.txt'),
    'enPocket4': ('lex2p8.txt', 'lex9p0.txt'),
    'classicTown2': ('lex2p145.txt', 'lex2p79.txt', 'lex3p41.txt', 'lex3p5.txt', 'lex3p61.txt',
                     'lex3p62.txt', 'lex3p72.txt', 'lex3p79.txt', 'lex3p8.txt'),
}


def snapshot(dest, regression):
    work = PROJECT / 'work'
    out = dest / 'work'
    out.mkdir()
    for path in work.glob('*.py'):
        shutil.copyfile(path, out / path.name)
    for name in ('adaptation', 'build/df-ru', 'build/data', 'deps/lupa'):
        shutil.copytree(work / name, out / name, ignore=shutil.ignore_patterns('__pycache__', '*.log'))
    for name in ('work/tests-resume.txt', 'launcher/pack.py'):
        target = dest / name
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(PROJECT / name, target)
    if regression:
        # Captured Legends pages may be packed in pages.zip. The isolated
        # regression copy still needs just the selected, individual files.
        sys.path.insert(0, str(work))
        try:
            from history_rows import page_file
        finally:
            sys.path.pop(0)
        for folder, files in FIXTURES.items():
            dest_dir = out / 'screens' / folder
            dest_dir.mkdir(parents=True)
            for name in files:
                source = page_file(work / 'screens' / folder / name)
                (dest_dir / name).write_bytes(source.read_bytes())


def companions(dest):
    """Only apply a compatibility fix when the original conflict is present."""
    src = dest / 'work/adaptation'
    english = (src / 'english.lua').read_text('utf8')
    grammar = (src / 'grammar.lua').read_text('utf8')
    items = (src / 'items.lua').read_text('utf8')
    test = (dest / 'work/test_legend_events.py').read_text('utf8')
    names = []
    if ('function G.creature_form(kind)\n    if not kind then return end' in english
            and 'function G.creature_form(name,index)' in grammar):
        names.append('creature-cases.patch')
    if ("molluscs[last] and 'раковины ' or 'панциря '" in items
            and test.count('кольцо из панциря улитки') == 2):
        names.append('shell-test.patch')
    return tuple(names)


def apply_to_copy(dest, path):
    if dest.resolve() != dest or dest == PROJECT or not dest.is_relative_to(PROJECT / 'work/staging'):
        raise SystemExit('Изменения допускаются только в отдельной копии в work/staging.')
    # The original intrigue.lua uses CRLF. Preserve the bytes of its
    # unchanged lines without changing the project's Git configuration.
    prefix = ['git'] + (['-c', 'core.whitespace=cr-at-eol'] if path == ALIASES else []) + ['apply']
    args = ['--whitespace=error-all', '--directory=' + dest.relative_to(PROJECT).as_posix(), str(path)]
    for mode in (['--check'], [], ['--check', '--reverse']):
        subprocess.run(prefix + mode + args, cwd=PROJECT, check=True)


def capture_files(folder):
    return sorted((x for x in folder.iterdir() if x.suffix in ('.txt', '.json')
                   and x.name not in ('errorlog.txt', 'gamelog.txt', 'roadtrace.txt')),
                  key=lambda x: x.name.lower())


def capture_digest(folder):
    digest = hashlib.sha256()
    files = capture_files(folder)
    for path in files:
        if path.resolve() != path or not path.is_file():
            raise SystemExit(f'Ожидался файл внутри снимка — {path}')
        digest.update(path.name.encode('utf8') + b'\0')
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return {'files': len(files), 'sha256': digest.hexdigest()}


def verify_captures(root, captures):
    if not captures or root.resolve() != root:
        raise SystemExit('Нет данных для сверки снимков.')
    for name in captures:
        if not re.fullmatch(r'(?:fit[0-9]+/)?work/screens/[a-zA-Z0-9]+', name):
            raise SystemExit(f'Недопустимый путь к снимку — {name}')
    total = 0
    archive = root / 'captures.zip'
    if archive.is_file() and archive.resolve() == archive:
        # Only read the text snapshots. No archive member is extracted.
        with zipfile.ZipFile(archive) as data:
            groups = {name: [] for name in captures}
            for entry in data.infolist():
                folder, _, file = entry.filename.rpartition('/')
                if folder not in groups or not re.fullmatch(r'[a-zA-Z0-9_-]+\.(?:txt|json)', file):
                    raise SystemExit(f'Неожиданная запись в архиве — {entry.filename}')
                groups[folder].append((file, entry))
            for folder, records in groups.items():
                saved = captures[folder]
                if not records or len(records) != saved['files']:
                    raise SystemExit(f'Изменилось число файлов — {folder}')
                signature = hashlib.sha256()
                for file, entry in sorted(records, key=lambda x: x[0].lower()):
                    signature.update(file.encode('utf8') + b'\0')
                    signature.update(hashlib.sha256(data.read(entry)).digest())
                if signature.hexdigest() != saved['sha256']:
                    raise SystemExit(f'Снимок изменился — {folder}')
                total += len(records)
        return total
    for name, saved in captures.items():
        folder = root / name
        if folder.resolve() != folder or not folder.is_dir():
            raise SystemExit(f'Локальный снимок недоступен — {name}')
        if not saved.get('files') or capture_digest(folder) != saved:
            raise SystemExit(f'Снимок изменился — {name}')
        total += saved['files']
    return total


def check(regression, keep=False, evidence=False, audit=False, aliases=False):
    if not __debug__:
        raise SystemExit('Для проверок не отключайте assert.')
    meta = json.loads((PACKAGE / 'checks.json').read_text('utf8'))
    digest = hashlib.sha256(PATCH.read_bytes()).hexdigest()
    if digest != meta['patch_sha256']:
        raise SystemExit('Патч отличается от проверенного. Сверьте контрольную сумму.')
    if aliases or evidence or audit:
        if hashlib.sha256(ALIASES.read_bytes()).hexdigest() != meta['aliases']['patch_sha256']:
            raise SystemExit('Изменился файл aliases.patch.')
    for name in COMPAT:
        if hashlib.sha256((PACKAGE / name).read_bytes()).hexdigest() != meta['compat_sha256'][name]:
            raise SystemExit(f'Файл изменился — {name}')
    stage = PROJECT / 'work/staging'
    if stage.resolve() != stage:
        raise SystemExit('Ожидался обычный каталог work/staging внутри проекта.')
    if evidence or audit:
        root = stage / 'ru_festivals'
        archive = root / 'captures.zip'
        if audit and not archive.is_file():
            raise SystemExit('Для пересчёта нужен локальный архив captures.zip.')
        if archive.is_file() and 'archive' in meta:
            if archive.resolve() != archive or archive.stat().st_size != meta['archive']['size_bytes']:
                raise SystemExit('Изменился путь или размер архива снимков.')
            with archive.open('rb') as f:
                checksum = hashlib.sha256()
                for block in iter(lambda: f.read(1024 * 1024), b''):
                    checksum.update(block)
            if checksum.hexdigest() != meta['archive']['sha256']:
                raise SystemExit('Изменилась контрольная сумма архива снимков.')
        try:
            count = verify_captures(root, meta['captures'])
        except zipfile.BadZipFile as err:
            raise SystemExit('Локальный архив снимков повреждён.') from err
        assert count == meta['capture_files']
        print(f'Контрольные суммы совпали. Проверено файлов — {count}.', flush=True)
        if audit:
            from audit import audit as recount, audit_aliases
            result = recount(archive, meta)
            print(f"Пересчёт завершён. Событий — {result['distinct']}, упоминаний — {result['mentions']}, "
                  f"ссылок — {result['links']}.")
            extra = audit_aliases(archive, meta['aliases'])
            print(f"Отдельная проверка вымышленных имён. Личностей — {extra['identities']}, "
                  f"упоминаний — {extra['changed']}, ссылок — {extra['links']}.")
        if not (regression or keep or aliases):
            return
    stage.mkdir(exist_ok=True)
    env = os.environ.copy()
    env.pop('PYTHONOPTIMIZE', None)
    env.update(DF_RU_TEST_BUILT_LUA='1', PYTHONIOENCODING='utf8')
    directory = (nullcontext(tempfile.mkdtemp(prefix='legends-', dir=stage)) if keep
                 else tempfile.TemporaryDirectory(prefix='legends-', dir=stage))
    with directory as local:
        dest = Path(local).resolve()
        assert dest.parent == stage
        if keep:
            print(f'Копия проекта сохранится в {dest}', flush=True)
        snapshot(dest, regression)
        # DF-RU 1.1.5 already ships both patches. Test the current sources
        # without overwriting later edits with the archived versions.
        if not (dest / 'work/adaptation/festivals.lua').is_file():
            apply_to_copy(dest, PATCH)
        fixes = companions(dest)
        for name in fixes:
            print(f'Поправка для этой копии — {name}', flush=True)
            apply_to_copy(dest, PACKAGE / name)
        assert not companions(dest)
        if aliases and not (dest / 'work/test_cover_names.py').is_file():
            apply_to_copy(dest, ALIASES)
        python = [sys.executable, '-B', '-X', 'utf8']
        compile_scripts = """
import sys
sys.path.insert(0, 'work')
from localize import game_scripts
from common import BUILD
for path, code in game_scripts().items():
    assert path.resolve().is_relative_to(BUILD)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(code)
"""
        subprocess.run(python + ['-c', compile_scripts], cwd=dest, env=env, check=True)
        tests = NEW_TESTS + (PREVIOUS if regression else ())
        if aliases:
            tests += ('test_cover_names',)
        if (dest / 'work/test_creature_cases.py').is_file():
            tests += ('test_creature_cases',)
        for name in tests:
            subprocess.run(python + ['work/' + name + '.py'], cwd=dest, env=env, check=True)
    print(f'Наборов проверено — {len(tests)}.')
    if not keep:
        print('Временная копия удалена.')


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--regression', action='store_true', help='Включить шесть прежних тестов «Легенд».')
    args.add_argument('--keep', action='store_true', help='Оставить проверенные исходники и игровые скрипты в work/staging.')
    args.add_argument('--evidence', action='store_true', help='Сверить контрольные суммы локальных снимков игры.')
    args.add_argument('--audit', action='store_true', help='Сверить снимки и пересчитать результаты на обоих разрешениях.')
    args.add_argument('--aliases', action='store_true', help='Добавить проверку вымышленных имён и заговоров.')
    options = args.parse_args()
    check(options.regression, options.keep, options.evidence, options.audit, options.aliases)
