"""Case labels and phrases assembled by the justice and intelligence panels."""


def apply(t):
    def edit(key, label):
        assert t.value(key, 'exe_dict') is not None, key
        # The game concatenates text on either side of names, numbers and
        # linked events. Keep the original amount of whitespace at both ends.
        left = key[:len(key)-len(key.lstrip())]
        right = key[len(key.rstrip()):]
        assert label and label == label.strip()
        t.term(key, left+label+right, 'existing')

    for key, label in {
        'Interview Scheduled': 'Допрос назначен',
        'Already interviewed': 'Допрос проведён',
        'Interrogate': 'Допросить',
        'No sentence pending.': 'Нет приговоров, ожидающих исполнения.',
        'Sort units by how involved they are in the crime.': 'Сортировать по степени причастности к делу.',
        'Unknown convict.': 'Личность осуждённого неизвестна.',
        'Unsolved.': 'Дело не раскрыто.',
        'Building destruction': 'Разрушение постройки',
        'Violation of job order': 'Невыполнение задания',
        'Violation of production order': 'Невыполнение указа о производстве',
        'Violation of export prohibition': 'Нарушение запрета на вывоз',
        'Convict list': 'Список осуждённых',
        'Cage/Chain Reqs': 'Клетки и цепи',
        'Guards List': 'Список стражников',
        'Accuses: ': 'Обвиняет —',
        'Implicates: ': 'Указывает на причастность —',
        'Found the body.': 'Обнаружено тело.',
        'Saw that the object was missing.': 'Замечена пропажа предмета.',
        'Saw that the object was disturbed.': 'Замечено, что предмет сдвинули с места.',
        'Interrogate suspects for wrongdoing.': 'Допросить подозреваемых по этому делу.',
        'Convict a suspect for this crime.': 'Признать подозреваемого виновным в этом преступлении.',
        'Affects ability to state values, press arguments, and persuasion tactics in interrogation.':
            'Помогает излагать свои убеждения, отстаивать доводы и убеждать собеседника на допросе.',
        'Affects argument dismissal and intimidation tactics in interrogation.':
            'Помогает отвергать чужие доводы и запугивать собеседника на допросе.',
    }.items():
        edit(key, label)

    # The original game spells "slow" as "alow" in the case list.
    for key in ('Conspiracy to alow labor', 'conspiracy to slow labor', 'a conspiracy to slow labor'):
        edit(key, 'Сговор с целью замедлить работы' if key[0].isupper() else 'сговор с целью замедлить работы')
    for key, label in {
        'job order violation': 'невыполнение задания',
        'production order violation': 'невыполнение указа о производстве',
        'export prohibition violation': 'нарушение запрета на вывоз',
    }.items():
        edit(key, label)
        edit('a '+key, label)
    for key, label in {
        'conspiracy': 'заговор',
        'a corruption conspiracy': 'коррупционный сговор',
        'a embezzlement conspiracy': 'сговор с целью растраты',
        'a bribery conspiracy': 'сговор с целью подкупа',
        'the corruption conspiracy': 'коррупционный сговор',
        'the embezzlement conspiracy': 'сговор с целью растраты',
        'the bribery conspiracy': 'сговор с целью подкупа',
        'a corrupt agreement was formed': 'стороны вступили в коррупционный сговор',
        'a foiled embezzlement conspiracy': 'раскрытый сговор с целью растраты',
        'a foiled bribery conspiracy': 'раскрытый сговор с целью подкупа',
        'a foiled corruption conspiracy': 'раскрытый коррупционный сговор',
        'a framing plot': 'план выдвинуть ложное обвинение',
        'a war starting plot': 'заговор с целью развязать войну',
        'an infiltration plot': 'план внедрения агента',
    }.items():
        edit(key, label)

    # Confessions use the definite article. An indefinite article occurs
    # elsewhere in the game and should retain its own grammatical case.
    edit('Subject confessed to ', 'Получено признание в')
    for key, label in {
        'the crime': 'преступлении',
        'multiple crimes': 'нескольких преступлениях',
        'the robbery': 'ограблении',
        'the theft': 'краже',
        'the conspiracy to slow labor': 'сговоре с целью замедлить работы',
        'the job order violation': 'невыполнении задания',
        'the export prohibition violation': 'нарушении запрета на вывоз',
        'the production order violation': 'невыполнении указа о производстве',
    }.items():
        edit(key, label)

    for key, label in {
        'Subject has used ': 'Допрашиваемый использовал',
        ' as an alias': 'как псевдоним',
        " is in fact an assumed identity.  Subject's true name is ": '— вымышленное имя. Настоящее имя —',
        'Subject revealed that ': 'На допросе выяснилось, что',
        'Subject revealed that in ': 'На допросе выяснилось, что в',
        'Met with subject.  ': 'Беседа состоялась.',
        'Unfortunately, no new pertinent information was revealed.':
            'К сожалению, ничего нового по делу выяснить не удалось.',
        '  Subject ': 'Допрашиваемый',
        'was naturally inclined to speak': 'от природы разговорчив',
        'acquiesced to the argument': 'согласился с доводами',
        'had a trusting nature and agreed': 'по натуре доверчив и потому согласился',
        'a distrustful nature': 'недоверчивость',
        'an acquiescing nature': 'уступчивость',
        'being trusting by nature': 'доверчивость',
        'being inclined to converse': 'разговорчивость',
        'being a natural loner': 'склонность к уединению',
        'being intellectually stubborn': 'неуступчивость в спорах',
        '  Subject naively complied.': 'Допрашиваемый по наивности согласился.',
        '  Subject was cagey and refused to comply.': 'Допрашиваемый был настороже и отказался сотрудничать.',
        '  In retrospect, interrogator may have completely misjudged subject\'s character.':
            'Возможно, следователь совершенно неверно оценил характер допрашиваемого.',
        'was intellectually stubborn and refused to listen': 'упёрся и не стал слушать',
        'had a distrustful nature and refused to listen': 'из недоверия отказался слушать',
        'was a natural loner and refused to listen': 'по натуре одиночка и слушать не пожелал',
        'spurning the truth and refused to listen': 'не ценит правду и не стал слушать',
        'spurning the value of cooperation and refused to listen': 'не видит пользы в сотрудничестве и не стал слушать',
        'spurned harmony and refused to listen': 'не дорожит согласием и не стал слушать',
        'spurned the law and refused to listen': 'не признаёт закон и не стал слушать',
        'valued harmony': 'дорожит согласием',
        'value the law': 'уважает закон',
        'valued honesty': 'ценит честность',
        'believed in the value of cooperation': 'верит в пользу сотрудничества',
        'Attempted to misrepresent': 'Попытался исказить',
        ' facts surrounding case in order to elicit information.': 'обстоятельства дела, чтобы получить сведения.',
        'Built': 'Установил',
        'Attempted to build': 'Попытался установить',
        ' rapport in order to elicit information.': 'доверительные отношения, чтобы получить сведения.',
        'Made': 'Прибегнул к',
        'Attempted to make': 'Попытался прибегнуть к',
        ' flattering remarks in order to elicit information.': 'лести, чтобы получить сведения.',
        ' intimidating remarks in order to elicit information.': 'угрозам, чтобы получить сведения.',
        'Appealed': 'Напомнил',
        'Attempted to appeal': 'Попытался напомнить',
        " to subject's ": 'допрашиваемому о',
        'belief in cooperation': 'пользе сотрудничества',
        'belief in the truth': 'ценности правды',
        'belief in harmony': 'важности согласия',
        'belief in the law': 'долге соблюдать закон',
        ' to shared worship of ': 'об общем божестве по имени',
        ' in order to elicit information.': 'в надежде получить сведения.',
    }.items():
        edit(key, label)
