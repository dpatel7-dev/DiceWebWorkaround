#!/usr/bin/env python3
"""
Copy DiceWeb into diceweb/ from the DiceWeb repository, cloned next to this one:

    parent/
      DiceWebWorkaround/    <- this repo
      DiceWeb/              (or diceweb)

    python3 tools/sync.py                 # copy what changed (and take away what DiceWeb took away)
    python3 tools/sync.py --check         # just say whether diceweb/ is out of date
    python3 tools/sync.py --from PATH     # a DiceWeb somewhere else (to try out a new one)

The website itself never runs this: you run it on your own computer, then push, then
"git pull" and Reload on PythonAnywhere (README.md has the steps).
"""

import filecmp
import os
import shutil
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(HERE, 'diceweb')
WHAT = ['index.html', 'css/', 'js/', 'suite/', 'package.json', 'CHANGELOG.md', 'LICENSE']


def find_source(argv):
    if '--from' in argv:
        i = argv.index('--from')
        return os.path.abspath(argv[i + 1]) if i + 1 < len(argv) else None
    parent = os.path.dirname(HERE)
    for name in ('DiceWeb', 'diceweb'):
        p = os.path.join(parent, name)
        if os.path.isfile(os.path.join(p, 'index.html')):
            return p
    return None


def files(root):
    """Every file to copy, as paths inside DiceWeb (no tests, no hidden files)."""
    out = []
    for item in WHAT:
        full = os.path.join(root, item)
        if item.endswith('/'):
            for base, dirs, names in os.walk(full):
                dirs[:] = sorted(d for d in dirs if not d.startswith('.') and d not in ('test', 'tests', 'node_modules', '__pycache__'))
                out += [os.path.relpath(os.path.join(base, n), root) for n in sorted(names) if not n.startswith('.')]
        elif os.path.isfile(full):
            out.append(item)
    return out


def plan(src):
    want = set(files(src))
    have = set(files(DEST)) if os.path.isdir(DEST) else set()
    copy = sorted(f for f in want if f not in have or not filecmp.cmp(os.path.join(src, f), os.path.join(DEST, f), shallow=False))
    gone = sorted(have - want)
    return copy, gone


def main(argv):
    src = find_source(argv)
    if not src or not os.path.isfile(os.path.join(src, 'index.html')):
        print('Couldn\'t find DiceWeb. Clone it next to this folder (git clone https://github.com/dpatel7-dev/DiceWeb),')
        print('or say where it is:  python3 tools/sync.py --from /path/to/DiceWeb')
        return 2
    copy, gone = plan(src)
    if '--check' in argv:
        if copy or gone:
            print('diceweb/ is out of date: %d to copy, %d to take away.' % (len(copy), len(gone)))
            return 1
        print('diceweb/ is up to date.')
        return 0
    for f in copy:
        os.makedirs(os.path.dirname(os.path.join(DEST, f)), exist_ok=True)
        shutil.copy2(os.path.join(src, f), os.path.join(DEST, f))
    for f in gone:
        os.remove(os.path.join(DEST, f))
    for base, dirs, names in sorted(os.walk(DEST), reverse=True):  # (empty folders left behind)
        if base != DEST and not dirs and not names:
            os.rmdir(base)
    print('Copied %d file%s, took away %d, from %s.' % (len(copy), '' if len(copy) == 1 else 's', len(gone), src))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
