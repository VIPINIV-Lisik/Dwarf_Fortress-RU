from pathlib import Path
def runtime_file(path):
    r=Path(path)
    if r.suffix.lower()=='.exe':
        return False
    if r.parts[0]!='hack' or len(r.parts)<2:
        return True
    block=r.parts[1]
    if block in ('stonesense','scripts'):
        return False
    if block=='plugins':
        return r.name=='overlay.plug.dll'
    if block.startswith('allegro'):
        return False
    return True

