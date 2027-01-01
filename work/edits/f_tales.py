import collections
import re

from common import to_tsv
from edits.f_legends import credited_titles, event


def titles(t):
    lang=t.text('data/vanilla/vanilla_languages/objects/language_words.txt')
    en=lang.split('[WORD:')[1:]
    lex=t.tables['words']
    assert len(lex)==len(en)
    book={}
    forms={}
    adjectives={}
    stems=collections.defaultdict(set)
    for source,r in zip(en,lex):
        for (typ,text) in re.findall(r'\[(NOUN|ADJ|VERB):([^\]]+)\]',source):
            if typ=='NOUN':
                cols=(0,2)
                if r[5] and re.fullmatch('[a-z]+',text.split(':')[0]):
                    stems[text.split(':')[0]].add(r[5])
                for (word,n,g,gender) in zip(text.split(':'),[r[0],r[2]],[r[1],r[3]],[r[4],'p']):
                    if word and n and gender:
                        forms.setdefault(word.title(),(n,g,gender))
            elif typ=='ADJ':
                cols=(6,)
                if all(r[6:10]):
                    adjectives.setdefault(text.split(':')[0].title(),tuple(r[6:10]))
            else:
                cols=(14,16,10,10,14)
                if all(r[10:14]):
                    parts=text.split(':')
                    if len(parts)>3:
                        adjectives.setdefault(parts[3].title(),tuple(r[10:14]))
            for word,c in zip(text.split(':'),cols):
                if not word or not r[c] or not re.fullmatch(r"[a-zA-Z' -]+",word):
                    continue
                book.setdefault(word.title(),r[c].capitalize())
    book.update({'Forest Retreat':'Лесное убежище','Settlement':'Поселение','Fortress':'Крепость','Retreat':'Приют',
        'Pits':'Ямы','Mountain Halls':'Горные чертоги','Mountain Hall':'Горный чертог','Tower':'Башня','Dark Pits':'Тёмные ямы',
        'Mischievous':'Озорные','Dwarves':'Дварфы','Dwarf':'Дварф','Battle':'Сражение','King':'Король',
        'Elves':'Эльфы','Elf':'Эльф','Goblin':'Гоблин','Human':'Человек','Humans':'Люди','Goblins':'Гоблины',
        'Through':'Сквозь','Untitled':'Без названия','Fort':'Форт','Castle':'Замок','Camp':'Лагерь','Town':'Город',
        'Monastery':'Монастырь','Shrine':'Святыня','Library':'Библиотека','Tavern':'Таверна','Village':'Деревня',
        'Hall':'Зал','Hillocks':'Холмы','Hillock':'Холм','Lair':'Логово','Market':'Рынок','Cave':'Пещера',
        'War':'Война','Halls':'Залы','Streets':'Улицы','Men':'Люди','Road':'Дорога','Mountainhome':'Горная обитель',
        'Mine':'Рудник','Tomb':'Гробница','Barrow':'Курган','Vault':'Сокровищница','Outpost':'Форпост','Dark Fortress':'Тёмная крепость'})
    forms.update({
        'Friendship':('дружба','дружбы','f'),'Foraging Behavior':('пищевое поведение','пищевого поведения','n'),
        'Ritual':('обряд','обряда','m'),'Tradition':('традиция','традиции','f'),
        'Wilds':('дебри','дебрей','p'),'Independence':('независимость','независимости','f'),
        'People':('люди','людей','p'),'Dwarves':('дварфы','дварфов','p'),'Dwarf':('дварф','дварфа','m'),
        'Forest Retreat':('лесное убежище','лесного убежища','n'),'Pits':('ямы','ям','p'),
        'Mountain Halls':('горные чертоги','горных чертогов','p'),'Horns':('рога','рогов','p'),
        'Settlement':('поселение','поселения','n'),'Fortress':('крепость','крепости','f'),
        'Tree':('дерево','дерева','n'),'Trees':('деревья','деревьев','p'),
        'Mountainhome':('горная обитель','горной обители','f'),
    })
    adjectives.update({'Mischievous':('озорной','озорная','озорное','озорные'),
        'God-forsaken':('забытый богами','забытая богами','забытое богами','забытые богами'),
        'God-Forsaken':('забытый богами','забытая богами','забытое богами','забытые богами')})
    for k,(n,gen,g) in forms.items():
        if k not in book:
            book[k]=n.capitalize()
    from omegat_project import pairs
    for group,en,ru in pairs():
        if group=='book':
            book[en]=ru
    for key,gen,gender in [
        ('Art','искусства','n'),('Fairness','справедливости','f'),('Experiments','опытов','p'),
        ('Oil of Vitriol','купоросного масла','n'),('Notes','заметок','p'),('Steps','ступеней','p'),
        ('Persecution','преследования','n'),('Religion','религии','f'),('Commander','военачальника','m'),
        ('Journey','путешествия','n'),('Civilization','цивилизации','f'),('Moves','ходов','p')]:
        forms[key]=(book[key].lower(),gen,gender)
    adjectives['Awe-inspiring']=(book['Awe-inspiring'].lower(),'величественная','величественное','величественные')
    t.extra['df-ru/adaptation/bookwords.tsv']=to_tsv(sorted(book.items()))
    t.extra['df-ru/adaptation/bookforms.tsv']=to_tsv(
        [('N',k,*v) for k,v in sorted(forms.items())]+
        [('A',k,*v) for k,v in sorted(adjectives.items())]+
        [('P',k,*v) for k,v in sorted(stems.items()) if len(v)==1])
    t.meta['title_words']=len(book)
def apply(t):
    titles(t)
    for k,v in [
        ('{A} and {C} swore to support {B} in war if the latter did likewise.','{A} и {C} клянутся поддержать {B:acc} в войне на условиях взаимности.'),
        ('{A} was made a symbol of a {R@office}, {C} by {B}.','{B} объявляет {A:acc} символом должности «{R}» в {C:pre}.'),
        ('{A} was made a symbol of a {R}, {C} by {B}.','{B} объявляет {A:acc} символом должности «{R}» в {C:pre}.'),
        ('{A} was made a symbol of the {R@office} by {B}.','{B} объявляет {A:acc} символом должности «{R}».'),
        ('{A} was made a symbol of the master by {B}.','{B} объявляет {A:acc} знаком власти мастера.'),
        ('{A} razed {B} in {S}.','силы {A:gen} сравнивают {B:acc} с землёй в {S:pre}.'),
        ('{A} was looted by {B} after defeating {C}.','после победы над {C:ins} {B} забирает {A:acc} как трофей.'),
        ('{A} aided {B} in becoming a permanent part of the living world to provide opportunities for acts of valor to be performed.','{A} помогает {B:dat} навсегда закрепиться в мире живых, чтобы у героев был повод совершать подвиги.'),
        ('{A} was recognized and arrested by {B}.','власти {B:gen} опознают и арестовывают {A:acc}.'),
        ('{A} began passing a portion of corruptly-obtained funds to {B}.','{A} начинает передавать часть нечестно нажитых средств {B:dat}.'),
    ]:
        event(t,k,v)
    for k,v in [
        ('The defenders hired {A}.','Защитники нанимают {A:acc}.'),
        ('The attackers hired {A}.','Нападающие нанимают {A:acc}.'),
        ('Despite the interrogation by {A}, {B} отказался давать показания и был отпущен.','Хотя {A} ведёт допрос, {B} отказывается давать показания и выходит на свободу.'),
        ('It is украшен {M} кость.','Узор выложен из кости {M:gen}.'),
        ('It is украшен {M} копыто.','Украшение сделано из копыта {M:gen}.'),
        ('It is украшен {M} рог.','Украшение вырезано из рога {M:gen}.'),
        ('It is украшен {M}.','Материал украшений — {M}.'),
        ('It is украшено {M}.','Материал украшений — {M}.'),
        ('Произведение связано с the селение {A}.','Тема произведения — селение «{A}».'),
        ('Произведение связано с the дварф {A}.','Главный герой произведения — дварф {A}.'),
        ('Произведение связано с the гоблин {A}.','Главный герой произведения — гоблин {A}.'),
        ('Произведение связано с the эльф {A}.','Главный герой произведения — эльф {A}.'),
        ('Произведение связано с the человек {A}.','Главный герой произведения — человек {A}.'),
        ('{X} one kill','{X}. Убийств — 1'),
        ('{X} {N@num} kills','{X}. Убийств — {N}'),
        *credited_titles('На предмете написано an {X}','На предмете записан текст «{T}». Жанр — {X}. Автор — {A}.'),
        ('Произведение связано с a scuffle between {A} and {B} in {D@whenl} of {N} in which the former emerged victorious.','В произведении рассказано, как {D} {N} года {A} побеждает {B:acc} в потасовке.'),
        ('Произведение связано с a scuffle between {A} and {B} in {D@whenl} of {N} in which the latter emerged victorious.','В произведении рассказано, как {D} {N} года {B} побеждает {A:acc} в потасовке.'),
        ('Работа состоит из {N@num} главы.','Число глав — {N}.'),
        ('Работа состоит из {N@num} глав.','Число глав — {N}.'),
    ]:
        t.pattern(k,v,promote=True)
    for what,pre,phrase in [
        ('removal','from','оставляет должность'),
        ('appointment','to','получает должность'),
        ('ascension','to','вступает в должность'),
        ('election','to','по итогам выборов занимает должность')]:
        for date,rdate in [('in {D@whenl} of {N}','{D} {N} года'),('in {N}','в {N} году')]:
            t.pattern('Работа относится к the '+what+' of {A} '+pre+' the position of {R} of {B} '+date+'.',
                'Работа посвящена тому, как '+rdate+' {A} '+phrase+' «{R}» в {B:pre}.',promote=True)
    for i,k in enumerate(['первый','второй','третий','четвёртый','пятый','шестой','седьмой','восьмой','девятый','десятый','одиннадцатый','двенадцатый']):
        t.domain('chapter',k,'Глава '+str(i+1))
    for date,rdate in [('in {D@whenl} of {N}','{D} {N} года'),('in {N}','в {N} году')]:
        for key,dst in [
            ('the start as a {R} of {A} in {S} ','{A} выбирает занятие «{R}» в {S:pre}'),
            ('the marriage of {A} and {B} ','{A} и {B} заключают брак'),
            ('the settling of {A} in {S} ','{A} поселяется в {S:pre}'),
            ('the death of {A} in {S} ','{A} погибает в {S:pre}'),
            ('the appointment of {A} to the position of {R} of {S} ','{A} получает должность «{R}» в {S:pre}'),
            ('the election of {A} to the position of {R} of {S} ','{A} по итогам выборов занимает пост «{R}» в {S:pre}'),
            ('the authoring of {W} by {A} in {S} ','{A} пишет «{W}» в {S:pre}'),
            ('the creation of {W} in {S} by {A} ','{A} создаёт «{W}» в {S:pre}'),
        ]:
            t.pattern('The {O@chapter} глава охватывает '+key+date+'.','{O}. '+rdate.replace('в {N}', 'В {N}')+' '+dst+'.')

