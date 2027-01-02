"""Verify reviewed terminology against the built tables and their actual readers."""
import re
import sys

from common import BUILD, W, dec, enc, read, rows
from edits.t_english import shade_forms, topic_entry
from omegat_project import pairs
from test_grammar import lua_init


def verify_tables():
    data = BUILD/'df-ru/adaptation'
    terms = list(pairs())
    source = {(key, en): ru for key, en, ru in terms}
    legend = {(key, en): values for key, en, *values in
              (r.split('\t') for r in read(data/'legend_terms.tsv').splitlines())}
    topics = {en: values for en, *values in
              (r.split('\t') for r in read(data/'topics.tsv').splitlines())}
    reports = dict(r.split('\t') for r in read(data/'reports.tsv').splitlines())
    domains = {(r[1], r[2]): r[3] for r in rows('phrases', BUILD) if r[0] == 'D'}
    templates = {r[1]: r[2] for r in rows('phrases', BUILD) if r[0] == 'T'}
    wrap = {r[2]:r[3] for r in rows('wrap', BUILD)}
    checked = set()
    proposals = (W/'edits/release120.tsv').read_text('utf-8-sig').splitlines()[1:]
    for row in proposals:
        layer, en, ru, uid = row.split('\t')
        if layer.startswith('legend_terms/'):
            group = layer.split('/')[1]
            if uid == 'P05-B21802':
                # Correct the original typo without rewriting the release manifest.
                ru = 'Системные искажения'
            assert source.get((group,en)) == ru, (uid, en, ru)
            if group == 'topic':
                forms, gender = topic_entry(ru)
                assert topics[en] == [*forms,gender], (uid, en, topics[en])
            elif group == 'shade':
                assert legend[group,en.removesuffix('-colored')] == shade_forms(ru), uid
            else:
                assert legend[group,en][0] == ru, (uid, legend[group,en])
            if group == 'occupation':
                assert domains['office',en] == ru, (uid, en, domains['office',en])
        elif layer == 'research/predicate':
            assert domains['discovery',en] == ru, uid
        elif layer in ('spheres/nom','spheres/ins'):
            assert domains['sph_n' if layer.endswith('/nom') else 'sph_i',en] == ru, uid
        elif uid.startswith('P07') and 'dict' not in layer:
            if layer == 'T':
                assert templates[en] == ru, uid
            elif layer == 'D/reason':
                assert domains['reason',en] == ru, uid
            elif layer == 'reports.tsv':
                assert reports[en] == ru, uid
            else:
                assert layer == 'wrap.txt' and wrap[en] == ru, (uid,wrap.get(en))
        else:
            continue
        assert uid not in checked, uid
        checked.add(uid)
    assert len(checked) == 338 and len(topics) == 639, (len(checked),len(topics))
    print(len(checked), 'reviewed entries match the generated terms, reports and grammar')
    return terms, topics


def runtime(terms, topics, exhaustive=False):
    _, _, grammar, handlers = lua_init()
    title = grammar[b'booktitle']
    for en, ru in (
        ('Secret Pits', 'Тайны ям'),
        ('Secret Dark Pits', 'Тайны тёмных ям'),
        ('Did Boss Falter?', 'Подвёл ли нас глава?'),
        ('Give Me Stars', 'Дайте мне звёзды'),
        ('Дайте мне Звёзды', 'Дайте мне звёзды'),
        ('Целый мир: Мензурка', 'Целый мир лабораторного стакана'),
        ('The Moon: A Quandary', 'Луна. Непростой вопрос'),
        ('An Introduction to the Author', 'Знакомство с автором'),
        ('An Introduction to Anatomy', 'Введение в анатомию'),
        ('The Journey into Beliefs', 'Путешествие в мир верований'),
        ('The Journey into the Dark Fortress', 'Путешествие в тёмную крепость'),
        ('Secret Composition', 'Тайная композиция'),
        ('Secret Duel', 'Тайный поединок'),
        ('To Mating and Glory!', 'За потомство и славу!'),
        ('Discovering Migration', 'Открытие миграции'),
        ("In Pursuit of Moon's Path", 'В поисках лунной тропы'),
        ('The Pursuit of Surveying', 'Путь к землемерию'),
        ('Tree: A Brief Introduction', 'Кратко о деревьях'),
    ):
        actual = title(enc(en))
        assert dec(actual) == ru and title(actual) == actual, (en, dec(actual), ru)
    for en, ru in (
        ('fey', 'Таинственное вдохновение'), ('fell', 'Зловещее вдохновение'),
        ('macabre', 'Мрачное вдохновение'), ('secretive', 'Скрытность'), ('possessed', 'Одержимость'),
    ):
        raw = enc(en+' mood of Урист in Мост')
        full = handlers[b'event_title'](raw)
        assert dec(full).startswith(ru+'. Урист'), (en, dec(full))
        for width in (30,32,40,50,72,85):
            short = dec(handlers[b'event_short'](raw,width,full))
            assert len(short) <= width and 'Урист' in short and not re.search('[a-zA-Z]',short), short
            if en == 'fey' and width == 30:
                assert short == 'Вдохновение. Урист', short
    for old, nom, ins, gen in (
        ('вечерние сумерки','угасание дня','с угасанием дня','угасания дня'),
        ('сумерки','сумерки','с сумерками','сумерек'),
        ('рыба','рыбы','с рыбами','рыб'),
        ('рыбалка','рыболовство','с рыболовством','рыболовства'),
        ('убеждение','дар убеждения','с даром убеждения','дара убеждения'),
        ('песня','песни','с песнями','песен'),
        ('happiness','счастье','со счастьем','счастья'),
        ('generosity','щедрость','со щедростью','щедрости'),
    ):
        assert dec(grammar[b'spheres'](enc(old), False)) == nom, old
        assert dec(grammar[b'spheres'](enc(old), True)) == ins, old
        assert dec(handlers[b'legend'](enc('Урист, the бог of '+old))) == 'Урист, бог '+gen+'.', old
    names = enc('Урист, the бог of dusk, the fish, fishing, persuasion and song')
    assert dec(handlers[b'legend'](names)) == 'Урист, бог угасания дня, рыб, рыболовства, дара убеждения и песен.'
    if exhaustive:
        count = 0
        for typ, frame, _ in terms:
            if not typ.startswith('title'):
                continue
            for subject in topics:
                src = frame.replace('{1}',subject)
                first = title(enc(src))
                assert not re.search('[A-Za-z]',dec(first)) and title(first) == first, (src, dec(first))
                count += 1
        assert count == len(topics)*165
        print(count, 'complete title cases with stable second rendering')
    print('Books, mood labels and historical divine sphere forms verified')


if __name__ == '__main__':
    runtime(*verify_tables(), exhaustive='--all' in sys.argv)
