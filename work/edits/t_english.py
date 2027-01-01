"""Inflect English-world terms only at build time. No Python in the game."""
import re
from common import W, enc, dec, load_terms, to_tsv
from beast_forms import cases, morph
from omegat_project import pairs
from edits._glossary import office_cases


def nominative(word, parts):
    return next((p for p in morph.parse(word)
                 if p.tag.POS in parts and p.tag.case=='nomn' and p.tag.number=='sing'),None)


def role_forms(text):
    if text.startswith('гончая '):
        return [s+text[6:] for s in ('гончая','гончей','гончей','гончую','гончей','гончей')]
    if text=='управляющая':
        return ['управляющая','управляющей','управляющей','управляющую','управляющей','управляющей']
    if text=='демон-варан':
        return [a+'-'+b for a,b in zip(role_forms('демон'),role_forms('варан'))]
    words=text.split()
    adjective=nominative(words[0],('ADJF','PRTF')) if len(words)>1 else None
    head=int(adjective is not None)
    # Огр follows the same animate declension as тигр, and may be absent
    # from the installed morphology dictionary.
    ogre=words[head]=='огр'
    invariant=words[head]=='банши'
    noun=nominative('тигр' if ogre else 'фея' if invariant else words[head],('NOUN',))
    if not noun:
        raise ValueError(f'No nominative noun in {text}')
    result=[]
    for case in cases:
        pieces=words.copy()
        if adjective:
            tags={'sing',case,noun.tag.gender}
            if case=='accs' and noun.tag.gender=='masc':
                tags.add('anim')
            pieces[0]=adjective.inflect(tags).word
        pieces[head]=noun.inflect({'sing',case}).word
        if case=='accs' and noun.tag.gender=='masc' and not words[head].endswith(('а','я')):
            pieces[head]=noun.inflect({'sing','gent'}).word
        if ogre:
            pieces[head]='о'+pieces[head][2:]
        if invariant:
            pieces[head]=words[head]
        result.append(' '.join(pieces))
    if result[0]!=text:
        raise ValueError((text,result))
    return result


def shade_forms(text):
    if text.startswith('цвета '):
        return [text,text,text,'цветом '+text[6:]]
    prefix,sep,word=text.rpartition('-')
    adj=nominative(word,('ADJF',))
    if not adj:
        raise ValueError(f'No color adjective in {text}')
    return [text]+[prefix+sep+adj.inflect(tags).word for tags in (
        {'sing','femn','nomn'}, {'plur','nomn'}, {'sing','masc','ablt'})]


def site_forms(text):
    """Keep place names intact and decline only their descriptive noun phrase."""
    words=text.split()
    # «Ямы» here are pits (яма), not historical post stations (ям).
    lemma={'ямы':'яма'}.get(words[-1])
    head=next((p for p in morph.parse(words[-1]) if p.tag.POS=='NOUN'
               and (not lemma or p.normal_form==lemma)
               and p.tag.case=='nomn' and p.tag.animacy=='inan'),None)
    if not head:
        raise ValueError(f'No place noun in {text}')
    number=head.tag.number
    result=[text]
    for case in ('accs','loct','gent'):
        tags={case,number}
        if number=='sing':
            tags.add(head.tag.gender)
        if case=='accs' and (number=='plur' or head.tag.gender=='masc'):
            tags.add('inan')
        row=[]
        for adj in words[:-1]:
            item=next((p for p in morph.parse(adj) if p.tag.POS in ('ADJF','PRTF')
                       and p.tag.case=='nomn' and p.tag.number==number
                       and (number=='plur' or p.tag.gender==head.tag.gender)),None)
            if not item or not item.inflect(tags):
                raise ValueError(f'Check agreement in {text}')
            row.append(item.inflect(tags).word)
        row.append(head.inflect({case,number}).word)
        result.append(' '.join(row))
    return result


# Ambiguous noun heads, e.g. яма/ям, or fixed multiword terms the automatic
# analyser cannot resolve. Use the complete title, never individual words.
TOPIC_FORMS = {}
for line in (W/'edits/topic_forms.tsv').read_text('utf8').splitlines():
    *forms, gender = line.split('\t')
    assert len(forms) == 6 and gender in ('m','f','n','p') and forms[0] not in TOPIC_FORMS
    TOPIC_FORMS[forms[0]] = forms, gender


def topic_entry(text):
    """Inflect each head in a title, leaving dependent genitives in place."""
    if text.lower() in TOPIC_FORMS:
        return TOPIC_FORMS[text.lower()]
    if ' и ' in text:
        groups=[topic_forms(x) for x in text.split(' и ')]
        return [' и '.join(row) for row in zip(*groups,strict=True)],'p'
    lower=text[:1].lower()+text[1:]
    if lower=='всё':
        return 'всё всего всему всё всем всём'.split(),'n'
    if lower=='ничто':
        return 'ничто ничего ничему ничто ничем ничём'.split(),'n'
    if lower=='ходы':
        return ['ходы','ходов','ходам','ходы','ходами','ходах'],'p'
    if lower=='осадки':
        return ['осадки','осадков','осадкам','осадки','осадками','осадках'],'p'
    if lower=='кузнечные мехи':
        return ['кузнечные мехи','кузнечных мехов','кузнечным мехам',
                'кузнечные мехи','кузнечными мехами','кузнечных мехах'],'p'
    if lower.lower()=='путь луны':
        return [s+' Луны' for s in 'путь пути пути путь путём пути'.split()],'m'
    parts=lower.split()
    def candidates(word,tags):
        return [p for p in morph.parse(word.lower()) if p.tag.case=='nomn' and p.tag.POS in tags]
    head=0
    along=[]
    nouns=candidates(parts[0],['NOUN'])
    if len(parts)>1 and candidates(parts[0],['ADJF','PRTF']) and candidates(parts[1],['NOUN']):
        along=candidates(parts[0],['ADJF','PRTF'])
        nouns=candidates(parts[1],['NOUN'])
        head=1
    if not nouns and len(parts)==1:
        nouns=candidates(parts[0],['ADJF','PRTF'])
    if not nouns:
        raise ValueError(f'No nominative head in title: {text}')
    noun=nouns[0]
    number=noun.tag.number
    gender=noun.tag.gender if number=='sing' else None
    if along:
        adjective=next((x for x in along if x.tag.number==number and (not gender or x.tag.gender==gender)),None)
        if not adjective:
            raise ValueError(f'Check agreement in title: {text}')
    result=[]
    for case in cases:
        words=parts.copy()
        tags={number,case}
        if gender and noun.tag.POS!='NOUN':
            tags.add(gender)
        if noun.tag.POS!='NOUN' and case=='accs' and (number=='plur' or gender=='masc'):
            tags.add('anim' if lower=='верующий' else 'inan')
        piece=noun.inflect(tags)
        if not piece:
            raise ValueError((text,tags))
        value=piece.word
        words[head]=value.capitalize() if parts[head] in ('Солнце','Луна') or lower in ('солнце','луна') else value
        if along:
            if gender:
                tags.add(gender)
            if case=='accs' and (number=='plur' or gender=='masc'):
                tags.add(noun.tag.animacy or 'inan')
            words[0]=adjective.inflect(tags).word
        result.append(' '.join(words))
    if result[0].lower()!=text.lower():
        raise ValueError((text,result))
    return result,{'masc':'m','femn':'f','neut':'n',None:'p'}[gender]


def topic_forms(text):
    return topic_entry(text)[0]


def name_roots(t):
    """Pair the same RAW tokens, including accented CP437 forms in old saves."""
    for language in ('DWARF','GOBLIN','ELF','HUMAN'):
        path=f'data/vanilla/vanilla_languages/objects/language_{language}.txt'
        pattern=r'\[T_WORD:([^:]+):([^\]]+)\]'
        old=dict(re.findall(pattern,dec((t.original/path).read_bytes())))
        translated=dict(re.findall(pattern,t.text(path)))
        if not old or old.keys()!=translated.keys():
            raise ValueError(f'Unpaired language roots: {language}')
        for token,value in sorted(old.items()):
            yield language,value,translated[token]


def past_predicates():
    """Editors choose the aspect. Only inflect the selected predicate at build time."""
    seen = set()
    for present, past in load_terms('legend-past.tsv').items():
        plural = {word.word for p in morph.parse(present)
                  if {'VERB', 'pres', 'sing', '3per'} in p.tag
                  and (word := p.inflect({'plur', '3per'}))}
        forms = set()
        for p in morph.parse(past):
            if {'VERB', 'past', 'masc'} in p.tag:
                rest = [p.inflect(tags) for tags in ({'sing', 'femn'}, {'sing', 'neut'}, {'plur'})]
                if all(rest):
                    forms.add((past, *(v.word for v in rest)))
        if len(plural) != 1 or len(forms) != 1 or seen.intersection(plural | {present}):
            raise ValueError(f'Check legend-past.tsv: {present} / {past}')
        seen.update(plural | {present})
        yield ['past', present, *plural, *next(iter(forms))]


def apply(t):
    table=[]
    table.extend(past_predicates())
    topics={}
    # Native job labels can already be in Russian on a page where the event
    # around them is still English. Generate missing animate forms once.
    jobs=('разносчик,бронник,варщик поташа,варщик щёлока,ветеринар,дояр,дрессировщик,дубильщик,'
          'егерь,земледелец,инженер,кастратор,кожевник,косторез,ловчий,мельник,молотильщик,'
          'мыловар,оружейник,паломник,пивовар,портной,препаратор животных,препаратор рыбы,'
          'прессовщик,прядильщик,пчеловод,рыбопромысловик,стригальщик,сыровар,танцор,травник,'
          'трактирщик,углежог,химик,чеканщик,чистильщик рыбы,разведчик,астроном,географ,'
          'изготовитель луков,историк,математик,натуралист,огранщик,преступница,трактирщица,'
          'прядильщица,танцовщица,охотница,травница,доярка,паломница,монахиня,поэтесса,'
          'разведчица,пророчица,дрессировщица,земледелица,разносчица,торговка,рыбачка,'
          'писательница,портниха,управляющая,искательница приключений,наёмница,воровка').split(',')
    for job in jobs:
        table.append(['job',*role_forms(job)])
    materials={r[1]:r[3] for r in t.tables['agree'] if r[0]=='M' and r[3]}
    known={r[2]:r[3] for r in t.dprep if r[1]=='office'}
    for section,en,ru in pairs():
        if section in ('book','topic') and en not in ('Awe-inspiring','Untitled'):
            forms,gender=topic_entry(ru)
            topics[en]=[*forms,gender]
        if section.startswith('title'):
            if section[5:] not in cases or en.count('{1}')!=1:
                raise ValueError(f'Title template needs a case and a single subject: {section} {en}')
        if section=='book':
            continue
        if section=='occupation':
            if en in known and ru!=known[en]:
                raise ValueError(f'Conflicting title for {en!r}: {ru!r} / {known[en]!r}')
            if en not in known:
                t.domain('office',en,ru)
        if section in ('role','lineage'):
            table.append([section,en,*role_forms(ru)])
        elif section in ('site','structure'):
            if section=='structure' and ru in ('зал гильдии','шпиль преисподней'):
                head,tail=ru.split()
                forms=[form+' '+tail for form in site_forms(head)]
            else:
                forms=site_forms(ru)
            table.append([section,en,*forms])
        elif section=='shape':
            head=nominative(ru.split()[-1],('NOUN',))
            gender='masc' if ru=='лори' else head.tag.gender
            table.append([section,en,ru,gender])
        elif section=='shade':
            table.append([section,en.removesuffix('-colored'),*shade_forms(ru)])
        elif section=='material':
            gen=materials.get(ru)
            if not gen:
                gen=role_forms(ru)[1] if ' ' in ru else nominative(ru,('NOUN',)).inflect({'sing','gent'}).word
            table.append([section,en,ru,gen])
        else:
            table.append([section,en,ru])
    office_cases(t)
    output=to_tsv(table)
    enc(output)
    t.extra['df-ru/adaptation/legend_terms.tsv']=output
    t.extra['df-ru/adaptation/topics.tsv']=to_tsv((k,*v) for k,v in sorted(topics.items()))
    names=list(name_roots(t))
    t.extra['df-ru/adaptation/name_roots.tsv']=to_tsv(names)
    t.meta['paired_name_roots']=len(names)
