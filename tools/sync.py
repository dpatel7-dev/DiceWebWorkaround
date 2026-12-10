#!/usr/bin/env python3
"""
Copy the whole website into site/, from the project-site repository cloned next to this one:

    parent/
      DiceWebWorkaround/    <- this repo
      project-site/
      DiceWeb/              (only for --diceweb)

    python3 tools/sync.py                    # copy what changed (and take away what was taken away)
    python3 tools/sync.py --check            # just say whether site/ is out of date
    python3 tools/sync.py --from PATH        # a project-site somewhere else
    python3 tools/sync.py --diceweb PATH     # and try out the DiceWeb in PATH (instead of the site's own)

You run this on your own computer, then push, then "git pull" and Reload on PythonAnywhere
(README.md has the steps).
"""

import filecmp
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(HERE, 'site')
WHAT = ['site_app.py', 'site_check.py', 'site_hyperion.py', 'site_forge.py', 'site_models.py', 'site_link.py', 'site_shell.py', 'site_aegis.py',
        'site_helios.py', 'pages/', 'apps/']
DICEWEB = ['index.html', 'css/', 'js/', 'suite/', 'package.json', 'CHANGELOG.md', 'LICENSE']
SKIP = ('test', 'tests', 'node_modules', '__pycache__')


def arg(argv, name):
    if name in argv:
        i = argv.index(name)
        return os.path.abspath(argv[i + 1]) if i + 1 < len(argv) else ''
    return None


def find_site(argv):
    given = arg(argv, '--from')
    if given is not None:
        return given
    parent = os.path.dirname(HERE)
    for name in ('project-site', 'Project-Site', 'site'):
        p = os.path.join(parent, name)
        if os.path.isfile(os.path.join(p, 'site_app.py')):
            return p
    return None


def files(root, what):
    out = []
    for item in what:
        full = os.path.join(root, item)
        if item.endswith('/'):
            for base, dirs, names in os.walk(full):
                dirs[:] = sorted(d for d in dirs if not d.startswith('.') and d not in SKIP)
                out += [os.path.relpath(os.path.join(base, n), root) for n in sorted(names) if not n.startswith('.') and not n.endswith('.pyc')]
        elif os.path.isfile(full):
            out.append(item)
    return out


def wanted(site, diceweb):
    """{path in site/: where it comes from}"""
    want = {f: os.path.join(site, f) for f in files(site, WHAT)}
    if diceweb:
        want = {f: src for f, src in want.items() if not f.startswith('apps/diceweb/')}
        for f in files(diceweb, DICEWEB):
            want['apps/diceweb/' + f] = os.path.join(diceweb, f)
    return want


def main(argv):
    site = find_site(argv)
    if not site or not os.path.isfile(os.path.join(site, 'site_app.py')):
        print('Couldn\'t find the website. Clone it next to this folder (git clone https://github.com/dpatel7-dev/project-site),')
        print('or say where it is:  python3 tools/sync.py --from /path/to/project-site')
        return 2
    diceweb = arg(argv, '--diceweb')
    if diceweb is not None and not os.path.isfile(os.path.join(diceweb, 'index.html')):
        print('There\'s no DiceWeb in %s.' % (diceweb or 'that folder'))
        return 2
    want = wanted(site, diceweb)
    have = set(files(DEST, WHAT)) if os.path.isdir(DEST) else set()
    copy = sorted(f for f, src in want.items() if f not in have or not filecmp.cmp(src, os.path.join(DEST, f), shallow=False))
    gone = sorted(have - set(want))
    if '--check' in argv:
        if copy or gone:
            print('site/ is out of date: %d to copy, %d to take away.' % (len(copy), len(gone)))
            return 1
        print('site/ is up to date.')
        return 0
    for f in copy:
        os.makedirs(os.path.dirname(os.path.join(DEST, f)) or DEST, exist_ok=True)
        shutil.copy2(want[f], os.path.join(DEST, f))
    for f in gone:
        os.remove(os.path.join(DEST, f))
    for base, dirs, names in sorted(os.walk(DEST), reverse=True):  # (empty folders left behind)
        if base != DEST and not dirs and not names:
            os.rmdir(base)
    with open(os.path.join(DEST, 'COPIED.json'), 'w') as f:
        json.dump({'from': os.path.basename(site), 'diceweb': os.path.basename(diceweb) if diceweb else 'the website\'s own',
                   'at': time.strftime('%Y-%m-%d %H:%M')}, f)
    print('Copied %d file%s, took away %d, from %s%s.' % (len(copy), '' if len(copy) == 1 else 's', len(gone), site,
                                                         (' (DiceWeb from %s)' % diceweb) if diceweb else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
