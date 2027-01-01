"""Keep the envoy's whole speech and its individually rendered sentences in sync."""
from common import load_terms


SPEAKER = '[C:VAR:MEETING:ACTOR][VAR:NATIVENAME:MEETING:ACTOR]:'
NOBLE = '[VAR:NATIVENAME:MEETING:NOBLE]'


def apply(t):
    speech = load_terms('envoys.tsv')
    used = set()
    for line, ru in speech.items():
        if line not in t.tkeys or line.count('{X}') != ru.count('{X}'):
            raise ValueError(f'envoys.tsv: invalid sentence or name field in {line!r}')
        t.pattern(line, ru)
        # When the name wraps separately the first sentence can retain
        # the colon as part of the lookup key.
        if ': ' + line in t.tkeys:
            t.pattern(': ' + line, ': ' + ru)

    for key in t.data['exe_dict']:
        if not key.startswith(SPEAKER) or key.endswith(' '):
            continue  # Open-ended sentences take a product or a quantity.
        body = key[len(SPEAKER):]
        indent = body[:len(body) - len(body.lstrip(' '))]
        end = '[B]' if body.endswith('[B]') else ''
        parts = body[len(indent):].removesuffix('[B]').replace(NOBLE, '{X}').split('  ')
        if not any(part in speech for part in parts):
            continue
        if not all(part in speech for part in parts):
            raise ValueError(f'envoys.tsv: incomplete speech {key!r}')
        translated = '  '.join(speech[part] for part in parts).replace('{X}', NOBLE)
        t.term(key, SPEAKER + indent + translated + end, 'existing')
        used.update(parts)
    if speech.keys() - used:
        raise ValueError(f'envoys.tsv: unused sentences {speech.keys() - used}')
