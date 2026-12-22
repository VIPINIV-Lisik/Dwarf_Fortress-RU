from common import *
def apply(t):
    t.lines("""
Bags (Plant)|Мешки из раст. ткани
Small Cut Gems|Мелкие камни с огранкой
Large Cut Gems|Крупные камни с огранкой
Pick up how many? (0-|Сколько подобрать? (0-
You have nothing left to fire.|Боеприпасы закончились.
""", 'existing')
    t.term('Pick up how many? (0-*','Сколько подобрать? (0-*','ui')
    t.term('You have nothing left to fire.','Боеприпасы закончились.','ui')
