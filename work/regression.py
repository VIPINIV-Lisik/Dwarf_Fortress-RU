"""Shared runner for one ctx check or the complete recorded suite."""
from collections import deque
from pathlib import Path
import re
import subprocess
import sys
import time

WORK = Path(__file__).resolve().parent
ROOT = WORK.parent
REPORTS = WORK / 'reports'
LOCAL_PATHS = [(prefix, label) for path, label in ((ROOT, '<project>'), (Path.home(), '<home>'))
               for prefix in dict.fromkeys((str(path), path.as_posix()))]


def scenarios():
    """Preserve source line numbers and distinct argument sets for the same script."""
    for number, line in enumerate((WORK / 'tests-resume.txt').read_text('utf-8-sig').splitlines(), 1):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if not re.fullmatch(r'test_[a-z0-9_]+\.py', line.split()[0]):
            raise ValueError(f'Unexpected script at tests-resume.txt:{number}')
        yield number, line


def public_line(line):
    """Mask local roots while retaining filenames and traceback line numbers."""
    for prefix, replacement in LOCAL_PATHS:
        line = line.replace(prefix, replacement)
    return line


def run_case(job, log):
    script, *args = job.split()
    start = time.monotonic()
    tail = deque(maxlen=4)
    command = [sys.executable, '-X', 'utf8', '-B', str(WORK / script), *args]
    print(public_line(job), file=log, flush=True)
    with subprocess.Popen(command, cwd=ROOT, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          encoding='utf8', errors='replace') as proc:
        for line in proc.stdout:
            line = public_line(line)
            log.write(line)
            if line.strip():
                tail.append(line.rstrip()[:512])
    print(f'\n{script}  rc={proc.returncode}  {time.monotonic()-start:.1f}s', file=log, flush=True)
    return proc.returncode, tail


def main():
    REPORTS.mkdir(exist_ok=True)
    failures = []
    checked = 0
    with (REPORTS/'regression.log').open('w', encoding='utf8') as log:
        for number, job in scenarios():
            code, tail = run_case(job, log)
            checked += 1
            if code:
                failures.append(job.split()[0])
                print(number, job.split()[0], 'rc=', code, tail[-1][:180] if tail else '', flush=True)
        summary = f'Ran {checked} suites, nonzero exits: {failures}'
        print(summary, file=log)
        print(summary)
    return int(bool(failures))


if __name__ == '__main__':
    sys.exit(main())
