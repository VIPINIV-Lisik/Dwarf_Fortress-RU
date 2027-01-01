"""Verify Russian forms, name components and Russian queries in the Name Creator."""
import json
import sys

from common import BUILD, W, digest, enc, read, rows
from hd_capture import PROFILES, instructions, verify_profile
from test_hd_labels import grid

TAGS = ('Сущ. в ед. числе', 'Сущ. во мн. числе', 'Прилагательное', 'Префикс',
        'Инфинитив', 'Глагол, 3-е лицо', 'Прошедшее время', 'Причастие', 'Название действия')
TABS = ('Первая часть', 'Вторая часть', '1-е прилагательное', '2-е прилагательное',
        'Через дефис', 'Главное слово', 'Род. падеж')
QUERIES = {'horn': 'РОГ', 'ice': 'лёд', 'icePlain': 'ЛЕД', 'ancient': 'древний',
           'empty': 'ъъъъ', 'clear': ''}


def forms():
    pairs = [line.split('\t') for line in read(BUILD/'df-ru/adaptation/names.tsv').splitlines() if line]
    words = {(int(row[0]), int(row[1])):row[2] for row in pairs}
    assert len(words) == len(pairs) == 7618
    verbs = [i for i, t in words if t == 4]
    assert len(verbs) == 698
    for i in verbs:
        word = words[i, 4].removeprefix('не ').split()[0]
        assert word.endswith(('ть', 'ти', 'чь', 'ся', 'сь')), (i, word)
        assert all((i, j) in words for j in range(4, 9))
    assert words[27, 4] == 'печь' and words[27, 5] == 'печёт'
    assert words[37, 7] == 'несомый' and words[562, 7] == 'гнездящийся'
    assert words[27, 7] == 'испечённый'
    for file in ('dictionary', 'exe_dict'):
        values = dict(rows(file, BUILD))
        for label, place in [('Present (1st)', 4), ('Present (3rd)', 5),
                             ('Past Participle', 7), ('Present Participle', 8)]:
            assert values[label] == TAGS[place], (file, label, values[label])
    overlay = read(BUILD/'hack/scripts/ru-view.lua')
    for pos, tag in enumerate(TAGS):
        assert f"[{pos}]='{tag}'" in overlay
    print(len(verbs), 'verb groups, both dictionaries and the visible grammar column agree')
    return words


def badge_button(profile):
    """Find the crown icon on the manager row of this exact layout."""
    _, _, w, h, _, _ = PROFILES[profile]
    reference = W/'screens'/('hdSymbols1'+profile)
    verify_profile(reference, profile)
    icon = [[str(141141+44*j+i) for i in range(4)] for j in range(3)]
    frame = grid(reference/'adminEdge.txt', w,h)
    rows = read(reference/'admin.txt').splitlines()[1:]
    y, = [i for i, row in enumerate(rows) if row.strip().startswith('Управляющий ')]
    x, = [i for i in range(w-3) if [r[i:i+4] for r in frame[y-1:y+2]] == icon]
    assert 0 < x < w-4 and y == 24
    print(profile, 'manager badge icon', x, x+3, y)
    return x+1, y


def plan(case, profile):
    assert case == 'names'
    world, start = instructions('Fort', profile == 'Q')
    x = PROFILES[profile][2]//2-10
    steps = ['wait 36'] + start[start.index('snap main'):start.index('snap rFort')+1]
    steps += ['savecheck region1 50', 'key D_NOBLES', 'wait 30', 'closehelp', 'wait 30',
              'snap admin', f'click {x} 24', 'until dwarfmode/Info/ADMINISTRATORS/Symbols 120',
              'wait 30', 'snap badges', 'click 16 13',
              'wait 28', 'snap badgeSelect', 'key LEAVESCREEN', 'wait 32',
              'snap nameNew', 'game nameCreator name_creator', 'wordsel nameWords']
    for i in range(len(TABS)):
        steps += [f'click 12 {10+3*i}', 'wait 24', f'wordsel vTab{i}', f'game slot{i} name_creator',
                  'scrollwords 0', 'wait 16', f'snap tab{i}']
    steps += ['click 12 10', 'wait 28', 'click 49 10', 'wait 26', 'snap input']
    for name, query in QUERIES.items():
        steps += [('setfilter name ' + ' '.join(map(str, enc(query)))).strip(), 'wait 38',
                  'snap '+name, 'wordsel words'+name, 'game state'+name+' name_creator']
    return world, steps + ['quit'], None


def entries(path):
    result = []
    for row in read(path).splitlines():
        index, wid, _, part, extra = map(int, row.split('\t'))
        assert index == len(result) and 0 <= part < len(TAGS)
        result.append((wid, part, extra))
    return result


def shown(folder, frame, selected, words):
    header, *a = read(folder/(frame+'.txt')).splitlines()
    assert 'dwarfmode/NameCreator' in header, (folder, frame, header)
    for i, tab in enumerate(TABS):
        assert a[10+3*i][7:28].strip() == tab, (folder, frame, tab, a[10+3*i])
    for pos, (wid, part, _) in enumerate(selected[:17]):
        line = a[13+pos*3]
        assert line[46:69].strip() == words[wid,part], (frame, pos, line, words[wid,part])
        # The remaining two columns move when the scrollbar disappears.
        native, grammar = ((84,122) if len(selected)>17 else (85,124)) if folder.name.endswith('F') else (
            (81,116) if len(selected)>17 else (81,117))
        assert line[native:grammar].strip(), (frame, pos, 'native language')
        assert line[grammar:grammar+24].strip() == TAGS[part], (frame, pos, line, TAGS[part])


def check(case, profile, tag):
    assert case == 'names' and tag.endswith(profile)
    folder = W/'screens'/tag
    verify_profile(folder, profile)
    meta = json.loads((folder/'profile.json').read_text('utf8'))
    assert meta['world'] == 91 and meta['verified_files'] > 0 and meta['plan_sha256'] == digest(folder/'plan.txt')
    x, y = badge_button(profile)
    cmds = (folder/'plan.txt').read_text('ascii').splitlines()
    assert cmds[cmds.index('snap admin')+1] == f'click {x} {y}'
    assert 'Управляющий' in read(folder/'admin.txt').splitlines()[y+1]
    for frame in ('badges', 'badgeSelect'):
        title, *lines = read(folder/f'{frame}.txt').splitlines()
        assert title.endswith('dwarfmode/Info/ADMINISTRATORS/Symbols')
        assert '(железная кирка)' in lines[13]
        assert ('Управляющий' in lines[14]) == (frame == 'badgeSelect')
    words = forms()
    seen = set()
    groups = []
    for i, size in enumerate((3217, 5301, 849, 849, 1228, 2442, 2658)):
        selected = entries(folder/f'vTab{i}.txt')
        assert len(selected) == size and all((a,b) in words for a,b,_ in selected)
        # Both adjective slots share a single word list.
        state = read(folder/f'slot{i}.txt')
        assert f'cur_name_place\t{i}\n' in state
        assert f'cur_word_place\t{(0,1,3,3,4,2,5)[i]}\n' in state
        shown(folder, f'tab{i}', selected, words)
        seen.update(b for a,b,_ in selected[:17])
        groups.append(selected)
    assert seen == set(range(9))
    base = entries(folder/'nameWords.txt')
    assert base == groups[0]
    def fold(word):
        return word.lower().replace('ё', 'е')
    hits = {}
    for name, query in QUERIES.items():
        selected = entries(folder/f'words{name}.txt')
        hits[name] = selected
        assert f'cull_str\t{query}\n' in read(folder/f'state{name}.txt')
        match = [r for r in base if fold(query) in fold(words[r[:2]])]
        def rank(row):
            term = fold(words[row[:2]])
            return 0 if term == fold(query) else 1 if term.startswith(fold(query)) else 2
        assert selected[:len(match)] == sorted(match, key=rank), (name, selected[:3], match[:3])
        assert all(r in base for r in selected)
        if name == 'clear':
            assert selected == base
        if name == 'empty':
            assert not selected
        shown(folder, name, selected, words)
    assert hits['ice'] == hits['icePlain'] and hits['ice']
    assert len(hits['ancient']) >= 2 and hits['ancient'][0] != hits['ancient'][1]
    assert words[hits['horn'][0][:2]] == 'рог'
    print(tag, 'seven name components, nine forms, six queries and preserved word IDs')
    return groups, hits, meta['build_sha256'], meta['test_sha256']


if __name__ == '__main__':
    if not sys.argv[1:]:
        forms()
        for profile in PROFILES:
            x, y = badge_button(profile)
            assert f'click {x} {y}' in plan('names', profile)[1]
    else:
        full, quad = sys.argv[1:]
        assert check('names', 'F', full) == check('names', 'Q', quad)
