"""Both public creature lookups must survive loading all the game scripts."""
from common import enc, dec
from test_grammar import lua_init


def check():
    _, _, grammar, _ = lua_init()
    form = grammar[b'creature_form']
    role = grammar[b'legend_creature_forms']
    for english, subject, target in [
        ('necromancer', 'некромант', 'некроманта'),
        ('crypt stalker', 'охотник из склепа', 'охотника из склепа'),
        ('undead', 'нежить', 'нежить'),
    ]:
        assert role(enc(english)) == (enc(subject), enc(target)), english
    assert role(b'unknown creature type') is None
    for word, index, expected in [
        ('человек', 3, 'человеку'),
        ('человек', 5, 'человеком'),
        ('трёхглазое исчадие', 1, 'трёхглазое исчадие'),
        ('трёхглазое исчадие', 2, 'трёхглазого исчадия'),
        ('забытый зверь', 1, 'забытый зверь'),
    ]:
        actual = form(enc(word), index)
        assert actual == enc(expected), (word, index, expected, dec(actual) if isinstance(actual, bytes) else actual)
    print('Creature names and Russian cases OK')


if __name__ == '__main__':
    check()
