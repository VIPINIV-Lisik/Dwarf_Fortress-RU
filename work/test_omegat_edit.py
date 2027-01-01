"""Round-trip a saved editor correction through the actual OmegaT console in isolation."""

import tempfile
from pathlib import Path

import omegat_project as ot
from common import W, to_tsv, write


def check(home, root):
    ot.PROJECT = root/'Перевод игры'
    ot.SETTINGS = root/'profile'
    ot.TERMS = root/'terms.tsv'
    en = 'gave up being a {1} to become a {2} in'
    data = [('occupation','beekeeper','пчеловод'),
            ('career',en,'оставляет работу {1} и становится {2} в'),
            ('site','hamlet','селение')]
    write(ot.TERMS, to_tsv(data))
    ot.prepare(data)
    saved = ot.PROJECT/'omegat/project_save.tmx'
    personal = ot.PROJECT/'glossary/glossary.txt'
    write(personal, 'bee\tпчела\tСловарь редактора\n')
    ot.tmx(saved,[('beekeeper','пасечник')])
    original = {p:p.read_bytes() for p in (saved,personal,ot.TERMS)}
    try:
        ot.compile_project(home,data)
    except SystemExit as exc:
        assert '--apply' in str(exc), exc
    else:
        raise AssertionError('The saved edit was ignored')
    assert all(p.read_bytes()==v for p,v in original.items())
    ot.compile_project(home,data,True)
    accepted = list(ot.pairs())
    assert accepted == [('occupation','beekeeper','пасечник'),*data[1:]]
    before = ot.TERMS.read_bytes()
    ot.prepare(accepted)
    ot.compile_project(home,accepted,True)
    assert ot.TERMS.read_bytes()==before
    assert all(p.read_bytes()==original[p] for p in (saved,personal))
    # A legitimate second change must not slip in with a damaged segment.
    for bad,errors in [
        ('оставляет работу {2} и становится {1} в',('Tag validation failed','placeholder')),
        ('оставляет работу {1} и становится {2} in',('Expected a Russian translation',)),
    ]:
        ot.tmx(saved,[('beekeeper','пчеловод'),(en,bad)])
        try:
            ot.compile_project(home,accepted,True)
        except ValueError as exc:
            assert any(s in str(exc) for s in errors), exc
        else:
            raise AssertionError(f'Invalid template imported: {bad}')
        assert ot.TERMS.read_bytes()==before and personal.read_bytes()==original[personal]
    print('OmegaT editor verified: preview, import, repeat, personal glossary, invalid batch rejected')


if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=W/'staging',prefix='qa-omegat-') as path:
        check(ot.default_home().resolve(),Path(path))
