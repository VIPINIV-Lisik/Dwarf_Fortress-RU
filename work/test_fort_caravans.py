"""Verify complete, assembled merchant lines, including spaces and proper names."""
from common import BUILD, enc, dec, rows


def check():
    table = dict(rows('exe_dict', BUILD))
    ui = dict(rows('dictionary', BUILD))

    def message(keys, expected):
        value = ''.join(table[key] if key in table else key for key in keys)
        assert value == expected, (value, expected)
        assert dec(enc(value)) == value
        for key in keys:
            if key in table and key.strip() in ui and len(key.strip()) > 10:
                assert table[key].strip() == ui[key.strip()], key

    message(('You honor ', 'Каменный союз', ' with the presentation of ', 'Золотой рассвет'),
            'Вы почтили Каменный союз своим даром — Золотой рассвет')
    message(('Villains!  The seizure of ', 'рубин', ' will not go unanswered.'),
            'Негодяи!  Вы отняли у нас рубин и за это ответите.')
    message(('Your fortress of ', 'Итебастис', ' is a great treasure.  We respect that this is no mere trade.'),
            'Ваша крепость Итебастис — настоящее сокровище.  Мы понимаем, что это не просто сделка.')
    for land in ('the Mountainhomes', 'the outer lands'):
        greeting = 'Горных обителей' if land == 'the Mountainhomes' else 'внешних земель'
        message(('Greetings from '+land+'.  ', 'Your efforts are legend there.  Let us trade!'),
                'Привет вам из '+greeting+'.  О ваших трудах там слагают легенды.  Поторгуем!')
    message(('Greetings.  We are enchanted by ', "your more ethical works.  We've come to trade."),
            'Приветствуем вас.  Мы восхищаемся теми вашими изделиями, что созданы без жестокости.  Мы пришли торговать.')
    message(('[Laughs uproariously]  You had me ',
             'going there.  Obviously, your copious wit is matched only by your industry!'),
            '[Хохочет во весь голос]  Ну и разыграли вы меня!  С вашим остроумием сравнится разве что ваше трудолюбие!')
    message(("Even with your combined trade goods, such as they are, I can't ",
             'fathom you ending up with the items you desire.'),
            'Боюсь, даже если вы отдадите всё, что выставили на торг, этого не хватит на то, что вы просите.')
    message(('Yes, and trade we will!  Simply tell me ',
             "what interests you and what you're prepared to offer in exchange."),
            'Конечно, поторгуем!  Скажите только, что вас интересует и что вы готовы предложить взамен.')
    message(("These _are_ fine items, aren't they?  Now, ", 'what do offer for them?'),
            'Хороши вещицы, правда?  Ну и что вы за них предложите?')
    message(('My stones, are you giving me those?  Do you ',
             'wish to trade or to make an offering to our leader?'),
            'О камни!  Вы и вправду отдаёте мне всё это?  Вы хотите поторговать или поднести дар нашему правителю?')
    assert table['I will see that our leader gets this offering.'] == (
        'Я прослежу, чтобы ваш дар дошёл до нашего правителя.')
    for key in ('A trade depot is requiered for the delivery of the tribute.',
                'Come see me at the trade depot sometime.', 'Hotkey: Building, Trade Depot',
                'The merchants need a trade depot to unload their goods.', 'Merchants need depot'):
        assert 'торговый пост' in table[key] and 'рынок' not in table[key]
    assert table['The following fortress goods']+' '+table['were added for the counteroffer:'] == (
        'Во встречное предложение вошли следующие товары крепости:')
    for key in ('Trader Profit: ', 'Trader Loss: ', 'Excess Weight: ', 'Allowed Weight: '):
        assert table[key].endswith(' — ') and len(table[key]) <= 20
    print('Caravan messages, gifts, seizure, offers, depot terminology and weight labels OK')


if __name__ == '__main__':
    check()
