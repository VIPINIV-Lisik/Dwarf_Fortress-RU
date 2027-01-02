"""DF-RU 1.1.4 — боевые сообщения в журнале и краткой ленте."""
from common import dec, enc
from test_adventure_text import initial


def strikes(check):
    check('The goblin strikes you in the right hand, tearing the muscle and severing a tendon!',
          'Гоблин бьёт вас в правую кисть, надрывая мышцу и перерезая сухожилие!')
    check('The goblin strikes you in the left hand, severing an artery!',
          'Гоблин бьёт вас в левую кисть, перерезая артерию!')
    check('You strike the goblin in the head, but he jumps away!',
          'Вы пытаетесь ударить гоблина в голову, но он отпрыгивает!')
    check('The goblin punches you in the head with his right fist, but you block the attack!',
          'Гоблин пытается ударить вас правым кулаком в голову, но вы блокируете удар!')
    check('The goblin tries to grab you by the left wrist, but you dodge out of the way!',
          'Гоблин пытается схватить вас за левое запястье, но вы уклоняетесь!')
    check('You grab the goblin by the right wrist, but she slips away!',
          'Вы пытаетесь схватить гоблина за правое запястье, но она ускользает!')
    check('You punch the goblin in the head with your right fist!',
          'Вы бьёте гоблина правым кулаком в голову!')  # P1-01
    check('The goblin punches you in the head with his left fist!',
          'Гоблин бьёт вас левым кулаком в голову!')
    check('You strike the goblin in the upper body with your +steel short sword+!',
          'Вы бьёте гоблина +стальным коротким мечом+ в верхнюю часть тела!')
    check('You punch the goblin in the left hand!',
          'Вы бьёте гоблина кулаком в левую кисть!')
    check('The goblin punches you in the right hand!',
          'Гоблин бьёт вас кулаком в правую кисть!')
    check('You bite the goblin in the right hand!',
          'Вы кусаете гоблина за правую кисть!')
    check('The goblin bites you in the left hand!',
          'Гоблин кусает вас за левую кисть!')
    check('You strike the goblin in the head with the pommel of your *iron sword*!',
          'Вы бьёте гоблина навершием *железного меча* в голову!')
    check('The goblin strikes you in the left arm with the pommel of his +iron sword+!',
          'Гоблин бьёт вас навершием +железного меча+ в левую руку!')
    check('You punch the генерал Зулбан Кибурмим in the head from behind with your left fist!',
          'Вы сзади бьёте генерала (Зулбан Кибурмим) левым кулаком в голову!',
          'Вы сзади бьёте Зулбан Кибурмим левым кулаком в голову!')
    check('The goblin punches you in the head from behind with his right fist!',
          'Гоблин сзади бьёт вас правым кулаком в голову!')
    check('The goblin kicks you in the right hand with her left foot!',
          'Гоблин бьёт вас левой ногой в правую кисть!')
    check('You kick the goblin in the left leg with your right foot!',
          'Вы бьёте гоблина правой ногой в левую ногу!')


def mixed_strikes(check):
    check('Вы рубите королева-консорт Тикут Ликотэстил в верх тела сзади with your железный боевой топор, '
          'разрывая на части the мышца, разбивая the правые свободные рёбра and разрывая на части the печень '
          'through the xовца шерстяной туникаx!',
          'Вы сзади наносите супруге короля (Тикут Ликотэстил) рубящий удар железным боевым топором '
          'в верхнюю часть тела, дробя правые свободные рёбра, а также разрывая мышцу и печень сквозь xтунику из шерсти овцыx!',
          'Вы сзади наносите Тикут Ликотэстил рубящий удар железным боевым топором '
          'в верхнюю часть тела, дробя правые свободные рёбра, а также разрывая мышцу и печень сквозь xтунику из шерсти овцыx!')
    # The executable translates the location and instrument separately.
    check('You бьёте the goblin в левую руку with your правая кисть!',
          'Вы бьёте гоблина правой рукой в левую руку!')
    check('The goblin бьёт вас в голову с his правый кулак!',
          'Гоблин бьёт вас правым кулаком в голову!')
    check('You strike the goblin в правую кисть с your +железо булава+!',
          'Вы бьёте гоблина +железной булавой+ в правую кисть!')
    check('The goblin strikes you in the правая кисть с your +железо булава+!',
          'Гоблин бьёт вас в правую кисть вашей же +железной булавой+!')
    check('You punch the goblin во внутреннее ухо с your left fist!',
          'Вы бьёте гоблина левым кулаком во внутреннее ухо!')
    check('The goblin punches you во внутреннее ухо with her right fist!',
          'Гоблин бьёт вас правым кулаком во внутреннее ухо!')
    check('They punch you in the head with their left fists!',
          'Они бьют вас левыми кулаками в голову!')
    check('They punch the dwarf 2 в правую кисть с their right fists!',
          'Они бьют дварфа 2 правыми кулаками в правую кисть!')
    check('They kick you in the right arm with their left feet!',
          'Они бьют вас левыми ногами в правую руку!')
    check('They strike the dwarf 1 in the left hand with their right hands!',
          'Они бьют дварфа 1 правыми руками в левую кисть!')
    check('They bite you by the right wrist and latch on firmly!',
          'Они кусают вас за правое запястье и не отпускают!')
    check('You bite the goblin by the left wrist and latch on firmly!',
          'Вы кусаете гоблина за левое запястье и не отпускаете!')
    check('You strike the генерал Зулбан Кибурмим в правое плечо с your *iron mace* from behind!',
          'Вы сзади бьёте генерала (Зулбан Кибурмим) *железной булавой* в правое плечо!',
          'Вы сзади бьёте Зулбан Кибурмим *железной булавой* в правое плечо!')
    check('The генерал Зулбан Кибурмим strikes you в левую руку сбоку с his *iron mace*!',
          'Генерал (Зулбан Кибурмим) сбоку бьёт вас *железной булавой* в левую руку!')
    check('You strike the goblin в голову с your right fist, bruising the muscle!',
          'Вы бьёте гоблина правым кулаком в голову, ушибая мышцу!')
    check('The goblin punches you в голову с her left fist, but the attack glances away!',
          'Гоблин бьёт вас левым кулаком в голову, но удар приходится вскользь!')
    # playFight114BS/hitEvent, immediate and delayed report.
    check('Вы полосуете королева-консорт Тикут Ликотэстил в верх тела сзади with your железный короткий меч, '
          'разрывая на части the мышца, разбивая the левые ложные рёбра and разрывая на части the печень '
          'through the xальпака шерстяной рубахаx!',
          'Вы сзади полосуете супруге короля (Тикут Ликотэстил) верхнюю часть тела железным коротким мечом, '
          'дробя левые ложные рёбра, а также разрывая мышцу и печень сквозь '
          'xрубаху из шерсти альпакиx!',
          'Вы сзади полосуете Тикут Ликотэстил верхнюю часть тела железным коротким мечом, '
          'дробя левые ложные рёбра, а также разрывая мышцу и печень сквозь '
          'xрубаху из шерсти альпакиx!')


def redisplayed_strikes(check):
    # Eight distinct original entries in story114A1/gamelog. The journal
    # can receive a second pass after the first caption was already drawn.
    original = ('Вы колете королева-консорт Тикут Ликотэстил в верх тела сзади with your железное копьё, '
                'разрывая the мышца and ')
    target = 'супругу короля (Тикут Ликотэстил)'
    tunic = ('x«-альпака шерстяной туника-»x', 'x«-тунику из шерсти альпаки-»x')
    shirt = ('xальпака шерстяной рубахаx', 'xрубаху из шерсти альпакиx')
    for injury, result, clothes in (
        ('разбивая the правые истинные рёбра', 'дробя правые истинные рёбра', tunic),
        ("разрывая the средний отдел позвоночника's нервная ткань", 'нервную ткань среднего отдела позвоночника', tunic),
        ('разрывая the сердце', 'сердце', shirt),
        ('разрывая the правое лёгкое', 'правое лёгкое', tunic),
        ('разрывая the печень', 'печень', shirt),
        ('разрывая the сердце', 'сердце', tunic),
        ('разбивая the правые свободные рёбра', 'дробя правые свободные рёбра', tunic),
    ):
        raw = original + injury + ' through the ' + clothes[0] + '!'
        full = (f'Вы сзади колете {target} железным копьём в верхнюю часть тела, '
                f'надрывая мышцу и {result} сквозь {clothes[1]}!')
        check(raw, full, full.replace(target, 'Тикут Ликотэстил'))
    check('Вы колотите генерал Зулбан Кибурмим в низ тела сзади with your железный арбалет, '
          'ушибая the жир and ушибая the правая почка through the xсвинохвост рубахаx!',
          'Вы сзади бьёте генерала (Зулбан Кибурмим) железным арбалетом в нижнюю часть тела, '
          'ушибая жировую ткань и правую почку сквозь xрубаху из волокон свинохвостаx!',
          'Вы сзади бьёте Зулбан Кибурмим железным арбалетом в нижнюю часть тела, '
          'ушибая жировую ткань и правую почку сквозь xрубаху из волокон свинохвостаx!')
    for mark in ('x', 'X', 'xx', 'XX'):
        check(f'You stab the goblin in the head from the side with your iron spear, bruising the muscle through the {mark}iron helm{mark}!',
              f'Вы сбоку колете гоблина железным копьём в голову, ушибая мышцу сквозь {mark}железный шлем{mark}!')
        check(f'The goblin stabs you in the head from behind with his iron spear, bruising the muscle through the {mark}iron helm{mark}!',
              f'Гоблин сзади колет вас железным копьём в голову, ушибая мышцу сквозь {mark}железный шлем{mark}!')
        check(f'They stab the dwarf in the head from the side with their iron spear, bruising the muscle through the {mark}iron helm{mark}!',
              f'Они сбоку колют дварфа железным копьём в голову, ушибая мышцу сквозь {mark}железный шлем{mark}!')
    check('You stab the goblin in the head from behind with your xx+iron spear+xx!',
          'Вы сзади колете гоблина xx+железным копьём+xx в голову!')
    check('You stab the warrior Urist in the head from behind with your iron spear!',
          'Вы сзади колете воина (Urist) железным копьём в голову!',
          'Вы сзади колете Urist железным копьём в голову!')
    check('They strike Urist in the head from behind with their right fist!',
          'Они сзади бьют Urist правым кулаком в голову!')
    check('You punch the goblin in the head from behind with your right fist, bruising the muscle through the xiron helmx!',
          'Вы сзади бьёте гоблина правым кулаком в голову, ушибая мышцу сквозь xжелезный шлемx!')


def natural_attacks(check):
    # ATTACK_VERB in creature raws and ATTACK in item raws. An attack
    # name, target, instrument or body part may already be localized.
    check('You snatch at the goblin in the left hand with your beak!',
          'Вы цапаете гоблина клювом за левую кисть!')
    check('The goblin snatches at you in the right hand with its beak!',
          'Гоблин цапает вас клювом за правую кисть!')
    check('Вы цапаете Дварф 1 in the правая кисть!',
          'Вы цапаете дварфа 1 за правую кисть!')
    check('Дварф 1 цапает вас in the левая кисть!',
          'Дварф 1 цапает вас за левую кисть!')
    check('You lash the goblin in the head with your tail!',
          'Вы хлещете гоблина хвостом в голову!')
    check('The goblin lashes you in the left leg with its tail!',
          'Гоблин хлещет вас хвостом в левую ногу!')
    check('You stab at the goblin in the right arm with your stinger!',
          'Вы тычете гоблина жалом в правую руку!')
    check('The goblin stabs at you in the left arm with its stinger!',
          'Гоблин тычет вас жалом в левую руку!')
    check('You claw the goblin in the face!',
          'Вы полосуете гоблину лицо когтями!')
    check('The goblin claws you in the head!',
          'Гоблин полосует вам голову когтями!')
    check('Вы полосуете когтями Дварф 2 in the левая нога!',
          'Вы полосуете дварфу 2 левую ногу когтями!')
    check('Дварф 2 полосует когтями вас in the правая нога!',
          'Дварф 2 полосует вам правую ногу когтями!')
    check('You slice the goblin in the left arm with your +iron sword+!',
          'Вы режете гоблину левую руку +железным мечом+!')
    check('The goblin slices you in the right arm with her +iron sword+!',
          'Гоблин режет вам правую руку +железным мечом+!')
    check('You snatch the goblin by the left wrist with your right hand!',
          'Вы правой рукой хватаете гоблина за левое запястье!')
    check('The goblin snatches you by the right wrist with his left hand!',
          'Гоблин левой рукой хватает вас за правое запястье!')
    check('You scratch the goblin in the head!', 'Вы царапаете гоблину голову!')
    check('The goblin scratches you in the head!', 'Гоблин царапает вам голову!')
    check('They slash the goblin in the upper body with their iron swords!',
          'Они режут гоблину верхнюю часть тела железными мечами!')
    check('You slash the goblin in the right hand with your steel short sword!',
          'Вы режете гоблину правую кисть стальным коротким мечом!')
    check('You hack the goblin in the right arm with your iron battle axe!',
          'Вы рубите гоблину правую руку железным боевым топором!')
    check('The goblin hacks you in the left arm with his iron battle axe!',
          'Гоблин рубит вам левую руку железным боевым топором!')
    check('You sting the goblin in the left leg!', 'Вы жалите гоблина в левую ногу!')
    check('The goblin stings you in the right leg!', 'Гоблин жалит вас в правую ногу!')
    check('You peck the goblin in the left hand!', 'Вы клюёте гоблина в левую кисть!')
    check('The goblin pecks you in the right hand!', 'Гоблин клюёт вас в правую кисть!')
    check('You pummel the goblin in the head with both fists!',
          'Вы колотите гоблина обоими кулаками в голову!')
    check('The goblin pummels you in the head with both fists!',
          'Гоблин колотит вас обоими кулаками в голову!')
    check('You saw the goblin in the right leg with your iron large, serrated disc!',
          'Вы пилите гоблину правую ногу железным большим зубчатым диском!')
    check('The goblin saws you in the left leg with his iron large, serrated disc!',
          'Гоблин пилит вам левую ногу железным большим зубчатым диском!')
    check('You drill the goblin in the right arm with your iron enormous corkscrew!',
          'Вы сверлите гоблину правую руку железным огромным штопором!')
    check('The goblin drills you in the left arm with his iron enormous corkscrew!',
          'Гоблин сверлит вам левую руку железным огромным штопором!')
    check('You stick the goblin in the head with your iron blowdart!',
          'Вы втыкаете гоблину в голову железный дротик!')
    check('The goblin sticks you in the shoulder with his iron blowdart!',
          'Гоблин втыкает вам в плечевой сустав железный дротик!')


def weapon_parts(check):
    check('You strike the goblin in the head with the shaft of your *iron spear*!',
          'Вы бьёте гоблина древком *железного копья* в голову!')
    check('The goblin strikes you in the right hand with the shaft of your *iron spear*!',
          'Гоблин бьёт вас в правую кисть древком вашего же *железного копья*!')
    check('You strike him in the head with the pommel of his +iron sword+!',
          'Вы бьёте его в голову навершием его же +железного меча+!')
    check("The goblin strikes you in the head with the pommel of the goblin's sword!",
          'Гоблин бьёт вас навершием меча в голову!')
    check("You strike the goblin in the head with the handle of the dwarf's *iron mace*!",
          'Вы бьёте гоблина рукоятью *железной булавы* дварфа в голову!')
    check('The dwarf hits you in the left hand with the handle of her +iron mace+!',
          'Дварф бьёт вас рукоятью +железной булавы+ в левую кисть!')
    check('You slap the goblin in the head with the flat of the blade of your +iron sword+!',
          'Вы бьёте гоблина плашмя +железным мечом+ в голову!')
    check('The goblin slaps you in the head with the flat of his iron sword!',
          'Гоблин бьёт вас плашмя железным мечом в голову!')
    check('You strike the goblin in the head with the tip of your *iron spear*!',
          'Вы бьёте гоблина остриём *железного копья* в голову!')
    check('The goblin strikes you in the right leg with the tip of his *iron spear*!',
          'Гоблин бьёт вас остриём *железного копья* в правую ногу!')
    check('You hit the goblin in the head with the blade of your +iron sword+!',
          'Вы бьёте гоблина клинком +железного меча+ в голову!')
    check('The goblin strikes you in the head with the edge of his iron sword!',
          'Гоблин бьёт вас лезвием железного меча в голову!')
    check('You strike the goblin in the head with your x«-iron battle axe-»x!',
          'Вы бьёте гоблина x«-железным боевым топором-»x в голову!')
    check('The goblin strikes you in the head with his «-iron battle axe-»!',
          'Гоблин бьёт вас «-железным боевым топором-» в голову!')
    check('You strike the goblin in the head with your +iron sword+ [2]!',
          'Вы бьёте гоблина +железным мечом+ [2] в голову!')
    check('The goblin strikes you in the head with his >iron mace< [3]!',
          'Гоблин бьёт вас >железной булавой< [3] в голову!')


def escapes(check):
    check('The goblin grabs you by the left wrist, but you break free.',
          'Гоблин хватает вас за левое запястье, но вы вырываетесь.')  # P1-02
    check('You grab the goblin by the right wrist, but he breaks free!',
          'Вы хватаете гоблина за правое запястье, но он вырывается!')
    check('You grab the goblin by the right hand with your left hand, but she tries to break free!',
          'Вы хватаете гоблина левой рукой за правую кисть, но она пытается вырваться!')
    check('The goblin grabs you by the left wrist with his right hand, but you struggle to break free.',
          'Гоблин правой рукой хватает вас за левое запястье, но вы пытаетесь вырваться.')
    check('You try to break free.', 'Вы пытаетесь вырваться.')
    check('The goblin struggles to break free.', 'Гоблин пытается вырваться.')
    check('You break free!', 'Вы вырываетесь!')
    check('The goblin breaks free!', 'Гоблин вырывается!')
    check('You cannot break free!', 'Вы не можете вырваться!')
    check('The goblin is unable to break free.', 'Гоблин не может вырваться.')


def escape_results(check):
    check('You fail to break free!', 'Вам не удаётся вырваться!')
    check('The goblin fails to break free!', 'Гоблину не удаётся вырваться!')
    check('You struggle in vain to break free!', 'Вы безуспешно пытаетесь вырваться!')
    check('The goblin struggles in vain to break free!', 'Гоблин безуспешно пытается вырваться!')
    check("You can't break free!", 'Вы не можете вырваться!')
    check('The goblin cannot break free.', 'Гоблин не может вырваться.')
    check('You have broken free!', 'Вам удалось вырваться!')
    check('The goblin has broken free!', 'Гоблину удалось вырваться!')
    check('You grab the goblin by the right hand, but he fails to break free!',
          'Вы хватаете гоблина за правую кисть, но ему не удаётся вырваться!')
    check('The goblin grabs you by the left wrist, but you struggle in vain!',
          'Гоблин хватает вас за левое запястье, но вы безуспешно пытаетесь вырваться!')
    check('The goblin grabs you by the left wrist, but you fail to break free!',
          'Гоблин хватает вас за левое запястье, но вам не удаётся вырваться!')
    check("You fail to break the grip of the goblin's hand on your wrist!",
          'Вам не удаётся вырваться. Гоблин рукой держит вас за запястье!')
    check('The goblin fails to break the joint lock of your left arm on its right arm!',
          'Гоблину не удаётся вырваться из болевого захвата. Вы левой рукой держите гоблина за правую руку!')
    check("You try to break free from the goblin's grip!", 'Вы пытаетесь вырваться из захвата гоблина!')
    check('The goblin tries to break free of your grip!', 'Гоблин пытается вырваться из вашего захвата!')
    check("You break free of the goblin's grip!", 'Вы вырываетесь из захвата гоблина!')
    check('The goblin breaks free from your grip!', 'Гоблин вырывается из вашего захвата!')
    check("You break the goblin's grip on your hand!", 'Вы высвобождаете кисть из захвата гоблина!')
    check('The goblin breaks your grip on his left wrist!',
          'Гоблин высвобождает левое запястье из вашего захвата!')
    check("You try to break the goblin's grip on the dwarf's right hand!",
          'Вы пытаетесь высвободить правую кисть дварфа из захвата гоблина!')
    check("The goblin tries to break your grip on her wrist!",
          'Гоблин пытается высвободить запястье из вашего захвата!')
    check("You break the goblin's grip!", 'Вы вырываетесь из захвата гоблина!')
    check('The goblin fails to break your grip!', 'Гоблину не удаётся вырваться из вашего захвата!')


def owners(check):
    check('The goblin grabs your left hand with his right hand!',
          'Гоблин правой рукой хватает вас за левую кисть!')  # P1-03
    check('You grab his right hand with your left hand!',
          'Вы левой рукой хватаете его за правую кисть!')
    check('You grab her left hand with your right hand!',
          'Вы правой рукой хватаете её за левую кисть!')
    check('She grabs your right wrist with her left hand!',
          'Она левой рукой хватает вас за правое запястье!')
    check("The goblin grabs the dwarf's right wrist with the goblin's left hand!",
          'Гоблин левой рукой хватает дварфа за правое запястье!')
    check("The dwarf grabs the goblin's left wrist with the dwarf's right hand!",
          'Дварф правой рукой хватает гоблина за левое запястье!')
    check("You grab the general Зулбан Кибурмим's right hand with your left forearm!",
          'Вы левым предплечьем хватаете генерала (Зулбан Кибурмим) за правую кисть!',
          'Вы левым предплечьем хватаете Зулбан Кибурмим за правую кисть!')
    check("The goblin grabs your right wrist with his left hand, but you break free!",
          'Гоблин левой рукой хватает вас за правое запястье, но вы вырываетесь!')
    check("The goblin grabs the dwarf's left hand with your right hand!",
          'Гоблин вашей правой рукой хватает дварфа за левую кисть!')
    check("You strike the goblin in the left hand with the dwarf's +steel sword+!",
          'Вы бьёте гоблина +стальным мечом+ дварфа в левую кисть!')
    check("The goblin strikes you in the left hand with the goblin's +steel sword+!",
          'Гоблин бьёт вас +стальным мечом+ в левую кисть!')
    check('The goblin strikes you in the right hand with your *iron sword*!',
          'Гоблин бьёт вас в правую кисть вашим же *железным мечом*!')
    check('You punch him in the head with his left fist!',
          'Вы бьёте его в голову его же левым кулаком!')


def grab_actions(check):
    check('You grab the goblin!', 'Вы хватаете гоблина!')
    check('The goblin grabs you!', 'Гоблин хватает вас!')
    check('You grab her with your left hand!', 'Вы левой рукой хватаете её!')
    check('The goblin grabs you with both hands!', 'Гоблин обеими руками хватает вас!')
    check('You grab the goblin by the left wrist with both hands!',
          'Вы хватаете гоблина обеими руками за левое запястье!')
    check('The goblin grabs you around the neck!', 'Гоблин хватает вас за шею!')
    check('You grab the *iron sword* with your left hand!', 'Вы левой рукой хватаете *железный меч*!')
    check('The goblin grabs the +iron spear+ with his right hand!',
          'Гоблин правой рукой хватает +железное копьё+!')
    check("You grab the goblin's +iron spear+ with both hands!",
          'Вы обеими руками хватаете +железное копьё+ гоблина!')
    check('The goblin grabs you by the *iron helm* with his right hand!',
          'Гоблин правой рукой хватает вас за *железный шлем*!')
    check('You fail to grab the goblin!', 'Вам не удаётся схватить гоблина!')
    check('The goblin fails to grab you!', 'Гоблину не удаётся схватить вас!')
    check("You try to grab the goblin's left wrist with your right hand!",
          'Вы пытаетесь правой рукой схватить гоблина за левое запястье!')
    check('The goblin fails to grab your left hand with his right hand!',
          'Гоблину не удаётся правой рукой схватить вас за левую кисть!')
    check('You fail to grab the +iron spear+!', 'Вам не удаётся схватить +железное копьё+!')
    check('The goblin fails to grab your +iron spear+.', 'Гоблину не удаётся схватить ваше +железное копьё+.')
    check("You can't grab the goblin by the right hand!", 'Вы не можете схватить гоблина за правую кисть!')
    check('The goblin cannot grab you by the left hand!', 'Гоблин не может схватить вас за левую кисть!')
    check('You grab the goblin by the left hand, but he jumps away!',
          'Вы пытаетесь схватить гоблина за левую кисть, но он отпрыгивает!')
    check('The goblin tries to grab you by the left wrist, but you dodge!',
          'Гоблин пытается схватить вас за левое запястье, но вы уклоняетесь!')
    check('You grab the goblin by the right wrist, but she breaks the grip!',
          'Вы хватаете гоблина за правое запястье, но она вырывается из захвата!')
    check('The goblin grabs you by the left wrist, but you try to break the grip!',
          'Гоблин хватает вас за левое запястье, но вы пытаетесь вырваться из захвата!')
    check('The goblin grabs you by the right hand with his left hand, but you are unable to break the grip!',
          'Гоблин левой рукой хватает вас за правую кисть, но вам не удаётся вырваться из захвата!')
    check('You try to grab the general Зулбан Кибурмим by the wrist!',
          'Вы пытаетесь схватить генерала (Зулбан Кибурмим) за запястье!',
          'Вы пытаетесь схватить Зулбан Кибурмим за запястье!')
    check('Дварф 2 хватает Гоблин 1 на землю за левая кисть with его левое плечо!',
          'Дварф 2 валит гоблина 1 на землю, схватив левым плечом за левую кисть!')


def mixed_grabs(check):
    # 3732 "by the" may have turned into "у" before the report parser.
    check('You grab the goblin у левая кисть с your правая кисть!',
          'Вы хватаете гоблина правой рукой за левую кисть!')
    check('The goblin grabs you у правая кисть с her левая кисть!',
          'Гоблин левой рукой хватает вас за правую кисть!')
    check('Вы хватаете the goblin у левая кисть with your правая кисть!',
          'Вы хватаете гоблина правой рукой за левую кисть!')
    check('Дварф 1 хватает Дварф 2 у левое запястье with его правая кисть!',
          'Дварф 1 правой рукой хватает дварфа 2 за левое запястье!')
    check('You grab the goblin за правую кисть with your left hand!',
          'Вы хватаете гоблина левой рукой за правую кисть!')
    check('The goblin grabs you за левое запястье с his right hand!',
          'Гоблин правой рукой хватает вас за левое запястье!')
    check('You grab the goblin by the right hand с ваша левая кисть!',
          'Вы хватаете гоблина левой рукой за правую кисть!')
    check('The goblin grabs you by the left wrist с её правая кисть!',
          'Гоблин правой рукой хватает вас за левое запястье!')
    check('You grab the goblin by the left wrist, но he breaks free!',
          'Вы хватаете гоблина за левое запястье, но он вырывается!')
    check('The goblin grabs you by the left wrist, but вы вырываетесь!',
          'Гоблин хватает вас за левое запястье, но вы вырываетесь!')
    check('You grab the goblin у правое запястье, но она пытается вырваться.',
          'Вы хватаете гоблина за правое запястье, но она пытается вырваться.')
    check('The goblin grabs you у левое запястье, но вы безуспешно пытаетесь вырваться.',
          'Гоблин хватает вас за левое запястье, но вы безуспешно пытаетесь вырваться.')
    check('You grab the goblin у левая рука, но she jumps away!',
          'Вы пытаетесь схватить гоблина за левую руку, но она отпрыгивает!')
    check('The goblin grabs you у правая рука, но you dodge!',
          'Гоблин пытается схватить вас за правую руку, но вы уклоняетесь!')
    check('You try to grab the генерал Зулбан Кибурмим за левое запястье с ваша правая кисть!',
          'Вы пытаетесь правой рукой схватить генерала (Зулбан Кибурмим) за левое запястье!',
          'Вы пытаетесь правой рукой схватить Зулбан Кибурмим за левое запястье!')
    check('The генерал Зулбан Кибурмим tries to grab you у правое запястье с его левая кисть!',
          'Генерал (Зулбан Кибурмим) пытается левой рукой схватить вас за правое запястье!')
    check('You strike the goblin в левую руку с ваш +железо меч+!',
          'Вы бьёте гоблина +железным мечом+ в левую руку!')
    check('The goblin strikes you in the head с его *железо меч*!',
          'Гоблин бьёт вас *железным мечом* в голову!')
    check('You strike him in the head с его *железо меч*!',
          'Вы бьёте его в голову его же *железным мечом*!')
    check('The goblin strikes you in the head с ваш *железо меч*!',
          'Гоблин бьёт вас в голову вашим же *железным мечом*!')
    check('You strike her in the left hand with её +железо булава+!',
          'Вы бьёте её в левую кисть её же +железной булавой+!')
    check('The goblin strikes you in the right hand with Ваша +железо булава+!',
          'Гоблин бьёт вас в правую кисть вашей же +железной булавой+!')
    check('You strike the goblin in the left hand with ваше *железо копьё*!',
          'Вы бьёте гоблина *железным копьём* в левую кисть!')
    check('They strike you in the head with ваши правые кулаки!',
          'Они бьют вас в голову вашими же правыми кулаками!')


def wrestling(check):
    check("You grab the goblin's *iron sword* with your right hand!",
          'Вы правой рукой хватаете *железный меч* гоблина!')
    check('The goblin grabs your *iron sword* with his left hand!',
          'Гоблин левой рукой хватает ваш *железный меч*!')
    check('The goblin grabs your +steel dagger+ with her right hand!',
          'Гоблин правой рукой хватает ваш +стальной кинжал+!')
    check('You grab her iron spear with your left hand!',
          'Вы левой рукой хватаете её железное копьё!')
    check("You catch the goblin's left wrist with your right hand!",
          'Вы правой рукой перехватываете левое запястье гоблина!')
    check('The goblin catches your right fist with his left hand!',
          'Гоблин левой рукой перехватывает ваш правый кулак!')
    check("You lock the goblin's right wrist with your left forearm!",
          'Вы левым предплечьем заламываете гоблину правое запястье!')
    check('The goblin locks your left wrist with his right hand!',
          'Гоблин правой рукой заламывает вам левое запястье!')
    check("You bend the goblin's right arm with your left hand and the right elbow collapses!",
          'Вы левой рукой выворачиваете гоблину правую руку. Правый локоть не выдерживает!')
    check('The goblin bends your left arm with his right hand and the left elbow collapses!',
          'Гоблин правой рукой выворачивает вам левую руку. Левый локоть не выдерживает!')
    check('You take the goblin down by the right hand with your left hand!',
          'Вы валите гоблина на землю, схватив левой рукой за правую кисть!')
    check('The goblin takes you down by the head with her left arm!',
          'Гоблин валит вас на землю, схватив левой рукой за голову!')
    check('You throw the goblin by the right wrist with your left hand!',
          'Вы бросаете гоблина, схватив левой рукой за правое запястье!')
    check('The goblin throws you by the left wrist with his right hand!',
          'Гоблин бросает вас, схватив правой рукой за левое запястье!')
    check('You shake the goblin around by the left arm!',
          'Вы трясёте гоблина, схватив за левую руку!')
    check('The goblin shakes you around by the left arm!',
          'Гоблин трясёт вас, схватив за левую руку!')
    check("You place a chokehold on the goblin's throat with your left forearm!",
          'Вы берёте гоблина в удушающий захват, сжимая горло левым предплечьем!')
    check('The goblin places a chokehold on your neck with his right arm!',
          'Гоблин берёт вас в удушающий захват, сжимая шею правой рукой!')
    check("You strangle the goblin's throat!", 'Вы сдавливаете гоблину горло!')
    check('The goblin strangles your throat!', 'Гоблин сдавливает вам горло!')
    check('You pinch his left ear with your right hand!',
          'Вы правой рукой щиплете его за левое ухо!')
    check('The goblin pinches your right ear with her left hand!',
          'Гоблин левой рукой щиплет вас за правое ухо!')


def latches(check):
    check('You bite the goblin in the left hand and latch on firmly!',
          'Вы кусаете гоблина за левую кисть и не отпускаете!')
    check('The goblin bites you in the right hand and latches on firmly!',
          'Гоблин кусает вас за правую кисть и не отпускает!')
    check('You bite the goblin in the right hand, tearing the muscle and you latch on firmly!',
          'Вы кусаете гоблина за правую кисть, надрывая мышцу, и не отпускаете!')
    check('The goblin bites you in the left hand, bruising the muscle and the goblin latches on firmly!',
          'Гоблин кусает вас за левую кисть, ушибая мышцу, и не отпускает!')
    check('Вы кусаете Дварф 1 in the правое ухо and крепко вцепляетесь!',
          'Вы кусаете дварфа 1 за правое ухо и не отпускаете!')
    check('Дварф 2 кусает Дварф 1 in the левое ухо and крепко вцепляется!',
          'Дварф 2 кусает дварфа 1 за левое ухо и не отпускает!')
    check("Your left ear is ripped away and remains in the goblin's mouth!",
          'Ваше левое ухо отрывается и остаётся у гоблина во рту!')
    check("The goblin's right ear is ripped away and remains in your mouth!",
          'Правое ухо гоблина отрывается и остаётся у вас во рту!')
    check('His left hand is ripped away and remains in her mouth!',
          'Его левая кисть отрывается и остаётся у неё во рту!')
    check('Your right hand is ripped away and remains in its mouth!',
          'Ваша правая кисть отрывается и остаётся у него во рту!')
    check("Дварф 1's правое ухо отрывается и остаётся в Дварф 2's рот!",
          'Правое ухо дварфа 1 отрывается и остаётся у дварфа 2 во рту!')
    check("The dwarf 1's first finger, left hand is ripped away and remains in the goblin 2's mouth!",
          'Первый палец левой кисти дварфа 1 отрывается и остаётся у гоблина 2 во рту!')


def torn_grips(check):
    # Real adjacent events from Arena8114R:204-205 and the same two
    # constructions from Arena9114R:178 and :259.
    check("The второй палец, правая кисть is ripped away and remains in Человек 2's grip!",
          'Второй палец правой кисти отрывается и остаётся у человека 2 в руках!')
    check("Человек 2 lets the Гоблин 1's второй палец, правая кисть drop away as He атакует.",
          'Человек 2 отпускает второй палец правой кисти гоблина 1 и атакует.')
    check("The пятый палец ноги, левая ступня is ripped away and remains in Гоблин 1's grip!",
          'Пятый палец левой ступни отрывается и остаётся у гоблина 1 в руках!')
    check("Гоблин 1 lets the Дварф 1's пятый палец ноги, левая ступня drop away as She атакует.",
          'Гоблин 1 отпускает пятый палец левой ступни дварфа 1 и атакует.')
    check("The goblin's first finger, left hand is ripped away and remains in your grip!",
          'Первый палец левой кисти гоблина отрывается и остаётся у вас в руках!')
    check("Your second toe, right foot is ripped away and remains in the dwarf 2's grip!",
          'Ваш второй палец правой ступни отрывается и остаётся у дварфа 2 в руках!')
    check("Your left ear is ripped away and remains in her grip!",
          'Ваше левое ухо отрывается и остаётся у неё в руках!')
    check('His right ear is ripped away and remains in their grip!',
          'Его правое ухо отрывается и остаётся у них в руках!')
    check("The goblin 1's left hand отрывается и остаётся в Дварф 2's хватку!",
          'Левая кисть гоблина 1 отрывается и остаётся у дварфа 2 в руках!')
    check('Your right hand отрывается и остаётся в his хватке!',
          'Ваша правая кисть отрывается и остаётся у него в руках!')
    check("You let the goblin's first finger, left hand drop away as you attack.",
          'Вы отпускаете первый палец левой кисти гоблина и атакуете.')
    check('The goblin lets your second toe, right foot drop away as it attacks.',
          'Гоблин отпускает ваш второй палец правой ступни и атакует.')
    check('You let the +iron spear+ drop away as you attack!',
          'Вы выпускаете из рук +железное копьё+ и атакуете!')
    check('The dwarf 1 lets his *iron shield* drop away as he attacks!',
          'Дварф 1 выпускает из рук *железный щит* и атакует!')
    check('They let their iron swords drop away as they attack!',
          'Они выпускают из рук железные мечи и атакуют!')
    check('You let your iron shield drop away as you attack the goblin 2!',
          'Вы выпускаете из рук железный щит и атакуете гоблина 2!')
    check('The goblin lets her *iron mace* drop away as she attacks you!',
          'Гоблин выпускает из рук *железную булаву* и атакует вас!')
    check('You let your iron shield drop away as the goblin 2 attacks the dwarf 1!',
          'Вы выпускаете из рук железный щит, пока гоблин 2 атакует дварфа 1!')
    check('The goblin 1 lets his iron shield drop away as the goblin 2 attacks!',
          'Гоблин 1 выпускает из рук железный щит, пока гоблин 2 атакует!')
    check("Вы позволяете Дварф 2's левая кисть соскользнуть, пока вы атакуете!",
          'Вы отпускаете левую кисть дварфа 2 и атакуете!')
    check("Дварф 2 позволяет Гоблин 1's правое запястье соскользнуть, пока Он атакует!",
          'Дварф 2 отпускает правое запястье гоблина 1 и атакует!')
    check('You let the +iron spear+ drop away as you attack the генерал Зулбан Кибурмим!',
          'Вы выпускаете из рук +железное копьё+ и атакуете генерала (Зулбан Кибурмим)!',
          'Вы выпускаете из рук +железное копьё+ и атакуете Зулбан Кибурмим!')
    check("The генерал Зулбан Кибурмим lets the dwarf 1's left hand drop away as he attacks you!",
          'Генерал (Зулбан Кибурмим) отпускает левую кисть дварфа 1 и атакует вас!')


def transfers(check):
    check('You let go of the iron spear!', 'Вы выпускаете из рук железное копьё!')
    check('The goblin lets go of your *iron sword*!', 'Гоблин выпускает из рук ваш *железный меч*!')
    check("You let the +iron spear+ drop away as you grab the goblin's left wrist with your right hand!",
          'Вы выпускаете из рук +железное копьё+ и правой рукой хватаете гоблина за левое запястье!')
    check('The goblin lets his *iron shield* drop away as he grabs your right hand with his left hand!',
          'Гоблин выпускает из рук *железный щит* и левой рукой хватает вас за правую кисть!')
    check('You let your *iron sword* drop away as you push the goblin away!',
          'Вы выпускаете из рук *железный меч* и отталкиваете гоблина!')
    check('The goblin lets your left hand drop away as he grabs your right wrist!',
          'Гоблин отпускает вашу левую кисть и хватает вас за правое запястье!')
    check("You let the goblin's left hand drop away as you grab his right wrist!",
          'Вы отпускаете левую кисть гоблина и хватаете его за правое запястье!')
    check('The goblin lets the iron sword drop away as it pushes you away!',
          'Гоблин выпускает из рук железный меч и отталкивает вас!')
    check("You let the iron sword drop away as the dwarf grabs the goblin's right hand!",
          'Вы выпускаете из рук железный меч, пока дварф хватает гоблина за правую кисть!')
    check("Дварф 1 позволяет железо копьё соскользнуть, пока Дварф 1 хватает Дварф 2's правая кисть!",
          'Дварф 1 выпускает из рук железное копьё и хватает дварфа 2 за правую кисть!')
    check("Вы позволяете медь щит соскользнуть, пока вы хватаете Дварф 2's левая кисть!",
          'Вы выпускаете из рук медный щит и хватаете дварфа 2 за левую кисть!')
    check('You take the goblin down!', 'Вы валите гоблина на землю!')
    check('The goblin takes you down!', 'Гоблин валит вас на землю!')
    check('You throw the goblin to the ground!', 'Вы бросаете гоблина на землю!')
    check('The goblin throws you to the ground!', 'Гоблин бросает вас на землю!')
    check('You grab the goblin by the right wrist and pull him to the ground!',
          'Вы хватаете гоблина за правое запястье и валите его на землю!')
    check('The goblin grabs your left hand with his right hand and pulls you to the ground!',
          'Гоблин правой рукой хватает вас за левую кисть и валит вас на землю!')
    check('You try to grab the goblin by the right wrist and pull him to the ground!',
          'Вы пытаетесь схватить гоблина за правое запястье и повалить его на землю!')
    check('The goblin fails to grab your left hand and pull you to the ground!',
          'Гоблину не удаётся схватить вас за левую кисть и повалить вас на землю!')
    check('The goblin lets his iron shield drop away as the goblin 2 grabs your left wrist!',
          'Гоблин выпускает из рук железный щит, пока гоблин 2 хватает вас за левое запястье!')
    check('The goblin 1 lets his iron shield drop away as the goblin 2 grabs your left wrist!',
          'Гоблин 1 выпускает из рук железный щит, пока гоблин 2 хватает вас за левое запястье!')


def pushes(check):
    check('You push the goblin away!', 'Вы отталкиваете гоблина!')
    check('The goblin pushes you away!', 'Гоблин отталкивает вас!')
    check('You push the goblin away with your right hand!', 'Вы отталкиваете гоблина правой рукой!')
    check('The goblin pushes you away with his left hand!', 'Гоблин отталкивает вас левой рукой!')
    check('You push the goblin with your left hand!', 'Вы толкаете гоблина левой рукой!')
    check('The goblin pushes you with her right hand!', 'Гоблин толкает вас правой рукой!')
    check('You push the goblin in the upper body with your right hand!',
          'Вы толкаете гоблина правой рукой в верхнюю часть тела!')
    check('The goblin pushes you in the upper body with his left hand!',
          'Гоблин толкает вас левой рукой в верхнюю часть тела!')
    check('You push the goblin down!', 'Вы толчком сбиваете гоблина с ног!')
    check('The goblin pushes you to the ground!', 'Гоблин толчком сбивает вас с ног!')
    check('You push the goblin!', 'Вы толкаете гоблина!')
    check('The goblin pushes you!', 'Гоблин толкает вас!')
    check('You push the goblin 2 away with your *iron shield*!',
          'Вы отталкиваете гоблина 2 *железным щитом*!')
    check("Дварф 1 толкает Дварф 2 with Дварф 1's правая кисть!",
          'Дварф 1 толкает дварфа 2 правой рукой!')
    check('Вы толкаете Дварф 1 прочь with your левая кисть!', 'Вы отталкиваете дварфа 1 левой рукой!')
    check("You push the goblin's +iron spear+ away!", 'Вы отталкиваете +железное копьё+ гоблина!')
    check('The goblin pushes your *iron sword* away!', 'Гоблин отталкивает ваш *железный меч*!')
    check('They push you away!', 'Они отталкивают вас!')


def attempted_moves(check):
    check("You try to lock the goblin's left wrist with your right hand!",
          'Вы пытаетесь правой рукой заломить гоблину левое запястье!')
    check('The goblin fails to lock your right wrist with his left hand.',
          'Гоблину не удаётся левой рукой заломить вам правое запястье.')
    check('You try to take the goblin down by the left hand!',
          'Вы пытаетесь повалить гоблина на землю, схватив за левую кисть!')
    check('The goblin tries to take you down by the right wrist!',
          'Гоблин пытается повалить вас на землю, схватив за правое запястье!')
    check('You try to throw the goblin by the right hand!',
          'Вы пытаетесь бросить гоблина, схватив за правую кисть!')
    check('The goblin fails to throw you by the left wrist!',
          'Гоблину не удаётся бросить вас, схватив за левое запястье!')
    check('You try to push the goblin away!', 'Вы пытаетесь оттолкнуть гоблина!')
    check('The goblin tries to push you down!', 'Гоблин пытается толчком сбить вас с ног!')
    check('You fail to push the goblin!', 'Вам не удаётся толкнуть гоблина!')
    check('The goblin tries to shake you around by the left arm!',
          'Гоблин пытается встряхнуть вас, схватив за левую руку!')
    check("You try to catch the goblin's left hand!", 'Вы пытаетесь перехватить левую кисть гоблина!')
    check('The goblin cannot catch your right fist!', 'Гоблин не может перехватить ваш правый кулак!')
    check("You try to place a chokehold on the goblin's throat with your left arm!",
          'Вы пытаетесь взять гоблина в удушающий захват, сжимая горло левой рукой!')
    check('The goblin fails to strangle your throat!', 'Гоблину не удаётся сдавить вам горло!')
    check('You try to pinch his left ear!', 'Вы пытаетесь ущипнуть его за левое ухо!')
    check('The goblin tries to bend your left arm!', 'Гоблин пытается вывернуть вам левую руку!')
    check("You try to break the goblin's right wrist!", 'Вы пытаетесь сломать гоблину правое запястье!')
    check('The goblin breaks your right wrist with his left hand!',
          'Гоблин левой рукой ломает вам правое запястье!')
    check("You break the goblin's *iron sword*!", 'Вы ломаете *железный меч* гоблина!')
    check('The goblin breaks your +iron spear+!', 'Гоблин ломает ваше +железное копьё+!')
    check('You wrestle with the goblin!', 'Вы боретесь с гоблином!')
    check('The goblin wrestles with you!', 'Гоблин борется с вами!')
    check('You try to wrestle with the guard!', 'Вы пытаетесь вступить в борьбу со стражником!')
    check('The goblin fails to wrestle with you!', 'Гоблину не удаётся вступить в борьбу с вами!')


def joint_moves(check):
    check("You gouge the goblin's left eye with your right hand!",
          'Вы правой рукой выдавливаете гоблину левый глаз!')
    check('The goblin gouges your right eye with his left hand!',
          'Гоблин левой рукой выдавливает вам правый глаз!')
    check('You gouge the goblin in the left eye with your right hand!',
          'Вы правой рукой выдавливаете гоблину левый глаз!')
    check('The goblin gouges you in the right eye with his left hand!',
          'Гоблин левой рукой выдавливает вам правый глаз!')
    check("Дварф 2 выдавливает Дварф 1's левый глаз with Дварф 2's правая кисть!",
          'Дварф 2 правой рукой выдавливает дварфу 1 левый глаз!')
    check("Вы выдавливаете the goblin's правый глаз with your левая кисть!",
          'Вы левой рукой выдавливаете гоблину правый глаз!')
    check("Вы проводите болевой приём the goblin's right wrist with your left hand!",
          'Вы левой рукой заламываете гоблину правое запястье!')
    check("Дварф 2 проводит болевой приём your левое запястье with Дварф 2's правая кисть!",
          'Дварф 2 правой рукой заламывает вам левое запястье!')
    check("You place a choke hold on the goblin's throat with your left arm!",
          'Вы берёте гоблина в удушающий захват, сжимая горло левой рукой!')
    check('The goblin places a choke hold on your neck with his right hand!',
          'Гоблин берёт вас в удушающий захват, сжимая шею правой рукой!')


def grips(check):
    check("You struggle in vain against the grip of the goblin's right hand on your left wrist!",
          'Вы безуспешно пытаетесь вырваться. Гоблин правой рукой держит вас за левое запястье!')
    check('The goblin struggles against the grip of your right hand on his left wrist.',
          'Гоблин пытается вырваться. Вы правой рукой держите гоблина за левое запястье.')
    check("Дварф 2 struggles безуспешно пытаясь вырваться из хватки Дварф 1's левое плечо on Дварф 2's горло.",
          'Дварф 2 безуспешно пытается вырваться. Дварф 1 левым плечом держит дварфа 2 за горло.')
    check("You are unable to break the grip of the goblin's right hand on your left wrist!",
          'Вы не можете вырваться. Гоблин правой рукой держит вас за левое запястье!')
    check('The goblin is unable to break the grip of your right hand on her left wrist!',
          'Гоблин не может вырваться. Вы правой рукой держите гоблина за левое запястье!')
    check("The goblin is unable to break the grip of the dwarf's right hand on the goblin's left wrist!",
          'Гоблин не может вырваться. Дварф правой рукой держит гоблина за левое запястье!')
    check("You break the grip of the goblin's right hand on your left wrist!",
          'Вы высвобождаете левое запястье из захвата гоблина (правая кисть)!')
    check('The goblin breaks the grip of your right hand from his left wrist!',
          'Гоблин высвобождает левое запястье из вашего захвата (правая кисть)!')
    check("You break the grip of the goblin's left hand on the dwarf's right wrist!",
          'Вы высвобождаете правое запястье дварфа из захвата гоблина (левая кисть)!')
    check("You adjust the grip of your left hand on the goblin's right wrist.",
          'Вы меняете захват правого запястья гоблина левой рукой.')
    check('The goblin adjusts the grip of her right hand on your left wrist.',
          'Гоблин меняет захват вашего левого запястья правой рукой.')
    check("The goblin adjusts the grip of the goblin's right hand on the dwarf's left wrist.",
          'Гоблин меняет захват левого запястья дварфа правой рукой.')
    check("You release the grip of your left hand on the goblin's right wrist.",
          'Вы снимаете захват левой рукой с правого запястья гоблина.')
    check('The goblin releases the grip of his right hand on your left wrist.',
          'Гоблин снимает захват правой рукой с вашего левого запястья.')
    check("You release the joint lock of your left forearm on the goblin's right wrist.",
          'Вы снимаете болевой захват левым предплечьем с правого запястья гоблина.')
    check('The goblin breaks the joint lock of your left forearm on his right wrist!',
          'Гоблин высвобождает правое запястье из вашего болевого захвата (левое предплечье)!')
    check("You break the choke hold of the goblin's right arm on your throat!",
          'Вы высвобождаете горло из удушающего захвата гоблина (правая рука)!')
    check('The goblin releases the choke hold of his left arm on your throat.',
          'Гоблин снимает удушающий захват левой рукой с вашего горла.')
    check("You loosen the grip of your right hand on the goblin's left wrist.",
          'Вы ослабляете захват левого запястья гоблина правой рукой.')
    check('The goblin loosens the grip of her left hand on your right wrist.',
          'Гоблин ослабляет захват вашего правого запястья левой рукой.')


def lost_grips(check):
    check('You lose your grip!', 'Вы теряете хватку!')
    check('The goblin loses his grip!', 'Гоблин теряет хватку!')
    check('The goblin loses her grip.', 'Гоблин теряет хватку.')
    check('They lose their grip!', 'Они теряют хватку!')
    check('You lose your grip on the goblin!', 'Вам не удаётся удержать гоблина!')
    check('The goblin loses its grip on you!', 'Гоблину не удаётся удержать вас!')
    check("You lose your grip on the goblin's right hand!",
          'Вам не удаётся удержать гоблина за правую кисть!')
    check('The goblin loses his grip on your left wrist!',
          'Гоблину не удаётся удержать вас за левое запястье!')
    check("You lose the grip of your right hand on the goblin's left wrist!",
          'Вам не удаётся удержать гоблина правой рукой за левое запястье!')
    check('The goblin loses the grip of her left hand on your right wrist!',
          'Гоблину не удаётся удержать вас левой рукой за правое запястье!')
    check("Дварф 2 теряет хватку Дварф 2's правая кисть on Дварф 1's левое запястье!",
          'Дварфу 2 не удаётся удержать дварфа 1 правой рукой за левое запястье!')
    check('You lose your grip on the +iron spear+!', 'Вы выпускаете из рук +железное копьё+!')
    check('The goblin loses its grip on your *iron sword*!', 'Гоблин выпускает из рук ваш *железный меч*!')
    check("You lose your grip on the goblin's *iron sword*!",
          'Вы выпускаете из рук *железный меч* гоблина!')
    check("You let go of the goblin's left wrist!", 'Вы отпускаете левое запястье гоблина!')
    check('The goblin lets go of your right hand.', 'Гоблин отпускает вашу правую кисть.')
    check("You release the goblin's left hand!", 'Вы отпускаете левую кисть гоблина!')
    check('The goblin releases your left wrist!', 'Гоблин отпускает ваше левое запястье!')
    check("You let go of your grip on the goblin's left hand!", 'Вы снимаете захват с левой кисти гоблина!')
    check('The goblin lets go of his grip on your throat!', 'Гоблин снимает захват с вашего горла!')


def holder_limbs(check):
    check("You are unable to break the grip of the goblin's right hand!",
          'Вы не можете вырваться из захвата гоблина (правая кисть)!')
    check("The goblin is unable to break the grip of the dwarf's left hand!",
          'Гоблин не может вырваться из захвата дварфа (левая кисть)!')
    for source, result in (
        ('You break', 'Вы вырываетесь'),
        ('You try to break', 'Вы пытаетесь вырваться'),
        ('You fail to break', 'Вам не удаётся вырваться'),
        ('You struggle in vain against', 'Вы безуспешно пытаетесь вырваться'),
        ('They break', 'Они вырываются'),
    ):
        check(source + " the grip of the goblin's right hand!", result + ' из захвата гоблина (правая кисть)!')
    for source, result in (
        ('The goblin breaks', 'Гоблин вырывается'),
        ('The goblin tries to break', 'Гоблин пытается вырваться'),
        ('The goblin fails to break', 'Гоблину не удаётся вырваться'),
        ('The goblin struggles in vain against', 'Гоблин безуспешно пытается вырваться'),
    ):
        check(source + ' the grip of your left hand!', result + ' из вашего захвата (левая кисть)!')
    check("The goblin breaks the grip of the dwarf's wrist!", 'Гоблин вырывается из захвата дварфа (запястье)!')
    check("They break the grip of the goblin's teeth!", 'Они вырываются из захвата гоблина (зубы)!')
    check("You break the grip of the dog 2's teeth!", 'Вы вырываетесь из захвата собаки 2 (зубы)!')
    check("The dwarf tries to break the joint lock of the goblin 7's left hand.",
          'Дварф пытается вырваться из болевого захвата гоблина 7 (левая кисть).')
    check('You struggle against the choke hold of his left arm.',
          'Вы пытаетесь вырваться из его удушающего захвата (левая рука).')
    check('The goblin struggles against the grip of your right hand.',
          'Гоблин пытается вырваться из вашего захвата (правая кисть).')
    check('The dwarf fails to break the joint lock of her left hand.',
          'Дварфу не удаётся вырваться из её болевого захвата (левая кисть).')
    check('You cannot break the grip of her right hand!',
          'Вы не можете вырваться из её захвата (правая кисть)!')
    check("The goblin is unable to break the grip of the dwarf 2's right hand.",
          'Гоблин не может вырваться из захвата дварфа 2 (правая кисть).')
    check("You break the goblin's right hand!", 'Вы ломаете гоблину правую кисть!')
    check('The goblin breaks your left hand!', 'Гоблин ломает вам левую кисть!')


def embedded_locations(check):
    for source, yours, target in (
        ('left eye', 'в вашем левом глазу', 'в левом глазу'),
        ('right eye', 'в вашем правом глазу', 'в правом глазу'),
        ('eye', 'в вашем глазу', 'в глазу'),
        ('second eye', 'в вашем втором глазу', 'во втором глазу'),
        ('mouth', 'в вашем рту', 'во рту'),
        ('nose', 'в вашем носу', 'в носу'),
        ('forehead', 'в вашем лбу', 'во лбу'),
        ('second finger', 'в вашем втором пальце', 'во втором пальце'),
        ('second finger, right hand', 'в вашем втором пальце правой кисти', 'во втором пальце правой кисти'),
        ('second toe, left foot', 'в вашем втором пальце левой ступни', 'во втором пальце левой ступни'),
        ('third finger, left hand', 'в вашем третьем пальце левой кисти', 'в третьем пальце левой кисти'),
        ('third toe, right foot', 'в вашем третьем пальце правой ступни', 'в третьем пальце правой ступни'),
        ('left ear', 'в вашем левом ухе', 'в левом ухе'),
        ('right arm', 'в вашей правой руке', 'в правой руке'),
    ):
        check('The iron bolt remains stuck in your ' + source + '!',
              'Железный болт по-прежнему торчит ' + yours + '!')
        check("The iron bolt remains stuck in the goblin 7's " + source + '!',
              'Железный болт по-прежнему торчит ' + target + ' гоблина 7!')
        check('You pull on the embedded iron bolt in your ' + source + '!',
              'Вы тянете за застрявший ' + target + ' железный болт!')
        check("The goblin pulls on the embedded iron bolt in the dwarf 2's " + source + '!',
              'Гоблин тянет за застрявший ' + target + ' дварфа 2 железный болт!')
    check('The iron bolt remains stuck in her right eye!', 'Железный болт по-прежнему торчит в её правом глазу!')
    check('The iron bolt remains stuck in his nose!', 'Железный болт по-прежнему торчит в его носу!')
    check('The iron bolt remains stuck in its mouth!', 'Железный болт по-прежнему торчит в его рту!')
    check("The iron bolt is torn from the dwarf 2's second finger, right hand!",
          'Железный болт вырывают из второго пальца правой кисти дварфа 2!')
    check('You pull the embedded iron bolt out of your right eye!',
          'Вы вытаскиваете застрявший железный болт из правого глаза!')
    check('You pull on the embedded iron bolt in the mouth!', 'Вы тянете за застрявший во рту железный болт!')
    check('Железо болт по-прежнему застревает у вас в левый глаз!',
          'Железный болт по-прежнему торчит в вашем левом глазу!')
    check('Железо болт по-прежнему застревает в второй палец, правая кисть!',
          'Железный болт по-прежнему торчит во втором пальце правой кисти!')


def still_stuck(check):
    check('The iron dagger remains stuck in your left hand!',
          'Железный кинжал по-прежнему торчит в вашей левой кисти!')
    check("The iron spear remains stuck in the goblin's right wrist!",
          'Железное копьё по-прежнему торчит в правом запястье гоблина!')
    check('The iron bolt remains stuck in his left arm.', 'Железный болт по-прежнему торчит в его левой руке.')
    check('The steel arrow remains stuck in her right shoulder.',
          'Стальная стрела по-прежнему торчит в её правом плечевом суставе.')
    check('Your iron spear remains stuck in their left leg.', 'Ваше железное копьё по-прежнему торчит в их левой ноге.')
    check('The iron bolt remains stuck in the wound!', 'Железный болт по-прежнему торчит в ране!')
    check('The iron spear remains stuck in your wound!', 'Железное копьё по-прежнему торчит в вашей ране!')
    check("The dwarf 1's iron spear remains stuck in the goblin 2's left hand!",
          'Железное копьё дварфа 1 по-прежнему торчит в левой кисти гоблина 2!')
    check("The +iron bolts+ [13] remains stuck in the goblin 1's left hand!",
          '+железные болты+ [13] по-прежнему торчат в левой кисти гоблина 1!')
    check('The *steel arrows* [7] remain stuck in your right arm!',
          '*стальные стрелы* [7] по-прежнему торчат в вашей правой руке!')
    check('The xiron daggerx remains stuck in your left forearm!',
          'xжелезный кинжалx по-прежнему торчит в вашем левом предплечье!')
    check('The iron sword is torn from your left hand!', 'Железный меч вырывают из вашей левой кисти!')
    check("The iron spear is torn from the goblin's right hand!",
          'Железное копьё вырывают из правой кисти гоблина!')
    check('The steel arrow is torn from her shoulder.', 'Стальную стрелу вырывают из её плечевого сустава.')
    check('The *iron bolts* [13] are torn from his right hand!', '*железные болты* [13] вырывают из его правой кисти!')
    check("The +iron dagger+ is torn from the dwarf 2's right wrist!",
          '+железный кинжал+ вырывают из правого запястья дварфа 2!')
    check("The iron spear remains stuck in the королева-консорт Тикут Ликотэстил's left arm!",
          'Железное копьё по-прежнему торчит в левой руке супруги короля (Тикут Ликотэстил)!')
    check('The iron spear по-прежнему застревает у вас в правая кисть!',
          'Железное копьё по-прежнему торчит в вашей правой кисти!')
    check("The железо болт по-прежнему застревает в Дварф 2's левая кисть!",
          'Железный болт по-прежнему торчит в левой кисти дварфа 2!')
    check('The железное копьё вырван из вашей руки левая кисть!',
          'Железное копьё вырывают из вашей левой кисти!')
    check('The iron sword вырван из вашей руки правое запястье!',
          'Железный меч вырывают из вашего правого запястья!')


def native_states(check):
    native = {
        'Дварф 1 замерзаете на смерть!': 'Дварф 1 замерзает насмерть!',
        'Гоблин 7 сгораете насмерть!': 'Гоблин 7 погибает в огне!',
        'Волк 2 поражён огненным шаром!': 'Огненный шар попадает в волка 2!',
        'Она замораживаетесь!': 'Она замерзает!',
        'Дварф 2 покрываетесь пузырями!': 'Дварф 2 покрывается волдырями!',
        'Парящие потроха 2 запутывается в незаметной паутине.':
            'Парящие потроха 2 запутываются в незаметной паутине.',
        'Дварф 1 вмерзаете!': 'Дварф 1 промерзает насквозь!',
        'Гоблин 1 сгораете заживо!': 'Гоблин 1 сгорает заживо!',
        'Гоблин 1 сгораете!': 'Гоблин 1 сгорает дотла!',
    }
    for source, expected in native.items():
        check(source, expected)
        assert not any(c.isascii() and c.isalpha() for c in source)


def native_possession(check):
    check('Гоблин 7 завладевает предметом *железо кинжал*!', 'Гоблин 7 завладевает *железным кинжалом*!')
    check('Дварф 2 удерживает предмет железо стрела.', 'Дварф 2 удерживает железную стрелу.')
    check('Теперь у вас в руках железо кинжал!', 'Вы завладеваете железным кинжалом!')
    check('У вас в руках по-прежнему железо стрела!', 'Вы удерживаете железную стрелу!')
    check('Вы теряете предмет — железо кинжал!', 'Вы теряете железный кинжал!')
    check('Вы теряете предмет — железо болты [13]!', 'Вы теряете железные болты [13]!')
    check('Вы теряете предмет — железная стрела!', 'Вы теряете железную стрелу!')
    check('Железное копьё по-прежнему застревает у вас в левая кисть!',
          'Железное копьё по-прежнему торчит в вашей левой кисти!')
    check('Железо болты [13] по-прежнему застревает в левая кисть!',
          'Железные болты [13] по-прежнему торчат в левой кисти!')
    check('Железное копьё вырван из вашей руки левая кисть!', 'Железное копьё вырывают из вашей левой кисти!')
    check('Железо стрела вырван из вашей руки правое запястье!', 'Железную стрелу вырывают из вашего правого запястья!')
    check('Железный кинжал по-прежнему застревает в ране!', 'Железный кинжал по-прежнему торчит в ране!')
    check('Гоблин 1 удерживает предмет +железо болты+ [7]!', 'Гоблин 1 удерживает +железные болты+ [7]!')
    check('Дварф 3 завладевает предметом {сталь стрела}!', 'Дварф 3 завладевает {стальной стрелой}!')
    check('Парящие потроха 2 удерживает предмет железо арбалет.', 'Парящие потроха 2 удерживают железный арбалет.')
    check('Теперь у вас в руках железное копьё!', 'Теперь у вас в руках железное копьё!')
    check('У вас в руках по-прежнему железная стрела!', 'У вас в руках по-прежнему железная стрела!')


def weapon_possession(check):
    # Both sides of a contested item, including existing gains.
    check('You maintain possession of the iron spear!', 'Вы удерживаете железное копьё!')
    check('The goblin maintains possession of the iron sword!', 'Гоблин удерживает железный меч!')
    check('They maintain possession of the *steel arrow*!', 'Они удерживают *стальную стрелу*!')
    check('The dwarf 1 maintains possession of your *iron battle axe*!',
          'Дварф 1 удерживает ваш *железный боевой топор*!')
    check("You maintain possession of the goblin 7's {iron spear}!",
          'Вы удерживаете {железное копьё} гоблина 7!')
    check('The dwarf maintains possession of her iron shield.', 'Дварф удерживает её железный щит.')
    check('You maintain possession of your iron crossbow!', 'Вы удерживаете свой железный арбалет!')
    check('The floating guts 1 maintains possession of the iron spear!',
          'Парящие потроха 1 удерживают железное копьё!')
    check('The королева-консорт Тикут Ликотэстил maintains possession of the +iron bolts+ [12]!',
          'Супруга короля (Тикут Ликотэстил) удерживает +железные болты+ [12]!')
    check('You maintain possession of the *железо большой зубчатый диск*!',
          'Вы удерживаете *железный большой зубчатый диск*!')
    check("You've lost possession of the iron sword!", 'Вы теряете железный меч!')
    check("You've lost possession of the *steel arrows* [7]!", 'Вы теряете *стальные стрелы* [7]!')
    check('You have lost possession of the iron spear!', 'Вы теряете железное копьё!')
    check('The dwarf 2 has lost possession of the iron shield!', 'Дварф 2 теряет железный щит!')
    check('The dwarf loses possession of the iron spear.', 'Дварф теряет железное копьё.')
    check('The wolf 5 loses possession of your iron dagger!', 'Волк 5 теряет ваш железный кинжал!')
    check('They have lost possession of the iron crossbow!', 'Они теряют железный арбалет!')
    check("You've lost possession of the dwarf's xiron daggerx!", 'Вы теряете xжелезный кинжалx дварфа!')
    check('You gain possession of the *iron sword*!', 'Вы завладеваете *железным мечом*!')
    check('The goblin gains possession of the iron spear!', 'Гоблин завладевает железным копьём!')
    check('The goblin 2 завладевает предметом *железное копьё*!', 'Гоблин 2 завладевает *железным копьём*!')
    check('Теперь у вас в руках *iron battle axe*!', 'Вы завладеваете *железным боевым топором*!')
    check('The dwarf 3 удерживает предмет железная стрела.', 'Дварф 3 удерживает железную стрелу.')
    check('У вас в руках по-прежнему +iron spear+!', 'Вы удерживаете +железное копьё+!')
    check('Вы теряете предмет — iron bolts [11]!', 'Вы теряете железные болты [11]!')


def climbing_holds(check):
    # N03-2065/2066. A scenic handhold is not a wrestling opponent.
    for raw, noun, acc in (
        ('oak trunk', 'ствол дуба', 'ствол дуба'),
        ('oak branch', 'ветка дуба', 'ветку дуба'),
        ('birch tree', 'берёза', 'берёзу'),
        ('snow-covered birch branch', 'заснеженная ветка берёзы', 'заснеженную ветку берёзы'),
        ('granite wall', 'гранитная стена', 'гранитную стену'),
        ('snow-covered granite wall', 'заснеженная гранитная стена', 'заснеженную гранитную стену'),
        ('stone pillar', 'каменная колонна', 'каменную колонну'),
        ('ice wall', 'ледяная стена', 'ледяную стену'),
        ('oak pillar', 'колонна из дуба', 'колонну из дуба'),
        ('snow-covered oak trunk', 'заснеженный ствол дуба', 'заснеженный ствол дуба'),
        ('granite pillar', 'гранитная колонна', 'гранитную колонну'),
        ('apple tree', 'яблоня', 'яблоню'),
        ('maple tree', 'клён', 'клён'),
        ('cedar branch', 'ветка кедра', 'ветку кедра'),
        ('ice pillar', 'ледяная колонна', 'ледяную колонну'),
        ('willow trunk', 'ствол ивы', 'ствол ивы'),
    ):
        for label in ('the ' + raw, noun):
            check('You fail to grab ' + label + '!', 'Вам не удаётся ухватиться за ' + acc + '!')
            check('You grab ' + label + '.', 'Вы хватаетесь за ' + acc + '.')
    check('You grab the branch of the oak tree.', 'Вы хватаетесь за ветку дуба.')
    check('You fail to grab the branch of the oak tree!', 'Вам не удаётся ухватиться за ветку дуба!')
    check('You fail to grab the goblin!', 'Вам не удаётся схватить гоблина!')
    check('You fail to grab the +iron spear+!', 'Вам не удаётся схватить +железное копьё+!')
    check('You grab the goblin!', 'Вы хватаете гоблина!')
    check('You grab the goblin by the right wrist!', 'Вы хватаете гоблина за правое запястье!')
    check('The goblin grabs you by the left wrist!', 'Гоблин хватает вас за левое запястье!')


def named_holds(check):
    check('You are unable to break the grip of the dwarf 2!', 'Вам не удаётся вырваться. Вас держит дварф 2.')
    check('The wolf 1 is unable to break the grip of the goblin 7!',
          'Волк 1 не может вырваться. Захват удерживает гоблин 7!')
    check('The goblin 2 is unable to break the grip of the королева-консорт Тикут Ликотэстил!',
          'Гоблин 2 не может вырваться. Захват удерживает супруга короля (Тикут Ликотэстил)!')
    check('The dwarf 1 is unable to break the grip of the floating guts 2!',
          'Дварф 1 не может вырваться. Захват удерживают парящие потроха 2!')
    for original, grip in (('grip', 'захвата'), ('joint lock', 'болевого захвата'),
                           ('choke hold', 'удушающего захвата')):
        for start, action in (
                ('You break', 'Вы вырываетесь'),
                ('You try to break', 'Вы пытаетесь вырваться'),
                ('You fail to break', 'Вам не удаётся вырваться'),
                ('You struggle in vain against', 'Вы безуспешно пытаетесь вырваться'),
                ('You cannot break', 'Вы не можете вырваться'),
                ('They break', 'Они вырываются'),
                ('They struggle against', 'Они пытаются вырваться'),
        ):
            check(f'{start} the {original} of the goblin 7!', f'{action} из {grip} гоблина 7!')
        for start, action in (
                ('The goblin breaks', 'Гоблин вырывается'),
                ('The goblin tries to break', 'Гоблин пытается вырваться'),
                ('The goblin fails to break', 'Гоблину не удаётся вырваться'),
                ('The goblin struggles in vain against', 'Гоблин безуспешно пытается вырваться'),
                ('The goblin cannot break', 'Гоблин не может вырваться'),
        ):
            check(f'{start} the {original} of the dwarf 2.', f'{action} из {grip} дварфа 2.')
        check(f'The dwarf 2 breaks the {original} of the goblin 7!', f'Дварф 2 вырывается из {grip} гоблина 7!')
        check(f'The goblin breaks the {original} of you!', f'Гоблин вырывается из вашего {grip}!')
        check(f'You break the {original} of her!', f'Вы вырываетесь из её {grip}!')
        check(f'The dwarf 1 tries to break the {original} of them!', f'Дварф 1 пытается вырваться из их {grip}!')
    check('You are unable to break the grip of the dwarf!', 'Вам не удаётся вырваться. Вас держит дварф.')
    check('You are unable to break the grip of the wolf.', 'Вам не удаётся вырваться. Вас держит волк.')
    check('The wolf is unable to break the grip of the goblin.',
          'Волк не может вырваться. Захват удерживает гоблин.')
    check('The goblin is unable to break the grip of the wolf!',
          'Гоблин не может вырваться. Захват удерживает волк!')
    check('The goblin 7 is unable to break the joint lock of the dwarf 2!',
          'Гоблин 7 не может вырваться из болевого захвата дварфа 2!')
    check('You are unable to break the choke hold of the goblin 7!',
          'Вы не можете вырваться из удушающего захвата гоблина 7!')
    check('You try to break the grip of the королева-консорт Тикут Ликотэстил!',
          'Вы пытаетесь вырваться из захвата супруги короля (Тикут Ликотэстил)!',
          'Вы пытаетесь вырваться из захвата Тикут Ликотэстил!')
    check('The floating guts 1 is unable to break the grip of the dwarf 2.',
          'Парящие потроха 1 не могут вырваться. Захват удерживает дварф 2.')
    check('The dwarf 1 is unable to break the grip of the floating guts 2.',
          'Дварф 1 не может вырваться. Захват удерживают парящие потроха 2.')
    check('You break the grip of the goblin!', 'Вы вырываетесь из захвата гоблина!')
    check('The goblin is unable to break the grip of you!', 'Гоблин не может вырваться из вашего захвата!')


def grip_attempts(check):
    check('The goblin 7 is unable to break the grip!', 'Гоблин 7 не может вырваться из захвата!')
    check("You try to break the grip of the goblin's right hand on your left wrist.",
          'Вы пытаетесь вырваться. Гоблин правой рукой держит вас за левое запястье.')
    check('The goblin tries to break the grip of your right hand on her left wrist!',
          'Гоблин пытается вырваться. Вы правой рукой держите гоблина за левое запястье!')
    check("You are unable to break the joint lock of the goblin's right hand on your left wrist!",
          'Вы не можете вырваться из болевого захвата. Гоблин правой рукой держит вас за левое запястье!')
    check('The goblin tries to break the joint lock of your right hand on his left wrist.',
          'Гоблин пытается вырваться из болевого захвата. Вы правой рукой держите гоблина за левое запястье.')
    check("You struggle in vain against the choke hold of the goblin's right arm on your throat!",
          'Вы безуспешно пытаетесь вырваться из удушающего захвата. Гоблин правой рукой держит вас за горло!')
    check('The goblin struggles against the choke hold of your right forearm on his throat.',
          'Гоблин пытается вырваться из удушающего захвата. Вы правым предплечьем держите гоблина за горло.')
    check("You try to break the grip of the goblin's right hand on the dwarf's wrist.",
          'Вы пытаетесь освободить дварфа из захвата. Гоблин правой рукой держит дварфа за запястье.')
    check("The dwarf cannot break the grip of the goblin's left hand on your right wrist!",
          'Дварф не может освободить вас из захвата. Гоблин левой рукой держит вас за правое запястье!')
    check('You try to break the grip.', 'Вы пытаетесь вырваться из захвата.')
    check('The goblin tries to break the joint lock.', 'Гоблин пытается вырваться из болевого захвата.')
    check('You are unable to break the grip!', 'Вам не удаётся вырваться из захвата!')
    check('The goblin is unable to break the grip!', 'Гоблин не может вырваться из захвата!')
    check('You cannot break the joint lock!', 'Вы не можете вырваться из болевого захвата!')
    check('The goblin is unable to break the choke hold!', 'Гоблин не может вырваться из удушающего захвата!')
    check('You break the choke hold!', 'Вы вырываетесь из удушающего захвата!')
    check('The goblin breaks the grip!', 'Гоблин вырывается из захвата!')
    check("Вы меняете хватку your левая кисть on Дварф 2's правое запястье.",
          'Вы меняете захват правого запястья дварфа 2 левой рукой.')
    check("Дварф 2 ослабляет болевой захват Дварф 2's левая кисть on Дварф 1's правое запястье.",
          'Дварф 2 ослабляет болевой захват правого запястья дварфа 1 левой рукой.')


def defense(check):
    check('You block the attack with your iron shield!',
          'Вы блокируете удар железным щитом!')  # P1-04
    check('The goblin blocks the attack with his iron shield!',
          'Гоблин блокирует удар железным щитом!')
    check('You dodge the attack!', 'Вы уклоняетесь от удара!')  # P1-05
    check('The goblin dodges the attack!', 'Гоблин уклоняется от удара!')
    check("You dodge the goblin's attack!", 'Вы уклоняетесь от удара гоблина!')
    check('She dodges your attack!', 'Она уклоняется от вашего удара!')
    check('You parry her attack with your *iron spear*!',
          'Вы парируете её удар *железным копьём*!')
    check('She parries your attack with her +steel sword+!',
          'Она парирует ваш удар +стальным мечом+!')
    check('You block his blow with your copper buckler!',
          'Вы блокируете его удар медным баклером!')
    check('They block your attack with their shields!',
          'Они блокируют ваш удар щитами!')
    check('You attack the goblin, but he dodges!',
          'Вы атакуете гоблина, но он уклоняется!')
    check('The goblin attacks you, but you dodge!',
          'Гоблин атакует вас, но вы уклоняетесь!')


def opposed_defense(check):
    # L13214..L13226. The game calls a melee blow a "shot" too.
    check('The goblin strikes at you but the shot is blocked!',
          'Гоблин атакует вас, но вы блокируете удар!')
    check('You strike at the goblin but the shot is blocked!',
          'Вы атакуете, но гоблин блокирует удар!')
    check('The goblin strikes at you, but the shot is blocked with your +iron shield+!',
          'Гоблин атакует вас, но вы блокируете удар +железным щитом+!')
    check('You strike at the goblin but the shot is blocked by his copper buckler!',
          'Вы атакуете, но гоблин блокирует удар медным баклером!')
    check('The goblin strikes at you but the shot is just barely parried with your iron spear!',
          'Гоблин атакует вас, но вы едва парируете удар железным копьём!')
    check('You strike at the goblin but the shot is deftly parried by the iron sword!',
          'Вы атакуете, но гоблин ловко парирует удар железным мечом!')
    check('The генерал Зулбан Кибурмим наносит удар по you , но выстрел отражён with the медь щит!',
          'Генерал (Зулбан Кибурмим) атакует вас, но вы блокируете удар медным щитом!')
    check('Дварф 1 наносит удар по Гоблин 1 , но выстрел easily отражён by the железо боевой молот!',
          'Дварф 1 атакует, но гоблин 1 с лёгкостью парирует удар железным боевым молотом!')
    check('Человек 2 наносит удар по Человек 1 , но выстрел едва отражён by the железо короткий меч!',
          'Человек 2 атакует, но человек 1 едва парирует удар железным коротким мечом!')
    check('Эльф 1 наносит удар по Человек 2 , но выстрел без усилий отражён by the железо булава!',
          'Эльф 1 атакует, но человек 2 без труда парирует удар железной булавой!')
    check('You strike at the goblin but the shot is effortlessly parried by the iron mace!',
          'Вы атакуете, но гоблин без труда парирует удар железной булавой!')
    check('You strike at the генерал Зулбан Кибурмим but the shot is just barely parried by his {iron sword}!',
          'Вы атакуете, но генерал (Зулбан Кибурмим) едва парирует удар {железным мечом}!',
          'Вы атакуете, но Зулбан Кибурмим едва парирует удар {железным мечом}!')
    check('You deftly parry his attack with your iron sword!',
          'Вы ловко парируете его удар железным мечом!')
    check('The goblin just barely blocks your attack with his iron shield!',
          'Гоблин едва блокирует ваш удар железным щитом!')


def counters(check):
    check('The goblin attacks you but you block the attack with your iron shield!',
          'Гоблин атакует вас, но вы блокируете удар железным щитом!')
    check('You attack the goblin, but he blocks the attack with his iron shield!',
          'Вы атакуете гоблина, но он блокирует удар железным щитом!')
    check('They attack you, but you parry their blow with your +steel sword+!',
          'Они атакуют вас, но вы парируете их удар +стальным мечом+!')
    check('You attack the dwarf 2 but she easily parries your attack with her sword!',
          'Вы атакуете дварфа 2, но она с лёгкостью парирует ваш удар мечом!')
    check('You наносите удар по the goblin , но выстрел еле-еле парирован by his iron sword!',
          'Вы атакуете, но гоблин едва парирует удар железным мечом!')
    check('The goblin наносит удар по you , но выстрел с лёгкостью отражён with your медь щит!',
          'Гоблин атакует вас, но вы с лёгкостью блокируете удар медным щитом!')
    check('You block the flying iron bolt with your iron shield!',
          'Вы блокируете летящий железный болт железным щитом!')
    check('The goblin blocks the flying iron arrow with his copper shield!',
          'Гоблин блокирует летящую железную стрелу медным щитом!')
    check('You dodge the spinning *iron spear*!',
          'Вы уклоняетесь от вращающегося *железного копья*!')
    check('The goblin dodges the flying iron arrow!',
          'Гоблин уклоняется от летящей железной стрелы!')
    check('You parry the flying iron bolt with your iron sword!',
          'Вы парируете летящий железный болт железным мечом!')
    check('They parry the flying steel arrow with their shields!',
          'Они парируют летящую стальную стрелу щитами!')
    check('You bat The flying +iron arrow+ out of the air!',
          'Вы отбиваете +железную стрелу+ на лету!')
    check('The goblin narrowly bats the flying copper bolt out of the air!',
          'Гоблин едва отбивает медный болт на лету!')
    check('The flying iron bolt strikes at you but the shot is blocked!',
          'Вы блокируете летящий железный болт!')
    check('The flying iron arrow strikes at the goblin but the shot is just barely deflected by his iron shield!',
          'Гоблин едва отбивает летящую железную стрелу железным щитом!')


def distance(check):
    check('The goblin has moved out of range!',
          'Гоблин теперь вне досягаемости!')  # L13265
    check('You have moved out of range!', 'Вы теперь вне досягаемости!')
    check('They have moved out of range!', 'Они теперь вне досягаемости!')
    check('The goblin 2 has moved out of range!', 'Гоблин 2 теперь вне досягаемости!')
    check('You attack the goblin 2 but he dodges!',
          'Вы атакуете гоблина 2, но он уклоняется!')
    check('The goblin 2 attacks you but you dodge!',
          'Гоблин 2 атакует вас, но вы уклоняетесь!')
    check('The goblin 2 punches the dwarf 1 in the head with his right fist!',
          'Гоблин 2 бьёт дварфа 1 правым кулаком в голову!')
    check('The dwarf 1 punches the goblin 2 in the head with her left fist!',
          'Дварф 1 бьёт гоблина 2 левым кулаком в голову!')
    check('You miss him!', 'Вы промахиваетесь по нему!')
    check('You miss her!', 'Вы промахиваетесь по ней!')
    check('You miss them!', 'Вы промахиваетесь по ним!')
    check('He misses you!', 'Он не попадает в вас!')
    check('The goblin misses her!', 'Гоблин не попадает в неё!')


def charges(check):
    check('You charge at the goblin!', 'Вы бросаетесь на гоблина!')
    check('The goblin charges at you!', 'Гоблин бросается на вас!')
    check('They charge at him!', 'Они бросаются на него!')
    check('You charge at the генерал Зулбан Кибурмим!',
          'Вы бросаетесь на генерала (Зулбан Кибурмим)!', 'Вы бросаетесь на Зулбан Кибурмим!')
    check('Дварф 2 charges at Дварф 1!', 'Дварф 2 бросается на дварфа 1!')
    check('You collide with the dwarf!', 'Вы сталкиваетесь с дварфом!')
    check('The dwarf collides with you!', 'Дварф сталкивается с вами!')
    check('The goblin collides with her!', 'Гоблин сталкивается с ней!')
    check('They collide with the goblin!', 'Они сталкиваются с гоблином!')
    check('You leap at him!', 'Вы прыгаете на него!')
    check('The goblin leaps at you!', 'Гоблин прыгает на вас!')
    check('You bounce backward!', 'Вы отскакиваете назад!')
    check('The goblin bounces backward!', 'Гоблин отскакивает назад!')
    check('You are knocked over and tumble forward!', 'Вы падаете и кувырком катитесь вперёд!')
    check('The goblin is knocked over and tumbles forward!', 'Гоблин падает и кувырком катится вперёд!')
    check('You tangle together and tumble forward!', 'Вы сцепляетесь и падаете вперёд!')
    check('They tangle together and tumble forward!', 'Они сцепились и упали вперёд!')
    check('You tangle together and fall over!', 'Вы сцепляетесь и падаете!')
    check('They tangle together and fall over!', 'Они сцепились и упали!')
    check("You are surprised by the ferocity of the goblin's onslaught!",
          'Яростный натиск гоблина застаёт вас врасплох!')
    check('The goblin is surprised by the ferocity of your onslaught!',
          'Ваш яростный натиск застаёт гоблина врасплох!')
    check("Дварф 2 is застигнут врасплох яростью Дварф 1's натиска!",
          'Яростный натиск дварфа 1 застаёт дварфа 2 врасплох!')


def exchanges(check):
    check('You attack the goblin!', 'Вы атакуете гоблина!')
    check('The goblin attacks you!', 'Гоблин атакует вас!')
    check('You strike at her!', 'Вы пытаетесь ударить её!')
    check('He strikes at you!', 'Он пытается ударить вас!')
    check('You attack the dwarf with your *iron spear*!', 'Вы атакуете дварфа *железным копьём*!')
    check('The goblin attacks you with his iron sword!', 'Гоблин атакует вас железным мечом!')
    check('They attack the goblin with their iron spears!', 'Они атакуют гоблина железными копьями!')
    check('You strike at the goblin with your sword!', 'Вы пытаетесь ударить гоблина мечом!')
    check('The goblin strikes at you with his iron sword!', 'Гоблин пытается ударить вас железным мечом!')
    check('You attack the goblin with your iron sword but he jumps away!',
          'Вы атакуете гоблина железным мечом, но он отпрыгивает!')
    check('The goblin attacks you with his iron sword but you dodge!',
          'Гоблин атакует вас железным мечом, но вы уклоняетесь!')
    check('You attack the goblin with your +iron sword+, but he blocks the attack with his iron shield!',
          'Вы атакуете гоблина +железным мечом+, но он блокирует удар железным щитом!')
    check('The goblin attacks you with his iron mace, but you parry the attack with your sword!',
          'Гоблин атакует вас железной булавой, но вы парируете удар мечом!')
    check('You attack the goblin but he rolls away!', 'Вы атакуете гоблина, но он откатывается в сторону!')
    check('The goblin attacks you, but you roll away!', 'Гоблин атакует вас, но вы откатываетесь в сторону!')
    check('The goblin attacks the dwarf, but she scrambles away!', 'Гоблин атакует, но дварф отскакивает в сторону!')
    check('Гоблин 1 attacks Гоблин 2 but She jumps away!', 'Гоблин 1 атакует, но гоблин 2 отпрыгивает!')
    check('They attack him but he rolls away!', 'Они атакуют его, но он откатывается в сторону!')
    check('They attack you but you jump aside!', 'Они атакуют вас, но вы отпрыгиваете в сторону!')
    check('You jump aside!', 'Вы отпрыгиваете в сторону!')
    check('They jump aside!', 'Они отпрыгивают в сторону!')


def evasive_steps(check):
    # One unit with a grammatically plural name still has one number.
    for single, base, actor, player, plural in (
        ('dodges', 'dodge', 'уклоняется', 'уклоняетесь', 'уклоняются'),
        ('dodges away', 'dodge away', 'уклоняется', 'уклоняетесь', 'уклоняются'),
        ('rolls away', 'roll away', 'откатывается в сторону', 'откатываетесь в сторону', 'откатываются в сторону'),
        ('leaps away', 'leap away', 'отскакивает в сторону', 'отскакиваете в сторону', 'отскакивают в сторону'),
        ('jumps away', 'jump away', 'отпрыгивает', 'отпрыгиваете', 'отпрыгивают'),
        ('jumps aside', 'jump aside', 'отпрыгивает в сторону', 'отпрыгиваете в сторону', 'отпрыгивают в сторону'),
        ('moves away', 'move away', 'отходит в сторону', 'отходите в сторону', 'отходят в сторону'),
        ('scrambles away', 'scramble away', 'отскакивает в сторону', 'отскакиваете', 'отскакивают'),
    ):
        check('You ' + base + '!', 'Вы ' + player + '!')
        check('They ' + base + '!', 'Они ' + plural + '!')
        check('The dwarf 2 ' + single + '!', 'Дварф 2 ' + actor + '!')
        check('The floating guts 1 ' + single + '!', 'Парящие потроха 1 ' + plural + '!')
    check('The floating guts 1 jumps away from The spinning iron spear!',
          'Парящие потроха 1 отпрыгивают от вращающегося железного копья!')
    check('The floating guts 1 dodges from The spinning iron spear!',
          'Парящие потроха 1 уклоняются от вращающегося железного копья!')
    check('The dwarf 1 attacks the floating guts 2 but it dodges!',
          'Дварф 1 атакует, но парящие потроха 2 уклоняются!')
    check('The goblin attacks the floating guts 1 but it blocks!',
          'Гоблин атакует, но парящие потроха 1 блокируют удар!')
    check('You attack the goblin but he leaps away!', 'Вы атакуете гоблина, но он отскакивает в сторону!')
    check('The goblin attacks you but you leap away!', 'Гоблин атакует вас, но вы отскакиваете в сторону!')
    check('The goblin grabs you by the left wrist, but you leap away!',
          'Гоблин пытается схватить вас за левое запястье, но вы отскакиваете в сторону!')
    check('You grab the goblin by the right wrist, but he leaps away!',
          'Вы пытаетесь схватить гоблина за правое запястье, но он отскакивает в сторону!')
    check('The goblin jumps away!', 'Гоблин отпрыгивает!')
    check('Урист dodges.', 'Урист уклоняется.')


def named_replies(check):
    check('You attack the королева-консорт Тикут Ликотэстил but She jumps away!',
          'Вы атакуете супругу короля (Тикут Ликотэстил), но она отпрыгивает!',
          'Вы атакуете Тикут Ликотэстил, но она отпрыгивает!')
    check('You attack the генерал Зулбан Кибурмим but He jumps away!',
          'Вы атакуете генерала (Зулбан Кибурмим), но он отпрыгивает!',
          'Вы атакуете Зулбан Кибурмим, но он отпрыгивает!')
    check('You attack the goblin but the goblin jumps away!', 'Вы атакуете гоблина, но гоблин отпрыгивает!')
    check('The goblin attacks the dwarf but the dwarf jumps away!', 'Гоблин атакует дварфа, но дварф отпрыгивает!')
    check('The goblin attacks the dwarf, but you jump aside!',
          'Гоблин атакует дварфа, но вы отпрыгиваете в сторону!')
    check('The dwarf attacks the goblin but the goblin deftly dodges!',
          'Дварф атакует гоблина, но гоблин ловко уклоняется!')
    check('You attack the goblin but he just barely jumps away!',
          'Вы атакуете гоблина, но он едва отпрыгивает!')
    check('The goblin attacks you but you just barely dodge!', 'Гоблин атакует вас, но вы едва уклоняетесь!')
    check('You attack the goblin but he blocks!', 'Вы атакуете гоблина, но он блокирует удар!')
    check('The goblin attacks you but you block!', 'Гоблин атакует вас, но вы блокируете удар!')
    check('You attack the dwarf but he blocks with his iron shield!',
          'Вы атакуете дварфа, но он блокирует удар железным щитом!')
    check('The goblin attacks you but you block with your *iron shield*!',
          'Гоблин атакует вас, но вы блокируете удар *железным щитом*!')
    check('You attack the goblin but he parries with his *iron sword*!',
          'Вы атакуете гоблина, но он парирует удар *железным мечом*!')
    check('The goblin attacks you but you parry with your iron sword!',
          'Гоблин атакует вас, но вы парируете удар железным мечом!')
    check('You strike at the goblin with your sword, but the dwarf blocks with his +iron shield+!',
          'Вы пытаетесь ударить гоблина мечом, но дварф блокирует удар +железным щитом+!')
    check('The dwarf 1 attacks the goblin 2 but the dwarf 3 blocks with his iron shield!',
          'Дварф 1 атакует гоблина 2, но дварф 3 блокирует удар железным щитом!')
    check('The goblin attacks the dwarf but you parry with your *iron spear*!',
          'Гоблин атакует дварфа, но вы парируете удар *железным копьём*!')
    check('They attack the goblin 2 but the goblin 2 easily parries with her +iron sword+!',
          'Они атакуют гоблина 2, но гоблин 2 с лёгкостью парирует удар +железным мечом+!')
    check('You strike at the dwarf but the генерал Зулбан Кибурмим parries with his iron spear!',
          'Вы пытаетесь ударить дварфа, но генерал (Зулбан Кибурмим) парирует удар железным копьём!',
          'Вы пытаетесь ударить дварфа, но Зулбан Кибурмим парирует удар железным копьём!')
    check('The генерал Зулбан Кибурмим strikes at you but you deftly parry with your sword!',
          'Генерал (Зулбан Кибурмим) пытается ударить вас, но вы ловко парируете удар мечом!')


def named_fighters(check):
    check('You punch the dwarf Урист Молот in the head with your right fist!',
          'Вы бьёте дварфа (Урист Молот) правым кулаком в голову!',
          'Вы бьёте Урист Молот правым кулаком в голову!')
    check('The dwarf Урист Молот punches you in the head with his right fist!',
          'Дварф (Урист Молот) бьёт вас правым кулаком в голову!')
    check('The goblin Urist grabs your left hand with his right hand!',
          'Гоблин (Urist) правой рукой хватает вас за левую кисть!')
    check("You grab the goblin Urist's left hand with your right hand!",
          'Вы правой рукой хватаете гоблина (Urist) за левую кисть!',
          'Вы правой рукой хватаете Urist за левую кисть!')
    check('You charge at the goblin 2 (Urist)!',
          'Вы бросаетесь на гоблина 2 (Urist)!', 'Вы бросаетесь на Urist 2!')
    check('The dwarf 1 (Урист Молот) collides with you!', 'Дварф 1 (Урист Молот) сталкивается с вами!')
    check('You attack the goblin swordsman with your iron sword!',
          'Вы атакуете гоблина-мечника железным мечом!')
    check('The Goblin Swordsman attacks you with his iron sword!',
          'Гоблин-мечник атакует вас железным мечом!')
    check('The human swordsman Urist attacks you!', 'Человек-мечник (Urist) атакует вас!')
    check('You attack the human swordsman Urist!',
          'Вы атакуете человека-мечника (Urist)!', 'Вы атакуете Urist!')
    check('The Dwarf Militia Commander Urist blocks your attack with his iron shield!',
          'Дварф-командир ополчения (Urist) блокирует ваш удар железным щитом!')
    check('You miss the elf Анна!', 'Вы промахиваетесь по эльфу (Анна)!')
    check('The giant cave spider Лапка attacks you!', 'Гигантский пещерный паук (Лапка) атакует вас!')
    check('The flying iron arrow misses the cave crocodile Гена!',
          'Железная стрела пролетает мимо пещерного крокодила (Гена)!')
    check('You miss the goblin Ola the Bold!', 'Вы промахиваетесь по гоблину (Ola the Bold)!')
    check('You hit Urist McAxedwarf in the right arm with your +iron sword+!',
          'Вы бьёте Urist McAxedwarf +железным мечом+ в правую руку!')
    check('You attack the goblin (tame)!', 'Вы атакуете ручного гоблина!')


def animal_targets(check):
    # Identifiers can precede the (Tame) flag. The projection in the
    # target picker must match the name used in the combat report.
    for raw, subject, target in (
        ('dog 1 (Tame)', 'Ручная собака 1', 'ручную собаку 1'),
        ('horse 2 (приручено)', 'Ручная лошадь 2', 'ручную лошадь 2'),
        ('goblin 7 (tame)', 'Ручной гоблин 7', 'ручного гоблина 7'),
        ('stray dog 2 (Tame)', 'Ручная собака 2 без хозяина', 'ручную собаку 2 без хозяина'),
        ('ничья кошка 3 (приручено)', 'Ручная кошка 3 без хозяина', 'ручную кошку 3 без хозяина'),
        ('war horse 4', 'Боевая лошадь 4', 'боевую лошадь 4'),
        ('боевой лошадь 1', 'Боевая лошадь 1', 'боевую лошадь 1'),
        ('war grizzly bear 5', 'Боевой гризли 5', 'боевого гризли 5'),
        ('war dog 1', 'Боевой пёс 1', 'боевого пса 1'),
        ('hunting dog 2', 'Охотничья собака 2', 'охотничью собаку 2'),
        ('agitated grizzly bear 2', 'Взволнованный гризли 2', 'взволнованного гризли 2'),
        ('Взволнованный лошадь 1', 'Взволнованная лошадь 1', 'взволнованную лошадь 1'),
        ('fierce wolf 1', 'Яростный волк 1', 'яростного волка 1'),
        ('яростный собака 2', 'Яростная собака 2', 'яростную собаку 2'),
        ('trained elephant 1', 'Дрессированный слон 1', 'дрессированного слона 1'),
        ('trained giant cave toad 2', 'Дрессированная гигантская пещерная жаба 2',
         'дрессированную гигантскую пещерную жабу 2'),
        ('ghostly dwarf 1', 'Призрак дварфа 1', 'призрака дварфа 1'),
        ('ghost of the goblin 2', 'Призрак гоблина 2', 'призрака гоблина 2'),
    ):
        check('You attack the ' + raw + '!', 'Вы атакуете ' + target + '!')
        check('The ' + raw + ' attacks you!', subject + ' атакует вас!')
    check('The war horse 1 collides with the dwarf 2!', 'Боевая лошадь 1 сталкивается с дварфом 2!')
    check('The dwarf 2 collides with the war horse 1!', 'Дварф 2 сталкивается с боевой лошадью 1!')
    check('The flying iron arrow strikes the agitated grizzly bear 2 in the head!',
          'Железная стрела попадает взволнованному гризли 2 в голову!')
    check('The flying iron bolt misses the trained elephant 1!',
          'Железный болт пролетает мимо дрессированного слона 1!')
    check('The ghost stuns the war dog!', 'Привидение оглушает боевого пса!')
    check('The war dog stuns the goblin!', 'Боевой пёс оглушает гоблина!')
    check('The hunting dog 1 bites you in the right hand!',
          'Охотничья собака 1 кусает вас за правую кисть!')
    check('You strike the hunting dog 1 in the head with your +iron war hammer+!',
          'Вы бьёте охотничью собаку 1 +железным боевым молотом+ в голову!')
    check('You strike the stray dog 2 (Tame) in the left foot with your iron mace!',
          'Вы бьёте ручную собаку 2 без хозяина железной булавой в левую ступню!')
    check('The ghostly goblin 2 strikes you in the head with his iron mace!',
          'Призрак гоблина 2 бьёт вас железной булавой в голову!')


def species_targets(check):
    check('You strike the pike 1 in the head with your +iron pike+!',
          'Вы бьёте щуку 1 +железной пикой+ в голову!')
    check('The pike 2 bites you in the right hand!', 'Щука 2 кусает вас за правую кисть!')
    check('The flying iron pike strikes the pike 2 in the head!',
          'Железная пика попадает щуке 2 в голову!')
    check('The spinning pike misses you!', 'Вращаясь, пика пролетает мимо вас!')
    check('You attack the raven hatchling 1!', 'Вы атакуете детёныша чёрного ворона 1!')
    check('The flying iron arrow misses the giant raven hatchling 2!',
          'Железная стрела пролетает мимо детёныша гигантского чёрного ворона 2!')
    check('The raven hatchling 2 bites you in the right hand!',
          'Детёныш чёрного ворона 2 кусает вас за правую кисть!')
    check('You attack the agitated raven 1!', 'Вы атакуете взволнованного чёрного ворона 1!')
    check('The agitated raven 1 attacks you!', 'Взволнованный чёрный ворон 1 атакует вас!')
    check('You attack the ogress 1!', 'Вы атакуете огриху 1!')
    check('The ogress 1 attacks you!', 'Огриха 1 атакует вас!')
    check('You attack the worker ant woman 1!', 'Вы атакуете муравьеженщину-рабочую 1!')
    check('The worker ant woman 2 attacks you!', 'Муравьеженщина-рабочая 2 атакует вас!')
    check('You attack the fierce raven hatchling 2!', 'Вы атакуете яростного детёныша чёрного ворона 2!')
    check('The fierce raven hatchling 2 attacks you!', 'Яростный детёныш чёрного ворона 2 атакует вас!')
    check('You attack the pike 3 (Tame)!', 'Вы атакуете ручную щуку 3!')
    check('The pike 3 (Tame) attacks you!', 'Ручная щука 3 атакует вас!')
    check('You attack the elk 1!', 'Вы атакуете вапити 1!')
    check('The elk 1 attacks you!', 'Вапити 1 атакует вас!')
    check('You attack the moose 1!', 'Вы атакуете лося 1!')
    check('The moose 1 attacks you!', 'Лось 1 атакует вас!')
    check('You attack the war elk 1!', 'Вы атакуете боевого вапити 1!')
    check('The war elk 2 attacks you!', 'Боевой вапити 2 атакует вас!')
    check('The flying iron arrow misses the elk 1!', 'Железная стрела пролетает мимо вапити 1!')
    check('The flying iron arrow misses the moose 2!', 'Железная стрела пролетает мимо лося 2!')
    check('You attack the fierce floating guts 1!', 'Вы атакуете яростных парящих потрохов 1!')
    check('The fierce floating guts 1 attack you!', 'Яростные парящие потроха 1 атакуют вас!')
    check('The floating guts 1 attacks you!', 'Парящие потроха 1 атакуют вас!')
    check('The floating guts 2 (Tame) attacks you!', 'Ручные парящие потроха 2 атакуют вас!')
    check('The stray floating guts 2 (Tame) attacks you!',
          'Ручные парящие потроха 2 без хозяина атакуют вас!')
    check('You attack the agitated blacktip reef shark 2!', 'Вы атакуете взволнованную чернопёрую рифовую акулу 2!')
    check('The agitated blacktip reef shark 2 attacks you!', 'Взволнованная чернопёрая рифовая акула 2 атакует вас!')


def special_fighters(check):
    for raw, who, owner, target, instrument in (
        ('vampire', 'Вампир', 'вампира', 'вампира', 'вампиром'),
        ('necromancer', 'Некромант', 'некроманта', 'некроманта', 'некромантом'),
        ('undead', 'Нежить', 'нежити', 'нежить', 'нежитью'),
        ('zombie', 'Мертвец', 'мертвеца', 'мертвеца', 'мертвецом'),
        ('ghoul', 'Вурдалак', 'вурдалака', 'вурдалака', 'вурдалаком'),
        ('skeleton', 'Скелет', 'скелета', 'скелета', 'скелетом'),
        ('angel', 'Ангел', 'ангела', 'ангела', 'ангелом'),
        ('demon', 'Демон', 'демона', 'демона', 'демоном'),
        ('devil', 'Дьявол', 'дьявола', 'дьявола', 'дьяволом'),
        ('titan', 'Титан', 'титана', 'титана', 'титаном'),
        ('werebeast', 'Оборотень', 'оборотня', 'оборотня', 'оборотнем'),
        ('werewolf', 'Волк-оборотень', 'волка-оборотня', 'волка-оборотня', 'волком-оборотнем'),
        ('night creature', 'Ночная тварь', 'ночной твари', 'ночную тварь', 'ночной тварью'),
        ('forgotten beast', 'Забытое чудовище', 'забытого чудовища', 'забытое чудовище', 'забытым чудовищем'),
        ('monster', 'Монстр', 'монстра', 'монстра', 'монстром'),
        ('ghost', 'Привидение', 'привидения', 'привидение', 'привидением'),
        ('dwarf necromancer', 'Дварф-некромант', 'дварфа-некроманта', 'дварфа-некроманта', 'дварфом-некромантом'),
        ('goblin vampire', 'Гоблин-вампир', 'гоблина-вампира', 'гоблина-вампира', 'гоблином-вампиром'),
    ):
        check(f'The {raw} 2 attacks you!', f'{who} 2 атакует вас!')
        check(f'You attack the {raw} 2!', f'Вы атакуете {target} 2!')
        check(f'The {raw} 2 is bleeding.', f'У {owner} 2 кровотечение.')
        prep = 'со' if instrument.startswith('ск') else 'с'
        check(f'You collide with the {raw} 2!', f'Вы сталкиваетесь {prep} {instrument} 2!')
    check('The vampire Урист bites you in the neck!', 'Вампир (Урист) кусает вас за шею!')
    check('You grab the dwarf necromancer Дедук Мостогружев by the left wrist!',
          'Вы хватаете дварфа-некроманта (Дедук Мостогружев) за левое запястье!',
          'Вы хватаете Дедук Мостогружев за левое запястье!')
    check("The vampire's left wrist is bleeding.", 'У вампира кровоточит левое запястье.')
    check('The vampire 2 grabs your left hand with his right hand!',
          'Вампир 2 правой рукой хватает вас за левую кисть!')
    check('The dwarf necromancer 2 has been drained of blood!', 'У дварфа-некроманта 2 выпили всю кровь!')
    check('Вы attack the дварф некромант 1!', 'Вы атакуете дварфа-некроманта 1!')
    check('The вампир 2 attacks you!', 'Вампир 2 атакует вас!')
    check('You attack the ночная тварь 2!', 'Вы атакуете ночную тварь 2!')
    check('The монстр 2 has stopped bleeding!', 'У монстра 2 прекратилось кровотечение!')
    check('The goblin 1 attacks the vampire 2!', 'Гоблин 1 атакует вампира 2!')


def body_sites(check):
    check('You punch the goblin in the second finger, left hand with your right fist!',
          'Вы бьёте гоблина правым кулаком во второй палец левой кисти!')
    check('The goblin punches you in the second finger, right hand with his left fist!',
          'Гоблин бьёт вас левым кулаком во второй палец правой кисти!')
    check('You punch the goblin in the third finger, left hand!',
          'Вы бьёте гоблина кулаком в третий палец левой кисти!')
    check('The goblin punches you in the second toe, right foot with his left fist!',
          'Гоблин бьёт вас левым кулаком во второй палец правой ступни!')
    check('You punch the goblin in the second toe, left foot with your right fist, bruising the muscle!',
          'Вы бьёте гоблина правым кулаком во второй палец левой ступни, ушибая мышцу!')
    check('The flying iron arrow strikes you in the first toe, left foot!',
          'Железная стрела попадает вам в первый палец левой ступни!')
    check("You grab the goblin's second toe, right foot with your right hand!",
          'Вы правой рукой хватаете гоблина за второй палец правой ступни!')
    check('The goblin grabs your first toe, left foot with his right hand!',
          'Гоблин правой рукой хватает вас за первый палец левой ступни!')
    check('You strike the hydra in the second head with your +iron sword+!',
          'Вы бьёте гидру +железным мечом+ во вторую голову!')
    check('The goblin strikes you in the second right hand!', 'Гоблин бьёт вас во вторую правую кисть!')
    check('You strike the wolf in the left paw!', 'Вы бьёте волка в левую лапу!')
    check('The goblin strikes the wolf in the right paw!', 'Гоблин бьёт волка в правую лапу!')
    check('You punch the goblin in the right lower incisor with your left fist!',
          'Вы бьёте гоблина левым кулаком в правый нижний резец!')
    check('The goblin punches you in the left upper incisor with his right fist!',
          'Гоблин бьёт вас правым кулаком в левый верхний резец!')
    check("You release the grip of your right hand on the hydra's second head.",
          'Вы снимаете захват правой рукой со второй головы гидры.')
    check("The goblin releases the grip of his left hand on the dwarf's back.",
          'Гоблин снимает захват левой рукой со спины дварфа.')
    check("You release the grip of your left hand on the goblin's foot.",
          'Вы снимаете захват левой рукой со ступни гоблина.')
    check('You collide with the elephant!', 'Вы сталкиваетесь со слоном!')
    check('The goblin collides with the guard!', 'Гоблин сталкивается со стражником!')
    check('The guard collides with the goblin!', 'Стражник сталкивается с гоблином!')


def unsided(check):
    for limb, acc in (
        ('arm', 'руку'), ('hand', 'кисть'), ('wrist', 'запястье'), ('leg', 'ногу'), ('foot', 'ступню'),
        ('lower arm', 'предплечье'), ('forearm', 'предплечье'), ('upper arm', 'плечо'),
        ('upper leg', 'бедро'), ('lower leg', 'голень'), ('toe', 'палец ноги'),
        ('ankle', 'лодыжку'), ('elbow', 'локоть'), ('shoulder', 'плечевой сустав'), ('knee', 'колено'),
        ('cheek', 'щёку'), ('ear', 'ухо'), ('temple', 'висок'), ('forehead', 'лоб'),
        ('jaw', 'челюсть'), ('lower jaw', 'нижнюю челюсть'), ('upper jaw', 'верхнюю челюсть'),
    ):
        check(f'You strike the goblin in the {limb}!', f'Вы бьёте гоблина в {acc}!')
        check(f'The goblin strikes you in the {limb}!', f'Гоблин бьёт вас в {acc}!')
    check('You strike the goblin in the inner ear!', 'Вы бьёте гоблина во внутреннее ухо!')
    check('The goblin strikes you in the outer ear!', 'Гоблин бьёт вас во внешнее ухо!')
    check('You grab the goblin by the wrist with your hand!', 'Вы хватаете гоблина рукой за запястье!')
    check('The goblin grabs your wrist with his hand!', 'Гоблин рукой хватает вас за запястье!')
    check('You kick the goblin in the knee with your foot!', 'Вы бьёте гоблина ногой в колено!')
    check('The goblin kicks you in the leg with his foot!', 'Гоблин бьёт вас ногой в ногу!')
    check('The force twists your wrist!', 'Сила удара выкручивает ваше запястье!')
    check('The force twists her wrist!', 'Сила удара выкручивает её запястье!')
    check('A ligament in your elbow has been sprained!', 'Растяжение связки в области вашего локтя!')
    check('A ligament in the ankle has been sprained!', 'Растяжение связки в области лодыжки!')
    check('A sensory nerve in the forehead has been severed!', 'Рассечение чувствительного нерва в области лба!')


def professions(check):
    for role, acc, dat, ins in (
        ('soldier', 'солдата', 'солдату', 'солдатом'),
        ('wrestler', 'борца', 'борцу', 'борцом'),
        ('elite wrestler', 'элитного борца', 'элитному борцу', 'элитным борцом'),
        ('axeman', 'секироносца', 'секироносцу', 'секироносцем'),
        ('lasher', 'хлыстобойца', 'хлыстобойцу', 'хлыстобойцем'),
        ('recruit', 'новобранца', 'новобранцу', 'новобранцем'),
        ('blowgunner', 'духового стрелка', 'духовому стрелку', 'духовым стрелком'),
        ('monster slayer', 'истребителя чудовищ', 'истребителю чудовищ', 'истребителем чудовищ'),
        ('siege engineer', 'осадного инженера', 'осадному инженеру', 'осадным инженером'),
        ('axe lord', 'лорда топора', 'лорду топора', 'лордом топора'),
        ('warrior', 'воина', 'воину', 'воином'),
        ('swordsman', 'мечника', 'мечнику', 'мечником'),
    ):
        check('You attack the ' + role + '!', 'Вы атакуете ' + acc + '!')
        check('The goblin attacks the ' + role + '!', 'Гоблин атакует ' + acc + '!')
        check('You miss the ' + role + '!', 'Вы промахиваетесь по ' + dat + '!')
        check('The dwarf collides with the ' + role + '!', 'Дварф сталкивается с ' + ins + '!')
    check('You punch the wrestler Урист Молот in the head with your left fist!',
          'Вы бьёте борца (Урист Молот) левым кулаком в голову!',
          'Вы бьёте Урист Молот левым кулаком в голову!')
    check('The goblin wrestler Урист Молот blocks your attack with his iron shield!',
          'Гоблин-борец (Урист Молот) блокирует ваш удар железным щитом!')
    check('The flying iron arrow misses the goblin wrestler Урист Молот!',
          'Железная стрела пролетает мимо гоблина-борца (Урист Молот)!')


def weapon_nouns(check):
    check('You lose hold of the *iron morningstar*!', 'Вы выпускаете из рук *железный моргенштерн*!')
    check('The goblin loses hold of the +steel morningstar+!',
          'Гоблин выпускает из рук +стальной моргенштерн+!')
    check('Дварф 1 теряет захват железо моргенштерн.', 'Дварф 1 выпускает из рук железный моргенштерн.')
    check('You strike the goblin in the left hand with your *large dagger*!',
          'Вы бьёте гоблина *большим кинжалом* в левую кисть!')
    check('The goblin strikes you in the head with his large iron dagger!',
          'Гоблин бьёт вас большим железным кинжалом в голову!')
    check('You lose hold of the +large iron daggers+ [2].', 'Вы выпускаете из рук +большие железные кинжалы+ [2].')
    check('The goblin grabs your *large iron dagger* with her left hand!',
          'Гоблин левой рукой хватает ваш *большой железный кинжал*!')
    check('Гидра 1 кусает Дварф 1 in the голова, ушибая the жир through the small железо шлем!',
          'Гидра 1 кусает дварфа 1 за голову, ушибая жировую ткань сквозь железный шлем малого размера!')
    check('You strike the goblin in the left hand with your *large, serrated iron disc*!',
          'Вы бьёте гоблина *большим зубчатым железным диском* в левую кисть!')
    check('The goblin strikes you in the right hand with his +large, serrated iron disc+!',
          'Гоблин бьёт вас +большим зубчатым железным диском+ в правую кисть!')
    check("You grab the goblin's +large, serrated iron disc+ with your left hand!",
          'Вы левой рукой хватаете +большой зубчатый железный диск+ гоблина!')
    check('The goblin loses hold of the *large, serrated iron discs* [2]!',
          'Гоблин выпускает из рук *большие зубчатые железные диски* [2]!')
    check('You lose hold of the large iron pot.', 'Вы выпускаете из рук большой железный горшок.')
    check('The goblin loses hold of the large pot.', 'Гоблин выпускает из рук большой горшок.')
    check('The XXsmall железо кирасаXX ломается!', 'XXжелезная кираса малого размераXX ломается!')
    check("Эльф 1 бьёт Дварф 1 in the голова with his левая кисть, но удар отражает Дварф 1's small железо шлем!",
          'Эльф 1 бьёт дварфа 1 левой рукой в голову, но удар принимает на себя железный шлем малого размера дварфа 1!')
    check('You strike the goblin in the upper body, bruising the muscle through the xsmall железо кирасаx!',
          'Вы бьёте гоблина в верхнюю часть тела, ушибая мышцу сквозь xжелезную кирасу малого размераx!')
    check('The goblin strikes you in the upper body, bruising the muscle through the XXsmall железо кирасаXX!',
          'Гоблин бьёт вас в верхнюю часть тела, ушибая мышцу сквозь XXжелезную кирасу малого размераXX!')


TRAP_ITEMS = [
    pair
    for adjective, noun, modifier, inflected, metal in (
        ('гигантский', 'лезвие топора', 'гигантским', 'лезвием топора', 'железным'),
        ('гигантский', 'лезвия топора', 'гигантскими', 'лезвиями топора', 'железными'),
        ('огромный', 'штопор', 'огромным', 'штопором', 'железным'),
        ('огромный', 'штопоры', 'огромными', 'штопорами', 'железными'),
        ('шипастый', 'шар', 'шипастым', 'шаром', 'железным'),
        ('шипастый', 'шары', 'шипастыми', 'шарами', 'железными'),
        ('большой зубчатый', 'диск', 'большим зубчатым', 'диском', 'железным'),
        ('большой зубчатый', 'диски', 'большими зубчатыми', 'дисками', 'железными'),
        ('грозный', 'шип', 'грозным', 'шипом', 'железным'),
        ('грозный', 'шипы', 'грозными', 'шипами', 'железными'),
    )
    for pair in (
        (f'железо {adjective} {noun}', f'{metal} {modifier} {inflected}'),
        (f'{adjective} железо {noun}', f'{modifier} {metal} {inflected}'),
    )
]


def trap_parts(check):
    for raw, label in TRAP_ITEMS:
        check(f'You strike the goblin in the head with your +{raw}+!',
              f'Вы бьёте гоблина +{label}+ в голову!')
        check(f'The goblin strikes you in the head with his *{raw}*!',
              f'Гоблин бьёт вас *{label}* в голову!')
    check('The goblin gains possession of your *железо шипастый шары*!',
          'Гоблин завладевает вашими *железными шипастыми шарами*!')
    check('You gain possession of her +гигантский железо лезвие топора+!',
          'Вы завладеваете её +гигантским железным лезвием топора+!')
    check('The goblin tries to remove the *железо гигантский лезвие топора*!',
          'Гоблин пытается извлечь *железное гигантское лезвие топора*!')
    check('You try to remove the *железо грозный шип*!', 'Вы пытаетесь извлечь *железный грозный шип*!')
    check('The +железо большой зубчатый диски+ break!', '+железные большие зубчатые диски+ ломаются!')
    check('The flying *шипастый железо шары* hit the dwarf in the head!',
          '*шипастые железные шары* попадают дварфу в голову!')
    check('The flying x+iron bolt+x hits the goblin in the head!',
          'x+железный болт+x попадает гоблину в голову!')
    check('The flying x+iron bolt+x misses you!', 'x+железный болт+x пролетает мимо вас!')
    check('The x+iron arrows+x [13] break!', 'x+железные стрелы+x [13] ломаются!')
    check('The flying X+iron bolt+X hits the dwarf in the head!',
          'X+железный болт+X попадает дварфу в голову!')


def weapon_events(check):
    check('You try to remove the *iron spear*.', 'Вы пытаетесь извлечь *железное копьё*.')
    check('The goblin tries to remove the +steel sword+.', 'Гоблин пытается извлечь +стальной меч+.')
    check('You pull on the embedded iron arrow!', 'Вы тянете за застрявшую железную стрелу!')
    check('The goblin pulls on the embedded +iron spear+!', 'Гоблин тянет за застрявшее +железное копьё+!')
    check('Человек 2 pulls за застрявший железо короткий меч.',
          'Человек 2 тянет за застрявший железный короткий меч.')
    check("You gain possession of the goblin's steel dagger!", 'Вы завладеваете стальным кинжалом гоблина!')
    check('The goblin gains possession of your iron shield!', 'Гоблин завладевает вашим железным щитом!')
    check('The iron dagger has lodged firmly in the wound!', 'Железный кинжал крепко застревает в ране!')
    check('Your +iron spear+ breaks!', 'Ваше +железное копьё+ ломается!')
    check("The goblin's iron spear breaks!", 'Железное копьё гоблина ломается!')
    check('Your attack is interrupted!', 'Вам не удаётся завершить атаку!')
    check("The goblin's attack is interrupted!", 'Гоблину не удаётся завершить атаку!')
    check('You lose hold of your copper shield!', 'Вы выпускаете из рук медный щит!')
    check('The goblin loses hold of his iron spear.', 'Гоблин выпускает из рук железное копьё.')
    check('You lose hold of the {iron spear}!', 'Вы выпускаете из рук {железное копьё}!')
    check('The goblin loses hold of the *iron sword*!', 'Гоблин выпускает из рук *железный меч*!')
    check('The goblin loses hold of the медь щит!', 'Гоблин выпускает из рук медный щит!')
    check('Дварф 1 теряет захват железо болты [13].', 'Дварф 1 выпускает из рук железные болты [13].')
    check('You lose hold of the iron bolts [13].', 'Вы выпускаете из рук железные болты [13].')
    check('The goblin loses hold of the +iron bolts+ [12]!', 'Гоблин выпускает из рук +железные болты+ [12]!')


def arena_log_b(check):
    # arena114LogB/u1..u5, records 13, 21, 35, 38, 51 and 58.
    check('Лошадь 1 пинает Эльф 1 in the левое предплечье with his левое переднее копыто, ушибая the жир!',
          'Лошадь 1 бьёт эльфа 1 левым передним копытом в левое предплечье, ушибая жировую ткань!')
    check('Лошадь 1 attacks Эльф 1 but She jumps away!', 'Лошадь 1 атакует, но эльф 1 отпрыгивает!')
    check('The flying {железо стрела} бьёт Лошадь 1 in the левое заднее копыто, повреждая it!',
          '{железная стрела} попадает лошади 1 в левое заднее копыто, повреждая эту часть тела!')
    check('The flying {железо стрела} бьёт Лошадь 1 in the верх тела, разрывая the мышца, '
          'повреждая the левые ложные рёбра and разрывая the правое лёгкое!',
          '{железная стрела} попадает лошади 1 в верхнюю часть тела, надрывая мышцу, '
          'повреждая левые ложные рёбра и надрывая правое лёгкое!')
    check('The flying {железо стрела} бьёт Гоблин 1 in the второй палец ноги, левая ступня, разбивая the ноготь!',
          '{железная стрела} попадает гоблину 1 во второй палец левой ступни, дробя ноготь!')
    check('The flying {железо болт} misses Эльф 1!', '{железный болт} пролетает мимо эльфа 1!')


def gem_equipment(check):
    check("You strike the goblin in the head with your +cat's eye spear+!",
          'Вы бьёте гоблина +копьём из кошачьего глаза+ в голову!')
    check("The goblin strikes you in the head with his cat's eye spear!",
          'Гоблин бьёт вас копьём из кошачьего глаза в голову!')
    check("You lose hold of the *cat's eye sword*!", 'Вы выпускаете из рук *меч из кошачьего глаза*!')
    check("The goblin loses hold of the +cat's eye spear+!",
          'Гоблин выпускает из рук +копьё из кошачьего глаза+!')
    check("You gain possession of the goblin's *cat's eye spear*!",
          'Вы завладеваете *копьём из кошачьего глаза* гоблина!')
    check("The goblin gains possession of your *cat's eye spear*!",
          'Гоблин завладевает вашим *копьём из кошачьего глаза*!')
    check("You begin to throw the +cat's eye spear+ at the dwarf.",
          'Вы готовитесь метнуть +копьё из кошачьего глаза+ в дварфа.',
          'Готовите бросок в дварфа — +копьё из кошачьего глаза+.')
    check("The goblin begins to throw the +cat's eye spear+ at you.",
          'Гоблин готовится метнуть +копьё из кошачьего глаза+ в вас.')
    check("The flying +cat's eye arrow+ hits the goblin in the head!",
          '+стрела из кошачьего глаза+ попадает гоблину в голову!')
    check("The flying +cat's eye bolt+ hits you in the head!",
          '+болт из кошачьего глаза+ попадает вам в голову!')
    check("The goblin shoots the +cat's eye arrow+ at you!",
          'Гоблин выпускает +стрелу из кошачьего глаза+ в вас!')
    check("The cat's eye is bleeding!", 'У кошки кровоточит глаз!')
    check("You grab the cat's eye with your left hand!", 'Вы левой рукой хватаете кошку за глаз!')


def extraction(check):
    check('You try to remove the +iron spear+ from the wound!',
          'Вы пытаетесь извлечь +железное копьё+ из раны!')
    check('The goblin tries to remove the iron bolt from your wound!',
          'Гоблин пытается извлечь железный болт из вашей раны!')
    check('You try to remove the embedded *iron bolt* from your left hand!',
          'Вы пытаетесь извлечь застрявший *железный болт* из левой кисти!')
    check('The goblin tries to remove the embedded iron arrow from his right wrist!',
          'Гоблин пытается извлечь застрявшую железную стрелу из правого запястья!')
    check("You try to remove the embedded iron spear from the goblin's right arm!",
          'Вы пытаетесь извлечь застрявшее железное копьё из правой руки гоблина!')
    check('The goblin tries to remove the embedded iron spear!',
          'Гоблин пытается извлечь застрявшее железное копьё!')
    check('You пытаетесь извлечь the железо копьё!', 'Вы пытаетесь извлечь железное копьё!')
    check('The goblin пытается извлечь железо короткий меч!', 'Гоблин пытается извлечь железный короткий меч!')
    check('You тянете за застрявший медь стрела!', 'Вы тянете за застрявшую медную стрелу!')
    check('The goblin тянет за застрявший железо копьё!', 'Гоблин тянет за застрявшее железное копьё!')
    check("You pull on the embedded iron arrow in the goblin's right hand!",
          'Вы тянете за застрявшую в правой кисти гоблина железную стрелу!')
    check('The goblin pulls on the embedded arrow in your left hand!',
          'Гоблин тянет за застрявшую в вашей левой кисти стрелу!')
    check('You pull the iron arrow out of the wound!', 'Вы вытаскиваете железную стрелу из раны!')
    check('The goblin pulls the *iron arrow* out of the wound!',
          'Гоблин вытаскивает *железную стрелу* из раны!')
    check('You pull the iron bolt out of your wound!', 'Вы вытаскиваете железный болт из раны!')
    check('The goblin pulls the iron bolts [2] out of your wound!',
          'Гоблин вытаскивает железные болты [2] из вашей раны!')
    check('You pull the железо стрела из раны!', 'Вы вытаскиваете железную стрелу из раны!')
    check('The dwarf pulls the +железо болт+ из раны!', 'Дварф вытаскивает +железный болт+ из раны!')
    check('You remove the steel dagger from the wound!', 'Вы извлекаете стальной кинжал из раны!')
    check('The goblin removes the iron dagger from your wound!', 'Гоблин извлекает железный кинжал из вашей раны!')
    check('You fail to remove the iron arrow from the wound!',
          'Вам не удаётся извлечь железную стрелу из раны!')
    check('The dwarf is unable to remove the iron arrow from the wound!',
          'Дварф не может извлечь железную стрелу из раны!')


def ammunition_counts(check):
    check('The железо болты [13] крепко застревает в ране!',
          'Железные болты [13] крепко застревают в ране!')  # arena114LogA, 35
    check('Дварф 1 теряет захват {железо болты [13]}.',
          'Дварф 1 выпускает из рук {железные болты [13]}.')  # arena114LogA, 57
    check('The {железо стрела} крепко застревает в ране!', '{железная стрела} крепко застревает в ране!')
    check('Дварф 1 pulls out and роняет the {железо стрела}.',
          'Дварф 1 вытаскивает и роняет {железную стрелу}.')
    check('You pull out and drop the iron arrow.', 'Вы вытаскиваете и роняете железную стрелу.')
    check('Your *iron arrows* [2] have lodged firmly in the wound!',
          'Ваши *железные стрелы* [2] крепко застревают в ране!')
    check("The goblin's +iron bolts+ [3] have lodged firmly in the wound!",
          '+железные болты+ [3] гоблина крепко застревают в ране!')
    check('The iron bolts [13] has lodged firmly in the wound!',
          'Железные болты [13] крепко застревают в ране!')
    check('The iron bolt [1] has lodged firmly in the wound!', 'Железный болт [1] крепко застревает в ране!')
    check('Your iron arrows [3] break!', 'Ваши железные стрелы [3] ломаются!')
    check("The goblin's iron arrows [2] break!", 'Железные стрелы [2] гоблина ломаются!')
    check('The Xжелезо болтыX [13] ломается!', 'Xжелезные болтыX [13] ломаются!')
    check('The flying iron arrows [2] strike the goblin in the left hand!',
          'Железные стрелы [2] попадают гоблину в левую кисть!')
    check('The flying iron bolts [3] hit you in the right hand!',
          'Железные болты [3] попадают вам в правую кисть!')
    check('The flying iron arrows [2] strikes you in the head!', 'Железные стрелы [2] попадают вам в голову!')
    check('The flying iron bolts [4] miss the goblin!', 'Железные болты [4] пролетают мимо гоблина!')
    check('The spinning iron daggers [2] miss you!', 'Вращаясь, железные кинжалы [2] пролетают мимо вас!')
    check('The flying железо болты [13] бьёт Дварф 1 in the голова!',
          'Железные болты [13] попадают дварфу 1 в голову!')


def projectiles(check):
    check('The flying iron bolt misses The королева-консорт Тикут Ликотэстил!',
          'Железный болт пролетает мимо супруги короля (Тикут Ликотэстил)!')
    check('The flying iron bolt strikes The королева-консорт Тикут Ликотэстил in the left hand!',
          'Железный болт попадает супруге короля (Тикут Ликотэстил) в левую кисть!')
    check('The spinning iron spear strikes the goblin in the right leg!',
          'Вращаясь, железное копьё попадает гоблину в правую ногу!')
    check('The spinning iron spear strikes you in the left leg, bruising the muscle!',
          'Вращаясь, железное копьё попадает вам в левую ногу, ушибая мышцу!')
    check('The flying iron bolt hits the goblin in the left arm!',
          'Железный болт попадает гоблину в левую руку!')
    check('The flying +iron bolt+ hits you in the right arm!',
          '+железный болт+ попадает вам в правую руку!')
    check('The flying iron bolt misses you!', 'Железный болт пролетает мимо вас!')
    check('Flying iron bolt misses her!', 'Железный болт пролетает мимо неё!')
    check('The spinning iron shield misses them!', 'Вращаясь, железный щит пролетает мимо них!')
    check('You shoot the copper bolt at him from the iron crossbow.',
          'Вы выпускаете медный болт из железного арбалета в него.')
    check('You begin to throw the iron spear at her.',
          'Вы готовитесь метнуть железное копьё в неё.',
          'Готовите бросок в неё — железное копьё.')
    check('You begin loading the copper bolt into the iron crossbow with intentions of shooting them.',
          'Вы заряжаете железный арбалет медным болтом, чтобы выстрелить в них.',
          'Вы заряжаете железный арбалет медным болтом для выстрела в них.')
    check('You prepare to shoot him with the copper bolt in the iron crossbow.',
          'Вы целитесь в него из железного арбалета (медный болт).')
    check('The генерал Зулбан Кибурмим jumps away from The spinning железо боевой молот!',
          'Генерал (Зулбан Кибурмим) отпрыгивает от вращающегося железного боевого молота!')
    check('Генерал Зулбан Кибурмим jumps away from The spinning железное копьё!',
          'Генерал (Зулбан Кибурмим) отпрыгивает от вращающегося железного копья!')
    check('The goblin jumps away from The spinning iron mace!',
          'Гоблин отпрыгивает от вращающейся железной булавы!')
    check('The goblin jumps away from your spinning iron bolts [3]!',
          'Гоблин отпрыгивает от ваших вращающихся железных болтов [3]!')
    check('The goblin dodges away from The flying iron bolt!',
          'Гоблин уклоняется от железного болта!')
    check('You dodge away from The flying iron bolt!',
          'Вы уклоняетесь от железного болта!')


def owned_projectiles(check):
    check("The spinning dwarf 2's iron mace misses you!",
          'Вращаясь, железная булава дварфа 2 пролетает мимо вас!')
    check("The dwarf 2's spinning +iron mace+ hits you in the right hand!",
          'Вращаясь, +железная булава+ дварфа 2 попадает вам в правую кисть!')
    check("Your spinning +iron spear+ hits the dwarf 2 in the left hand!",
          'Вращаясь, ваше +железное копьё+ попадает дварфу 2 в левую кисть!')
    check("The spinning генерал Зулбан Кибурмим's iron spear strikes you in the left hand!",
          'Вращаясь, железное копьё генерала (Зулбан Кибурмим) попадает вам в левую кисть!')
    check("Your flying iron arrow misses the goblin!", 'Ваша железная стрела пролетает мимо гоблина!')
    check("The goblin's flying iron bolt misses you!", 'Железный болт гоблина пролетает мимо вас!')
    check("The flying goblin's +iron bolts+ [3] miss you!", '+железные болты+ [3] гоблина пролетают мимо вас!')
    check("Your flying *iron arrows* [2] strike the dwarf in the right leg!",
          'Ваши *железные стрелы* [2] попадают дварфу в правую ногу!')
    check("The goblin jumps away from The flying dwarf 1's +iron bolt+!",
          'Гоблин отпрыгивает, уклоняясь от +железного болта+ дварфа 1!')
    check("You jump away from the goblin 2's spinning iron shield!",
          'Вы отпрыгиваете от вращающегося железного щита гоблина 2!')
    check("The goblin jumps away from your flying iron bolt!",
          'Гоблин отпрыгивает, уклоняясь от вашего железного болта!')
    check("The goblin dodges the flying dwarf 2's +iron bolt+!",
          'Гоблин уклоняется от летящего +железного болта+ дварфа 2!')
    check('You dodge his flying +iron arrow+!', 'Вы уклоняетесь от его летящей +железной стрелы+!')
    check('The goblin dodges your flying iron bolts [2]!', 'Гоблин уклоняется от ваших летящих железных болтов [2]!')
    check("You block the goblin 2's flying +iron arrow+ with your shield!",
          'Вы блокируете летящую +железную стрелу+ гоблина 2 щитом!')
    check('The goblin blocks your spinning +iron spear+ with his iron shield!',
          'Гоблин блокирует ваше вращающееся +железное копьё+ железным щитом!')
    check("Your flying iron arrow strikes at the dwarf but the shot is parried by his iron sword!",
          'Дварф парирует вашу летящую железную стрелу железным мечом!')
    check("The goblin's flying iron bolt strikes at you but the shot is blocked with your iron shield!",
          'Вы блокируете летящий железный болт гоблина железным щитом!')
    check("You bat the flying dwarf 2's iron arrow out of the air!",
          'Вы отбиваете железную стрелу дварфа 2 на лету!')
    check('The dwarf bats your flying iron arrow out of the air!', 'Дварф отбивает вашу железную стрелу на лету!')


def marked_projectiles(check):
    check("The goblin's flying +cat's eye arrow+ misses you!",
          '+стрела из кошачьего глаза+ гоблина пролетает мимо вас!')
    check("Your flying cat's eye arrow hits the dwarf in the left hand!",
          'Ваша стрела из кошачьего глаза попадает дварфу в левую кисть!')
    check("You dodge his flying cat's eye arrow!", 'Вы уклоняетесь от его летящей стрелы из кошачьего глаза!')
    check("The goblin dodges your flying +cat's eye arrow+!",
          'Гоблин уклоняется от вашей летящей +стрелы из кошачьего глаза+!')
    check("The dwarf 2's flying +cat's eye arrows+ [2] miss you!",
          '+стрелы из кошачьего глаза+ [2] дварфа 2 пролетают мимо вас!')
    check("Your spinning *cat's eye spear* misses the goblin!",
          'Вращаясь, ваше *копьё из кошачьего глаза* пролетает мимо гоблина!')
    for mark in ('x', 'X', 'xx', 'XX'):
        check(f'You block the flying {mark}+iron bolt+{mark} with your shield!',
              f'Вы блокируете летящий {mark}+железный болт+{mark} щитом!')
        check(f'The goblin parries the flying {mark}+iron bolt+{mark} with his iron sword!',
              f'Гоблин парирует летящий {mark}+железный болт+{mark} железным мечом!')
        check(f'The dwarf blocks the flying {mark}*iron arrows*{mark} [3] with his bronze shield!',
              f'Дварф блокирует летящие {mark}*железные стрелы*{mark} [3] бронзовым щитом!')


def mixed_projectiles(check):
    check('Летящий железо болт бьёт генерал Зулбан Кибурмим в верх тела!',
          'Железный болт попадает генералу (Зулбан Кибурмим) в верхнюю часть тела!')
    check('Вращаясь железо копьё бьёт гоблин в правое плечо!',
          'Вращаясь, железное копьё попадает гоблину в правое плечо!')
    # 3724 and 3731 may already be localized before the item is inserted.
    check('The летящий железо болт бьёт генерал Зулбан Кибурмим в верх тела!',
          'Железный болт попадает генералу (Зулбан Кибурмим) в верхнюю часть тела!')
    check('The летящий медь болт бьёт you in the правая нога!', 'Медный болт попадает вам в правую ногу!')
    check('Вращаясь железо копьё бьёт the goblin в правое плечо!',
          'Вращаясь, железное копьё попадает гоблину в правое плечо!')
    check('Вращаясь, железная булава бьёт генерал Зулбан Кибурмим в левое плечо, ушибая the мышца through the рубаха из свинохвоста!',
          'Вращаясь, железная булава попадает генералу (Зулбан Кибурмим) в левое плечо, ушибая мышцу сквозь рубаху из свинохвоста!')
    check('The летящий железо стрела промахивается по вам!', 'Железная стрела пролетает мимо вас!')
    check('The летящий железо болт промахивается мимо the goblin!', 'Железный болт пролетает мимо гоблина!')
    check('Flying *iron arrows* [3] промахивается мимо you!', '*железные стрелы* [3] пролетают мимо вас!')
    check('Flying iron bolt промахивается по the goblin!', 'Железный болт пролетает мимо гоблина!')
    check('The летящий железо стрела strikes at you but the shot is blocked with your shield!',
          'Вы блокируете летящую железную стрелу щитом!')
    check('Вы блокируете the летящий медь болт with your железо щит!',
          'Вы блокируете летящий медный болт железным щитом!')
    check('Гоблин 2 блокирует the летящий железо стрела with his медь щит!',
          'Гоблин 2 блокирует летящую железную стрелу медным щитом!')
    check('The goblin отбивает the flying iron arrow в воздухе!', 'Гоблин отбивает железную стрелу на лету!')
    check('Вы отбиваете the летящий iron arrow в воздухе!', 'Вы отбиваете железную стрелу на лету!')
    check('You прыгаете прочь от the летящий медь болт!', 'Вы отпрыгиваете, уклоняясь от медного болта!')
    check('The goblin прыгает прочь от the spinning iron dagger!',
          'Гоблин отпрыгивает от вращающегося железного кинжала!')
    check('Вы перекатываетесь прочь от the летящий медь болт!',
          'Вы откатываетесь в сторону, уклоняясь от медного болта!')
    check('The goblin rolls прочь from the летящий *iron bolt*!',
          'Гоблин откатывается в сторону, уклоняясь от *железного болта*!')
    check('You прыгаете away from The flying iron bolt!', 'Вы отпрыгиваете, уклоняясь от железного болта!')
    check('The dwarf прыгает в сторону from The spinning +iron axe+!',
          'Дварф отпрыгивает в сторону от вращающегося +железного топора+!')
    check('You attack the goblin but he прыгает прочь!', 'Вы атакуете гоблина, но он отпрыгивает!')
    check('The goblin атакует you but You прыгаете прочь!', 'Гоблин атакует вас, но вы отпрыгиваете!')
    check('The goblin атакует you but You перекатываетесь прочь!',
          'Гоблин атакует вас, но вы откатываетесь в сторону!')
    check("You прыгаете out of the генерал Зулбан Кибурмим's flight path!",
          'Вы отпрыгиваете в сторону. Мимо пролетает генерал (Зулбан Кибурмим)!',
          'Вы отпрыгиваете. Мимо пролетает Зулбан Кибурмим!')
    check('The dwarf прыгает out of your flight path!', 'Дварф отпрыгивает в сторону. Вы пролетаете мимо!')
    check('You attack the dwarf but he перекатывается прочь!', 'Вы атакуете дварфа, но он откатывается в сторону!')
    check('They блокируют the летящий iron bolts [2] with their shields!',
          'Они блокируют летящие железные болты [2] щитами!')


def flight_paths(check):
    # Range06114R, againRows report 10. The flying unit is the general.
    check("You jump out of the генерал Зулбан Кибурмим's flight path!",
          'Вы отпрыгиваете в сторону. Мимо пролетает генерал (Зулбан Кибурмим)!',
          'Вы отпрыгиваете. Мимо пролетает Зулбан Кибурмим!')
    check('The генерал Зулбан Кибурмим jumps out of your flight path!',
          'Генерал (Зулбан Кибурмим) отпрыгивает в сторону. Вы пролетаете мимо!')
    check("They jump out of the dwarf's flight path!", 'Они отпрыгивают в сторону. Мимо пролетает дварф!')
    check("The goblin jumps out of the dwarf 2's flight path!",
          'Гоблин отпрыгивает в сторону. Мимо пролетает дварф 2!')
    check("You jump out of her flight path!", 'Вы отпрыгиваете в сторону. Она пролетает мимо!',
          'Вы отпрыгиваете. Она пролетает мимо!')
    check('The dwarf jumps out of their flight path!', 'Дварф отпрыгивает в сторону. Они пролетают мимо!')
    check("You jump out of the *iron arrow*'s flight path!",
          'Вы отпрыгиваете в сторону. Мимо пролетает *железная стрела*!',
          'Вы отпрыгиваете. Мимо пролетает *железная стрела*!')
    check("The dwarf jumps out of your +iron bolts+ [3]'s flight path!",
          'Дварф отпрыгивает в сторону. Мимо пролетают ваши +железные болты+ [3]!')
    check("You jump out of the goblin's +iron spear+'s flight path!",
          'Вы отпрыгиваете в сторону. Мимо пролетает +железное копьё+ гоблина!',
          'Вы отпрыгиваете. Мимо пролетает +железное копьё+ гоблина!')
    check("The goblin jumps out of the iron arrows' flight path!",
          'Гоблин отпрыгивает в сторону. Мимо пролетают железные стрелы!')


def collisions(check):
    check('The flying iron arrow slams into an obstacle!',
          'Железная стрела с размаху врезается в препятствие!')
    check('The +iron arrow+ slams into an obstacle and breaks apart!',
          '+железная стрела+ врезается в препятствие и разлетается на части!')
    check('The dwarf 1 slams into the goblin 2!', 'Дварф 1 врезается в гоблина 2!')
    check("The spinning dwarf 2's +iron spear+ slams into the goblin 2!",
          'Вращаясь, +железное копьё+ дварфа 2 врезается в гоблина 2!')
    # 38262–38274. Unit and item reports share these movement fragments.
    check('You slam into an obstacle!', 'Вы с размаху врезаетесь в препятствие!')
    check('The goblin slams into an obstacle!', 'Гоблин с размаху врезается в препятствие!')
    check('They slam into an obstacle!', 'Они с размаху врезаются в препятствие!')
    check('You slam into the goblin!', 'Вы врезаетесь в гоблина!')
    check('The goblin slams into you!', 'Гоблин врезается в вас!')
    check('They slam into him!', 'Они врезаются в него!')
    check('The dwarf slams into the goblin!', 'Дварф врезается в гоблина!')
    check('You slam into an obstacle and blow apart!', 'Вы врезаетесь в препятствие и разлетаетесь на части!')
    check('The goblin slams into an obstacle and blows apart!',
          'Гоблин врезается в препятствие и разлетается на части!')
    check('You slam into an obstacle and бьёте apart!', 'Вы врезаетесь в препятствие и разлетаетесь на части!')
    check('The iron arrow slams into an obstacle and бьёт apart!',
          'Железная стрела врезается в препятствие и разлетается на части!')
    check('The flying *iron bolt* slams into an obstacle and blows apart!',
          '*железный болт* врезается в препятствие и разлетается на части!')
    check('The spinning iron shield slams into an obstacle and shatters!',
          'Вращаясь, железный щит врезается в препятствие и разбивается вдребезги!')
    check('Your flying +iron arrows+ [2] slam into an obstacle and break apart!',
          'Ваши +железные стрелы+ [2] врезаются в препятствие и разлетаются на части!')
    check('You skip across the water!', 'Вы отскакиваете от поверхности воды!')
    check('The dwarf skips across the water!', 'Дварф отскакивает от поверхности воды!')
    check('You пропустить across the magma!', 'Вы отскакиваете от поверхности магмы!')
    check('The spinning iron spear skips across the lava!', 'Вращаясь, железное копьё отскакивает от поверхности лавы!')
    check('The flying iron arrows [3] skip across the water!', 'Железные стрелы [3] отскакивают от поверхности воды!')
    check('You skid along the ground!', 'Вы скользите по земле!')
    check('The goblin skids along the ground!', 'Гоблин скользит по земле!')
    check('The goblin волочется по земле!', 'Гоблин скользит по земле!')
    check('The spinning iron shield skids along the ground!', 'Вращаясь, железный щит скользит по земле!')
    check('You take the full force of the impact!', 'Вы принимаете на себя весь удар!')
    check('The dwarf takes the full force of the impact!', 'Дварф принимает на себя весь удар!')
    check('Your *iron breastplate* takes the full force of the impact!', 'Ваша *железная кираса* принимает на себя весь удар!')
    check("The goblin's iron greaves принимают всю силу удара!", 'Железные поножи гоблина принимают на себя весь удар!')
    check("The dwarf 2's right arm принимает всю силу удара!", 'Правая рука дварфа 2 принимает на себя весь удар!')
    check('You are struck by a ball of flames!', 'Огненный шар попадает в вас!')
    check('The goblin is struck by a ball of flames!', 'Огненный шар попадает в гоблина!')
    check('He was struck by a ball of flames!', 'Огненный шар попадает в него!')
    check('They are struck by a ball of flames!', 'Огненный шар попадает в них!')
    check('You are поражён огненным шаром!', 'Огненный шар попадает в вас!')
    check('The dwarf 2 is поражён огненным шаром!', 'Огненный шар попадает в дварфа 2!')


def archery(check):
    check('You shoot the +iron blowdart+ at the dwarf!', 'Вы выпускаете +железный дротик+ в дварфа!')
    check('The goblin shoots the железо дротик at you!', 'Гоблин выпускает железный дротик в вас!')
    check('You shoot the oak bolt at the goblin!', 'Вы выпускаете болт из дуба в гоблина!')
    check('The goblin shoots the +iron arrows+ [2] at you!', 'Гоблин выпускает +железные стрелы+ [2] в вас!')
    check('You begin nocking the iron arrow in the oak bow with intentions of shooting the goblin.',
          'Вы накладываете железную стрелу на тетиву лука из дуба, чтобы выстрелить в гоблина.',
          'Вы накладываете железную стрелу на тетиву лука из дуба для выстрела в гоблина.')
    check('The goblin begins nocking an iron arrow in his wooden bow with intentions of shooting you.',
          'Гоблин накладывает железную стрелу на тетиву деревянного лука, чтобы выстрелить в вас.')
    check('You finish nocking the +iron arrow+ in the wooden bow and prepare to shoot.',
          'Вы наложили +железную стрелу+ на тетиву деревянного лука и готовы стрелять.')
    check('The goblin finishes nocking the iron arrow in the wooden bow.',
          'Гоблин заканчивает накладывать железную стрелу на тетиву деревянного лука.')
    check('You cease nocking the iron arrow in the oak bow.',
          'Вы перестаёте накладывать железную стрелу на тетиву лука из дуба.')
    check('The goblin ceases nocking an iron arrow.', 'Гоблин перестаёт накладывать железную стрелу на тетиву.')
    check('You prepare to shoot the goblin with the iron arrow nocked in the oak bow.',
          'Вы целитесь в гоблина. На тетиве лука из дуба — железная стрела.',
          'Вы целитесь в гоблина (лук из дуба, железная стрела).')
    check('The goblin prepares to shoot you with his *iron arrow* nocked in his wooden bow.',
          'Гоблин целится в вас. На тетиве деревянного лука — *железная стрела*.')
    check('Вы готовитесь выстрелить из генерал Зулбан Кибурмим with the медь стрела заряжена в the деревянный лук.',
          'Вы целитесь в генерала (Зулбан Кибурмим). На тетиве деревянного лука — медная стрела.',
          'Вы целитесь в Зулбан Кибурмим (деревянный лук, медная стрела).')
    check('You begin заряжать the железо стрела in the деревянный лук.',
          'Вы накладываете железную стрелу на тетиву деревянного лука.')
    check('You shoot the iron arrow at the goblin from the wooden bow!',
          'Вы выпускаете железную стрелу из деревянного лука в гоблина!')
    check('The goblin shoots the +iron arrow+ at you from the wooden bow.',
          'Гоблин выпускает +железную стрелу+ из деревянного лука в вас.')
    check('The goblin shoots a copper bolt at you from his iron crossbow.',
          'Гоблин выпускает медный болт из железного арбалета в вас.')
    check('You shoot the iron arrow at the goblin!',
          'Вы выпускаете железную стрелу в гоблина!')
    check('The goblin shoots the iron arrow at you!',
          'Гоблин выпускает железную стрелу в вас!')
    check('The goblin begins loading the copper bolt into the iron crossbow with intentions of shooting you.',
          'Гоблин заряжает железный арбалет медным болтом, чтобы выстрелить в вас.')
    check('The goblin finishes loading the copper bolt into the iron crossbow.',
          'Гоблин заканчивает заряжать железный арбалет медным болтом.')
    check('They prepare to shoot you with the copper bolt in the iron crossbow.',
          'Они целятся в вас из железного арбалета (медный болт).')
    check('The iron crossbow is already prepared to shoot.', 'Железный арбалет уже заряжен.')
    check('The wooden bow is already prepared to shoot.', 'Деревянный лук уже заряжен.')
    check('You begin to throw the +iron spear+ at the dwarf.',
          'Вы готовитесь метнуть +железное копьё+ в дварфа.',
          'Готовите бросок в дварфа — +железное копьё+.')
    check('The goblin begins to throw the +iron spear+ at you.',
          'Гоблин готовится метнуть +железное копьё+ в вас.')
    check('The goblin begins to throw the Кирарлимул 30 серебро монета at you.',
          'Гоблин готовится метнуть серебряную монету (Кирарлимул, 30) в вас.')
    check('You begin to throw the «-iron spear-».',
          'Вы готовитесь метнуть «-железное копьё-».',
          'Готовите бросок — «-железное копьё-».')
    check('The goblin shoots the «-iron arrow-» at you!', 'Гоблин выпускает «-железную стрелу-» в вас!')
    check('You begin to throw your iron spear at the goblin.',
          'Вы готовитесь метнуть железное копьё в гоблина.',
          'Готовите бросок в гоблина — железное копьё.')
    check('The goblin begins to throw his iron spear at you.', 'Гоблин готовится метнуть железное копьё в вас.')
    check("You begin to throw the goblin's +iron spear+ at him.",
          'Вы готовитесь метнуть +железное копьё+ гоблина в него.',
          'Готовите бросок в него — +железное копьё+ гоблина.')
    check('The goblin begins to throw your iron spear at you.', 'Гоблин готовится метнуть ваше железное копьё в вас.')
    check('You shoot the iron arrow at the goblin from the oak bow.',
          'Вы выпускаете железную стрелу в гоблина (лук из дуба).')
    check('The goblin shoots the iron arrow at you from the +oak bow+.',
          'Гоблин выпускает железную стрелу в вас (+лук из дуба+).')


def loose_shots(check):
    # 49588 also ends after the ammunition, without a named target.
    check('You shoot the +iron arrow+!', 'Вы выпускаете +железную стрелу+!')
    check('The goblin shoots the +iron arrow+!', 'Гоблин выпускает +железную стрелу+!')
    check('You shoot an iron arrow!', 'Вы выпускаете железную стрелу!')
    check('They shoot a copper bolt!', 'Они выпускают медный болт!')
    check('You shoot the *iron arrows* [2]!', 'Вы выпускаете *железные стрелы* [2]!')
    check('The goblin shoots his *iron arrows* [2]!', 'Гоблин выпускает *железные стрелы* [2]!')
    check('You shoot her +iron bolt+!', 'Вы выпускаете её +железный болт+!')
    check('The dwarf shoots your +iron bolt+!', 'Дварф выпускает ваш +железный болт+!')
    check('You shoot the «-oak arrow-»!', 'Вы выпускаете «-стрелу из дуба-»!')
    check("The goblin shoots the +cat's eye arrow+!", 'Гоблин выпускает +стрелу из кошачьего глаза+!')
    check('You shoot the железо болт from the +железо арбалет+!',
          'Вы выпускаете железный болт из +железного арбалета+!')
    check('The goblin shoots an iron arrow from his wooden bow!',
          'Гоблин выпускает железную стрелу из деревянного лука!')
    check('You shoot the *iron blowdart* from the wooden blowgun!',
          'Вы выпускаете *железный дротик* из деревянной духовой трубки!')
    check('They shoot the железо дротики [3] from the wooden blowgun!',
          'Они выпускают железные дротики [3] из деревянной духовой трубки!')
    check('You shoot the +oak bolt+ with the iron crossbow!', 'Вы выпускаете +болт из дуба+ (железный арбалет)!')
    check('The dwarf shoots the +iron bolt+ with the oak crossbow!',
          'Дварф выпускает +железный болт+ (арбалет из дуба)!')
    check('You shoot the iron arrow from your wooden bow at the goblin!',
          'Вы выпускаете железную стрелу из деревянного лука в гоблина!')
    check('The goblin shoots the iron arrow from his wooden bow at you!',
          'Гоблин выпускает железную стрелу из деревянного лука в вас!')
    check('You shoot the iron arrow at the goblin from the Bow of Dusk!',
          'Вы выпускаете железную стрелу из Bow of Dusk в гоблина!')
    check('The goblin shoots an iron arrow at you from the Bow of Dusk!',
          'Гоблин выпускает железную стрелу из Bow of Dusk в вас!')
    check('You shoot the Moon of Dusk at the warrior from the wooden bow.',
          'Вы выпускаете Moon of Dusk из деревянного лука в воина.')
    check('The goblin shoots the Moon of Dusk at you from his wooden bow.',
          'Гоблин выпускает Moon of Dusk из деревянного лука в вас.')


def ready_shots(check):
    check('Вы прекращаете заряжать the железо стрела.', 'Вы перестаёте накладывать железную стрелу на тетиву.')
    check('The goblin ceases заряжать the +железо стрела+.',
          'Гоблин перестаёт накладывать +железную стрелу+ на тетиву.')
    check('You begin nocking the *iron arrow*.', 'Вы накладываете *железную стрелу* на тетиву.')
    check('They begin nocking their iron arrows [3].', 'Они накладывают железные стрелы [3] на тетиву.')
    check('You finish nocking the iron arrow and prepare to shoot.',
          'Вы наложили железную стрелу на тетиву и готовы стрелять.')
    check('The goblin finishes nocking an iron arrow in his wooden bow and prepares to shoot.',
          'Гоблин заканчивает накладывать железную стрелу на тетиву деревянного лука и готовится к выстрелу.')
    check('You begin loading the iron crossbow.', 'Вы заряжаете железный арбалет.')
    check('The dwarf begins loading her wooden blowgun.', 'Дварф заряжает деревянную духовую трубку.')
    check('You cease loading the +iron crossbow+.', 'Вы перестаёте заряжать +железный арбалет+.')
    check('The goblin ceases loading his oak crossbow.', 'Гоблин перестаёт заряжать арбалет из дуба.')
    check('You finish loading the iron crossbow and prepare to shoot.',
          'Вы зарядили железный арбалет и готовы стрелять.')
    check('The dwarf finishes loading the copper bolt into the iron crossbow and prepares to shoot.',
          'Дварф заканчивает заряжать железный арбалет медным болтом и готовится к выстрелу.')
    check('You prepare to shoot the iron arrow nocked in the wooden bow.',
          'Вы готовитесь к выстрелу. На тетиве деревянного лука — железная стрела.',
          'Вы готовитесь к выстрелу (деревянный лук, железная стрела).')
    check('The dwarf prepares to shoot the +iron arrow+ nocked in his oak bow.',
          'Дварф готовится к выстрелу. На тетиве лука из дуба — +железная стрела+.')
    check('Вы готовитесь выстрелить из the медь стрела заряжена в the деревянный лук.',
          'Вы готовитесь к выстрелу. На тетиве деревянного лука — медная стрела.',
          'Вы готовитесь к выстрелу (деревянный лук, медная стрела).')
    check('The goblin prepares to shoot with the iron arrow nocked in his wooden bow.',
          'Гоблин готовится к выстрелу. На тетиве деревянного лука — железная стрела.')
    check('You prepare to shoot with the iron bolt in your iron crossbow.',
          'Вы готовитесь к выстрелу из железного арбалета (железный болт).')
    check('They prepare to shoot the copper bolt in the +iron crossbow+.',
          'Они готовятся к выстрелу из +железного арбалета+ (медный болт).')
    check('You prepare to shoot the goblin with your wooden bow.', 'Вы целитесь в гоблина из деревянного лука.')
    check('The goblin prepares to shoot you with his +iron crossbow+.', 'Гоблин целится в вас из +железного арбалета+.')


def armor(check):
    # F1370. The continuation of the quick log starts with the shirt itself.
    check('Spinning железная булава бьёт генерал Зулбан Кибурмим в левое плечо, '
          'ушибая the мышца through рубаха из свинохвоста!',
          'Вращаясь, железная булава попадает генералу (Зулбан Кибурмим) в левое плечо, '
          'ушибая мышцу сквозь рубаху из свинохвоста!')
    check('You punch him in the head with your right fist, bruising the muscle through his iron helm!',
          'Вы бьёте его правым кулаком в голову, ушибая мышцу сквозь его железный шлем!')
    check('The goblin punches you in the right hand with his left fist, bruising the muscle through your iron gauntlet!',
          'Гоблин бьёт вас левым кулаком в правую кисть, ушибая мышцу сквозь вашу железную латную рукавицу!')
    check('You strike the goblin in the upper body, bruising the muscle through her iron breastplate!',
          'Вы бьёте гоблина в верхнюю часть тела, ушибая мышцу сквозь её железную кирасу!')
    check('The goblin strikes you in the upper body with his iron mace, bruising the muscle through your *iron breastplate*!',
          'Гоблин бьёт вас железной булавой в верхнюю часть тела, ушибая мышцу сквозь вашу *железную кирасу*!')
    check('You punch the goblin in the left hand with your right fist, bruising the muscle through the *iron gauntlet*!',
          'Вы бьёте гоблина правым кулаком в левую кисть, ушибая мышцу сквозь *железную латную рукавицу*!')


def armor_deflections(check):
    # Hold03114R/logCast:3. The captured report itself contains "кисть,ом".
    check('Королева-консорт Тикут Ликотэстил бьёт вас в левую голень левой кисть,ом но удар отражает Your железные поножи!',
          'Супруга короля (Тикут Ликотэстил) бьёт вас левой рукой в левую голень, '
          'но удар принимают на себя ваши железные поножи!')
    check('Вы бьёте гоблина в правую голень правой кисть,ом но удар отражает his железные поножи!',
          'Вы бьёте гоблина правой рукой в правую голень, но удар принимают на себя его железные поножи!')
    check('Гоблин бьёт вас в голову правой кисть,ом но удар отражает Your +железо шлем+!',
          'Гоблин бьёт вас правой рукой в голову, но удар принимает на себя ваш +железный шлем+!')
    check('Вы бьёте дварфа 2 в левую кисть левой кисть,ом но удар отражает her железо латная рукавица!',
          'Вы бьёте дварфа 2 левой рукой в левую кисть, но удар принимает на себя её железная латная рукавица!')
    check('Гоблин бьёт вас в правую голень левой рукой, но удар отражает Your *железо поножи*!',
          'Гоблин бьёт вас левой рукой в правую голень, но удар принимают на себя ваши *железные поножи*!')
    check('Вы бьёте гоблина в голову правой кистью, но удар отражает his *iron helm*!',
          'Вы бьёте гоблина правой рукой в голову, но удар принимает на себя его *железный шлем*!')
    check('You strike the goblin in the left shin with your left hand, but the attack is deflected by his iron greaves!',
          'Вы бьёте гоблина левой рукой в левую голень, но удар принимают на себя его железные поножи!')
    check('The goblin strikes you in the right shin with his right hand, but it is deflected by your iron greaves!',
          'Гоблин бьёт вас правой рукой в правую голень, но удар принимают на себя ваши железные поножи!')
    check('You strike the dwarf in the left foot, but it is deflected by her *iron boots*!',
          'Вы бьёте дварфа в левую ступню, но удар принимают на себя её *железные сапоги*!')
    check("The goblin strikes you in the hand, but the attack is deflected by your +iron gauntlets+!",
          'Гоблин бьёт вас в кисть, но удар принимают на себя ваши +железные латные рукавицы+!')
    check("The flying iron arrow strikes you in the shin, but it is deflected by your iron greaves!",
          'Железная стрела попадает вам в голень, но удар принимают на себя ваши железные поножи!')
    check("The flying iron arrow strikes the dwarf in the left lower leg, but it is deflected by the dwarf's iron greaves!",
          'Железная стрела попадает дварфу в левую голень, но удар принимают на себя железные поножи дварфа!')


def native_impacts(check):
    check('Дварф 1 царапает Лошадь 1 in the правое заднее копыто, но атака отскакивает!',
          'Дварф 1 царапает лошади 1 правое заднее копыто, но удар приходится вскользь!')
    check('Дварф 1 бьёт Дварф 2 in the левая ступня, но атака проходит мимо!',
          'Дварф 1 бьёт дварфа 2 в левую ступню, но удар проходит насквозь!')
    check('Дварф 1 кусает Лошадь 1 in the правое заднее копыто, но атака отскакивает!',
          'Дварф 1 кусает лошадь 1 за правое заднее копыто, но зубы соскальзывают!')
    for ending, hit in (
        ('но атака отскакивает', 'но удар приходится вскользь'),
        ('но атака проходит мимо', 'но удар проходит насквозь'),
        ('но силы было недостаточно', 'но удар слишком слаб'),
        ('слегка задев цель', 'едва касаясь цели'),
    ):
        check(f'You punch the goblin in the left hand with your right fist, {ending}!',
              f'Вы бьёте гоблина правым кулаком в левую кисть, {hit}!')
        check(f'The goblin punches you in the right hand, {ending}!',
              f'Гоблин бьёт вас кулаком в правую кисть, {hit}!')
    check('You bite the goblin in the neck, but the attack glances away!',
          'Вы кусаете гоблина за шею, но зубы соскальзывают!')
    check('The goblin bites you in the left hand, но атака отскакивает!',
          'Гоблин кусает вас за левую кисть, но зубы соскальзывают!')
    check('The flying iron arrow strikes you in the left wrist, но проходит мимо!',
          'Железная стрела попадает вам в левое запястье, но проходит насквозь!')
    check('The flying iron bolt strikes the goblin in the right arm, но проходит мимо!',
          'Железный болт попадает гоблину в правую руку, но проходит насквозь!')


def protection(check):
    check('The flying iron bolt strikes you in the right hand, but it is deflected by your iron gauntlet!',
          'Железный болт попадает вам в правую кисть, но удар принимает на себя ваша железная латная рукавица!')
    check("You strike the goblin in the head with your iron mace, but the attack is deflected by the goblin's +iron helm+!",
          'Вы бьёте гоблина железной булавой в голову, но удар принимает на себя +железный шлем+ гоблина!')
    check('The goblin punches you in the chest with his right fist, but the attack glances away!',
          'Гоблин бьёт вас правым кулаком в грудь, но удар приходится вскользь!')
    check('You punch the goblin in the head with your left fist, but the attack passes right through!',
          'Вы бьёте гоблина левым кулаком в голову, но удар проходит насквозь!')
    check('The flying iron bolt hits the goblin in the upper body, but it glances away!',
          'Железный болт попадает гоблину в верхнюю часть тела, но отскакивает!')
    check('The flying iron bolt hits you in the upper body, but it passes right through!',
          'Железный болт попадает вам в верхнюю часть тела, но проходит насквозь!')
    check('You strike the goblin in the head from the side with your iron mace, but there is no force!',
          'Вы сбоку бьёте гоблина железной булавой в голову, но удар слишком слаб!')
    check('The goblin bashes you in the left hand with his iron mace from the side, lightly tapping the target!',
          'Гоблин сбоку бьёт вас железной булавой в левую кисть, едва касаясь цели!')
    check('You strike the goblin in the chest with your left fist сбоку, но удар отражает his iron breastplate!',
          'Вы сбоку бьёте гоблина левым кулаком в грудь, но удар принимает на себя его железная кираса!')
    check("Человек 1 колет Человек 3 in the голова with his железо короткий меч, но удар отражает Человек 3's железо шлем!",
          'Человек 1 колет человека 3 железным коротким мечом в голову, но удар принимает на себя железный шлем человека 3!')
    check('The goblin strikes you in the right hand with his iron mace, bruising the muscle through a hole in the iron gauntlet!',
          'Гоблин бьёт вас железной булавой в правую кисть, ушибая мышцу через отверстие в железной латной рукавице!')
    check('You strike the goblin in the head, bruising the muscle through a hole in his *iron helm*!',
          'Вы бьёте гоблина в голову, ушибая мышцу через отверстие в его *железном шлеме*!')
    check('The flying iron bolt strikes you in the upper body, passing through a hole in the iron breastplate!',
          'Железный болт попадает вам в верхнюю часть тела, пролетая через отверстие в железной кирасе!')
    check('The flying iron arrow strikes the dwarf in the left hand, passing through a hole in her iron gauntlet!',
          'Железная стрела попадает дварфу в левую кисть, пролетая через отверстие в её железной латной рукавице!')


def impacts(check):
    check('Сила удара выкручивает правое колено, разрывая на части the мышца and разрывая на части the мышца!',
          'Сила удара выкручивает правое колено, дважды разрывая мышцу!')
    check('Сила удара сгибает правое колено, разрывая на части the мышца and bruising the кость '
          'and разрывая на части the мышца and bruising the кость!',
          'Сила удара сгибает правое колено, дважды разрывая мышцу и дважды ушибая кость!')
    check('Сила удара тянет правый плечевой сустав!',
          'Удар резко оттягивает правый плечевой сустав!')
    check('Сила удара тянет правую переднюю нога, ушибая the кожа!',
          'Удар резко оттягивает правую переднюю ногу, ушибая кожу!')
    check('Сила удара сгибает левую лодыжка, ушибая the мышца and ушибая the мышца!',
          'Сила удара сгибает левую лодыжку, дважды ушибая мышцу!')
    check('Сила удара сгибает правую переднюю нога, разрывая на части the кожа!',
          'Сила удара сгибает правую переднюю ногу, разрывая в клочья кожу!')
    check('Сила удара тянет правую заднюю лапа, ушибая the кожа!',
          'Удар резко оттягивает правую заднюю лапу, ушибая кожу!')
    check('Сила удара выкручивает правый локоть, раздробив кость и раздробив кость!',
          'Сила удара выкручивает правый локоть, дважды раздробив кость!')
    check('You punch the goblin in the левую лодыжка with your right fist!',
          'Вы бьёте гоблина правым кулаком в левую лодыжку!')
    check('The goblin punches you in the правую лодыжка with his left fist!',
          'Гоблин бьёт вас левым кулаком в правую лодыжку!')
    check('The force bends the left ankle, bruising the muscle!',
          'Сила удара сгибает левую лодыжку, ушибая мышцу!')
    check('The force twists your right wrist, tearing the muscle!',
          'Сила удара выкручивает ваше правое запястье, надрывая мышцу!')
    check("The force twists the goblin's right wrist, tearing the muscle!",
          'Сила удара выкручивает правое запястье гоблина, надрывая мышцу!')
    check('The force pulls her left wrist, bruising the muscle!',
          'Удар резко оттягивает её левое запястье, ушибая мышцу!')
    check('Сила удара тянет правую заднюю лапу!',
          'Удар резко оттягивает правую заднюю лапу!')
    check("Сила удара тянет правую кисть, разрывая на части the кожа and bruising the жир "
          "and разрывая на части the правый локоть's мышца and bruising the кость!",
          'Удар резко оттягивает правую кисть, разрывая в клочья кожу, ушибая жировую ткань, '
          'разрывая в клочья мышцу правого локтя и ушибая кость!')
    check('Сила удара тянет левое запястье and эта часть тела раскалывается с кровавым хрустом!',
          'Удар резко оттягивает левое запястье, и эта часть тела раскалывается в брызгах крови!')


def spilling(check):
    check("Айе-айе 1 shakes Собака 1 around by the верх тела, разрывая на части the верх тела's кожа!",
          'Айе-айе 1 хватает собаку 1 за верхнюю часть тела и трясёт, разрывая в клочья кожу!')
    check("The goblin shakes you around by the left arm, tearing the right arm's muscle!",
          'Гоблин трясёт вас, схватив за левую руку, надрывая мышцу правой руки!')
    check("Гидра 1 shakes Тролль 1 around by the низ тела, разрывая на части the низ тела's мышца "
          "и расплёскивая her смердящий кишки!",
          'Гидра 1 хватает тролля 1 за нижнюю часть тела и трясёт, разрывая в клочья мышцу '
          'и выпуская наружу смердящие кишки!')
    check('Гидра 1 кусает Человек 1 in the низ тела, разрывая на части the мышца и расплёскивая her кишки!',
          'Гидра 1 кусает человека 1 за нижнюю часть тела, разрывая в клочья мышцу и выпуская наружу кишки!')
    check('You strike the goblin in the lower body, tearing the muscle and spilling his guts!',
          'Вы бьёте гоблина в нижнюю часть тела, надрывая мышцу и выпуская наружу кишки!')
    check('The goblin strikes you in the lower body, tearing the muscle and spilling your guts!',
          'Гоблин бьёт вас в нижнюю часть тела, надрывая мышцу и выпуская наружу кишки!')
    for adjective, native, plural in (
        ('reeking', 'смердящий', 'смердящие'), ('stinking', 'вонючий', 'вонючие'),
        ('filthy', 'грязный', 'грязные'), ('foul', 'грязный', 'грязные'),
        ('rotten', 'гнилой', 'гнилые'), ('rancid', 'протухший', 'протухшие'),
        ('decomposing', 'разлагающийся', 'разлагающиеся'), ('fetid', 'зловонный', 'зловонные'),
    ):
        check(f'You strike the goblin in the lower body, tearing the muscle and spilling his {adjective} guts!',
              f'Вы бьёте гоблина в нижнюю часть тела, надрывая мышцу и выпуская наружу {plural} кишки!')
        check(f'Гоблин 2 кусает Человек 1 in the низ тела, разрывая на части the мышца и расплёскивая her {native} кишки!',
              f'Гоблин 2 кусает человека 1 за нижнюю часть тела, разрывая в клочья мышцу и выпуская наружу {plural} кишки!')


def force_effects(check):
    check('The force pulls the left hand, bruising the muscle!',
          'Удар резко оттягивает левую кисть, ушибая мышцу!')
    check('The force pulls your right hand, bruising the skin!',
          'Удар резко оттягивает вашу правую кисть, ушибая кожу!')
    check("The force pulls the goblin's right hand, bruising the skin!",
          'Удар резко оттягивает правую кисть гоблина, ушибая кожу!')
    for raw, verb in (('От удара сгибается', 'Сила удара сгибает'),
                      ('От удара скручивается', 'Сила удара выкручивает'),
                      ('От удара отрывается', 'Удар резко оттягивает')):
        check(f'{raw} your левая кисть, ушибая the мышца!',
              f'{verb} вашу левую кисть, ушибая мышцу!')
        check(f"{raw} the goblin's right hand, bruising the muscle!",
              f'{verb} правую кисть гоблина, ушибая мышцу!')
    check('The force pulls your right hand away!', 'Сила удара тянет вашу правую кисть в сторону!')
    check("The force pulls the goblin's left wrist away!", 'Сила удара тянет левое запястье гоблина в сторону!')
    check("The force pulls your left wrist away from the goblin's right hand!",
          'Сила удара оттягивает ваше левое запястье от правой кисти гоблина!')
    check("The force pulls the goblin's right hand away from your left wrist!",
          'Сила удара оттягивает правую кисть гоблина от вашего левого запястья!')
    check('The force pulls the left arm away from the body!', 'Сила удара оттягивает левую руку от тела!')
    check('The force pulls the left hand away from you!', 'Сила удара оттягивает левую кисть от вас!')
    check('The force pulls the +iron spear+ away from you!', 'Сила удара выбивает +железное копьё+ у вас из рук!')
    check('The force pulls the iron spear away from the dwarf 2!', 'Сила удара выбивает железное копьё у дварфа 2 из рук!')
    check('The force pulls the iron spear from your grasp!', 'Сила удара выбивает железное копьё у вас из рук!')
    check("The force pulls the iron spear from the goblin's grasp!", 'Сила удара выбивает железное копьё у гоблина из рук!')
    check('The force pulls the *iron arrow* out of your wound!',
          'Сила удара вырывает *железную стрелу* из вашей раны!')
    check("The force pulls the iron bolt out of the goblin's wound!",
          'Сила удара вырывает железный болт из раны гоблина!')
    check('The force pulls the +iron spear+ out of the wound!', 'Сила удара вырывает +железное копьё+ из раны!')
    check('Сила удара тянет the левая кисть прочь от Гоблин 1!',
          'Сила удара оттягивает левую кисть от гоблина 1!')
    check('The force pulls the iron spear away from your right hand!',
          'Сила удара выбивает железное копьё из вашей правой руки!')
    check("The force pulls the +iron spear+ from the dwarf's left hand!",
          'Сила удара выбивает +железное копьё+ из левой руки дварфа!')
    check("The force pulls the iron mace out of the goblin's hand!",
          'Сила удара выбивает железную булаву из руки гоблина!')
    check('The force pulls the iron mace from the grasp!', 'Сила удара выбивает железную булаву из рук!')
    for pro, gen in (('his', 'него'), ('her', 'неё'), ('their', 'них')):
        check(f'The force pulls the +iron spear+ from {pro} grasp!',
              f'Сила удара выбивает +железное копьё+ у {gen} из рук!')


def damage_amounts(check):
    for action, result in (
        ('breaking away half of the bone', 'отрывая половину кости'),
        ('breaking away most of the muscle', 'отрывая большую часть мышцы'),
        ('breaking away the rest of the skin', 'отрывая остаток кожи'),
        ('breaking away a piece of the bone', 'откалывая кусок кости'),
        ('breaking away a piece of the muscle', 'отрывая кусок мышцы'),
        ('отрывая половину the кость', 'отрывая половину кости'),
        ('отрывая большую часть the мышца', 'отрывая большую часть мышцы'),
        ('отрывая остаток the кожа', 'отрывая остаток кожи'),
        ('отрывая кусок the кость', 'откалывая кусок кости'),
        ('отрывая половину кость', 'отрывая половину кости'),
        ('chipping half of the bone', 'откалывая половину кости'),
        ('tearing apart most of the muscle', 'разрывая в клочья большую часть мышцы'),
        ('tearing half of the muscle', 'надрывая половину мышцы'),
        ('tearing apart the rest of the skin', 'разрывая в клочья остаток кожи'),
        ('shattering half of the bone', 'дробя половину кости'),
        ('разбивая большую часть the кость', 'дробя большую часть кости'),
        ('breaking away a piece of the bone through the +iron gauntlet+',
         'откалывая кусок кости сквозь +железную латную рукавицу+'),
        ('tearing most of the muscle through a hole in the iron gauntlet',
         'надрывая большую часть мышцы через отверстие в железной латной рукавице'),
        ('отрывая половину the кость and ушибая the мышца', 'отрывая половину кости и ушибая мышцу'),
        ('breaking away half of the bone and bruising the muscle', 'отрывая половину кости и ушибая мышцу'),
        ('отколов кусочек the кость', 'откалывая кусочек кости'),
    ):
        check(f'You strike the goblin in the left hand, {action}!', f'Вы бьёте гоблина в левую кисть, {result}!')
        check(f'The goblin strikes you in the right hand, {action}!', f'Гоблин бьёт вас в правую кисть, {result}!')


def torn_items(check):
    check('Your +silk shirt+ is ripped to shreds!', 'Ваша +шёлковая рубаха+ разрывается в клочья!')
    check("The goblin's right glove is ripped to shreds!", 'Правая перчатка гоблина разрывается в клочья!')
    check('The +iron gauntlet+ is ripped to shreds!', '+железная латная рукавица+ разрывается в клочья!')
    check('Your leather gloves are ripped to shreds!', 'Ваши кожаные перчатки разрываются в клочья!')
    check("The goblin's leather gloves are ripped to shreds!", 'Кожаные перчатки гоблина разрываются в клочья!')
    check('Your +iron bolts+ [14] are ripped to shreds!', 'Ваши +железные болты+ [14] разрываются в клочья!')
    check('The железо болты [14] разрывается в клочья!', 'Железные болты [14] разрываются в клочья!')
    check('Your left hand is ripped into loose shreds!', 'Ваша левая кисть разлетается на клочки!')
    check("The goblin's right hand is ripped into loose shreds!", 'Правая кисть гоблина разлетается на клочки!')
    check('Your left hand is torn apart!', 'Ваша левая кисть разрывается на части!')
    check("The goblin's right hand is torn apart!", 'Правая кисть гоблина разрывается на части!')
    check('Your hands are torn apart!', 'Ваши кисти разрываются на части!')
    check('Your right wrist is crushed!', 'Ваше правое запястье раздавлено!')
    check("The goblin's left wrist is crushed!", 'Левое запястье гоблина раздавлено!')
    check('Your *iron helm* is crushed!', 'Ваш *железный шлем* сминается!')
    check("The elf 2's *iron helm* is crushed!", '*железный шлем* эльфа 2 сминается!')
    check('The injured part is ripped to shreds!', 'Повреждённая часть тела разрывается в клочья!')
    check('The main part collapses!', 'Основная часть тела разрушается!')
    check('The injured part collapses!', 'Повреждённая часть тела разрушается!')
    check('The severed part sails off in an arc!', 'Отсечённая часть отлетает по дуге!')
    check('You strike the goblin in the left hand and the main part is crushed!',
          'Вы бьёте гоблина в левую кисть, и основная часть тела раздавлена!')
    check('The dwarf strikes you in the head and the main part is crushed!',
          'Дварф бьёт вас в голову, и основная часть тела раздавлена!')
    check('The dwarf strikes you in the left hand and the part is ripped to shreds!',
          'Дварф бьёт вас в левую кисть, и эта часть тела разрывается в клочья!')
    check('Your nerves are torn apart!', 'Ваши нервы разрываются на части!')
    check("The goblin's nerves are torn apart!", 'Нервы гоблина разрываются на части!')
    for kind, adj in (('upper', 'верхние'), ('lower', 'нижние'), ('front', 'передние'), ('back', 'коренные')):
        check(f'Your {kind} teeth are crushed!', f'Ваши {adj} зубы раздавлены!')
        check(f"The goblin's {kind} teeth are crushed!", f'{adj.capitalize()} зубы гоблина раздавлены!')
    check('The main part проваливается!', 'Основная часть тела разрушается!')
    check('The injured part проваливается!', 'Повреждённая часть тела разрушается!')
    check('You strike the goblin in the left hand and the main part проваливается!',
          'Вы бьёте гоблина в левую кисть, и основная часть тела разрушается!')
    check('The goblin strikes you in the left hand and the main part проваливается!',
          'Гоблин бьёт вас в левую кисть, и основная часть тела разрушается!')
    check('It is a gelding strike!', 'Это кастрирующий удар!')
    check('It is a gelding blow!', 'Это кастрирующий удар!')
    check('The geldables have been torn away!', 'Половые органы оторваны!')


def consequences(check):
    # A comma inside the last sentence must not be joined to the tissue list.
    check('Человек 1 пинает Гоблин 1 in the шея with her левая ступня and раненая часть тела вминается в тело, превращаясь в бесформенное месиво!',
          'Человек 1 бьёт гоблина 1 левой ногой в шею, и повреждённая часть тела вдавливается внутрь, превращаясь в бесформенное месиво!')
    check('Человек 1 колет Гидра 1 in the шестая голова with her железо копьё, разрывая the мышца and повреждая the череп, шестая голова!',
          'Человек 1 колет гидру 1 железным копьём в шестую голову, надрывая мышцу и повреждая череп шестой головы!')
    check('Человек 1 колет Гидра 1 in the третья голова with her {железо копьё}, разрывая the мышца and повреждая the череп, третья голова!',
          'Человек 1 колет гидру 1 {железным копьём} в третью голову, надрывая мышцу и повреждая череп третьей головы!')
    check('You strike the goblin in the left hand, bruising the muscle, chipping the bone and tearing the skin!',
          'Вы бьёте гоблина в левую кисть, ушибая мышцу, откалывая кусочек кости и надрывая кожу!')
    check('The goblin strikes you in the right hand, breaking away a piece of the bone!',
          'Гоблин бьёт вас в правую кисть, откалывая кусок кости!')
    check('The goblin punches you in the head with his right fist, jamming the skull through the brain!',
          'Гоблин бьёт вас правым кулаком в голову, вдавливая череп в мозг!')
    check('You strike the goblin in the head, fracturing the skull and bruising the brain and the injured part collapses!',
          'Вы бьёте гоблина в голову, ломая череп и ушибая мозг, и повреждённая часть тела разрушается!')
    check('The goblin strikes you in the head with his iron mace and the part is crushed!',
          'Гоблин бьёт вас железной булавой в голову, и эта часть тела раздавлена!')
    check('You strike the goblin in the upper body with your iron sword and it is mostly cut away from the rest of the torso!',
          'Вы бьёте гоблина железным мечом в верхнюю часть тела, и эта часть тела почти отделяется от туловища!')
    check('The goblin strikes you in the left hand with his iron sword and the severed part sails off in an arc!',
          'Гоблин бьёт вас железным мечом в левую кисть, и отсечённая часть отлетает по дуге!')
    check('You punch the goblin in the head with your right fist, tearing it!',
          'Вы бьёте гоблина правым кулаком в голову, надрывая ткань!')
    check('The goblin strikes you in the right hand, bruising it!',
          'Гоблин бьёт вас в правую кисть, ушибая эту часть тела!')
    check('You strike the goblin in the left hand, tearing apart the muscle and the injured part is torn apart!',
          'Вы бьёте гоблина в левую кисть, разрывая в клочья мышцу, и повреждённая часть тела разрывается на части!')
    check('The goblin strikes you in the left hand, denting the iron gauntlet!',
          'Гоблин бьёт вас в левую кисть, сминая железную латную рукавицу!')
    check('You strike the goblin in the head, bruising the muscle through the iron helm!',
          'Вы бьёте гоблина в голову, ушибая мышцу сквозь железный шлем!')


def webs(check):
    check('You are caught up in the web!', 'Вы запутываетесь в паутине!')
    check('The goblin is caught up in the web!', 'Гоблин запутывается в паутине!')
    check('The elf 2 was caught up in the web!', 'Эльф 2 запутывается в паутине!')
    check('They are caught up in the web!', 'Они запутываются в паутине!')
    check('You have become entangled in a hidden web!', 'Вы запутываетесь в незаметной паутине!')
    check('The dwarf has become entangled in a hidden web!', 'Дварф запутывается в незаметной паутине!')
    check('You запутывается в незаметной паутине!', 'Вы запутываетесь в незаметной паутине!')
    check('The goblin запутывается в незаметной паутине!', 'Гоблин запутывается в незаметной паутине!')
    check('You are tangled in a web.', 'Вы запутались в паутине.')
    check('The goblin is tangled in a web.', 'Гоблин запутывается в паутине.')
    check('She is tangled in a web.', 'Она запутывается в паутине.')
    check('You are partially webbed!', 'Вы частично опутаны паутиной!')
    check('The goblin is partially webbed!', 'Паутина частично опутывает гоблина!')
    check('You are webbed!', 'Вы в паутине!')
    check('The goblin is webbed!', 'Гоблин в паутине!')
    check('You are partially free of the web.', 'Вы частично выпутываетесь из паутины.')
    check('The goblin is partially free of the web.', 'Гоблин частично выпутывается из паутины.')
    check('You are completely free of the web.', 'Вы выпутались из паутины.')
    check('The goblin is completely free of the web.', 'Гоблин полностью выпутывается из паутины.')
    check('They are completely free of the web.', 'Они полностью выпутываются из паутины.')
    check('The webs make it impossible to stand.', 'Паутина не даёт вам встать.')
    check('You shoot out thick strands of webbing!', 'Вы выпускаете толстые нити паутины!')
    check('The giant cave spider shoots out thick strands of webbing!',
          'Гигантский пещерный паук выпускает толстые нити паутины!')
    check('They shoot out thick strands of webbing!', 'Они выпускают толстые нити паутины!')


def breath(check):
    check('The dwarf 1 hurls a ball of fire!', 'Дварф 1 бросает огненный шар!')
    check('You breathe fire!', 'Вы изрыгаете пламя!')
    check('The dragon breathes fire!', 'Дракон изрыгает пламя!')
    check('They breathe fire!', 'Они изрыгают пламя!')
    check('You breathe dragonfire!', 'Вы изрыгаете драконье пламя!')
    check('The dragon breathes dragonfire!', 'Дракон изрыгает драконье пламя!')
    check('They breathe dragonfire!', 'Они изрыгают драконье пламя!')
    check('You hurl a ball of fire!', 'Вы бросаете огненный шар!')
    check('The goblin hurls a ball of fire!', 'Гоблин бросает огненный шар!')
    check('They hurl a ball of fire!', 'Они бросают огненный шар!')
    check('You are caught in dragonfire!', 'Вы попадаете под струю драконьего пламени!')
    check('The goblin is caught in dragonfire!', 'Гоблин попадает под струю драконьего пламени!')
    check('They are caught in dragonfire!', 'Они попадают под струю драконьего пламени!')
    check('You are caught in a cloud of flames!', 'Вы оказываетесь в облаке пламени!')
    check('The goblin is caught in a cloud of flames!', 'Гоблин оказывается в облаке пламени!')
    check('They were caught in a cloud of flames!', 'Они оказываются в облаке пламени!')
    check('You are caught in a burst of steam!', 'Вы попадаете под струю пара!')
    check('The goblin was caught in a burst of steam!', 'Гоблин попадает под струю пара!')
    check('They are caught in a burst of steam!', 'Они попадают под струю пара!')
    check('You are caught in a lava mist!', 'Вы попадаете в облако раскалённых капель лавы!')
    check('The dwarf is caught in a lava mist!', 'Дварф попадает в облако раскалённых капель лавы!')
    check('They were caught in a lava mist!', 'Они попадают в облако раскалённых капель лавы!')
    check('You are caught in a cloud of smoke!', 'Вы попадаете в облако дыма!')
    check('The goblin was caught in a cloud of steam!', 'Гоблин попадает в облако пара!')
    check('They are caught in a cloud of ash!', 'Они попадают в облако пепла!')
    check('You breathe a cloud of smoke!', 'Вы выдыхаете облако дыма!')
    check('They breathe a cloud of dust!', 'Они выдыхают облако пыли!')
    check('You breathe a cloud of giant cave spider venom!', 'Вы выдыхаете облако яда гигантского пещерного паука!')
    check('They breathe a cloud of ash!', 'Они выдыхают облако пепла!')
    check('You shoot a glob of venom!', 'Вы выплёвываете сгусток яда!')
    check('They shoot a glob of venom!', 'Они выплёвывают сгусток яда!')
    check('You shoot a glob of giant cave spider venom!', 'Вы выплёвываете сгусток яда гигантского пещерного паука!')
    check('They shoot a glob of slime!', 'Они выплёвывают сгусток слизи!')
    check('They are caught in a burst of smoke!', 'Они попадают под струю дыма!')
    check('They are caught in a cloud of venom!', 'Они попадают в облако яда!')
    check('The giant cave spider shoots a glob of venom!', 'Гигантский пещерный паук выплёвывает сгусток яда!')
    check('The dragon breathes a cloud of dust!', 'Дракон выдыхает облако пыли!')
    check('You are caught in a cloud of venom!', 'Вы попадаете в облако яда!')
    check('The goblin was caught in a burst of venom!', 'Гоблин попадает под струю яда!')


def temperature(check):
    check('The goblin 2 is caught in a pool of lava!', 'Гоблин 2 попадает в лужу лавы!')
    for raw, native, player, foe, many in (
        ('freezing', 'замораживаетесь', 'замерзаете', 'замерзает', 'замерзают'),
        ('being frozen solid', 'вмерзаете', 'промерзаете насквозь', 'промерзает насквозь', 'промерзают насквозь'),
        ('blistering', 'покрываетесь пузырями', 'покрываетесь волдырями', 'покрывается волдырями',
         'покрываются волдырями'),
        ('being incinerated', 'сгораете', 'сгораете дотла', 'сгорает дотла', 'сгорают дотла'),
        ('burning alive', 'сгораете заживо', 'сгораете заживо', 'сгорает заживо', 'сгорают заживо'),
        ('burning to death', 'сгораете насмерть', 'погибаете в огне', 'погибает в огне', 'погибают в огне'),
        ('freezing to death', 'замерзаете на смерть', 'замерзаете насмерть', 'замерзает насмерть', 'замерзают насмерть'),
        ('on fire', 'в огне', 'в огне', 'в огне', 'в огне'),
    ):
        check(f'You are {raw}!', f'Вы {player}!')
        check(f'The goblin is {raw}!', f'Гоблин {foe}!')
        check(f'They are {raw}!', f'Они {many}!')
        check(f'You are {native}!', f'Вы {player}!')
        check(f'The goblin is {native}!', f'Гоблин {foe}!')
        check(f'You {native}!', f'Вы {player}!')
    check('You are melting!', 'Вы таете!')
    check('The goblin is melting!', 'Гоблин тает!')
    check('They are melting!', 'Они тают!')
    check('Вы замерзаете на смерть!', 'Вы замерзаете насмерть!')
    check('Зулбан Кибурмим is on fire!', 'Зулбан Кибурмим в огне!')
    check('Урист is freezing!', 'Урист замерзает!')
    check('The general (Зулбан Кибурмим) is on fire!', 'Генерал (Зулбан Кибурмим) в огне!')
    check('Генерал (Зулбан Кибурмим) is on fire!', 'Генерал (Зулбан Кибурмим) в огне!')
    check('The wrestler (Урист) is freezing!', 'Борец (Урист) замерзает!')
    check('The goblin 2 is burning alive!', 'Гоблин 2 сгорает заживо!')
    for hazard, body in (
        ('a pool of lava', 'лужу лавы'), ('a pool of magma', 'лужу магмы'), ('a pool of water', 'лужу воды'),
        ('the flames', 'пламя'), ('the fire', 'огонь'),
    ):
        check(f'You are caught in {hazard}!', f'Вы попадаете в {body}!')
        check(f'The goblin is caught in {hazard}!', f'Гоблин попадает в {body}!')
        check(f'They were caught in {hazard}!', f'Они попадают в {body}!')


def silent_actions(check):
    for adverb in ('silently', 'бесшумно'):
        check(f'You {adverb} attack the goblin!', 'Вы бесшумно атакуете гоблина!')
        check(f'The goblin {adverb} attacks you!', 'Гоблин бесшумно атакует вас!')
        check(f'You {adverb} strike the goblin in the head with your right fist!',
              'Вы бесшумно бьёте гоблина правым кулаком в голову!')
        check(f'The goblin {adverb} strikes you in the head with his right fist!',
              'Гоблин бесшумно бьёт вас правым кулаком в голову!')
        check(f'You {adverb} grab the goblin by the left wrist!',
              'Вы бесшумно хватаете гоблина за левое запястье!')
        check(f'The goblin {adverb} grabs your left hand with his right hand!',
              'Гоблин бесшумно правой рукой хватает вас за левую кисть!')
        check(f'You {adverb} jump away!', 'Вы бесшумно отпрыгиваете!')
        check(f'The goblin {adverb} jumps away!', 'Гоблин бесшумно отпрыгивает!')
        check(f'You {adverb} dodge the attack!', 'Вы бесшумно уклоняетесь от удара!')
        check(f'The goblin {adverb} blocks the attack with his iron shield!',
              'Гоблин бесшумно блокирует удар железным щитом!')
        check(f'You attack the goblin but he {adverb} dodges!',
              'Вы атакуете гоблина, но он бесшумно уклоняется!')
        check(f'The goblin attacks you but you {adverb} dodge!',
              'Гоблин атакует вас, но вы бесшумно уклоняетесь!')
        check(f'The goblin strikes at you but you {adverb} block the attack with your iron shield!',
              'Гоблин пытается ударить вас, но вы бесшумно блокируете удар железным щитом!')
    check('The general Зулбан Кибурмим silently strikes at you!',
          'Генерал (Зулбан Кибурмим) бесшумно пытается ударить вас!')
    check('They silently shoot the +iron bolt+ at the dwarf!',
          'Они бесшумно выпускают +железный болт+ в дварфа!')
    check('The goblin silently attacks you but you dodge!', 'Гоблин бесшумно атакует вас, но вы уклоняетесь!')
    check('You silently miss the goblin!', 'Вы бесшумно промахиваетесь по гоблину!')
    check('The goblin silently misses you!', 'Гоблин бесшумно не попадает в вас!')
    check('The goblin misses at you!', 'Гоблин не попадает в вас!')
    check('You miss at the goblin!', 'Вы промахиваетесь по гоблину!')


def intervention(check):
    check('You miss the dwarf badly!', 'Вы сильно промахиваетесь по дварфу!')
    check('The goblin misses you badly!', 'Гоблин сильно промахивается по вам!')
    check('They miss the goblin badly!', 'Они сильно промахиваются по гоблину!')
    check('The flying iron arrow misses you badly!', 'Железная стрела пролетает далеко мимо вас!')
    for ending in (' badly, blocked by the divine intervention of mighty ',
                   ' , но удар останавливает божественное вмешательство великого божества по имени '):
        check(f'You miss the goblin{ending}Атид!',
              'Вы сильно промахиваетесь по гоблину из-за вмешательства могущественного божества Атид!',
              'Вы сильно промахиваетесь по гоблину. Вмешивается Атид!')
        check(f'The goblin misses you{ending}Атид!',
              'Гоблин сильно промахивается по вам из-за вмешательства могущественного божества Атид!')
        check(f'The flying iron arrow misses the goblin{ending}Атид!',
              'Железная стрела пролетает далеко мимо гоблина из-за вмешательства могущественного божества Атид!')
        check(f'You strike at the goblin{ending}Мел Окна!',
              'Вы пытаетесь ударить гоблина, но могущественное божество Мел Окна останавливает удар!',
              'Вы пытаетесь ударить гоблина. Вмешивается Мел Окна!')
        check(f'The goblin strikes at you{ending}Мел Окна!',
              'Гоблин пытается ударить вас, но могущественное божество Мел Окна останавливает удар!')
        check(f'The goblin misses you with his +iron mace+{ending}Атид!',
              'Гоблин сильно промахивается по вам +железной булавой+ из-за вмешательства могущественного божества Атид!')


def parenthesized_roles(check):
    check('The general (Зулбан Кибурмим) grabs your right hand with his left hand!',
          'Генерал (Зулбан Кибурмим) левой рукой хватает вас за правую кисть!')
    check("You grab the general (Зулбан Кибурмим)'s left hand with your right hand!",
          'Вы правой рукой хватаете генерала (Зулбан Кибурмим) за левую кисть!',
          'Вы правой рукой хватаете Зулбан Кибурмим за левую кисть!')
    check('The wrestler (Урист) strikes you in the head with her left fist!',
          'Борец (Урист) бьёт вас левым кулаком в голову!')
    check('You strike the wrestler (Урист) in the head with your right fist!',
          'Вы бьёте борца (Урист) правым кулаком в голову!',
          'Вы бьёте Урист правым кулаком в голову!')
    check("The force twists the general (Зулбан Кибурмим)'s right wrist!",
          'Сила удара выкручивает правое запястье генерала (Зулбан Кибурмим)!')
    check('You wrestle with the wrestler (Урист)!',
          'Вы боретесь с борцом (Урист)!', 'Вы боретесь с Урист!')


def awareness(check):
    check('The goblin 7 has calmed down.', 'Гоблин 7 успокаивается.')
    check('You have calmed down.', 'Вы успокаиваетесь.')
    check('The goblin has calmed down.', 'Гоблин успокаивается.')
    check('They have calmed down.', 'Они успокаиваются.')
    check('You are aware of your surroundings again.', 'Вы снова понимаете, что происходит вокруг.')
    check('The goblin is aware of his surroundings again.', 'Гоблин снова понимает, что происходит вокруг.')
    check('The dwarf is aware of her surroundings again.', 'Дварф снова понимает, что происходит вокруг.')
    check('The troll is aware of its surroundings again.', 'Тролль снова реагирует на происходящее вокруг.')
    check('They are aware of their surroundings again.', 'Они снова понимают, что происходит вокруг.')
    check('You have sprung from ambush!', 'Вы нападаете из засады!')
    check('The goblin has sprung from ambush!', 'Гоблин нападает из засады!')
    check('They have sprung from ambush!', 'Они нападают из засады!')
    check('You were spotted sneaking around!', 'Вас заметили при попытке прокрасться!')
    check('The goblin was spotted sneaking around!', 'Гоблина заметили при попытке прокрасться!')
    check('They were spotted sneaking around!', 'Их заметили при попытке прокрасться!')
    check('You are stunned by divine power!', 'Божественная сила оглушает вас!')
    check('The goblin is stunned by divine power!', 'Божественная сила оглушает гоблина!')
    check('They are stunned by divine power!', 'Божественная сила оглушает их!')
    check('Many are stunned by divine power!', 'Божественная сила оглушает многих!')
    check('Many are ошеломлен божественной силой!', 'Божественная сила оглушает многих!')
    check('Многие stunned by divine power!', 'Божественная сила оглушает многих!')
    check('You are ошеломлен божественной силой!', 'Божественная сила оглушает вас!')
    check('The dwarf is ошеломлен божественной силой!', 'Божественная сила оглушает дварфа!')


def trances(check):
    check('You have entered a martial trance!', 'Вы впадаете в боевой транс!')
    check('The goblin has entered a martial trance!', 'Гоблин впадает в боевой транс!')
    check('They have entered a martial trance!', 'Они впадают в боевой транс!')
    check('You are in a martial trance.', 'Вы в боевом трансе.')
    check('The dwarf is in a martial trance.', 'Дварф в боевом трансе.')
    check('You have left the martial trance.', 'Вы выходите из боевого транса.')
    check('The goblin has left the martial trance.', 'Гоблин выходит из боевого транса.')
    check('They have left the martial trance.', 'Они выходят из боевого транса.')


def contact(check):
    # Keep both archived reports. DF adds a species label after the owner.
    for who, kind, gen in (('Тролль', 'тролль', 'тролля'), ('Человек', 'человек', 'человека')):
        check(f"Яд гигантского пещерного паука проникает в {who} 1's {kind} кровяной!",
              f'Яд гигантского пещерного паука попадает в кровь {gen} 1!')
    check('Giant cave spider venom is injected into your blood!',
          'Яд гигантского пещерного паука попадает в вашу кровь!')
    check("The giant cave spider venom is injected into the goblin's goblin blood!",
          'Яд гигантского пещерного паука попадает в кровь гоблина!')
    check("The giant cave spider's venom is injected into the dwarf 2's blood!",
          'Яд гигантского пещерного паука попадает в кровь дварфа 2!')
    check('The giant cave spider venom проникает в your human blood!',
          'Яд гигантского пещерного паука попадает в вашу кровь!')
    check("Your venom is injected into the troll's blood!", 'Ваш яд попадает в кровь тролля!')
    check("The goblin's venom is injected into your left hand!", 'Яд гоблина попадает в вашу левую кисть!')
    check('The giant cave spider venom is sucked out of the wound!',
          'Яд гигантского пещерного паука высасывается из раны!')
    check('The venom is sucked out of your wound!', 'Яд высасывается из вашей раны!')
    check("The venom is sucked out of the dwarf's wound!", 'Яд высасывается из раны дварфа!')
    check('The giant cave spider venom высасывается из раны!',
          'Яд гигантского пещерного паука высасывается из раны!')
    check('Your blood flows over the +iron shield+!', 'Ваша кровь стекает по +железному щиту+!')
    check("The blood flows over the goblin's right hand!", 'Кровь стекает по правой кисти гоблина!')
    check('The blood flows over your left hand!', 'Кровь стекает по вашей левой кисти!')
    check("The goblin's blood splatters over the dwarf's left hand!",
          'Кровь гоблина забрызгивает левую кисть дварфа!')
    check('The goblin blood splatters over your iron shield!', 'Кровь гоблина забрызгивает ваш железный щит!')
    check('Your blood splatters over the iron shield!', 'Ваша кровь забрызгивает железный щит!')
    check("The goblin's blood pours over the iron gauntlet!",
          'Кровь гоблина льётся на железную латную рукавицу!')
    check('The blood pours over your right hand!', 'Кровь льётся на вашу правую кисть!')
    check('Your tears flow over the left hand!', 'Ваши слёзы стекают по левой кисти!')
    check("The dust crumbles over the goblin's iron helm!", 'Пыль осыпается на железный шлем гоблина!')
    check('The dust crumbles over your iron helm!', 'Пыль осыпается на ваш железный шлем!')
    check('The кровь стекает по your правая кисть!', 'Кровь стекает по вашей правой кисти!')
    check("Кровь гоблина забрызгивает Дварф 1's железо щит!", 'Кровь гоблина забрызгивает железный щит дварфа 1!')
    check('The blood льётся на your железо латная рукавица!', 'Кровь льётся на вашу железную латную рукавицу!')
    check("The goblin 2's goblin blood flows over your right hand!",
          'Кровь гоблина 2 стекает по вашей правой кисти!')
    check("Your human blood splatters over the goblin's +iron helm+!",
          'Ваша кровь забрызгивает +железный шлем+ гоблина!')
    check("The giant cave spider 1's giant cave spider venom is injected into the troll 2's troll blood!",
          'Яд гигантского пещерного паука 1 попадает в кровь тролля 2!')
    check('The giant cave spider venom is injected into the troll blood!',
          'Яд гигантского пещерного паука попадает в кровь тролля!')
    check('Your dust crumbles over the iron helm!', 'Ваша пыль осыпается на железный шлем!')
    check("The water flows over the human 3's body!", 'Вода стекает по телу человека 3!')


def mixed_fluids(check):
    check('Ваша кровь splatters over the iron shield!', 'Ваша кровь забрызгивает железный щит!')
    check('Её кровь splatters over your iron shield!', 'Её кровь забрызгивает ваш железный щит!')
    check('Ваши слёзы flow over the left cheek!', 'Ваши слёзы стекают по левой щеке!')
    check('Его слёзы flow over the right cheek!', 'Его слёзы стекают по правой щеке!')
    check('Их пыль crumbles over the iron helm!', 'Их пыль осыпается на железный шлем!')
    check('Ваша пыль crumbles over the iron helm!', 'Ваша пыль осыпается на железный шлем!')
    check("Ваша кровь splatters over the goblin 2's left hand!", 'Ваша кровь забрызгивает левую кисть гоблина 2!')
    check('Её кровь splatters over your left hand!', 'Её кровь забрызгивает вашу левую кисть!')


def injuries(check):
    check('A ligament in the left wrist has been sprained!', 'Растяжение связки в области левого запястья!')
    check('A tendon in the right hand has been strained!', 'Растяжение сухожилия в области правой кисти!')
    check('A ligament has been torn!', 'Разрыв связки!')
    check('A tendon has been bruised!', 'Ушиб сухожилия!')
    check('A sensory nerve has been severed!', 'Рассечение чувствительного нерва!')
    check('A motor nerve in the left leg has been severed!', 'Рассечение двигательного нерва в области левой ноги!')
    check('Many nerves have been severed!', 'Рассечение множества нервов!')
    check('A major artery has been opened by the attack!', 'Разрыв крупной артерии!')
    check('An artery in the right arm has been opened by the attack!',
          'Разрыв артерии в области правой руки!')
    check('A ligament in your left wrist has been sprained!',
          'Растяжение связки в области вашего левого запястья!')
    check("A tendon in the goblin's right hand has been strained!",
          'Растяжение сухожилия в области правой кисти гоблина!')
    check('Your left wrist has been bruised!', 'Ушиб вашего левого запястья!')
    check("The goblin's right hand has been bruised!", 'Ушиб правой кисти гоблина!')
    check('Your ligament has been torn!', 'Разрыв вашей связки!')
    check('His ligament has been torn!', 'Разрыв его связки!')
    check('A tendon in your right hand has been strained and a ligament has been sprained!',
          'Растяжение сухожилия в области вашей правой кисти и растяжение связки!')
    check('A tendon in her left hand has been torn and a ligament has been sprained!',
          'Разрыв сухожилия в области её левой кисти и растяжение связки!')
    check('Связка in the правое запястье has been растянута and сухожилие has been растянуто!',
          'Растяжение связки в области правого запястья и растяжение сухожилия!')
    check('Чувствительный нерв has been отсечены!', 'Рассечение чувствительного нерва!')
    check('Множество нервов have been отсечены!', 'Рассечение множества нервов!')
    check('A ligament in your first finger, right hand has been sprained!',
          'Растяжение связки в области вашего первого пальца правой кисти!')
    check("A tendon in the генерал Зулбан Кибурмим's right hand has been strained!",
          'Растяжение сухожилия в области правой кисти генерала (Зулбан Кибурмим)!')
    check('Артерия in the левая голень has been opened by the attack, множество нервов have been severed, '
          'связка has been разорвана and сухожилие has been разорвана!',
          'Разрыв артерии в области левой голени, рассечение множества нервов, разрыв связки и разрыв сухожилия!')


def injury_chains(check):
    # 3800 and 3802 can replace the participle or the entire predicate.
    for source, diagnosis in (
        ('An artery in {} рассечено ударом', 'Разрыв артерии'),
        ('A major artery in {} рассечено ударом', 'Разрыв крупной артерии'),
        ('A sensory nerve in {} has отсечены', 'Рассечение чувствительного нерва'),
        ('A motor nerve in {} имеет отсечены', 'Рассечение двигательного нерва'),
        ('Many nerves in {} have отсечены', 'Рассечение множества нервов'),
        ('A tendon in {} имеет been bruised', 'Ушиб сухожилия'),
        ('A ligament in {} имеет been растянута', 'Растяжение связки'),
        ('A tendon in {} имеет been растянуто', 'Растяжение сухожилия'),
    ):
        check(source.format('your right wrist') + '!', diagnosis + ' в области вашего правого запястья!')
        check(source.format("the goblin 2's left hand") + '!', diagnosis + ' в области левой кисти гоблина 2!')
    check('A major artery рассечено ударом!', 'Разрыв крупной артерии!')
    check('Крупная артерия in the правая рука рассечено ударом!', 'Разрыв крупной артерии в области правой руки!')
    check('Many nerves have отсечены!', 'Рассечение множества нервов!')
    check('A motor nerve has отсечены!', 'Рассечение двигательного нерва!')
    check('A ligament in your left wrist has been torn и a tendon has been strained!',
          'Разрыв связки в области вашего левого запястья и растяжение сухожилия!')
    check("A ligament in the goblin's right wrist has been torn и a tendon has been strained!",
          'Разрыв связки в области правого запястья гоблина и растяжение сухожилия!')
    check('Артерия in the левая голень рассечено ударом, множество нервов have отсечены, '
          'связка has been разорвана and сухожилие has been разорвана!',
          'Разрыв артерии в области левой голени, рассечение множества нервов, разрыв связки и разрыв сухожилия!')
    check('An artery in your right arm рассечено ударом и many nerves have been severed!',
          'Разрыв артерии в области вашей правой руки и рассечение множества нервов!')
    check('A tendon has been torn and a ligament in your first finger, left hand has been sprained!',
          'Разрыв сухожилия и растяжение связки в области вашего первого пальца левой кисти!')
    check("A tendon has been torn and a ligament in the dwarf 1's second finger, right hand has been sprained!",
          'Разрыв сухожилия и растяжение связки в области второго пальца правой кисти дварфа 1!')
    check('An artery in your left arm has been opened by the attack, and a tendon in your left wrist has been torn!',
          'Разрыв артерии в области вашей левой руки и разрыв сухожилия в области вашего левого запястья!')
    check("An artery in the dwarf's left arm has been opened by the attack, и a ligament in his left hand has been torn!",
          'Разрыв артерии в области левой руки дварфа и разрыв связки в области его левой кисти!')


def injury_sites(check):
    # Arena records can identify which of several heads was injured.
    check('Сухожилие in the правое истинное реброs has been разорвана!',
          'Разрыв сухожилия в области правых истинных рёбер!')
    check('Сухожилие in the череп, шестая голова has been разорвана!',
          'Разрыв сухожилия в области черепа шестой головы!')
    check('Сухожилие in the левое истинное реброs has been разорвана!',
          'Разрыв сухожилия в области левых истинных рёбер!')
    check('Сухожилие in the череп, третья голова has been разорвана!',
          'Разрыв сухожилия в области черепа третьей головы!')
    check('Сухожилие in the левое ложное реброs has been разорвана!',
          'Разрыв сухожилия в области левых ложных рёбер!')
    check('Сухожилие in the правое ложное реброs has been разорвана!',
          'Разрыв сухожилия в области правых ложных рёбер!')
    check('A tendon in your skull, third head has been torn!', 'Разрыв сухожилия в области вашего черепа третьей головы!')
    check("The hydra's skull, sixth head has been bruised!", 'Ушиб черепа шестой головы гидры!')
    check('Your правое свободное реброs have been broken!', 'Переломы ваших правых свободных рёбер!')
    check("The goblin's левое свободное реброs have been broken!", 'Переломы левых свободных рёбер гоблина!')
    check('Артерия in the низ тела has been opened by the attack!',
          'Разрыв артерии в области нижней части тела!')
    check('Артерия in the верх тела has been opened by the attack!',
          'Разрыв артерии в области верхней части тела!')
    for source, diagnosis, yours, theirs in (
        ('chest has been bruised', 'Ушиб', 'вашей груди', 'груди'),
        ('spine has been broken', 'Перелом', 'вашего позвоночника', 'позвоночника'),
        ('spinal cord has been severed', 'Рассечение', 'вашего спинного мозга', 'спинного мозга'),
        ('ribs have been broken', 'Переломы', 'ваших рёбер', 'рёбер'),
        ('rib has been fractured', 'Трещина', 'вашего ребра', 'ребра'),
        ('ribs have been fractured', 'Трещины', 'ваших рёбер', 'рёбер'),
        ('ligaments have been torn', 'Разрыв', 'ваших связок', 'связок'),
        ('tendons have been strained', 'Растяжение', 'ваших сухожилий', 'сухожилий'),
        ('arteries have been opened by the attack', 'Разрыв', 'ваших артерий', 'артерий'),
        ('vein has been torn', 'Разрыв', 'вашей вены', 'вены'),
        ('veins have been torn', 'Разрыв', 'ваших вен', 'вен'),
        ('bones have been broken', 'Переломы', 'ваших костей', 'костей'),
        ('nerve tissue has been torn', 'Разрыв', 'вашей нервной ткани', 'нервной ткани'),
        ('left shin has been broken', 'Перелом', 'вашей левой голени', 'левой голени'),
        ('right hand has been severed', 'Отсечение', 'вашей правой кисти', 'правой кисти'),
        ('toes have been bruised', 'Ушиб', 'ваших пальцев ног', 'пальцев ног'),
        ('жир has been ушиблена', 'Ушиб', 'вашей жировой ткани', 'жировой ткани'),
        ('правое предплечье has been сломано', 'Перелом', 'вашего правого предплечья', 'правого предплечья'),
        ('рёбра have been сломаны', 'Переломы', 'ваших рёбер', 'рёбер'),
    ):
        check(f'Your {source}!', f'{diagnosis} {yours}!')
        check(f"The goblin 2's {source}!", f'{diagnosis} {theirs} гоблина 2!')
    check('A bone in your chest has been fractured!', 'Трещина кости в области вашей груди!')
    check("A bone in the dwarf 1's chest has been fractured!", 'Трещина кости в области груди дварфа 1!')
    check("A ligament in your left hand's second finger has been sprained!",
          'Растяжение связки в области вашего второго пальца левой кисти!')
    check("A ligament in the goblin's left hand's second finger has been sprained!",
          'Растяжение связки в области второго пальца левой кисти гоблина!')
    check("Your left hand's first finger has been bruised!", 'Ушиб вашего первого пальца левой кисти!')
    check("The goblin's left hand's first finger has been bruised!", 'Ушиб первого пальца левой кисти гоблина!')
    check('Your left hand and right foot have been bruised!', 'Ушиб вашей левой кисти и правой ступни!')
    check("The dwarf 1's right hand and your left wrist have been bruised!",
          'Ушиб правой кисти дварфа 1 и вашего левого запястья!')
    check('Your left wrist and his right hand have been bruised!', 'Ушиб вашего левого запястья и его правой кисти!')
    check('A tendon and a ligament have been torn!', 'Разрыв сухожилия и связки!')
    check('A ligament in your left wrist and a tendon in your right hand have been torn!',
          'Разрыв связки в области вашего левого запястья и сухожилия в области вашей правой кисти!')
    check("A ligament in the dwarf 1's left wrist and a tendon in the goblin 2's right hand have been torn!",
          'Разрыв связки в области левого запястья дварфа 1 и сухожилия в области правой кисти гоблина 2!')
    check('Your right arm has been broken and a sensory nerve has been severed!',
          'Перелом вашей правой руки и рассечение чувствительного нерва!')
    check('A motor nerve in his left hand has been severed and a tendon in his right arm has been torn!',
          'Рассечение двигательного нерва в области его левой кисти и разрыв сухожилия в области его правой руки!')
    check('Your left wrist has been bruised and her right leg has been broken!',
          'Ушиб вашего левого запястья и перелом её правой ноги!')
    check('Его левое запястье has been ушиблено!', 'Ушиб его левого запястья!')
    check('Ваша правая кисть has been ушиблена!', 'Ушиб вашей правой кисти!')


def bleeding(check):
    check('The goblin is bleeding heavily.', 'У гоблина сильное кровотечение.')  # P1-06
    check('You are bleeding heavily!', 'У вас сильное кровотечение!')
    check('You are no longer bleeding.', 'У вас прекратилось кровотечение.')  # P1-07
    check('The goblin is no longer bleeding.', 'У гоблина прекратилось кровотечение.')
    check('You begin to bleed!', 'У вас начинается кровотечение!')
    check('The goblin starts bleeding!', 'У гоблина начинается кровотечение!')
    check('You are bleeding.', 'У вас кровотечение.')
    check('She is bleeding.', 'У неё кровотечение.')
    check('You stop bleeding.', 'У вас прекращается кровотечение.')
    check('He stops bleeding.', 'У него прекращается кровотечение.')
    check('You have stopped bleeding.', 'У вас прекратилось кровотечение.')
    check('They are no longer bleeding.', 'У них прекратилось кровотечение.')
    check('You have less bleeding.', 'У вас кровотечение ослабевает.')
    check('The goblin has less bleeding.', 'У гоблина кровотечение ослабевает.')
    check('You have bled to death.', 'Вы умираете от потери крови.')
    check('Гоблин 1 has истёк кровью.', 'Гоблин 1 умирает от потери крови.')
    check('The королева-консорт Тикут Ликотэстил has stopped bleeding.',
          'У супруги короля (Тикут Ликотэстил) прекратилось кровотечение.')


def bleeding_sites(check):
    check('Your right hand is bleeding heavily.', 'У вас сильно кровоточит правая кисть.')
    check("The goblin's left wrist is bleeding heavily.", 'У гоблина сильно кровоточит левое запястье.')
    check('Your left hand is no longer bleeding.', 'У вас левая кисть больше не кровоточит.')
    check("The goblin's right hand has stopped bleeding!", 'У гоблина правая кисть больше не кровоточит!')
    check('Your left wrist starts bleeding!', 'У вас начинает кровоточить левое запястье!')
    check('Her left wrist starts bleeding!', 'У неё начинает кровоточить левое запястье!')
    check('Your right hand is bleeding.', 'У вас кровоточит правая кисть.')
    check('His right hand is bleeding!', 'У него кровоточит правая кисть!')
    check('Your wounds stop bleeding!', 'У вас раны перестают кровоточить!')
    check('His wounds are no longer bleeding!', 'У него раны больше не кровоточат!')
    check('You begin bleeding from the right hand!', 'У вас начинает кровоточить правая кисть!')
    check('The goblin begins to bleed from the right arm!', 'У гоблина начинает кровоточить правая рука!')
    check('You are bleeding heavily from your upper body!', 'У вас сильно кровоточит верхняя часть тела!')
    check('The goblin is bleeding from his right arm!', 'У гоблина кровоточит правая рука!')
    check('Your bleeding has stopped.', 'У вас прекратилось кровотечение.')
    check("The goblin's bleeding stops.", 'У гоблина прекращается кровотечение.')
    check('You have started bleeding!', 'У вас началось кровотечение!')
    check('The goblin has started bleeding!', 'У гоблина началось кровотечение!')
    check('You have уже меньше истекает кровью.', 'У вас кровотечение ослабевает.')
    check('The goblin has уже меньше истекает кровью.', 'У гоблина кровотечение ослабевает.')


def multiple_wounds(check):
    for source, noun in (
        ('fists', 'кулаки'), ('left fists', 'левые кулаки'), ('right talons', 'правые когти'),
        ('front teeth', 'передние зубы'), ('both hands', 'обе кисти'), ('both feet', 'обе ступни'),
        ('both wrists', 'оба запястья'), ('left hand and right foot', 'левая кисть и правая ступня'),
        ('right hand, left wrist and right foot', 'правая кисть, левое запястье и правая ступня'),
        ('first finger, left hand and right wrist', 'первый палец левой кисти и правое запястье'),
    ):
        check(f'Your {source} are bleeding!', f'У вас кровоточат {noun}!')
        check(f"The goblin 2's {source} have stopped bleeding!", f'У гоблина 2 {noun} больше не кровоточат!')
        check(f'You are bleeding heavily from your {source}.', f'У вас сильно кровоточат {noun}.')
        check(f'The dwarf begins bleeding from his {source}.', f'У дварфа начинают кровоточить {noun}.')
    check('Your right hand and your left wrist are bleeding.', 'У вас кровоточат правая кисть и левое запястье.')
    check('The goblin is bleeding from the right hand and the left wrist!',
          'У гоблина кровоточат правая кисть и левое запястье!')
    check('The dwarf is bleeding from his right hand and his left hand!',
          'У дварфа кровоточат правая кисть и левая кисть!')
    check("The goblin's right hand and the goblin's left wrist are bleeding.",
          'У гоблина кровоточат правая кисть и левое запястье.')
    check("The goblin's left hand's first finger is bleeding!", 'У гоблина кровоточит первый палец левой кисти!')
    check("Your left hand's first finger is bleeding!", 'У вас кровоточит первый палец левой кисти!')
    check("The dwarf 1's right foot's fifth toe has stopped bleeding.",
          'У дварфа 1 пятый палец правой ступни больше не кровоточит.')
    check("Her left hand's thumb is bleeding!", 'У неё кровоточит большой палец левой кисти!')
    check("The vampire 2's right hand's thumb starts bleeding!", 'У вампира 2 начинает кровоточить большой палец правой кисти!')
    check('You start to bleed!', 'У вас начинается кровотечение!')
    check('The goblin starts to bleed!', 'У гоблина начинается кровотечение!')
    check('Your nose starts to bleed!', 'У вас начинает кровоточить нос!')
    check('Her nose starts to bleed!', 'У неё начинает кровоточить нос!')
    check('You have begun bleeding!', 'У вас началось кровотечение!')
    check('The goblin has begun bleeding!', 'У гоблина началось кровотечение!')
    check('You have started to bleed!', 'У вас началось кровотечение!')
    check('The dwarf has started to bleed!', 'У дварфа началось кровотечение!')
    check('Your left forearm is bleeding badly!', 'У вас сильно кровоточит левое предплечье!')
    check('The dwarf is bleeding badly from her right hand!', 'У дварфа сильно кровоточит правая кисть!')
    check('The left hand is bleeding.', 'Кровоточит левая кисть.')
    check('A major artery is bleeding!', 'Кровоточит крупная артерия!')
    check('The wound is bleeding.', 'Кровоточит рана.')
    check('His wounds are bleeding.', 'У него кровоточат раны.')
    check('The right hand is no longer bleeding.', 'Правая кисть больше не кровоточит.')
    check('Урист, Miner is bleeding.', 'У шахтёра Урист кровотечение.')
    check('The hunter Урист is bleeding.', 'У охотника (Урист) кровотечение.')
    check('My left arm is bleeding!', 'У меня кровоточит левая рука!')
    check('Your left hand и правая кисть are bleeding!', 'У вас кровоточат левая кисть и правая кисть!')
    check('Его правая кисть is bleeding!', 'У него кровоточит правая кисть!')
    check('Ваша правая кисть has stopped bleeding!', 'У вас правая кисть больше не кровоточит!')


def fatal_wounds(check):
    # The executable can replace only the part after "has"/"have".
    for source, native, player, foe in (
        ('succumbed to infection', 'умер от заражения',
         'Вы умираете от заражения', 'Гоблин 2 умирает от заражения'),
        ('been hacked to pieces', 'порублен на куски',
         'Вас рубят на куски', 'Гоблина 2 рубят на куски'),
        ('been crushed by a drawbridge', 'раздавлен мостом',
         'Вас насмерть придавливает подъёмный мост', 'Гоблина 2 насмерть придавливает подъёмный мост'),
        ('been scalded to death', 'был ошпарен насмерть',
         'Вас ошпаривает насмерть', 'Гоблина 2 ошпаривает насмерть'),
        ('been crushed under the collapsing ceiling', 'раздавлен обрушившимся потолком',
         'Вас насмерть придавливает обрушившийся потолок', 'Гоблина 2 насмерть придавливает обрушившийся потолок'),
        ('been killed by falling rocks', 'убит камнепадом',
         'Вы погибаете при камнепаде', 'Гоблин 2 погибает при камнепаде'),
        ('been killed by a vehicle', 'был сбит вагонеткой',
         'Вас насмерть сбивает вагонетка', 'Гоблина 2 насмерть сбивает вагонетка'),
        ('been killed by a flying object', 'был убит летящим предметом',
         'Вас убивает летящий предмет', 'Гоблина 2 убивает летящий предмет'),
        ('been killed by a trap', 'убит ловушкой',
         'Вы погибаете в ловушке', 'Гоблин 2 погибает в ловушке'),
        ('died after colliding with an obstacle', 'умер от столкновения с препятствием',
         'Вы погибаете при столкновении с препятствием', 'Гоблин 2 погибает при столкновении с препятствием'),
        ('been impaled on spikes', 'был насажен на колья',
         'Вы погибаете, напоровшись на колья', 'Гоблин 2 погибает, напоровшись на колья'),
        ('been drained of blood', 'был обескровлен',
         'У вас выпили всю кровь', 'У гоблина 2 выпили всю кровь'),
    ):
        check(f'You have {source}.', player + '.')
        check(f'The goblin 2 has {source}.', foe + '.')
        check(f'Вы have {native}.', player + '.')
        check(f'Гоблин 2 has {native}.', foe + '.')
    check('She has been killed by a flying object!', 'Её убивает летящий предмет!')
    check('They have died after colliding with an obstacle.', 'Они погибают при столкновении с препятствием.')
    check('They have succumbed to infection.', 'Они умирают от заражения.')
    check('He has been drained of blood!', 'У него выпили всю кровь!')
    check('The королева-консорт Тикут Ликотэстил has been killed by a vehicle.',
          'Супругу короля (Тикут Ликотэстил) насмерть сбивает вагонетка.')
    check('Урист, Miner has been crushed by a drawbridge.', 'Шахтёра Урист насмерть придавливает подъёмный мост.')
    check('The goblin 2 has bled to death.', 'Гоблин 2 умирает от потери крови.')
    check('The goblin 2 has been shot and killed!', 'Гоблин 2 погибает от выстрела!')
    check('You have been shot and killed!', 'Вы погибаете от выстрела!')
    check('They have suffocated.', 'Они задыхаются и умирают.')


def fatal_exposure(check):
    for source, native, player, foe in (
        ('solidified', 'окаменел',
         'Вы затвердеваете', 'Дварф 1 затвердевает'),
        ('died in the heat', 'погиб от жара',
         'Вы погибаете от жара', 'Дварф 1 погибает от жара'),
        ('condensed', 'сконденсировался',
         'Вы конденсируетесь', 'Дварф 1 конденсируется'),
        ('been encased in ice', 'вмёрз в лёд',
         'Вас сковывает лёд', 'Дварфа 1 сковывает лёд'),
        ('frozen to death', 'замёрз насмерть',
         'Вы замерзаете насмерть', 'Дварф 1 замерзает насмерть'),
        ('been encased in cooling lava', 'погребён застывшей лавой',
         'Вас погребает застывающая лава', 'Дварфа 1 погребает застывающая лава'),
        ('been encased in cooling magma', 'погребён в застывшей магме',
         'Вас погребает застывающая магма', 'Дварфа 1 погребает застывающая магма'),
        ('starved to death', 'умер от голода',
         'Вы умираете от голода', 'Дварф 1 умирает от голода'),
        ('died of thirst', 'умер от жажды',
         'Вы умираете от жажды', 'Дварф 1 умирает от жажды'),
        ('been scared to death', 'был напуган до смерти',
         'Вы умираете от страха', 'Дварф 1 умирает от страха'),
        ('died in the dark', 'умер во тьме',
         'Вы умираете во тьме', 'Дварф 1 умирает во тьме'),
        ('burned up in dragon fire', 'сгорел в огне дракона',
         'Вы сгораете в драконьем пламени', 'Дварф 1 сгорает в драконьем пламени'),
        ('boiled', 'сварился',
         'Вы закипаете', 'Дварф 1 закипает'),
        ('drowned', 'утонул',
         'Вы тонете', 'Дварф 1 тонет'),
        ('burned up in magma', 'сгорел в магме',
         'Вы сгораете в магме', 'Дварф 1 сгорает в магме'),
        ('burned up in a magma mist', 'сгорел в тумане магмы',
         'Вы сгораете в облаке раскалённых капель магмы', 'Дварф 1 сгорает в облаке раскалённых капель магмы'),
        ('burned to death', 'сгорел заживо',
         'Вы сгораете заживо', 'Дварф 1 сгорает заживо'),
    ):
        check(f'You have {source}.', player + '.')
        check(f'The dwarf 1 has {source}.', foe + '.')
        check(f'Вы have {native}.', player + '.')
        check(f'Дварф 1 has {native}.', foe + '.')
    check('They have been encased in cooling magma!', 'Их погребает застывающая магма!')
    check('She has been encased in ice.', 'Её сковывает лёд.')
    check('They have frozen to death.', 'Они замерзают насмерть.')
    check('The general (Зулбан Кибурмим) has burned up in dragon fire.',
          'Генерал (Зулбан Кибурмим) сгорает в драконьем пламени.')
    check('The goblin 7 has been scared to death!', 'Гоблин 7 умирает от страха!')
    check('Урист, Miner has died of thirst.', 'Шахтёр Урист умирает от жажды.')
    check('They have died in the heat.', 'Они погибают от жара.')
    check('You have melted.', 'Вы плавитесь.')
    check('Человек 3 has растаял.', 'Человек 3 плавится.')


def final_events(check):
    for source, native, verb in (
        ('been slaughtered', 'был забит', 'забивают'),
        ('been executed', 'был казнён', 'казнят'),
        ('been beheaded', 'обезглавлен', 'обезглавливают'),
        ('been executed by being left out in the air', 'казнён через оставление на воздухе',
         'казнят, оставив на воздухе'),
        ('been executed by drowning', 'казнён через утопление', 'казнят через утопление'),
        ('been crucified', 'был распят', 'распинают'),
        ('been buried alive', 'погребён заживо', 'хоронят заживо'),
        ('been burned alive', 'сожжён заживо', 'сжигают заживо'),
        ('been fed to beasts', 'скормлен животным', 'отдают на растерзание зверям'),
    ):
        check(f'You have {source}.', f'Вас {verb}.')
        check(f'The goblin 7 has {source}.', f'Гоблина 7 {verb}.')
        check(f'Вы have {native}.', f'Вас {verb}.')
        check(f'Гоблин 7 has {native}.', f'Гоблина 7 {verb}.')
    check('You have vanished.', 'Вы пропадаете без вести.')
    check('The goblin 7 has vanished.', 'Гоблин 7 пропадает без вести.')
    check('Дварф 1 has пропал без вести.', 'Дварф 1 пропадает без вести.')
    check('They have vanished!', 'Они пропадают без вести!')
    # 31551 and 50010 use the crushing sense in the death notice.
    check('You have collapsed.', 'Вас раздавило.')
    check('The goblin 7 has collapsed.', 'Гоблина 7 раздавило.')
    check('They have collapsed!', 'Их раздавило!')
    check('Дварф 1 has задавлен.', 'Дварфа 1 раздавило.')
    check('Вы have задавлен.', 'Вас раздавило.')
    check('You have leapt from a great height.', 'Вы прыгаете с большой высоты.')
    check('The dwarf 1 has leapt from a great height.', 'Дварф 1 прыгает с большой высоты.')
    check('They have leapt from a great height.', 'Они прыгают с большой высоты.')
    check('Гоблин 7 has прыгнул с большой высоты.', 'Гоблин 7 прыгает с большой высоты.')
    check('You have been put to rest.', 'Вы обретаете покой.')
    check('The goblin has been put to rest.', 'Гоблин обретает покой.')
    check('They have been put to rest.', 'Они обретают покой.')
    check('Дварф 1 has обрёл покой.', 'Дварф 1 обретает покой.')
    check('The cow has been slaughtered.', 'Корову забивают.')
    check('The королева-консорт Тикут Ликотэстил has been executed.', 'Супругу короля (Тикут Ликотэстил) казнят.')
    check('They have been buried alive!', 'Их хоронят заживо!')
    check('She has been fed to beasts!', 'Её отдают на растерзание зверям!')


def group_findings(check):
    for cause, label in (
        ('dead', 'Найдены тела'),
        ('melted', 'Найдены расплавленные тела'),
        ('solidified', 'Найдены окаменевшие тела'),
        ('boiled', 'Найдены сваренные тела'),
        ('condensed', 'Найдены сконденсировавшиеся тела'),
        ('dead, frozen', 'Найдены замёрзшие тела'),
        ('dead, badly burned', 'Найдены обгоревшие тела'),
        ('dead, badly crushed', 'Найдены раздавленные тела'),
        ('dead, completely drained of blood', 'Найдены обескровленные тела'),
    ):
        check('The wolves have been found ' + cause + '!', label + ' волков!')
        check('Лисы have been found ' + cause + '.', label + ' лис.')
    check('The foxes have been found, starved to death!', 'Найдены тела лис. Они умерли от голода!')
    check('The wolves have been found dead, starved to death!', 'Найдены тела волков. Они умерли от голода!')
    check('The wolves have been found dead, dehydrated!', 'Найдены тела волков. Они умерли от жажды!')
    check('The wolves have been found dead, drowned!', 'Найдены тела волков. Они утонули!')
    check('The wolves have been found dead, contorted in fear!',
          'Найдены тела волков. Лица искажены ужасом!')
    check('The giant raven hatchlings have been found dead.', 'Найдены тела детёнышей гигантского чёрного ворона.')
    check('The wolf 2 has been found dead!', 'Найдено тело — волк 2!')
    check('The floating guts 1 has been found dead!', 'Найдено тело — парящие потроха 1!')
    check('You have been found dead!', 'Найдено ваше тело!')
    check('They have been found dead!', 'Найдены их тела!')


def animal_groups(check):
    # N03-2150-2155. Only dictionary-confirmed groups get plural verbs.
    check('The wolves are caught in a pool of lava!', 'Волки попадают в лужу лавы!')
    check('The wolves are caught in a cloud of flames!', 'Волки оказываются в облаке пламени!')
    check('The wolves are caught in a burst of steam!', 'Волки попадают под струю пара!')
    check('The wolves are caught in dragonfire!', 'Волки попадают под струю драконьего пламени!')
    check('The foxes are freezing to death!', 'Лисы замерзают насмерть!')
    check('The wolves are burning alive!', 'Волки сгорают заживо!')
    check('The wolves attack you!', 'Волки атакуют вас!')
    check('You attack the wolves!', 'Вы атакуете волков!')
    check('The wolves grab you by the left wrist!', 'Волки хватают вас за левое запястье!')
    check('The wolves are bleeding!', 'У волков кровотечение!')
    check('The wolves are stunned!', 'Волки оглушены!')
    check('The wolves are on fire!', 'Волки в огне!')
    check('Лисы are freezing to death!', 'Лисы замерзают насмерть!')
    check('Волки are burning alive!', 'Волки сгорают заживо!')
    check('The foxes bite you in the right hand!', 'Лисы кусают вас за правую кисть!')
    check('The wolves are caught in a cloud of dust!', 'Волки попадают в облако пыли!')
    check('The wolves dodge!', 'Волки уклоняются!')
    check('The raven hatchlings are burning alive!', 'Детёныши чёрного ворона сгорают заживо!')
    check('The giant raven hatchlings are caught in a burst of steam!',
          'Детёныши гигантского чёрного ворона попадают под струю пара!')
    check('The wolf 2 is caught in a pool of lava!', 'Волк 2 попадает в лужу лавы!')
    check('The fox is freezing to death!', 'Лиса замерзает насмерть!')
    check('You are freezing to death!', 'Вы замерзаете насмерть!')
    check('You are burning alive!', 'Вы сгораете заживо!')


def named_units(check):
    check('The floating guts 1 has calmed down.', 'Парящие потроха 1 успокаиваются.')
    check('Парящие потроха 2 has regained consciousness.', 'Парящие потроха 2 приходят в сознание.')
    check('The floating guts 1 vomits!', 'Парящие потроха 1 страдают от рвоты!')
    check('Парящие потроха 2 retches.', 'Парящие потроха 2 испытывают рвотные позывы.')
    check('The floating guts 2 is unable to break the grip!', 'Парящие потроха 2 не могут вырваться из захвата!')
    check('The floating guts 1 is partially paralyzed!', 'У парящих потрохов 1 частичный паралич!')
    # The Russian name of this species is always plural, but there is
    # only one fighter and the species and number must both survive.
    for cause, finding in (
        ('dead', 'Найдено тело'),
        ('melted', 'Найдено расплавленное тело'),
        ('boiled', 'Найдено сваренное тело'),
        ('solidified', 'Найдено окаменевшее тело'),
        ('condensed', 'Найдено сконденсировавшееся тело'),
        ('dead, completely drained of blood', 'Найдено обескровленное тело'),
        ('dead, badly burned', 'Найдено обгоревшее тело'),
        ('dead, badly crushed', 'Найдено раздавленное тело'),
        ('dead, frozen', 'Найдена жертва холода'),
        ('dead, drowned', 'Найдена жертва утопления'),
        ('dead, dehydrated', 'Найдена жертва жажды'),
        ('dead, starved to death', 'Найдена жертва голода'),
    ):
        check('The floating guts 1 has been found ' + cause + '!', finding + ' — парящие потроха 1!')
        check('Парящие потроха 2 has been found ' + cause + '!', finding + ' — Парящие потроха 2!')
    check('The floating guts 4 has been found dead, contorted in fear!',
          'Найдено тело — парящие потроха 4. Лицо искажено ужасом!')
    check('The floating guts 1 has был найден обгоревшим.', 'Найдено обгоревшее тело — парящие потроха 1.')
    check('The floating guts 1 vomit!', 'Парящие потроха 1 страдают от рвоты!')
    check('Парящие потроха 2 retch!', 'Парящие потроха 2 испытывают рвотные позывы!')
    check('The floating guts 2 is partially webbed!', 'Паутина частично опутывает парящих потрохов 2!')
    check('The fierce floating guts 3 is partially webbed!', 'Паутина частично опутывает яростных парящих потрохов 3!')
    check('The floating guts 3 is nauseated!', 'Парящих потрохов 3 тошнит!')
    check('The floating guts 4 convulses and retches!', 'У парящих потрохов 4 судороги и рвотные позывы!')
    check('They have been found dead!', 'Найдены их тела!')
    check('They have been found dead, frozen!', 'Найдены их замёрзшие тела!')
    check('They are partially webbed!', 'Они частично опутаны паутиной!')
    check('They vomit!', 'Их рвёт!')
    check('They retch!', 'У них рвотные позывы!')
    check('You are partially webbed!', 'Вы частично опутаны паутиной!')
    check('The goblin is partially webbed!', 'Паутина частично опутывает гоблина!')


def found_fighters(check):
    # Keep the existing third-person fortress notices exactly as printed.
    for source, native, other, player, many, stop in (
        ('been found condensed', 'был найден сконденсированным',
         'Найдено сконденсировавшееся тело — гоблин',
         'Найдено ваше сконденсировавшееся тело', 'Найдены их сконденсировавшиеся тела', '.'),
        ('been found solidified', 'был найден окаменевшим',
         'Найдено окаменевшее тело — гоблин',
         'Найдено ваше окаменевшее тело', 'Найдены их окаменевшие тела', '.'),
        ('been found boiled', 'был найден сваренным',
         'Найдено сваренное тело — гоблин',
         'Найдено ваше сваренное тело', 'Найдены их сваренные тела', '.'),
        ('been found melted', 'был найден расплавленным',
         'Найдено расплавленное тело — гоблин',
         'Найдено ваше расплавленное тело', 'Найдены их расплавленные тела', '.'),
        ('been found dead, completely drained of blood', 'был найден полностью обескровленным',
         'Найдено обескровленное тело — гоблин',
         'Найдено ваше обескровленное тело', 'Найдены их обескровленные тела', '!'),
        ('been found dead, frozen', 'был найден замороженным',
         'Найдена жертва холода — гоблин',
         'Найдено ваше замёрзшее тело', 'Найдены их замёрзшие тела', '.'),
        ('been found dead, badly crushed', 'был найден раздробленным',
         'Найдено раздавленное тело — гоблин',
         'Найдено ваше раздавленное тело', 'Найдены их раздавленные тела', '.'),
        ('been found dead', 'был найден мёртвым',
         'Найдено тело — гоблин',
         'Найдено ваше тело', 'Найдены их тела', '.'),
        ('been found dead, contorted in fear', 'был найден мёртвым с лицом искажённым ужасом',
         'Найдено тело — гоблин. Лицо искажено ужасом',
         'Найдено ваше тело. Лицо искажено ужасом', 'Найдены их тела. Лица искажены ужасом', '!'),
        ('been found dead, drowned', 'был найден утонувшим',
         'Найдена жертва утопления — гоблин',
         'Найдено ваше тело. Вы утонули', 'Найдены их тела. Они утонули', '.'),
        ('been found dead, badly burned', 'был найден обгоревшим',
         'Найдено обгоревшее тело — гоблин',
         'Найдено ваше обгоревшее тело', 'Найдены их обгоревшие тела', '.'),
        ('been found, starved to death', 'been found, умер от голода',
         'Найдена жертва голода — гоблин',
         'Найдено ваше тело. Вы умерли от голода', 'Найдены их тела. Они умерли от голода', '.'),
        ('been found dead, dehydrated', 'был найден обезвоженным',
         'Найдена жертва жажды — гоблин',
         'Найдено ваше тело. Вы умерли от жажды', 'Найдены их тела. Они умерли от жажды', '.'),
    ):
        check('You have ' + source + stop, player + stop)
        check('The goblin has ' + source + stop, other + stop)
        check('They have ' + source + stop, many + stop)
        check('Гоблин 2 has ' + native + stop, other.replace('гоблин', 'Гоблин 2') + stop)
    check('Урист, Miner has been found dead, dehydrated.', 'Найдена жертва жажды — шахтёр Урист.')
    check('You have been found dead, starved to death.', 'Найдено ваше тело. Вы умерли от голода.')
    check('The dwarf has been found dead, starved to death.', 'Найдена жертва голода — дварф.')
    check('The королева-консорт Тикут Ликотэстил has был найден обгоревшим.',
          'Найдено обгоревшее тело — супруга короля (Тикут Ликотэстил).')
    check('The wolf has been found dead, badly crushed.', 'Найдено раздавленное тело — волк.')
    check('You have been found, умер от голода!', 'Найдено ваше тело. Вы умерли от голода!')
    check('Гоблин 7 has been found dead, умер от голода.', 'Найдена жертва голода — Гоблин 7.')


def assailants(check):
    check('The wolf has been drained of blood by you!', 'Вы выпиваете у волка всю кровь!')
    check('The dwarf 1 has been drained of blood by the vampire 2!',
          'Жертва — дварф 1. Всю кровь у неё выпивает вампир 2!')
    check('The dwarf 1 has been murdered by the vampire 2!',
          'Убийство! Жертва — дварф 1, убийца — вампир 2.')
    check('The goblin has been drained of blood by them!', 'Они выпивают у гоблина всю кровь!')
    check('You have been drained of blood by the vampire 2!', 'Вампир 2 выпивает у вас всю кровь!')
    check('The vampire 2 has been drained of blood by you.', 'Вы выпиваете у вампира 2 всю кровь.')
    check('They have been drained of blood by her!', 'Она выпивает у них всю кровь!')
    check('She has been drained of blood by them.', 'Они выпивают у неё всю кровь.')
    check('You have been murdered by the goblin 7!', 'Гоблин 7 убивает вас!')
    check('The goblin 7 has been murdered by you.', 'Вы убиваете гоблина 7.')
    check('They have been murdered by him!', 'Он убивает их!')
    check('He has been murdered by them.', 'Они убивают его.')
    check('You have been scared to death by the ghost!', 'Привидение пугает вас до смерти!')
    check('The ghost has been scared to death by you!', 'Вы пугаете привидение до смерти!')
    check('The dwarf 1 has been scared to death by the ghost of the goblin 2.',
          'Призрак гоблина 2 пугает дварфа 1 до смерти.')
    check('They have been scared to death by the vampire!', 'Вампир пугает их до смерти!')
    check('The dwarf has был напуган до смерти by them!', 'Они пугают дварфа до смерти!')
    check('Вы have был напуган до смерти by the ghost!', 'Привидение пугает вас до смерти!')
    check('The королева-консорт Тикут Ликотэстил has been drained of blood by the dwarf necromancer Урист.',
          'Дварф-некромант (Урист) выпивает у супруги короля (Тикут Ликотэстил) всю кровь.')
    check('The goblin has been drained of blood by the dwarf!',
          'Жертва — гоблин. Всю кровь у неё выпивает дварф!')
    check('The dwarf has been murdered by the goblin!', 'Убийство! Жертва — дварф, убийца — гоблин.')
    check('The goblin has been murdered by you!', 'Убийство! Жертва — гоблин, убийца — вы.')


def regrowth(check):
    # 34871–34878 can follow a possessive, a digit, or a counted group.
    for source, result in (
        ('left hand regrows', 'заново отрастает левая кисть'),
        ('right foot regrows', 'заново отрастает правая ступня'),
        ('right arm and more regrow', 'заново отрастают правая рука и другие части тела'),
        ('body parts regrow', 'заново отрастают утраченные части тела'),
        ('tissues regrow', 'восстанавливаются ткани'),
        ('geldables regrow', 'восстанавливаются репродуктивные органы'),
        ('tissues and geldables regrow', 'восстанавливаются ткани и репродуктивные органы'),
        ('first finger, left hand regrows', 'заново отрастает первый палец левой кисти'),
        ("right foot's fifth toe regrows", 'заново отрастает пятый палец правой ступни'),
        ('left hand and right foot regrow', 'заново отрастают левая кисть и правая ступня'),
        ('right hand tissues regrow', 'восстанавливаются ткани правой кисти'),
        ("right arm's tissues regrow", 'восстанавливаются ткани правой руки'),
        ('left hand отрастает заново', 'заново отрастает левая кисть'),
        ('правая нога и другие части тела отрастают заново', 'заново отрастают правая нога и другие части тела'),
        ('части тела отрастают заново', 'заново отрастают утраченные части тела'),
        ('ткань вырастает', 'восстанавливаются ткани'),
        ('причандалы отрастают', 'восстанавливаются репродуктивные органы'),
        ('tissues и утраченные органы отрастают заново', 'восстанавливаются ткани и репродуктивные органы'),
    ):
        check(f'Your {source}!', f'У вас {result}!')
        check(f"The goblin 1's {source}!", f'У гоблина 1 {result}!')
    for n, unit, action in (
        (1, 'часть', 'отрастает'), (2, 'части', 'отрастают'), (5, 'частей', 'отрастают'),
        (11, 'частей', 'отрастают'), (14, 'частей', 'отрастают'), (21, 'часть', 'отрастает'),
        (22, 'части', 'отрастают'),
    ):
        check(f'Your {n} body parts regrow!', f'У вас заново {action} {n} {unit} тела!')
        check(f"The dwarf 2's {n} части тела отрастают заново!", f'У дварфа 2 заново {action} {n} {unit} тела!')
    check('His left wing regrows!', 'У него заново отрастает левое крыло!')
    check('Her wings regrow!', 'У неё заново отрастают крылья!')
    check('Its left paw regrows!', 'У него заново отрастает левая лапа!')
    check('Their right hands regrow!', 'У них заново отрастают правые кисти!')
    check('The right leg regrows!', 'Заново отрастает правая нога!')
    check('The tissues regrow!', 'Восстанавливаются ткани!')
    check("The королева-консорт Тикут Ликотэстил's right hand regrows!",
          'У супруги короля (Тикут Ликотэстил) заново отрастает правая кисть!')
    check("The dwarf necromancer Урист's left hand and more regrow!",
          'У дварфа-некроманта (Урист) заново отрастают левая кисть и другие части тела!')
    check("The wolf's left rear paw regrows!", 'У волка заново отрастает левая задняя лапа!')
    check('Your right arm and geldables regrow!', 'У вас заново отрастают правая рука и репродуктивные органы!')


def recovery(check):
    # 34860–34886. Some fragments are translated before either report hook runs.
    for action, phrase, result in (
        ('feel less pain', 'looks less pained', 'боль утихает'),
        ('have less swelling', 'has less swelling', 'спадает отёк'),
        ('have fewer wounds', 'has fewer wounds', 'становится меньше ран'),
        ('have fewer damaged tissues', 'has fewer damaged tissues', 'восстанавливаются повреждённые ткани'),
        ('are less feverish', 'is less feverish', 'спадает жар'),
        ('are less dizzy', 'is less dizzy', 'головокружение ослабевает'),
        ('are less nauseated', 'is less nauseated', 'тошнота ослабевает'),
        ('are no longer infected', 'is no longer infected', 'больше нет признаков инфекции'),
    ):
        check('You ' + action + '.', 'У вас ' + result + '.')
        check('The goblin ' + phrase + '.', 'У гоблина ' + result + '.')
    check('You recover from nerve damage.', 'У вас восстанавливаются повреждённые нервы.')
    check('The goblin recovers from nerve damage.', 'У гоблина восстанавливаются повреждённые нервы.')
    check('You are less sluggish.', 'Вы снова двигаетесь свободнее.')
    check('The goblin is less sluggish.', 'Гоблин снова двигается свободнее.')
    check('You cough up blood.', 'Вы кашляете кровью.')
    check('The goblin coughs up blood.', 'Гоблин кашляет кровью.')
    check('You vomit blood.', 'Вас рвёт кровью.')
    check('The goblin vomits blood.', 'Гоблина рвёт кровью.')
    check('She is less feverish.', 'У неё спадает жар.')
    check('They are no longer infected.', 'У них больше нет признаков инфекции.')
    check('They cough up blood.', 'Они кашляют кровью.')
    check('You have видит, что отёк спадает.', 'У вас спадает отёк.')
    check('Человек 2 has понемногу залечивает раны.', 'У человека 2 становится меньше ран.')
    check('You recover после повреждения нервов.', 'У вас восстанавливаются повреждённые нервы.')
    check('Гоблин 1 recovers после повреждения нервов.', 'У гоблина 1 восстанавливаются повреждённые нервы.')
    check('You cough кровью.', 'Вы кашляете кровью.')
    check('Дварф 1 coughs кровью.', 'Дварф 1 кашляет кровью.')


def hazard_endings(check):
    # The same five destinations complete two different actions.
    for raw, place in (
        ('ocean wave', 'в океанскую волну'),
        ('flames', 'в пламя'),
        ('lava mist', 'в облако раскалённых капель лавы'),
        ('dragonfire', 'в драконье пламя'),
        ('sea foam', 'в морскую пену'),
    ):
        check('You fall into the ' + raw + '!', 'Вы падаете ' + place + '!')
        check('The goblin falls into the ' + raw + '!', 'Гоблин падает ' + place + '!')
        check('They fall into the ' + raw + '!', 'Они падают ' + place + '!')
        check('You vomit into the ' + raw + '.', 'Вас рвёт ' + place + '.')
        check('The goblin vomits into the ' + raw + '.', 'Гоблина рвёт ' + place + '.')
        check('They vomit into the ' + raw + '.', 'Их рвёт ' + place + '.')
    check('You vomit and bits of it get stuck in the web.',
          'Вас рвёт, и часть брызг остаётся на паутине.')
    check('The goblin vomits and bits of it get stuck in the web.',
          'Гоблина рвёт, и часть брызг остаётся на паутине.')
    check('She vomits and bits of it get stuck in the web.',
          'Её рвёт, и часть брызг остаётся на паутине.')
    check('The dwarf 1 vomits into the flames and bits of it get stuck in the web.',
          'Дварфа 1 рвёт в пламя, и часть брызг остаётся на паутине.')
    check('You vomit into the sea foam and bits of it get stuck in the web.',
          'Вас рвёт в морскую пену, и часть брызг остаётся на паутине.')
    check('The генерал Зулбан Кибурмим vomits into the ocean wave.',
          'Генерала (Зулбан Кибурмим) рвёт в океанскую волну.')
    check('Дварф 1 falls into the lava mist!', 'Дварф 1 падает в облако раскалённых капель лавы!')
    check('The dwarf 2 falls into the dragonfire.', 'Дварф 2 падает в драконье пламя.')


def sudden_effects(check):
    check('The goblin convulses and retches!', 'У гоблина судороги и рвотные позывы!')
    check('The ghost batters the dwarf 2!', 'Привидение с силой бьёт дварфа 2!')
    check('The dwarf 1 batters the goblin 2!', 'Дварф 1 с силой бьёт гоблина 2!')
    # Whole combat predicates from 49857-49876. "A spell" describes
    # a short bout of dizziness, and "wind" refers to breathing.
    for base, third, player, foe in (
        ('suck the wind out of', 'sucks the wind out of', 'сбиваете гоблину дыхание', 'сбивает вам дыхание'),
        ('raise a high fever in', 'raises a high fever in', 'вызываете у гоблина сильный жар',
         'вызывает у вас сильный жар'),
        ('cause a spell of dizziness in', 'causes a spell of dizziness in',
         'вызываете у гоблина приступ головокружения', 'вызывает у вас приступ головокружения'),
        ('paralyze', 'paralyzes', 'парализуете гоблина', 'парализует вас'),
        ('inflict excruciating pain upon', 'inflicts excruciating pain upon',
         'причиняете гоблину невыносимую боль', 'причиняет вам невыносимую боль'),
        ('stun', 'stuns', 'оглушаете гоблина', 'оглушает вас'),
        ('batter', 'batters', 'с силой бьёте гоблина', 'с силой бьёт вас'),
    ):
        check('You ' + base + ' the goblin!', 'Вы ' + player + '!')
        check('The ghost ' + third + ' you!', 'Привидение ' + foe + '!')
    check('The dwarf 1 stuns the goblin 2!', 'Дварф 1 оглушает гоблина 2!')
    check('The goblin 2 stuns the dwarf 1!', 'Гоблин 2 оглушает дварфа 1!')
    check('The ghostly dwarf 2 paralyzes the goblin 1!', 'Призрак дварфа 2 парализует гоблина 1!')
    check('The ghost of the goblin 1 stuns the dwarf 2!', 'Призрак гоблина 1 оглушает дварфа 2!')
    check('They stun you!', 'Они оглушают вас!')
    check('The ghostly dwarf 1 raises a high fever in her!', 'Призрак дварфа 1 вызывает у неё сильный жар!')
    check('They cause a spell of dizziness in him!', 'Они вызывают у него приступ головокружения!')
    check('She inflicts excruciating pain upon them!', 'Она причиняет им невыносимую боль!')
    check('The ghost makes you convulse and retch!', 'Привидение вызывает у вас судороги и рвотные позывы!')
    check('You make the goblin convulse and retch!', 'Вы вызываете у гоблина судороги и рвотные позывы!')
    check('They make her convulse and retch!', 'Они вызывают у неё судороги и рвотные позывы!')
    check('You convulse and retch!', 'У вас судороги и рвотные позывы!')
    check('They convulse and retch!', 'У них судороги и рвотные позывы!')
    check('Призрак дварфа 2 оглушает the goblin 1!', 'Призрак дварфа 2 оглушает гоблина 1!')
    check('The ghost выбивает почву из-под ног the dwarf 2!', 'Привидение сбивает дварфу 2 дыхание!')
    check('The ghost вызывает жар в the dwarf 1!', 'Привидение вызывает у дварфа 1 сильный жар!')
    check('The ghost вызывает заклинание головокружения the goblin 2!',
          'Привидение вызывает у гоблина 2 приступ головокружения!')
    check('The ghost парализует the dwarf 1!', 'Привидение парализует дварфа 1!')
    check('The ghost причиняет мучительную боль the dwarf 2!', 'Привидение причиняет дварфу 2 невыносимую боль!')
    check('The ghost makes the goblin конвульсии и рвоту!', 'Привидение вызывает у гоблина судороги и рвотные позывы!')
    check('The ghost оглушает you!', 'Привидение оглушает вас!')
    check('The ghostly генерал Зулбан Кибурмим paralyzes you!',
          'Призрак генерала (Зулбан Кибурмим) парализует вас!')
    check('You stun the королева-консорт Тикут Ликотэстил!',
          'Вы оглушаете супругу короля (Тикут Ликотэстил)!')


def recovery_ends(check):
    check('The dwarf 2 vomits.', 'Дварф 2 страдает от рвоты.')
    check('The dwarf 1 retches.', 'Дварф 1 испытывает рвотные позывы.')
    for raw in ('Okay', 'okay', 'Хорошо'):
        check(f'You feel {raw}!', 'Вы чувствуете себя нормально!')
        check(f'The goblin looks {raw}!', 'Гоблин, похоже, в порядке!')
    check('You feel better!', 'Вы чувствуете себя лучше!')
    check('The goblin looks better!', 'Гоблин выглядит лучше!')
    check('They feel better.', 'Они чувствуют себя лучше.')
    check('You are exhausted!', 'У вас не осталось сил!')
    check('The dwarf is exhausted!', 'У дварфа не осталось сил!')
    check('You are recovering from exhaustion.', 'Вы понемногу восстанавливаете силы.')
    check('The dwarf is recovering from exhaustion.', 'Дварф понемногу восстанавливает силы.')
    check('You no longer feel sluggish.', 'Вы снова двигаетесь свободнее.')
    check('The goblin no longer feels sluggish.', 'Гоблин снова двигается свободнее.')
    check('They are no longer sluggish.', 'Они снова двигаются свободнее.')
    check('You are no longer numb.', 'У вас восстанавливается чувствительность.')
    check('The goblin is no longer numb.', 'У гоблина восстанавливается чувствительность.')
    check('You are no longer paralyzed.', 'Паралич полностью прошёл.')
    check('The goblin is no longer paralyzed.', 'У гоблина полностью прошёл паралич.')
    check('They are no longer paralyzed.', 'У них полностью прошёл паралич.')
    check('You are no longer dizzy.', 'У вас прошло головокружение.')
    check('She is no longer dizzy.', 'У неё прошло головокружение.')
    check('You are no longer nauseated.', 'У вас прошла тошнота.')
    check('The goblin is no longer nauseated.', 'У гоблина прошла тошнота.')
    check('You are no longer feverish.', 'У вас прошёл жар.')
    check('The goblin is no longer feverish.', 'У гоблина прошёл жар.')
    check('You are no longer in pain.', 'У вас прошла боль.')
    check('The dwarf is no longer in pain.', 'У дварфа прошла боль.')
    check('You vomit.', 'Вас рвёт.')
    check('The goblin vomits.', 'Гоблин страдает от рвоты.')
    check('They vomit!', 'Их рвёт!')
    check('You retch.', 'У вас рвотные позывы.')
    check('The goblin retches.', 'Гоблин испытывает рвотные позывы.')
    check('They retch!', 'У них рвотные позывы!')


def conditions(check):
    # Keep the existing reports.tsv phrasing where a complete sentence exists.
    for player, other, player_ru, other_ru in (
        ('have been stunned!', 'has been stunned!', 'Вы оглушены!', 'Гоблин оглушён!'),
        ('are stunned.', 'is stunned.', 'Вы оглушены.', 'Гоблин оглушён.'),
        ('have been stunned again!', 'has been stunned again!',
         'Вы снова оглушены!', 'Гоблин снова оглушён!'),
        ('are no longer stunned.', 'is no longer stunned.',
         'У вас прошло оглушение.', 'У гоблина прошло оглушение.'),
        ('have become enraged!', 'has become enraged!', 'Вы впадаете в ярость!', 'Гоблин впадает в ярость!'),
        ('are enraged.', 'is enraged.', 'Вы в ярости.', 'Гоблин в ярости.'),
        ('are no longer enraged.', 'is no longer enraged.', 'Ярость отступает.', 'Гоблин больше не в ярости.'),
        ('have been knocked unconscious!', 'has been knocked unconscious!',
         'Вы теряете сознание!', 'Гоблин теряет сознание!'),
        ('are unconscious.', 'is unconscious.', 'Вы без сознания.', 'Гоблин без сознания.'),
        ('have regained consciousness.', 'has regained consciousness.',
         'Вы приходите в сознание.', 'Гоблин приходит в сознание.'),
        ('regain consciousness.', 'regains consciousness.',
         'Вы приходите в сознание.', 'Гоблин приходит в сознание.'),
        ('pass out.', 'passes out.', 'Вы теряете сознание.', 'Гоблин теряет сознание.'),
        ('pass out from exhaustion.', 'passes out from exhaustion.',
         'Вы теряете сознание от изнеможения.', 'Гоблин теряет сознание от изнеможения.'),
        ('give in to pain.', 'gives in to pain.', 'Вы не выдерживаете боли.', 'Гоблин не выдерживает боли.'),
        ('collapse and fall to the ground from over-exertion.', 'collapses and falls to the ground from over-exertion.',
         'Вы падаете на землю от перенапряжения.', 'Гоблин падает на землю от перенапряжения.'),
        ('are having trouble breathing!', 'is having trouble breathing!', 'Вы тяжело дышите!', 'Гоблин тяжело дышит!'),
        ('are having more trouble breathing!', 'is having more trouble breathing!',
         'Вы дышите всё тяжелее!', 'Гоблин дышит всё тяжелее!'),
        ('feel sick!', 'looks sick!', 'Вас тошнит!', 'Гоблин испытывает приступ тошноты!'),
        ('feel even more sick!', 'looks even more sick!',
         'Вас тошнит ещё сильнее!', 'Гоблин испытывает ещё более сильную тошноту!'),
        ('are knocked over!', 'is knocked over!', 'Вы падаете с ног!', 'Гоблин падает с ног!'),
        ('are knocked over and tumble backward!', 'is knocked over and tumbles backward!',
         'Вы падаете и кувырком откатываетесь назад!', 'Гоблин падает и кувырком откатывается назад!'),
        ('are propelled away by the force of the blow!', 'is propelled away by the force of the blow!',
         'От удара вы отлетаете в сторону!', 'От удара гоблин отлетает в сторону!'),
        ('latch on firmly!', 'latches on firmly!',
         'Вы мёртвой хваткой вцепляетесь в цель!', 'Гоблин мёртвой хваткой вцепляется в цель!'),
        ('have been struck down.', 'has been struck down.', 'Вы погибаете в бою.', 'Гоблин погибает в бою.'),
        ('are partially paralyzed!', 'is partially paralyzed!',
         'У вас частичный паралич!', 'У гоблина частичный паралич!'),
        ('are completely paralyzed!', 'is completely paralyzed!',
         'У вас полный паралич!', 'У гоблина полный паралич!'),
        ('have partially overcome the paralysis.', 'has partially overcome the paralysis.',
         'У вас частично прошёл паралич.', 'У гоблина частично прошёл паралич.'),
        ('have fully overcome the paralysis.', 'has fully overcome the paralysis.',
         'Паралич полностью прошёл.', 'У гоблина полностью прошёл паралич.'),
        ('are feeling sluggish!', 'is feeling sluggish!',
         'Ваши движения замедляются!', 'Гоблин двигается всё медленнее!'),
        ('are numb!', 'is numb!', 'Вы теряете чувствительность!', 'Гоблин теряет чувствительность!'),
    ):
        check('You ' + player, player_ru)
        check('The goblin ' + other, other_ru)
    check('You have снова оглушены!', 'Вы снова оглушены!')
    check('Дварф 2 has снова оглушены!', 'Дварф 2 снова оглушён!')
    check('They have been stunned again!', 'Они снова оглушены!')
    check('They have been knocked unconscious!', 'Они теряют сознание!')
    check('You are с трудом дышит!', 'Вы тяжело дышите!')
    check('Человек 1 is дышит всё тяжелее!', 'Человек 1 дышит всё тяжелее!')
    check('You have впадаете в ярость!', 'Вы впадаете в ярость!')
    check('Гоблин 1 has без сознания!', 'Гоблин 1 теряет сознание!')
    check('You feel тошнит ещё сильнее!', 'Вас тошнит ещё сильнее!')
    check('Эльф 2 looks тошнит!', 'Эльф 2 испытывает приступ тошноты!')


def body_dictionary(g, f):
    """Keep the same anatomical term in attack choices, holds and reports.

    The explicit sentences above check Russian grammar. This pass catches
    omissions when the shared body dictionary grows or a noun is also gear.
    """
    limbs = g[b'd'][b'gear_limb']
    done = 0
    for raw, translated in sorted(limbs.items()):
        entry = g[b'encounters'][b'body'](raw)
        name = (entry[0] if isinstance(entry, tuple) else entry) or translated
        plural = isinstance(entry, tuple) and entry[1] == 4
        bleeding = 'кровоточат' if plural else 'кровоточит'
        subject = 'are' if plural else 'is'
        gen, acc, ins = (dec(g[b'inflect'](name, c)) for c in (2, 4, 5))
        if dec(name).endswith(' ступни'):
            # Compare adjective agreement to the parallel label for legs.
            legs = enc(dec(name).removesuffix(' ступни') + ' ноги')
            gen = dec(g[b'inflect'](legs, 2)).removesuffix(' ног') + ' ступней'
            ins = dec(g[b'inflect'](legs, 5)).removesuffix(' ногами') + ' ступнями'
            acc = dec(name)
        instrument = {
            'левая кисть': 'левой рукой', 'правая кисть': 'правой рукой',
            'левая ступня': 'левой ногой', 'правая ступня': 'правой ногой',
            'левые кисти': 'левыми руками', 'правые кисти': 'правыми руками',
            'левые ступни': 'левыми ногами', 'правые ступни': 'правыми ногами',
            'кисти': 'руками', 'ступни': 'ногами',
        }.get(dec(name), ins)
        location = ('во ' if acc.startswith(('втор', 'внутр', 'внеш')) else 'в ') + acc
        for value in (dec(raw), dec(translated)):
            cases = (
                ('wrestle_label', 'Grab ' + value + ' with right hand',
                 'Схватить за ' + acc + ' (правой рукой)'),
                ('aim_weapon', 'strike/' + value, 'Удар ' + instrument),
                ('combat_text', "You grab the goblin's " + value + ' with your right hand!',
                 'Вы правой рукой хватаете гоблина за ' + acc + '!'),
                ('combat_text', 'The goblin grabs your ' + value + ' with his right hand!',
                 'Гоблин правой рукой хватает вас за ' + acc + '!'),
                ('combat_text', 'You punch the goblin in the ' + value + ' with your left fist!',
                 'Вы бьёте гоблина левым кулаком ' + location + '!'),
                ('combat_text', 'The goblin punches you in the ' + value + ' with his left fist!',
                 'Гоблин бьёт вас левым кулаком ' + location + '!'),
                ('combat_text', 'The flying iron bolt strikes you in the ' + value + '!',
                 'Железный болт попадает вам ' + location + '!'),
                ('combat_text', f'Your {value} {subject} bleeding!',
                 f'У вас {bleeding} {dec(name)}!'),
                ('combat_text', f"The goblin 2's {value} {subject} no longer bleeding.",
                 f'У гоблина 2 {dec(name)} больше не {bleeding}.'),
            )
            for fn, source, expected in cases:
                got = f(fn, source)
                assert got == expected, (fn, source, got, expected)
            source = "You release the grip of your right hand on the goblin's " + value + '.'
            got = f('combat_text', source)
            assert got in ['Вы снимаете захват правой рукой ' + prep + gen + ' гоблина.'
                           for prep in ('с ', 'со ')], (source, got, gen)
            done += len(cases) + 1
    assert done, 'empty body dictionary'
    print('Combat body dictionary:', done, 'checks')


def ammunition_dictionary(g, f):
    """A material may precede the noun or follow it, as in «болт из дуба»."""
    count = 0
    for group in (b'gear_solid', b'gear_wood'):
        for material in sorted(g[b'd'][group].keys()):
            for name in ('bolt', 'bolts', 'arrow', 'arrows', 'blowdart', 'blowdarts'):
                item = dec(material) + ' ' + name
                label, _ = g[b'gear_phrase'](enc(item), 4)
                assert label, item
                stack = ' [12]' if name.endswith('s') else ''
                source = f'You shoot the +{item}+{stack} at the dwarf!'
                expected = f'Вы выпускаете +{dec(label)}+{stack} в дварфа!'
                for fn in ('combat_text', 'translate_report', 'announcement'):
                    got = f(fn, source, False) if fn == 'announcement' else f(fn, source)
                    assert got == expected, (fn, source, got, expected)
                count += 1
    assert count, 'empty material dictionary'
    print('Combat ammunition:', count, 'material and ammunition pairs')


def boundaries(g, f):
    # These messages have no remaining Latin letters. The early filter
    # should recognize only a complete predicate following a fighter.
    preview = g[b'combat_status_preview']
    def check_preview(source, expected):
        assert preview(enc(source)), source
        assert f('translate_report', source) == expected, source

    native_states(check_preview)
    native_possession(check_preview)
    for source in (
            'Дварф 1 замерзает насмерть!', 'Книга о том, как вы сгораете!',
            'Лужа покрывается пузырями!', 'Он говорит, что гоблин поражён огненным шаром!',
            'Трава в огне!', 'Волк 2 запутывается в большой паутине.',
            'Пламя на площади.', 'Книга «Вы сгораете заживо!».', 'Огненным шаром!',
            'Здесь, на мосту, вы вмерзаете!', 'Дварф 2 сгораете в огне!', 'Мы замораживаетесь!',
    ):
        assert not preview(enc(source)), source
    # N04-1143: leave locks on doors and chests to inventory.
    keys = {
        'You lock their chest with his copper key.': 'Вы запираете их сундук его медным ключом.',
        'You lock his door with your iron key.': 'Вы запираете его дверь железным ключом.',
        'You lock your chest with a copper key.': 'Вы запираете свой сундук медным ключом.',
        'You lock her chest with your iron key!': 'Вы запираете её сундук железным ключом!',
        'You lock their door with the iron key.': 'Вы запираете их дверь железным ключом.',
        'You lock her chest.': 'Вы запираете её сундук.',
        'You lock her сундук with your медь ключ.': 'Вы запираете её сундук медным ключом.',
        'You lock his дверь with your железо ключ.': 'Вы запираете его дверь железным ключом.',
        'The goblin locks your door with her iron key.': 'Гоблин запирает вашу дверь её железным ключом.',
    }
    for source, expected in keys.items():
        assert f('translate_report', source) == expected, source
        for short in (True, False):
            assert f('announcement', source, short) == expected, source
    quoted = (
        'Набросок «You begin to throw the меч».',
        'Он прочитал «Spinning» вслух.',
        'Легенда «The goblin punches you in the head».',
        'Рассказ «You shoot the iron bolt at the goblin».',
        'Она говорит: The goblin attacks you!',
    )
    unrelated = (
        'The iron spear remains stuck in the door!',
        'The iron dagger remains stuck in your backpack!',
        'The wagon remains stuck in the mud!',
        'The iron bolt remains stuck in the table!',
        'The iron spear is torn from your backpack!',
        'The page is torn from your book!',
        'The iron spear remains stuck in your memory!',
        'The book remains stuck in the iron lock!',
        'The report says that the iron bolt remains stuck in your arm!',
        'The wrist is torn from your arm!',
        'You maintain possession of the fortress!',
        'The goblin gains possession of the valley!',
        "You've lost possession of the title!",
        'The dwarf loses possession of the site.',
        'The book mentions that you maintain possession of the iron spear.',
        'You read «The dwarf maintains possession of the iron spear».',
        'The goblin has lost possession of a city!',
        'You gain possession of the town!',
        'The keeper of the sword maintains possession of the mine!',
        'You are unable to break the grip of the Urist on Duty!',
        'You break the grip of the iron sword!',
        'The goblin breaks the grip of the sword!',
        'You try to break the grip of the handle!',
        'You struggle against the grip of the disease!',
        "You break the grip of the goblin's *iron sword*!",
        "You break the grip of the goblin's shield!",
        "The goblin breaks the grip of the dwarf's iron spear!",
        'You break the grip of your right hand!',
        'The goblin breaks the grip of its left hand on the door!',
        "The goblin breaks the grip of the door's handle!",
        "You break the joint lock of the goblin's right hand on a door!",
        "The goblin breaks the grip of the goblin's left hand!",
        'You break the grip of the goblin on the door!',
        'They say you break the grip of the dwarf!',
        'The dwarf releases the grip of the goblin.',
        'You take a snowball, throw it at him and dodge.',
        'You stumble and jump away!',
        'The dwarf says that you dodge!',
        'We dodge!',
        'I roll away!',
        'The book says that he dodges!',
        'The report says that the dwarf jumps away!',
        'The iron dagger has been found melted.',
        'The water has been found frozen.',
        'Your shield has been found solidified.',
        'The report says that the goblin has been found dead.',
        'The dwarf has been found sleeping.',
        'Goblins have been found near the bridge.',
        'The ceiling has collapsed.',
        'A section of the cavern has collapsed!',
        'Something has collapsed on the surface!',
        'The iron bridge has collapsed.',
        'The trade agreement has been put to rest.',
        'The sword has vanished.',
        'The dwarf says a cow has been slaughtered.',
        'The book has been torn!',
        'The page has been torn!',
        'They said your arm has been fractured!',
        'The report says your hand has been bruised!',
        'The book has been opened by the attack!',
        'The wooden door has been broken!',
        'An artery in the book has been opened by the attack!',
        'A ligament in your left hand and the cover of a book have been torn!',
        'A tendon has been bruised and the page has been torn!',
        'A ligament in your wrist has been torn and some other text follows!',
        'The grass regrows!',
        'The oak regrows!',
        'The goblin regrows!',
        'Your sword regrows!',
        'The blade regrows!',
        "The statue's right foot regrows!",
        "Your left hand and the goblin's right hand regrow!",
        'The book says that your right arm regrows!',
        'The report about the tissues regrows!',
        'The book is bleeding.',
        'The ink is bleeding.',
        'The book says that the dwarf is bleeding!',
        'The book says your bleeding has stopped.',
        'You are bleeding from his left wrist!',
        'Your left wrist and her right hand are bleeding!',
        'The dwarf is bleeding from his left wrist and her right hand!',
        'The dwarf is bleeding from her left wrist and his right hand!',
        'Her left hand and his right arm are bleeding!',
        'Their right hand and your left arm are bleeding!',
        'The goblin is bleeding from the right hand and your left hand!',
        'The goblin is bleeding from the pommel!',
        "The dwarf's right hand and the elf's left hand are bleeding!",
        "The goblin's sword is bleeding!",
        'Her left hand and a glove are bleeding!',
        'Your left hand is bleeding from his left wrist!',
        'The ink is bleeding from the page.',
        'You are bleeding from the iron shield!',
        'The goblin has been scared to death by the iron shield!',
        'The iron dagger has been drained of blood by you!',
        'The goblin shouts that you have been murdered by the dwarf!',
        'The dwarf has been repaired by the goblin!',
        'The report says the dwarf has been murdered by the goblin!',
        'The water has solidified.',
        'The goblet has boiled.',
        'The iron bars have been encased in cooling magma.',
        'The bridge has been encased in ice.',
        'The iron has condensed.',
        'They said the dwarf has starved to death.',
        'We have died of thirst.',
        'The iron spear has been killed by a trap.',
        'The smith says the goblin has been drained of blood!',
        'The road has been crushed by a drawbridge.',
        'I have succumbed to infection.',
        'Urist: You block the attack with your iron shield!',
        'The goblin says: You dodge the attack!',
        'The book is called "You begin to throw the iron spear".',
        'They saw the troll in the forest.',
        'You saw her in the library.',
        'The goblin saws a board in the workshop.',
        'The dwarf saw the goblin in the hall with her friends.',
        'They punch the ticket in the train.',
        'The dwarf kicks the door in the cave.',
        'The goblin lets the story drop away as it gets dark.',
        'The page is ripped away and remains in your grip!',
        'The iron sword is ripped away and remains in his grip!',
        'The second finger, left hand is ripped away and remains in the tower!',
        'The vase falls into the flames!',
        'The water falls into the sea foam.',
        'The goblin vomits into the cup.',
        'The book is called "They fall into the flames".',
        'The news stuns the goblin!',
        'The book is called "The ghost stuns you".',
        'The dwarf batters the door!',
        'The dwarf stuns the crowd with a story!',
        'You make her smile.',
        'Urist: The ghost paralyzes you!',
        'You shoot a glance at her.',
        'You shoot a glance at her from the doorway.',
        'You shoot the breeze with the dwarf.',
        'You shoot the Moon of Dusk!',
        'You shoot the кирка!',
        'The dwarf shoots the iron pick from the cave!',
        'The dwarf shoots the iron bolt from the iron tube!',
        'You cease loading the cart.',
        'You begin loading the supplies.',
        'You begin loading the supplies into the wagon.',
        'You cease loading the wood into the wheelbarrow.',
        'You finish loading the iron ore into the minecart.',
        'The dwarf begins loading the iron arrows into the leather quiver.',
        'The goblin shoots a glance at you from the doorway.',
        'You prepare to shoot a scene in the cave.',
        'You prepare to shoot the scene with your friend.',
        'You prepare to shoot the scene with your friend in the cave.',
        'The goblin prepares to shoot you with his iron sword in the hall.',
        'You shoot the кирка at the каменщик!',
        'You shoot a кирка at the каменщик!',
        'You shoot the iron pick at the mason!',
        'The dwarf shoots the iron gauntlet at the goblin!',
        'You push the lever.',
        'The dwarf pushes the door.',
        'You push on toward the mountains.',
        'You lose your grip on reality!',
        'You grab the attention of the audience!',
        'The goblin tries to grab a chance to speak.',
        'The goblin loses his faith!',
        'You release the prisoners.',
        'You let go of the past.',
        'You take the sign down.',
        'You read a book about why the goblin attacks you.',
        'You call it "The goblin attacks you".',
        'You read «The goblin grabs your left hand».',
        'You carry a book called "The dwarf strikes the goblin in the left hand".',
        'You say: The goblin attacks you!',
        'Вы читаете «The goblin grabs your left hand».',
        'The silence breaks!',
        'Your promise breaks!',
        'You break your promise!',
        'You try to remove the stain.',
        'You try to remove the ring from the box!',
        'You remove the dagger from your right hand.',
        'You remove the dagger from your backpack.',
        'You pull the lever.',
        'The dwarf pulls on the rope.',
        'The river flows over the rocks.',
        'The wall crumbles over the goblin.',
        'The goblin is caught up in the web of intrigue.',
        'You have become entangled in a web of lies.',
        'The goblin breathes a sigh of relief!',
        'You breathe a sigh of relief!',
        'The goblin breathes in the fresh air.',
        'You read «The dragon breathes fire».',
        'You jump out of the wagon!',
        'You skip across the page.',
        'You slam the door!',
        'The door slams shut!',
        'The book is called "The dwarf slams into an obstacle".',
        'The dwarf jumps out of the way!',
        "You read «The goblin jumps out of the dwarf's flight path».",
        "You jump out of the guide's flight path diagram!",
        'Книга «Гоблин бьёт вас в голову левой кисть,ом но удар отражает Your железный шлем!»',
        'Гоблин бьёт вас в неизвестность левой кисть,ом но удар отражает Your железный шлем!',
        'The snow is melting.',
        'The fortress is on fire!',
        'The bridge collapses!',
        'The floor collapses!',
        'The plan is torn apart!',
        'The story is ripped to shreds!',
        'The boots look better.',
        'The bridge looks better.',
        'You tell them that you feel better!',
        'I feel better.',
        'We feel okay.',
        'You silently read a book.',
        'You read «The goblin silently attacks you».',
        'The book is called "You miss the goblin badly, blocked by the divine intervention of mighty Atid".',
        'You tell the story of a hero who is on fire!',
        'You read «The venom is sucked out of the wound».',
        'The goblin breaks the door!',
        'You wrestle with the question.',
        'The goblin breaks!',
        'You punch the goblin in the unknown artifact, left hand!',
    )
    for source in quoted + unrelated + tuple(keys):
        assert f('combat_text', source) is None, source
        if source.startswith(('You ', 'Вы ')):
            for short in (True, False):
                assert g[b'adventure_strike'](enc(source), short) is None, source
    for source in quoted[:4]:
        for short in (True, False):
            assert f('announcement', source, short) == source, source
    for short in (True, False):
        title = '«The goblin grabs your left hand».'
        assert f('announcement', 'You read ' + title, short) == 'Вы читаете ' + title
    print('Combat boundaries:', len(quoted) + len(unrelated) + len(keys))


def menus(f):
    examples = {
        'aim_weapon': [
            ('punch/right hand', 'Удар правой рукой'),
            ('punch/left hand', 'Удар левой рукой'),
            ('punch/hand', 'Удар рукой'),
            ('kick/foot', 'Пинок ногой'),
            ('punch/right fist', 'Удар правым кулаком'),
            ('punch/left fist', 'Удар левым кулаком'),
            ('kick/left foot', 'Пинок левой ногой'),
            ('пинать/правая ступня', 'Пинок правой ногой'),
            ('хватать/правая кисть', 'Захват правой рукой'),
            ('кусать/зубы', 'Укус зубами'),
            ('жалить/жало', 'Укол жалом'),
            ('плеть/хвост', 'Удар хвостом'),
            ('пощёчина/левая кисть', 'Удар левой рукой'),
            ('strike/*iron spear*', 'Удар *железным копьём*'),
            ('stab/*large iron dagger*', 'Укол *большим железным кинжалом*'),
            ('strike/shaft/+iron morningstars+ [2]', 'Удар древком +железных моргенштернов+ [2]'),
            ('stab/+steel short sword+', 'Укол +стальным коротким мечом+'),
            ('strike/flat/*iron sword*', 'Удар плашмя *железным мечом*'),
            ('strike/pommel/«-iron sword-»', 'Удар навершием «-железного меча-»'),
            ('strike/shaft/{iron spear}', 'Удар древком {железного копья}'),
            ('bash/x+iron shield+x', 'Удар x+железным щитом+x'),
            ('slap/right hand', 'Удар правой рукой'),
            ('strike/handle/iron spear', 'Удар рукоятью железного копья'),
            ('strike/flat of the blade/iron short sword', 'Удар плашмя железным коротким мечом'),
            ('pommel/iron sword', 'Удар навершием железного меча'),
            ('pommel/pommel/iron sword', 'Удар навершием железного меча'),
            ('stab/tip/iron spear', 'Укол остриём железного копья'),
            ('strike/edge/iron sword', 'Удар лезвием железного меча'),
            ('strike/«-iron sword-» [2]', 'Удар «-железным мечом-» [2]'),
            ('bash/>iron mace< [3]', 'Удар >железной булавой< [3]'),
            ('snatch/left hand', 'Захват левой рукой'),
            ('snatch at/left talon', 'Захват левым когтем'),
            ('цапаете/правые когти', 'Захват правыми когтями'),
            ('scratch/right hand', 'Царапнуть правой рукой'),
            ('царапаете/левые когти', 'Царапнуть левыми когтями'),
            ('gore/right horn', 'Удар правым рогом'),
            ('бодаете/левый рог', 'Удар левым рогом'),
            ('stab at/stinger', 'Укол жалом'),
            ('тычете/жало', 'Укол жалом'),
            ('claw/left talons', 'Режущий удар левыми когтями'),
            ('полосуете когтями/правые когти', 'Режущий удар правыми когтями'),
            ('хватаете/правая кисть', 'Захват правой рукой'),
            ('slice/*iron sword*', 'Режущий удар *железным мечом*'),
            ('stick/iron blowdart', 'Укол железным дротиком'),
            ('втыкаете/железо дротик', 'Укол железным дротиком'),
            ('drill/iron enormous corkscrew', 'Сверлить железным огромным штопором'),
            ('сверлите/железо огромный штопор', 'Сверлить железным огромным штопором'),
            ('saw/iron large, serrated disc', 'Пилить железным большим зубчатым диском'),
            ('пилите/железо большой зубчатый диск', 'Пилить железным большим зубчатым диском'),
            ('punch/left fists', 'Удар левыми кулаками'),
            ('kick/right feet', 'Пинок правыми ногами'),
            ('strike/left hands', 'Удар левыми руками'),
            ('strike/right forefeet', 'Удар правыми передними ступнями'),
        ],
        'wrestle_label': [
            ('Grab left hand with right hand', 'Схватить за левую кисть (правой рукой)'),
            ('Grab the left wrist with the right hand', 'Схватить за левое запястье (правой рукой)'),
            ('Gain possession of the *iron sword*', 'Завладеть *железным мечом*'),
            ('Захватывает +железо копьё+', 'Завладеть +железным копьём+'),
            ('Gain possession of x+iron shield+x', 'Завладеть x+железным щитом+x'),
            ('Both holding the *iron sword*', 'Оба держат *железный меч*'),
            ('Оба держат +железо копьё+', 'Оба держат +железное копьё+'),
            ('Sharing the +iron spear+', 'Вместе держите +железное копьё+'),
            ('Делит *медь щит*', 'Вместе держите *медный щит*'),
            ('Grabbed your left hand', 'В захвате — ваша левая кисть'),
            ('Grabbed your right wrist', 'В захвате — ваше правое запястье'),
            ('Хватает ваш правая кисть', 'В захвате — ваша правая кисть'),
            ('Grabbed your first finger, left hand', 'В захвате — ваш первый палец левой кисти'),
            ('Grabbed their left wrist', 'В захвате — левое запястье противника'),
            ('Хватает их правое предплечье', 'В захвате — правое предплечье противника'),
            ('Grabbed their first toe, right foot', 'В захвате — первый палец правой ступни противника'),
            ('Break left arm with right hand', 'Сломать левую руку (правой рукой)'),
            ('Разбить левое предплечье with правая кисть', 'Сломать левое предплечье (правой рукой)'),
            ('Break left wrist', 'Сломать левое запястье'),
            ('Break joint lock of left hand on right wrist',
             'Высвободить правое запястье из болевого захвата (левой рукой)'),
            ('Break choke of right forearm on throat',
             'Высвободить горло из удушающего захвата (правым предплечьем)'),
            ('Grab wrist with hand', 'Схватить за запястье (рукой)'),
            ('Grab ear with left hand', 'Схватить за ухо (левой рукой)'),
            ('Grab forearm with right hand', 'Схватить за предплечье (правой рукой)'),
            ('Grab right hand with left hand', 'Схватить за правую кисть (левой рукой)'),
            ('Grab with +iron spear+', 'Захват +железным копьём+'),
            ('Grab with +large iron dagger+', 'Захват +большим железным кинжалом+'),
            ('Release grip of left hand on *iron morningstar*',
             'Отпустить *железный моргенштерн* (захват левой рукой)'),
            ('Grab first finger, left hand with right hand', 'Схватить за первый палец левой кисти (правой рукой)'),
            ('Grab first toe, right foot with left forearm', 'Схватить за первый палец правой ступни (левым предплечьем)'),
            ('Release grip of left hand on right forearm', 'Отпустить правое предплечье (захват левой рукой)'),
            ('Lock left wrist with right hand', 'Заломить левое запястье (правой рукой)'),
            ('Wrestle the goblin', 'Борьба с гоблином'),
            ('Wrestle the goblin 2', 'Борьба с гоблином 2'),
            ('Wrestle the dwarf Урист Молот', 'Борьба с дварфом (Урист Молот)'),
            ('Wrestle the goblin swordsman', 'Борьба с гоблином-мечником'),
            ('Wrestle the guard', 'Борьба со стражником'),
            ('Wrestle the elephant', 'Борьба со слоном'),
            ('Wrestle the wrestler', 'Борьба с борцом'),
            ('Wrestle the elite wrestler', 'Борьба с элитным борцом'),
            ('Wrestle the soldier', 'Борьба с солдатом'),
            ('Wrestle the hammer lord', 'Борьба с лордом молота'),
            ('Release joint lock of left arm on second right hand',
             'Снять болевой захват со второй правой кисти (левой рукой)'),
            ('Wrestle her', 'Борьба с ней'),
            ('Shake left wrist with right hand', 'Встряхнуть, удерживая за левое запястье (правой рукой)'),
            ('Gouge left eye with right hand', 'Выдавить левый глаз (правой рукой)'),
            ('Strangle throat with right forearm', 'Сдавить горло (правым предплечьем)'),
            ('Break grip of right hand on left wrist', 'Высвободить левое запястье (захват правой рукой)'),
            ('Разбить захват правое предплечье on левая кисть', 'Высвободить левую кисть (захват правым предплечьем)'),
            ('Release joint lock of right forearm on left wrist',
             'Снять болевой захват с левого запястья (правым предплечьем)'),
            ('Освободить захват сустава левое предплечье on правое запястье',
             'Снять болевой захват с правого запястья (левым предплечьем)'),
            ('Loosen joint lock of left hand on right wrist',
             'Ослабить болевой захват правого запястья (левой рукой)'),
            ('Ослабить захват сустава правая кисть on левое запястье',
             'Ослабить болевой захват левого запястья (правой рукой)'),
            ('Release choke of left forearm on neck', 'Снять удушающий захват с шеи (левым предплечьем)'),
            ('Освободить удушающий захват правое предплечье on шея',
             'Снять удушающий захват с шеи (правым предплечьем)'),
            ('Loosen choke of left forearm on throat', 'Ослабить удушающий захват горла (левым предплечьем)'),
            ('Ослабить удушающий захват правая рука on горло', 'Ослабить удушающий захват горла (правой рукой)'),
        ],
        'defense_label': [
            ('Parry punch with right hand (Adequate)', 'Парировать удар правой рукой — ур. 2'),
            ('Block punch with *iron shield* (Adequate)', 'Блокировать удар *железным щитом* — ур. 2'),
            ('Dodge punch with right fist (Adequate)', 'Уклониться от удара правым кулаком — ур. 2'),
            ('Уклонение пинаете with правая ступня (Сносный)', 'Уклониться от пинка правой ногой — ур. 2'),
            ('Dodge slash with +iron sword+ (Novice)', 'Уклониться от режущего удара +железным мечом+ — ур. 1'),
            ('Уклонение рубить with медь боевой топор (Толковый)',
             'Уклониться от рубящего удара медным боевым топором — ур. 3'),
            ('Dodge sting with stinger (Dabbling)', 'Уклониться от укола жалом — азы'),
            ('Dodge bite with teeth (Expert)', 'Уклониться от укуса зубами — ур. 8'),
            ('Dodge snatch with left hand (Legendary)', 'Уклониться от захвата левой рукой — ур. 15'),
            ('Блок жалить with +железо щит+ (Сносный)', 'Блокировать укол +железным щитом+ — ур. 2'),
            ('Парирование плеть with железо копьё (Сносный)', 'Парировать удар железным копьём — ур. 2'),
            ('Dodge claw with right talons (Novice)', 'Уклониться от режущего удара правыми когтями — ур. 1'),
            ('Dodge stab at with stinger (Dabbling)', 'Уклониться от укола жалом — азы'),
            ('Dodge scratch with right talons (Expert)', 'Уклониться от удара правыми когтями — ур. 8'),
            ('Parry gore with left horn (Novice)', 'Парировать удар левым рогом — ур. 1'),
            ('Dodge saw with iron large, serrated disc (Adequate)', 'Уклониться от удара железным большим зубчатым диском — ур. 2'),
            ('Dodge drill with iron enormous corkscrew (Adequate)', 'Уклониться от удара железным огромным штопором — ур. 2'),
        ],
        'aim_rating': [
            ('Impossible VVSlow, very square', 'Не попасть · крайне медленно · почти идеально'),
            ('Невозможно Сверхмедленный, почти идеальный удар', 'Не попасть · крайне медленно · почти идеально'),
            ("Simple VVSlow, can't quite connect", 'Просто · крайне медленно · неполный контакт'),
            ('Простой Сверхмедленный, прямое попадание', 'Просто · крайне медленно · прямое попадание'),
            ('Simple strike, direct hit', 'Попасть просто · прямое попадание'),
        ],
    }
    for raw, label in TRAP_ITEMS:
        examples['aim_weapon'].append((f'strike/*{raw}*', f'Удар *{label}*'))
        examples['wrestle_label'].append((f'Grab with +{raw}+', f'Захват +{label}+'))
        examples['wrestle_label'].append((f'Gain possession of the *{raw}*', f'Завладеть *{label}*'))
    for fn, pairs in examples.items():
        for raw, expected in pairs:
            got = f(fn, raw)
            assert got == expected, (fn, raw, got, expected)
            assert f(fn, expected) in (None, expected), (fn, expected)
    ratings = 0
    for level in ('Impossible', 'Difficult', 'Tricky', 'Normal', 'Easy', 'Easier', 'Simple'):
        for pace in ('VVSlow', 'V Slow', 'Slow', 'strike', 'Fast', 'V Fast', 'VVFast'):
            for hit in ('can only graze', "can't land squarely", "can't quite connect", 'fairly solid',
                        'square', 'very square', 'direct hit'):
                raw = f'{level} {pace}, {hit}'
                got = f('aim_rating', raw)
                assert got and len(got) <= 49 and got.count(' · ') == (1 if pace == 'strike' else 2), (raw, got)
                assert got.startswith('Не попасть · ') == (level == 'Impossible'), (raw, got)
                ratings += 1
    print('Attack ratings within 49 columns:', ratings)
    assert f('aim_weapon', 'strike/*iron spe', '*iron spear*', 35) == 'Удар *железным копьём*'
    assert f('aim_weapon', 'strike/железо боев', 'железо копьё', 36) is None
    assert f('aim_weapon', 'stab/железо коро', 'железо боевой топор', 36) is None
    assert f('aim_weapon', 'stab/железо коро', 'железо короткий меч', 36) == 'Укол железным коротким мечом'
    assert f('aim_weapon', 'strike/*iron spe', '*iron sword*', 35) is None
    assert f('wrestle_label', 'Grab unknown, left hand with right hand') is None
    for raw in ('Break the silence', 'Разбить легенду', 'Хватает ваш рассказ', 'Sharing a thought',
                'Gain possession of the unknown artifact', 'Wrestle the lever', 'Wrestle the stone'):
        assert f('wrestle_label', raw) is None, raw
    aim = [
        ('Shoot the goblin', 'Выстрелить в гоблина'),
        ('Shoot the dwarf Урист Молот', 'Выстрелить в дварфа (Урист Молот)'),
        ('Shoot the goblin fighter', 'Выстрелить в гоблина-бойца'),
        ('Shoot the axeman', 'Выстрелить в секироносца'),
        ('Shoot the recruit', 'Выстрелить в новобранца'),
        ('Shoot the goblin (tame)', 'Выстрелить в ручного гоблина'),
        ('Shoot the dog 1 (Tame)', 'Выстрелить в ручную собаку 1'),
        ('Shoot the horse 2 (приручено)', 'Выстрелить в ручную лошадь 2'),
        ('Shoot the stray dog 2 (Tame)', 'Выстрелить в ручную собаку 2 без хозяина'),
        ('Shoot the war horse 1', 'Выстрелить в боевую лошадь 1'),
        ('Shoot the war dog 1', 'Выстрелить в боевого пса 1'),
        ('Shoot the hunting dog 1', 'Выстрелить в охотничью собаку 1'),
        ('Shoot the fierce wolf 1', 'Выстрелить в яростного волка 1'),
        ('Shoot the agitated grizzly bear 2', 'Выстрелить во взволнованного гризли 2'),
        ('Shoot the ghostly dwarf 1', 'Выстрелить в призрака дварфа 1'),
        ('Shoot the pike 2', 'Выстрелить в щуку 2'),
        ('Shoot the raven hatchling 3', 'Выстрелить в детёныша чёрного ворона 3'),
        ('Shoot the giant raven hatchling', 'Выстрелить в детёныша гигантского чёрного ворона'),
        ('Shoot the ogress', 'Выстрелить в огриху'),
        ('Shoot the worker ant woman 2', 'Выстрелить в муравьеженщину-рабочую 2'),
        ('Shoot the goat kid', 'Выстрелить в козлёнка козы'),
        ('Shoot the horse foal', 'Выстрелить в жеребёнка лошади'),
        ('Shoot the cow calf', 'Выстрелить в телёнка коровы'),
        ('Shoot the elk 2', 'Выстрелить в вапити 2'),
        ('Shoot the moose 2', 'Выстрелить в лося 2'),
        ('Shoot the fierce floating guts 2', 'Выстрелить в яростных парящих потрохов 2'),
        ('Shoot the war blacktip reef shark 3', 'Выстрелить в боевую чернопёрую рифовую акулу 3'),
        ('Throw at the goblin swordsman', 'Метнуть в гоблина-мечника'),
        ('Quickly shoot the goblin 2', 'Быстро выстрелить в гоблина 2'),
        ('Throw at her', 'Метнуть в неё'),
        ('Aim carefully and shoot him', 'Прицельно выстрелить в него'),
        ('Quickly throw at them', 'Быстро метнуть в них'),
    ]
    for raw, expected in aim:
        got = f('projectile_choice', raw, None, 55)
        assert got == expected, (raw, got, expected)
    names = [
        ('Aim carefully and shoot The goblin 2 (Зулбан Кибурмим)', None, 55,
         'Прицельно выстрелить в гоблина 2 (Зулбан Кибурмим)'),
        ('Aim carefully and shoot The goblin 2 (Зулбан Кибурмим)', None, 43,
         'Прицельный выстрел — Зулбан Кибурмим 2'),
        ('Quickly shoot The goblin 2 (Зулбан Кибурмим)', None, 43,
         'Быстрый выстрел — Зулбан Кибурмим 2'),
        ('Aim carefully and shoot The goblin 2 (Зулбан Кибурмим)', None, 32,
         'Прицельно — Зулбан Кибурмим 2'),
        ('Shoot Urist McAxedwarf', 'urist mcaxedwarf', 55, 'Выстрелить в Urist McAxedwarf'),
        ('Shoot Urist McAxedwarf', 'другой боец', 55, None),
        ('Throw at the dwarf Ури...', 'урист молот', 55, 'Метнуть в дварфа (Урист Молот)'),
    ]
    for raw, native, width, expected in names:
        got = f('projectile_choice', raw, native, width)
        assert got == expected and (not got or len(got) <= width), (raw, width, got, expected)
    print('Combat menu labels:', sum(map(len, examples.values())) + len(aim) + len(names) + 3)


def grip_rows(lua, handlers, f):
    """Replay the three-line choice layout, with long generated body names."""
    examples = (
        'Break joint lock of right forearm on fourth right front toes',
        'Release choke of left forearm on fourth right front toe',
        'Shake fourth right front toes with right forearm',
        'Gain possession of the *iron sword*',
    )
    expected = [f('wrestle_label', s) for s in examples]
    assert all(len(s) > 78 for s in expected[:3])
    state = lua.execute(b"""
        dfhack={gui={matchFocusString=function(a,b) return a==b end},screen={
            readTile=function() return {bg=3} end, getKeyDisplay=function(i) return df.keys[i] end}}
        df={interface_key={OPTION1=1,OPTION2=2,OPTION3=3,OPTION4=4},keys={'a','b','c','d'}}
        return {adventure={attack={open=true,mode=9,wrestle={},cl_type={1,2,3,4,5,6,7},scroll_position_cl=3}},
                help={open=false},view_sheets={open=false}}
    """)
    for width, key in ((108, 'a'), (160, 'Ctrl+a'), (192, 'Shift+a'), (160, 'B')):
        height = 50
        x = width // 2 - 49
        grid = [bytearray(b' ' * width) for _ in range(height)]

        def put(left, top, value):
            assert 0 <= top < height and 0 <= left <= width - len(value)
            grid[top][left:left + len(value)] = value

        def text(left, top, size):
            return bytes(grid[top][left:left + size])

        def paint(left, top, old, new, *style):
            assert text(left, top, len(old)) == old
            if top > 30 and (top - 30) % 3 == 1:
                assert style and style[-1] == top - 1
            put(left, top, new.ljust(len(old)))

        def hotkey(pen, left, top, chars, _):
            assert pen[b'fg'] == 2 and pen[b'bg'] == 3 and pen[b'bold']
            put(left, top, chars)

        ctx = lua.globals()
        ctx[b'dfhack'][b'screen'][b'paintString'] = hotkey
        ctx[b'df'][b'keys'][1] = enc(key)
        put(x, 30, enc('Борьба Гоблин 2'))
        put(x + 92, 30, enc('Готово'))
        for i, raw in enumerate(examples):
            y = 33 + 3 * i
            put(x + 12, y, enc(raw))
            put(x + 5, y + 1, b'*')
            put(x + 91, y + 1, b'#')
        # If the row below a choice is in use, leave both lines to the game.
        put(x + 24, 34, enc('Чужая подпись'))
        untouched = [bytes(grid[j]) for j in (33, 34)]
        handlers[b'aim_draw'](state, b'dungeonmode/Attack', width, height, text, paint)
        assert [bytes(grid[j]) for j in (33, 34)] == untouched
        put(x + 24, 34, b' ' * len('Чужая подпись'))
        for _ in range(2):
            handlers[b'aim_draw'](state, b'dungeonmode/Attack', width, height, text, paint)
            assert dec(text(x + 92, 30, 6)) == 'Готово'
            for i, label in enumerate(expected):
                y = 33 + 3 * i
                first, second = (dec(text(x + 8, j, 83)).strip() for j in (y, y + 1))
                row = ' '.join(filter(None, (first, second)))
                assert row == (key if not i else 'abcd'[i]) + ' ' + label, (width, row, label)
                assert text(x + 5, y + 1, 1) == b'*' and text(x + 91, y + 1, 1) == b'#'
    # hold114B/underAttack:39. DF paints the right-aligned name first.
    # A six-cell target overwrites T in The, a seven-cell target leaves e.
    attack = state[b'adventure'][b'attack']
    rows = (('голова', 'голова'), ('лодыжка', 'лодыжка'), ('глаз', 'глаз'),
            ('forearm', 'предплечье'), ('left eye', 'левый глаз'),
            ('левый усик', 'левый усик'), ('правое веко', 'правое веко'),
            ('верхний отдел позвоночника', 'верхний отдел позвоночника'),
            ('четвёртые правые передние пальцы ноги', 'четвёртые пальцы правых передних ног'))
    attack[b'wrestle'] = lua.table_from([1] * len(rows))
    attack[b'cl_type'] = lua.table_from([])
    attack[b'scroll_position_cl'] = 0
    title = 'Королева-консорт Тикут Ликотэстил'
    for width in (108, 160, 192):
        x = width // 2 - 49
        grid = [bytearray(b' ' * width) for _ in range(height)]
        put(x, 12, enc('Борьба ' + title))
        put(x + 92, 12, enc('Готово'))
        for i, (part, _) in enumerate(rows):
            y = 15 + 3 * i
            put(x, y, enc('Вы'))
            put(x + 29, y, enc('правое плечо'))
            put(x + 51, y, b'*')
            put(x + 55, y, enc(('The ' + title[0].lower() + title[1:]).rjust(42)))
            put(x + 55, y, enc(part))
            put(x + 97, y, b'#')
        assert text(x + 55, 15, 9) == enc('головаhe ')
        assert text(x + 55, 30, 12) == enc('левый усикор')
        original = [row[:] for row in grid]
        put(x + 58, 40, enc('Занятая строка'))
        before = [row[:] for row in grid]
        handlers[b'aim_draw'](state, b'dungeonmode/Attack', width, height, text, paint)
        assert grid[39:41] == before[39:41]
        grid = original
        for _ in range(2):
            handlers[b'aim_draw'](state, b'dungeonmode/Attack', width, height, text, paint)
            for i, (_, label) in enumerate(rows):
                y = 15 + 3 * i
                first, second = (dec(text(x + 55, j, 42)).strip() for j in (y, y + 1))
                expected = label + ' — Тикут Ликотэстил'
                assert ' '.join(filter(None, (first, second))) == expected, (first, second, expected)
                assert bool(second) == (len(expected) > 42)
                assert dec(text(x, y, 51)).split() == ['Вы', 'правое', 'плечо']
                assert text(x + 51, y, 1) == b'*' and text(x + 97, y, 1) == b'#'
            assert text(x + 92, 12, 6) == enc('Готово')
    print('Held targets: 9 labels, 3 widths, 2 passes, adjacent icon and arm unchanged')
    print('Wrestling layout: 3 widths, 4 bindings, 4 choices, 2 passes and occupied rows')


def lesson_rows(lua, handlers, f):
    """hold114C/stepK, including the hand overlapping the right-aligned title."""
    state = lua.execute(b"""
        dfhack={gui={matchFocusString=function(a,b) return b:find(a,1,true)~=nil end},screen={
            readTile=function() return {bg=3} end, getKeyDisplay=function(i) return string.char(96+i) end}}
        df={interface_key={OPTION1=1,OPTION2=2,OPTION3=3,OPTION4=4,OPTION5=5,OPTION6=6}}
        return {adventure={attack={open=true,mode=8,wrestle={1},cl_type={1,2,3,4,5,6},scroll_position_cl=0}},
                help={open=true},view_sheets={open=false}}
    """)
    focus = b'dungeonmode/Help|dungeonmode/Attack'
    options = (
        ('Бороться с помощью правое предплечье', 'Приёмы правым предплечьем'),
        ('Хватать with правое плечо', 'Захват правым плечом'),
        ('Хватать with левое плечо', 'Захват левым плечом'),
        ('Хватать with левое предплечье', 'Захват левым предплечьем'),
        ('Хватать with железное копьё', 'Захват железным копьём'),
        ('Хватать with медный щит', 'Захват медным щитом'),
    )
    for width in (160, 192):
        x = width // 2 - 49
        grid = [bytearray(b' ' * width) for _ in range(66)]
        panel = width - 89

        def put(left, y, value):
            assert 0 <= y < 66 and 0 <= left <= width - len(value)
            grid[y][left:left+len(value)] = value

        def text(left, y, n):
            return bytes(grid[y][left:left+n])

        def paint(left, y, old, new, *style):
            assert y > 32 and text(left, y, len(old)) == old
            put(left, y, new.ljust(len(old)))

        def key(pen, left, y, value, _):
            assert y > 32 and pen[b'fg'] == 2 and pen[b'bg'] == 3 and pen[b'bold']
            put(left, y, value)

        lua.globals()[b'dfhack'][b'screen'][b'paintString'] = key
        put(panel, 11, enc('Здесь можно схватить противника и провести один из'))
        put(panel, 26, enc('Не показывать'))
        put(panel + 24, 31, enc('Хорошо'))
        put(x, 36, enc('Борьба Королева-консорт Тикут Ликотэстил'))
        put(x + 92, 36, enc('Готово'))
        put(x, 39, enc('Вы                      правое предплечье'))
        put(x + 55, 39, enc('правая кистьолева-консорт Тикут Ликотэстил'))
        for i, (src, _) in enumerate(options):
            put(x + (9 if i < 4 else 8), 43 + 3*i, enc(src))
        original = [row[:] for row in grid]
        # A different help page or a title covered by the panel is off limits.
        put(panel, 11, enc('Другая подсказка'))
        before = [row[:] for row in grid]
        handlers[b'aim_draw'](state, focus, width, 66, text, paint)
        assert before == grid
        grid = [row[:] for row in original]
        grid[30], grid[36] = grid[36], grid[30]
        before = [row[:] for row in grid]
        handlers[b'aim_draw'](state, focus, width, 66, text, paint)
        assert before == grid
        grid = [row[:] for row in original]
        for _ in range(2):
            handlers[b'aim_draw'](state, focus, width, 66, text, paint)
            assert grid[:36] == original[:36]
            assert text(x + 92, 36, 6) == enc('Готово')
            assert dec(text(x, 36, 90)).rstrip() == 'Борьба с супругой короля (Тикут Ликотэстил)'
            assert grid[39][:x+55] == original[39][:x+55]
            assert dec(text(x + 55, 39, 42)).rstrip() == 'правая кисть — Тикут Ликотэстил'
            for i, (_, label) in enumerate(options):
                assert dec(text(x + 11, 43 + 3*i, 86)).rstrip() == 'abcdef'[i] + ' ' + label
        # The heading can have already been translated, as in choice2.
        grid[39] = original[39][:]
        state[b'help'][b'open'] = False
        handlers[b'aim_draw'](state, b'dungeonmode/Attack', width, 66, text, paint)
        assert dec(text(x + 55, 39, 42)).rstrip() == 'правая кисть — Тикут Ликотэстил'
        state[b'help'][b'open'] = True
    print('Wrestling lesson: 2 widths, 6 visible choices, clipped title, unrelated and overlapping panels')


def attack_rows(lua, handlers, f):
    """Keep long item names, key, coloured leader, modifier and neighbour."""
    examples = (
        ('strike/pommel/«-iron long sword-»', 'Удар навершием', '«-железного длинного меча-»'),
        ('strike/flat of the blade/«-steel two-handed sword-»', 'Удар плашмя', '«-стальным двуручным мечом-»'),
        ('strike/+iron large, serrated disc+', 'Удар', '+железным большим зубчатым диском+'),
        ('slash/+steel short sword+', 'Разрез +стальным коротким мечом+', ''),
    )
    state = lua.execute(b"""
        dfhack={gui={matchFocusString=function(a,b) return a==b end},items={
            getDescription=function(item,mode) assert(mode==0) return item end}}
        return {adventure={attack={open=true,mode=4,custom_combat={aim_mod={true,true,true,true,true,true}},
            scroll_position_aim_attack=2}},view_sheets={open=false},help={open=false}}
    """)
    moves = state[b'adventure'][b'attack'][b'custom_combat'][b'aim_mod']
    raw_rating = 'Impossible VVSlow, very square'
    for i, (src, _, _) in enumerate(examples):
        moves[i + 2] = lua.table_from({b'attack_item': enc(src.rsplit('/', 1)[1])})
    for width in (108, 160, 192):
        height = 50
        x = width // 2 - 49
        grid = [bytearray(b' ' * width) for _ in range(height)]

        def text(left, y, n):
            return bytes(grid[y][left:left+n])

        def put(left, y, value):
            assert 0 <= y < height and 0 <= left <= width - len(value)
            grid[y][left:left+len(value)] = value

        def paint(left, y, old, new, *style):
            assert text(left, y, len(old)) == old
            if y % 3 == 1:
                assert style == (x + 5, y - 1)
            put(left, y, new.ljust(len(old)))

        put(x, 30, enc('Атаковать верх тела:'))
        put(x + 92, 30, enc('Готово'))
        for i, (src, _, _) in enumerate(examples):
            y = 33 + 3 * i
            put(x, y, enc(' * ' + 'abcd'[i] + ' ' + src[:34].ljust(36, '·') + raw_rating))
            put(x + 93, y, enc('+-!+'[i]))
            put(x + 4, y + 1, b'|')
            put(x + 93, y + 1, b'#')
        # A nonempty continuation line must never be repainted.
        original = [row[:] for row in grid]
        put(x + 17, 34, enc('Чужая подпись'))
        occupied = grid[34][:]
        handlers[b'aim_draw'](state, b'dungeonmode/Attack', width, height, text, paint)
        assert grid[34] == occupied and grid[33][:x + 41] == original[33][:x + 41]
        grid = original
        for _ in range(2):
            handlers[b'aim_draw'](state, b'dungeonmode/Attack', width, height, text, paint)
            assert text(x + 92, 30, 6) == enc('Готово')
            for i, (src, action, item) in enumerate(examples):
                y = 33 + 3 * i
                assert text(x, y, 5) == enc(' * ' + 'abcd'[i] + ' ')
                assert text(x + 5, y, 36) == enc(action.ljust(36, '·')), (width, src, dec(bytes(grid[y])))
                assert dec(text(x + 41, y, 52)).strip() == f('aim_rating', raw_rating)
                assert text(x + 93, y, 1) == enc('+-!+'[i])
                assert text(x + 4, y + 1, 90) == enc('|' + item.ljust(88) + '#')
    print('Attack layout: 3 widths, 4 weapons, 2 passes, complete names and occupied rows')


def run():
    lua, g, handlers, f = initial()
    checked = 0

    def check(source, full, short=None):
        nonlocal checked
        brief = short or full
        for fn, args, expected in (
            ('combat_text', (), full),
            ('announcement', (False,), full),
            ('announcement', (True,), brief),
        ):
            got = f(fn, source, *args)
            assert got == expected, (fn, args, source, got, expected)
        # Pure Russian lines ordinarily bypass the shared report parser.
        direct = f('translate_report', source)
        if direct is not None or any(ch.isascii() and ch.isalpha() for ch in source):
            assert direct == full, ('translate_report', source, direct, full)
        for text in {full, brief}:
            for short_mode in (False, True):
                assert f('announcement', text, short_mode) == text, text
            for name in ('combat_text', 'translate_report'):
                again = f(name, text)
                assert again in (None, text), ('redisplay', name, text, again)
        checked += 1

    strikes(check)
    mixed_strikes(check)
    redisplayed_strikes(check)
    natural_attacks(check)
    weapon_parts(check)
    escapes(check)
    escape_results(check)
    owners(check)
    grab_actions(check)
    mixed_grabs(check)
    wrestling(check)
    latches(check)
    torn_grips(check)
    transfers(check)
    pushes(check)
    attempted_moves(check)
    joint_moves(check)
    grips(check)
    lost_grips(check)
    holder_limbs(check)
    embedded_locations(check)
    still_stuck(check)
    native_states(check)
    native_possession(check)
    weapon_possession(check)
    climbing_holds(check)
    named_holds(check)
    grip_attempts(check)
    defense(check)
    opposed_defense(check)
    counters(check)
    distance(check)
    charges(check)
    exchanges(check)
    evasive_steps(check)
    named_replies(check)
    named_fighters(check)
    animal_targets(check)
    species_targets(check)
    special_fighters(check)
    body_sites(check)
    unsided(check)
    professions(check)
    weapon_nouns(check)
    trap_parts(check)
    weapon_events(check)
    arena_log_b(check)
    gem_equipment(check)
    extraction(check)
    ammunition_counts(check)
    projectiles(check)
    owned_projectiles(check)
    marked_projectiles(check)
    mixed_projectiles(check)
    flight_paths(check)
    collisions(check)
    archery(check)
    loose_shots(check)
    ready_shots(check)
    armor(check)
    armor_deflections(check)
    native_impacts(check)
    protection(check)
    impacts(check)
    spilling(check)
    force_effects(check)
    damage_amounts(check)
    torn_items(check)
    consequences(check)
    webs(check)
    breath(check)
    temperature(check)
    parenthesized_roles(check)
    silent_actions(check)
    intervention(check)
    awareness(check)
    trances(check)
    contact(check)
    mixed_fluids(check)
    injuries(check)
    injury_chains(check)
    injury_sites(check)
    bleeding(check)
    bleeding_sites(check)
    multiple_wounds(check)
    fatal_wounds(check)
    fatal_exposure(check)
    final_events(check)
    group_findings(check)
    animal_groups(check)
    named_units(check)
    found_fighters(check)
    assailants(check)
    regrowth(check)
    recovery(check)
    hazard_endings(check)
    sudden_effects(check)
    recovery_ends(check)
    conditions(check)
    boundaries(g, f)
    menus(f)
    body_dictionary(g, f)
    ammunition_dictionary(g, f)
    grip_rows(lua, handlers, f)
    lesson_rows(lua, handlers, f)
    attack_rows(lua, handlers, f)
    print('Combat reports (full and short):', checked)


if __name__ == '__main__':
    run()
