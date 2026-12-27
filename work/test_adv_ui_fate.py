"""Read the three paths and difficulty note as the player sees them."""
from common import *
from evidence import Evidence

PATHS=(
    'Вас ведёт по жизни божественный родитель или покровитель.',
    'Проще узнать новости и найти спутников. Компас укажет путь.',
    'Вам доступно всё. Куда идти и чем заняться, решаете сами. Подсказок о цели не будет.')
LOCKED='Избраннику нужен мир, в котором уже развиты религии. Здесь нет храмов. Выберите мир постарше.'
EFFECT='Сложность влияет лишь на навыки и вещи в начале игры.'


def check(trial):
    t=Evidence(trial)
    plan=t.raw('plan')
    marker=re.search(r'^savecheck (region\d+) (\d+)$',plan,re.M)
    t.expect(marker and f'verified {marker[1]} year {marker[2]} sites ' in t.raw('status'),'wrong world')
    available=marker and marker[1]=='region20832'
    tags=[('fate','baseDestiny',0 if available else 1,1,True)]
    if 'fields chosenFate' in plan:
        tags.append(('favor','chosenFate',0 if available else 1,1,True))
    if 'fields hardMode' in plan:
        tags.extend([('heroMode','hardMode',1,2,True),
                     ('ordinaryMode','easyMode',2,0,False),
                     ('resetMode','normalMode',0 if available else 1,1,True)])
    for tag,fields,path,level,tutorial in tags:
        w,h,page=t.snap(tag)
        if 'fields '+fields in plan:
            state=dict(t.table(fields))
            for key,expected in [('mode',0),('chosen_allowed',str(available).lower()),('hero_allowed','true'),
                                 ('chosen_destiny',path),('chosen_difficulty',level),('want_tutorial',str(tutorial).lower())]:
                t.expect(state[key]==str(expected),tag,key,state[key],expected)
                t.stats['state']+=1
        title=next((i for i,l in enumerate(page) if 'Герой' in l),-1)
        t.expect(title>0 and page[title].split()==['Избранник','Герой','Странник'],tag,'paths')
        texts=list(PATHS)
        if not available:texts[0]=LOCKED
        for n,expected in enumerate(texts):
            x=w//2-9+(n-1)*(w//4)
            lines=[l[x:x+15].strip() for l in page[title+3:title+12]]
            label=' '.join(s for s in lines if s)
            t.expect(label==expected,tag,n,label,expected)
            t.stats['paths']+=1
        row=next((i for i,l in enumerate(page) if 'Сложность' in l),-1)
        effect=' '.join(l[w//2+16:w//2+31].strip() for l in page[row:row+4])
        t.expect(row>0 and effect==EFFECT,tag,'difficulty message',effect)
        content='\n'.join(page)
        for label in ('Выберите судьбу своего героя','Пройти обучение','Легко','Обычно','Сложно',
                      '(На героев, вернувшихся в отряд, это не повлияет.)','Перейти к созданию персонажа'):
            t.expect(re.search(r'(?<!\S)'+re.escape(label)+r'(?!\S)',content),tag,'missing',label)
        t.expect(not re.search('[a-zA-Z]',content),tag,'English')
    return t.result('adv-fate')


if __name__=='__main__':
    assert len(sys.argv)>1 and all([check(trial) for trial in sys.argv[1:]])
