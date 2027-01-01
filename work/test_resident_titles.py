"""Exercise complete and mixed-language role labels printed on a character sheet."""

import re
import sys

from common import BUILD, dec, enc, rows
from evidence import Evidence
from test_grammar import lua_init


def check():
    lua, _, grammar, handlers = lua_init()
    cases = (
        ('She is the Expedition Leader.', 0, 'Она — глава экспедиции.'),
        ('He is a Dwarf Carpenter.', 1, 'Он — дварф, плотник.'),
        ('Она is a Human Scout.', 0, 'Она — человек, разведчица.'),
        ('Урист is a Дварф Шахтёр.', 1, 'Урист — дварф, шахтёр.'),
        ('She is a Poet.', 0, 'Она — поэтесса.'),
        ('He is the Keeper of the Seal.', 1, 'Он — хранитель печати.'),
        ('He is a Chancellor.', 1, 'Он — канцлер.'),
        ('She is the Мастер По Дереву.', 0, 'Она — мастер по дереву.'),
        ('He is an Elven Child.', 1, 'Он — ребёнок-эльф.'),
        ('Урист is the Лидер экспедиции.', 1, 'Урист — лидер экспедиции.'),
        ('She is a Peasant.', 0, 'Она — крестьянка.'),
        ('She is a Dwarf Stone Carver.', 0, 'Она — дварф, резчик по камню.'),
        ('He is a Резчик По Камню.', 1, 'Он — резчик по камню.'),
        ('He is a Swordsmaster.', 1, 'Он — мастер меча.'),
        ('He is a Diagnoser.', 1, 'Он — диагност.'),
        ('She is an Animal Caretaker.', 0, 'Она — смотритель животных.'),
        ('Он is a Stoneworker.', 1, 'Он — каменотёс.'),
    )
    failed = []
    for src, sex, expected in cases:
        for name in (b'personality_text', b'appearance_text'):
            got = dec(handlers[name](enc(src), sex))
            if got != expected:
                failed.append((name, src, got, expected))
        for group in (b'unit_health', b'personality'):
            raw = enc(src)
            panel = lua.table_from([{b'text': raw, b'color': bytes([71])*len(raw)}], recursive=True)
            fixed = handlers[b'sheet_process'](group, raw, panel, 53)
            got = dec(fixed[1][b'text']) if fixed else src
            if got != expected or not fixed or fixed[1][b'color'] != bytes([71])*len(enc(expected)):
                failed.append((group, src, got, expected))
    for raw in ('He is a disguised stranger', 'She is the only one of her kind',
                'She is a nervous wreck', 'She is a friendly individual',
                'This watch is a keepsake', 'He is the captain of the unknown army'):
        assert grammar[b'person_intro'](enc(raw)) is None, raw
    # Keep the older, reviewed occupation wording where a separate office
    # ID is also present. General role lookup must leave the name untouched.
    jobs = grammar[b'd'][b'office']
    existing = grammar[b'terms'][b'occupation']
    total = 0
    for key, role in jobs.items():
        target = dec(existing[key] or role)
        name = dec(key)
        for label in sorted({name, name.title()}):
            source = 'Урист Абантобул is the ' + label
            result = grammar[b'person_intro'](enc(source), 1)
            actual = dec(result) if result else None
            if actual != 'Урист Абантобул — ' + target:
                failed.append((name, source, actual, target))
            total += 1
    assert total >= 1500
    for tag in sys.argv[1:]:
        data = Evidence(tag).table('profile')
        captions = [row[3] for row in data if row[0] == 'profession']
        assert len(set(captions)) == len(captions) == 135
        lexicon = dict((r[0], r[1]) for r in rows('dictionary', BUILD))
        count = 0
        for label in captions:
            canon = {'Diagnoser': 'Diagnostician', 'Swordsmaster': 'Swordmaster'}.get(label, label)
            russian = (lexicon.get(canon) or lexicon[canon.lower()]).lower()
            for title in (label, label.lower(), russian.title()):
                for en, ru in (('She', 'Она'), ('He', 'Он'), ('Урист Амост', 'Урист Амост')):
                    article = 'an' if title[:1].lower() in 'aeiou' else 'a'
                    source = f'{en} is {article} {title}'
                    result = grammar[b'person_intro'](enc(source), 2 if en == 'She' else 1)
                    actual = dec(result) if result else ''
                    if (not actual.startswith(ru + ' — ') or not actual.split(' — ', 1)[1]
                            or re.search('[a-zA-Z{}]', actual)):
                        failed.append((tag, source, actual))
                    count += 1
        print(tag, 'profession captions', len(captions), 'sentences', count)
    print('Role labels', len(cases)*4, 'office labels', total, 'failures', len(failed))
    for e in failed[:6]:
        print(e)
    assert not failed


if __name__ == '__main__':
    check()
