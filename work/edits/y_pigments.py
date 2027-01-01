"""Match colours, pigments and the sources of surface stains by game record."""
from common import BASE
import re


def dyes(text):
    result={}
    for section in text.split('[PLANT:')[1:]:
        plant=section.partition(']')[0]
        for material in re.split(r'\[(?:USE_MATERIAL_TEMPLATE|MATERIAL):',section)[1:]:
            tag=re.split(r'[:\]]',material,maxsplit=1)[0]
            key=plant,tag
            name=re.search(r'\[STATE_NAME_ADJ:ALL_SOLID:([^\]]+)\]',material)
            if name:
                assert key not in result,key
                result[key]=name[1]
    return result


def names(text):
    result={}
    for section in text.split('[CREATURE:')[1:]:
        key=section.partition(']')[0]
        name=re.search(r'\[NAME:([^:\]]+)',section)
        if name:
            result[key,'','NAME']=name[1]
        caste=''
        for tag,value in re.findall(r'\[(CASTE|SELECT_CASTE|CASTE_NAME|GENERAL_BABY_NAME|GENERAL_CHILD_NAME|BABYNAME|CHILDNAME):([^:\]]+)',section):
            if tag in ('CASTE','SELECT_CASTE'):
                caste=value
            else:
                assert result.setdefault((key,caste,tag),value)==value,(key,caste,tag)
    return result


def colours(text):
    return dict(re.findall(r'\[COLOR:([^\]]+)\]\s*\[NAME:([^\]]+)\]',text))


def apply(t):
    # Earlier saves may carry the English name of the dye, shade or both.
    # The identifier stays the same even if a translated file changes order.
    def pairs(file,read):
        path=file.relative_to(BASE).as_posix()
        before=read((t.original/path).read_bytes().decode('cp437'))
        after=read(t.text(path))
        assert before.keys()==after.keys(),path
        return ((name,after[key]) for key,name in before.items())

    pigments={}
    for path in sorted(BASE.glob('data/vanilla/*/objects/plant*.txt')):
        for name,value in pairs(path,dyes):
            if name.endswith(' dye'):
                assert 'краситель' in value and pigments.setdefault(name,value)==value,(name,value)
    creatures={}
    for path in sorted(BASE.glob('data/vanilla/*/objects/creature*.txt')):
        for name,value in pairs(path,names):
            assert creatures.setdefault(name,value)==value,(name,value)
    assert len(creatures)==1762,len(creatures)
    path=BASE/'data/vanilla/vanilla_descriptors/objects/descriptor_color_standard.txt'
    palette=dict(pairs(path,colours))
    assert len(pigments)==72 and len(palette)==136,(len(pigments),len(palette))
    for group,data in (('item_dye',pigments),('item_tint',palette),('stain_species',creatures)):
        for name,value in sorted(data.items()):
            assert name.isascii() and value and not re.search('[a-zA-Z]',value),(name,value)
            t.domain(group,name,value)
        t.meta[group]=len(data)
