"""Declensions and saved-world book titles, including unknown player labels."""

from common import dec, enc
from edits.t_english import topic_forms
from test_grammar import lua_init


def check():
    for source,index,expected in [
        ('Звёздные карты',1,'звёздных карт'),('Кузнечные мехи',5,'кузнечных мехах'),
        ('Долгота дня и времена года',1,'долготы дня и времён года'),
        ('Человек',3,'человека'),('Сила воли',4,'силой воли'),
        ('Карты торговых путей',2,'картам торговых путей'),
        ('Приливы и Луна',5,'приливах и Луне'),('Путь Луны',4,'путём Луны'),
        ('Времена года и Солнце',1,'времён года и Солнца'),
        ('Осадки и реки',1,'осадков и рек'),
        ('Соперник',3,'соперника'),('Отдых',1,'отдыха'),
        ('Ничто',4,'ничем'),('Всё',2,'всему'),('Родословная',5,'родословной'),
        ('Загрязнённая вода',3,'загрязнённую воду'),('Эндемические заболевания',1,'эндемических заболеваний'),
    ]:
        got=topic_forms(source)[index]
        assert got==expected,(source,index,expected,got)
    L,m,G,T=lua_init()
    for en,ru in [
        ('A Treatise on the Gutter','Трактат о канаве'),
        ('An Introduction to the Economy','Введение в экономику'),
        ('Did Similar Triangles Falter?','Подвели ли нас подобные треугольники?'),
        ('Did the Movement of Animals Falter?','Подвело ли нас движение животных?'),
        ('Did the Economy Falter?','Подвела ли нас экономика?'),
        ('Can Rainfall and Rivers Save The World?','Ждать ли миру спасения от осадков и рек?'),
        ('Commentary on Maps and the Economy','Комментарии к картам и экономике'),
        ('The Future of the Center','Будущее центра'),
        ('The Student\'s Moon\'s Path','Путь Луны для учащихся'),
        ('The Study of the Gear','Изучение шестерни'),
        ('The Moving Sun and Other Topics','Движение Солнца и другие темы'),
        ('The Trees: A Brief History','Краткая история деревьев'),
        ('The Height of Tides In Theory','Высота приливов в теории'),
        ('The Light of Day and The Coming Troubles','Дневной свет и грядущие беды'),
        ('The Moon\'s Path, Abridged','Путь Луны в сокращении'),
        ('An Exploration of Trade','Исследование торговли'),
        ('Exploration of Торговля','Исследование торговли'),
        ('Interpretations of the Forest Retreat','Толкования лесного убежища'),
        ('A Humble Offering to the Rising of the Sun','Скромное подношение восходу Солнца'),
        ('The Economy, My Love','Экономика, любовь моя'),
        ('The Moves: до и после','Ходы: до и после'),
        ('Вопросы и ответы. the Overlord','Вопросы и ответы. Повелитель'),
        ('Common Sense Star Charts','Звёздные карты с точки зрения здравого смысла'),
        ('It Must Have Been Gaiety','Должно быть, это было веселье'),
        ('It Must Have Been Decorum','Должно быть, это были приличия'),
        ('The Sun and Moon','Солнце и Луна'),
        ('The Sun Sets on Moon','Закат над Луной'),
        ('My Friend the Brute Of The Night','Мой друг — ночной громила'),
        ('The Sun Sets on the Brutes Of The Night','Закат над ночными громилами'),
        ('The Elf язык и прочее','Эльфийский язык и прочее'),
        ('On My Custom Zyxquux','On My Custom Zyxquux'),
        ('The Sketchbook of Zyxquux','The Sketchbook of Zyxquux'),
    ]:
        got=dec(G[b'booktitle'](enc(en)))
        assert got==ru,(en,ru,got)
        assert G[b'booktitle'](enc(ru))==enc(ru),ru
    print('Book subjects, case selection, quoted names and custom titles passed')


if __name__=='__main__':
    check()
