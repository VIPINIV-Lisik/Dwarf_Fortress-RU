"""Use the same action and reason in the task list and in cancellations."""

from collections import defaultdict

from common import load_terms, to_tsv

JOBS = load_terms('fortress-jobs.tsv')

REASONS = load_terms('fortress-reasons.tsv')


def reason_keys(t):
    # A saved notice can contain the wording of either original dictionary,
    # the phrase table, or an earlier release of this edit.
    labels = defaultdict(set)
    labels['ведро нужно опорожнить'].add('Bucket full of extraneous material')
    labels['просьба больше не актуальна'].add('No longer requested')
    # This is also the complete translation of "Needs bag of plaster
    # powder". A generic request does not say the powder is for a cast.
    labels['нужен мешок с гипсовым порошком'].add('Needs {X}')
    current = {}
    for row in t.tables['phrases']:
        if row[:2] != ['D', 'reason'] or '{' in row[2]:
            continue
        key, value = row[2:4]
        current[key] = REASONS.get(key, value).lower()
        labels[current[key]].add(key)
        labels[value.lower()].add(key)
        for tag in ('dictionary', 'exe_dict'):
            for entry in t.data[tag].get(key, ()):
                if entry[1]:
                    labels[entry[1].lower()].add(key)
    # Shared status labels (e.g. exhausted) can have been edited already.
    # Include the upstream wording without taking ownership of those keys.
    for _, tag, key, old, _ in t.changes:
        if tag in ('dictionary', 'exe_dict', 'D/reason') and key in current and old:
            labels[old.lower()].add(key)
    for label, keys in sorted(labels.items()):
        # E.g. «напуган» could mean Terrified or Horrified.
        if len(keys) == 1:
            key, = keys
            if key in current and label != current[key]:
                yield label, key


def apply(t):
    t.extra['df-ru/adaptation/reason-keys.tsv'] = to_tsv(reason_keys(t))
    for domain, entries in [('job', JOBS), ('reason', REASONS)]:
        found = set()
        for row in t.tables['phrases']:
            if row[:2] == ['D', domain] and row[2] in entries:
                key = row[2]
                found.add(key)
                t.change(row, 3, entries[key], 'D/'+domain, key)
                t.term(key, entries[key], 'existing')
        assert found == set(entries), set(entries)-found
