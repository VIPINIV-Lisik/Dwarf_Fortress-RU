"""Character summaries, dreams and their interaction with cultural values."""

import collections
import re
import sys

from common import BUILD, REP, W, dec, enc, to_tsv, write
from evidence import Evidence


def clean(text):
    return ' '.join(text.replace('|',' ').split())


def load():
    from lupa.lua53 import LuaRuntime
    lua=LuaRuntime(encoding=None)
    path=BUILD/'df-ru'
    prefix=(path.relative_to(W.parent).as_posix()+'/').encode('ascii')

    def module(name):
        src=(path/'adaptation'/(name+'.lua')).read_bytes()
        return lua.execute(src.replace(b"'df-ru/",b"'"+prefix))

    grammar=module('grammar')
    grammar[b'load'](prefix+b'phrases.txt')
    for name in ('bestiary','english','prose','character'):
        mod=module(name)(grammar)

    def convert(source,sex):
        return clean(dec(mod[b'personality_text'](enc(clean(source)),int(sex)) or b''))
    return grammar,convert


def valid(text):
    return text and text.endswith(('.','!','?')) and not re.search(
        r'[A-Za-z{}]|\.\.\.| [.,]|[.!?] [а-яё]|\b(\w+) \1\b',text)


def templates(grammar,convert):
    counts=collections.Counter()
    errors=[]
    for g,(sex,subj,pos,obj,pron,past,owner) in enumerate((
        (1,'he','his','him','Он','мечтал','его'),
        (0,'she','her','her','Она','мечтала','её'),
        (-1,'it','its','it','Оно','мечтало','его')),1):
        keys={'p':subj,'pos':pos,'obj':obj,'refl':obj+'self','X':'craft'}
        start=subj.capitalize()+' '
        for key in ('dream','value','facet','conflict'):
            for raw,word in grammar[b'd'][enc(key)].items():
                part=re.sub(r'\{(\w+)\}',lambda m:keys[m[1]],dec(raw))
                expect=dec(grammar[b'render'](word,g))
                if key=='dream':
                    assert expect.startswith('мечтает ')
                    realized=pron+' '+past+' '+expect.removeprefix('мечтает ')+', и '+owner+' мечта сбылась.'
                    variants=[(start+part+'.',pron+' '+expect+'.'),
                              (start+part+', and this dream was realized.',realized)]
                elif key=='facet':
                    variants=[(start+part+'.',expect)]
                elif key=='value':
                    variants=[(start+'personally '+part+'.',expect),
                              ('Like others in '+pos+' culture, '+subj+' '+part+'.',expect)]
                else:
                    variants=[(start+'is bashful, '+link+' '+part+'.',expect)
                              for link in ('and','though','although','even though')]
                    long_clause='revels in chaos and discord, and '+subj+' encourages it whenever possible'
                    variants.extend((start+long_clause+', '+link+' '+part+'.',expect)
                                    for link in ('and','though','although','even though'))
                for src,want in variants:
                    result=convert(src,sex)
                    matches=(result==want if key=='dream' else want.lower() in result.lower())
                    if key=='conflict':
                        lead='упивается хаосом и разжигает раздоры при каждом удобном случае' if long_clause in src else 'легко смущается'
                        joiner='и' if src.endswith(', and '+part+'.') else 'хотя'
                        matches=matches and lead+', '+joiner+' '+expect in result
                    if not matches or not valid(result):
                        errors.append((src,want,result))
                    counts[key]+=1
    print('Character clauses',dict(counts),'failures',len(errors))
    assert not errors,errors[:3]
    assert counts['dream']==72 and counts['facet']>=942 and counts['value']>=1392 and counts['conflict']>=1008
    coordinated_values(convert)


def coordinated_values(convert):
    examples=[
        ('values family and values knowledge','семью и знания'),
        ('values family, values knowledge and values leisure time','семью, знания и свободное время'),
        ('finds merrymaking and partying worthwhile activities and values leisure time',
         'праздники и веселье, а также свободное время'),
        ('values family and values tranquility and a peaceful day','семью, а также покой и безмятежные дни'),
        ('respects fair-dealing and fair-play, values cooperation, finds merrymaking and partying worthwhile activities and values leisure time',
         'честную игру и порядочность в делах, совместный труд, праздники и веселье, а также свободное время'),
        ('respects fair-dealing and fair-play, values family and values knowledge',
         'честную игру и порядочность в делах, семью и знания'),
        ('values decorum, dignity and proper behavior and respects fair-dealing and fair-play',
         'хорошие манеры и чувство собственного достоинства, а также честную игру и порядочность в делах'),
    ]
    craft='ставит мастерство превыше всего и славит талантливых ремесленников за их шедевры'
    society='считает идеальным общество, где царят мир и порядок, а разногласиям нет места'
    n=0
    errors=[]
    for sex,p,pos,pron in ((1,'he','his','он'),(0,'she','her','она'),(-1,'it','its','оно')):
        for start,prefix in ((p.capitalize()+' personally ','Лично '),
                             ('Like others in '+pos+' culture, '+p+' ','Как и большинство соотечественников, ')):
            for raw,want in examples:
                n+=1
                expected=prefix+pron+' ценит '+want+'.'
                result=convert(start+raw+'.',sex)
                if result!=expected:
                    errors.append((result,expected))
            for raw,want in [
                ('holds craftsmanship to be of the highest ideals and celebrates talented artisans and their masterworks',craft),
                ('holds ремесленникship to be of the highest ideals and celebrates talented artisans and their masterworks',craft),
                ('strongly believes that a peaceful and ordered society without dissent is best',society),
            ]:
                n+=1
                expected=prefix+pron+' '+want+'.'
                result=convert(start+raw+'.',sex)
                if result!=expected:
                    errors.append((result,expected))
        adjective={1:'одержим',0:'одержима',-1:'одержимо'}[sex]
        result=convert(p.capitalize()+' is absorbed in delusions of self-importance.',sex)
        expected=f'{pron.capitalize()} {adjective} мыслью о собственном величии.'
        n+=1
        if result!=expected:
            errors.append((result,expected))
        clause='hates vows, obligations, promises and other binding elements that could restrict '
        for tail in (pos+' life',{1:'him',0:'her',-1:'it'}[sex]):
            result=convert(p.capitalize()+' '+clause+tail+'.',sex)
            owner='её' if sex==0 else 'его'
            expected=pron.capitalize()+' ненавидит клятвы, обещания и прочие обязательства, которые могут ограничить '+owner+' свободу.'
            n+=1
            if result!=expected:
                errors.append((result,expected))
    print('Values, lists and traits',n,'failures',len(errors))
    assert not errors,errors[:2]


GOALS={
    2:'обзавестись семьёй и вырастить детей',
    3:'править миром',
    4:'создать великое произведение искусства',
    5:'однажды создать шедевр своими руками',
    6:'установить прочный мир на всей земле',
    7:'стать легендарным воином',
    8:'в совершенстве овладеть каким-нибудь делом',
    9:'влюбиться',
    10:'своими глазами увидеть чудеса природы',
    12:'совершить великое открытие',
    13:'занять высокое положение в обществе',
    14:'ввергнуть весь мир в хаос',
}


def check_view(test,tag,lines,dimensions,offsets):
    """Compare rendered lines individually, including padding between DF text boxes."""
    w,h,page=test.snap(tag)
    x={160:16,170:19,192:26}[w]
    span=h-35
    content=[line.strip() for line in lines]
    def frame(name,view,start):
        actual=[row[x:x+75].strip() for row in view[17:h-18]]
        expected=(content+['']*span)[start:start+span]
        if actual!=expected:
            i=next(i for i,(a,b) in enumerate(zip(actual,expected)) if a!=b)
            test.expect(False,name,'line',start+i,actual[i],expected[i])
        test.expect('Сменить мечту или цель' in view[h-10] and 'Случайный характер' in view[h-7]
                    and 'Принять характер' in view[h-3],name,'controls')
    frame(tag,page,0)
    if dimensions:
        test.expect(dimensions==(sum(bool(v) for v in content),span,0,len(content)),
                    tag,'scroll bounds',dimensions,len(content))
    end=len(content)
    while end and not content[end-1]:
        end-=1
    covered=span
    for name,start,actual_start in offsets:
        test.expect(0<start<=covered and start==actual_start and start+span>covered,
                    tag,'scroll',name,start,actual_start,covered)
        tw,th,tail=test.snap(name)
        test.expect((w,h)==(tw,th),name,'screen size')
        frame(name,tail,start)
        covered=start+span
        test.stats['scrolled']+=1
    test.expect(covered>=end,tag,'missing lines',end-covered)
    test.stats['lines']+=sum(bool(v) for v in content)


def panels(trial,convert=None):
    test=Evidence(trial)
    source=convert is not None
    plan=test.raw('plan')
    status=test.raw('status')
    profile=re.search(r'^pickhero (\w+)$',plan,re.M)
    marker=re.search(r'^savecheck (region\d+) (\d+)$',plan,re.M)
    test.expect(profile and 'verified race '+profile[1]+' slot ' in status,'race')
    test.expect(marker and f'verified {marker[1]} year {marker[2]} sites ' in status,'world')
    sections=('personal_values_text','personality_text','civ_values_text')
    groups=[]
    breaks=[]
    sexes=set()
    for key,sex_code,raw in test.table('stories'):
        if key=='appearance_text':
            groups.append({})
            breaks.append({})
        assert groups,(trial,'missing appearance field',key)
        test.expect(key not in groups[-1],'duplicate field',len(groups),key)
        sexes.add(sex_code)
        groups[-1][key]=clean(raw)
        breaks[-1][key]=raw.split('|')
    test.expect(len(sexes)==1 and sexes<={'-1','0','1'},'sex changed',sexes)
    sex=next(iter(sexes))
    test.expect(len(groups)==(161 if source else 42),'profile count',len(groups))
    outsider=bool(re.search(r'Вы здесь (?:чужак|чужая)\.',groups[0].get('background_text','')))
    test.expect(outsider==(profile[1]=='HUMAN' and marker[1]=='region20701'),'background',profile[1],marker[1])
    data=[]
    traits=set()
    objectives=set()
    previous_values=previous_goal=''
    changes=0
    native=0
    states={}
    dimensions={}
    offsets=collections.defaultdict(list)
    goals=collections.defaultdict(list)
    if 'mindstate ' in plan:
        for key,kind,*row in test.table('mindState'):
            if kind=='A':
                test.expect(key not in states,key,'duplicate goal record')
                states[key]=tuple(map(int,row))
            if kind=='G' and row[1]=='type':
                goals[key].append(int(row[2]))
            if kind=='S':
                dimensions[key]=tuple(map(int,row))
            if kind=='P':
                offsets[key].append((row[0],int(row[1]),int(row[2])))
        test.expect(len(states)==len(groups),'goal records',len(states))
    for i,parts in enumerate(groups):
        returning=not source and i==len(groups)-1
        tag='mindReturn' if returning else 'mind'+str(i)
        test.expect(bool(parts.get('personality_text')),tag,'missing personality')
        test.expect(('civ_values_text' in parts)!=outsider,tag,'culture and origin')
        # DF can leave this entire box empty, even without the Lua
        # translation. A present box with blank text is a separate error.
        if 'personal_values_text' not in parts:
            test.stats['empty_personal_box']+=1
        for key in sections:
            if key in parts:
                test.expect(bool(parts[key]),tag,'blank section',key)
        test.expect(parts.get('appearance_text')==groups[0].get('appearance_text'),tag,'appearance')
        test.expect(parts.get('background_text')==groups[0].get('background_text'),tag,'background')
        values=goal=''
        for key in sections:
            raw=parts.get(key,'')
            if not raw:
                continue
            if re.search(r'[a-zA-Z]',raw):
                native+=1
            translated=convert(raw,sex) if source else raw
            test.expect(valid(translated),tag,key,'text',translated)
            data.append([tag,key,sex,raw,translated])
            test.stats[key]+=1
            if key=='personality_text':
                traits.add(translated)
            if key=='personal_values_text':
                # Only a final sentence of its own is a dream. Some
                # value statements also use the verb «мечтать».
                match=re.search(r'(?:^|\. )(?:Он|Она|Оно) мечтает ([^.]+)\.$',translated)
                values=translated[:match.start()] if match else translated.rstrip('.')
                if match:
                    goal=match[1]
                    objectives.add(goal)
        if states:
            civ,n_needs,n_goals,n_values=states[tag]
            test.expect((civ==-1)==outsider,tag,'civilization',civ)
            test.expect(n_goals==len(goals[tag]) and n_goals<=1,tag,'goal count',n_goals)
            expected=GOALS.get(goals[tag][0]) if goals[tag] else ''
            if not source and goals[tag]:
                old_goals={5:'однажды сотворить шедевр',6:'навсегда положить конец войнам'}
                if goal==old_goals.get(goals[tag][0]):
                    expected=goal
            test.expect(goal==expected,tag,'goal text',goals[tag],expected,goal)
            test.stats['checked_goals']+=1
        if i and i%2==0:
            test.expect(groups[i-1].get('personality_text')==parts.get('personality_text'),tag,'dream changed personality')
            test.expect(groups[i-1].get('civ_values_text')==parts.get('civ_values_text'),tag,'dream changed culture')
            test.expect(values==previous_values,tag,'dream changed values',values,previous_values)
            if goal!=previous_goal:
                changes+=1
        previous_values,previous_goal=values,goal
        if returning:
            test.expect(groups[i-1]==parts,tag,'reopened sheet')
        if not source:
            lines=[v for section in sections for v in breaks[i].get(section,[])]
            check_view(test,tag,lines,dimensions.get(tag),offsets[tag])
    test.expect(bool(native)==source,'source mode',native)
    test.expect(len(traits)>=(76 if source else 20),'variety of personalities',len(traits))
    # Independent characters can have few or no dreams. Verify each
    # dream against the game record even when randomization repeats it.
    if not outsider:
        test.expect(len(objectives)>=2,'variety of dreams',len(objectives))
        test.expect(changes>=(30 if source else 5),'dream rerolls',changes)
    test.stats.update(profiles=len(groups),unique=len(traits),dreams=len(objectives),goal_changes=changes)
    write(REP/('adv-mind-'+trial+'.tsv'),to_tsv(data))
    return test.result('adv-mind')


if __name__=='__main__':
    args=sys.argv[1:]
    if not args or args[0]=='--source':
        grammar,convert=load()
        templates(grammar,convert)
        if args:
            assert len(args)>1 and all([panels(name,convert) for name in args[1:]])
    else:
        assert all([panels(name) for name in args])
