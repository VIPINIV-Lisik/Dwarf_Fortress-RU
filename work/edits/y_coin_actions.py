"""Verbs in coin artwork are assembled from separate, sometimes bilingual parts."""
# The number belongs to "is" or "are", not to the dictionary's verb fragment.
# Keep these forms scoped to descriptions. Keys with an object end in a space.
OBJECTS={
    'admiring': ('восхищается','восхищаются',5),
    'devouring': ('пожирает','пожирают',4),
    'torturing': ('пытает','пытают',4),
    'hiding': ('прячет','прячут',4),
    'raising': ('поднимает','поднимают',4),
    'striking down': ('сражает','сражают',4),
    'embracing': ('обнимает','обнимают',4),
    'engraving': ('гравирует','гравируют',4),
    'cooking': ('готовит','готовят',4),
    'contemplating': ('созерцает','созерцают',4),
    'praying to': ('молится','молятся',3),
    'massacring': ('истребляет','истребляют',4),
    'shooting': ('стреляет в','стреляют в',4),
    'burning': ('сжигает','сжигают',4),
    'speaking with': ('разговаривает с','разговаривают с',5),
    'refusing': ('отвергает','отвергают',4),
    'greeting': ('приветствует','приветствуют',4),
    'fighting with': ('сражается с','сражаются с',5),
    'hanging from': ('висит на','висят на',6),
    'making a submissive gesture before': ('жестом выражает покорность перед','жестом выражают покорность перед',5),
}
ALONE={
    'making a submissive gesture': ('жестом выражает покорность','жестом выражают покорность'),
    'being tortured': ('подвергается пыткам','подвергаются пыткам'),
    'screaming': ('кричит','кричат'),
    'falling': ('падает','падают'),
    'cringing': ('съёживается','съёживаются'),
    'weeping': ('плачет','плачут'),
    'praying': ('молится','молятся'),
    'suffering': ('страдает','страдают'),
    'laboring': ('трудится','трудятся'),
    'striking a triumphant pose': ('принимает победную позу','принимают победную позу'),
    'striking a menacing pose': ('принимает угрожающую позу','принимают угрожающую позу'),
    'withering away': ('угасает','угасают'),
    'melting': ('плавится','плавятся'),
    'making a plaintive gesture': ('делает жалобный жест','делают жалобные жесты'),
    'laughing': ('смеётся','смеются'),
    'burning': ('горит','горят'),
    'engraving': ('занимается гравировкой','занимаются гравировкой'),
    'cooking': ('готовит еду','готовят еду'),
    'contemplating': ('размышляет','размышляют'),
    'traveling': ('путешествует','путешествуют'),
}


def vocabulary(value):
    out={}
    for group,source in (('coin_action',OBJECTS),('coin_pose',ALONE)):
        entries={}
        for verb,forms in source.items():
            text='|'.join(map(str,forms))
            if verb=='making a submissive gesture before':
                label=value('making a submissive gesture')+value(' before ')
            else:
                label=value(verb+(' ' if group=='coin_action' else ''))
            assert label,verb
            for key in (verb,label.strip()):
                assert entries.setdefault(key,text)==text,(verb,label)
        out[group]=entries
    return out


def apply(t):
    # The subject is the work shown on the coin, not a facility.
    t.term('was commissioned by', 'создали по заказу', 'existing')
    t.term('is the symbol of', '— символ', 'existing')
    for group,entries in vocabulary(lambda word:t.value(word,'exe_dict')).items():
        for key,text in sorted(entries.items()):
            t.domain(group,key,text)
        t.meta[group]=len(entries)
