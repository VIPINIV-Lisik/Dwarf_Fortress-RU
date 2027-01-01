"""Old English saves retain procedural creature descriptions outside the RAW files."""

import collections
import re

from common import W, dec, enc, read
from history_rows import glob_pages, page_file
from leg_corpus import Page
from test_grammar import lua_init


def check():
    lua,_,g,h=lua_init()
    def ru(s):return dec(g[b'english_prose'](enc(s)))
    def label(s,lead=''):return dec(g[b'english_label'](enc(s),enc(lead)))
    raw=W/'staging/english/data/vanilla/vanilla_descriptors/objects/descriptor_color_standard.txt'
    shades={dec(v) for v in g[b'terms'][b'shade'].keys()}
    if raw.exists():
        standard=set(re.findall(r'\[NAME:([^\]]+)\]',read(raw)))
        assert len(standard)==136 and standard<=shades,standard-shades
    assert len(shades)>=145
    for shade in shades:
        for pattern in ('eye glows %s','%s hair is long and wavy','%s scales are large and close-set',
                        '%s exoskeleton is warty','%s feathers are downy'):
            source='Its '+pattern%shade+'.'
            translated=ru(source)
            assert translated and not re.search('[a-zA-Z]',translated) and ru(translated)==translated,(source,translated)
    for s,want in [
        ('An enormous scaly flat worm.', 'Огромный чешуйчатый плоский червь.'),
        ('A small scaly humanoid.', 'Маленькое чешуйчатое человекоподобное существо.'),
        ('A small feathered scorpion.', 'Маленький пернатый скорпион.'),
        ('A scaly octopod. It has a fat, bulging trunk.', 'Чешуйчатый осьминог. У существа толстый вздутый хобот.'),
        ('Its ecru hair is long and wavy.', 'Светло-бежевая шерсть длинная и волнистая.'),
        ('Its charcoal hair is long and shaggy.', 'Угольно-чёрная шерсть длинная и косматая.'),
        ('Its dark olive feathers are long and sparse.', 'Тёмно-оливковые перья длинные и редкие.'),
        ('Its burnt umber feathers are downy.', 'Пуховые перья цвета жжёной умбры.'),
        ('Its burnt sienna hair is short and even.', 'Шерсть цвета жжёной сиены короткая и ровная.'),
        ('Its burnt umber exoskeleton is warty.', 'Панцирь цвета жжёной умбры покрыт бугорками.'),
        ('Its eye glows burnt sienna.', 'Глаз светится цветом жжёной сиены.'),
        ('Its cornflower skin is waxy.', 'Васильковая кожа словно восковая.'),
        ('Its brass scales are large and overlapping.', 'Латунные чешуйки крупные и заходят друг на друга.'),
        ('A huge blob composed of vomit.', 'Огромный сгусток из рвотной массы.'),
        ('A large three-eyed humanoid.', 'Крупное трёхглазое человекоподобное существо.'),
        ('A gigantic humanoid composed of salt.', 'Гигантское человекоподобное существо из соли.'),
        ('Its white skin is warty.', 'Белая кожа покрыта бородавками.'),
        ('Its eyes glow green.', 'Глаза светятся зелёным.'),
        ('Its eye glows ultramarine.', 'Глаз светится ультрамариновым.'),
        ('Its red scales are small and close-set.', 'Красные чешуйки мелкие и плотно прилегают друг к другу.'),
        ('It has a square shell and it shambles sluggishly.', 'У существа квадратный панцирь. Медленно ковыляет.'),
        ('Now you will know why you fear the night.', 'Теперь вы узнаете, почему боитесь ночи.'),
        ('из дварфа в spouse of the night freak.', 'из дварфа в супругу ночного урода.'),
        ('из человека в moon creature husband.', 'из человека в мужа лунного создания.'),
        ("из эльфа в night's fist.",'из эльфа в кулака ночи.'),
        ("из эльфа в Asmel's experiment.",'из эльфа в творение Асмела.'),
        ("из человека в soldier of EdЙm.",'из человека в солдата Эдема.'),
        ("из эльфа в «Asmel's experiment».","из эльфа в «Asmel's experiment»."),
        ('На плите начертано: "The secrets of life and death".', 'На плите начертано: «Тайны жизни и смерти».'),
        ('На плите начертано: "I am Nobody, The New, once of the Underworld. By Foo, I bind myself to this place.".',
         'На плите начертано: "I am Nobody, The New, once of the Underworld. By Foo, I bind myself to this place.".'),
        ('It has an unknown mod feature.', 'It has an unknown mod feature.'),
        ('A great mystery composed of dragon glass.', 'A great mystery composed of dragon glass.'),
    ]:
        out=ru(s)
        assert out==want,(s,out,want)
        assert ru(out)==out
    for s,lead,want in [
        ('Лора, "Друг", (ж.) дварф necromancer','','Лора, "Друг", (ж.) дварф-некромант'),
        ('Урист, "night monster", дварф','','Урист, "night monster", дварф'),
        ('«night monster»','','«night monster»'),
        ('spouseа of, night freak Лора','похищает','супругу ночного урода Лора'),
        ('hillа titan Тош','гибнет от руки','титана холмов Тош'),
        ('tortoiseу fiend Мевена','помогает','черепашьему демону Мевена'),
        ('night ogre Урист','вступает в схватку с','ночным огром Урист'),
        ('forgottenом beast Ити','вступает в стычку с','забытым чудовищем Ити'),
        ("night'sа ночной кошмар",'от руки','кошмара ночи'),
        ('троллю consort of, night Алат','помогает','супруге ночного тролля Алат'),
        ('тролля consort of, night Алат','нападает на','супругу ночного тролля Алат'),
        ('полуночное чудовище bridegroom Имуш','','жених полуночного чудовища Имуш'),
        ('полуночного чудовища bridegroom Имуш','от руки','жениха полуночного чудовища Имуш'),
        ('brute spouse из nightа Джепум','и ставят','супругу ночного громилы Джепум'),
        ('husband из сумеречного ужаса Лебейу','','муж сумеречного ужаса Лебейу'),
        ('handа of night Адела','похищает','длань ночи Адела'),
        ('soldier of EdЙm Лимул','','солдат Эдема Лимул'),
        ('the soldier of EdЙm Лимул','','the солдат Эдема Лимул'),
        ('Лимул Риготтун, "Лимул Ремеслодверова", (ж.) soldier of EdЙm','','Лимул Риготтун, "Лимул Ремеслодверова", (ж.) солдат Эдема'),
        ('Лимул Риготтун, "soldier of EdЙm", (ж.) дварф','','Лимул Риготтун, "soldier of EdЙm", (ж.) дварф'),
        ('Лимул Риготтун — soldier of EdЙm. Год рождения — 142.','','Лимул Риготтун — солдат Эдема. Год рождения — 142.'),
        ('Лимул Риготтун, soldier of EdЙm,','','Лимул Риготтун, солдат Эдема,'),
        ("Тилири Святоорехов the Asmel's experiment,",'',"Тилири Святоорехов, творение Асмела,"),
        ('Засит Драгописьмов the mistake of DУbar,','','Засит Драгописьмов, ошибка Добара,'),
        ('Эруш Полоскользов the experiment of Onget,','','Эруш Полоскользов, творение Онгэта,'),
        ('Засит «the mistake of DУbar»,','','Засит «the mistake of DУbar»,'),
        ('Униб Шешекзулбан — eye of Seдam dismal butcher. Год рождения — 123.','',
         'Униб Шешекзулбан — око Сенама, мрачный мясник. Год рождения — 123.'),
        ('Кадол Узолниш — eye of Seдam sepulcher ghoul. Год рождения — 146.','',
         'Кадол Узолниш — око Сенама, могильный вурдалак. Год рождения — 146.'),
        ('eye of Seдam sepulcher ghoul','','око Сенама, могильный вурдалак'),
        ('eyeа of Seдam sepulcher ghoul','от руки','ока Сенама, могильного вурдалака'),
        ('eye of Seдam sepulcher ghoul Ате Спиралезмеова','','могильный вурдалак Ате Спиралезмеова (око Сенама)'),
        ('eye of Seдam sepulcher ghoul Ате Спиралезмеова.','от руки','могильного вурдалака Ате Спиралезмеова (око Сенама).'),
        ('Надпись: soldier of EdЙm','','Надпись: soldier of EdЙm'),
        ('experiment of Onget Эруш','','творение Онгэта Эруш'),
        ("StinthДd'sом experiment Дорен",'','творением Стинтада Дорен'),
        ("Asmel's experiment Урист",'вступает в стычку с','творением Асмела Урист'),
        ("«Asmel's experiment»",'',"«Asmel's experiment»"),
        ("Надпись: Asmel's experiment",'',"Надпись: Asmel's experiment"),
        ("«полуночное чудовище bridegroom»",'',"«полуночное чудовище bridegroom»"),
        ('experiment of UnverifiedName','','experiment of UnverifiedName'),
        ("UnverifiedName's nightmare",'',"UnverifiedName's nightmare"),
    ]:
        assert label(s,lead)==want,(s,label(s,lead),want)
        assert label(want,lead)==want,want
    for who,expected in [("StinthДd'sа disaster",'бедствия Стинтада'),("Ingish'sа ночной кошмар",'кошмара Ингиша'),
                         ("Asmel'sа creature",'создания Асмела'),('dogа of Asmel','пса Асмела'),
                         ('mistakeа of DУbar','ошибки Добара'),('houndа of night','гончей ночи')]:
        assert ru('гибнет от руки '+who+' в')=='гибнет от руки '+expected+' в',who
    assert dec(g[b'epoch'](enc('The Age of Roc and Hill Titan')))=='Эпоха руха и титана холмов'
    assert dec(g[b'booktitle'](enc('Тёмная крепость: A Новый подход')))=='Тёмная крепость: Новый подход'
    assert dec(g[b'legend_office'](b'head'))=='глава'
    for mixed,source,correct in [
        ('Борьба of Животные: Новый подход','The Struggle of Animals: A New Approach','Борьба животных. Новый подход'),
        ('Болезни of Животные: Полное руководство','The Diseases of Animals: The Definitive Guide',
         'Болезни животных. Полное руководство'),
        ('Колесо-and-Axles: Истина','The Wheel-and-Axles: The Truth','Правда о колёсно-осевых механизмах'),
    ]:
        for form in (mixed,source):
            assert dec(g[b'booktitle'](enc(form)))==correct,form
    for form in ('The Economy, My Love','Economy, My Любовь','Экономика, My Любовь'):
        assert dec(g[b'booktitle'](enc(form)))=='Экономика, любовь моя',form
    assert ru('гидра-зомби, animated by unknown forces.')=='гидра-зомби. К жизни это существо вернули неведомые силы.'
    assert 'Нападающий — рух-зомби Улде' in ru('во время события «Второй набег на крепость. Нападающий — zombie рух Улде».')
    for trial,idx,person in [
        ('enPocket2',0,'Спотриб Киш'),('enPocket2',1,'Ирси Севат'),
        ('enShort2',0,'Зотирдисут Гедорлур'),('enShort2',1,'Омуболо'),
        ('enShort2',2,'Тараг Рурабир Нетгонитег'),
    ]:
        page=Page(W/'screens'/trial/f'lex4p{idx}.txt')
        text=ru(page.paras[2].text)
        assert text.startswith('На плите начертано: «Я — '+person+', '),text
        assert not re.search('[a-zA-Z]',text) and 'из глубин преисподней. Именем ' in text
        assert text.endswith('я связываю себя с этим местом».')
    sentences=collections.Counter()
    for trial in ['enPocket2','enShort2']:
        for path in glob_pages(W/'screens'/trial, 'lex1p*.txt'):
            with page_file(path).open('rb') as f:
                title=dec(f.readline()).strip()
            if not re.search('[a-z]',title):
                continue
            localized=label(title)
            assert not re.search('[A-Za-z]',localized),(path.stem,localized)
            for s in re.split('(?<=[.!?]) +',Page(path).paras[0].text):
                if re.match('^(?:A |An |It has |Its |It is |It appears |Beware |Now you |It undulates )',s) and not re.search('[А-Яа-яЁё]',s):
                    sentences[s]+=1
    miss=[(s,ru(s)) for s in sentences if re.search('[A-Za-z]',ru(s))]
    print('English saves:',len(sentences),'different creature sentences,',sum(sentences.values()),'occurrences,',len(miss),'missed')
    assert len(sentences)>270 and not miss,miss[:8]


if __name__=='__main__':
    check()
