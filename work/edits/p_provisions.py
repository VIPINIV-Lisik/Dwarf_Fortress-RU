from common import *

def supply_names(source):
    table={}
    for token,body in re.findall(r'\[PLANT:([A-Z0-9_-]+)\](.*?)(?=\[PLANT:|\Z)',source,re.S):
        head=body.split('[GROWTH:',1)[0]
        name=re.search(r'\[NAME_PLURAL:([^\]:]+)\]',head)
        if name:table[f'PLANT/{token}']=name[1]
        seed=re.search(r'\[SEED:[^:\]]+:([^:\]]+)',head)
        if seed:table[f'SEEDS/{token}']=seed[1]
        for j,g in enumerate(body.split('[GROWTH:')[1:]):
            form=re.search(r'\[GROWTH_NAME:[^:\]]+:([^:\]]+)',g)
            if form:table[f'PLANT_GROWTH/{token}/{j}']=form[1]
    return table

def apply(t):
    table={}
    for f in sorted((BASE/'data/vanilla/vanilla_plants/objects').glob('*.txt')):
        vals=supply_names(t.text(f.relative_to(BASE).as_posix()))
        assert not vals.keys()&table.keys()
        table.update(vals)
    assert len(table)>250
    for key,name in table.items():
        assert name!='STP' and not re.search('[a-zA-Z]',name),(key,name)
        t.domain('harvest',key,name)
