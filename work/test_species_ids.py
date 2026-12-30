"""Check bestiary names and introductions against the same creature, including castes."""
import argparse
import json
import re
from collections import defaultdict
from typing import NamedTuple

from common import BUILD, W, dec, enc, read
from test_grammar import lua_init


PAIRS = {
    'лось': ('ELK', 'MOOSE'),
    'гигантский лось': ('GIANT_ELK', 'MOOSE, GIANT'),
    'человек-лось': ('ELK_MAN', 'MOOSE MAN'),
    'женщина-лось': ('ELK_MAN', 'MOOSE MAN'),
}
DEER = set().union(*PAIRS.values())


def records(path, english=False):
    text = path.read_bytes().decode('cp437') if english else read(path)
    return {entry.split(']', 1)[0]: entry for entry in text.split('[CREATURE:')[1:]}


def fields(entry, key):
    return re.findall(r'\[' + key + r':([^\]]+)\]', entry)


def catalogue():
    names, castes, intros = defaultdict(set), defaultdict(set), defaultdict(set)
    plural = defaultdict(set)
    originals = {}
    short = dict(row.split('\t') for row in (W / 'edits/bestiary_short.tsv').read_text('utf8').splitlines() if row)
    earlier = {new:old for old,new in (s.split('\t') for s in
               (W/'edits/release120_species.tsv').read_text('utf8').splitlines())}
    for path in sorted((BUILD / 'data/vanilla').glob('*/objects/creature*.txt')):
        raw = records(W / 'staging/english' / path.relative_to(BUILD), True)
        translated = records(path)
        assert translated.keys() == raw.keys(), path
        for ident, entry in translated.items():
            if not fields(entry, 'NAME'):
                continue
            assert ident not in originals, (ident, path)
            originals[ident] = fields(raw[ident], 'NAME')[0].split(':')[0]
            for label in fields(raw[ident], '(?:NAME|CASTE_NAME|GENERAL_CHILD_NAME)'):
                plural[label.split(':')[1]].add(ident)
            names[fields(entry, 'NAME')[0].split(':')[0]].add(ident)
            for label in fields(entry, '(?:NAME|CASTE_NAME)'):
                castes[label.split(':')[0]].add(ident)
            for desc in fields(entry, 'DESCRIPTION'):
                clean = ' '.join(desc.split())
                clean = earlier.get(clean,clean)
                intros[short.get(clean, clean)].add(ident)

    def collisions(index):
        return {label: tuple(sorted(ids)) for label, ids in index.items() if len(ids) > 1}

    assert len(originals) == 967
    assert collisions(names) == {k: v for k, v in PAIRS.items() if k != 'женщина-лось'}
    assert collisions(castes) == PAIRS
    assert {tuple(originals[i] for i in ids) for ids in collisions(names).values()} == {
        ('elk', 'moose'), ('giant elk', 'giant moose'), ('elk man', 'moose man')
    }
    assert intros['Огромное чудовище в облике лося.'] == {'GIANT_ELK', 'MOOSE, GIANT'}
    assert intros['Человек с головой лося.'] == {'ELK_MAN'}
    assert intros['Человекоподобное существо с головой и рогами лося.'] == {'MOOSE MAN'}
    assert castes['лосептица'] == {'ELK_BIRD'}
    for label, ident in [('elk men', 'ELK_MAN'), ('elk women', 'ELK_MAN'), ('elk fawns', 'ELK'),
                         ('giant elk fawns', 'GIANT_ELK'), ('moose men', 'MOOSE MAN'),
                         ('moose women', 'MOOSE MAN'), ('moose calves', 'MOOSE'),
                         ('giant moose calves', 'MOOSE, GIANT')]:
        assert plural[label] == {ident}, (label, plural[label])
    print(len(originals), 'creature IDs, 3 shared species names, 1 additional shared caste name')
    return castes, intros


def captions(path):
    lines = read(path).splitlines()[1:]
    for row in range(2, len(lines) - 3, 5):
        match = re.match(r'^ (.+?)\s+([0-9]+)/([0-9]+)', lines[row])
        if match:
            title = match[1].strip().rstrip(',')
            body = ' '.join(s[:54].strip() for s in lines[row+1:row+4] if s[:54].strip())
            yield int(match[2]), (title, body)


def archive(castes, intros):
    # These historical captures have no race ID. Require the title and
    # introduction together to identify exactly one matching creature.
    snapshots = []
    for tag in ('playAlmanacP14', 'playAlmanacWideP14'):
        entries = {}
        for path in sorted((W / 'screens' / tag).glob('bestiary*.txt')):
            if re.fullmatch(r'bestiary\d+\.txt', path.name):
                for idx, pair in captions(path):
                    assert entries.setdefault(idx, pair) == pair, (path, idx)
        assert set(entries) == set(range(1, 151)), tag
        snapshots.append(entries)
    assert snapshots[0] == snapshots[1]
    matches = set()
    for idx, (title, body) in snapshots[0].items():
        candidates = set().union(*(ids for caption, ids in intros.items() if body.startswith(caption)))
        shared = castes[title.lower()] & candidates
        assert len(shared) == 1, (idx, title, body, shared)
        matches.update(shared)
    assert len(matches) == 74 and matches.isdisjoint(DEER)
    print('150 matching rows in both archived journals, 74 inferred species, no elk/moose records')
    return snapshots[0]


def arena():
    # Read the historical race index and both sexes from the same world
    # as the visible arena labels. Do not copy these numbers into Lua.
    snapshots = []
    for tag in ('optionsUIRacesF', 'optionsUIRacesFW'):
        folder = W / 'screens' / tag
        rows = [line.split('\t') for line in read(folder / 'races.txt').splitlines()]
        shown = {}
        for line in read(folder / 'creatureRows.txt').splitlines():
            label = line.split('\t')
            assert shown.setdefault(label[0], label) == label, (tag, label)
        assert len(rows) == len(shown)
        visible = {}
        for row in rows:
            slot, race, caste, ident, name, kind, sex = row
            if ident not in DEER | {'ALPACA', 'WATER_BUFFALO'}:
                continue
            label = shown[slot]
            assert slot == label[0] and int(label[2]) == 12 - int(sex), (tag, row, label)
            expected = {'ELK': 'вапити', 'GIANT_ELK': 'гигантский вапити',
                        'ELK_MAN': 'женщина-вапити' if sex == '0' else 'человек-вапити'}.get(ident, kind)
            assert label[1] == expected.capitalize() + ',' and int(label[3]) == len(expected) + 2
            visible[int(race), int(caste)] = (ident, name, kind, int(sex), expected)
        assert len(visible) == 16 and {row[0] for row in visible.values()} == DEER | {'ALPACA', 'WATER_BUFFALO'}
        snapshots.append(visible)
    assert snapshots[0] == snapshots[1]
    print('12 native elk and moose caste labels, 4 controls and all sex markers in two archived arena views')
    return snapshots[0]


def object_fields(path):
    # str.splitlines would drop the game's 0x0B / 0x0C sex markers.
    return dict(line.split('\t', 1) for line in read(path).split('\n') if line)


def native(tags, reference):
    hashes = set()
    combined = []
    for tag, pixels in zip(tags, ([1920, 1080], [2560, 1440]), strict=True):
        folder = W / 'screens' / tag
        meta = json.loads((folder / 'profile.json').read_text('utf8'))
        assert meta['pixels'] == pixels and meta['trial'] == tag and meta['world'] == 20701, tag
        hashes.add(meta['build_sha256'])
        pages = list(range(0, 150, 12)) if (folder / 'nativeBeasts0.txt').exists() else ['']
        seen = set()
        for page in pages:
            path = folder / f'nativeBeasts{page}.txt'
            rows = dict(captions(path))
            assert len(rows) == 12, (path, sorted(rows))
            source = read(folder / f'nativeJournal{page}.txt')
            raw = {int(r[1]) + 1: r[4] for line in source.split('\n') if line.startswith('bestiary_entry\t')
                   for r in [line.split('\t', 4)]}
            assert raw.keys() == reference.keys(), path
            for idx, pair in rows.items():
                assert pair == reference[idx], (path, idx, pair, reference[idx])
                intro = raw[idx].split('||')[0].split('|')
                assert 1 <= len(intro) <= 3 and max(map(len, intro)) <= 51, (path, idx, intro)
                # Short introductions can leave space for the first line
                # of the independent encounter paragraph below them.
                visible = ' '.join(s.strip() for s in raw[idx].split('|')[:3] if s.strip())
                assert visible == pair[1], (path, idx, intro, pair)
                seen.add(idx)
        if len(pages) > 1:
            assert dict(captions(folder / 'backToBeasts.txt')) == dict(captions(folder / 'nativeBeasts0.txt'))
        assert seen == (set(reference) if len(pages) > 1 else set(range(1, 13))), tag
        for index in range(4 if len(pages) > 1 else 2):
            entry = object_fields(folder / f'beast{index}.txt')
            marker = '\x0c' if index % 2 == 0 else '\x0b'
            assert entry['list_name'] == entry['p_list_name'] == reference[index + 1][0] + ', ' + marker, entry
        if len(pages) > 1:
            ids = [int(object_fields(folder / f'kind{i}.txt')['combined_caste_id']) for i in range(4)]
            assert len(set(ids)) == 4 and min(ids) >= 0, (tag, ids)
            combined.append(ids)
        print(tag, len(seen), 'visible native entries matched against the journal and archived titles')
    assert len(hashes) == 1, hashes
    assert not combined or len(combined) == 2 and combined[0] == combined[1], combined


class Caste(NamedTuple):
    race: int
    caste: int
    ident: str
    kind: str
    sex: int
    noun: str
    title: str


def registry(tag, reference, arena_rows):
    folder = W / 'screens' / tag
    records = [line.split('\t') for line in read(folder / 'nativeKinds.txt').split('\n') if line]
    head, races, count, entries = records[0]
    assert head == 'counts' and int(entries) == len(reference)
    index, visible, pairs = {}, {}, set()
    for row in records[1:]:
        if row[0] == 'raw':
            _, idx, race, caste, ident, kind, sex, noun, title = row
            data = Caste(int(race), int(caste), ident, kind, int(sex), noun, title)
            assert 0 <= data.race < int(races) and data.caste >= 0
            assert int(idx) not in index and (data.race, data.caste) not in pairs, row
            index[int(idx)] = data
            pairs.add((data.race, data.caste))
        else:
            assert row[0] == 'entry' and len(row) == 5, row
            _, pos, idx, label, shown = row
            key = int(pos) + 1
            assert key not in visible and int(idx) in index, row
            data = index[int(idx)]
            expected = reference[key][0]
            assert data.title.capitalize() == expected, (key, data, expected)
            marker = ', ' + chr(12 - data.sex) if data.sex in (0, 1) else ''
            # DF builds the presentation cache for the visible page only.
            assert label == expected + marker and shown == (label if key <= 12 else ''), (key, data, row, expected)
            visible[key] = int(idx)
    assert set(index) == set(range(int(count))) and visible.keys() == reference.keys()
    assert len(set(visible.values())) == len(reference)
    assert len({index[i].ident for i in visible.values()}) == 74
    assert all(index[i].ident not in DEER for i in visible.values())
    # The first four IDs were also recorded as individual fields. Confirm
    # both the lookup and the rendered title independently of row order.
    for slot in range(4):
        alt = object_fields(W / 'screens/liveKinds1F' / f'kind{slot}.txt')
        assert visible[slot + 1] == int(alt['combined_caste_id'])
    known = {(ident, sex): (noun, title, expected)
             for ident, noun, title, sex, expected in arena_rows.values()}
    targets = {idx: row for idx, row in index.items() if (row.ident, row.sex) in known}
    assert len(targets) == len(known)
    for row in targets.values():
        assert (row.noun, row.title) == known[row.ident, row.sex][:2], row
    print(tag, len(index), 'combined IDs,', len(visible), 'native labels and', len(targets), 'control castes')
    probe(folder, visible[1])
    return targets, known


def probe(folder, combined):
    phases = [line.split('\t') for line in read(folder / 'kindTitle.txt').split('\n') if line]
    assert [row[0] for row in phases] == ['mark', 'restore', 'verify']
    title = phases[0][2]
    assert title[-3:-1] == ', ' and ord(title[-1]) in (11, 12)
    test = title[:-3] + ' *' + title[-3:]
    for phase, ident, raw, painted, old, shifted in phases:
        moving = phase == 'restore'
        assert int(ident) == combined and raw == title and painted == (test if moving else title)
        assert int(shifted if moving else old) == ord(title[-1]), (phase, old, shifted, repr(title))
    before, during, after = [dict(captions(folder / f'kind{part}.txt')) for part in ('Before', 'Probe', 'After')]
    assert before == after and len(before) == 12 and before[1][0] == title[:-3], folder
    expected = before.copy()
    expected[1] = (test[:-3], before[1][1])
    assert during == expected, (before[1], during[1])
    print('Only p_list_name changed; original, combined ID, marker and neighbouring captions intact')


def journal_replay(targets, known):
    """Use real caste IDs in temporary log rows, independent of discovery in this save."""
    lua, _, grammar, handlers = lua_init()
    display = lua.eval(br"""function(show, wrap, cap, id, race, caste, kind, cid, sex, noun, title, source, alter)
        local function vec(length, index, value)
            return setmetatable({[index]=value}, {__len=function() return length end})
        end
        local chosen={sex=sex,caste_id=cid,caste_name={[0]=title},description=source}
        local raw={creature_id=kind,name={[0]=noun},caste=vec(caste+1,caste,chosen)}
        local creatures={num_caste=id+1,all=vec(race+1,race,raw),
                         list_creature=vec(id+1,id,race),list_caste=vec(id+1,id,caste)}
        df={global={world={raws={creatures=creatures}}}}
        local label=cap(title)..', '..string.char(12-sex)
        local body={text={{value=source},{value=''},{value='...'}}}
        local entry={ck={combined_caste_id=id},list_name=label,p_list_name=label,main_text_box=body}
        if alter=='no link' then entry.ck=nil
        elseif alter=='bad id' then entry.ck.combined_caste_id=-1
        elseif alter=='end' then entry.ck.combined_caste_id=id+1
        elseif alter=='bad race' then creatures.list_creature[id]=race+1
        elseif alter=='bad caste' then creatures.list_caste[id]=caste+1
        elseif alter=='different length' then creatures.list_caste=vec(id+2,id,caste)
        elseif alter=='bad count' then creatures.num_caste=id+2
        elseif alter=='other species' then raw.creature_id='ELK_BIRD'
        elseif alter=='custom race' then raw.name[0]='Player'
        elseif alter=='custom caste' then chosen.caste_name[0]='Player'
        elseif alter=='custom raw text' then chosen.description='Player'
        elseif alter=='custom original' then entry.list_name='Player'
        elseif alter=='custom display' then entry.p_list_name='Player'
        elseif alter=='wrong marker' then chosen.sex=1-sex
        end
        local original,painted=entry.list_name,entry.p_list_name
        local oldid=entry.ck and entry.ck.combined_caste_id
        local screen=setmetatable({bestiary_entry=vec(1,0,entry)},{__index=function(t,k)
            if k:find('^scroll_') then return 0 end
            return {}
        end})
        local function setbox(box,text,width)
            assert(width==51)
            box.text={}
            for _,line in ipairs(wrap(text,width)) do box.text[#box.text+1]={value=line} end
        end
        local function render()
            show(screen,setbox)
            assert(entry.list_name==original and (entry.ck and entry.ck.combined_caste_id)==oldid)
            assert(raw.name[0]==(alter=='custom race' and 'Player' or noun))
            assert(chosen.caste_name[0]==(alter=='custom caste' and 'Player' or title))
            local lines={}
            for _,line in ipairs(body.text) do lines[#lines+1]=line.value end
            return entry.p_list_name,table.concat(lines,'\n')
        end
        local first,text=render()
        local second,again=render()
        assert(second==first and again==text)
        return painted,first,text
    end""")
    descriptions = {}
    for path in (BUILD / 'data/vanilla').glob('*/objects/creature*.txt'):
        ru = records(path)
        en = records(W / 'staging/english' / path.relative_to(BUILD), True)
        for ident in (DEER | {'ALPACA', 'WATER_BUFFALO'}) & ru.keys():
            descriptions[ident] = tuple(' '.join(fields(data[ident], 'DESCRIPTION')[0].split()) for data in (ru, en))
    corrected = {'GIANT_ELK': 'Огромное чудовище в облике вапити.',
                 'ELK_MAN': 'Человек с головой оленя вапити.'}
    checks = 0
    for idx, row in targets.items():
        label = known[row.ident, row.sex][2].capitalize() + ', ' + chr(12 - row.sex)
        native, foreign = descriptions[row.ident]
        cases = [(native, ''), (foreign, '')]
        if row.ident in ('ELK', 'GIANT_ELK', 'ELK_MAN'):
            cases.extend((native, guard) for guard in (
                'no link', 'bad id', 'end', 'bad race', 'bad caste', 'different length', 'bad count',
                'other species', 'custom race', 'custom caste', 'custom raw text', 'custom original',
                'custom display', 'wrong marker'))
            cases.append(('Запись игрока о встрече с лосем.', 'custom text'))
        for source, alter in cases:
            before, after, body = display(handlers[b'log'], grammar[b'wrap'], grammar[b'cap'], idx, row.race, row.caste,
                                          enc(row.ident), enc(row.kind), row.sex, enc(row.noun),
                                          enc(row.title), enc(source), enc(alter))
            expected = before if alter else enc(label)
            assert after == expected, (idx, row, alter, dec(after), dec(expected))
            intro, tail = dec(body).split('\n\n')
            assert tail == '...' and intro.replace('\n', ' ') == (
                source if alter else corrected.get(row.ident, native)), (idx, row, alter, intro)
            checks += 1
    print(checks, 'replayed journal entries, both sexes, missing references, edited labels and redraw')


def reports():
    _, _, _, handlers = lua_init()
    single = [
        ('elk', 'вапити', 'вапити', 'вапити'),
        ('giant elk', 'гигантский вапити', 'гигантского вапити', 'гигантского вапити'),
        ('elk man', 'человек-вапити', 'человека-вапити', 'человека-вапити'),
        ('elk woman', 'женщина-вапити', 'женщины-вапити', 'женщину-вапити'),
        ('elk fawn', 'оленёнок вапити', 'оленёнка вапити', 'оленёнка вапити'),
        ('giant elk fawn', 'оленёнок гигантского вапити', 'оленёнка гигантского вапити', 'оленёнка гигантского вапити'),
        ('moose', 'лось', 'лося', 'лося'),
        ('giant moose', 'гигантский лось', 'гигантского лося', 'гигантского лося'),
        ('moose man', 'человек-лось', 'человека-лося', 'человека-лося'),
        ('moose woman', 'женщина-лось', 'женщины-лося', 'женщину-лося'),
        ('moose calf', 'телёнок лося', 'телёнка лося', 'телёнка лося'),
        ('elk bird', 'лосептица', 'лосептицы', 'лосептицу'),
    ]
    plural = [
        ('elk men', 'люди-вапити', 'людей-вапити', 'людей-вапити'),
        ('elk women', 'женщины-вапити', 'женщин-вапити', 'женщин-вапити'),
        ('elk fawns', 'оленята вапити', 'оленят вапити', 'оленят вапити'),
        ('giant elk fawns', 'оленята гигантского вапити', 'оленят гигантского вапити', 'оленят гигантского вапити'),
        ('moose men', 'люди-лоси', 'людей-лосей', 'людей-лосей'),
        ('moose women', 'женщины-лоси', 'женщин-лосей', 'женщин-лосей'),
    ]
    checks = [
        ('You attack the war giant elk 1!', 'Вы атакуете боевого гигантского вапити 1!'),
        ('You attack the giant elk (Elk Stone)!', 'Вы атакуете гигантского вапити (Elk Stone)!'),
        ('You attack the elk man Urist!', 'Вы атакуете человека-вапити (Urist)!'),
        ('You attack the гигантский лось!', 'Вы атакуете гигантского лося!'),
        ('You attack the женщина-лось!', 'Вы атакуете женщину-лося!'),
        ('You attack Urist Elk!', 'Вы атакуете Urist Elk!'),
        ('You attack Giant Elk!', 'Вы атакуете Giant Elk!'),
        ('You attack Elk Stone!', 'Вы атакуете Elk Stone!'),
        ('You attack Giant Elk Stone!', 'Вы атакуете Giant Elk Stone!'),
        ('You attack Elk Woman Stone!', 'Вы атакуете Elk Woman Stone!'),
        ('You attack Elk Man Miner!', 'Вы атакуете человека-вапити-шахтёра!'),
        ('You attack Giant Elk Hunter!', 'Вы атакуете гигантского вапити-охотника!'),
        ('You attack Elk Bird!', 'Вы атакуете лосептицу!'),
        ('You attack the giant elk Stone!', 'Вы атакуете гигантского вапити (Stone)!'),
        ('Elk Woman flounders in the water!', 'Elk Woman барахтается в воде!'),
        ('Elk Stone flounders in the water!', 'Elk Stone барахтается в воде!'),
    ]
    short_names = {
        'You attack the giant elk (Elk Stone)!': 'Вы атакуете Elk Stone!',
        'You attack the elk man Urist!': 'Вы атакуете Urist!',
        'You attack the giant elk Stone!': 'Вы атакуете Stone!',
    }
    plurals = {row[0] for row in plural}
    for raw, title, gen, acc in single + plural:
        en, ru = ('flounder', 'барахтаются') if raw in plurals else ('flounders', 'барахтается')
        checks.append((f'The {raw} {en} in the water!', f'{title.capitalize()} {ru} в воде!'))
        checks.append((f'You attack the {raw}!', f'Вы атакуете {acc}!'))
        checks.append((f'The flying iron arrow misses the {raw}!', f'Железная стрела пролетает мимо {gen}!'))
    errors = []
    for raw, expected in checks:
        for fn, args in [(b'translate_report', ()), (b'announcement', (False,)), (b'announcement', (True,))]:
            result = handlers[fn](enc(raw), *args)
            if isinstance(result, tuple):
                result = result[0]
            wanted = short_names.get(raw, expected) if args == (True,) else expected
            if not result or dec(result) != wanted:
                errors.append((fn, args, raw, wanted, result and dec(result)))
    assert not errors, (len(errors), errors[:3])
    print(len(checks), 'field and combat reports x 3 handlers, elk and moose kept separate')
    describe = handlers[b'item_desc']
    for raw, _, gen, acc in single:
        for source, expected in [
                (f'It is sized for {raw}.', f'Размер рассчитан на {acc}.'),
                (f'It is made from {raw} bone.', f'Сделано из кости {gen}.'),
                (f'The handle is made from {raw} leather.', f'Ручка сделана из кожи {gen}.')]:
            result = describe(enc(source))
            assert result == enc(expected) and (describe(result) or result) == result, (source, expected)
    print(3 * len(single), 'item wearer and material labels, second pass stable')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', action='store_true')
    parser.add_argument('--native', nargs=2, metavar=('FULL_HD', 'QHD'))
    parser.add_argument('--kinds', metavar='TAG', help='lookup captured through bestiaryids nativeKinds')
    args = parser.parse_args()
    indexes = catalogue()
    if args.archive or args.native or args.kinds:
        reference = archive(*indexes)
        castes = arena()
        if args.native:
            native(args.native, reference)
        if args.kinds:
            journal_replay(*registry(args.kinds, reference, castes))
    reports()
