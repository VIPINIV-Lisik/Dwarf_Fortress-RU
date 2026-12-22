from common import *
from edits.f_legends import event

def apply(t):
    first=len(t.tprep)
    for act,result in [
        ('did well','получает прибыль'),('did poorly','терпит убытки'),
        ('broke even','остаётся при своих'),('made a fortune','наживает состояние'),
        ('lost a fortune','теряет целое состояние')]:
        event(t,'{A} '+act+' trading {W} from {S} to {D}.',
              '{A} '+result+', торгуя на пути из {S:gen} в {D:acc}. Товар — {W}.')
    t.tprep[:]=t.tprep[first:]+t.tprep[:first]
