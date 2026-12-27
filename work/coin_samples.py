"""Read the actual coin faces from archived player inventory inspections."""
from common import W, read


def coin_samples():
    for trial in ('tryBag10','tryBag11','tryBag6','tryBag7','tryBag8','tryCards1','tryCards2'):
        for index in (17,18,19):
            path=W/'screens'/trial/f'cardFields{index}.txt'
            source,=[s.split('\t',1)[1] for s in read(path).splitlines() if s.startswith('raw_description\t')]
            assert ' валюта ' in source and 'На лицевой стороне' in source and 'На оборотной стороне' in source
            assert '\t' not in source and '|' not in source
            yield source.strip()
    for trial in ('playCoinPre1','playCoinPreWide1',*(f'playIssuesPre{i}' for i in range(1,7)),
                  'playCoinN1','playCoinWideN1','playCoinN2','playCoinWideN2'):
        rows=read(W/'screens'/trial/'coinlines.txt').splitlines()
        coins={v[0]:v[3].strip() for r in rows if r and (v:=r.split('\t'))[0] in ('gold','silver')}
        assert set(coins)=={'gold','silver'},trial
        for key in ('gold','silver'):
            source=coins[key]
            assert ' валюта ' in source and 'На лицевой стороне' in source and 'На оборотной стороне' in source
            assert '\t' not in source and '|' not in source
            yield source
