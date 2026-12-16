from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from io import BytesIO
import json
import build


def repo(name, **fields):
    return dict({'name': name, 'owner': {'login': 'iokort'},
                 'visibility': 'public', 'private': False}, **fields)


class CatalogTests(TestCase):
    def test_official_wordmark_in_heading(self):
        page = build.render([repo('ejemplo')])
        heading = page.split('<h1 id="titulo">', 1)[1].split('</h1>', 1)[0]
        self.assertIn('Código de ', heading)
        self.assertIn('<img class="wordmark"', heading)
        self.assertEqual(page.count('src="https://iokort.com/media/img/iokort"'), 1)
        self.assertEqual(page.count('href="https://github.com/orgs/iokort/discussions"'), 1)
        self.assertIn('src="https://iokort.com/media/img/iokort"', heading)
        self.assertIn('alt="ioKort"', heading)

    def test_only_public_original_projects(self):
        rows = [repo('visible'), repo('.github'), repo('plantilla'), repo('iokort.github.io'),
                repo('otra-org', owner={'login': 'other'}), repo('copia', fork=True), repo('retirado', private=True, archived=True),
                repo('pasado', archived=True), repo('modelo', is_template=True),
                repo('no-disponible', disabled=True), repo('reservado', private=True),
                repo('interno', visibility='internal'), repo('mal/ruta'), {'name': 'sin-datos'}]
        page = build.render(rows)
        self.assertEqual(1, page.count('class="project"'))
        self.assertIn('href="https://github.com/iokort/visible"', page)
        self.assertNotIn('reservado', page)

    def test_escaped_metadata_and_trusted_links(self):
        page = build.render([repo('prueba', description='<script>alert(0)</script>',
                                  topics=['" onfocus="abc'], html_url='https://example.org')])
        self.assertIn('&lt;script&gt;', page)
        self.assertNotIn('<script>alert', page)
        self.assertNotIn(' onfocus="abc', page)
        self.assertNotIn('https://example.org', page)

    def test_order_and_duplicates(self):
        page = build.render([repo('nuevo'), repo('Follow-Motors'), repo('NUEVO')])
        self.assertEqual(2, page.count('class="project"'))
        self.assertLess(page.index('Follow Motors'), page.index('NUEVO'))

    def test_preserve_site_if_empty(self):
        with self.assertRaises(ValueError):
            build.render([])

    def test_public_pagination(self):
        pages = [[repo(str(i)) for i in range(100)], [repo('extra')]]
        with patch('build.urlopen', side_effect=[BytesIO(json.dumps(p).encode()) for p in pages]) as api:
            self.assertEqual(len(list(build.public_repos())), 101)
        self.assertIn('type=public', api.call_args.args[0].full_url)
        self.assertIn('page=2', api.call_args.args[0].full_url)

    def test_complete_output(self):
        with TemporaryDirectory() as path:
            folder = Path(path)
            build.build([repo('Follow-Motors')], folder)
            self.assertEqual({p.name for p in folder.iterdir()},
                             {'index.html', '404.html', 'site.css', 'search.js'})
            page = (folder / 'index.html').read_text()
            HTMLParser().feed(page)
            for value in ('__CARDS__', '__COUNT__'):
                self.assertNotIn(value, page)
            for value in ('id="query"', 'id="empty"', 'id="count"', 'Follow Motors'):
                self.assertIn(value, page)
