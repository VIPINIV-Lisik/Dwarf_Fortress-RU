"""Optional PNG evidence from the SDL2 software renderer of a disposable test copy.

Run hd_scenarios.py --png=title,video,key hdKey10F hdKey10Q. The optional
native module is built inside this temporary bench and is never packaged.
"""
import re
import shutil
import struct
import subprocess

from common import W, digest


FILES = ('raster.c', 'SDL2.def', 'SDL2_image.def', 'compile-raster.cmd')
HOOK = b"""  if qa_png[out] then
    assert(os.getenv('SDL_VIDEODRIVER')=='dummy')
    local shot=assert(package.loadlib('./qa/hd-snapshot.dll','export_game_frame'))
    shot()
    assert(os.rename('qa/pending.png','qa/'..out..'.png'))
  end
"""


def install(qa, commands, names):
    """Only enable screenshots in a new hd_capture bench with explicit frame names."""
    assert qa.resolve() == qa and qa.parent.parent == W/'staging/hd-capture'
    assert qa.name == 'test' and qa.parent.name.startswith('bench_')
    assert names and len(names) == len(set(names))
    for name in names:
        assert re.fullmatch('[a-zA-Z0-9_]+', name) and commands.count('snap '+name) == 1, name
    script = qa/'hack/scripts/ru-screen-test.lua'
    assert script.resolve() == script and script.read_bytes() == (W/'screen_test.lua').read_bytes()
    source = W/'qa_capture'
    here = qa.parent/'compile'
    here.mkdir()
    for file in FILES:
        shutil.copyfile(source/file, here/file)
    subprocess.run(['cmd.exe', '/d', '/c', 'compile-raster.cmd'], cwd=here, check=True,
                   creationflags=subprocess.CREATE_NO_WINDOW)
    dll = qa/'qa/hd-snapshot.dll'
    assert not dll.exists() and dll.resolve() == dll
    shutil.copyfile(here/'hd-snapshot.dll', dll)
    frame_table = ','.join("['"+s+"']=true" for s in names)
    marker = b"  log(out.."
    code = script.read_bytes()
    assert code.count(marker) == 1
    script.write_bytes(('local qa_png={'+frame_table+'}\n').encode('ascii') + code.replace(marker, HOOK+marker))
    return {f:digest(here/f) for f in FILES}


def check_png(path, pixels):
    with path.open('rb') as file:
        first = file.read(24)
        assert first[:16] == b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR', path
        assert struct.unpack('>II', first[16:24]) == tuple(pixels), path
        file.seek(-12, 2)
        assert file.read() == b'\0\0\0\0IEND\xaeB\x60\x82', path
    return digest(path)


def collect(qa, out, names, pixels):
    assert out.resolve() == out and out.parent == W/'screens'
    records = (out/'frames.txt').read_text('ascii').splitlines()
    assert len(records) == 2*len(names), records
    hashes = {}
    for index, name in enumerate(names):
        display, frame = records[2*index:2*index+2]
        assert re.fullmatch(r'desktop \d+ \d+', display), display
        _, width, height, method, result = frame.split()
        assert (int(width), int(height)) == tuple(pixels)
        assert method in ('renderer','surface') and result == '0', frame
        path = qa/'qa'/(name+'.png')
        assert path.resolve() == path
        sha = check_png(path, pixels)
        target = out/path.name
        assert not target.exists() and target.resolve() == target
        shutil.copyfile(path, target)
        assert check_png(target, pixels) == sha
        hashes[name] = sha
    return hashes
