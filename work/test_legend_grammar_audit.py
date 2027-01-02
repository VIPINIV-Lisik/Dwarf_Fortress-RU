"""Replay disputed paragraphs without requiring a live world or the audit reports."""
from io import BytesIO

from common import W, dec
from history_rows import page_file
from test_grammar import lua_init
from test_legend_tense import checked_translate, set_figures
from test_legoffline import page_renderer


# Audit ID, archive, page, non-empty paragraph index, required text(s).
CASES = (
    ('L001', 'classicPeople1', 'lex1p21307', 6, 'Первый палец левой передней ноги'),
    ('L003', 'menuGold1', 'lex1p18834', 22, 'Жертва обмана — Бакс', 'Цель — выведать сведения'),
    ('L006', 'tryWorldBook1', 'lex1p539', 15, 'с 29 года по настоящее время)'),
    ('L021', 'menuBig2', 'lex1p1713', 25, 'тайны в поселении Чудовищный Бич.'),
    ('L031', 'menuGold1', 'lex1p25656', 22, 'с 225 года по настоящее время)'),
    ('L039', 'menuBig2', 'lex1p7013', 21, 'Жертва обмана — Нгоканг', 'Цель — выведать сведения'),
    ('L042', 'menuBig2', 'lex2p93', 192, 'Цель — найти исполнителей своих замыслов'),
    ('L045', 'menuBig2', 'lex2p73', 544, 'доверяет персонажу «человек Пан Прочнолагов».'),
    ('L047', 'menuGold1', 'lex2p36', 886, 'Эдри Крестоискрова (человек, окаянное создание),',
     'тайны в поселении Праздничный Корень.'),
    ('L049', 'menuGold1', 'lex2p258', 150, 'Кет Громотрясова (человек, погребённый труп).'),
    ('L060', 'classicTown1', 'lex2p34', 4866, 'тайны в поселении Оловянная Сила.'),
    ('L064', 'menuGold1', 'lex2p30', 1469, 'тайны в поселении Сосудозатвор.'),
    ('L046', 'classicTown1', 'lex7p20', 10, 'устроил шествие', 'Шествие началось', 'вернулось туда же.'),
    ('L069', 'classicTown1', 'lex2p25', 2001, 'было предложено отомстить за преследования. Цель мести — человек Тис'),
    ('L080', 'menuGold1', 'lex2p78', 1280, 'тайны в поселении Пламеобваренный.'),
)


def paragraph(folder, stem, index):
    # Keep the header, blank word slots and link IDs. A site can contain
    # hundreds of thousands of rows before the relevant incident.
    path = page_file(W/'screens'/folder/(stem+'.txt'))
    stream = BytesIO(path.read_bytes().replace(b'\r', b''))
    header = stream.readline()
    rows = []
    nonempty = False
    for line in stream:
        fields = line.rstrip(b'\n').split(b'\t', 8)
        if len(fields) != 9:
            continue
        if nonempty and b'1' in fields[2:4]:
            if index == 0:
                break
            index -= 1
            nonempty = False
        if index == 0:
            rows.append(line)
        nonempty = nonempty or bool(fields[8])
    assert rows and nonempty, (folder, stem)
    return header + b''.join(rows)


def content(page):
    rows = [r.split(b'\t', 8) for r in page.rstrip(b'\n').split(b'\n')[1:]]
    return [r[:8] for r in rows], ' '.join(dec(b' '.join(r[8] for r in rows)).split())


def check():
    lua, _, _, handlers = lua_init()
    render = page_renderer(lua)
    tr = checked_translate(lua, handlers[b'translate'])
    for code, folder, stem, index, *expected in CASES:
        source = paragraph(folder, stem, index)
        first = render(source, tr)
        second = render(first, tr)
        slots, text = content(first)
        assert slots == content(source)[0], code
        assert (slots, text) == content(second), code
        assert all(fragment in text for fragment in expected), (code, text)
    # Page index 15061 in menuBig2 points to figure 15513. These IDs
    # belong to different histories and must never share a lookup table.
    for folder, stem, index, actors, wanted in [
        ('menuBig2', 'lex1p4538', 21, {4554: 1, 15513: 0},
         ('начал передавать', 'Нор Красобродова встретилась с Ситсу Оловокорчевателовым.', 'Шантажист пригрозил')),
        ('classicTown1', 'lex2p25', 2001, {280: 1, 3294: 1, 1751: 1, 121: 0},
         ('вовлёк в заговор', 'Ингиш Пещерочелюстов пригласил', 'собеседница предложила отомстить')),
    ]:
        set_figures(lua, actors)
        src = paragraph(folder, stem, index)
        first = render(src, tr)
        assert content(src)[0] == content(first)[0]
        assert content(first) == content(render(first, tr))
        assert all(term in content(first)[1] for term in wanted), content(first)[1]
    print(len(CASES), 'audit paragraphs and two linked histories, link slots and second rendering OK')


if __name__ == '__main__':
    check()
