"""Verify the 182 selected RAW and related changes in the built localization."""
import collections
import re
from common import BUILD, W, read, rows, dec, enc
from raw120_fixtures import PROPOSALS, records, limbs, legacy_crops
from test_adventure_text import initial
from test_botany import plant_names


def check():
    _,g,_,f=initial()
    def domain(tag,key):
        return dec(g[b'd'][enc(tag)][enc(key)] or b'')
    root=BUILD/'df-ru/adaptation'
    names=dict(s.split('\t') for s in read(root/'names-en.tsv').splitlines())
    nouns={r[0]:r for line in read(root/'nouns.tsv').splitlines() if (r:=line.split('\t'))}
    agree=rows('agree',BUILD)
    chosen={ident for ident,(layer,_,_) in PROPOSALS.items()
            if layer.startswith('RAW/') or layer=='plurals' or ident.startswith(('P12-','P13-'))}
    checked=set()
    data=BUILD/'data/vanilla'
    for ident,file,object_id,_ in records('raw120-records.tsv'):
        field,key,value=PROPOSALS[ident]
        path,=data.glob('*/objects/'+file)
        obj=read(path).split('['+object_id+']')[1].split('['+object_id.partition(':')[0]+':')[0]
        label='['+field[4:]+':'+value+(':' if field=='RAW/SEED' else ']')
        assert obj.count(label)==1,(ident,label)
        if object_id.startswith('COLOR:'):
            assert domain('item_tint',key)==value,key
        if field.startswith('RAW/STATE_NAME_ADJ'):
            assert names[key]==value,key
        if object_id.startswith('INORGANIC:'):
            assert domain('gear_solid',key)==value,key
            for state,en,ru in (('LIQUID','molten ','расплавленный '),('GAS','boiling ','кипящий ')):
                assert '[STATE_NAME_ADJ:'+state+':'+ru+value+']' in obj and names[en+key]==ru+value
        checked.add(ident)

    counts=collections.Counter()
    for path in data.glob('vanilla_bodies/objects/body*.txt'):
        counts.update(re.findall(r'\[BP:[^]:]+:([^]:]+):([^]:]+)\]',read(path)))
    assert sum(counts.values())==996
    slots=0
    for ident,n,en,old,new in limbs():
        assert counts[new]==n,(ident,new,n,counts[new])
        slots+=n
        for key,before,after in zip(en,old,new,strict=True):
            target=before if ident in ('L002','L069') else after
            assert domain('gear_limb',key)==domain('bp',before)==target,(key,before,target)
            assert domain('bp',after)==after,after
        if 'P13-'+ident in chosen:
            checked.add('P13-'+ident)
    assert slots==188
    plural=dict(s.split('\t') for s in (W/'edits/plurals.tsv').read_text('utf8').splitlines())
    pairs={old[0]:new[1] for _,_,_,old,new in limbs()}
    for ident in chosen-checked:
        layer,key,value=PROPOSALS[ident]
        if layer=='plurals':
            assert plural[key]==pairs[key]==value,key
        elif layer.startswith(('C/','nouns/')):
            pos=('nomn','gent','datv','accs','ablt','loct').index(layer.split('/')[1])
            assert dec(g[b'inflect'](enc(key),pos+1))==value,(key,value)
            if layer.startswith('nouns/'):
                assert nouns[key][pos]==value
        elif layer.startswith('agree/'):
            assert [r[4] for r in agree if r[:2]==[layer.split('/')[1],key]]==[value],key
        elif layer=='D/natural/gender':
            assert [k for k in 'mfn' if domain('natural_'+k,key)]==[value],key
        else:
            raise AssertionError((ident,layer))
        checked.add(ident)
    assert checked==chosen and len(checked)==182,len(checked)
    cases=records('raw120-forms.tsv')
    assert len(cases)==202
    for gender,label,*rest in cases:
        if gender!='-':
            assert g[b'gender'][enc(label)]==' mfnp'.index(gender),label
        assert [dec(g[b'inflect'](enc(label),i)) for i in range(1,7)]==[label,*rest],label
    plants=plant_names()
    for key,(old,new) in legacy_crops().items():
        assert plants[key]==new and domain('harvest',key)==new[1],key
        assert [domain('natural_'+k,new[0]) for k in 'mfn'].count(new[1])==1,key
    food={r[2]:r[3] for r in rows('phrases',BUILD) if r[:2]==['D','food']}
    for old,new,value in records('raw120-food.tsv'):
        assert food[old]==food[new]==value
    for kind,expected in (('PLANT','5 растений бамбарского земляного ореха'),
                          ('SEEDS','5 бамбарских земляных орехов')):
        assert dec(g[b'harvest_form'](enc(kind),enc('бамбарские земляные орехи'),5,False))==expected
    assert names['bow']==names['the bow']=='лук'
    assert f('item_desc','This is a fine pewter ring.')=='Это кольцо из пьютера высшего сорта.'
    assert f('item_desc','This is a nickel silver ring.')=='Это нейзильберовое кольцо.'
    assert f('inventory_slot','Strapped to left hip','+iron arrow+')=='Крепление на левом бедре'
    assert domain('coin_shape','smooth pebble')=='гладкий камешек'
    print('RAW 1.2.0:',len(checked),'changes,',slots,'body slots,',
          len(cases)*6,'case forms,',len(legacy_crops()),'harvest records OK')


if __name__=='__main__':
    check()
