def apply(t):
    t.terms_tsv('inventory.tsv', layer='existing')
    # The inventory also looks up the prompt with a literal * for the maximum.
    prompt = 'Pick up how many? (0-'
    t.term(prompt+'*', t.value(prompt)+'*', 'ui')
