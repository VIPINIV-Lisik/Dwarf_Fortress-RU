"""Use the same action text for native prompts, the HUD and the adventure journal."""
from common import to_tsv

MESSAGES = """
You awaken from your slumber.|Вы просыпаетесь.
Your sleep has been interrupted!|Ваш сон прерван!
You've assumed tactical control as nobody else is available.|Других героев нет. Вы берёте управление на себя.
Your most trusted local companions are meeting you here today.|Сегодня здесь вас встречают самые верные из местных спутников.
Your most trusted companions have made the journey to meet you here today.|Ваши верные спутники проделали долгий путь, чтобы сегодня встретиться с вами.
Your wanderings have brought you to this place after a long journey.|После долгих странствий вы добрались сюда.
In the rush of excitement, you've forgotten where you were going to go.|От волнения вы забыли, куда собирались идти.
After a long journey, you are here to meet your most trusted companion.|После долгого пути вы здесь. Вас ждёт встреча с самым верным спутником.
Your most trusted companion has made the journey to meet you here today.|Ваш верный спутник проделал долгий путь, чтобы сегодня встретиться с вами.
You no longer assume a submissive posture.|Вы больше не выражаете покорности.
You must move away from the river before you can travel.|Чтобы отправиться в путь, отойдите от реки.
You assume a submissive posture.|Вы принимаете покорную позу.
You can't travel until you emerge from underground or enter a tunnel.|Чтобы отправиться в путь, выйдите на поверхность или войдите в туннель.
You must move away from surrounding obstacles such as the site's walls and rivers before you can travel.|Чтобы отправиться в путь, отойдите от препятствий, например от стен и рек.
The webs make it impossible to stand.|Паутина не даёт вам встать.
You are too tired to stand.|Вы слишком устали, чтобы встать.
You have nothing left to draw or put away.|Нечего доставать или убирать.
You are riding and cannot lie down.|Чтобы лечь, сначала спешьтесь.
The signs lead southeast.|Следы ведут на юго-восток.
The signs lead southwest.|Следы ведут на юго-запад.
The signs lead northeast.|Следы ведут на северо-восток.
The signs lead northwest.|Следы ведут на северо-запад.
The vegetation is broken here.|Здесь поломаны растения.
The vegetation is bent here.|Здесь примяты растения.
The vegetation has been slightly perturbed here.|Растения здесь слегка примяты.
The signs lead east.|Следы ведут на восток.
The signs lead west.|Следы ведут на запад.
The signs lead north.|Следы ведут на север.
The signs lead south.|Следы ведут на юг.
This is an unintelligible mess.|Следы так перепутаны, что ничего не разобрать.
The vegetation is heavily damaged here.|Растения здесь сильно повреждены.
You are too injured to climb.|Раны не дают вам карабкаться.
You can't stand up -- somebody is in the way.|Кто-то мешает вам встать.
You aren't wielding a ranged weapon.|У вас в руках нет стрелкового оружия.
Your intense search turns up nothing.|Вы всё тщательно обыскали, но ничего не нашли.
You need a free grasp to climb.|Чтобы карабкаться, нужна свободная рука.
You've found a small creature.|Вы нашли маленькое существо.
You've found some small creatures.|Вы нашли несколько маленьких существ.
You've already searched this area recently.|Вы недавно обыскивали это место.
You do not have a free grasp.|У вас нет свободной руки.
No recent announcements.|Новых сообщений нет.
You do not have a free grasp and your pack is full.|Руки заняты, а рюкзак полон.
You do not have a free grasp and your quivers are full.|Руки заняты, а колчаны полны.
You do not have a free grasp and your quiver is full.|Руки заняты, а колчан полон.
You do not have a free grasp and your quivers and pack are full.|Руки заняты, а колчаны и рюкзак полны.
You do not have a free grasp and your quiver and pack are full.|Руки заняты, а колчан и рюкзак полны.
You do not have a free grasp and your quiver and packs are full.|Руки заняты, а колчан и рюкзаки полны.
The steam around the vegetation stops you from setting the fire.|Пар не даёт поджечь растения.
The vegetation is submerged.|Растения под водой.
You cannot fell the trees here.|Здесь нельзя рубить деревья.
You make a campfire.|Вы разводите костёр.
You need to be holding an axe.|Нужно взять в руки топор.
You need to be holding an axe with a sharp edge.|Нужно взять в руки острый топор.
You cannot fell trees in the arena.|На арене нельзя рубить деревья.
The vegetation is too wet.|Растения слишком мокрые.
You set a fire.|Вы разводите огонь.
You cannot read.|Вы не умеете читать.
You cannot see.|Вам ничего не видно.
You bash the door down!|Вы выбиваете дверь!
The door is operated by a remote mechanism.  You cannot proceed.|Дверь управляется дистанционно. Пройти нельзя.
The hatch is operated by a remote mechanism.  You cannot proceed.|Люк управляется дистанционно. Пройти нельзя.
You pick the lock!|Вы вскрываете замок!
You pull the lever.|Вы тянете за рычаг.
You break the hatch in!|Вы выбиваете люк!
You raise the bucket.|Вы поднимаете ведро.
You lower the bucket.|Вы опускаете ведро.
You topple the statue!|Вы опрокидываете статую!
You have nothing to examine.|Вам нечего осмотреть.
There is nothing to pick up here.|Здесь нечего подобрать.
You have nothing with which to interact.|Вам не с чем взаимодействовать.
You have nothing left to throw.|Вам больше нечего метнуть.
You have nothing to put inside a container or on a pack animal.|Вам нечего уложить в ёмкость или навьючить на животное.
You have nothing left to eat or drink.|У вас не осталось ни еды, ни питья.
You have nothing left to wear.|Вам больше нечего надеть.
You have nothing left to remove.|Вам больше нечего снять.
You are too injured to hold the terrain.|Из-за ран вы не можете ухватиться за опору.
There is no furniture, building, or vehicle to interact with here.|Поблизости нет подходящей мебели, построек или транспорта.
You need a free grasp to hold the terrain.|Чтобы ухватиться за опору, нужна свободная рука.
You cannot climb or mount while prone.|Лёжа нельзя карабкаться или садиться верхом.
There is nothing to hold here.|Здесь не за что ухватиться.
You have nothing left to drop.|Вам больше нечего выбросить.
You must compose a piece first (or learn an improvisational form).|Сначала сочините произведение или освойте форму, допускающую импровизацию.
You cannot speak.|Вы не можете говорить.
You have nothing to fire with.|Вам не из чего стрелять.
You feel really full.|Вы наелись досыта.
You are starting to feel full.|Вы уже почти сыты.
You cannot jump while wrestling.|Во время борьбы прыгать нельзя.
There is nowhere to jump.|Здесь некуда прыгнуть.
You cannot jump while in the air.|Вы уже в воздухе.
You are too injured to jump.|Раны не дают вам прыгнуть.
You cannot jump while swimming.|На плаву прыгнуть нельзя.
You cannot jump while prone.|Чтобы прыгнуть, нужно встать.
You have nothing left to fire.|Боеприпасы закончились.
It's too much!  You feel even more sick.|Слишком много! Вас тошнит ещё сильнее.
It's too much!  You might not be able to keep it down.|Слишком много! Вас вот-вот стошнит.
They look sick suddenly.|Похоже, внезапно стало плохо.
It makes them look even more sick.|Похоже, от этого стало ещё хуже.
No.  That's disgusting.|Нет. Какая гадость.
You just can't fit any more.|Больше в вас не влезет.
You lie on the ground.|Вы лежите на земле.
You stand up.|Вы встаёте.
You fail to dismount in time.|Вы не успеваете спешиться.
""".strip()


def apply(t):
    t.term('Site government','Власти поселения','existing')
    t.term('People','Личности','existing')
    t.term('The abduction of ','Похищение — ','existing')
    t.term('Your abduction','Ваше похищение','existing')
    t.term('Centered on location','В центре','existing')
    t.term(': Toggle line',' Показать путь','existing')
    path='df-ru/adaptation/reports.tsv'
    # Existing reports and the character HUD use different hooks. An English
    # parent text is present even when DF has translated the rendered line.
    static=dict(row.split('\t',1) for row in t.extra[path].splitlines() if row)
    seen=set()
    for line in MESSAGES.splitlines():
        key,ru=line.split('|')
        assert key in t.data['exe_dict'] and key not in seen,key
        seen.add(key)
        t.term(key,ru,'existing')
        if key in static:assert static[key]==ru,key
        static[key]=ru
    t.extra[path]=to_tsv(static.items())
