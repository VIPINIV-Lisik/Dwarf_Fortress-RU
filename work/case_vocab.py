import collections
import re
from functools import lru_cache

from beast_forms import cases, morph
from common import BUILD, REP, read, rows, to_tsv, write

parse=lru_cache(None)(morph.parse)
known_fixed={'авокадо','бутелуа','гинкго','кешью','киноа','манго','сагуаро','сорго','таро','какао','какаду','мулине','виски','мясо барбекю'}
gender={'m':'masc','f':'femn','n':'neut','p':None,'':'','t':None}
def plain(s):
    return s.strip().lower().replace('ё','е')
def forms(w,cat,num=None,g=None,gen=None,animacy=None,found=False,normal=None):
    if w in special and cat=='n':
        return special[w]
    choices=[]
    for p in parse(w):
        if p.tag.case!='nomn':
            continue
        if cat=='a' and p.tag.POS not in ('ADJF','PRTF','NPRO'):
            continue
        if cat=='n' and p.tag.POS not in ('NOUN','ADJF','PRTF'):
            continue
        if p.tag.POS=='NPRO':
            continue
        if num and p.tag.number!=num:
            continue
        score=(p.is_known)*40+p.score+10*(cat=='n' and p.tag.POS=='NOUN')
        if found and not p.is_known:
            continue
        if g and num!='plur':
            score+=12*(p.tag.gender==g)
        if p.tag.animacy and animacy:
            score+=12*(p.tag.animacy==animacy)
        if normal:
            score+=30*(plain(p.normal_form)==plain(normal))
        if p.word==w:
            score+=2
        allforms=[w]
        for c in cases[1:]:
            tags={c,p.tag.number}
            if p.tag.gender and p.tag.number=='sing':
                tags.add(p.tag.gender)
            if c=='accs' and p.tag.POS in ('ADJF','PRTF') and (p.tag.number=='plur' or p.tag.gender=='masc'):
                tags.add(animacy or 'inan')
            x=p.inflect(tags)
            if not x:
                break
            allforms.append(x.word)
        if len(allforms)!=6:
            continue
        if gen:
            score+=28*(plain(allforms[1])==plain(gen))
        if animacy and (p.tag.number=='plur' or p.tag.gender=='masc' and not w.endswith(('я','а'))):
            allforms[3]=allforms[1] if animacy=='anim' else allforms[0]
        if w!=p.word and plain(w)==plain(p.word) and 'ё' not in w and w.endswith('е'):
            allforms=[x.replace('ё','е') for x in allforms]
        choices.append((score,allforms))
    return max(choices,key=lambda p:p[0])[1] if choices else None
special={}
def tables():
    for line in """
ас аса асу аса асом асе
асы асов асам асов асами асах
эль эля элю эль элем эле
эли элей элям эли элями элях
дварф дварфа дварфу дварфа дварфом дварфе
дварфы дварфов дварфам дварфов дварфами дварфах
дварфийка дварфийки дварфийке дварфийку дварфийкой дварфийке
дварфийки дварфиек дварфийкам дварфиек дварфийками дварфийках
дварфёнок дварфёнка дварфёнку дварфёнка дварфёнком дварфёнке
гоблин гоблина гоблину гоблина гоблином гоблине
кобольд кобольда кобольду кобольда кобольдом кобольде
давитель давителя давителю давителя давителем давителе
пни пней пням пни пнями пнях
ложа лож ложам ложа ложами ложах
брюха брюх брюхам брюха брюхами брюхах
прутья прутьев прутьям прутья прутьями прутьях
чернила чернил чернилам чернила чернилами чернилах
духи духов духам духов духами духах
парши парш паршам парши паршами паршах
мечты мечтаний мечтам мечты мечтами мечтах
пары паров парам пары парами парах
опарыши опарышей опарышам опарышей опарышами опарышах
лагеря лагерей лагерям лагеря лагерями лагерях
чумы чум чумам чумы чумами чумах
образы образов образам образы образами образах
цветы цветов цветам цветы цветами цветах
чудеса чудес чудесам чудеса чудесами чудесах
ордены орденов орденам ордены орденами орденах
колья кольев кольям колья кольями кольях
поводья поводьев поводьям поводья поводьями поводьях
отребья отребий отребьям отребья отребьями отребьях
полы полов полам полы полами полах
роды родов родам роды родами родах
змеи змей змеям змей змеями змеях
слейд слейда слейду слейд слейдом слейде
хризоколла хризоколлы хризоколле хризоколлу хризоколлой хризоколле
рубицелл рубицелла рубицеллу рубицелл рубицеллом рубицелле
мангр мангра мангру мангр мангром мангре
вина вины вине вину виной вине
полночь полуночи полуночи полночь полуночью полуночи
полдень полудня полудню полдень полуднем полудне
годы годов годам годы годами годах
слёзы слёз слезам слёзы слезами слезах
лето лета лету лето летом лете
лета лет летам лета летами летах
земли земель землям земли землями землях
любви любовей любовям любви любовями любовях
голова головы голове голову головой голове
головы голов головам головы головами головах
меч меча мечу меч мечом мече
ребёнок ребёнка ребёнку ребёнка ребёнком ребёнке
дети детей детям детей детьми детях
ворон ворона ворону ворона вороном вороне
вороны воронов воронам воронов воронами воронах
господин господина господину господина господином господине
пастух пастуха пастуху пастуха пастухом пастухе
пастухи пастухов пастухам пастухов пастухами пастухах
глаза глаз глазам глаза глазами глазах
облака облаков облакам облака облаками облаках
почва почвы почве почву почвой почве
жилища жилищ жилищам жилища жилищами жилищах
железа желез железам железа железами железах
ады адов адам ады адами адах
льды льдов льдам льды льдами льдах
веселья веселий весельям веселья весельями весельях
лютни лютен лютням лютни лютнями лютнях
светы светов светам светы светами светах
песни песен песням песни песнями песнях
листья листьев листьям листья листьями листьях
люди людей людям людей людьми людях
трюки трюков трюкам трюки трюками трюках
""".strip().splitlines():
        ar=line.split()
        assert len(ar)==6,line
        special[ar[0]]=ar
    for w in known_fixed:
        special[w]=[w]*6
    special['святая святых']=['святая святых','святой святых','святой святых','святую святых','святой святых','святой святых']
    return special
tables()
def phrase(s,cat='n',num=None,g=None,gen=None,anim=None,normal=None,strict=False):
    if s in special:
        return special[s]
    if ' ' not in s:
        return forms(s,cat,num,g,gen,anim,strict,normal)
    words=s.split()
    genwords=gen.split() if gen and len(gen.split())==len(words) else [None]*len(words)
    normwords=normal.split() if normal and len(normal.split())==len(words) else [None]*len(words)
    items=[]
    for i,w in enumerate(words):
        if w in ('вечно','всегда','мягко','вечно-','плохо','очень','хорошо','тускло','медленно','быстро','прекрасно','грубо','слабо','глубоко','мелко','тонко','сильно','ровно','заново'):
            items.append([w]*6)
            continue
        onlynoun=i==len(words)-1 or words[i+1] in ('по','для','из','на','и','в','с','вместо','под','о','при','над','со','у')
        a=None if onlynoun else forms(w,'a',num,g,genwords[i],anim,not w.endswith(('ая','ое','яя','ые','ие','ый','ий','ой')))
        if a and (not genwords[i] or plain(genwords[i])==plain(a[1])):
            items.append(a)
            continue
        n=forms(w,'n',num,g,genwords[i],anim,strict,normwords[i])
        if n is None:
            return
        items.append(n)
        if i+1<len(words):
            items.append([' '.join(words[i+1:])]*6)
        break
    return [' '.join(x) for x in zip(*items)]
def sources():
    ph=rows('phrases',BUILD)
    for r in rows('words',BUILD):
        w,g,v,h,k=r[:5]
        if w:
            yield 'word',w,'plur' if k=='p' else 'sing',gender.get(k),g,None,w
        if v and v!=w:
            yield 'word',v,'plur',None,h,None,w
    for r in ph:
        if r[:2]==['D','office']:
            yield 'office',r[-1],'sing',None,None,'anim',None
        if r[:2]==['D','bp']:
            yield 'body',r[-1],None,None,None,'inan',None
    for r in rows('agree',BUILD):
        if r[0]=='N':
            word=(r[3] if len(r)>3 and r[3] else r[1])
            if not re.fullmatch('[а-яё -]+',word):
                continue
            yield 'item',word,'plur' if r[2]=='p' else 'sing',gender.get(r[2]),None,'inan',None
        if r[0]=='M' and r[2]:
            yield 'mat',r[2],'plur' if r[4]=='p' else 'sing',gender.get(r[4]),r[3],'inan',None
        if r[0]=='S':
            yield 'item',r[1],'sing',None,None,'inan',None
            yield 'item',r[2],'plur',None,None,'inan',r[1]
    for r in rows('jobitems',BUILD):
        if r[0]=='N':
            yield 'item',r[2],'sing',gender.get(r[4]),None,'inan',None
            yield 'item',r[3],'plur',None,None,'inan',r[2]
    prof=read(BUILD/'data/vanilla/vanilla_creatures/objects/creature_standard.txt')
    for s,p in re.findall(r'\[PROFESSION_NAME:[^:\]]+:([^:\]]+):([^\]]+)\]',prof):
        yield 'prof',s.lower(),'sing',None,None,'anim',None
        yield 'prof',p.lower(),'plur',None,None,'anim',s.lower()
    for w in 'дварф дварфы дварфийка дварфийки дварфёнок демон гоблин гоблины кобольд кобольды эльф эльфийка человек люди пришелец иммигрант шахтёр фермер охотник рыбак рыбачка жрец жрица ткач ткачиха крестьянин крестьянка врач стеклодув врачеватель плотник каменщик гравёр камнерез резчик ювелир ребёнок дети младенец воин мечник метатель скелет зомби скотник повар помощник хирург торговец начальник вождь барон правитель мастер управляющий лекарь посол разведчик лучник воительница воитель боец раб пастух охотница кузнец механик рудокоп дровосек лесоруб палач стражник дозорный призрак чудовище враг животное наездник конь жеребец'.split():
        yield 'prof',w,None,None,None,'anim',None
    for w in 'арбалет гранит ткань бочка камень стул стол заказ книга зал сыр боеприпасы бинты болт стрелы стрела топор лук кирка молот щит броня нога рука вода мешок этаж дверь сундук ящик задание шина кладка полок брус доска балка полено бревно брёвна'.split():
        yield 'item',w,None,None,None,'inan',None
    for w in ('артерия артерии сосуд сосуды вена вены нерв нервы нервная_ткань сухожилие связка связки сухожилия '
              'жировая_ткань жир слой мышца мышцы кожа кость кости хрящ хрящи сустав суставы одежда доспехи '
              'кулак кулаки зубы когти копыта рёбра правые_истинные_рёбра левые_истинные_рёбра '
              'правые_ложные_рёбра левые_ложные_рёбра правая_рука левая_рука правый_кулак левый_кулак '
              'навершие рукоять лезвие острие наконечник обух рана лезвия режущая_кромка древко жало '
              'двигательный_нерв чувствительный_нерв передняя_лапа задняя_лапа малый_щит '
              'правая_нога левая_нога голень щека удар захват меч топор стрела болт броня').split():
        yield 'body',w.replace('_',' '),None,None,None,'inan',None
def build():
    ph=rows('phrases',BUILD)
    prev={r[1]:r[1:] for r in ph if r[0]=='C'}
    wforms={r[2]:r[3:] for r in ph if r[:2]==['W','n']}
    out={}
    unresolved={}
    diff=[]
    for kind,w,n,g,gen,anim,normal in sources():
        if not w or w in out or w in prev:
            continue
        if w in ('виски','скот','рабы') and w in wforms:
            continue
        result=phrase(w,'n',n,g,gen,anim,normal)
        if not result and kind=='word' and n=='plur' and gen and ' ' not in w:
            if w.endswith('ия'):
                base=w[:-2]+'и'
            else:
                base=w[:-1]
            alt='я' if w.endswith(('ия','ля','ья','ря','жи')) or w=='пыли' else 'а'
            if w.endswith(('га','ги','ки','хи','чи','ши','жи')):
                alt='а'
            if w in ('чести','пыли'):
                alt='я'
            result=[w,gen,base+alt+'м',w,base+alt+'ми',base+alt+'х']
        if not result or len(result)!=6:
            unresolved.setdefault(w,[kind,w,gen or '',n or '',normal or ''])
            continue
        if w in wforms and result!=wforms[w]:
            diff.append([w,gen,' '.join(wforms[w]),' '.join(result)])
        out[w]=[kind,*result]
    dif=[r for r in diff if r[0] in out]
    write(REP/'case-differences.tsv',to_tsv(dif))
    write(REP/'case-missing.tsv',to_tsv(r for k,r in unresolved.items() if k not in out))
    write(REP/'case-forms.tsv',to_tsv(out.values()))
    print('forms',len(out),collections.Counter(r[0] for r in out.values()),'changed',len(dif),'missing',sum(w not in out for w in unresolved))
    adjectives={}
    unparsed=set()
    def adjective_row(s,k,prev=None):
        if not s or s in adjectives or not re.fullmatch('[а-яё-]+',s):
            return
        x=forms(s,'a','plur' if k=='p' else 'sing',gender[k],None,'inan')
        if s=='большая':
            x=['большая','большой','большой','большую','большой','большой']
        if not x and prev and prev[0]==s:
            x=prev
        if not x:
            unparsed.add(s)
        else:
            adjectives[s]=[k,*x]
    for r in rows('agree',BUILD)+rows('jobitems',BUILD):
        if r[0]=='A':
            lst=r[2:6]
        elif r[0]=='M':
            lst=r[5:9]
        else:
            continue
        for w,k in zip(lst,'mfnp'):
            adjective_row(w,k)
    for r in ph:
        if r[0]=='A':
            for w,k in zip(r[1:],'mfnp'):
                adjective_row(w,k)
        if r[:2]==['W','a']:
            w=r[2]
            k='f' if w.endswith(('ая','яя','ья')) else 'p' if w.endswith(('ие','ые','ьи')) else 'n' if w.endswith(('ое','ее','ье')) else 'm'
            adjective_row(w,k,r[3:])
    for w in ('хороший лучший великолепный превосходный искусный прекрасный славный замечательный плохой низкий дорогой качественный '
              'средний сносный старый великий огромный гигантский молодой взрослый маленький крошечный крупный большой странный неведомый '
              'великолепный двойной резной литой кованый украшенный круглый гнутый прочный боевой тренировочный добротный острый '
              'сложный железный горный плоский звёздный обыкновенный полированный основной составной левый правый нижний верхний задний '
              'передний королевский главный старший верховный новый костяной сырой жареный чистый горячий каменный '
              'жировой истинный ложный основной первый второй третий четвёртый пятый передний внутренний внешний '
              'двигательный чувствительный малый небольшой крупный светлый рыцарский свободный '
              'нижний задний нервный боковой тканый твёрдый задний брюшной грудной левый правый быстрый').split():
        p=next(x for x in parse(w) if x.tag.POS in ('ADJF','PRTF') and x.tag.case=='nomn')
        for k in 'mfnp':
            x=p.inflect({'nomn','plur'} if k=='p' else {'nomn','sing',gender[k]})
            if x:
                adjective_row(x.word,k)
    write(REP/'case-adjectives.tsv',to_tsv(adjectives.values()))
    write(REP/'case-adjectives-missing.txt','\n'.join(sorted(unparsed-set(adjectives))))
    print('adjectives',len(adjectives),'missing',len(unparsed-set(adjectives)))
if __name__=='__main__':
    build()

