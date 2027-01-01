"""Replay dated artwork descriptions without moving names or targets between links."""
import argparse
from collections import Counter
import re

from common import W, dec, enc
from history_rows import glob_pages
from leg_corpus import Page
from test_grammar import lua_init
from test_legoffline import page_renderer


TRIALS = ('legUIMerge110B3', 'legUIMerge110B6', 'legUIMerge110B8', 'legUIMerge110B9',
          'legUIRelicS1', 'legUIRelicB1', 'legUIRelicG1', 'legUIRelicL1')
HEAD = 'На предмете — изображение из копыта вапити. На нём'
SEAT = 'окружают дварфы. Работа посвящена тому, как в 1 году'


def build():
    lua, _, _, tr = lua_init()
    process = page_renderer(lua)
    verified = lua.eval(b"""function(translate)
        return function(box)
            local refs = {}
            for i, w in ipairs(box.word) do
                local k = w.link_index
                local link = box.link[k]
                refs[i] = {k, link and link.type, link and link.id}
            end
            translate(box)
            assert(#refs == #box.word)
            for i, w in ipairs(box.word) do
                local k = w.link_index
                local link = box.link[k]
                assert(refs[i][1] == k)
                assert(refs[i][2] == (link and link.type) and refs[i][3] == (link and link.id))
            end
        end
    end""")(tr[b'translate'])

    def replay(rows):
        source = enc('page\n' + '\n'.join('\t'.join(row) for row in rows))
        value = process(source, verified)
        assert value == process(value, verified), 'an image changed on its second rendering'
        return ' '.join(x.split('\t', 8)[8] for x in dec(value).split('\n')[1:] if x.split('\t', 8)[8])

    return replay


def guards(replay):
    base = [(-1, -1, HEAD), (0, 119, 'Моном Резохватова, дварф'), (-1, -1, 'и другие дварфы.'),
            (0, 119, 'Моном Резохватову'), (-1, -1, SEAT), (0, 119, 'дварф Моном Резохватова'),
            (-1, -1, 'получает должность «командир ополчения» в'), (6, 88, 'Ущелье Материков.')]

    def run(parts):
        return replay([['0', '0', '0', '0', '0', str(i if k >= 0 else -1), str(k), str(key), token]
                       for i, (k, key, text) in enumerate(parts) for token in text.split()])

    def unchanged(parts):
        assert run(parts) == ' '.join(x[2] for x in parts), run(parts)

    assert run(base) == (HEAD + ' дварф Моном Резохватова и другие дварфы. Моном Резохватову окружают дварфы. '
                         'Работа посвящена тому, как в 1-м году дварф Моном Резохватова получает должность '
                         '«командир ополчения» в Ущелье Материков.')
    for pos, part in (
            (0, (-1, -1, 'В записке сказано: На нём')), (1, (0, -1, base[1][2])),
            (1, (0, 119, '«Моё прозвище», дварф')), (2, (-1, -1, 'и другие люди.')),
            (3, (0, 122, base[3][2])), (4, (-1, -1, SEAT + ' и ещё в 3 году')),
            (5, (0, 122, base[5][2])), (5, (0, 119, 'дварф Моном Омонимова')),
            (7, (1, 88, base[7][2]))):
        modified = base.copy()
        modified[pos] = part
        unchanged(modified)
    unchanged(base[:-1])
    unchanged(base + [(-1, -1, 'Иное событие в 2 году.')])


def expected(text):
    match = re.search(r'На нём ([^.,]+), ([^ ]+) и (?:другие )?([^ .]+)\.', text)
    if match:
        name, species, group = match.groups()
        same = (species, group) in {('дварф', 'дварфы'), ('гоблин', 'гоблины'), ('человек', 'люди')}
        people = ('другие ' if same else '') + group
        text = text.replace(match[0], f'На нём {species} {name} и {people}.')
    text = re.sub(r'\b(\d+) году\b', r'\1-м году', text)
    text = re.sub(r'\b(\d+) года\b', r'\1-го года', text)
    text = text.replace('Дварфы отвергают Зан Стягомахова.', 'Дварфы отвергают Зан Стягомахову.')
    text = text.replace('оставляет должность «управляющий»', 'лишается должности «управляющий»')
    text = text.replace('Превознесённое Судно Устрашения окружают гоблины.',
                        'Превознесённое Судно Устрашения в окружении гоблинов.')
    return text


def archive(replay):
    from staging.generator.survey import load

    counts = Counter()
    for tag in TRIALS:
        for path in glob_pages(W / 'screens' / tag, 'lex3p*.txt'):
            for index, paragraph in enumerate(Page(path).paras):
                text = paragraph.text
                if not any(x in text for x in ('На нём', 'изображение', 'Работа посвящена', 'Изображено, как')):
                    continue
                dated = bool(re.search(r' \d+ год[уа]\b', text))
                wanted = expected(text) if dated else text
                result = replay(paragraph.bag)
                assert result == wanted, (tag, path.name, index, result, wanted)
                counts['changed' if wanted != text else 'unchanged'] += 1
                if dated and 'и другие гоблины.' in text and 'и гоблины.' in result:
                    counts['other species'] += 1
    assert counts == {'changed': 27, 'unchanged': 93, 'other species': 3}, counts
    print('Archived image paragraphs in eight worlds:', dict(counts))
    for world, slot, event_id, actor, date, org, role in (
            (3, 0, '113', '119', '1', '88', '4'),
            (6, 7, '5668', '666', '36', '106', '10'),
            (6, 7, '2274', '728', '15', '106', '9'),
            (6, 9, '2009', '686', '13', '86', '0')):
        _, records, events, _ = load(world)
        event, = [e for e in events if e['id'] == event_id]
        assert event['kind'] == ('REMOVE_HF_ENTITY_LINK' if actor == '666' else 'ADD_HF_ENTITY_LINK')
        assert [event[k] for k in ('histfig', 'y', 'civ', 'position_id')] == [actor, date, org, role]
        assert records['hf'][actor][0] == '0'
        old = 'tryWorldBook3' if world == 3 else 'tryWorldBook4'
        page = Page(W / 'screens' / old / f'lex3p{slot}.txt')
        raw, = [p for p in page.paras if ('0', actor) in p.links and 'Работа относится к' in p.text]
        result = replay(raw.bag)
        date_text = f'{date}-го года.' if actor == '666' else f'{date}-м году.'
        assert ('6', org) in raw.links and result.endswith(date_text), (event_id, result)
        if actor == '666':
            assert 'отвергают Зан Стягомахову.' in result and 'лишается должности' in result
    print('Four source templates and their actual appointments, election, loss of office or accession verified')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', action='store_true')
    args = parser.parse_args()
    render = build()
    guards(render)
    if args.archive:
        archive(render)
