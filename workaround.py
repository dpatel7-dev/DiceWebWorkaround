"""
DiceWebWorkaround: a second copy of the whole website.

The main website is djp7.pythonanywhere.com. This is the same website (the front page, the DiceOS
page, DiceWeb, the apps' pages, the installers, DiceLink's mailbox...) on a second PythonAnywhere
account, for when the main one isn't loading, or for trying something out before it goes on the
main one.

Everything is in the site/ folder: tools/sync.py copies it from the project-site repository (and,
to try out a new DiceWeb, from a DiceWeb folder too). This file only adds:

    /backup      which copy this is, and what's in it, as JSON

and tells the website it's the backup, so Helios's key page here shows the whole line to type for a key made here
(helios login https://THIS-ADDRESS): the backup has its own Helios accounts and keys, apart from the main website's.

The things this copy keeps (Dice Cloud, DiceLink, chats) are kept on this account, apart from the
main website's.

Python's own library only. PythonAnywhere runs `application` (see pythonanywhere_wsgi.py).
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, 'site')
if SITE not in sys.path:
    sys.path.insert(0, SITE)

try:
    import site_app  # noqa: E402
except ImportError:  # (before tools/sync.py has been run)
    site_app = None


def _read(*parts):
    try:
        with open(os.path.join(SITE, *parts)) as f:
            return f.read()
    except OSError:
        return ''


def about():
    try:
        diceweb = json.loads(_read('apps', 'diceweb', 'package.json') or '{}').get('version', '?')
    except ValueError:
        diceweb = '?'
    try:
        copied = json.loads(_read('COPIED.json') or '{}')
    except ValueError:
        copied = {}
    return {'copy': 'backup', 'main': 'https://djp7.pythonanywhere.com', 'diceweb': diceweb,
            'diceos': _read('apps', 'dice', 'VERSION').strip() or '?', 'copied': copied}


def application(environ, start_response):
    path = environ.get('PATH_INFO') or '/'
    if path == '/backup':
        body = json.dumps(about()).encode()
        start_response('200 OK', [('Content-Type', 'application/json'), ('Content-Length', str(len(body))), ('Cache-Control', 'no-cache')])
        return [body]
    environ['djp7.copy'] = 'backup'      # (Helios's key page: a key made here needs this website's address too)
    if site_app is None:
        body = b"The website isn't copied in yet: run  python3 tools/sync.py  (see README.md).\n"
        start_response('503 Service Unavailable', [('Content-Type', 'text/plain; charset=utf-8'), ('Content-Length', str(len(body)))])
        return [body]
    return site_app.application(environ, start_response)
