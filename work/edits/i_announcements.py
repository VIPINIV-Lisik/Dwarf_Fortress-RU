from common import *
def apply(t):
    # Whole report templates take precedence over individual verbs, to keep
    # subjects, voice and second-person narration together.
    report={}
    def emit(source,dest):
        if source in report:assert report[source]==dest,(source,dest)
        report[source]=dest
        if '{' in source:t.pattern(source,dest)
        else:t.term(source,dest,'ui')
    def pair(src,dst):
        if src.startswith('{X} '):
            emit('The '+src,dst)
        emit(src,dst)
    def cases(lines):
        for line in lines.strip().splitlines():
            if not line or line.startswith('#'):continue
            src,dst=line.split('|')
            pair(src,dst)
    cases("""
You failed to write anything.|Вам не удалось ничего написать.
You failed to compose anything.|Вам не удалось ничего сочинить.
You have written {A}.|Вы закончили работу над произведением «{A}».
You have authored {A}.|Вы написали произведение «{A}».
You have composed {A}.|Вы сочинили «{A}».
You finish {A} in time.|Вы успеваете закончить {A}.
You finish {A} and prepare to shoot.|Вы заканчиваете {A} и готовитесь к выстрелу.
You fail to mount the {A} due to the presence of an existing rider.|Вы не можете сесть верхом. На {A:pre} уже сидит другой наездник.
You fail to mount {A} due to the presence of an existing rider.|Вы не можете сесть верхом. На {A:pre} уже сидит другой наездник.
You cannot find a path to your destination.|Вам не удаётся найти путь к цели.
You are unable to break the grip of the {A}!|Вам не удаётся вырваться. Вас держит {A}.
You are unable to break the grip!|Вам не удаётся вырваться из захвата!
You shoot the {A} at the {B}!|Вы стреляете в цель «{B}». Снаряд — {A}.
You shoot a {A} at the {B}!|Вы стреляете в цель «{B}». Снаряд — {A}.
You shoot the {A}!|Вы стреляете. Снаряд — {A}.
You shoot a {A}!|Вы стреляете. Снаряд — {A}.
You have been knocked unconscious!|Вы теряете сознание!
You have fully overcome the paralysis.|Паралич полностью прошёл.
You have partially overcome the paralysis.|Вы понемногу обретаете способность двигаться.
You are partially paralyzed!|Часть вашего тела парализована!
You are completely paralyzed!|Вы не можете пошевелиться!
You are feeling sluggish!|Ваши движения замедляются!
You are numb!|Вы ничего не чувствуете!
You are no longer stunned.|Вы приходите в себя.
You are no longer enraged.|Ярость отступает.
You regain consciousness.|Вы приходите в сознание.
You have regained consciousness.|Вы приходите в сознание.
You collapse and fall to the ground from over-exertion.|Вы падаете на землю без сил.
You pass out from exhaustion.|Вы теряете сознание от истощения.
You give in to pain.|Вы не выдерживаете боли.
You vomit.|Вас рвёт.
You retch.|Вас тошнит.
You retch!|Вас тошнит!
You flounder in the water!|Вы барахтаетесь в воде!
You flounder in the lava!|Вы барахтаетесь в лаве!
You dismount.|Вы спешиваетесь.
You dismount from the {A}.|Вы слезаете с {A:gen}.
You mount the {A}.|Вы садитесь верхом на {A:acc}.
You lose hold of the {A}!|Вы выпускаете из рук {A:acc}!
You lose hold of the {A}.|Вы выпускаете из рук {A:acc}.
You feed on the {A}.|Вы поедаете {A:acc}.
You feed on {A}.|Вы поедаете {A:acc}.
You have transformed into a {A}!|Вы принимаете новый облик — {A}!
You have transformed into an {A}!|Вы принимаете новый облик — {A}!
You have transformed into a {A}.|Вы принимаете новый облик — {A}.
You have transformed into an {A}.|Вы принимаете новый облик — {A}.
You are already {A}.|Вы уже {A}.
You lie on the ground.|Вы лежите на земле.
You breathe fire!|Вы изрыгаете пламя!
You breathe dragonfire!|Вы изрыгаете драконье пламя!
You hurl a ball of fire!|Вы бросаете огненный шар!
You shoot out thick strands of webbing!|Вы выпускаете толстые нити паутины!
You have entered a martial trance!|Вы впадаете в боевой транс!
You have left the martial trance.|Вы выходите из боевого транса.
You have calmed down.|Вы успокаиваетесь.
You are partially free of the web.|Вы частично выпутываетесь из паутины.
You are completely free of the web.|Вы выпутались из паутины.
You have entered a trance!|Вы впадаете в транс!
You break free!|Вы вырываетесь!
{X} has gone stark raving mad!|{X} совершенно теряет рассудок!
{X} has gone berserk!|{X} впадает в буйство!
{X} is stricken by melancholy!|{X} впадает в глубокое уныние!
{X} is unable to break the grip of the {A}!|{X} не может вырваться. Захват удерживает {A}!
{X} is unable to break the grip!|{X} не может вырваться из захвата!
{X} was spotted sneaking around!|{X} пытается пробраться незаметно. Тревога!
{X} has left the martial trance.|{X} выходит из боевого транса.
{X} has calmed down.|{X} успокаивается.
{X} is no longer enraged.|{X} больше не в ярости.
{X} has climbed out of depression.|{X} выходит из депрессии.
{X} has sprung from ambush!|{X} нападает из засады!
{X} is aware of his surroundings again.|{X} снова понимает, что происходит вокруг.
{X} is aware of her surroundings again.|{X} снова понимает, что происходит вокруг.
{X} is aware of its surroundings again.|{X} снова реагирует на происходящее вокруг.
{X} has a new demand.|{X} выдвигает новое требование.
{X} has imposed a ban on certain exports.|{X} запрещает вывоз некоторых товаров.
{X} has stopped responding to the world...|{X} больше не реагирует на окружающий мир...
{X} has forgotten a demand.|{X} забывает о своём требовании.
{X} has mandated the construction of certain goods.|{X} требует изготовить определённые товары.
{X} has altered the prices of goods.|{X} меняет цены на товары.
{X} is partially paralyzed!|{X} почти не может двигаться!
{X} is feeling sluggish!|{X} двигается всё медленнее!
{X} is completely paralyzed!|{X} не может пошевелиться!
{X} has fully overcome the paralysis.|{X} снова свободно двигается.
{X} is numb!|{X} теряет чувствительность!
{X} has partially overcome the paralysis.|{X} понемногу обретает способность двигаться.
{X} vomits.|{X} страдает от рвоты.
{X} vomits!|{X} страдает от рвоты!
{X} retches.|{X} испытывает рвотные позывы.
{X} retches!|{X} испытывает рвотные позывы!
{X} is no longer stunned.|{X} приходит в себя после оглушения.
{X} collapses and falls to the ground from over-exertion.|{X} падает на землю без сил.
{X} passes out from exhaustion.|{X} теряет сознание от истощения.
{X} regains consciousness.|{X} приходит в сознание.
{X} has regained consciousness.|{X} приходит в сознание.
{X} has reverted to a wild state!|{X} снова дичает!
{X} has forgotten its training!|{X} забывает всё, чему его учили!
{X} has forgotten his training!|{X} забывает всё, чему его учили!
{X} has forgotten her training!|{X} забывает всё, чему её учили!
{X} cannot find a path to its destination.|{X} не может найти путь к цели.
{X} cannot find a path to his destination.|{X} не может найти путь к цели.
{X} cannot find a path to her destination.|{X} не может найти путь к цели.
{X} has bestowed the name {A} upon a {B}.|{X} даёт предмету «{B}» имя «{A}».
{X} has bestowed the name {A} upon an {B}.|{X} даёт предмету «{B}» имя «{A}».
{X} has grown attached to a {A}.|{X} дорожит предметом «{A}».
{X} has grown attached to an {A}.|{X} дорожит предметом «{A}».
{X} has grown attached to the {A}.|{X} дорожит предметом «{A}».
{X} is to blame!|Вот кто виноват — {X}!
{X} is following {A}.|{X} следует за {A:ins}.
{X} has been misplaced.  No doubt {A} is to blame!|Предмет «{X}» пропал. В этом наверняка виноват {A}!
{X} is throwing objects around the fortress!|{X} в ярости швыряет вещи по всей крепости!
{X} can be heard howling throughout the fortress!|Вой разносится по всей крепости. Это {X}!
{X} is throwing a tantrum, possessed by {A}!|{X} устраивает истерику. Причина — {A}!
{X} has risen and is haunting the fortress!|{X} восстаёт из могилы и преследует жителей крепости!
{X} reorganizes his possessions.|{X} приводит вещи в порядок.
{X} reorganizes her possessions.|{X} приводит вещи в порядок.
{X} reorganizes its possessions.|{X} приводит вещи в порядок.
{X} has been moved from its proper place!|Кто-то переложил предмет «{X}»!
{X} is missing from its proper place!|Предмета «{X}» нет на месте!
{X} was seen being passed to a thief!|Свидетели видели, как вору передали предмет «{X}»!
{X} was seen being stolen!|Свидетели видели, как украли предмет «{X}»!
{X} has been murdered by {A}!|Убийство! Жертва — {X}, убийца — {A}.
{X} has been drained of blood by {A}!|Жертва — {X}. Всю кровь у неё выпивает {A}!
{X} has engraved a masterpiece!|{X} создаёт шедевр гравировки!
{X} has slipped into depression...|{X} впадает в депрессию...
{X} is throwing a tantrum!|{X} устраивает истерику!
{X} has entered a martial trance!|{X} впадает в боевой транс!
{X} is brawling under the influence!|{X} затевает пьяную драку!
{X} is stumbling around obliviously!|{X} бредёт, спотыкаясь и ничего не замечая!
{X} flounders in the lava!|{X} барахтается в лаве!
{X} flounders in the water!|{X} барахтается в воде!
{X} lies on the ground.|{X} лежит на земле.
{X} dismounts.|{X} спешивается.
{X} dismounts from the {A}.|{X} слезает с {A:gen}.
{X} mounts the {A}.|{X} садится верхом на {A:acc}.
{X} loses hold of the {A}!|{X} выпускает из рук {A:acc}!
{X} loses hold of the {A}.|{X} выпускает из рук {A:acc}.
{X} hurls a ball of fire!|{X} бросает огненный шар!
{X} breathes fire!|{X} изрыгает пламя!
{X} breathes dragonfire!|{X} изрыгает драконье пламя!
{X} shoots out thick strands of webbing!|{X} выпускает толстые нити паутины!
{X} shoots a glob of {A}!|{X} выплёвывает сгусток вещества «{A}»!
{X} breathes a cloud of {A}!|{X} выдыхает облако вещества «{A}»!
{X} batters the {A}!|{X} с силой бьёт по цели «{A}»!
{X} slams into an obstacle!|{X} с размаху врезается в препятствие!
{X} slams into an obstacle and breaks apart!|{X} врезается в препятствие и разлетается на части!
{X} slams into the {A}!|{X} врезается в {A:acc}!
{X} suspended the construction of a {A}.|{X} приостанавливает строительство объекта «{A}».
{X} suspended the construction of an {A}.|{X} приостанавливает строительство объекта «{A}».
{X} suspended the construction of the {A}.|{X} приостанавливает строительство объекта «{A}».
{X} suspended a linkage from a {A} to a {B}.|{X} приостанавливает соединение объектов «{A}» и «{B}».
{X} and {A} have married.  Congratulations!|{X} и {A} вступают в брак. Поздравляем!
{X} and {A} have married. Congratulations!|{X} и {A} вступают в брак. Поздравляем!
After a polite discussion with a local rival, {X} has become a {A}.|После вежливой беседы с соперником {X} получает должность «{A}».
After a polite discussion with local rivals, {X} has become a {A}.|После вежливой беседы с соперниками {X} получает должность «{A}».
{X}, being the rightful heir, has inherited the position of {A}.|{X} по праву наследует должность «{A}».
{X} has guzzled some {A}.|{X} жадно пьёт. Напиток — {A}.
{X} drinks the {A}.|{X} пьёт. Напиток — {A}.
{X} eats the {A}.|{X} съедает {A:acc}.
{X} pulls out and eats the {A}.|{X} достаёт и съедает {A:acc}.
{X} pulls out and drinks the {A}.|{X} достаёт и выпивает напиток «{A}».
The falling debris has defaced a {A}!|Падающие обломки повреждают объект «{A}»!
The falling debris has defaced an {A}!|Падающие обломки повреждают объект «{A}»!
""")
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
    cases("""
{X} has assumed the position of {A}.|{X} вступает в должность «{A}».
{X} has assumed the position of {A}!|{X} вступает в должность «{A}»!
{X} has adopted {A}.|{X} берёт под опеку {A:acc}.
{X} has adopted {A}!|{X} берёт под опеку {A:acc}!
{X} has been adopted by {A}.|Теперь у {A:gen} есть питомец — {X}.
{X} has become a {A}.|{X} теперь {A}.
{X} has become an {A}.|{X} теперь {A}.
{X} has become a {A}!|{X} теперь {A}!
{X} has become an {A}!|{X} теперь {A}!
{X} now know a few facts about {A} training.|{X} осваивают азы дрессировки. Животное — {A}.
{X} have attained a general familiarity with {A} training methods.|{X} освоили основные приёмы дрессировки. Животное — {A}.
{X} are now quite knowledgeable {A} trainers.|{X} теперь опытные дрессировщики. Животное — {A}.
{X} are now expert {A} trainers.|{X} стали мастерами дрессировки. Животное — {A}.
Tribute Report: {A}|Отчёт о дани — {A}
Jobs removed from unpowered {A}.|Задания отменены. Нет питания у механизма «{A}».
Jobs removed from unpowered {A}!|Задания отменены. Нет питания у механизма «{A}»!
{X} were unable to complete the {A}.|{X} не смогли закончить работу «{A}».
{X} was unable to complete the {A}.|Участнику по имени {X} не удалось завершить работу «{A}».
{X} is caught in a cloud of flames!|{X} оказывается в облаке пламени!
{X} was caught in a cloud of flames!|{X} оказывается в облаке пламени!
{X} is caught in a burst of {A}!|{X} попадает под струю вещества «{A}»!
{X} was caught in a burst of {A}!|{X} попадает под струю вещества «{A}»!
You are caught in a cloud of flames!|Вы оказываетесь в облаке пламени!
You are caught in a burst of {A}!|Вы попадаете под струю вещества «{A}»!
{X} claims it as an heirloom in the name of the family ancestor {A}.|{X} объявляет это семейной реликвией в честь предка по имени {A}.
{X} claims it as a personal treasure.|{X} объявляет это сокровище своим.
{X} offers it to {A}.|{X} предлагает дар. Получатель — {A}.
A thief has stolen {A}!|Вор похитил предмет «{A}»!
A thief has stolen {A}.|Вор похитил предмет «{A}».
A kidnapper has made off with {A}!|Похититель скрылся! Жертва — {A}.
{X} has stolen {A}!|{X} крадёт предмет «{A}»!
{X} has stolen {A}.|{X} крадёт предмет «{A}».
{X} has created {A}!|{X} создаёт предмет «{A}»!
{X} has created {A}.|{X} создаёт предмет «{A}».
{X} has created {A}, a {B}!|{X} создаёт артефакт «{A}» ({B})!
{X} has created {A}, an {B}!|{X} создаёт артефакт «{A}» ({B})!
{X} has created a masterpiece {A}!|{X} создаёт шедевр — {A}!
{X} has created a masterpiece {A}.|{X} создаёт шедевр — {A}.
{X} has improved a {A} masterfully!|{X} мастерски улучшает предмет «{A}»!
{X} has improved an {A} masterfully!|{X} мастерски улучшает предмет «{A}»!
{X} has improved the {A} masterfully!|{X} мастерски улучшает предмет «{A}»!
You have created a masterpiece {A}!|Вы создаёте шедевр — {A}!
You have improved the {A} masterfully!|Вы мастерски улучшаете предмет «{A}»!
{X} has been possessed!|{X} во власти неведомой силы!
{X} looses a roaring laughter, fell and terrible!|{X} разражается жутким, зловещим хохотом!
{X} begins to stalk and brood...|{X} мрачно расхаживает из угла в угол...
{X} is taken by a fey mood!|{X} в порыве таинственного вдохновения!
{X} withdraws from society...|{X} сторонится всех вокруг...
{X} has been disturbed.|Кто-то нарушил покой существа «{X}».
{X} have been disturbed.|Потревожены обитатели этих мест — {X}.
A swarm of {A} has been disturbed.|Кто-то потревожил рой. В нём — {A}.
A group of {A} has been disturbed.|Потревожена целая группа. Это {A}.
Many {A} have been disturbed.|Потревожено множество существ — {A}.
{X} has gnawed its way out of confinement!|{X} прогрызает себе путь на волю!
{X} has clawed its way out of confinement!|{X} когтями прокладывает себе путь на волю!
{X} has broken its way out of confinement!|{X} вырывается на волю!
{X} has been toppled by {A}!|{A} опрокидывает объект «{X}»!
You have given a resident the name {A}.|Вы даёте жителю имя «{A}».
{X} has been hidden away here.|Здесь спрятан предмет «{X}».
{X} has been found, starved to death.|Найдена жертва голода — {X}.
{X} has been found, starved to death!|Найдена жертва голода — {X}!
{X} has been found dead, starved to death.|Найдена жертва голода — {X}.
""")
    t.extra['df-ru/adaptation/reports.tsv']=to_tsv(report.items())

