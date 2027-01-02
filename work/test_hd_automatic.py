"""Verify the automatic workshop order states and the separate cloth filter."""
import sys

from common import BUILD, W, enc, read, rows
from test_hd_labels import bordered, check_row, read_frame


CONTROLS = {
    13: [('Automatically weave all thread', 'Автоматически ткать из всех нитей'),
         ('Automatically weave dyed thread', 'Автоматически ткать только из крашеных нитей'),
         ('No automatic weaving', 'Не ткать автоматически')],
    16: [('Use any cloth', 'Брать любую ткань'),
         ('Use only dyed cloth', 'Брать только крашеную ткань')],
    19: [('Automatically collect webs', 'Автоматически собирать паутину'),
         ('No automatic web collection', 'Не собирать паутину автоматически')],
    22: [('Slaughter any marked animal', 'Автоматически забивать помеченных животных'),
         ('No automatic slaughter', 'Не забивать животных автоматически')],
}
FOCUS = 'dwarfmode/Info/LABOR/STANDING_ORDERS/AUTOMATED_WORKSHOPS'


def dictionaries():
    for table in ('exe_dict', 'dictionary'):
        values = dict(rows(table, BUILD))
        for choices in CONTROLS.values():
            for key, text in choices:
                assert values[key] == text, (table, key, values[key])
                assert len(enc(text)) <= 46, (key, text)


def check(tag):
    assert tag.isalnum() and tag[-1] in 'FQ'
    size = {'F': '1920×1080', 'Q': '2560×1440'}[tag[-1]]
    folder = W / 'screens' / tag
    controls = CONTROLS
    if tag in ('hdFort6F', 'hdFort6Q'):
        previous = {13: 'Не ткать без заказа', 19: 'Не собирать паутину без заказа',
                    22: 'Не забивать без заказа'}
        controls = {y: list(options) for y, options in CONTROLS.items()}
        for y, label in previous.items():
            # The last choice disables automation. Weaving has a third state.
            controls[y][-1] = (controls[y][-1][0], label)
    plan = read(folder / 'plan.txt').splitlines()
    start, end = plan.index('snap standing'), plan.index('snap standing3')
    cycle = [f'click 20 {y}' for y in controls]
    actions = [c for c in plan[start:end+1] if not c.startswith(('wait ', 'untilcaption '))]
    assert actions == ['snap standing', *cycle, 'snap standing1', *cycle,
                       'snap standing2', 'click 20 13', 'snap standing3']
    states = {y: [] for y in controls}
    original = None
    for name in ('standing', 'standing1', 'standing2', 'standing3'):
        frame = read_frame(folder, name, size, FOCUS)
        lines, tiles, _ = frame
        if original is None:
            original = frame
        for row in range(12, 27):
            assert tiles[row][6:56] == original[1][row][6:56], (tag, name, 'background', row)
            if row not in controls or name == 'standing3':
                assert frame[2][row][6:56] == original[2][row][6:56], (tag, name, 'neighbour', row)
        for y, choices in controls.items():
            value = lines[y][8:55].rstrip()
            assert value in dict(choices).values(), (tag, name, y, value)
            check_row(frame, y, 8, value, None, 7)
            for j in (y-1, y, y+1):
                bordered(tiles[j], 6, 55)
            states[y].append(value)
        assert lines[25][8:55].strip() == 'Автоматически разделывать туши'
    for y, choices in controls.items():
        initial = choices[0][1]
        history = states[y]
        assert history[0] == history[-1] == initial, (tag, y, history)
        # Both recordings cycle through all thread, manual, then dyed thread.
        if y == 13:
            assert history[1:3] == [choices[2][1], choices[1][1]], (tag, y, history)
        else:
            assert history[1:3] == [choices[1][1], initial], (tag, y, history)
    print(tag, 'nine order states, four controls restored after clicks')


if __name__ == '__main__':
    dictionaries()
    for trial in sys.argv[1:]:
        check(trial)
