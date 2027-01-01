def apply(t):
    t.terms_tsv('world-events.tsv', layer='existing')

    # The agreement log inserts a person between the request and its verb.
    # Take the unpunctuated verb from the journal, including its revisions.
    for fragment, source in (
            (' asked that ', 'asked that'), (' requested that ', 'requested that'),
            (' retrieve ', 'retrieve'), (' make an offer of service', 'make an offer of service to'),
            (' in order to be brought to safety', 'in order to be brought to safety')):
        wording = t.value(source) or t.value(source, 'exe_dict')
        if not wording or fragment not in t.data['exe_dict']:
            raise ValueError(f'No agreement wording: {source!r}')
        prefix = ', ' if fragment.startswith(' in order to ') else ' '
        suffix = ' ' if fragment.endswith(' ') else ''
        t.term(fragment, prefix + wording + suffix, 'existing')
