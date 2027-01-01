import collections
import re

from common import REP, W, dec, enc, read, savejson, to_tsv, write
from test_grammar import lua_init


def check():
    L,m,g,t=lua_init()
    # The book list, article and linked prose can supply different quote styles.
    for source,expected in [
        ('В погоне за темой "the Pits"', 'В погоне за темой "Ямы"'),
        ('В погоне за темой «the Pits»', 'В погоне за темой «Ямы»'),
        ('«В погоне за темой "the Ямы"»', '«В погоне за темой "Ямы"»'),
        ('«В погоне за темой «the Pits»»', '«В погоне за темой "Ямы"»'),
        ('My Friend Monks','Мои друзья — монахи'),
        ('My Друг Подушка','Моя подруга — подушка'),
        ('The Insanity and Throat','Безумие и глотка'),
        ('The Ochre Mischief and Gear','Охряная шалость и шестерня'),
        ('Гранит Ямочки and Разбойник','Гранитные ямочки и разбойник'),
        ('We See Muds','Перед нами — грязи'),
        ('We See Погода','Перед нами — погода'),
        ('The Birth of Gang','Рождение шайки'),
        ('Рождение of Мухи','Рождение мух'),
        ('Солнце Sets on Безнравственность','Закат над безнравственностью'),
        ('Mysteries of the Mountainhome','Тайны горной обители'),
        ('Неизвестность Ever Onward','Неизвестность — всегда вперёд'),
        ('The Interpretation of Pagestockade','Толкование Пажеострога'),
        ('Secret Composition','Тайная композиция'),
        ('Секрет Composition','Тайная композиция'),
        ('Awe-inspiring Grove','Величественная роща'),
        ('Awe-inspiring Bulbs','Величественные луковицы'),
        ('Abyssal Vale и Art','Бездонная юдоль и искусство'),
        ('Mean Art','Подлое искусство'),
        ('Inferior Fairness','Низшая справедливость'),
        ('Foolish Pulps и Fairness','Глупые мякоти и справедливость'),
        ('Книга. Oil of Vitriol','Книга о купоросном масле'),
        ('Oil of Vitriol может помочь','Купоросное масло может помочь'),
        ('И We пели: «Fairness!»','И мы пели: «Справедливость!»'),
        ('Закат над Steam','Закат над паром'),
        ('Закат над паром','Закат над паром'),
        ('Закат над Паром','Закат над паромом'),
        ('Блоки и Масло','Бруски и масло'),
        ('Молоточек и Альянс','Молот и союз'),
        ('Добрые Доспехи и Давитель','Добротные доспехи и сокрушитель'),
        ('И она пела: "Чашка!"','И она пела: «Чаша!»'),
        ('И она пела: «Чашка!»','И она пела: «Чаша!»'),
        ("And It Sang 'Introspection!'","И оно пело: «Самоанализ!»"),
        ('Politeness: The Future Knows In The Beginning','Вежливость. Будущее знает вначале'),
        ('My Custom Zyxquux','My Custom Zyxquux'),
        ('Civilization и мироздание','Цивилизация и мироздание'),
        ('Введение. the Journey','Введение. Путешествие'),
        ('The Moves: до и после','Ходы: до и после'),
        ('The Moves после конца','Ходы после конца'),
    ]:
        actual=dec(g[b'booktitle'](enc(source)))
        assert actual==expected,(source,actual,expected)
    data=[]
    unknown=collections.Counter()
    titles=set()
    # Generated titles in pre-Russian saves can include world-specific names.
    # Load one set of verified name records at a time, exactly as in Legends.
    from test_subjects import populate,WORLDS
    localized={}
    repeated=[]
    for n in WORLDS:
        g[b'clear_subjects']()
        for src in sorted(populate(L,g,n)):
            if not re.search('[a-zA-Z]',src):
                continue
            v=dec(g[b'booktitle'](enc(src)))
            w=dec(g[b'booktitle'](enc(v)))
            if w!=v:
                repeated.append((src,v,w))
            if src in localized and localized[src]!=v:
                raise AssertionError((src,n,localized[src],v))
            localized[src]=v
    g[b'clear_subjects']()
    for path in sorted([*(W/'screens').glob('*/titles.txt'),*(W/'screens').glob('*/bFort.txt')]):
        for line in read(path).splitlines():
            if '\t' not in line:
                continue
            i,title=line.split('\t',1)
            if not title.strip() or title in titles:
                continue
            titles.add(title)
            v=localized.get(title) or dec(g[b'booktitle'](enc(title)))
            data.append([i,title,v])
            unknown.update(re.findall('[A-Za-z]+',v))
    errors=[r for r in data if re.search('[a-zA-Z]',r[-1])]
    repeated.extend((src,v,w) for _,src,v in data if src not in localized and (w:=dec(g[b'booktitle'](enc(v))))!=v)
    write(REP/'titles.tsv',to_tsv(data))
    write(REP/'titles-miss.tsv',to_tsv(errors))
    write(REP/'titles-repeat.tsv',to_tsv(repeated))
    savejson(REP/'title-counts.json',dict(samples=len(data),miss=len(errors),words=dict(unknown)))
    print('Titles',len(data),'misses',len(errors),'unknown tokens',len(unknown),'unstable',len(repeated))
    print(' '.join(k+'('+str(v)+')' for k,v in unknown.most_common(45)))
    assert data and not errors,errors[:5]
    assert not repeated,repeated[:5]
if __name__=='__main__':
    check()

