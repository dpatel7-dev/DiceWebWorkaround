"""
DiceWebWorkaround: a second home for DiceWeb.

The main website (djp7.pythonanywhere.com/diceweb) is where DiceWeb normally lives. This is the
same DiceWeb on a website of its own (a second PythonAnywhere account), for when the main one isn't
loading, or for trying out a new DiceWeb before it goes on the main website.

DiceWeb itself runs in the browser, so everything on the screen works here: the desktop, DiceTV,
the apps, the games, SereneTab, Terminal. The few things that need a website behind them (Dice
Cloud, DiceLink, Dice Drop, gossip's relay) still use the main website, where your things are.

    /            DiceWeb (from the diceweb/ folder: tools/sync.py copies it from the DiceWeb repo)
    /healthz     "ok", for checking it's up
    /version     which DiceWeb this is, as JSON
    /diceweb/    goes to / (in case of an old bookmark)

Python's own library only. PythonAnywhere runs `application` (see pythonanywhere_wsgi.py).
"""

import hashlib
import json
import os
import re
import time

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(HERE, 'diceweb')
TYPES = {'.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
         '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.ico': 'image/x-icon',
         '.woff2': 'font/woff2', '.txt': 'text/plain; charset=utf-8', '.md': 'text/plain; charset=utf-8'}
SAFE = [('X-Content-Type-Options', 'nosniff'), ('Referrer-Policy', 'strict-origin-when-cross-origin')]
_cache = {}


def version():
    try:
        with open(os.path.join(WEB, 'package.json')) as f:
            return str(json.load(f).get('version') or '?')
    except (OSError, ValueError):
        return '?'


def _send(start_response, status, body, ctype='text/plain; charset=utf-8', more=()):
    data = body.encode('utf-8') if isinstance(body, str) else body
    start_response(status, [('Content-Type', ctype), ('Content-Length', str(len(data))), ('Cache-Control', 'no-cache')] + list(more) + SAFE)
    return [data]


def _file(path):
    """The file's bytes and its ETag, read once until it changes."""
    st = os.stat(path)
    stamp = (st.st_mtime_ns, st.st_size)
    hit = _cache.get(path)
    if not hit or hit[0] != stamp:
        with open(path, 'rb') as f:
            data = f.read()
        hit = _cache[path] = (stamp, data, '"%s"' % hashlib.sha1(data).hexdigest()[:20])
    return hit[1], hit[2]


def static(environ, start_response, rel):
    rel = rel.lstrip('/') or 'index.html'
    if rel.endswith('/'):
        rel += 'index.html'
    real = os.path.realpath(os.path.join(WEB, rel))
    ext = os.path.splitext(real)[1].lower()
    # nothing outside diceweb/, no hidden files, only the kinds of file DiceWeb is made of
    if (not real.startswith(os.path.realpath(WEB) + os.sep) or ext not in TYPES or not os.path.isfile(real)
            or any(part.startswith('.') for part in rel.split('/'))):
        return _send(start_response, '404 Not Found', 'Not here.\n')
    data, etag = _file(real)
    if environ.get('HTTP_IF_NONE_MATCH') == etag:  # (the browser has it already)
        start_response('304 Not Modified', [('ETag', etag), ('Cache-Control', 'no-cache')] + SAFE)
        return [b'']
    start_response('200 OK', [('Content-Type', TYPES[ext]), ('Content-Length', str(len(data))), ('ETag', etag), ('Cache-Control', 'no-cache')] + SAFE)
    return [data] if environ.get('REQUEST_METHOD') != 'HEAD' else [b'']


def application(environ, start_response):
    path = environ.get('PATH_INFO') or '/'
    method = environ.get('REQUEST_METHOD', 'GET')
    if method not in ('GET', 'HEAD'):
        return _send(start_response, '405 Method Not Allowed', 'This website only shows DiceWeb.\n', more=[('Allow', 'GET, HEAD')])
    if path == '/healthz':
        return _send(start_response, '200 OK', 'ok\n')
    if path == '/version':
        return _send(start_response, '200 OK', json.dumps({'diceweb': version(), 'at': int(time.time())}), 'application/json')
    if re.fullmatch(r'/diceweb(/.*)?', path):
        rest = path[len('/diceweb'):] or '/'
        q = environ.get('QUERY_STRING')
        return _send(start_response, '301 Moved Permanently', '', more=[('Location', rest + ('?' + q if q else ''))])
    if not os.path.isfile(os.path.join(WEB, 'index.html')):
        return _send(start_response, '503 Service Unavailable', 'DiceWeb isn\'t here yet: run  python3 tools/sync.py  (see README.md).\n')
    return static(environ, start_response, path)
