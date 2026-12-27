"""Main-menu credits. Keep the credited names and pseudonyms in their native spelling."""
def apply(t):
    target='data/credits.txt'
    edits={
        'Tarn and Zach Adams':'Tarn Adams и Zach Adams',
        'Nathan Miller aka Rainseeker':'Nathan Miller (Rainseeker)',
        '*Первые испытания игры':'*Раннее тестирование игры',
        '*Ведущий программист звука':'*Ведущий программист аудиосистемы',
        '*Обновление OpenGL и другие доработки':'*OpenGL для нового тысячелетия и другие доработки',
    }
    text=t.text(target)
    rows=text.split('\n')
    assert all(rows.count(source)==1 for source in edits),target
    t.updatefile(target,'\n'.join(edits.get(s,s) for s in rows))
    t.term('Lead Audio Programmer','Ведущий программист аудиосистемы','existing')
