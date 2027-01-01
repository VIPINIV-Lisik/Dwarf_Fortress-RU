"""Offline checks for public documentation and redistribution notices in ru.zip."""
import argparse
from functools import cache
from hashlib import sha256
from pathlib import Path
import re
from urllib.parse import unquote
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
REPO = 'https://github.com/VIPINIV-Lisik/Dwarf_Fortress-RU'
# The upstream DF-RU 1.3.0 and DFHack 53.18-r1 notices are copied verbatim.
NOTICES = {
    'df-ru/LICENSE-DF-RU.txt': 'e66c269d4819aaab34b49ef5220c4ddab6756f21bb5180761a4eb8561f2b7bbd',
    'df-ru/DFHooks-LICENSE.txt': '5c54205a7d10033d27f11d536e7b276c8b342471b8727c9dc2c8654805265357',
    'hack/LICENSE.rst': '53821de84f865823a24b797b16e6314f387a7fb45519935a8f538d32c70ee591',
    'hack/docs/LICENSE.txt': 'a4b4a3e03cf7bc8becb391dbed6f2700453a99f357af68046113894c9fced4c9',
}
LINK = re.compile(r'\]\((?:<([^>\n]+)>|([^)\n]+))\)|(?:src|href)="([^"]+)"')


@cache
def names(folder):
    # A path with the wrong case works on Windows but breaks on GitHub.
    return {p.name for p in folder.iterdir()}


@cache
def anchors(page):
    headings = re.findall(r'^#{1,6}\s+(.+)$', page.read_text('utf-8-sig'), re.M)
    return {re.sub(r'[^\w -]', '', h.lower()).replace(' ', '-') for h in headings}


def local_link(page, url):
    path, _, fragment = unquote(url).partition('#')
    target = page
    if path:
        target = page.parent
        for part in path.split('/'):
            if part in ('', '.'):
                continue
            if part == '..' and target != ROOT:
                target = target.parent
            elif part in names(target):
                target /= part
            else:
                raise ValueError(f'{page.relative_to(ROOT)}: missing link {url}')
    relative = target.relative_to(ROOT).as_posix()
    if (relative + '/').startswith(('outputs/', 'work/build/', 'work/reports/', 'work/screens/')):
        raise ValueError(f'{page.relative_to(ROOT)}: local-only link {url}')
    if fragment and target.suffix == '.md' and fragment not in anchors(target):
        raise ValueError(f'{page.relative_to(ROOT)}: missing heading {url}')


def documentation():
    pages = [ROOT / name for name in ('README.md', 'LICENSE.md', 'CONTRIBUTING.md')]
    for folder in ('docs', 'generator', '.github'):
        pages.extend(sorted((ROOT / folder).rglob('*.md')))
    count = 0
    for page in pages:
        text = page.read_text('utf-8-sig')
        for link in LINK.finditer(text):
            url = next(value for value in link.groups() if value is not None)
            if url.startswith(('https://', 'http://', 'mailto:')):
                continue
            local_link(page, url)
            count += 1
    templates = ('ISSUE_TEMPLATE/01-translation.yml', 'ISSUE_TEMPLATE/02-installer.yml',
                 'ISSUE_TEMPLATE/config.yml', 'pull_request_template.md')
    for name in templates:
        local_link(ROOT / 'README.md', '.github/' + name)
        if not (ROOT / '.github' / name).read_text('utf-8-sig').strip():
            raise ValueError(f'Empty template: {name}')
    print(f'{len(pages)} Markdown files, {count} local links, {len(templates)} GitHub templates/config files')


def release_links():
    readme = (ROOT / 'README.md').read_text('utf-8-sig')
    install = (ROOT / 'docs/install.md').read_text('utf-8-sig')
    version = re.search(r'/releases/download/v(\d+\.\d+\.\d+)/DF-RU-Steam\.exe\)', readme)
    if not version:
        raise ValueError('README.md: missing versioned installer link')
    tag = 'v' + version[1]
    download = f'{REPO}/releases/download/{tag}/DF-RU-Steam.exe'
    release = (ROOT / f'docs/release-{version[1]}.md').read_text('utf-8-sig')
    for text in (readme, install):
        for url in (download, download + '.sha256', REPO + '/issues/new/choose'):
            if f']({url})' not in text:
                raise ValueError(f'Missing link to {url}')
    for text in (install, release):
        if f']({REPO}/releases/tag/{tag})' not in text:
            raise ValueError(f'Missing release tag {tag}')
    hashes = re.findall(r'\b[0-9a-f]{64}\b', release.lower())
    if len(hashes) != 1 or hashes[0] not in install.lower():
        raise ValueError('Installer SHA-256 differs between installation and release notes')
    print(f'{tag}: installer, SHA-256, issue chooser and release links agree')


def notices(package):
    authors = (ROOT / 'work/AUTHORS.txt').read_bytes()
    expected = {**NOTICES, 'df-ru/AUTHORS.txt': sha256(authors).hexdigest()}
    if sha256((ROOT / 'LICENSE-DF-RU.txt').read_bytes()).hexdigest() != expected['df-ru/LICENSE-DF-RU.txt']:
        raise ValueError('LICENSE-DF-RU.txt differs from the upstream license')
    with ZipFile(package) as archive:
        files = archive.namelist()
        if files.count('manifest.tsv') != 1:
            raise ValueError('Expected one copy of manifest.tsv')
        lines = archive.read('manifest.tsv').decode('utf-8-sig').splitlines()
        for key, digest in expected.items():
            name = 'files/' + key
            if files.count(name) != 1:
                raise ValueError(f'Expected one copy of {name}')
            data = archive.read(name)
            record = f'put\t-\t{digest}\t{len(data)}\t{key}'
            if sha256(data).hexdigest() != digest or [s for s in lines if s.endswith('\t' + key)] != [record]:
                raise ValueError(f'Unexpected file or manifest entry for {name}')
    print(f'{package.name}: verified {len(expected)} notices and their manifest entries')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package', type=Path, default=ROOT / 'launcher/resources/ru.zip')
    args = parser.parse_args()
    documentation()
    release_links()
    notices(args.package)
