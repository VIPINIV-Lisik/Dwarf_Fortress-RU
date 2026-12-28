"""Пересчитать результаты сравнения по снимкам, не запуская Lua или игру."""
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
from itertools import groupby
import json
import re
import zipfile


def check_bounds(row, state, width, grid, tag):
    if not row[8]:
        return
    x, y = int(row[0]), int(row[1])
    if not state:
        state[:] = [y, 4 if x == 4 else 0, -1, 0]
    start, indent, prev, right = state
    limit = min(grid - 2, width + (indent if y == start else 0))
    assert x >= 0 and y >= prev and (prev != y or right <= x), (tag, x, y)
    state[2:] = [y, x + len(row[8])]
    assert state[3] <= limit, (tag, x, y, limit)


def page(tag, data, widths, signature):
    """Compare the original and both new grids, one word slot at a time."""
    stats = Counter(pages=1, reflowed=int(data[1] != data[2]))
    previous, current, wide = map(BytesIO, data)
    title = previous.readline()
    assert title == current.readline() == wide.readline(), (tag, 'заголовок')
    signature.update(title)
    changes = {}
    before, after = [], []
    states = [[], []]

    def finish():
        if not (before or after):
            return
        assert before and after, (tag, 'пропал абзац')
        stats['paragraphs'] += 1
        left = b' '.join(x[8] for x in before)
        right = b' '.join(x[8] for x in after)
        if left != right:
            n = stats['paragraphs']
            assert Counter(re.findall(rb'\d+', left)) == Counter(re.findall(rb'\d+', right)), (tag, n, 'числа')
            links = [(k, i) for (ref, k, i), _ in groupby(after, lambda x: x[5:8]) if ref != b'-1']
            changes[n] = links
            stats['links'] += len(links)
            stats['changed'] += 1
        before.clear()
        after.clear()
        for state in states:
            state.clear()

    for old, new, larger in zip(previous, current, wide, strict=True):
        a, b, c = (line.rstrip(b'\n').split(b'\t', 8) for line in (old, new, larger))
        stats['slots'] += 1
        assert len(a) == len(b) == len(c) == 9, tag
        assert a[2:8] == b[2:8] == c[2:8], (tag, stats['slots'], 'признаки слова или цель ссылки')
        assert b[8] == c[8], (tag, stats['slots'], 'текст зависит от ширины')
        signature.update(new.split(b'\t', 2)[2])
        if b'1' in b[2:4]:
            finish()
        if a[8]:
            before.append(a)
        if b[8]:
            after.append(b)
        check_bounds(b, states[0], widths[0], 160, tag)
        check_bounds(c, states[1], widths[1], 192, tag)
    finish()
    return stats, changes


def expected_pages(raw):
    """Derive the affected pages from the game records, before looking at the text."""
    names, programs, objects, events = {}, {}, {}, []
    for line in raw.split(b'\n'):
        if not line:
            continue
        row = line.split(b'\t')
        if row[0] == b'I':
            names[row[1], row[3]] = f'lex{int(row[1])}p{int(row[2])}.txt'
        elif row[0] == b'S':
            programs[tuple(row[1:4])] = row[4].decode('ascii')
        elif row[0] == b'C':
            objects[row[1]] = row[2].decode('ascii')
        elif row[0] in (b'D', b'E'):
            events.append(row)
    by_page = defaultdict(list)
    ids = set()
    for row in events:
        assert row[2] not in ids, row[2]
        ids.add(row[2])
        if row[0] == b'D':
            owners = list(zip((b'7', b'7', b'2', b'2'), row[5:9]))
            kind = objects[row[9]]
        else:
            owners = [(b'7', row[5]), (b'2', row[6])]
            if row[9]:
                owners.extend((b'1', ident) for ident in row[9].split(b','))
            kind = programs[row[5], row[7], row[8]]
        assert len(owners) == len(set(owners)), row[2]
        for owner in owners:
            by_page[names[owner]].append((row, kind))
    return dict(by_page)


def check_targets(row, links, tag):
    if row[0] == b'D':
        assert links == [(b'6', row[5]), (b'6', row[6]), (b'1', row[7]), (b'1', row[8])], tag
    else:
        assert set(links[:2]) == {(b'6', row[5]), (b'1', row[6])}, tag
        if row[1] == b'COMPETITION':
            assert all(t == b'0' and v in row[9].split(b',') for t, v in links[2:]), tag


def audit(archive, meta, selection=()):
    totals, events, by_event, by_type = Counter(), {}, Counter(), Counter()
    expected, actual, worlds = set(), set(), {}
    with zipfile.ZipFile(archive) as data:
        files = defaultdict(set)
        for path in data.namelist():
            folder, _, name = path.rpartition('/')
            if re.fullmatch(r'lex\d+p\d+\.txt', name):
                files[folder + '/'].add(name)
        for item in meta['corpus']:
            label = item['dataset']
            if selection and label not in selection:
                continue
            key = {'legacy': 'classic', 'classic': 'town'}.get(label, label)
            dirs = ['work/screens/' + prefix + key + '/' for prefix in ('prior', 'main', 'broad')]
            world = item['world_sha256']
            names = files[dirs[0]]
            assert names == files[dirs[1]] == files[dirs[2]] and names, label
            for folder, width in zip(dirs, (1280, 1280, 1920)):
                saved = json.loads(data.read(folder + 'preserved.json'))
                assert (saved['world_sha256'], saved['width']) == (world, width), folder
            raw = data.read(dirs[0] + 'civic.txt')
            assert all(data.read(d + 'civic.txt') == raw for d in dirs[1:]), label
            assert worlds.setdefault(world, sha256(raw).digest()) == sha256(raw).digest(), label
            plan = expected_pages(raw)
            expected.update((world, name) for name in plan)
            widths = [dict(re.findall(rb'leg (lex\d+p\d+) \d+ width (\d+)', data.read(d + 'status.txt')))
                      for d in dirs[1:]]
            sign = sha256()
            observed, kinds = Counter(), Counter()
            for name in sorted(names):
                tag = label + '/' + name
                assert (world, name) not in actual and name in plan, tag
                actual.add((world, name))
                sign.update(name.encode('ascii') + b'\0')
                paths = [data.read(d + name) for d in dirs]
                limits = [int(w[name[:-4].encode('ascii')]) for w in widths]
                stats, changes = page(tag, paths, limits, sign)
                assert stats['changed'] == len(plan[name]), (tag, len(plan[name]), stats)
                stats['mentions'] = len(plan[name])
                observed.update(stats)
                for (n, links), (row, kind) in zip(changes.items(), plan[name], strict=True):
                    check_targets(row, links, (tag, n, row[2]))
                    event = row[1].decode('ascii')
                    by_event[event] += 1
                    kinds[kind] += 1
                    label_pair = (event, kind)
                    assert events.setdefault((world, row[2]), label_pair) == label_pair, tag
            assert sign.hexdigest() == item['text_and_flags_sha256'], label
            assert kinds == item['by_type'], label
            for field, value in observed.items():
                target = 'rewrapped_pages' if field == 'reflowed' else field
                assert item[target] == value, (label, field, value, item[target])
            by_type.update(kinds)
            totals.update(observed)
            print(f"{label} — {observed['pages']} стр., {observed['changed']} упоминаний.", flush=True)
    totals['distinct'] = len(events)
    totals['unrelated_unchanged'] = totals['paragraphs'] - totals['changed']
    if not selection:
        assert len(worlds) == meta['worlds'] and actual == expected
        assert by_event == meta['mentions_by_event']
        assert Counter(t for t, _ in events.values()) == meta['by_event']
        assert by_type == {key: pair['mentions'] for key, pair in meta['types'].items()}
        assert Counter(k for _, k in events.values()) == {key: pair['distinct'] for key, pair in meta['types'].items()}
        for name, value in totals.items():
            assert meta['per_resolution'][name] == value, (name, value)
    return dict(totals)


def alias_events(raw):
    masks, events = {}, {}
    for line in raw.split(b'\n'):
        values = line.split(b'\t')
        if values[0] == b'id':
            masks[values[1]] = values
        if values[0] == b'event':
            events[values[2]] = (values[1], dict(x.split(b'=', 1) for x in values[3].split(b';')))
    return masks, events


def audit_aliases(archive, report):
    """Check the separate plot sample against the game's identity and participant IDs."""
    totals, kinds = Counter(), Counter()
    seen, identities = set(), set()
    with zipfile.ZipFile(archive) as data:
        for record in report['corpus']:
            dirs = ['work/screens/' + record[k] + '/' for k in ('controls', 'narrow', 'wide')]
            world = record['world_sha256']
            raw = data.read(dirs[0] + 'aliases.txt')
            masks, events = alias_events(raw)
            names = defaultdict(dict)
            for item in record['paragraphs_checked']:
                folder = names[item['page'] + '.txt']
                assert item['paragraph'] not in folder
                folder[item['paragraph']] = item
            for d, width in zip(dirs, (1280, 1280, 1920)):
                saved = json.loads(data.read(d + 'preserved.json'))
                assert (saved['world_sha256'], saved['width']) == (world, width), d
                assert data.read(d + 'aliases.txt') == raw
                pages = {f[len(d):] for f in data.namelist() if f.startswith(d) and
                         re.fullmatch(r'lex\d+p\d+\.txt', f[len(d):])}
                assert names.keys() == pages, d
            widths = [dict(re.findall(rb'leg (lex\d+p\d+) \d+ width (\d+)', data.read(d + 'status.txt')))
                      for d in dirs[1:]]
            sign, counted = sha256(), Counter()
            for name in sorted(names):
                sign.update(name.encode('ascii') + b'\0')
                limits = [int(w[name[:-4].encode('ascii')]) for w in widths]
                stats, changes = page(dirs[1] + name, [data.read(d + name) for d in dirs], limits, sign)
                counted.update(stats)
                assert changes.keys() == names[name].keys(), (name, 'набор изменённых абзацев')
                for pos, links in changes.items():
                    item = names[name][pos]
                    mask = item['mask'].encode('ascii')
                    event = item['event'].encode('ascii')
                    owner = item['owner'].encode('ascii')
                    kind, facts = events[event]
                    if kind == b'HFS_FORMED_REPUTATION_RELATIONSHIP':
                        assert facts[b'rep1'] == b'27' and facts[b'rep2'] == b'5'
                        key = 'friend'
                        ids = (b'histfig1', b'histfig2', b'identity1', b'identity2')
                    else:
                        key = {b'FAILED_INTRIGUE_CORRUPTION': 'attempt',
                               b'HFS_FORMED_INTRIGUE_RELATIONSHIP': 'recruited'}[kind]
                        ids = (b'corruptor_hf', b'target_hf', b'corruptor_identity', b'target_identity')
                    a, b, x, y = (facts[k] for k in ids)
                    assert (x, y) in ((mask, b'-1'), (b'-1', mask))
                    assert masks[mask][3] == owner == (a if mask == x else b)
                    assert masks[mask][6].decode() == item['sex'] and masks[mask][15].decode() == item['job']
                    assert masks[mask][12:15] == [b'', b'-1', b'3']
                    assert links[:2] == [(b'0', a), (b'0', b)] and (b'1', facts[b'site']) in links
                    assert len(links) == item['links'] and key == item['type']
                    identities.add((world, mask))
                    seen.add((world, event))
                    kinds[key] += 1
            assert sign.hexdigest() == record['text_and_flags_sha256']
            for field, number in counted.items():
                assert number == record[field], (record['dataset'], field, number)
            totals.update(counted)
    totals['distinct'] = len(seen)
    totals['identities'] = len(identities)
    totals['unrelated_unchanged'] = totals['paragraphs'] - totals['changed']
    assert dict(totals) == report['per_resolution'] and kinds == report['by_event']
    return dict(totals)
