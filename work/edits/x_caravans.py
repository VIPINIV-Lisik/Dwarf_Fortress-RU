"""Fortress caravan notifications, negotiations and the trade depot."""


def apply(t):
    # Several responses span two game strings. The UI also looks up
    # their unpadded forms when the first or last portion wraps.
    def line(key, text):
        assert key in t.data['exe_dict'], key
        assert text and text == text.strip()
        lead = len(key)-len(key.lstrip())
        tail = len(key)-len(key.rstrip())
        t.term(key, ' '*lead+text+' '*tail, 'existing')
        if key.strip() != key and key.strip() in t.data['dictionary']:
            t.term(key.strip(), text, 'existing')

    for key, text in {
        'A trade depot is requiered for the delivery of the tribute.': 'Для приёма дани нужен торговый пост.',
        'Come see me at the trade depot sometime.': 'Загляните ко мне как-нибудь на торговый пост.',
        'Hotkey: Building, Trade Depot': 'Строительство — торговый пост',
        'Tribute is being unloaded.  (A report is available.)': 'Идёт разгрузка дани. (Есть отчёт.)',
        'Merchants unloading': 'Торговцы разгружают товар',
        'Merchants need depot': 'Торговцам нужен торговый пост',
        'Merchants leaving now': 'Торговцы уходят',
        'Merchants leaving soon': 'Торговцы скоро уйдут',
        'There are no merchants present with which to trade.': 'Сейчас на посту нет торговцев.',
        'The following fortress goods': 'Во встречное предложение вошли',
        'were added for the counteroffer:': 'следующие товары крепости:',
        'Trader Loss: ': 'Убыток торговца —',
        'Trader Profit: ': 'Прибыль торговца —',
        'Allowed Weight: ': 'Допустимый вес —',
        'Excess Weight: ': 'Перегруз —',
        'Seize': 'Изъять',
        'Take what you wish.  I can\'t stop you.': 'Берите что хотите.  Мне вас не остановить.',
        'You honor ': 'Вы почтили',
        ' with the presentation of ': 'своим даром —',
        'Villains!  The seizure of ': 'Негодяи!  Вы отняли у нас',
        ' will not go unanswered.': 'и за это ответите.',
        ' is a great treasure.  We respect that this is no mere trade.':
            '— настоящее сокровище.  Мы понимаем, что это не просто сделка.',
        'I will see that our leader gets this offering.': 'Я прослежу, чтобы ваш дар дошёл до нашего правителя.',
        'You wish to make an offering?  We love gifts.': 'Хотите преподнести нам дар?  Мы любим подарки.',
        'You wish to make an offering to our leader?  ': 'Хотите поднести дар нашему правителю?',
        'My stones, are you giving me those?  Do you ': 'О камни!  Вы и вправду отдаёте мне всё это?  Вы',
        'wish to trade or to make an offering to our leader?':
            'хотите поторговать или поднести дар нашему правителю?',
        'For me?  At no price?  I can accept your offer, or perhaps you wish to trade.':
            'Мне?  Даром?  Я могу принять ваш дар.  Или вы всё-таки хотите поторговать?',
        'Your efforts are legend there.  Let us trade!': 'О ваших трудах там слагают легенды.  Поторгуем!',
        'Greetings from our mountain halls to yours.  Let us strengthen our bonds in trade.':
            'Примите привет от жителей наших горных чертогов!  Пусть торговля укрепит нашу дружбу.',
        'Greetings.  We are enchanted by ': 'Приветствуем вас.  Мы восхищаемся теми вашими изделиями,',
        'your more ethical works.  We\'ve come to trade.':
            'что созданы без жестокости.  Мы пришли торговать.',
        '[Laughs uproariously]  You had me ': '[Хохочет во весь голос]  Ну и',
        'going there.  Obviously, your copious wit is matched only by your industry!':
            'разыграли вы меня!  С вашим остроумием сравнится разве что ваше трудолюбие!',
        'Please understand the journey must be profitable.  Perhaps you\'d consider tossing in a little extra?':
            'Поймите, дорога должна окупиться.  Может, добавите ещё что-нибудь?',
        'I must make a profit.  There is simply not enough value here.':
            'Мне тоже нужно заработать.  Вы предлагаете слишком мало.',
        'All I see here is not enough.': 'Этого маловато.',
        'You\'ll need more goods to make this arrangement.  ': 'Для такой сделки предложите побольше товара.',
        'Even with your combined trade goods, such as they are, I can\'t ':
            'Боюсь, даже если вы отдадите всё, что выставили на торг,',
        'fathom you ending up with the items you desire.': 'этого не хватит на то, что вы просите.',
        'Do not tempt me!  My beasts of burden cannot possibly haul such a load.':
            'Не искушайте меня!  Моим вьючным животным такой груз не под силу.',
        'These goods are too heavy and cheap for me to consider.':
            'Эти товары слишком тяжёлые, а стоят слишком мало.  Мне их невыгодно везти.',
        'I am a merchant, yes.  You see, I wish to trade.  Which of my goods do you desire?':
            'Да, я торговец.  И, представьте себе, хочу торговать.  Что из моих товаров вам приглянулось?',
        'Yes, and trade we will!  Simply tell me ': 'Конечно, поторгуем!  Скажите только,',
        'what interests you and what you\'re prepared to offer in exchange.':
            'что вас интересует и что вы готовы предложить взамен.',
        'These _are_ fine items, aren\'t they?  Now, ': 'Хороши вещицы, правда?  Ну и',
        'what do offer for them?': 'что вы за них предложите?',
        'Ah, but my goods are not free!  What do you offer in trade?':
            'Я свой товар даром не отдаю!  Что предложите взамен?',
        'ecstatic with the trading': 'в восторге от сделки',
        'pleased with the trading': 'доволен сделкой',
        'very happy about the trading': 'очень доволен сделкой',
        'to be rapidly losing patience': 'уже теряет терпение',
        'not going to take much more of this': 'вот-вот потеряет терпение',
    }.items():
        line(key, text)
