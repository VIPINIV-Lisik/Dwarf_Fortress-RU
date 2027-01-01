"""Adventure setup, biography, traits and social ties."""


def apply(t):
    # The lowercase "specific person" follows the verb on the Select button.
    # The title in the list and the button therefore take different cases.
    t.terms_tsv('hero-creation.tsv', layer='existing')
    t.terms_tsv('hero-relationships.tsv', layer='existing')
    t.terms_tsv('hero-overview.tsv', layer='existing')
    # X18xx follows "feels" and takes an object. X109xx lists emotions
    # independently, in the nominative like the D/memory headings.
    t.terms_tsv('hero-emotions.tsv', layer='existing')
    # X1462, X1474 and X1480 really contain "according", "Moted" and
    # "oppositoin". Match the fame levels of the short titles X293/X154.
    t.terms_tsv('hero-reputation.tsv', layer='existing')
