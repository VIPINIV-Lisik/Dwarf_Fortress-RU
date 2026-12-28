"""Reproduce the 1.1.4 comparison from named screenshots. Run from the project root."""
import collections
import functools
import re
from common import W, REP, dec, enc, read, to_tsv, write
from screens import verify_finished, verify_overlay
from test_grammar import lua_init

lua, _, grammar, handlers = lua_init()
event_log = [['архив', 'кадр', 'строка', 'ID_события', 'оригинал', 'перевод_полностью',
              'сеанс', 'кадр_повтора', 'строка_повтора', 'полное_событие', 'подпись', 'в_кадре', 'сверка']]

plan = REP/'plan114'
archive = W/'screens'
pairs = collections.defaultdict(list)
types = {}
for line in (plan/'06-scenes.tsv').read_text('utf-8-sig').splitlines()[1:]:
    old, tag, method = line.split('\t')
    assert all(s.isalnum() for s in (old, tag))
    assert method in ('пункт', 'сцена', 'рассказ', 'легенды')
    assert old not in types or types[old] == method
    types[old] = method
    if tag not in pairs[old]:
        verify_finished(archive/tag)
        verify_overlay(archive/tag)
        pairs[old].append(tag)

base = [s.split('\t') for s in (REP/'adv114-baseline.tsv').read_text('utf-8-sig').splitlines()]
owners = {}
for file in sorted(plan.glob('0[1-6].tsv')):
    for line in file.read_text('utf-8-sig').splitlines()[1:]:
        r = line.split('\t')
        if r[0].startswith('F'):
            index = int(r[0][1:])
            assert index not in owners and r[6] == base[index-1][6], r[0]
            owners[index] = file.stem
assert len(owners) == len(base) == 3920


@functools.lru_cache(maxsize=6000)
def grid(tag, stem):
    path = archive/tag/(stem+'.txt')
    if not path.is_file():
        return None, []
    header, *rows = read(path).split('\n')
    return header, rows


def show(s):
    # The female glyph is a form feed in a text stream. Keep it in the same row.
    return ''.join(f'<0x{ord(c):02X}>' if ord(c)<32 else c for c in s)


def event_rows(tag, name):
    path = archive/tag/(name+'.txt')
    if not path.is_file():
        return
    for line in read(path).split('\n'):
        r = line.split('\t')
        if len(r) == 7 and r[2] == '12':
            yield r[0], int(r[1]), r[3], r[5].strip(' \r'), r[4]


@functools.lru_cache(None)
def original_events(tag):
    name = 'themeRows' if tag.startswith('play') else 'performList'
    return {(stem,j): (eid,full) for stem,j,eid,_,full in event_rows(tag,name)}


@functools.lru_cache(None)
def glyphs(tag):
    path = archive/tag/'eventGlyphs.txt'
    data = {}
    if path.is_file():
        for line in path.read_text('ascii').splitlines():
            page, pos, event, x, y, cells = line.split('\t')
            key = page, int(pos), event
            assert key not in data and int(y) == 19 + 3*int(pos) and int(x) == 35
            data[key] = bytes.fromhex(cells)
            assert len(data[key]) == 80
    return data


@functools.lru_cache(None)
def observed_events(tag):
    all_ids, visible = set(), collections.defaultdict(list)
    name = 'themeRows' if tag.startswith('stage') else 'performList'
    for _,_,eid,_,_ in event_rows(tag,name):
        all_ids.add(eid)
    if (archive/tag/'eventPages.txt').is_file():
        name = 'eventPages'
    for stem,j,eid,title,full in event_rows(tag,name):
        header, rows = grid(tag,stem)
        y = 19+3*j
        if not header or not header.endswith('dungeonmode/Perform') or y>=len(rows):
            continue
        if j>=(13 if '192 x 67' in header else 12):
            continue
        display = rows[y].strip()
        if not display:
            continue
        # Confirm both the row key and the whole rendered title. A clipped
        # prefix is insufficient. Control codes in snap() become spaces.
        match = display == chr(97+j) + ' ' + title
        if not match and ('\x0b' in title or '\x0c' in title):
            raw = glyphs(tag).get((stem, j, eid))
            expected = enc(chr(97+j) + ' ' + title)
            if (raw is not None and raw[:1] == expected[:1] and raw[1] in (0, 32)
                    and raw[2:len(expected)] == expected[2:]):
                plain = title.replace('\x0b', ' ').replace('\x0c', ' ').rstrip(' ')
                if display == chr(97+j) + ' ' + plain:
                    match = True
                    display = dec(raw[:1] + b' ' + raw[2:len(expected)])
        visible[eid].append((match,tag,stem,y,display,full,title))
        all_ids.add(eid)
    return all_ids,visible


def event(old,stem,y,tags):
    j,r = divmod(y-19,3)
    assert not r
    eid,source = original_events(old)[stem,j]
    expected = dec(handlers[b'event_title'](enc(source)) or enc(source))
    prefix = [old,stem,y,eid,show(source),show(expected)]
    choices,seen = [],[]
    for tag in tags:
        available, visible = observed_events(tag)
        if eid in available:
            seen.append(tag)
        choices.extend(visible.get(eid,[]))
    if choices:
        # A newer matching replay takes precedence over a stale one with
        # the same row number. Session names are listed newest first.
        # A newly generated hero can reuse an event ID for a different
        # foundation or settlement. Confirm the full title before counting.
        def rank(a):
            return (a[5] in (expected,source), a[0], -tags.index(a[1]), a[2]==stem and a[3]==y)
        valid,tag,frame,row,text,full,title = max(choices,key=rank)
        if full not in (expected,source):
            status = 'ID совпал, полная строка другая'
        elif not valid:
            status = 'Текст расходится с меню'
        elif re.search('[a-zA-Z]',title):
            status = 'Латиница в подписи'
        else:
            status = 'Рассказ по ID и тексту'
        event_log.append([*prefix,tag,frame,row,show(full),show(title),show(text),status])
        return [tag,frame,row,show(text),status,eid]
    status = 'В списке вне кадра' if seen else 'Нет события'
    event_log.append([*prefix,','.join(seen or tags),'','','','','',status])
    return [','.join(seen or tags),'','','',status,eid]


def nearest(old,new,shown):
    if shown in new:
        return shown
    src = old.find(shown)
    choices = [(m.start(), m.group().rstrip()) for m in re.finditer(r'\S(?:[^\r\n]*?\S)?(?= {3,}|$)',new)]
    if not choices:
        return ''
    return min(choices,key=lambda x: abs(x[0]-src))[1]


def compare(item):
    _,_,old,stem,focus,y,shown = item
    y = int(y)
    if old not in pairs:
        return ['','','','','Без живого повтора','']
    before,lines = grid(old,stem)
    assert before and before.endswith(focus) and shown in lines[y], (old,stem,y,shown)
    tags = pairs[old]
    if types[old]=='рассказ' and focus=='dungeonmode/Perform':
        return event(old,stem,y,tags)
    for tag in reversed(tags):
        head,current = grid(tag,stem)
        if not head or y>=len(current):
            continue
        if head!=before:
            if types[old]!='легенды' or not (head.startswith('160 x 66  legends/') and focus.startswith('legends/')):
                continue
        value = nearest(lines[y],current[y],shown)
        if shown == value:
            status = 'Сохранено'
        elif not value:
            status = 'Пустая строка'
        elif types[old]=='пункт':
            status = 'Изменилось в том же пункте'
        else:
            status = 'Другая строка той же сцены'
        return [tag,stem,y,show(value),status,'']
    return [','.join(tags),stem,'','','Кадр не совпал','']


report = [['ID','чат','наблюдений','режим','старый_сеанс','кадр','строка','исходное','новый_сеанс',
           'новый_кадр','новая_строка','на_экране','результат','ID_события']]
for i,row in enumerate(base,1):
    count, group, old, stem, focus, y, displayed = row
    report.append([f'F{i:04}',owners[i],count,focus,old,stem,y,show(displayed),*compare(row)])
assert all(len(row)==14 for row in report)
write(plan/'06-comparison.tsv',to_tsv(report))
assert all(len(row)==13 for row in event_log)
write(plan/'06-events.tsv',to_tsv(event_log))
print('Same-scene review of',len(base),'archived fragments',dict(collections.Counter(r[-2] for r in report[1:])))
