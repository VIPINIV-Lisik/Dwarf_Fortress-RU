"""Offline checks for editable text and, optionally, the dictionaries of a fresh build."""
import argparse
import re
from collections import Counter
from pathlib import Path

from common import W, enc, load_terms, rows, term_rows

TERMS = W / 'edits/terms'
REVIEWS = W.parent / 'qa/reviewed.tsv'
WIDTHS = {'emotion-forms.tsv': 5, 'office-cases.tsv': 6, 'winter-cases.tsv': 6,
          'structures.tsv': 4, 'relative-remarks.tsv': 4}
NEGATIVE = re.compile(
    r"\b(?:not|little|without|never|cannot|no|none|nobody|nothing|neither|nor|nowhere|"
    r"hardly|barely|seldom|rarely)\b|n['’]t\b", re.I)
RUSSIAN = re.compile(
    r'\b(?:не|ни|нет|никто|ничто|ничего|ничем|никогда|нигде|никак\w*|нельзя|без\w*|мало\w*|'
    r'некого|некому|нечего|нечем|некуда|невозмож\w*|недоступ\w*|отсутств\w*|изредка|нечасто|еле|'
    r'редко|почти|слегка|чуть|лиш[её]\w*|меньше|плохо|слабо|едва)\b', re.I)
TAG = re.compile(r'\[[A-Z_]+:[^\]\r\n]*\]')
ARG = re.compile(r'\{([A-Z0-9]+)(?:[@:][^{}]+)?\}')
# Only unambiguous forms. "Все" and the genitive singular "колеса" are valid.
SPELLING = re.compile(r'\b(?:живет|путем|берет|еще)\b', re.I)


def arguments(s):
    return Counter(ARG.findall(s))


def flags(en, ru):
    if Counter(TAG.findall(en)) != Counter(TAG.findall(ru)):
        yield 'tags'
    # In questions about a topic, T consumes the theme prefix without
    # printing a word. The topic X itself must survive.
    if arguments(en.replace('{T@qtheme}{X}', '{X}')) != arguments(ru):
        yield 'arguments'
    if ru.count('{') != ru.count('}') and en not in ('String: Character 123', 'String: Character 125'):
        yield 'braces'
    if '  ' in ru.strip() and '  ' not in en:
        yield 'spaces'
    if NEGATIVE.search(TAG.sub('', en)) and not RUSSIAN.search(TAG.sub('', ru)):
        yield 'negation'
    if SPELLING.search(ru):
        yield 'yo'


def reviews(path):
    accepted = set()
    for i, line in enumerate(path.read_text('utf8').splitlines(), 1):
        category, en, ru = line.split('\t')
        entry = category, en, ru
        if entry in accepted or category not in ('negation', 'tags', 'spaces') or category not in flags(en, ru):
            raise ValueError(f'{path}:{i}: invalid or duplicate review')
        accepted.add(entry)
    return accepted


def inspect(name, entries, accepted, used, errors, width=2):
    seen = {}
    for i, fields in enumerate(entries, 1):
        at = f'{name}:{i}'
        if len(fields) != width or not fields[0]:
            errors.append(f'{at}: expected {width} fields and a key')
            continue
        key = fields[0]
        # DF uses these literals for filesystem paths. The UI dictionary
        # can translate the corresponding menu labels independently.
        if name == 'exe_dict' and re.fullmatch(r'autosave [123]?', key):
            errors.append(f'{at}: reserved save directory key {key!r}')
        if key in seen:
            # Three native empty suffixes follow non-empty workshop captions.
            if not (name == 'exe_dict' and key in ("'s Workshop", "'s Forge", "'s Shop")
                    and fields[-1] == '' and seen[key]):
                errors.append(f'{at}: duplicate key {key!r}')
        seen[key] = fields[-1]
        if width != 2 and name != 'wrap':
            continue
        en, ru = fields[-2:]
        for category in flags(en, ru):
            # Compare both texts. Native padding can vary by dictionary.
            entry = (category, en.strip(), ru.strip())
            if entry in accepted:
                used.add(entry)
            else:
                errors.append(f'{at}: {category} | {en!r} -> {ru!r}')


def check(build=None):
    errors, used = [], set()
    accepted = reviews(REVIEWS)
    files = sorted(TERMS.glob('*.tsv'))
    if not files:
        raise FileNotFoundError(TERMS)
    for path in files:
        width = WIDTHS.get(path.name, 2)
        # Resolve @term references before checking the actual words and tags.
        entries = list(load_terms(path.name).items() if width == 2 else term_rows(path.name, width))
        if not entries:
            errors.append(f'{path.name}: empty table')
        for fields in entries:
            enc('\t'.join(fields))
        inspect(path.name, entries, accepted, used, errors, width)
    if build:
        for name in ('dictionary', 'exe_dict', 'wrap'):
            inspect(name, rows(name, build), accepted, used, errors, 4 if name == 'wrap' else 2)
        for category, en, _ in sorted(accepted - used):
            errors.append(f'{REVIEWS.name}: obsolete review for {category} {en!r}')
    if errors:
        raise ValueError('\n'.join(errors))
    print(f'{len(files)} term tables, {len(used)} reviewed exceptions, build={bool(build)}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build', type=Path, help='Directory containing df-ru/')
    check(parser.parse_args().build)
