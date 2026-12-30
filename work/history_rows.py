"""Read Legends captures and stream bilingual reports in packed or loose form."""
from contextlib import contextmanager
from fnmatch import fnmatchcase
from functools import lru_cache
import gzip
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
import zipfile


PAGE = re.compile(r'lex[0-9]+p[0-9]+\.txt')


@lru_cache(maxsize=6)
def _archive(folder):
    # Finished captures are immutable. Reuse the index for paired replays with
    # tens of thousands of pages, without retaining every world in memory.
    return zipfile.Path(folder / 'pages.zip')


def close_pages():
    """Release cached ZIP handles before moving or cleaning a capture on Windows."""
    _archive.cache_clear()


def page_file(path):
    """Resolve a nominal page path for reading. Other files stay on disk."""
    if not isinstance(path, Path) or not PAGE.fullmatch(path.name):
        return path
    try:
        page = _archive(path.parent) / path.name
    except FileNotFoundError:
        return path
    return page if page.is_file() else path


def glob_pages(folder, pattern='lex*p*.txt'):
    """Yield sortable paths, including any loose pages outside the archive."""
    try:
        pages = _archive(folder)
    except FileNotFoundError:
        pages = None
    if pages is not None:
        for name in pages.root.namelist():
            if PAGE.fullmatch(name) and fnmatchcase(name, pattern):
                yield folder / name
    for path in folder.glob(pattern):
        if PAGE.fullmatch(path.name) and (pages is None or not (pages / path.name).is_file()):
            yield path


def write_pages(folder, paths):
    """Publish a new capture only after comparing every ZIP entry with its source."""
    dest = folder / 'pages.zip'
    if dest.exists():
        raise FileExistsError(dest)
    with NamedTemporaryFile(dir=folder, prefix='pages-', suffix='.tmp', delete=False) as tmp:
        pending = Path(tmp.name)
    try:
        with zipfile.ZipFile(pending, 'w', zipfile.ZIP_DEFLATED, compresslevel=5) as archive:
            for path in paths:
                if path.parent != folder or not PAGE.fullmatch(path.name) or path.is_symlink():
                    raise ValueError(path)
                archive.write(path, path.name)
        with zipfile.ZipFile(pending) as archive:
            for path in paths:
                if archive.read(path.name) != path.read_bytes():
                    raise ValueError(f'Page changed while packing {path}')
        pending.rename(dest)
    finally:
        pending.unlink(missing_ok=True)


def open_rows(folder, *, binary=False):
    packed = folder / 'all.tsv.gz'
    if packed.is_file():
        return gzip.open(packed, 'rb') if binary else gzip.open(packed, 'rt', encoding='utf8')
    plain = folder / 'all.tsv'
    return plain.open('rb') if binary else plain.open(encoding='utf8')


@contextmanager
def write_rows(folder):
    """Keep the last complete report readable if a check fails halfway."""
    with NamedTemporaryFile(dir=folder, prefix='all-', suffix='.tmp', delete=False) as tmp:
        pending = Path(tmp.name)
    try:
        with gzip.open(pending, 'wt', encoding='utf8', newline='', compresslevel=3) as stream:
            yield stream
        pending.replace(folder / 'all.tsv.gz')
    finally:
        pending.unlink(missing_ok=True)
