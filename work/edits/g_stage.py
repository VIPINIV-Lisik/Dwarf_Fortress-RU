from common import load_terms


def form_descriptions(t):
    # The EXE often stores the spaces between sentences in the key itself.
    # Keep each original spelling, including both spaces after a full stop.
    variants = {}
    for layer in ('dictionary', 'exe_dict'):
        for key in t.data[layer]:
            variants.setdefault(key.strip(' '), set()).add(key)
    for table in ('music-forms.tsv', 'poetic-forms.tsv'):
        for text, value in load_terms(table).items():
            if text not in variants:
                raise ValueError(f'{table}: unknown source {text!r}')
            for key in sorted(variants[text]):
                t.term(key, key.replace(text, value), 'existing')


def verse_lines(t):
    # The unqualified word "foot" also occurs in the anatomy dictionary.
    # Translate it as a metrical foot only within a complete line count.
    for source, target in load_terms('verse-lines.tsv').items():
        head, unit = source.split('{N@num}')
        label = ' syllables.  ' if unit == ' syllables.' else unit.strip(' .')
        translated = t.value(label, 'exe_dict').strip(' .')
        for start in (head, t.value(head, 'exe_dict')):
            for end in (unit, ' ' + translated + '.'):
                t.pattern(start + '{N@num}' + end, target, promote=True)


def apply(t):
    t.terms_tsv('performances.tsv', layer='existing')
    form_descriptions(t)
    verse_lines(t)

