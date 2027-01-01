"""Refresh raw labels after STP expansion, before harvest and anatomy extraction."""
import collections
import re
from common import BASE, W, to_tsv
from edits.y_botany import write_cases


def records(name):
    lines=(W/'edits'/name).read_text('utf-8-sig').splitlines()
    return [s.split('\t') for s in lines[1:]]


def product_data():
    proposal = {ident: (layer, key, value) for layer, key, value, ident in records('release120.tsv')}
    changes = records('raw120-records.tsv')
    metals = {previous: proposal[ident][2] for ident, _, object_id, previous in changes
              if object_id.startswith('INORGANIC:')}
    return proposal, changes, metals


def metal_form(row, name):
    gen = name.replace('пьютер ', 'пьютера ') if name.startswith('пьютер ') else name + 'а'
    adjectives = [x.replace('мельхиор', 'нейзильбер') for x in row[5:]]
    key = name if row[1] == row[2] else adjectives[0]
    return ['M', key, name, gen, 'm', *adjectives]


def order_agreement(agree):
    """Keep the original order keys but format them with today's metal names."""
    _, _, metals = product_data()
    for row in agree:
        if row[0] == 'M' and row[2] in metals:
            updated = metal_form(row, metals[row[2]])
            updated[1] = row[1]
            yield updated
        else:
            yield row


def raw_field(t,filename,object_id,field,english,previous,value):
    # Check the matching English object, including the position of a repeated
    # field such as GROWTH_NAME. SEED has non-localisable material data.
    path,=BASE.glob('data/vanilla/*/objects/'+filename)
    key=path.relative_to(BASE).as_posix()
    marker='['+object_id+']'
    end='['+object_id.partition(':')[0]+':'
    def section(text):
        prefix,rest=text.split(marker)
        body,sep,suffix=rest.partition(end)
        return prefix+marker,body,sep+suffix
    def token(label):
        return '['+field+':'+label+(':' if field=='SEED' else ']')
    source=section((t.original/key).read_bytes().decode('cp437'))[1]
    head,body,tail=section(t.text(key))
    before,old,new=map(token,(english,previous,value))
    assert source.count(before)==body.count(old)==1,(object_id,before,old)
    start='['+field+':'
    assert source.partition(before)[0].count(start)==body.partition(old)[0].count(start),old
    t.extra[key]=head+body.replace(old,new)+tail
    t.changes.append((t.mark,'data',key,old,new))


def aliases(t,group,values):
    pending=values.copy()
    for r in t.tables['phrases']+t.dprep:
        if r[:2]==['D',group] and r[2] in values:
            t.change(r,3,values[r[2]],'D/'+group,r[2])
            pending.pop(r[2],None)
    for name,value in pending.items():
        t.domain(group,name,value)


def body(t,proposal,genders):
    plurals={key:value for layer,key,value in proposal.values() if layer=='plurals'}
    new={}
    old={}
    counts={}
    legacy={}
    for ident,count,en,ens,one,many in records('raw120-body.tsv'):
        x,y=one,plurals.get(one,many)
        if 'P13-'+ident in proposal:
            field,source,value=proposal['P13-'+ident]
            if field=='RAW/BP/one':
                assert source==en and one in plurals
                x=value
            else:
                assert field=='RAW/BP' and source==en+':'+ens
                x,y=value.split(':')
        else:
            assert one in plurals
        # A standalone "back" or "спина" may refer to a person in older
        # saves. Only rename the raw FRONT / BACK slots on a wagon.
        wagon=en in ('front','back')
        legacy[one]=one if wagon else x
        legacy[many]=many if wagon else y
        genders.setdefault(one,'f' if one.startswith(('левая ','правая ')) or one=='спина' else 'm')
        genders.setdefault(many,'p')
        old[en,ens]=one,plurals.get(one,many)
        new[en,ens]=x,y
        counts[en,ens]=int(count)

    seen=collections.Counter()
    bp=re.compile(r'\[BP:([^]:]+):([^]:]+):([^]:]+)\]')
    for filename in ('body_default.txt','body_rcp.txt'):
        path='data/vanilla/vanilla_bodies/objects/'+filename
        en=(t.original/path).read_bytes().decode('cp437')
        ru=t.text(path)
        pairs=iter(bp.finditer(en))
        def update(m):
            ref=next(pairs)
            tag,one,many=ref.groups()
            assert m[1]==tag,(filename,tag,m[1])
            key=one,one+'s' if many=='STP' else many
            if key not in new:
                return m[0]
            assert m.groups()[1:]==old[key],(path,key,m[0],old[key])
            if one in ('front','back'):
                assert en[:ref.start()].rsplit('[BODY:',1)[-1].startswith('WAGON]') and tag==one.upper()
            changed='[BP:'+tag+':'+':'.join(new[key])+']'
            if changed!=m[0]:
                t.changes.append((t.mark,'data',path,m[0],changed))
            seen[key]+=1
            return changed
        t.extra[path]=bp.sub(update,ru)
        assert next(pairs,None) is None
    assert seen==counts and sum(seen.values())==188,(seen-counts,collections.Counter(counts)-seen)
    aliases(t,'bp',legacy)
    table=t.tables['phrases']
    existing={r[1]:r for r in table if r[0]=='N'}
    add=[]
    for label,g in genders.items():
        if label in existing:
            t.change(existing[label],2,g,'N',label)
        else:
            add.append(['N',label,g])
            t.changes.append((t.mark,'N',label,'',g))
    start=next(i for i,row in enumerate(table) if row[0]=='N')
    table[start:start]=add
    t.meta['body_slots120']=sum(seen.values())


def colours(t,labels):
    phrases=t.tables['phrases']
    agree=t.tables['agree']
    known={r[1] for r in phrases if r[0]=='A'}
    adjectives={r[1] for r in agree if r[0]=='A'}
    start=next(i for i,r in enumerate(phrases) if r[0]=='A')
    for label in labels:
        if label.startswith('цвета '):
            seq=[label]*4
        else:
            endings=('ая','ее','ие') if label.endswith('жий') else ('ая','ое','ые')
            seq=[label]+[label[:-2]+suffix for suffix in endings]
            for word in seq:
                if word not in adjectives:
                    agree.append(['A',word,*seq])
                    adjectives.add(word)
        if label not in known:
            phrases.insert(start,['A',*seq])
            t.changes.append((t.mark,'A/color',label,'',' / '.join(seq)))


def plants(t,proposal,forms):
    agree=t.tables['agree']
    for layer,key,value in proposal.values():
        if layer in ('agree/C/gender','agree/M/gender'):
            kind=layer.split('/')[1]
            row,=[r for r in agree if r[:2]==[kind,key]]
            t.change(row,4,value,layer,key)
    for key in ('SPELT','ELEPHANT-HEAD_AMARANTH','BAMBARA_GROUNDNUT','COWPEA',
                'ONION','RED_BEAN','WORMY TENDRILS'):
        name=proposal['P01-PLANT:'+key][2]
        gender='f' if key in ('SPELT','RED_BEAN') else 'm'
        if not any(r[:2]==['C',name] for r in agree):
            agree.append(['C',name,forms[name][1],forms[name][3],gender])
    food={}
    for previous,key,value in records('raw120-food.tsv'):
        food[previous]=food[key]=value
    aliases(t,'food',food)


def materials(t,metals,forms,names):
    agree=t.tables['agree']
    genitive={}
    for row in list(agree):
        if row[0]!='M' or row[2] not in metals:
            continue
        updated=metal_form(row,metals[row[2]])
        genitive[row[3]]=updated[3]
        agree.append(updated)
    assert len(genitive)==4

    # Keep a complete paradigm for each physical state. The grade of
    # pewter stays in the genitive, including after a declined adjective.
    for name in metals.values():
        base,space,grade=name.partition(' ')
        noun=[base+suffix+space+grade for suffix in ('','а','у','','ом','е')]
        forms[name]=noun
        for line in ('кипящий кипящего кипящему кипящий кипящим кипящем',
                     'расплавленный расплавленного расплавленному расплавленный расплавленным расплавленном'):
            seq=[a+' '+b for a,b in zip(line.split(),noun,strict=True)]
            forms[seq[0]]=seq
    path='df-ru/adaptation/modifiers.tsv'
    rows=[line.split('\t') for line in t.extra[path].splitlines()]
    more=[[x.replace('мельхиор','нейзильбер') for x in row] for row in rows if row[1].startswith('мельхиор')]
    assert len(more)==4
    t.extra[path]=to_tsv(rows+more)

    # Reaction IDs encode the alloy, but these names are separate from
    # STATE_NAME_ADJ. Match only smelter reactions for the reviewed alloys.
    file='reaction_smelter.txt'
    path='data/vanilla/vanilla_reactions/objects/'+file
    pattern=r'\[REACTION:((?:PEWTER_(?:FINE|TRIFLE|LAY)|NICKEL_SILVER)_MAKING2?)\]\s*\[NAME:([^\]]+)\]'
    original=dict(re.findall(pattern,(t.original/path).read_bytes().decode('cp437')))
    translated=dict(re.findall(pattern,t.text(path)))
    assert len(original)==6 and original.keys()==translated.keys()
    for code,old in translated.items():
        value=old.replace('мельхиоровые слитки','нейзильберовые слитки')
        for prev,gen in genitive.items():
            value=value.replace(prev,gen)
        assert value!=old
        raw_field(t,file,'REACTION:'+code,'NAME',original[code],old,value)
        names[original[code]]=value
    for line in t.extra['df-ru/adaptation/names-en.tsv'].splitlines():
        en,ru=line.split('\t')
        for prefix in ('','кипящий ','расплавленный '):
            if ru.startswith(prefix) and ru[len(prefix):] in metals:
                names[en]=prefix+metals[ru[len(prefix):]]

    # h_orders already formatted the legacy keys. Insert the new aliases
    # here to retain the dictionary row order used by indexed edits.
    path='df-ru/adaptation/orders.tsv'
    orders=dict(line.split('\t') for line in t.extra[path].splitlines())
    added=0
    for current in list(orders):
        for prev,name in metals.items():
            if prev not in current:
                continue
            updated=current.replace(prev,name)
            assert updated not in orders
            value=orders[current]
            orders[updated]=value
            t.term(updated,value,'ui')
            t.term(updated[0].lower()+updated[1:],value[0].lower()+value[1:],'ui')
            added+=1
    assert added==200,added
    t.extra[path]=to_tsv(sorted(orders.items()))


def pebbles(t,forms):
    # Only the descriptor and coin images use countable pebbles. Terrain
    # and road types retain the collective noun «галька».
    forms['камешек']='камешек камешка камешку камешек камешком камешке'.split()
    forms['камешки']='камешки камешков камешкам камешки камешками камешках'.split()
    for row in t.tables['agree']:
        if row[0]=='N' and row[1] in ('pebble','pebbles') and row[3]=='галька':
            t.change(row,2,'m','agree/N',row[1])
            t.change(row,3,'камешек','agree/N',row[1])


def apply(t):
    proposal,changes,metals=product_data()
    forms={words[0]:words for g,*words in records('raw120-forms.tsv')}
    genders={label:g for g,label,*_ in records('raw120-forms.tsv') if g!='-'}
    body(t,proposal,genders)
    labels=[]
    names={}
    for ident,filename,object_id,previous in changes:
        layer,key,value=proposal[ident]
        field=layer.removeprefix('RAW/')
        raw_field(t,filename,object_id,field,key,previous,value)
        if object_id.startswith('COLOR:'):
            labels.append(value)
        elif object_id.startswith('INORGANIC:'):
            for phase,en,ru in (('LIQUID','molten ','расплавленный '),('GAS','boiling ','кипящий ')):
                raw_field(t,filename,object_id,'STATE_NAME_ADJ:'+phase,en+key,ru+previous,ru+value)
        elif field.startswith('STATE_NAME_ADJ:'):
            names[key]=value
    colours(t,labels)
    plants(t,proposal,forms)
    materials(t,metals,forms,names)
    pebbles(t,forms)
    path='df-ru/adaptation/names-en.tsv'
    table=dict(s.split('\t') for s in t.extra[path].splitlines())
    for key,value in names.items():
        t.changes.append((t.mark,'names-en',key,table[key],value))
        table[key]=value
    t.extra[path]=to_tsv(sorted(table.items()))
    write_cases(t,forms)
