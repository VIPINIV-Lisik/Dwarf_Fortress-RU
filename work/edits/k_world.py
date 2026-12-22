from common import *
def apply(t):
    # Short clauses from the contacts, missions and diplomacy panels.
    def use(en,ru):
        if en not in t.data['exe_dict'] and en not in t.data['dictionary']:
            raise ValueError(en)
        t.term(en,ru,'existing')
    for line in """Alliance|Союз
Skirmishing|Стычки
They offer tribute|Платят дань
They accept tribute|Получают дань
Economically linked to you|Связаны с вами торговлей
No workers available|Нет свободных работников
Cannot make request without leader|Сначала назначьте руководителя
Cannot order mission without leader|Для задания нужен руководитель
Inaccessible mission location|До цели не добраться
Click to request workers|Запросить работников
Click to explore this site (creates new mission)|Начать разведку поселения (новая миссия)
Click to contact/raid this site (creates new mission)|Начать переговоры или набег (новая миссия)
No civilized population|Нет жителей из известных цивилизаций
Your site government|Власти вашей крепости
This land has no important leaders.|В этих землях нет влиятельных правителей.
Offering tribute|Выплата дани
Accepting tribute|Получение дани
You can look at trade information once you have|Сведения о торговле появятся, когда вы назначите
a broker with appraisal skill.|торгового посредника, умеющего оценивать товары.
Need civilization military leader|Нужен военачальник цивилизации
Need military leader|Нужен военачальник
No notable skills|Нет выдающихся навыков
Free captives belonging to your civilization|Освободить пленных из нашей цивилизации
Messenger (unfilled)|Гонец не назначен
Click for assignments and details|Открыть назначения и подробности
This mission cannot be altered now.|Сейчас эту миссию изменить нельзя.
Request workers|Запросить работников
No requestable workers|Нет работников, которых можно пригласить
Done assigning|Завершить назначения
Choose a proposal.|Выберите предложение.
Assign messengers.|Назначьте гонцов.
Assign squads.|Назначьте отряды.
Click to view all news and rumors|Показать все новости и слухи
Last known to be traveling|По последним сведениям, в пути
Claimed by your local government|Претендуют власти вашей крепости
Claimed by local family|Претендует местная семья
Release other prisoners|Освободить остальных пленников
Take important treasures|Захватить главные сокровища
Loot other items|Забрать прочую добычу
Steal livestock|Угнать скот
Raid (squads will try to avoid detection)|Набег (отряды постараются пройти незаметно)
Pillage (openly attack)|Грабёж (открытое нападение)
Raze (openly attack and destroy site)|Разорение (напасть и уничтожить поселение)
Demand one-time tribute|Потребовать разовую дань
Demand ongoing tribute|Потребовать регулярную дань
Conquer and occupy|Завоевать и оставить гарнизон
Demand surrender and occupy|Потребовать сдачи и оставить гарнизон
WARNING:  If successful, your soldiers will join the|Внимание! В случае успеха бойцы останутся
occupation and not return.  Your new holdings will|в гарнизоне и домой не вернутся. Управлять
be manageable from this screen.|новыми владениями можно будет с этого экрана.
Seek alliance|Предложить союз
Improve trade|Расширить торговлю
Demander unconditional surrender|Потребовать безоговорочной капитуляции
No specific orders|Без особых приказов
Saving units...|Сохранение существ...
Saving jobs...|Сохранение заданий...
Saving schedules...|Сохранение расписаний...
Characterizing raw data...|Обработка исходных данных...
I have no idea where it is.|Понятия не имею, где это.
Last I heard, you held it.|Говорят, в последний раз это было у вас.
Last I remember, I had it.|Насколько я помню, это было у меня.
Last I heard, I had it.|Говорят, в последний раз это было у меня.
""".splitlines():
        use(*line.split('|',1))
    for en,ru in {
        'Site government: ':'Власти поселения — ',
        'Request workers from ':'Запросить работников — ',
        'Last in ':'Последнее место — ',
        'Last held by ':'Владелец — ',
        'Claimed by local ':'Претендует местный ',
        'Mission Report: ':'Отчёт о миссии — ',
        'Last I heard, it was in ':'По слухам, это было в поселении ',
        'Last I heard, it was held by ':'Мне говорили, что последний владелец — ',
        'Last I saw, it was in ':'В последний раз мне попадалось это в поселении ',
        'Last I saw, it was held by ':'На моих глазах этим владел ',
    }.items():use(en,ru)

