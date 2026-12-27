"""Cross-check a real couple formed while the QA fortress was running."""
from common import sys
from evidence import Evidence


def check(trial):
    t = Evidence(trial)
    ok, stats = t.expect, t.stats
    rows = t.table('relations')
    owners = {r[0]: r[2] for r in rows if r[1] == 'P'}
    cards = {}
    for key, uid in owners.items():
        w, _, page = t.snap('Unit' + key.removeprefix('Relations'))
        name = page[6][w-84:w-31].strip().split(',')[0]
        gloss = page[7][w-84:w-31].strip().strip('"')
        cards[uid] = (name, gloss, [line[w-97:w-67].rstrip() for line in page[18:23]])
    links = set()
    for r in rows:
        if r[1] != 'R' or r[5] != '10':
            continue
        owner = owners[r[0]]
        other = r[3]
        if other not in cards:
            continue
        links.add((owner, other))
        native, gloss, _ = cards[other]
        family = cards[owner][2]
        ok(native == r[-1].split(',')[0], 'relationship name', owner, other, native, r[-1])
        ok(family[:2] == ['Пара: ' + native, '«' + gloss + '»'], 'partner name', owner, other, family[:2], native, gloss)
        stats['links'] += 1
    for u, v in links:
        ok((v, u) in links, 'one-way record', u, v)
    for uid, (_, _, family) in cards.items():
        if not any(k == uid for k,v in links):
            ok(not any(x.startswith('«') for x in family), 'extra caption', uid, family)
    ok(len(owners) == len(cards) == 7 and len(links) >= 2, 'no test couple formed')
    return t.result('resident-pairs')


if __name__ == '__main__':
    assert sys.argv[1:]
    sys.exit(not all([check(tag) for tag in sys.argv[1:]]))
