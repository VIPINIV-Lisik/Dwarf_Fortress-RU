def apply(t):
    # The executable and the compact menu require different lengths.
    for key,full,short in [('Minimum Дренаж','Минимальный дренаж','Мин. дренаж'),
                           ('Maximum Дренаж','Максимальный дренаж','Макс. дренаж')]:
        t.term(key,short,'ui')
        t.term(key,full,'exe')
    t.lines("""
Дренаж X-Variance|Разброс дренажа по X
Дренаж Y-Variance|Разброс дренажа по Y
Drainage Mesh Size|Шаг сетки дренажа
 Drainage Weighted Range (| Вес дренажа в диапазоне (
 Elevation Weighted Range (| Вес высот в диапазоне (
 Rainfall Weighted Range (| Вес осадков в диапазоне (
 Temperature Weighted Range (| Вес температур в диапазоне (
 Volcanism Weighted Range (| Вес вулканизма в диапазоне (
 Savagery Weighted Range (| Вес дикости в диапазоне (
""")
    for term,gen,lower,upper in [('Высота','высот','Мин. высота','Макс. высота'),('Осадки','осадков','Мин. количество осадков','Макс. количество осадков'),('Температура','температуры','Мин. температура','Макс. температура'),('Дикость','дикости','Мин. дикость','Макс. дикость'),('Вулканизм','вулканизма','Мин. вулканизм','Макс. вулканизм')]:
        for k,r in [('Minimum '+term,lower),('Maximum '+term,upper),(term+' X-Variance','Разброс '+gen+' по X'),(term+' Y-Variance','Разброс '+gen+' по Y')]:
            t.term(k,r,'ui')
    t.lines("""
The event featured|В программе были
You: |Вы: 
You say: |Вы: 
You shout: |Вы кричите: 
""",'ui')

