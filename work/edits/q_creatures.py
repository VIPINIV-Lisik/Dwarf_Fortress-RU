from common import enc


def apply(t):
    # Nouns used for randomly generated beings, including the heads of
    # multi-word descriptions. Preserve existing exact compound entries.
    new=[]
    table=t.tables['phrases']
    used={r[1] for r in table if r[0]=='C'}
    for line in """
исчадие исчадия исчадию исчадие исчадием исчадии
чудище чудища чудищу чудище чудищем чудище
огрица огрицы огрице огрицу огрицей огрице
урод урода уроду урода уродом уроде
титан титана титану титана титаном титане
создание создания созданию создание созданием создании
гигант гиганта гиганту гиганта гигантом гиганте
вампир вампира вампиру вампира вампиром вампире
исполин исполина исполину исполина исполином исполине
великан великана великану великана великаном великане
громила громилы громиле громилу громилой громиле
зверь зверя зверю зверя зверем звере
дьявол дьявола дьяволу дьявола дьяволом дьяволе
карга карги карге каргу каргой карге
чудовище чудовища чудовищу чудовище чудовищем чудовище
""".strip().splitlines():
        terms=line.split()
        assert len(terms)==6 and enc(line)
        if terms[0] in used:
            continue
        new.append(['C',*terms])
        t.changes.append((t.mark,'C',terms[0],'',' / '.join(terms)))
    pos=max(i for i,r in enumerate(table) if r[0]=='C')+1
    table[pos:pos]=new
    t.meta['legend_nouns']=len(new)
