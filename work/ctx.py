"""Короткие выборки из исходников, словарей и проверок DF-RU. Python 3.10+."""

import argparse
import collections
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

WORK = Path(__file__).resolve().parent
ROOT = WORK.parent
DOCS = ROOT / 'docs'
REPORTS = WORK / 'reports'
TABLES = tuple(f'df-ru/{name}.txt' for name in
               ('dictionary', 'exe_dict', 'phrases', 'wrap', 'short_ui', 'words', 'agree', 'jobitems'))


def clip(text, pos=0, size=150):
    """Keep the hit visible even on a long Lua line or a multi-column row."""
    text = text.replace('\t', '│').replace('\n', ' ').replace('\r', ' ')
    if len(text) <= size:
        return text
    start = min(max(pos - size // 3, 0), len(text) - size)
    return ('…' if start else '') + text[start:start + size] + ('…' if start + size < len(text) else '')


def status():
    src = (ROOT / 'launcher/src/Package.cs').read_text('utf-8-sig')
    version = re.search(r'\bRelease\s*=\s*"([^"]+)"', src)
    print('Версия в исходниках:', version[1] if version else 'не определена')
    try:
        # Count categories in memory. Never print the entire working tree.
        data = subprocess.check_output(
            ['git', 'status', '--porcelain=v1', '-z', '--no-renames', '-unormal'],
            cwd=ROOT, stderr=subprocess.DEVNULL).decode('utf8', errors='replace')
    except (OSError, subprocess.CalledProcessError):
        print('Сводка Git недоступна.')
    else:
        def area(path):
            parts = path.split('/')
            if len(parts) == 1:
                return '.'
            return '/'.join(parts[:2]) if parts[0] == 'work' and len(parts) > 2 else parts[0]
        counts = collections.Counter(area(x[3:]) for x in data.split('\0') if x)
        print('Git, записей:', sum(counts.values()), ' '.join(
            f'{key}={n}' for key, n in counts.most_common(8)))
    state = (DOCS / 'current.md').read_text('utf8').strip()
    print(state if len(state) <= 850 else state[:849] + '…')


def topics():
    for section in (DOCS / 'areas.md').read_text('utf8').split('\n## ')[1:]:
        title, _, body = section.strip().partition('\n')
        yield title.split()[0], title, body


def brief(area, task=None):
    for key, title, body in topics():
        if key == area:
            print('DF-RU ·', title)
            if task:
                print('Цель:', clip(task, size=400))
            print('Ориентиры от work/ (документация от корня):', clip(body, size=310))
            if not task:
                return
            print('Поиск из корня: python -B work/ctx.py find "ключ".')
            print('Меняй только назначенные файлы. Сборку и установку оставь ведущему.')
            print('Отчёт до 5 строк: что изменилось, где, что проверено, что осталось.')
            return
    raise ValueError('Неизвестный раздел. Список разделов — map.')


def sources(path_filter):
    for folder, suffixes in [('work/edits', ('.py', '.tsv')), ('work/adaptation', ('.lua',)),
                             ('launcher/src', ('.cs',))]:
        for p in sorted((ROOT / folder).rglob('*')):
            name = p.relative_to(ROOT).as_posix()
            if p.suffix not in suffixes or path_filter not in name.casefold():
                continue
            if 'inputs' in p.parts and not path_filter:
                continue
            yield name, p.read_text('utf-8-sig').splitlines()
    for folder in (WORK, ROOT / 'launcher'):
        for p in sorted(folder.glob('*.py')):
            name = p.relative_to(ROOT).as_posix()
            if p.name != 'ctx.py' and not p.name.startswith('test_') and path_filter in name.casefold():
                yield name, p.read_text('utf-8-sig').splitlines()


def table_names(available, path_filter):
    # Include the derived name and report tables. Give the primary keys priority.
    extras = sorted(name for name in available if name.startswith('df-ru/adaptation/')
                    and name.endswith('.tsv'))
    for name in (*TABLES, *extras):
        if name in available and path_filter in name.casefold():
            yield name


def tables(source, path_filter):
    from common import dec
    if source == 'package':
        with zipfile.ZipFile(ROOT / 'launcher/resources/ru.zip') as archive:
            available = {name.removeprefix('files/') for name in archive.namelist()}
            for name in table_names(available, path_filter):
                yield name, dec(archive.read('files/' + name)).splitlines()
    else:
        base = REPORTS/'quality-121/v121' if source == '121' else WORK/source
        available = {p.relative_to(base).as_posix() for p in (base/'df-ru').rglob('*') if p.is_file()}
        for name in table_names(available, path_filter):
            yield name, dec((base / name).read_bytes()).splitlines()


def matches(files, term, exact, limit):
    # First prefer whole TSV fields, then partial hits. Count without saving all lines.
    hits = [[], []]
    count = scanned = 0
    needle = term if exact else term.casefold()
    for name, lines in files:
        scanned += 1
        for number, line in enumerate(lines, 1):
            value = line if exact else line.casefold()
            pos = value.find(needle)
            if pos < 0:
                continue
            whole = needle in value.split('\t')
            if exact and not whole:
                continue
            count += 1
            bucket = hits[0 if whole else 1]
            if len(bucket) < limit:
                bucket.append(f'{name}:{number}  {clip(line, pos)}')
    if not scanned:
        print('Нет доступных файлов для этого фильтра.')
        return
    for hit in (hits[0] + hits[1])[:limit]:
        print(hit)
    print(f'Строк найдено {count}, показано {min(count, limit)}.')


def find(a):
    if not a.text:
        raise ValueError('Нужен непустой текст.')
    path = a.path.casefold().replace('\\', '/')
    if a.source == 'package' and not (ROOT / 'launcher/resources/ru.zip').exists():
        print('ru.zip отсутствует. Поиск только в исходниках.')
    elif a.source != 'code':
        print(f'[{a.source}]')
        matches(tables(a.source, path), a.text, a.exact, a.limit)
    if a.source in ('package', 'code'):
        print('[исходники]')
        matches(sources(path), a.text, a.exact, a.limit)


def case(case_id):
    path = REPORTS / 'quality-121/resolved.json'
    data = json.loads(path.read_text('utf8'))
    row = next((r for r in data if r['id'] == case_id.upper()), None)
    if row is None:
        raise ValueError('Нет такого ID в локальном аудите 1.2.1.')
    print(row['id'], row['group'], row['origin'])
    for name, key in [('Вход', 'source'), ('1.2.1', 'v121'), ('Замечание', 'note')]:
        if row.get(key):
            print(name, '·', clip(row[key], size=360))


def check(a):
    from regression import scenarios, run_case
    candidates = [(i, s) for i, s in scenarios()
                  if (str(i) == a.selector if a.selector.isdigit()
                      else a.selector.casefold() in s.casefold())]
    if not candidates:
        raise ValueError('В tests-resume.txt нет подходящей проверки.')
    if not a.run:
        for i, s in candidates[:a.limit]:
            print(i, clip(s))
        print(f'Найдено {len(candidates)}. Выполнить один сценарий: test НОМЕР --run')
        return 0
    if not a.selector.isdigit() or len(candidates) != 1:
        raise ValueError('Для запуска укажи номер одной строки из tests-resume.txt.')
    i, job = candidates[0]
    script = job.split()[0]
    folder = REPORTS / 'ctx'
    folder.mkdir(exist_ok=True, parents=True)
    path = folder / f'{i}-{script[:-3]}.log'
    # Keep one complete log per scenario, even when a new run is interrupted.
    log = tempfile.NamedTemporaryFile(dir=folder, mode='w', encoding='utf8', delete=False)
    pending = Path(log.name)
    try:
        with log:
            code, tail = run_case(job, log)
        pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)
    print(f'{script} · код {code} · {path.relative_to(ROOT).as_posix()}')
    if code:
        for line in tail:
            print(clip(line))
    return code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command')
    commands.add_parser('status', help='состояние рабочей копии (по умолчанию)')
    m = commands.add_parser('map', help='разделы исходников и проверки')
    m.add_argument('area', nargs='?', help='например, legends')
    b = commands.add_parser('brief', help='короткая постановка для отдельного чата или исполнителя')
    b.add_argument('area')
    b.add_argument('task')
    f = commands.add_parser('find', help='найти текст в словарях и исходниках')
    f.add_argument('text')
    f.add_argument('--source', choices=['package', 'code', '121', 'build', 'base'], default='package',
                   help='package ищет в ru.zip и исходниках, остальные только в выбранном источнике')
    f.add_argument('--path', default='', help='часть пути, например log.lua или phrases.txt')
    f.add_argument('--exact', action='store_true', help='полное поле с учётом регистра и пробелов')
    c = commands.add_parser('case', help='один пример из локального аудита 1.2.1')
    c.add_argument('id')
    t = commands.add_parser('test', help='найти проверку или запустить один сценарий')
    t.add_argument('selector', help='часть названия или номер строки в work/tests-resume.txt')
    t.add_argument('--run', action='store_true', help='выполнить один сценарий по номеру')
    for p in (f, t):
        p.add_argument('--limit', type=int, default=4, help='число строк на раздел, от 1 до 20')
    a = parser.parse_args()
    if not 1 <= getattr(a, 'limit', 1) <= 20:
        parser.error('--limit от 1 до 20')
    if a.command == 'map' and a.area:
        brief(a.area)
    elif a.command == 'map':
        for _, name, _ in topics():
            print(name)
    elif a.command == 'brief':
        brief(a.area, a.task)
    elif a.command == 'find':
        find(a)
    elif a.command == 'case':
        case(a.id)
    elif a.command == 'test':
        return check(a)
    else:
        status()


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8')
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        sys.exit('ctx: ' + clip(str(exc), size=230))
