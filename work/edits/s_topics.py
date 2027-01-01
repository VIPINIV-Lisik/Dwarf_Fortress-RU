"""Short colon-separated scholar labels, distinct from discovery sentences."""


# Use the same names as research.tsv where a long topic and a compact title
# describe the same thing. These labels include the field and the subfield.
TOPICS = {
    ('history:sourcing', 'история:источники'): {
        'basic reliability': 'надёжность источников',
        'role of systemic bias': 'роль системных искажений в источниках',
        'role of state bias and propaganda': 'роль предвзятости властей и пропаганды',
        'personal interviews': 'личные беседы',
        'basic archaeology': 'основы археологии',
    },
    ('philosophy:specialized', 'философия:отрасли'): {
        'politics economic policy': 'экономическая политика',
        'politics social welfare': 'общественное благосостояние',
        'politics diplomacy': 'дипломатия',
        'politics government forms': 'формы правления',
        'language grammar': 'грамматика',
        'language etymology': 'этимология',
        'language dictionary': 'составление словарей',
        'law': 'право',
        'education': 'образование',
    },
    ('philosophy:ethics', 'философия:этика'): {
        'individual value': 'ценность личности',
    },
    ('geography:cartography', 'география:картография'): {
        'distance scale': 'масштабная линейка',
        'economic': 'экономические карты',
        'geological': 'геологические карты',
        'height measurements': 'измерение высоты рельефа',
    },
    ('geography:surveying', 'география:геодезия'): {
        'staff': 'геодезическая рейка',
        'land': 'межевание земель',
        'cartographical': 'съёмка местности для составления карт',
        'engineering': 'инженерные изыскания',
        'military': 'триангуляция для военных нужд',
    },
    ('geography:theory', 'география:теория'): {
        'origin of rainfall from evap condense': 'образование дождя при испарении и конденсации воды',
    },
    ('mathematics:notation', 'математика:нотация'): {
        'large numbers': 'большие числа',
        'zero': 'ноль',
        'negative numbers': 'отрицательные числа',
        'early symbols for operations': 'первые знаки арифметических действий',
        'positional': 'позиционная запись чисел',
    },
    ('mathematics:geometry', 'математика:геометрия'): {
        'inscribed triangle on diameter is right': 'вписанный угол, опирающийся на диаметр, прямой',
        'area of triangle from side lengths': 'площадь треугольника по длинам сторон',
        'volume of sphere': 'объём шара',
        'existence of incommensurable ratios': 'существование несоизмеримых величин',
        'pi to 4 digits': 'число пи с точностью до 4 значащих цифр',
        'pi to 6 digits': 'число пи с точностью до 6 значащих цифр',
    },
    ('mathematics:algebra', 'математика:алгебра'): {
        'quadratic by completing square': 'решение уравнений выделением полного квадрата',
        'quadratic formula': 'формула корней квадратного уравнения',
        'solving higher order polynomials': 'решение уравнений высших степеней',
    },
    ('mathematics:numbers', 'математика:теория чисел'): {
        'root 2 irrational': 'иррациональность корня из 2',
        'root 2 to 5 digits': 'корень из 2 с точностью до 5 значащих цифр',
        'unique prime factorization': 'единственность разложения на простые множители',
    },
    ('mathematics:method', 'математика:методика'): {
        'exhaustion': 'метод исчерпывания',
    },
    ('naturalist:theory', 'естествознание:теория'): {
        'climatic adaptation': 'приспособление к климату',
        'food chain': 'пищевая цепочка',
        'struggle for existence': 'борьба за существование',
    },
    ('medicine:method', 'медицина:методика'): {
        'autopsy': 'вскрытие',
        'physical examination': 'осмотр пациента',
        'hospital lab': 'лаборатории при больницах',
        'asylum for mentally ill': 'лечебница для душевнобольных',
    },
    ('engineering:machine', 'инженерия:машины'): {
        'crank': 'кривошип',
        'crankshaft': 'коленчатый вал',
        'chariot odometer': 'счётчик пути для колесницы',
        'bellows': 'кузнечные мехи',
        'double-acting piston bellows': 'поршневые мехи двойного действия',
        'water-powered piston bellows': 'поршневые мехи с водяным приводом',
        'water-powered trip hammer': 'падающий молот с водяным приводом',
        'water-powered sawmill': 'водяная лесопилка',
        'screw': 'винт',
        'pulley': 'блок',
        'warded lock': 'замок с неподвижными преградами',
        'tumbler lock': 'штифтовой замок',
        'theory of pulley': 'принцип действия блока',
        'theory of gears': 'принцип действия зубчатой передачи',
        'theory of screw': 'принцип действия винта',
        'theory of lever': 'принцип действия рычага',
        'theory of wedge': 'принцип действия клина',
        'theory of wheel-and-axle': 'принцип действия ворота',
    },
    ('engineering:construction', 'инженерия:строительство'): {
        'wood lamination': 'склеивание слоёв древесины',
    },
    ('engineering:design', 'инженерия:проектирование'): {
        'models and templates': 'модели и шаблоны',
    },
    ('engineering:fluid', 'инженерия:жидкости'): {
        'force pump': 'нагнетательный насос',
        'archimedes principle': 'закон Архимеда',
    },
    ('engineering:astronomy', 'инженерия:астрономия'): {
        'dioptra': 'диоптра',
        'mural instrument': 'настенный астрономический инструмент',
        'orrery': 'механическая модель планетной системы',
    },
    ('engineering:optics', 'инженерия:оптика'): {
        'theory of rainbows': 'оптическое объяснение радуги',
        'camera obscura': 'камера-обскура',
        'glass lens': 'стеклянная линза',
        'crystal lens': 'хрустальная линза',
    },
}


def apply(t):
    for (english, russian), titles in TOPICS.items():
        for key, title in titles.items():
            source = english + ':' + key
            assert t.value(source) and t.value(source, 'exe_dict'), source
            t.term(source, russian + ':' + title, 'both')
