"""Keep the whole tooltips and DF's line-by-line lookup in agreement."""
from textwrap import wrap


# DF 53.18 looks up the same tooltip either as a whole or by screen row.
# Only the whole sentence is a usable translation pair in OmegaT.
HELP_FRAGMENT_ROWS = range(21120, 21280)


def apply(t):
    # A key may occur in multiple tips, even in a different position.
    keys = {t.tables['dictionary'][i][0] for i in HELP_FRAGMENT_ROWS}
    translations = {}

    def add(source, text, width):
        parts = []
        rest = source
        while rest:
            part = next((rest[:n] for n in range(min(len(rest), width + 1), 0, -1)
                         if rest[:n] in keys), None)
            if not part:
                raise ValueError(f'Unknown help fragment {rest!r} in {source!r}')
            parts.append(part)
            rest = rest[len(part):]

        existing = [t.value(key) for key in parts]
        if ''.join(existing).strip() == text:
            lines = existing
        else:
            # Leave one cell for the space between neighbouring fragments.
            words = wrap(text, width - 1, break_long_words=False, break_on_hyphens=False)
            if len(words) > len(parts) or any(len(s) >= width for s in words):
                raise ValueError(f'Help text exceeds {len(parts)} lines of {width} cells: {text!r}')
            lines = [s + ' ' for s in words[:-1]] + words[-1:]
            # A single space clears a leftover line without an empty value.
            lines.extend([' '] * (len(parts) - len(lines)))

        for key, line in zip(parts, lines, strict=True):
            if translations.setdefault(key, line) != line:
                raise ValueError(f'Inconsistent shared help fragment {key!r} in {source!r}')

    # Zone tooltips and the three recenter buttons use 24 cells. Entries
    # 144 and 145 are drawing instructions without fragment lookups.
    for number in (141, 142, 143, *range(146, 166), 235, 237, 239):
        _, width, source, text = t.tables['wrap'][number - 1]
        add(source, text, int(width))

    for index in (23109, 23110, 23112, 23113, 23114):
        source, text = t.tables['exe_dict'][index]
        add(source, text, 49)

    if len(translations) != len(HELP_FRAGMENT_ROWS):
        raise ValueError('The short-help dictionary block no longer matches the complete tips')
    for key, line in translations.items():
        t.term(key, line, 'ui')
