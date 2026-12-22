from common import *
from edits.f_legends import event

def apply(t):
    first=len(t.tprep)
    for source,target in [
        ('{A} was denied an apprenticeship under {B} in {S} as the latter prefers to work alone.',
         '{B} в {S:pre} отказывается брать {A:acc} в ученики, предпочитая работать в одиночку.'),
        ("{A} was denied an apprenticeship under {B} in {S} due to {C}'s jealousy.",
         '{B} в {S:pre} отказывается брать {A:acc} в ученики, поскольку {C} ревнует.'),
        ('{A} was denied an apprenticeship under {B} in {S} due to {C} jealousy.',
         '{B} в {S:pre} отказывается брать {A:acc} в ученики, поскольку {C} ревнует.'),
        ('{A} and {B} became friends due to a shared interest in music after a performance in {S}.',
         '{A} и {B} после выступления в {S:pre} становятся друзьями благодаря общей любви к музыке.'),
        ('{A} was the very first to discover {X}.',
         '{A} совершает открытие, опередив всех современников. Тема открытия — {X}.'),
        ('{A} purchased дом in {S}.','{A} покупает дом в {S:pre}.'),
        ('{A} purchased well-crafted equipment.','{A} покупает добротное снаряжение.'),
        ('{A} did poorly gambling in {S} at {B} and went into debt.',
         '{A} проигрывается в заведении «{B}» в {S:pre} и влезает в долги.'),
        ('{A} был нанят бороться в {D} in {S}.',
         '{A} по найму участвует в сражении «{D}» в {S:pre}.'),
        ('{A} held a competition involving {W} in {S} as part of {E}.',
         '{A} устраивает в {S:pre} состязание «{W}» на празднике «{E}».'),
        ('{A} held a gladiatory competition in {S} as part of {E}.',
         '{A} устраивает гладиаторские бои в {S:pre} на празднике «{E}».'),
    ]:event(t,source,target)
    for suffix,out in [(' after praying to {G}',' после молитвы божеству по имени {G}'),
                       (' after dreaming of {G}',' после сна о {G:pre}'),('','')]:
        event(t,'{X} was authored by {A} in {B} in order to glorify {Z}'+suffix+'.',
              '{A}'+out+' пишет в {B:pre} сочинение «{X}», чтобы прославить {Z:acc}.')
    t.tprep[:]=t.tprep[first:]+t.tprep[:first]
