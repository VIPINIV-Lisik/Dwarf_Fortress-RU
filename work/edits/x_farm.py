"""Planting and fertilization controls in farm plot sheets."""
from common import to_tsv


def apply(t):
    t.exe_rows("""
1731 Удобрение назначено
Без удобрения
1734 Не засевать
1756 почва плодороднее)
(В пещерах
1761 Количество:
5311 Выберите культуру для каждого сезона. Для посева нужны семена или грибница. Грядку можно удобрить поташом. Чем глубже под землёй, тем плодороднее почва.
""")

    # The English lookup used by old task fragments is initialized earlier
    # than the job and plot edits. Keep the same four controls there too.
    names='df-ru/adaptation/names-en.tsv'
    table=[r.split('\t') for r in t.extra[names].splitlines()]
    targets={'Fertilize field','Set to fertilize','Not set to fertilize','Leave fallow'}
    ui={a.lower():b.lower() for a,b in t.tables['exe_dict'] if a in targets}
    assert len(ui)==len(targets)
    for row in table:
        if row[0] in ui:
            t.change(row,1,ui.pop(row[0]),'names-en',row[0])
    assert not ui
    t.extra[names]=to_tsv(table)
