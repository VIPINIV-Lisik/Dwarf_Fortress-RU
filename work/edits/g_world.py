from common import *
def apply(t):
    t.lines("""
Minimum Дренаж|Минимальный дренаж
Maximum Дренаж|Максимальный дренаж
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
    for term,gen,lower,upper in [('Высота','высот','Мин. высота','Макс. высота'),('Осадки','осадков','Мин. количество осадков','Макс. количество осадков'),('Температура','температуры','Мин. температура','Макс. температура'),('Дренаж','дренажа','Мин. дренаж','Макс. дренаж'),('Дикость','дикости','Мин. дикость','Макс. дикость'),('Вулканизм','вулканизма','Мин. вулканизм','Макс. вулканизм')]:
        for k,r in [('Minimum '+term,lower),('Maximum '+term,upper),(term+' X-Variance','Разброс '+gen+' по X'),(term+' Y-Variance','Разброс '+gen+' по Y')]:
            t.term(k,r,'ui')
    t.lines("""
The event featured|В программе были
You: |Вы: 
You say: |Вы: 
You shout: |Вы кричите: 
""",'ui')

