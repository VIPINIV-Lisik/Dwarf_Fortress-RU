"""Time the Lua translator alone on two local archives, excluding file parsing."""
from statistics import median
from time import perf_counter_ns, process_time_ns

from common import W
from history_rows import glob_pages, page_file
from leg_corpus import Page
from test_grammar import lua_init
from test_legoffline import page_renderer


def benchmark():
    for folder, size in [('dfSourcesA', 36643), ('dfSourcesB', 66503)]:
        lua, _, _, handlers = lua_init()
        render, translate = page_renderer(lua), handlers[b'translate']
        samples = []

        def timed(*args):
            start = perf_counter_ns()
            cpu = process_time_ns()
            translate(*args)
            samples.append((process_time_ns() - cpu, perf_counter_ns() - start))

        pages = []
        for path in sorted(glob_pages(W/'screens'/folder), key=lambda p: p.name):
            source = page_file(path).read_bytes().replace(b'\r', b'')
            count = len(Page(path).paras)
            result = render(source, timed)
            # The capture ends in LF, while page_renderer joins rows without it.
            assert source.count(b'\t') == result.count(b'\t'), path
            pages.append((count, path.name))
            lua.gccollect()
        assert len(samples) == len(pages) and sum(n for n, _ in pages) == size
        cpu, wall = zip(*samples)
        i = max(range(len(pages)), key=lambda index: pages[index][0])
        print(f'{folder} {size} paragraphs, {len(pages)} pages, CPU {sum(cpu)/1e9:.3f} s, '
              f'wall {sum(wall)/1e9:.3f} s, median page {median(wall)/1e6:.2f} ms, '
              f'largest page {pages[i][1]} {pages[i][0]} paragraphs {wall[i]/1e6:.1f} ms', flush=True)


if __name__ == '__main__':
    benchmark()
