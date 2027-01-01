"""Verify the direction of subordination in linked Legends paragraphs."""
from itertools import groupby, product
from sys import argv

from common import W, dec, enc
from history_review import formatter
from history_rows import glob_pages
from leg_corpus import Page
from legend_fixture import plain, runtime
from test_cover_names import setup


# menuBig2, biographies lex1p10732:47 and lex1p12852:56. The same
# four links occur in the same order on both sides of the relationship.
EXAMPLE = [
    plain('In 210,'), (0, 13184, 'Экул Обожоединова'),
    plain('подчинялся'), (0, 10939, 'Куемер Чарокрабова'),
    plain('в качестве члена'), (6, 523, 'Братство Исповеданий'),
    plain('к выполнению замышляемых планов в'), (1, 32, 'Затворённые Легенды.'),
]


def wording():
    lua, _, handlers, _ = runtime()
    render = formatter(lua, handlers)
    # Executable fragments 7530, 7552 and 7553 form a transitive
    # construction: the FIRST linked figure subordinated the SECOND.
    original = EXAMPLE.copy()
    original[2] = plain('subordinated')
    original[4] = plain('as a member of')
    original[6] = plain('toward the fulfillment of plots and schemes in')
    expected = ('В 210 году Экул Обожоединова подчиняет себе персонажа «Куемер Чарокрабова», '
                'члена сообщества «Братство Исповеданий», чтобы осуществить свои замыслы '
                'в поселении «Затворённые Легенды».')
    for fields in product((original, EXAMPLE), repeat=3):
        row = EXAMPLE.copy()
        row[2], row[4], row[6] = fields[0][2], fields[1][4], fields[2][6]
        actual = render(row)
        assert actual == expected, actual

    # A legitimate reflexive verb, a disguised recruiter, missing links,
    # and other plots must not be reinterpreted as this event.
    for index, replacement in (
        (0, plain('Как рассказывали,')),
        (1, (0, -1, 'Экул Обожоединова')),
        (2, plain('под личиной «охотник Болли из Праведного Золота», подчинялся')),
        (2, plain('подчинялся приказам')),
        (3, (0, 13184, 'Экул Обожоединова')),
        (4, plain('в качестве помощника')),
        (5, (0, 523, 'Братство Исповеданий')),
        (6, plain('во время осады в')),
        (7, (4, 32, 'Затворённые Легенды.')),
    ):
        row = EXAMPLE.copy()
        row[index] = replacement
        actual = render(row)
        assert 'подчиняет себе' not in actual and 'подчинялся' in actual, actual
        if index == 2:
            assert replacement[2] in actual, actual
    assert 'подчинялся' in render(EXAMPLE[:4])


def linked_figures():
    # The fixture checks the word slots and link addresses on every pass.
    run, render = setup()
    run('plot.target_identity=-1;plot.corruptor_identity=-1;scr.entities=vector(9)')
    row = EXAMPLE.copy()
    row[0] = plain('In 56,')
    row[1] = (0, 1608, 'the человек Тума Палохлопокова')
    row[3] = (0, 436, 'the человек Атлел Чернегибова')
    row[5] = (6, 9, 'Праведное Золото')
    expected = ('В 56 году Тума Теталтиксил (человек) подчинила себе Атлел Шасттолпуджу (человек), '
                'члена сообщества «Праведное Золото», чтобы осуществить свои замыслы '
                'в поселении «Затворённые Легенды».')
    for mode, index in ((1, 0), (1, 1), (2, 0), (6, 0)):
        run(f'page.mode={mode};page.index={index}')
        actual = render(row)
        assert actual == expected, (mode, index, actual)
    run('people[2].sex=1')
    assert render(row) == expected.replace('подчинила', 'подчинил')
    run('people[2].sex=-1')
    assert 'подчиняет себе Атлел Шасттолпуджу' in render(row)


def archive():
    # Compare every original link with its rendered slot, including links
    # whose visible words are split differently on the two recorded pages.
    lua, _, handlers, process = runtime()
    translate = lua.eval(b"""function(fn)
        return function(box)
            local words,links={},{}
            for i,w in ipairs(box.word) do words[i]=w.link_index end
            for i,k in pairs(box.link) do links[i]={k.type,k.id} end
            fn(box)
            assert(#box.word==#words)
            for i,w in ipairs(box.word) do assert(w.link_index==words[i]) end
            for i,k in pairs(box.link) do
                assert(k.type==links[i][1] and k.id==links[i][2])
            end
        end
    end""")(handlers[b'translate'])

    def links(para):
        return tuple(key for key, _ in groupby((r[6], r[7]) for r in para.bag) if key[0] != '-1')

    for trial, original, expected_rows, expected_keys in (
        ('legUIPlotDBw', 'menuBig2', 38, 27),
        ('legUIPassG5w', 'menuGold1', 20, 20),
    ):
        rows, keys = 0, set()
        for path in glob_pages(W / 'screens' / trial, 'lex*p*.txt'):
            page = Page(path)
            source = None
            for index, paragraph in enumerate(page.paras):
                if 'подчинялся' not in paragraph.text:
                    continue
                if source is None:
                    source = Page(W / 'screens' / original / path.name)
                before = source.paras[index]
                ids = links(before)
                assert ids == links(paragraph) and len(ids) == 4, (path, index, ids)
                lines = [enc('\t'.join(r)) for r in before.bag]
                out = process(b'page\n' + b'\n'.join(lines), translate)
                assert process(out, translate) == out, (path, index, 'second pass')
                words = [dec(s.split(b'\t', 8)[8]) for s in out.split(b'\n')[1:]]
                text = ' '.join(word for word in words if word)
                assert ' подчиняет себе ' in text and 'подчинялся' not in text, (path, index, text)
                assert 'члена сообщества «' in text and 'замыслы в поселении «' in text, (path, index, text)
                keys.add((before.text.split(',', 1)[0], ids))
                rows += 1
        assert (rows, len(keys)) == (expected_rows, expected_keys), (trial, rows, len(keys))
        print(trial, 'paragraphs:', rows, 'distinct date and link combinations:', len(keys))


if __name__ == '__main__':
    wording()
    linked_figures()
    if '--archive' in argv:
        archive()
    print('Subordination in Legends OK')
