import importlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
os.environ.setdefault('SITE_CHECK', 'off')
os.environ.setdefault('SITE_DATA', tempfile.mkdtemp())
os.environ.setdefault('HELIOS_HOME', tempfile.mkdtemp())       # (Helios's settings: never this computer's own)
import workaround  # noqa: E402


def call(path, method='GET'):
    got = {}

    def start(status, hdrs, exc=None):
        got['status'], got['headers'] = status, dict(hdrs)
    env = {'PATH_INFO': path, 'QUERY_STRING': '', 'REQUEST_METHOD': method, 'HTTP_HOST': 'backup.pythonanywhere.com',
           'wsgi.url_scheme': 'https', 'wsgi.input': io.BytesIO(b''), 'HTTP_ACCEPT': 'text/html', 'SERVER_NAME': 'x', 'SERVER_PORT': '443'}
    body = b''.join(workaround.application(env, start))
    return int(got['status'].split()[0]), got['headers'], body


@unittest.skipIf(workaround.site_app is None, 'site/ is not copied in yet (python3 tools/sync.py)')
class WholeSiteTest(unittest.TestCase):
    def test_the_whole_website_is_here(self):
        for path, says in (('/', b'Made by Dhruv'), ('/', b'id="d3"'), ('/door', b'DiceOS'), ('/hyperion', b'Five models, for real life'), ('/hyperion/try', b'/hyperion/models/api/'), ('/hyperion/models', b'id="lines-data"'), ('/dice', b'/dice/3d/stage.js'), ('/dice/3d/cube.js', b'DiceCube'), ('/dice/3d/rigs.js', b'RTX 5080'),
                           ('/apps', b'pca'), ('/dicelink', b'dicelink'), ('/diceweb/', b'DiceWeb'), ('/hyperion/forge', b'Hyperion <b>Forge</b>')):
            code, _, body = call(path)
            self.assertEqual(code, 200, path)
            self.assertIn(says, body, path)

    def test_the_tab_pictures_are_here(self):
        for path, kind in (('/favicon.ico', 'image/x-icon'), ('/icons/djp7.svg', 'image/svg+xml'), ('/icons/hyperion-180.png', 'image/png'),
                           ('/icons/djp7.webmanifest', 'application/manifest+json'), ('/diceweb/icons/dice-180.png', 'image/png')):
            code, headers, _ = call(path)
            self.assertEqual(code, 200, path)
            self.assertIn(kind, dict(headers).get('Content-Type', ''), path)
        self.assertIn(b'/icons/hyperion.svg', call('/hyperion/forge')[2])

    def test_installers_point_at_this_copy(self):
        code, _, body = call('/pca/install.sh')
        self.assertEqual(code, 200)
        self.assertIn(b'backup.pythonanywhere.com', body)

    def test_helios_is_here_and_its_keys_say_this_websites_address(self):
        code, headers, _ = call('/helios/key')
        self.assertEqual(code, 302)
        self.assertEqual(headers['Location'], '/helios/app#key')
        code, _, body = call('/helios/app/')
        self.assertEqual(code, 200)
        self.assertIn(b'data-host="web"', body)
        code, _, body = call('/helios/app/app.js')
        self.assertEqual(code, 200)
        self.assertIn(b'Made on the backup website?', body)
        import site_helios
        env = {'HTTP_HOST': 'backup.pythonanywhere.com', 'wsgi.url_scheme': 'https', 'djp7.copy': 'backup'}
        self.assertEqual(site_helios.login_line(env), 'helios login https://backup.pythonanywhere.com')
        seen = {}

        def peek(environ, start_response):     # what the website itself is handed
            seen.update(environ)
            start_response('200 OK', [('Content-Length', '0')])
            return [b'']
        real, workaround.site_app = workaround.site_app, type('S', (), {'application': staticmethod(peek)})
        try:
            call('/helios/app/')
        finally:
            workaround.site_app = real
        self.assertEqual(seen.get('djp7.copy'), 'backup')
        # Sign in with GitHub here comes back here (the backup's own GitHub app), and says so until it's set up
        code, headers, _ = call('/helios/github')
        self.assertEqual((code, headers['Location']), (302, '/helios/app/?signin=unset'))
        old_cfg = site_helios.config()
        try:
            site_helios._write('helios.json', dict(old_cfg, github={'id': 'Ov23liBackup', 'secret': 's' * 40}))
            code, headers, _ = call('/helios/github')
            self.assertIn('redirect_uri=https%3A%2F%2Fbackup.pythonanywhere.com%2Fhelios%2Fgithub%2Fback', headers['Location'])
        finally:
            site_helios._write('helios.json', old_cfg)
        code, headers, _ = call('/hyperion/models/kepler')
        self.assertEqual((code, headers['Location']), (301, '/hyperion/models#kepler'))

    def test_says_which_copy_it_is(self):
        info = json.loads(call('/backup')[2])
        self.assertEqual(info['copy'], 'backup')
        self.assertNotEqual(info['diceweb'], '?')


class SyncTest(unittest.TestCase):
    def test_copies_the_site_and_can_try_another_diceweb(self):
        root = tempfile.mkdtemp()
        site, web, repo = os.path.join(root, 'project-site'), os.path.join(root, 'DiceWeb'), os.path.join(root, 'DiceWebWorkaround')
        for d in ('pages', 'apps/diceweb/js', 'apps/pca', 'tests', 'tools'):
            os.makedirs(os.path.join(site, d))
        for d in ('js', 'test'):
            os.makedirs(os.path.join(web, d))
        for name, text in (('site_app.py', 'x'), ('pages/door.html', 'door'), ('apps/diceweb/index.html', 'old'), ('apps/diceweb/js/a.js', 'old'),
                           ('apps/pca/install.sh', 'sh'), ('tests/t.py', 'no'), ('tools/sync.py', 'no')):
            with open(os.path.join(site, name), 'w') as f:
                f.write(text)
        for name, text in (('index.html', 'new'), ('js/b.js', 'new'), ('test/x.test.js', 'no')):
            with open(os.path.join(web, name), 'w') as f:
                f.write(text)
        os.makedirs(os.path.join(repo, 'tools'))
        with open(os.path.join(REPO, 'tools', 'sync.py')) as f, open(os.path.join(repo, 'tools', 'sync.py'), 'w') as g:
            g.write(f.read())
        tool = os.path.join(repo, 'tools', 'sync.py')
        run = lambda *a: subprocess.run([sys.executable, tool] + list(a), capture_output=True, text=True, cwd=root)
        out = os.path.join(repo, 'site')
        self.assertEqual(run('--check').returncode, 1)
        self.assertEqual(run().returncode, 0)
        self.assertTrue(os.path.isfile(os.path.join(out, 'pages', 'door.html')))
        self.assertFalse(os.path.exists(os.path.join(out, 'tests')))
        self.assertFalse(os.path.exists(os.path.join(out, 'tools')))
        self.assertEqual(open(os.path.join(out, 'apps', 'diceweb', 'index.html')).read(), 'old')
        self.assertEqual(run('--check').returncode, 0)
        # trying out a new DiceWeb: it takes the place of the site's own
        self.assertEqual(run('--diceweb', web).returncode, 0)
        self.assertEqual(open(os.path.join(out, 'apps', 'diceweb', 'index.html')).read(), 'new')
        self.assertTrue(os.path.isfile(os.path.join(out, 'apps', 'diceweb', 'js', 'b.js')))
        self.assertFalse(os.path.exists(os.path.join(out, 'apps', 'diceweb', 'js', 'a.js')))
        self.assertFalse(os.path.exists(os.path.join(out, 'apps', 'diceweb', 'test')))
        self.assertEqual(json.load(open(os.path.join(out, 'COPIED.json')))['diceweb'], 'DiceWeb')


if __name__ == '__main__':
    unittest.main()
