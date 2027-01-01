"""Export a read-only term index from the same translation and grammar as the game."""
import argparse
import csv
from collections import Counter
from pathlib import Path

from common import OUT, dec, enc
from edits._glossary import BUILDINGS, OCCUPATIONS
from omegat_project import glossary_entries, pairs, reference

HEADER = ('Ключ', 'Контекст', 'Перевод', 'Родительный', 'Дательный', 'Винительный',
          'Творительный', 'Предложный', 'Пример', 'Источник')
LOCAL = ('chief medical dwarf', 'expedition leader', 'broker', 'captain of the guard',
         'mayor', 'bookkeeper', 'manager', 'sheriff', 'militia commander', 'militia captain',
         'baron', 'monarch')


def glossary(grammar):
    """Keep ambiguous keys on separate rows. Only noun contexts have case columns."""
    def forms(noun):
        return [dec(grammar[b'inflect'](enc(noun), index)) for index in range(2, 7)]

    def domain(name):
        return {dec(k): dec(v) for k, v in grammar[b'd'][enc(name)].items()}

    offices = domain('office')
    structures = {k: v for gender in 'mfnp' for k, v in domain('fort_'+gender).items()}
    actions = domain('fort_work')
    if structures != BUILDINGS or any(offices.get(k) != v for k, v in OCCUPATIONS.items()):
        raise ValueError('Пересоберите перевод перед экспортом глоссария.')
    index = []
    for key, title in offices.items():
        source = 'legend_terms.tsv' if key in OCCUPATIONS else 'phrases.txt · office'
        index.append((key, 'Должность или титул', title, *forms(title), '', source))
    for key in LOCAL:
        title = dec(grammar[b'report_occupation'](enc(key)))
        index.append((key, 'Управление крепостью', title, *forms(title), '', 'names-en.tsv'))
    for key, title in domain('profession').items():
        index.append((key, 'Профессия в списке жителей', title, *([''] * 6), 'phrases.txt · profession'))
    for key, noun in structures.items():
        cases = forms(noun)
        example = f'Дварфы приостанавливают {actions[noun]} {cases[0]}.'
        index.append((key, 'Постройка или оборудование', noun, *cases, example, 'structures.tsv'))
    data = list(pairs())
    sections = {key: group for group, key, _ in data}
    for key, value in glossary_entries(data, reference()).items():
        if key in OCCUPATIONS:
            continue
        group = sections.get(key)
        source = 'legend_terms.tsv · '+group if group else 'dictionary.txt / exe_dict.txt'
        index.append((key, 'Справочник OmegaT', value, *([''] * 6), source))
    return sorted(index, key=lambda row: (row[0].casefold(), row[1], row[0]))


def export(path):
    from test_grammar import lua_init
    lua, _, grammar, _ = lua_init()
    entries = glossary(grammar)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.writer(stream, delimiter='\t', lineterminator='\n')
        writer.writerow(HEADER)
        writer.writerows(entries)
    print(path, len(entries), dict(Counter(r[1] for r in entries)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=OUT/'DF-RU-глоссарий.tsv')
    export(parser.parse_args().output)
