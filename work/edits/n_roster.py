from common import *

def apply(t):
    crafts={'tanner':'дубильщик','leatherworker':'кожевник','metalsmith':'металлург',
        'strand extractor':'добытчик нитей','animal dissector':'препаратор животных',
        'fish dissector':'препаратор рыбы','stonecrafter':'камнерез','thresher':'молотильщик',
        'fishery worker':'рыбопромысловик','suturer':'зашиватель ран'}
    for k,v in crafts.items():
        for label in sorted({k,k.title(),k.capitalize()}):
            t.term(label,v if label==k else v.capitalize(),'existing')
    t.lines("""Select how squads will use this space.|Укажите, как отрядам использовать эту зону.
Assigned residents will only|Жители работают лишь
perform tasks in any of their|в границах назначенных
active assigned burrows.|им активных участков.
Choose a symbol for the burrow.|Выберите обозначение участка.
Building track stops is recommended!|Здесь стоит построить путевой упор.
Track stop|Путевой упор
Track Stop|Путевой упор
Loading vehicles...|Загрузка вагонеток...
(Vehicle moved to next stop if any condition triggered.)|Для отправления достаточно выполнить одно из условий.
Minecart rollers can vary in length.|Длину роликового конвейера можно менять.
Remove assignment|Снять назначение
No relevant skills|Нет подходящих навыков
Leave Vacant|Никого не назначать
VACANT|Свободно
NEW|Назначить
Prof|Роль
Stray |Ничей 
stray |ничей """,'existing')
    t.pattern('Choose a vehicle for {A}.','Выберите вагонетку для линии «{A}».')
    # Stray in the stock list means that the animal has no individual owner.
    # Retain old aliases for previously translated labels.
    part=['ничей','ничья','ничьё','ничьи']
    for r in t.tables['agree']:
        if r[:2]==['A','stray']:
            for i,s in enumerate(part):t.change(r,i+2,s,'agree/A',r[1])
    for key in part:
        if not any(r[:2]==['A',key] for r in t.tables['agree']):
            t.tables['agree'].append(['A',key]+part)
            t.changes.append((t.mark,'agree/A',key,'',' '.join(part)))
