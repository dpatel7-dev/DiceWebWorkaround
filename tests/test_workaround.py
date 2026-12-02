import io
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import workaround  # noqa: E402


def call(path, method='GET', headers=None):
    got = {}

    def start(status, hdrs):
        got['status'], got['headers'] = status, dict(hdrs)
    env = {'PATH_INFO': path.split('?')[0], 'QUERY_STRING': path.split('?', 1)[1] if '?' in path else '', 'REQUEST_METHOD': method,
           'wsgi.input': io.BytesIO(b'')}
    env.update(headers or {})
    body = b''.join(workaround.application(env, start))
    return int(got['status'].split()[0]), got['headers'], body


class WorkaroundTest(unittest.TestCase):
    def setUp(self):
        self.web = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.web, 'js'))
        with open(os.path.join(self.web, 'index.html'), 'w') as f:
            f.write('<!doctype html><title>DiceWeb</title><script src="js/core.js"></script>')
        with open(os.path.join(self.web, 'js', 'core.js'), 'w') as f:
            f.write('window.Dice = {};')
        with open(os.path.join(self.web, 'package.json'), 'w') as f:
            f.write('{"version": "9.9.9"}')
        with open(os.path.join(self.web, '.secret'), 'w') as f:
            f.write('no')
        self.old = workaround.WEB
        workaround.WEB = self.web

    def tearDown(self):
        workaround.WEB = self.old

    def test_diceweb_is_at_the_top(self):
        code, h, body = call('/')
        self.assertEqual(code, 200)
        self.assertIn(b'<title>DiceWeb</title>', body)
        self.assertEqual(h['Content-Type'], 'text/html; charset=utf-8')
        code, h, body = call('/js/core.js')
        self.assertEqual((code, h['Content-Type'], body), (200, 'text/javascript; charset=utf-8', b'window.Dice = {};'))

    def test_the_browser_keeps_what_it_has(self):
        _, h, _ = call('/js/core.js')
        code, _, body = call('/js/core.js', headers={'HTTP_IF_NONE_MATCH': h['ETag']})
        self.assertEqual((code, body), (304, b''))

    def test_nothing_else_is_reachable(self):
        for bad in ('/../workaround.py', '/js/../../workaround.py', '/.secret', '/nope.js', '/package.py'):
            self.assertEqual(call(bad)[0], 404, bad)
        self.assertEqual(call('/', 'POST')[0], 405)

    def test_old_addresses_and_checks(self):
        code, h, _ = call('/diceweb/?serene=1')
        self.assertEqual((code, h['Location']), (301, '/?serene=1'))
        self.assertEqual(call('/diceweb')[2], b'')
        self.assertEqual(call('/healthz')[2], b'ok\n')
        self.assertIn(b'"9.9.9"', call('/version')[2])

    def test_says_what_to_do_before_diceweb_is_copied(self):
        workaround.WEB = tempfile.mkdtemp()
        code, _, body = call('/')
        self.assertEqual(code, 503)
        self.assertIn(b'tools/sync.py', body)


class SyncTest(unittest.TestCase):
    def test_copies_diceweb_and_takes_away_what_it_took_away(self):
        root = tempfile.mkdtemp()
        src, repo = os.path.join(root, 'DiceWeb'), os.path.join(root, 'DiceWebWorkaround')
        for d in ('js', 'css', 'test', 'tools'):
            os.makedirs(os.path.join(src, d))
        for name, text in (('index.html', 'hi'), ('js/a.js', 'a'), ('css/b.css', 'b'), ('test/t.test.js', 'no'), ('tools/x.js', 'no'), ('package.json', '{}')):
            with open(os.path.join(src, name), 'w') as f:
                f.write(text)
        os.makedirs(os.path.join(repo, 'tools'))
        tool = os.path.join(os.path.dirname(HERE), 'tools', 'sync.py')
        run = lambda *a: subprocess.run([sys.executable, tool, '--from', src] + list(a), capture_output=True, text=True, cwd=root)
        # (the tool works on the folder it's in: run a copy of it inside the pretend repo)
        with open(tool) as f, open(os.path.join(repo, 'tools', 'sync.py'), 'w') as g:
            g.write(f.read())
        tool = os.path.join(repo, 'tools', 'sync.py')
        self.assertEqual(run('--check').returncode, 1)
        self.assertEqual(run().returncode, 0)
        web = os.path.join(repo, 'diceweb')
        self.assertTrue(os.path.isfile(os.path.join(web, 'js', 'a.js')))
        self.assertFalse(os.path.exists(os.path.join(web, 'test')))
        self.assertFalse(os.path.exists(os.path.join(web, 'tools')))
        self.assertEqual(run('--check').returncode, 0)
        os.remove(os.path.join(src, 'css', 'b.css'))
        run()
        self.assertFalse(os.path.exists(os.path.join(web, 'css')))


if __name__ == '__main__':
    unittest.main()
