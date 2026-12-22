from common import *

# Nearby remarks, also reused in the Adventure announcements list. The noun
# inflector can decline a first name without the byname. In lines with a
# named partner, both participants can be subjects in the nominative.
remarks = """I played with {X}.|Удалось поиграть с {X:ins}.
I have performed the rites of {X} in this dubious place.|В этом сомнительном месте мне довелось совершить обряды в честь божества {X}.
I have communed with {X} in this holy place.|В этом святом месте мне удалось пообщаться с божеством по имени {X}.
{X} and I broke up.|{X} и я расстались.
{X} and I are divorced.|{X} и я развелись.
I have fallen for {X}.|Теперь в моём сердце только {X}.
I have improved my {X@skill}.|Теперь я лучше владею навыком «{X}».
I have improved my {X}.|Теперь я лучше владею навыком «{X}».
I have mastered {X@skill}.|Теперь я в совершенстве владею навыком «{X}».
I have mastered {X}.|Теперь я в совершенстве владею навыком «{X}».
I shall name you {X}.|Отныне твоё имя — {X}.
I can't believe {X} is dead.|Не могу поверить... Неужели {X} уже не в живых?
{X} is dead?|{X} больше не в живых?
{X} is really dead.|{X} и правда больше не в живых.
{X} killed {Y}.|{X} лишает жизни {Y:acc}.
{X}, slayer of {Y}.|{X}, убийца {Y:gen}.
{X} has killed.|На счету {X:gen} уже есть убийство.
I am separated from {X}.|{X} и я разлучены.
I am reunited with my {X}.|Наконец-то рядом со мной снова {X}.
I am together with my {X}.|Теперь рядом со мной {X}.
I defeated {X}.|Мой противник — {X}. Победа за мной.
I abducted {X}.|Похищение — моих рук дело. Моя жертва — {X}.
I murdered {X}.|Это убийство — моих рук дело. Моя жертва — {X}.
I must pray to {X}.|Мне нужно помолиться божеству по имени {X}.
{X} has been recognized.|{X} теперь пользуется признанием.
{X} will be recognized.|{X} получит признание.
I can now reside in {X}.|Теперь мне разрешено жить в поселении «{X}».
I am now part of {X}.|Теперь и я в рядах «{X}».
I was denied residency in {X}.|Мне отказали в праве жить в поселении «{X}».
The temple petition for {X} was rejected.|Прошение о строительстве храма для «{X}» отклонили.
The temple petition for {X} was ignored.|Прошение о строительстве храма для «{X}» осталось без ответа.
The agreement to establish a temple for {X} was abandoned.|Договор о строительстве храма для «{X}» расторгли.
The guildhall petition for {X} was rejected.|Прошение о зале гильдии «{X}» отклонили.
The guildhall petition for {X} was ignored.|Прошение о зале гильдии «{X}» осталось без ответа.
The agreement to establish a guildhall for {X} was abandoned.|Договор о строительстве зала гильдии «{X}» расторгли.
I was rejected by {X}.|{X} отвечает мне отказом.
Somebody has better {A@qarr} arrangements than I do.|У кого-то {A} лучше, чем у меня.
I made friends with {X}.|{X} и я подружились.
I got into an argument with {X}.|{X} и я поспорили.
I got into an argument.|Не обошлось без спора.
I am forming a grudge against {X}.|Похоже, я начинаю таить обиду на {X:acc}.
I was accosted by {X}.|Ко мне пристаёт {X}.
I was pestered by {X}.|{X} не даёт мне покоя.
{X} was given away.|{X} теперь у других.
I acquired {X}.|Теперь у меня есть {X}.
There was a scholarly lecture in {X}.|Состоялась научная лекция на тему «{X}».
There was a performance in {X}.|В «{X}» прошло представление.
I was near to a caged {X}.|Рядом со мной в клетке — {X}.
I taught {X}.|Мне довелось преподавать «{X}».
I learned about {X}.|Теперь я больше знаю о {X:pre}.
I wrote {X}.|«{X}» — моё сочинение.
I read {X}.|Мне довелось прочитать «{X}».
I learned {X}.|Мне удалось освоить «{X}».
I wrote an untitled composition.|Моё новое сочинение пока без названия.
I learned powerful knowledge.|Теперь мне доступно знание огромной силы.
I've made a breakthrough regarding {X}.|Мне удалось совершить прорыв в изучении темы «{X}».
I just don't understand {X}.|Мне никак не разобраться в теме «{X}».
I've been discussing {X}.|Мы обсуждали тему «{X}».
I've been mulling over {X}.|Мне всё не даёт покоя одна тема — «{X}».
I gave birth to {X}.|У меня родился ребёнок по имени {X}.
I have become a parent of {X}.|Теперь у меня есть ребёнок по имени {X}.
I have become a parent.|Теперь у меня есть ребёнок.
The body of {M@qmy} decayed without burial.|Тело {M} истлело без погребения.
I conducted a meeting in {S@qsetting}.|Моя встреча прошла {S}.
I saw {X} on display in my personal museum.|В моём личном музее выставлено вот что — {X}.
I saw a piece on display in my personal museum.|В моём личном музее выставлен экспонат.
It was {X}.|Это было {X}.
I have been praying to {X}.|Я возношу молитвы божеству по имени {X}.
I've been praying to {X}.|Я возношу молитвы божеству по имени {X}.
I have been considering {T@qtheme}{X}.|Меня занимает тема «{X}».
I've been considering {T@qtheme}{X}.|Меня занимает тема «{X}».
I have been contemplating {T@qtheme}{X}.|Я размышляю над темой «{X}».
I've been contemplating {T@qtheme}{X}.|Я размышляю над темой «{X}».
Did you hear the one about the {X} and the {Y}?|Знаете анекдот про {X:acc} и {Y:acc}?"""

# The ten labels are the relationship terms used in the original speech
# dictionary. Handle the object and instrumental explicitly in each case.
roles="""pet|моего питомца|моим питомцем|напал мой собственный мёртвый питомец
spouse|супруга|супругом|напал мой покойный супруг
lover|возлюбленного|возлюбленным|напал мой покойный возлюбленный
sibling|брата или сестру|братом или сестрой|напал кто-то из моих умерших братьев и сестёр
mother|мою мать|матерью|напала моя покойная мать
father|моего отца|отцом|напал мой покойный отец
child|моего ребёнка|ребёнком|напал мой погибший ребёнок
animal training partner|зверя, которого я обучаю|зверем, которого я обучаю|напал мёртвый зверь, с которым мы вместе тренировались
friend|моего друга|другом|напал мой покойный друг
acquaintance|моего знакомого|знакомым|напал мой покойный знакомый"""

def apply(t):
    count=0
    for line in remarks.splitlines():
        en,ru=line.split('|')
        assert en in t.tkeys,en
        t.pattern(en,ru)
        if '{' not in en:t.term(en,ru,'existing')
        count+=1
    for line in roles.splitlines():
        who,obj,partner,attacked=line.split('|')
        end=',' if ',' in partner else ''
        t.pattern(f'I am together with my {who}.',f'Мы с {partner}{end} вместе.')
        t.pattern(f'I am reunited with my {who}.',f'Мы с {partner}{end} снова вместе.')
        t.pattern(f'My {who} was expelled.',obj[0].upper()+obj[1:]+' изгнали.')
        t.pattern(f'I was attacked by my own dead {who}.',f'На меня {attacked}.')
        count+=4
    for key,ru in [('burial','Кому-то обеспечены похороны лучше, чем мне.'),
                   ('dining','У кого-то столовая лучше моей.'),
                   ('sleeping','У кого-то спальня лучше моей.'),
                   ('office','У кого-то кабинет лучше моего.')]:
        t.pattern(f'Somebody has better {key} arrangements than I do.',ru)
        count+=1
    # These are completions of "begins"/"begin", not separate clauses.
    t.lines("""
 playing with | играть с 
playing with|играть с
 playing make believe.| играть понарошку.
playing make believe.|играть понарошку.
I played make believe.|Как здорово было поиграть понарошку!
""",'existing')
    t.term('Some children begin playing make believe.','Несколько детей начинают играть понарошку.','ui')
    t.meta['spoken_reactions']=count
