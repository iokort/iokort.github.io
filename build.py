"""Genera una página estática con los proyectos públicos de ioKort."""

from html import escape
from pathlib import Path
from urllib.request import Request, urlopen
import json
import os
import re
import shutil

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'src'
EXCLUDE = {'.github', 'iokort.github.io', 'plantilla'}
FEATURED = {
    'follow-motors': (
        'Follow Motors', 'workshop',
        'De la cita a la entrega de una moto. Consulta cómo se organizan las órdenes de servicio de un taller.',
        ('ASP.NET Core', 'Angular', 'Ionic', 'MySQL')),
    'fundamentos-de-programacion': (
        'Fundamentos de Programación', 'logic',
        'Practica lógica, condicionales y ciclos con 50 ejercicios de C# y validación automática.',
        ('C#', '.NET 10', 'GitHub Actions')),
    'gestiaula': (
        'Gestiaula', 'school',
        'Sigue el registro de un alumno desde el formulario web hasta su consulta y edición en la base de datos.',
        ('Node.js', 'Express', 'EJS', 'MySQL')),
}
ICONS = {
    'workshop': 'M21 6.5a6 6 0 0 1-7.8 7.8l-6.3 6.3a2.5 2.5 0 0 1-3.5-3.5l6.3-6.3A6 6 0 0 1 17.5 3L14 6.5 17.5 10 21 6.5Z',
    'logic': 'm7 7-5 5 5 5m10-10 5 5-5 5M14 4l-4 16',
    'school': 'm2 9 10-5 10 5-10 5L2 9Zm4 2v6q6 5 12 0v-6m4-2v7',
    'project': 'M3 5a2 2 0 0 1 2-2h5l3 3h6a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5Zm1 5h16',
}


def public_repos():
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'ioKort-Pages'}
    if token := os.getenv('GH_TOKEN'):
        headers['Authorization'] = f'Bearer {token}'
    page = 1
    while True:
        url = f'https://api.github.com/orgs/iokort/repos?type=public&per_page=100&page={page}'
        with urlopen(Request(url, headers=headers), timeout=25) as response:
            rows = json.load(response)
        if not isinstance(rows, list):
            raise ValueError('Respuesta inválida de GitHub')
        yield from rows
        if len(rows) < 100:
            break
        page += 1


def eligible(repo):
    name = repo.get('name', '')
    return (repo.get('private') is False and repo.get('visibility') == 'public'
            and repo.get('owner', {}).get('login', '').lower() == 'iokort'
            and not any(repo.get(k) for k in ('fork', 'archived', 'disabled', 'is_template'))
            and name.lower() not in EXCLUDE and name not in ('.', '..')
            and bool(re.fullmatch(r'[a-zA-Z0-9._-]+', name)))


def card(repo):
    name = repo['name']
    tags = [tag for tag in (repo.get('topics') or []) if tag != 'iokort']
    language = repo.get('language') or ''
    label = name.replace('-', ' ').replace('_', ' ')
    summary = repo.get('description') or 'Explora los archivos y el historial del proyecto en GitHub.'
    stack = list(dict.fromkeys(filter(None, [language, *tags])))[:4]
    title, kind, summary, stack = FEATURED.get(name.lower(), (label, 'project', summary, stack))
    terms = escape(' '.join([name, language, *tags]))
    tech = ''.join(f'<span>{escape(tag)}</span>' for tag in stack)
    return f"""
      <a class="project" href="https://github.com/iokort/{name}" data-kind="{kind}" data-terms="{terms}">
        <span class="topline" aria-hidden="true">
          <svg viewBox="0 0 24 24"><path d="{ICONS[kind]}"/></svg>
          <svg width="21" height="21" viewBox="0 0 24 24"><path d="M6 18 18 6M6 6h12v12"/></svg>
        </span>
        <h3>{escape(title)}</h3>
        <p>{escape(summary)}</p>
        <span class="stack">{tech}</span>
      </a>"""


def render(rows):
    projects = {row['name'].lower(): row for row in rows if eligible(row)}
    if not projects:
        raise ValueError('Sin proyectos publicados. Se conserva el despliegue anterior.')
    order = {name: index for index, name in enumerate(FEATURED)}
    names = sorted(projects, key=lambda name: (order.get(name, len(order)), name))
    cards = ''.join(card(projects[name]) for name in names)
    template = (SOURCE / 'index.html').read_text(encoding='utf-8')
    return template.replace('__COUNT__', str(len(names))).replace('__CARDS__', cards)


def build(rows, output):
    page = render(rows)
    output.mkdir(parents=True, exist_ok=True)
    (output / 'index.html').write_text(page, encoding='utf-8')
    for file in ('site.css', 'search.js', '404.html'):
        shutil.copyfile(SOURCE / file, output / file)
    print('Proyectos en el catálogo:', page.count('class="project"'))


if __name__ == '__main__':
    build(public_repos(), ROOT / 'dist')
