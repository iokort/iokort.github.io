<p align="center">
  <a href="https://iokort.com"><img src="https://iokort.com/media/img/iokort" width="430" alt="ioKort"></a>
</p>

<h1 align="center">Catálogo de proyectos</h1>

<p align="center">
  <a href="https://code.iokort.com"><strong>code.iokort.com</strong></a> ·
  <a href="https://github.com/iokort/iokort.github.io/actions/workflows/pages.yml">Despliegues</a> ·
  <a href="https://github.com/orgs/iokort/discussions">Comunidad</a>
</p>

<p align="justify">Este sitio reúne los proyectos públicos de ioKort. El buscador funciona en el navegador y las fichas se pueden consultar incluso con JavaScript desactivado.</p>

## Publicar un proyecto

El catálogo incorpora los repositorios públicos originales y activos de la organización. Utiliza el nombre, la descripción y los temas de GitHub. Las plantillas, los forks, los proyectos archivados y los repositorios de infraestructura quedan fuera de la selección. La lista <strong>EXCLUDE</strong> en <a href="build.py">build.py</a> permite omitir proyectos individuales.

Las fichas destacadas permiten personalizar el título, la descripción y las tecnologías en <a href="build.py">build.py</a>. La visibilidad se comprueba antes de aplicar esos textos.

## Actualización

GitHub Actions ejecuta pruebas en las solicitudes de cambio. La rama principal genera y publica el sitio tras cada cambio y una vez al día. También se puede actualizar desde <strong>Actions → Catálogo de ioKort → Run workflow</strong> en <strong>main</strong>. Si cambia la visibilidad de un proyecto, vuelve a generar el catálogo para retirar su ficha sin esperar al siguiente ciclo.

## Desarrollo local

Con Python 3.10 o posterior y Node.js instalado, ejecuta desde la raíz del repositorio los siguientes comandos.

```sh
python3 -m unittest -v
node --check src/search.js
python3 build.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Abre <a href="http://127.0.0.1:8000">la vista local</a>. La generación requiere acceso a la API de GitHub. Solo los archivos de <strong>dist</strong> se publican en Pages.
