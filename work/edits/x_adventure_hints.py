"""Short help for skills and attributes in the Adventure character creator."""


def apply(t):
    # Charging in this panel is a running attack. The combat panel calls
    # it "натиск". The strength tooltip also covers armour encumbrance.
    for source,label in {
        'Affects breath.': 'Влияет на запас воздуха.',
        'Affects stamina recover, ability to remain standing when tired, and breath.':
            'Влияет на восстановление сил, дыхание и способность держаться на ногах при усталости.',
        'Affects healing rate of damaged tissues.':
            'От этой характеристики зависит, как быстро заживают раны.',
        'Affects physical size, attack power, charging, armor ungainliness, throwing power, carrying capacity, and movement speed.':
            'Влияет на размеры тела, силу ударов и бросков, натиск, скорость передвижения и вес переносимого груза. Чем сильнее герой, тем меньше доспехи сковывают его движения.',
        'Affects response to attempts at flattery in arguments and generally.':
            'Влияет на реакцию на лесть как в споре, так и в обычном разговоре.',
        'Affects attempts to calm people or to respond passively in arguments.':
            'Помогает успокоить собеседника или ответить так, чтобы не обострять спор.',
        'Not useful unless you retire and subsequently become a resident in Fortress mode.':
            'Пригодится, только если герой завершит приключения и поселится в вашей крепости.',
        'Affected by attributes:': 'Важные характеристики',
        'Allows insight into emotional states during conversations.':
            'Помогает понять, что чувствует собеседник.',
        'Affects response to jokes.': 'Влияет на реакцию на шутки.',
        'Affects the quality of poetry.': 'Влияет на качество стихов.',
        'Affects all spoken performances, from poetry recitals to preaching to storytelling to certain musical forms.':
            'Влияет на чтение стихов вслух, проповеди, рассказы и исполнение некоторых музыкальных произведений.',
        'Partially used in place of low musical performance skills.':
            'Частично восполняет недостаток музыкальных навыков при выступлении.',
        'Performance skill.': 'Исполнительский навык.',
        'Required to climb difficult surfaces safely.':
            'Нужен, чтобы безопасно взбираться по сложным поверхностям.',
        'Affects ability to remain hidden while sneaking.':
            'Помогает подкрасться незаметно.',
        'Affects ability to spot and interpret tracks and other spoor.':
            'Помогает читать следы и замечать другие признаки чужого присутствия.',
        'Improves combat opportunities and ranged accuracy while mounted.':
            'Верхом даёт больше возможностей в бою и повышает точность стрельбы.',
        'Partially used in place of low melee skills.':
            'Частично восполняет недостаток навыков ближнего боя.',
        'Partially used in place of low ranged skills.':
            'Частично восполняет недостаток навыков дальнего боя.',
        'Affects trap detection, ambusher detection, charge defense, and provides enemy attack information.':
            'Помогает заметить ловушку или засаду, устоять под натиском и распознать готовящуюся атаку противника.',
        'Required to swim well without floundering.':
            'Нужен, чтобы уверенно плавать.',
        'Affects ability to remain standing when tired.':
            'Помогает держаться на ногах даже при сильной усталости.',
        'Affects maximum number of followers.':
            'Определяет, сколько спутников может повести за собой герой.',
        'Affects charging, your combat opportunities, and enemy combat opportunities.':
            'Влияет на натиск и боевые возможности героя и противника.',
        'Affects resistance to poisons and infections.':
            'Влияет на устойчивость к ядам и инфекциям.',
        'Affects skills:': 'Связанные навыки',
        ' (minor)': ' (слабо)',
        'Crafting skill.': 'Ремесленный навык.',
        'A novice level is required to read anything.':
            'Чтобы читать, нужен навык хотя бы 1-го уровня.',
        'Has a minor affect on all writing (poetry and prose.)':
            'Немного влияет на качество стихов и прозы.',
        'Affects the quality of writing aside from poetry.':
            'Влияет на качество всех текстов, кроме стихов.',
        'Ability to throw objects.': 'Умение метать предметы.',
        'Ability to fight with objects not covered by other skills.':
            'Умение сражаться предметами, для которых нет отдельного навыка.',
        'Create a sharp rock with two rocks.':
            'Позволяет заострить один камень с помощью другого.',
        'Requires an item with a sharp edge.':
            'Нужен предмет с острой кромкой.',
        'Affects wrestling and charging.':
            'Влияет на борьбу и натиск.',
        'Affects attacks with hand-like appendages.':
            'Влияет на удары руками и похожими на них конечностями.',
        'Affects attacks with foot-like appendages.':
            'Влияет на удары ногами и похожими на них конечностями.',
        'Affects attacks with mouths and teeth.':
            'Влияет на атаки пастью и зубами.',
        'Affects ability to withstand pain and stress.':
            'Помогает переносить боль и справляться со стрессом.',
        'Affects ability to block melee and ranged attacks with a shield.':
            'Помогает отражать щитом атаки в ближнем и дальнем бою.',
        'Affects ability to move quickly and dodge while armored.':
            'Позволяет даже в доспехах быстро двигаться и уклоняться от ударов.',
        'Affects ability to dodge melee and ranged attacks.':
            'Помогает уклоняться от атак в ближнем и дальнем бою.',
    }.items():
        assert source in t.data['exe_dict'],source
        t.term(source,label,'existing')
