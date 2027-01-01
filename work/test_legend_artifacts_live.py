"""Verify the Legends artifact index and cards against the saved item and original links."""
import collections
import itertools
import json
import re
import sys
from common import W, REP, read, savejson
from leg_corpus import Page, verify
from screens import verify_finished, verify_overlay

# Page count, total item improvements including images, cloth and instrument parts.
CASES={
    '3':('tryWorldBook3',2,3),'6':('tryWorldBook4',12,31),
    '8':('tryWorldBook1',2,5),'9':('tryBook5',1,2),
    'small':('menuSmall1',8,27),'big':('menuBig2',31,78),
    'gold':('menuGold1',81,181),'classic':('classicTown1',87,205),
}
LOCAL={'3':'playBook103D3','6':'playBook103D6','8':'playBook103D8','9':'playBook103D9',
       'small':'menuSmall6','big':'menuBig5','gold':'menuGold4','classic':'classicTown5'}
PARTS={'BONE':'кости','HOOF':'копыта','HORN':'рога','SILK':'шёлка',
       'SHELL':'панциря','TOOTH':'зуба','CHITIN':'хитина'}
DESIGN={'COVERED','BANDS','SPIKES','RINGS_HANGING'}
SHAPES={'OVAL_CABOCHON':'овальные','ROUND_CABOCHON':'круглые','CUSHION_CABOCHON':'подушковидные',
        'RECTANGULAR_CABOCHON':'прямоугольные','POINT_CUT_GEM':'«пойнт»','TRILLION_CUT_GEM':'«триллион»',
        'SINGLE_CUT_GEM':'простой огранки','TABLE_CUT_GEM':'столовой огранки',
        'TAPERED_BAGUETTE_CUT_GEM':'«суженный багет»','RADIANT_CUT_GEM':'«радиант»',
        'OVAL_CUT_GEM':'овальной огранки','ROUND_BRILLIANT_CUT_GEM':'круглой бриллиантовой огранки'}
# Exact semantic checks complement the aggregate counts. Each phrase was
# checked against the matching object in the original save, including order.
SAMPLES={
    '6':{3:['овальные кабошоны из полосатого опала'],8:['зелёного стекла','розового граната']},
    'small':{1:['толстые полумесяцы'],5:['огненного опала','кости гигантской летучей мыши','кости горного козла']},
    'big':{1:['Заклёпки из свинца.'],6:['тонкие кресты'],10:['кабошоны и прямоугольные','полосы из хитина пещерного рака'],
           20:['носок из верёвочного тростника'],21:['простой огранки','зелёного нефрита','доломита хорошего качества'],
           30:['атласного шпата','круглые бокситовые кабошоны','каменной соли']},
    'gold':{11:['раковинного опала замечательного качества','молниевого опала хорошего качества'],
            14:['медный инструмент «спосп»'],20:['кости гремлина','кости голодной головы','бивня тролля','2 куста ежевики'],
            36:['2 гоблина'],37:['Украшение из рога горного козла. По краю идут полосы из копыта овцебыка.'],
            40:['кофр из лазурита','Подвесные кольца из кости пещерного крокодила. Предмет усажен шипами из латуни.'],48:['панциря улитки'],49:['кости гигантской крысы','кости шлемозмея','из кости гремлина','из габбро'],
            53:['шлем из кости дварфа'],66:['зуба тигра','клыка бородавочника'],
            67:['самоцвет превосходного качества из ила','оловянной глазури хорошего качества'],
            72:['жёлтого алмаза замечательного качества','жёлтого песка хорошего качества'],
            75:['крупный чёрный циркон превосходного качества'],79:['меловой инструмент «окунг»','из панциря улитки']},
    'classic':{0:['из хитина пещерного рака','полосы из рога коровы'],4:['Заклёпки из олова.','копыта осла'],
               20:['из кости леопарда','полосы из кости гиены'],24:['бивня слона'],45:['листрозавра'],
               61:['криолитовые кабошоны','гагатовые кабошоны','полосы из кости барсука'],
               62:['Тумвист Рингостси'],72:['зуба льва','полосы из зуба слона','Мехи сделаны из кожи кабана.'],
               74:['четырёхконечная звезда'],78:['тираннозавра'],79:['рога яка','Клавиатура сделана из мела.']},
}


def tables(folder):
    items={}
    parts=collections.defaultdict(list)
    shapes={}
    for line in read(folder/'artRows.txt').split('\n'):
        if not line.startswith('3\t'):
            continue
        row=line.split('\t')
        assert row[2]==row[3] and int(row[1]) not in items
        items[int(row[1])]=row
    for line in read(folder/'inlays.txt').split('\n'):
        r=line.split('\t')
        if r[0]=='shape':
            shapes[r[1]]=r[2]
        if r[0]!='im':
            continue
        i=int(r[1])
        assert r[2]==items[i][2] and int(r[3])==len(parts[i])
        parts[i].append((r[5],r[7],r[10],shapes.get(r[11])))
    return items,parts


def visible(folder,n):
    labels={}
    for f in folder.glob('L3at*i*.txt'):
        start=int(re.match(r'L3at(\d+)',f.name)[1])
        lines=read(f).split('\n')
        width=int(lines[0].split()[0])
        for offset in range(min(17,n-start)):
            pair=lines[14+3*offset:16+3*offset]
            assert len(pair)==2
            name=' '.join(s[width-25:].strip() for s in pair).strip()
            assert name and not re.search(r'[a-zA-Z]|\s{2}|\.\.\.',name),(f.name,offset,name)
            assert all(not s[width-2:].strip() for s in pair),(f.name,offset,pair)
            assert labels.setdefault(start+offset,name)==name
    assert sorted(labels)==list(range(n))
    return labels


def links(para):
    return [k for k,_ in itertools.groupby(para.bag,lambda w:tuple(w[5:8])) if k[0]!='-1']


def check(key,trial):
    origin,n,extras=CASES[key]
    folder=W/'screens'/trial
    verify_finished(folder)
    verify_overlay(folder)
    items,parts=tables(folder)
    assert sorted(items)==list(range(n)) and sum(map(len,parts.values()))==extras
    labels=visible(folder,n)
    stats=collections.Counter()
    seen=set()
    def visit(pg,new,src):
        i=int(pg.removeprefix('lex3p'))
        seen.add(i)
        # The native translator changes the number of words before Lua sees
        # the page. Compare its slots to the earlier localized page.
        old=Page(W/'screens'/LOCAL[key]/(pg+'.txt'))
        assert src and len(src.paras)==len(old.paras)==len(new.paras)
        assert old.slots==new.slots,(pg,old.slots,new.slots)
        previous,actual=old.paras[0].full[0],new.paras[0].full[0]
        if actual!=previous:
            # Same artifact ID, but the action component of its generated
            # title can have a corrected genitive, e.g. «Фонтаны Оползня».
            from test_action_history import replacements
            forms=replacements()
            expected=re.sub(r'[А-ЯЁа-яё]+',lambda m:forms.get(m[0],m[0]),previous)
            assert actual==expected and '«'+actual+'»' in new.title,(pg,previous,expected,actual)
            assert links(old.paras[0])[0]==links(new.paras[0])[0],pg
        # A localized active clause reverses some original passive links.
        # Require the exact Russian sequence and every original target.
        for a,b,c in zip(new.paras,old.paras,src.paras):
            assert links(a)==links(b) and a.links==c.links,(pg,a.text)
        head,body=new.paras[:2]
        raw=items[i]
        assert links(head)[0][1:]==('2',raw[2]),(pg,head.text)
        label=head.text.partition(' — легендарное изделие: ')[2].removesuffix('.')
        assert label and new.title.endswith('», '+label) and body.text.startswith('Это '+label+'.'),(pg,new.title,head.text)
        short=label
        if raw[4]=='GEM':
            short=label.replace(' превосходного качества','')
        elif raw[4]=='FIGURINE':
            short=re.split(r', изображающая | с изображением ',label)[0]
        if raw[4] in ('TOTEM','INSTRUMENT','TRAPCOMP','FIGURINE','GEM','HELM','BOX','SHIELD') and not raw[9].startswith('small '):
            assert labels[i]==short[0].upper()+short[1:],(pg,labels[i],short)
        if raw[4]=='TOTEM':
            assert label=={'CREATURE_MAT:DWARF:BONE':'тотем из черепа дварфа',
                           'CREATURE_MAT:HUMAN:BONE':'тотем из человеческого черепа'}[raw[7]]
        text=body.text
        assert text.endswith('.') and not re.search(r'хорошега|замечательнога|кость кости|кости кости|слоновая кость|'
            r'кабошон\b| и украшен|из хрустали|из горного хрустали|грозно торчат|Предмет обвивают|'
            r'череп \S+ тотем|(?<!\S)[.,]|\.\.| {2}|[a-zA-Z]',text),(pg,text)
        assert text.count('«')==text.count('»')
        for phrase in SAMPLES.get(key,{}).get(i,()):
            assert phrase in text,(pg,phrase,text)
        fields=collections.Counter()
        quality=collections.Counter()
        classes=set()
        for kind,token,q,shape in parts[i]:
            stats[kind]+=1
            if kind not in DESIGN:
                continue
            classes.add(kind)
            if q in ('1','2'):
                quality[q]+=1
            if shape:
                fields[SHAPES[shape]]+=1
            if token.startswith('CREATURE_MAT:'):
                cut=token.rsplit(':',1)[1]
                if cut=='IVORY':
                    fields['клыка' if any(s in token for s in ('WARTHOG','BOAR')) else 'бивня']+=1
                else:
                    fields[PARTS[cut]]+=1
        for kind,word in [('RINGS_HANGING','Подвесные кольца из '),('BANDS','По краю '),('SPIKES','Предмет усажен шипами из ')]:
            assert (kind in classes)==(word in text),(pg,kind,text)
        for word,count in fields.items():
            assert text.count(word)>=count,(pg,word,count,text)
        for q,prefix in [('1','хорошего'),('2','замечательного')]:
            assert text.count(prefix+' качества')==quality[q],(pg,prefix,quality[q],text)
    verify(trial,origin,visit)
    assert seen==set(items)
    summary=json.loads((REP/trial/'summary.json').read_text('utf8'))
    for field in ('headlatin','latin','overflow','mismatchlen','linkdiffs','tagleaks','missing_reference'):
        assert not summary.get(field),(trial,field,summary)
    savejson(REP/f'legart-{trial}.json',{'pages':n,'improvements':stats})
    print(trial,n,'pages',extras,'improvements',summary['links'],'links',flush=True)


def same_cards(key,first,second):
    # A wider text column changes only the line breaks and coordinates.
    # Check every word with its link, including repeat links to the same ID.
    n=CASES[key][1]
    stats=collections.Counter()
    for i in range(n):
        page=f'lex3p{i}.txt'
        a,b=(Page(W/'screens'/trial/page) for trial in (first,second))
        assert a.title==b.title,(key,i,'title',a.title,b.title)
        for j,(left,right) in enumerate(zip(a.paras,b.paras,strict=True)):
            assert [v[5:] for v in left.bag]==[v[5:] for v in right.bag],(key,i,j,'text or link')
            stats['paragraphs']+=1
            stats['links']+=sum(left.links.values())
    print(key,n,'cards across two widths',dict(stats),flush=True)


if __name__=='__main__':
    assert len(sys.argv)>1
    pairs={}
    for arg in sys.argv[1:]:
        key,trial=arg.split(':')
        check(key,trial)
        if key in pairs:
            same_cards(key,pairs[key],trial)
        else:
            pairs[key]=trial
