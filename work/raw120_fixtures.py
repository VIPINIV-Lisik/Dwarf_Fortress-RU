"""Versioned RAW expectations for the original game recordings and live replays."""
import re
from common import W


def records(name):
    return [line.split('\t') for line in (W/'edits'/name).read_text('utf-8-sig').splitlines()[1:]]


PROPOSALS={ident:(layer,key,value) for layer,key,value,ident in records('release120.tsv')}
PLURALS={key:value for layer,key,value in PROPOSALS.values() if layer=='plurals'}
ARCHIVED_PLANTS={'floraUIGrow1','floraUILoad1','floraUILoad2'}
ARCHIVED_PLURALS=ARCHIVED_PLANTS|{'tryGrow5','tryGrow6','tryGrow7'}
ARCHIVED_HARVEST={'floraUIHarvestM'+group+size for size in 'SW'
                  for group in ('Cards','Bags','Pages','Singles','Refresh','Wrap')}


def legacy_crops():
    result={k:((x,y),(a,b)) for k,x,y,a,b in records('raw120-crop.tsv')}
    assert len(result)==34
    return result


def crop_capture(trial,current):
    if trial not in ARCHIVED_PLANTS|ARCHIVED_HARVEST:
        return current
    archive=current.copy()
    for key,(old,new) in legacy_crops().items():
        assert current[key]==new,(key,current[key],new)
        archive[key]=old
    return archive


def caption_versions():
    # Key each archived heading by the type and the original item name.
    units={
        'BAMBARA_GROUNDNUT':('бамбарского арахиса','бамбарского земляного ореха'),
        'ONION':('лука','репчатого лука'),
        'RED_BEAN':('красной фасоли','фасоли адзуки'),
        'COWPEA':('вигны','коровьего гороха'),
    }
    labels={}
    for key,(old,new) in legacy_crops().items():
        kind,token=key.split('/',1)
        a,b=old,new
        if token in units:
            gen1,gen2=units[token]
            if kind=='PLANT':
                a,b=[('растение '+s,'растения '+s) for s in (gen1,gen2)]
            elif token!='ONION':
                a=('боб '+gen1,'бобы '+gen1)
                if token!='BAMBARA_GROUNDNUT':
                    b=('боб '+gen2,'бобы '+gen2)
        if key=='PLANT_GROWTH/ONION/2':
            a=b=('луковица','луковицы')
        for label in old:
            labels[kind,label]=a,b
    return labels


CAPTIONS=caption_versions()


def recorded_title(trial,kind,src,rendered,header=False):
    if trial not in ARCHIVED_HARVEST:
        return rendered
    match=re.fullmatch(r'(\(?)([^][()]+?)(\)?(?: \[(\d+)\])?\)?)',src)
    if not match:
        return rendered
    prefix,label,suffix,count=match.groups()
    versions=CAPTIONS.get((kind,label.lower() if header else label))
    if not versions:
        return rendered
    old,new=(pair[int(count or 1)>1] for pair in versions)
    if header:
        old,new=old.capitalize(),new.capitalize()
    assert rendered==prefix+new+suffix,(trial,kind,src,new,rendered)
    return prefix+old+suffix


def recorded_description(trial,key,rendered):
    updates={
        'P/ONION':('Здесь 5 растений лука.','Здесь 5 растений репчатого лука.'),
        'S/ONION':('Здесь 11 семян лука.','Здесь 11 семян репчатого лука.'),
        'S/RED_BEAN':('Здесь 22 боба красной фасоли.','Здесь 22 боба фасоли адзуки.'),
    }
    if trial not in ARCHIVED_HARVEST or key not in updates:
        return rendered
    old,new=updates[key]
    assert rendered==new,(trial,key,rendered,new)
    return old


def limbs():
    for ident,count,en,ens,one,many in records('raw120-body.tsv'):
        field,english,value=PROPOSALS.get('P13-'+ident,('plurals',one,one))
        if field=='RAW/BP':
            assert english==en+':'+ens
            updated=tuple(value.split(':'))
        else:
            assert (field=='RAW/BP/one' and english==en) or (field=='plurals' and one in PLURALS)
            updated=value,PLURALS[one]
        yield ident,int(count),(en,ens),(one,many),updated


def after_plurals(file,text):
    """Reconstruct only the allowed changes in the nine STP-bearing files."""
    if file in ('body_default.txt','body_rcp.txt'):
        names={(x,PLURALS.get(x,y)):new for _,_,_,(x,y),new in limbs()}
        def part(m):
            tag,x,y=m.groups()
            return f'[BP:{tag}:'+':'.join(names.get((x,y),(x,y)))+']'
        return re.sub(r'\[BP:([^]:]+):([^]:]+):([^]:]+)\]',part,text)
    if not file.startswith('plant_'):
        return text
    sections=re.split(r'(?=\[PLANT:)',text)
    for ident,filename,object_id,old in records('raw120-records.tsv'):
        if filename!=file:
            continue
        layer,_,value=PROPOSALS[ident]
        i,=[index for index,s in enumerate(sections) if s.startswith('['+object_id+']')]
        token='['+layer.split('/',1)[1]+':'
        end=':' if layer=='RAW/SEED' else ']'
        assert sections[i].count(token+old+end)==1,(object_id,old)
        sections[i]=sections[i].replace(token+old+end,token+value+end)
    return ''.join(sections)


def plural_capture(trial,words):
    data={group:pairs.copy() for group,pairs in words.items()}
    for _,_,_,(one,many),(x,y) in limbs():
        if one not in words['BP']:
            continue
        if trial in ARCHIVED_PLURALS:
            data['BP'][one]=many
        else:
            del data['BP'][one]
            data['BP'][x]=y
    if trial not in ARCHIVED_PLURALS:
        for key,((one,many),(x,y)) in legacy_crops().items():
            if key.startswith('PLANT_GROWTH/') and one in words['GROWTH_NAME']:
                assert data['GROWTH_NAME'].pop(one)==many
                data['GROWTH_NAME'][x]=y
    return data
