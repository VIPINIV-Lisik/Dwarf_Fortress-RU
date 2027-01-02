"""Replay Legends cards with the exact material tokens recorded for their improvements."""
from common import W, dec, enc, read
from history_rows import page_file
from test_grammar import lua_init
from test_legoffline import page_renderer


def fixture(trial, index, artifact):
    folder = W / 'screens' / trial
    src = page_file(folder / f'lex3p{index}.txt').read_bytes().replace(b'\r', b'')
    entry, = [line.split('\t') for line in read(folder / 'artRows.txt').splitlines()
              if line.startswith(f'3\t{index}\t')]
    assert entry[2:4] == [str(artifact)] * 2
    rows = []
    for line in read(folder / 'inlays.txt').splitlines():
        if not line.startswith(f'im\t{index}\t'):
            continue
        r = line.split('\t')
        assert int(r[2]) == artifact and int(r[3]) == len(rows)
        rows.append((r[5], r[7], r[8], r[9], int(r[10])))
    return src, index, artifact, entry[4], entry[9], rows


def paragraphs(source):
    result = []
    for line in source.split(b'\n')[1:]:
        r = line.split(b'\t', 8)
        if len(r) == 9:
            if not result or b'1' in r[2:4]:
                result.append([])
            if r[8]:
                result[-1].append(dec(r[8]))
    return [' '.join(p) for p in result if p]


def renderer():
    lua, _, _, handlers = lua_init()
    render = page_renderer(lua)
    mount = lua.eval(b"""function(show,clear,slot,id,kind,raw,title,rows,record,ref,nickname)
        local function vec(n,t)
            return setmetatable(t or {},{__len=function() return n end})
        end
        local item={getType=function()return 80 end,improvements={}}
        local rec={id=record,item=item,name={nickname=nickname}}
        local mats,types={},{}
        for i,r in ipairs(rows) do
            types[i]=r[1]
            local species=r[6]
            if species==nil and r[2] then species=r[2]:match('^CREATURE_MAT:([^:]+):') end
            mats[i]={getToken=function() return r[2] end,toString=function()return r[3] end,
                     creature={name={[0]=r[4]},creature_id=species},material={flags={}}}
            item.improvements[i]={getType=function()return i end,mat_type=0,mat_index=i,
                                  quality=r[5],shape=-1,cover_flags={glazed=false}}
        end
        df={global={world={history={events=vec(0),figures=vec(0)},artifacts={all=vec(id+1,{[id]=rec})},
                raws={descriptors={shapes=vec(0)}}}},improvement_type=types,
            item_type={[80]=kind}, artifact_record={find=function() return nil end}}
        dfhack={matinfo={decode=function(t,i) return mats[i] end},
                items={getDescription=function(obj)assert(obj==item)return raw end}}
        return function(box)
            local page={mode=3,index=slot,header=title,text_box=box}
            local scr={active_page_index=0,page=vec(1,{[0]=page}),artifacts=vec(slot+1,{[slot]=ref})}
            local links,words={},{}
            for k,v in pairs(box.link) do links[k]={v.type,v.id} end
            for i,w in ipairs(box.word) do words[i]=w.link_index end
            clear()
            show(scr)
            show(scr)
            assert(#box.word==#words)
            for i,k in ipairs(words) do assert(box.word[i].link_index==k) end
            for k,v in pairs(box.link) do
                assert(links[k][1]==v.type and links[k][2]==v.id)
                links[k]=nil
            end
            assert(not next(links))
        end
    end""")

    def replay(card, *, rows=None, record=None, ref=None, nickname=''):
        source, slot, artifact, kind, raw, original = card
        values = original if rows is None else rows
        data = lua.table_from([[enc(v) if isinstance(v, str) else v for v in row] for row in values],
                              recursive=True)
        fn = mount(handlers[b'legends'], handlers[b'legends_clear'], slot, artifact, enc(kind), enc(raw),
                   source.split(b'\n')[0], data, artifact if record is None else record,
                   artifact if ref is None else ref, enc(nickname))
        result = render(source, fn)
        assert render(result, fn) == result, (slot, artifact, 'second pass')
        return paragraphs(result)
    return replay


def before_material_correction(card):
    # Earlier cards record the uninflected dates and original appositions.
    # The scene formatter applies even without a verified material token.
    base = paragraphs(card[0])
    if card[2] == 30:
        assert sum('Хмурый сражает дварфа' in text for text in base) == 3
        base = [text.replace('Хмурый сражает дварфа', 'Хмурый сразило дварфа') for text in base]
    if card[2] == 2211:
        loot = ('В 230 году «Ладан Вдавливает» забирают в качестве добычи из поселения Адоскоб. '
                'Грабитель — человек Кунод Сумракошёпотова. Перед этим грабитель совершает убийство. '
                'Жертва — дварф Додок Латунноящерицева.')
        base[base.index(loot)] = ('В 230 году «Ладан Вдавливает» из поселения «Адоскоб» забирает как добычу '
                                  'человек Кунод Сумракошёпотова, убив дварфа Додок Латунноящерицеву.')
        claim = 'В 230 году человек Кунод Сумракошёпотова присваивает Ладан Вдавливает.'
        base[base.index(claim)] = claim.replace('присваивает', 'заявляет права на')
    scenes = {30: ('Моном Резохватова', 'дварф', 1), 52: ('Нгебзо Ведьмозастёжкова', 'гоблин', 13)}
    if card[2] in scenes:
        name, race, year = scenes[card[2]]
        old = f'На нём {name}, {race} и другие '
        date = f'как в {year} году '
        assert base[2].count(old) == base[2].count(date) == 1
        base[2] = base[2].replace(old, f'На нём {race} {name} и другие ').replace(date, f'как в {year}-м году ')
    return base


def controls(replay, blade, armor):
    base = before_material_correction(blade)
    image, band = blade[-1]
    moose = ('ART_IMAGE', *armor[-1][0][1:])
    for opts in ({'record': 31}, {'ref': 31}, {'ref': -1}, {'rows': []}, {'nickname': 'Мой клинок'}):
        assert replay(blade, **opts) == base, opts
    wrong = blade[0].replace(b'\t2\t30\t', b'\t2\t31\t')
    assert wrong != blade[0] and replay((wrong, *blade[1:])) == base
    for other in (moose, (*image, 'MOOSE'), (*image, False),
                  ('ART_IMAGE', None, *image[2:]),
                  ('ART_IMAGE', 'CREATURE_MAT:ELK_BIRD:HOOF', *image[2:]),
                  ('ART_IMAGE', 'CREATURE_MAT:ELK:BONE', *image[2:])):
        assert replay(blade, rows=[other, band]) == base, other
    # A translated name alone cannot disambiguate two depictions made
    # of the same body part, even if the improvement order changes.
    for order in ((moose, image), (image, moose)):
        assert replay(blade, rows=[*order, band]) == base
    assert replay(blade, rows=[band, image])[2].startswith('На предмете — изображение из копыта вапити.')
    # Changing the band token changes only its own material. The linked
    # eagle image and the silk and bone of the other decorations survive.
    before = before_material_correction(armor)
    before[1] = before[1].replace('из копыта лося.', 'из копыта вапити.')
    elk_band = ('BANDS', *image[1:])
    assert replay(armor, rows=[elk_band, *armor[-1][1:]]) == before


def check():
    blade = fixture('legUIMerge110B3', 0, 30)
    cup = fixture('legArtGold107B', 70, 2211)
    armor = fixture('legUIMerge110B6', 9, 52)
    assert blade[-1][0][:4] == ('ART_IMAGE', 'CREATURE_MAT:ELK:HOOF', 'лось копыто', 'лось')
    assert cup[-1][2][:4] == ('ART_IMAGE', 'CREATURE_MAT:ELK:BONE', 'лось кость', 'лось')
    assert armor[-1][0][:4] == ('BANDS', 'CREATURE_MAT:MOOSE:HOOF', 'лось копыто', 'лось')
    replay = renderer()
    # Each archived heading, link target and unrelated sentence must survive.
    expected = []
    for card, paragraph, old, new in (
            (blade, 2, 'из копыта лося.', 'из копыта вапити.'),
            (cup, 1, 'из кости лося.', 'из кости вапити.'),
            (armor, 1, 'из копыта лося.', 'из копыта лося.')):
        before = before_material_correction(card)
        assert before[paragraph].count(old) == 1
        before[paragraph] = before[paragraph].replace(old, new)
        result = replay(card)
        expected.append((card[2], result, before))
        print(card[2], result[paragraph][:175])
    for artifact, actual, wanted in expected:
        assert actual == wanted, (artifact, [(a, b) for a, b in zip(actual, wanted) if a != b][:1])
    controls(replay, blade, armor)
    print('Three archived artifacts, links, conflicting IDs, material isolation and repeat checks OK')


if __name__ == '__main__':
    check()
