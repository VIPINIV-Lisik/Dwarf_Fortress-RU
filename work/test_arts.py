"""Reassemble DF's phrase fragments and replay complete, linked works."""

import re

from common import BUILD, dec, enc, load_terms, rows
from test_114_fortress import legend_replay, register_library
from test_adventure_text import initial


def sentences(exe):
    music = exe['The entire performance '] + exe['should ']
    lines = exe['Certain lines'] + ' '
    for head, key, expected in (
        (music, 'feel mysterious', 'Исполнение в целом должно звучать таинственно.'),
        (music, 'feel heavy', 'Исполнение в целом должно звучать тяжеловесно.'),
        (music, 'build as it proceeds', 'Исполнение в целом должно постепенно набирать силу.'),
        (music, 'be made with a light touch', 'Исполнение в целом должно отличаться лёгкостью.'),
        (music, 'be in whispered undertones', 'Исполнение в целом должно звучать почти шёпотом.'),
        (music, 'start loud then be immediately soft', 'Исполнение в целом должно начинаться громко и сразу переходить на тихое звучание.'),
        (exe['The music'], 'al voices join in melody and counterpoint, harmony and rhythm',
         'Музыкальные голоса вместе образуют мелодию, контрапункт, гармонию и ритм.'),
        (lines, 'reverse grammatical structures', 'Некоторые строки построены по обратной синтаксической схеме.'),
        (lines, 'present different views of the same subject', 'Некоторые строки раскрывают одну и ту же тему с разных сторон.'),
        (exe['The poem '], 'is reflective', 'Стихотворение проникнуто раздумьем.'),
        (exe['The poem '], 'is a riddle', 'Стихотворение представляет собой загадку.'),
    ):
        actual = head + exe[key] + '.'
        assert actual == expected, (key, actual, expected)
    assert exe['Only one pitch is ever played at a time in this passage.  '] == (
        'В этом пассаже одновременно звучит только одна нота.  ')
    assert exe['The tonic note is fixed only at the time of performance.  '] == (
        'Тонику выбирают лишь во время исполнения.  ')
    assert exe['The ending of each line of the poem shares the same rhyme'] + exe[
        ", though the rhyming doesn't have to be perfect"] == (
        'Все строки стихотворения рифмуются между собой, хотя рифма может быть и неточной')
    assert exe['The ending of each line '] + exe['of this part'] + exe[
        ' shares the same rhyme.  '] == 'Все строки этой части рифмуются между собой.  '
    assert exe['The poem '] + exe['is divided into '] + exe['two distinct '] + exe[
        'sections'] == 'Стихотворение делится на две части'
    assert exe['The work has a single chapter.  '] == 'В произведении одна глава.  '
    assert exe['foot'] == 'ступня'  # Body parts share this one-word key.


def metre(exe):
    phrases = rows('phrases', BUILD)
    numbers = {row[2]: row[3] for row in phrases if row[:2] == ['D', 'num']}
    rules = {row[1]: row[2] for row in phrases if row[0] == 'T'}
    checked = set()
    for head in ('Every line of the poem has ', 'Each line has '):
        for unit, word, expected in (
            ('foot', 'one', 'Число стоп в каждой строке — 1.'),
            ('feet', 'four', 'Число стоп в каждой строке — 4.'),
            ('syllables', 'two', 'Число слогов в каждой строке — 2.'),
            ('syllables', 'eleven', 'Число слогов в каждой строке — 11.'),
        ):
            tail = exe[' syllables.  '].strip(' .') if unit == 'syllables' else exe[unit]
            for start in (head, exe[head]):
                for ending in (unit, tail):
                    key = start + '{N@num} ' + ending + '.'
                    assert key in rules, key
                    assert rules[key].replace('{N}', numbers[word]) == expected, (key, rules[key])
                    checked.add(key)
    assert len(checked) == 24
    print('24 metre patterns, English and mixed word order OK')


def tables():
    expected = {}
    for filename in ('music-forms.tsv', 'poetic-forms.tsv'):
        changes = load_terms(filename)
        assert not changes.keys() & expected.keys()
        expected.update(changes)
    total = 0
    for layer in ('dictionary', 'exe_dict'):
        found = set()
        for key, value in rows(layer, BUILD):
            bare = key.strip(' ')
            if bare not in expected:
                continue
            start = len(key) - len(key.lstrip(' '))
            target = key[:start] + expected[bare] + key[start+len(bare):]
            assert value == target, (layer, key, value, target)
            assert re.findall(r'\[[^\]]+\]|\{[^}]+\}', value) == re.findall(r'\[[^\]]+\]|\{[^}]+\}', key), key
            assert dec(enc(value)) == value
            found.add(bare)
            total += 1
        if layer == 'exe_dict':
            assert found == expected.keys(), expected.keys() - found
    print(len(expected), 'source phrases,', total, 'dictionary entries including padded variants')


def cards(handlers):
    def show(s):
        return dec(handlers[b'relic_description'](enc(s)))

    for source, expected in (
        ('It concerns The Umber Festival as a musical form.', 'Тема произведения — музыкальная форма «Тёмно-Бурое Празднество».'),
        ('It concerns The Knowing Lilac as a poetic form.', 'Тема произведения — стихотворная форма «Знающая Сирень».'),
        ('It concerns The Musical Luxuries as a dance form.', 'Тема произведения — танец «Музыкальные Роскоши».'),
        ('Произведение связано с Охристая Бабочка как танцевальный жанр.', 'Тема произведения — танец «Охристая Бабочка».'),
        ('For lyrics, the composer has selected the Competitor and the Evenness.', 'Композитор выбрал текст «Соперник и ровность».'),
        ('В качестве музыкального аккомпанемента хореограф выбрал Моя земля. В постановке чувствуется вдохновение.',
         'Для сопровождения танца хореограф выбрал музыку «Моя земля». В постановке чувствуется вдохновение.'),
        ('The work has no particular subject.  The work has a single chapter.',
         'У произведения нет определённой темы. В произведении одна глава.'),
    ):
        assert show(source) == expected, (source, show(source))
        assert show(expected) == expected, (expected, show(expected))
    for raw in ('It concerns The Umber Festival as a poetic form.',
                'It concerns An Unknown Title as a dance form.',
                'Кодекс «Дневник. Композитор выбрал текст о весне. Конец».',
                'Кодекс «Глава. Произведение связано с Охристая Бабочка как танцевальный жанр. Конец».',
                'Книга «Утренняя тень. Жанр — поэма. Автор — Небо».',
                'Свиток «История. Работа состоит из three главы. Конец».',
                'Запись «Новая песня. Произведение не имеет конкретной темы. Проза великолепна.»',
                'Она читает "Вступление. В качестве текста автор выбрал горы. Конец".',
                'В качестве текста автор выбрал «Незавершённое название.'):
        assert show(raw) == raw, (raw, show(raw))


def works():
    lua, grammar, handlers, _ = initial()
    folder, _ = register_library(lua, grammar, 1)
    cards(handlers)
    page = legend_replay(lua, handlers)
    for index, writer, topic, review in (
        (1132, 'Снамоз Сонгсног', 'музыкальная форма «Сказочные Клоки»', 'Проза посредственная.'),
        (1842, 'Нгуслу Огаомосп', 'стихотворная форма «Молчаливые Хитросплетения»',
         'Такую прозу в лучшем случае можно назвать любительской.'),
        (1079, 'Лимул Сарвештосбут', 'танец «Охристая Бабочка»',
         'Такую прозу в лучшем случае можно назвать любительской.'),
    ):
        text = page(folder, 'lex4p' + str(index))[2]
        assert f'Автор — {writer}. Тема произведения — {topic}.' in text and text.endswith(review), text
    song = page(folder, 'lex4p1045')[2]
    assert '«Упадки и соки». Жанр — музыкальная композиция. Автор — Унир Кубраэбпел.' in song, song
    assert song.endswith('Композитор выбрал текст «Соперник и ровность». Музыка написана мастерски.'), song
    verse = page(folder, 'lex4p1042')[2]
    assert verse.startswith('Это стихотворение «Море может сказать» объёмом в 3 стр. Автор — Зом Нгебзооста.'), verse
    assert verse.endswith('Стихи посредственные.'), verse
    assert 'Число глав — 3. Глава 1.' in page(folder, 'lex4p105')[2]
    folder, _ = register_library(lua, grammar, 2)
    page = legend_replay(lua, handlers)
    name = '«Исследование лабораторного стакана»'
    canonical = page(folder, 'lex4p717')[2]
    assert name in canonical and 'Автор — Ниш Лимуллулар.' in canonical, canonical
    old = page('classicLex2', 'lex4p717')
    assert all(name in old[i] for i in (0, 2, 3, 4)), old
    assert 'Автор — Ниш Лимуллулар.' in old[2] and 'на хранение' in old[4], old
    folder, _ = register_library(lua, grammar, 6)
    song = legend_replay(lua, handlers)(folder, 'lex4p2134')[2]
    assert 'Автор — Дитари Алифису.' in song and 'Композитор выбрал текст «Перед нами — веселье».' in song, song
    print('Eight archived works, titles, author links and reviews OK')


if __name__ == '__main__':
    exe = dict(rows('exe_dict', BUILD))
    sentences(exe)
    tables()
    metre(exe)
    works()
