"""Share creature descriptions across English saves, Russian saves and new worlds."""
import re
from common import BASE, W

DESC=re.compile(r'(\[DESCRIPTION:)([^\]]+)(\])')


def clean(s):
    return ' '.join(s.split())


def glossary(path):
    entries=[line.split('\t') for line in (W/'edits'/path).read_text('utf8').splitlines() if line]
    edited=dict(entries)
    assert len(edited)==len(entries) and all(edited.values())
    assert all(clean(a)==a and clean(b)==b for a,b in entries)
    return edited


def descriptions(text):
    return {piece.partition(']')[0]:[clean(m[2]) for m in DESC.finditer(piece)]
            for piece in text.split('[CREATURE:')[1:]}


def apply(t):
    field=glossary('field_species.tsv')
    more=glossary('legacy_species.tsv')
    assert not field.keys() & more.keys()
    earlier={**field,**more}
    updated=glossary('release120_species.tsv')
    assert len(updated)==142
    edited={raw:updated.get(previous,previous) for raw,previous in earlier.items()}
    # Keep both the pre-1.1.5 RAW text and the Russian text stored in a
    # 1.1.5 save. Only the former needs to occur in the input RAW files.
    for previous,value in updated.items():
        if previous not in earlier.values():
            assert edited.setdefault(previous,value)==value
    old_short=glossary('bestiary_short.tsv')
    short={key:value for key,value in old_short.items() if key not in updated}
    for line in (W/'edits/release120.tsv').read_text('utf8').splitlines()[1:]:
        layer,key,value,ident=line.split('\t')
        if layer=='D/species_brief':
            assert key in updated.values() and key not in short, ident
            short[key]=value
    assert len(short)==len(old_short)==7
    seen=set()
    # Read English from the matching creature ID and description index. The
    # translated RAW can contain a different number of header/comment lines.
    saved=updated.copy()
    native_count=0
    def fix(m):
        old=clean(m[2])
        if old not in edited or old==edited[old]:
            return m[0]
        return m[1]+edited[old]+m[3]
    for file in sorted(BASE.glob('data/vanilla/*/objects/creature*.txt')):
        path=file.relative_to(BASE).as_posix()
        before=t.text(path)
        native=descriptions((t.original/path).read_bytes().decode('cp437'))
        local=descriptions(before)
        assert local.keys()==native.keys(),path
        for key,old in local.items():
            for raw,eng in zip(old,native[key],strict=True):
                if raw in edited:
                    seen.add(raw)
                new=edited.get(raw,raw)
                assert eng and eng.isascii() and new and not re.search('[a-zA-Z]',new),(key,eng,new)
                native_count+=1
                for text in (eng,raw):
                    if text!=new:
                        assert saved.setdefault(text,new)==new,(key,text)
        t.updatefile(path,DESC.sub(fix,before))
    assert seen==set(edited),set(edited)-seen
    assert not saved.keys() & set(saved.values()),'A replacement is also a source'
    assert set(short)<=set(saved.values())
    for key,ru in saved.items():
        t.domain('species_intro',key,ru)
    for key,ru in short.items():
        t.domain('species_brief',key,ru)
    t.meta['species_intro']={'checked':native_count,'updated':sum(a!=b for a,b in edited.items()),
                             'aliases':len(saved),'brief':len(short)}
