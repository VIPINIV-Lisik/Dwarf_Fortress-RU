"""Regression checks for report compatibility and temporary capture retention."""
from pathlib import Path
from tempfile import TemporaryDirectory
import zipfile

from common import digest, read
from history_rows import close_pages, glob_pages, open_rows, page_file, write_pages, write_rows
from leg_corpus import files
import screens


def reports(folder):
    plain = folder / 'all.tsv'
    plain.write_bytes(b'old\n')
    with open_rows(folder) as stream:
        assert stream.read() == 'old\n'
    with open_rows(folder, binary=True) as stream:
        assert stream.read() == b'old\n'

    text = 'lex1p1\t1\tМир\tWorld\t1\n'
    with write_rows(folder) as stream:
        stream.write(text)
    try:
        with write_rows(folder) as stream:
            stream.write('incomplete')
            raise RuntimeError('interrupted check')
    except RuntimeError as error:
        assert str(error) == 'interrupted check'
    with open_rows(folder) as stream:
        assert stream.read() == text
    with open_rows(folder, binary=True) as stream:
        assert stream.read() == text.encode('utf8')
    assert not list(folder.glob('all-*.tmp'))


def archived_pages(root):
    folder = root / 'pages'
    folder.mkdir()
    page = folder / 'lex1p10.txt'
    page.write_bytes(b'First title\n')
    original = digest(page)
    assert list(glob_pages(folder, 'lex[12579]p*.txt')) == [page]
    expected = [(key, item.title) for key, item in files('test', folder)]
    with zipfile.ZipFile(folder / 'pages.zip', 'x', zipfile.ZIP_DEFLATED) as archive:
        archive.write(page, page.name)
        archive.writestr('status.txt', b'ignored')
        archive.writestr('other/lex1p2.txt', b'ignored')
        archive.writestr('lextra.txt', b'ignored')
    page.unlink()
    try:
        assert expected == [('lex1p10', 'First title')]
        assert [(key, item.title) for key, item in files('test', folder)] == expected
        assert page_file(page).is_file() and digest(page) == original
        assert read(page) == 'First title\n'
        assert not page_file(folder / 'lex1p404.txt').is_file()
        assert not page_file(folder / 'status.txt').exists()
        with page_file(page).open('rb') as stream:
            assert stream.readline() == b'First title\n'
        second = folder / 'lex3p1.txt'
        second.write_bytes(b'Second title\n')
        assert list(glob_pages(folder, 'lex[12579]p*.txt')) == [page]
        assert sorted(glob_pages(folder, 'lex[1-9]p*.txt')) == [page, second]
        assert read(second) == 'Second title\n'
        page.write_bytes(b'First title\n')
        assert sorted(glob_pages(folder)) == [page, second]
    finally:
        close_pages()


def capture(root, name, complete, keep_page):
    bench = root / name
    source = bench / 'qa'
    source.mkdir(parents=True)
    out = root / 'screens' / name
    out.mkdir(parents=True)
    for frame in ('lex1p28.txt', 'plan.txt', 'status.txt'):
        (source / frame).write_bytes(frame.encode('ascii'))
    screens.collect_frames(bench, out, 0, complete)
    assert (source / 'lex1p28.txt').exists() == keep_page
    assert (out / 'lex1p28.txt').is_file() == keep_page
    assert (out / 'pages.zip').is_file() == (not keep_page)
    try:
        for frame in ('lex1p28.txt', 'plan.txt', 'status.txt'):
            assert page_file(out / frame).read_bytes() == frame.encode('ascii')
    finally:
        close_pages()
    assert (source / 'status.txt').exists() and (source / 'plan.txt').exists()


def failed_capture(folder):
    first = folder / 'lex1p1.txt'
    first.write_bytes(b'First title\n')
    try:
        write_pages(folder, [first, folder / 'lex1p2.txt'])
        raise AssertionError('missing page went unnoticed')
    except FileNotFoundError:
        pass
    assert first.read_bytes() == b'First title\n'
    assert not (folder / 'pages.zip').exists() and not list(folder.glob('pages-*.tmp'))


if __name__ == '__main__':
    with TemporaryDirectory() as temp:
        root = Path(temp)
        reports(root)
        archived_pages(root)
        failed_capture(root)
        screens.W = root
        capture(root, 'leanqa_world_example', True, False)
        capture(root, 'leanqa_menu_example', False, True)
        capture(root, 'leanqa91', True, True)
    print('Report streaming, interrupted writes and frame retention passed.')
