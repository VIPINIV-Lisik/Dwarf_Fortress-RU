"""Share selected scholarly headings with the book-title lexicon."""
from edits.s_topics import TOPICS
from omegat_project import pairs


# Restrict the lookup to the headings used for scholarship. For example,
# a medical "cast" and the verb "cast" do not refer to the same thing.
HEADINGS = (
    'Social Welfare', 'the Poor', 'Place Holders', 'Exhaustion', 'Incommensurable Ratios',
    'Sides and Hypotenuse', 'Uniqueness', 'the Ratio', 'Reasoning', 'Harm', 'the Cause',
    'Effect from Cause', 'Effects', 'the Rule', 'Transactions', 'Interpersonal Conduct',
    'Techniques', 'Waxing and Waning', 'the Light of Day', 'the Shape of the World',
    "the World's Shape", 'Star Catalogues', 'the Color of Stars', 'Anatomies',
    'the Movement of Animals', 'the Incommensurable', 'the Quadratic Formula',
    'Completing the Square', 'Ratios', 'Bias', 'Interviews', 'Systemic Bias', 'Outcomes',
    'Trade Maps', 'Maps and the World', 'the Origin of Rainfall', 'Fouled Water',
    'the Course of Disease', 'Sudden Attacks', 'Paroxysm', 'Different Fractures',
    'Treating Injuries', 'the Cast', 'the Scratch Test', 'the Beaker', 'Beakers', 'the Vial',
    'Vials', 'Allocation', 'Making Maps', 'the Staff', 'Map Grids', 'the Distance Scale',
    'the Burning Glass', 'Refraction', 'the Law of Refraction', 'the Burning Mirror',
    'Lamination', 'Flotation', 'the Sky and Refraction', 'Water Displacement',
    'Surgery Models', 'Ligature', 'Draining', 'Forceps', 'Cataract Surgery', 'Circulation',
    'the School of Medicine', 'Asylum', 'the Hospital', 'Mental Illness',
    'the Cause of Twilight', 'exhaustion', 'incommensurable ratios', 'map grids', 'paroxysm',
    'draining', 'the color of stars', 'star catalogues', 'hospitals', 'the crankshaft',
    'lamination', 'refraction',
)


def apply(t):
    topics = {key.lower(): ru for section, key, ru in pairs() if section == 'topic'}

    def caption(key, ru):
        if not t.value(key) or not t.value(key, 'exe_dict'):
            raise ValueError(f'No caption for {key!r}')
        t.term(key, ru, 'existing')

    for key in HEADINGS:
        name = key.removeprefix('the ')
        label = topics[name.lower()]
        if name[0].islower():
            label = label[0].lower() + label[1:]
        caption(key, label)

    machines = TOPICS['engineering:machine', 'инженерия:машины']
    for name in ('tumbler lock', 'water-powered sawmill', 'water-powered piston bellows',
                 'water-powered trip hammer'):
        caption('the ' + name, machines[name])
    caption('hospital laboratories', TOPICS['medicine:method', 'медицина:методика']['hospital lab'])
    caption('asylums', 'лечебницы для душевнобольных')
