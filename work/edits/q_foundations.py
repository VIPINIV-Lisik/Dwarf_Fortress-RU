import re


def apply(t):
    # A building or settlement can bear the name of a living creature.
    # In quotation marks its official name stays in the nominative even
    # when the governing verb normally takes the animated accusative.
    for row in t.tables['phrases']+t.tprep:
        if row[0]!='T' or not row[1].startswith('In '):
            continue
        source,ru=row[1:3]
        if ' constructed {' in source:
            ru=re.sub(r'возводит \{([BCS]):acc\}',r'возводит «{\1}»',ru)
        elif ' founded {' in source:
            ru=re.sub(r'основывает \{([BC]):acc\}',r'основывает поселение «{\1}»',ru)
        t.change(row,2,ru,'T',source)
