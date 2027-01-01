"""Verify the local CAT project, the compiled text and the in-game data agree."""

import json
import xml.etree.ElementTree as ET

from common import BUILD, read
from omegat_project import (
    PROJECT, SETTINGS, SOURCE, TARGET, check_stats, pairs, reference, validate, validate_shape,
)


def memory(path):
    result={}
    for entry in ET.parse(path).findall('./body/tu'):
        pair={v.get('{http://www.w3.org/XML/1998/namespace}lang'):v.findtext('seg')
              for v in entry.findall('tuv')}
        assert set(pair)=={SOURCE,TARGET}
        assert pair[SOURCE] not in result
        result[pair[SOURCE]]=pair[TARGET]
    return result


def check():
    from edits.t_english import topic_entry,role_forms
    data=list(pairs())
    config=ET.parse(PROJECT/'omegat.project').find('project')
    assert config.findtext('source_lang').upper()==SOURCE and config.findtext('target_lang').upper()==TARGET
    assert config.findtext('sentence_seg')=='false'
    stats=json.loads((PROJECT/'omegat/project_stats.json').read_text('utf-8-sig'))
    check_stats(stats,data)
    review=memory(PROJECT/'tm/auto/DF-RU-reviewed.tmx')
    reference_tm=memory(PROJECT/'tm/DF-RU-reference.tmx')
    assert review=={en:ru for _,en,ru in data}
    assert not review.keys()&reference_tm.keys()
    assert reference_tm=={k:v for k,v in reference().items() if k not in review}
    glossary=dict(row.split('\t',1) for row in (PROJECT/'glossary/DF-RU.txt').read_text('utf-8-sig').splitlines())
    package=BUILD/'df-ru/adaptation'
    table=read(package/'legend_terms.tsv')
    game={(k,en):ru for k,en,*ru in (line.split('\t') for line in table.splitlines())}
    labels=dict(line.split('\t') for line in read(package/'bookwords.tsv').splitlines())
    topics={en:row for en,*row in (line.split('\t') for line in read(package/'topics.tsv').splitlines())}
    assert topics.keys()=={en for section,en,_ in data if section in ('book','topic')
                           and en not in ('Awe-inspiring','Untitled')}
    for group in sorted({k for k,_,_ in data}):
        en,ru=zip(*[(s,d) for k,s,d in data if k==group])
        for folder,expected in [('source',en),('target',ru)]:
            p=PROJECT/folder/f'dfru-{group}.txt'
            assert tuple(line for line in p.read_text('utf-8-sig').splitlines() if line)==expected,p.name
        for s,d in zip(en,ru):
            if group not in ('event','beast','career') and '{' not in s:
                assert glossary[s]==d
            if group in ('book','topic') and s in topics:
                forms,gender=topic_entry(d)
                assert topics[s]==[*forms,gender],(s,d,topics[s])
            if group=='book':
                assert labels[s]==d,(s,d,labels[s])
                continue
            key=s.removesuffix('-colored') if group=='shade' else s
            assert game[group,key][0]==d,(group,s,d)
            if group in ('role','lineage'):
                assert game[group,key]==role_forms(d),(s,d)
            if group.startswith('title') or group in ('parchment','lineage'):
                assert s.count('{1}')==1 and d.count('{1}')==1,(s,d)
    for source,target in [('page 7','страница'),('of {A}','о {Б}'),('a [C:1]','без цвета'),
                          ('the dwarf','the дварф'),('a','😀'),('a',' '),
                          ('from {1} to {2}','с {2} на {1}'),('a {1}','был {1}}')]:
        try:
            validate(source,target)
        except ValueError:
            pass
        else:
            raise AssertionError(target)
    for source,target in [('He surprised {1}.','Она застала {1} врасплох.'),
                          ('She surprised {1}.','Она застала врасплох {1}.'),
                          ('He attacked {1}.','Он напал на {1} из засады.'),
                          ('She attacked {1}.','Она {1} ударила.')]:
        try:
            validate_shape('duel',source,target)
        except ValueError:
            pass
        else:
            raise AssertionError(target)
    for group,source,target in [
            ('lineage','a creature of {1}','{1} создаёт существо'),
            ('death','She died of old age.','Он умер от старости.'),
            ('death','It died of old age.','Она умерла от старости.'),
            ('report','It devoured {1}.','Он пожрал {1}.'),
            ('report','He returned to {1}.','Он вернулся из {1}.'),
            ('report','She ruled from {1}.','Она правила в {1}.'),
            ('death','He buried {1} alive.','Он похоронил заживо {1}.'),
            ('death','She was executed.','Она была казнена'),
            ('origin','In the year {1}, {2} (he) of {3} conducted horrible experiments on {4} in {5}.',
             'В {1}-м году {2} из {3} провела чудовищные опыты над {4} в {5}.'),
            ('origin','In the year {1}, {2} (she) of {3} conducted horrible experiments on {4} in {5}.',
             'В {1}-м году {2} из {3} провела чудовищные опыты в {4} над {5}.'),
            ('construction','{1} of {2} founded {3}.','{1} и {2} основали {3}.'),
            ('construction','{1} of {2} constructed {3} in {4}.','Община {1} из цивилизации {2} возвела {3} около {4}.'),
            ('journey','He began wandering the wilds.','Она отправилась странствовать.'),
            ('abduction','She abducted {1} from {2}.','Она похитила {1} в {2}.')]:
        try:
            validate_shape(group,source,target)
        except ValueError:
            pass
        else:
            raise AssertionError(target)
    log=(SETTINGS/'compile.log').read_text('utf8',errors='replace')
    assert 'LOG_DATAENGINE_COMPILE_END' in log and 'LOG_DATAENGINE_CLOSE' in log
    print('OmegaT verified:',len(review),'active,',len(reference_tm),'reference TM,',len(glossary),'glossary entries')


if __name__=='__main__':
    check()
