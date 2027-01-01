from common import load_terms, rows


def apply(t):
    t.terms_tsv('character.tsv', layer='both')
    t.terms_tsv('character-ui.tsv', layer='ui')
    # Keep DF's leading padding. The first control starts at column 29.
    axes = load_terms('personality.tsv')
    base = rows('exe_dict')
    labels = [base[i][0] for i in [*range(7770,7803), *range(7806,7822)]]
    assert list(axes) == labels
    for key, label in axes.items():
        assert len(label) <= 28, (key, label)
        t.term(key, label)
