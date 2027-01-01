from common import report_terms, to_tsv


def apply(t):
    # Whole report templates take precedence over individual verbs, to keep
    # subjects, voice and second-person narration together.
    report={}
    def emit(source,dest):
        if source in report:
            assert report[source]==dest,(source,dest)
        report[source]=dest
        if '{' in source:
            t.pattern(source,dest)
        else:
            t.term(source,dest,'ui')
    def pair(src,dst):
        if src.startswith('{X} '):
            emit('The '+src,dst)
        emit(src,dst)
    for src, dst in report_terms('announcements.tsv').items():
        pair(src, dst)
    for place,meaning in [
        ('in a pool of lava','в лужу лавы'),('in a pool of magma','в лужу магмы'),('in dragonfire','под струю драконьего пламени'),
        ('in a burst of steam','под струю пара'),('in a lava mist','в облако раскалённых капель лавы'),
        ('in a cloud of {A}','в облако вещества «{A}»'),('in the fire','в огонь'),('in the flames','в пламя'),
        ('in a pool of water','в лужу воды')]:
        pair('{X} is caught '+place+'!','{X} попадает '+meaning+'!')
        pair('{X} was caught '+place+'!','{X} попадает '+meaning+'!')
        emit('You are caught '+place+'!','Вы попадаете '+meaning+'!')
    for place,meaning in [('the ocean wave','в океанскую волну'),('the flames','в пламя'),('the sea foam','в морскую пену'),
            ('the lava mist','в облако раскалённых капель лавы'),('the dragonfire','в драконье пламя'),('the fire','в огонь')]:
        pair('{X} falls into '+place+'!','{X} падает '+meaning+'!')
        emit('You fall into '+place+'!','Вы падаете '+meaning+'!')
    # Sentences assembled by the simulation. Keep the report record and
    # identifiers intact, and translate the whole utterance in both views.
    for src, dst in report_terms('citizen-reports.tsv').items():
        pair(src, dst)
    t.extra['df-ru/adaptation/reports.tsv']=to_tsv(report.items())

