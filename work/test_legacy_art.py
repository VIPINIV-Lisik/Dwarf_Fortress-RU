"""Replay old-world descriptions with clickable names, quotes and mixed scripts."""

import itertools
import re

from common import W, dec, enc
from history_review import formatter
from leg_corpus import Page
from test_grammar import lua_init
from test_subjects import name, populate, records


def check():
    L,_,g,h=lua_init()
    render=formatter(L,h)
    populate(L,g,50)
    # This particular figure occurs on a figurine but not in a book title.
    row=next(v for v in records(70) if v[:2]==['hf','6340'])
    assert row[3]=='Tumwist Boldbreaches'
    who=name(L,row)
    L.globals()[b'portrait']=who
    L.execute(b"""df={global={world={history={figures={{id=6340,name=portrait,sex=0}}}}}}
    dfhack={translation={translateName=function(n,en)
        if n==portrait then return en and n.label or n.native end end}}
    """)
    who[b'label'],who[b'native']=enc(row[3]),enc(row[2])
    def plain(s):return render([(-1,-1,s)])
    def verify(s,*tokens):
        new=plain(s)
        assert not re.search('[a-zA-Z]',new),new
        assert new.count('«')==new.count('»'),new
        for token in tokens:
            assert token in new,(token,new)
        assert plain(new)==new,(new,plain(new))
    verify('— легендарное изделие: аргиллитовая статуэтка of Tumwist Boldbreaches.',
           'аргиллитовая статуэтка','Тумвист Рингостси')
    corpse="Tumwist Boldbreaches's corpse"
    assert dec(g[b'english_label'](enc(corpse)))=='Тело Тумвист Рингостси'
    verify('This nameless being was '+corpse+', animated by unknown forces.',
           'Это безымянное существо — тело Тумвист Рингостси, оживлённое неведомыми силами.')
    for text in [f'«{corpse}»',corpse+'!',"Tumwist Unrelated's corpse","Tumwist X's corpse"]:
        assert dec(g[b'english_label'](enc(text)))==text
    assert dec(g[b'raised_figure'](enc('гоблин-зомби.'),enc('гоблин'),2)[0])=='гоблина-зомби'
    assert not g[b'raised_figure'](enc('гоблин-зомби'),enc('эльф'),2)
    assert not g[b'raised_figure'](enc('Марек «гоблин-зомби»'),enc('гоблин'),2)
    assert dec(g[b'raised_figure'](enc('зомби человек'),enc('человек'),2)[0])=='человека-зомби'
    assert dec(g[b'raised_figure'](enc('зомби эльф'),enc('эльф'),5)[0])=='эльфом-зомби'
    assert not g[b'raised_figure'](enc('зомби человек'),enc('кобольд'),2)
    assert not g[b'raised_figure'](enc('зомби Марек'),enc('Марек'),2)
    g[b'clear_subjects']()
    who[b'first_name'],who[b'label'],who[b'native']=map(enc,['тумвист','тумвист Boldbreaches','тумвист рингостси'])
    verify('— легендарное изделие: аргиллитовая статуэтка of Tumwist Boldbreaches.',
           'аргиллитовая статуэтка','Тумвист Рингостси')
    populate(L,g,50)
    assert not g[b'portrait_subject'](b'Tumwist Unrelated')
    verify('Предмет изображение of a листрозавр in коричневый циркон.','листрозавра','коричневого циркона')
    verify('— легендарное изделие: статуэтка из коричневого циркона of a lystrosaurus.','листрозавра','коричневого циркона')
    verify('Это статуэтка из перистого агата of a tyrannosaurus. Предмет изображение of a тираннозавр in перистый агат.',
           'тираннозавра','перистого агата')
    raw=('Это статуэтка из коричневого циркона of a lystrosaurus. Предмет этоn изображение of a листрозавр '
         'in коричневый циркон. Материал инкрустации — столовой огранки бесцветные турмалины.')
    result=plain(raw)
    assert result==('Это статуэтка из коричневого циркона, изображающая листрозавра. '
                    'Материал инкрустации — столовой огранки бесцветные турмалины.'),result
    assert plain(result)==result
    assert plain(raw.replace('коричневый циркон.','перистый агат.')).count('листрозавра')==2
    verify('— легендарное изделие: кунцит unu.','«уну»','кунцита')
    verify('Это цаворит givel. The keyboard сделан из мел. The case сделан из цаворит. The strings сделаны из сталь.',
           '«гивел»','Клавиатура сделана из мела.','Корпус сделан из цаворита.','Струны сделаны из стали.')
    verify('Это кунцит unu. The bellows сделан из кабан кожа. The bag сделан из кунцит. The drone pipe сделан из гигантская пещерная жаба кость.',
           'Мехи сделаны из кожи кабана','Воздушный мешок сделан из кунцита','Бурдонная трубка сделана из кости гигантской пещерной жабы')
    for s in ['Это рубин testinstrument.','— легендарное изделие: статуэтка of Notverified Player.',
              'Цитата «The case сделан из цаворит.»']:
        assert plain(s)==s,(s,plain(s))
    for k,index,terms in [
            ('lex3p72',3,['цилиндрическим каналом','3,5 октавы','два регистра','язычковый','звучный']),
            ('lex3p79',3,['46 струн','защипнуть','6 октав','три регистра','тембр']),
            ('lex2p145',657,['Вскрытое Железо. Новый подход']),
            ('lex2p79',115,['Киб Ушатабод. Полное руководство']),
            ('lex3p8',47,['творение Асмела','род. 79 ум. 97']),
            ('lex3p5',2,['капитан стражи','Балка Низин']),
            ('lex3p62',2,['изображение','из аргиллита','Тумвист']),
            ('lex3p41',1,['кости леопарда']),
            ('lex3p61',1,['кости барсука'])]:
        pages=Page(W/'screens/classicTown2'/(k+'.txt')).paras
        p=pages[index]
        parts=[(int(key[1]),int(key[2]),' '.join(x[8] for x in group if x[8]))
               for key,group in itertools.groupby(p.bag,lambda x:tuple(x[5:8]))]
        result=render(parts)
        assert not re.search('[a-zA-Z]',result),(k,result)
        for word in terms:
            assert word in result,(k,word,result)
    g[b'clear_subjects']()
    who[b'nickname']=enc('Имя игрока')
    unknown='Это статуэтка of Tumwist Boldbreaches.'
    assert plain(unknown)==unknown
    print('Old figurines, instruments, chapters and book titles OK')


if __name__=='__main__':
    check()
