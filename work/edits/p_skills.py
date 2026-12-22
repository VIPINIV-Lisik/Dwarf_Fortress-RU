from common import *

def apply(t):
    # Both DF captions (skill and profession) can be used after the same
    # English phrase. These keys affect skill announcements only.
    src=(W/'adaptation/skills.lua').read_text('utf8')
    block=src.split('local skills={',1)[1].split('}',1)[0]
    names=dict(re.findall(r"([A-Z_]+)='([^']+)'",block))
    data=(W/'edits/skill-terms.tsv').read_text('utf8').splitlines()
    aliases={}
    for line in data:
        code,*terms=line.split('\t')
        assert len(terms)>=2 and code in names
        for term in terms:
            for spelling in (term,term.lower()):
                assert term and aliases.get(spelling,code)==code
                aliases[spelling]=code
    assert len(names)==137 and set(names)==set(aliases.values())
    original={r[2]:r for r in t.tables['phrases'] if r[:2]==['D','skill']}
    assert original.keys()-aliases.keys()=={f'skill {i}' for i in range(1,11)}
    translated=collections.defaultdict(set)
    for k,row in original.items():
        if k in aliases:translated[row[3].lower()].add(aliases[k])
    for code,ru in names.items():
        translated[ru.lower()].add(code)
    # A translated occupation can be ambiguous (e.g. 'лучник' can describe
    # the Bow or Ranged Combat skill). Do not guess from the Russian noun.
    for caption,codes in translated.items():
        if len(codes)==1:
            code=next(iter(codes))
            aliases[caption]=aliases[caption.capitalize()]=code
    for term,code in aliases.items():
        if term in original:
            t.change(original[term],3,names[code],'D/skill',term)
        else:
            t.domain('skill',term,names[code])
    t.meta['skill_speech']={'skills':len(names),'forms':len(aliases)}
