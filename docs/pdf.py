"""Genera docs/instalar.pdf a partir de docs/instalar.md.

Necesita Google Chrome y el paquete `markdown` de Python:

    python3 -m venv /tmp/venv-pdf && /tmp/venv-pdf/bin/pip install markdown
    /tmp/venv-pdf/bin/python docs/pdf.py

También acepta otra entrada y otra salida: `pdf.py [entrada.md] [salida.pdf]`. Si Chrome no está
en /Applications, indica dónde con CHROME=/ruta/al/binario.

Convierte el Markdown en HTML con estilo y lo imprime con Chrome sin ventana. Las anclas de los
títulos se arman como en GitHub (minúsculas, sin puntuación, un guion por espacio, y -1, -2… en
los repetidos), así que los enlaces internos sirven en los dos. No calza en casos rebuscados, como
un título «x_2» después de uno «x»: revisa el enlace si escribes uno así.
"""
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

import markdown

CARPETA = pathlib.Path(__file__).resolve().parent
CHROME = os.environ.get('CHROME', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')

CSS = r"""
@page { size: A4; margin: 18mm 16mm 20mm 16mm;
        @bottom-right { content: counter(page) " / " counter(pages); font-size: 8.5pt; color: #8a93a3;
                        font-family: -apple-system, Helvetica, sans-serif; } }
@page :first { @bottom-right { content: none; } }
:root { --azul: #1f4e8c; --azul-claro: #e8f0fb; --gris: #5b6472; --borde: #d6dbe3;
        --verde: #1e7a46; --verde-claro: #e7f5ec; --ambar: #8a5a00; --ambar-claro: #fff4dc;
        --rojo: #a12a2a; --rojo-claro: #fbe9e9; }
html { font-size: 10.6pt; }
body { font-family: -apple-system, "Helvetica Neue", Helvetica, Arial, sans-serif; color: #1d2330;
       line-height: 1.5; margin: 0; }
h1 { font-size: 2.1rem; color: var(--azul); margin: 0 0 .3rem; line-height: 1.15; }
h2 { font-size: 1.45rem; color: var(--azul); border-bottom: 2px solid var(--azul); padding-bottom: .2rem;
     margin: 1.6rem 0 .7rem; break-after: avoid; }
h3 { font-size: 1.12rem; margin: 1.2rem 0 .4rem; break-after: avoid; }
h4 { font-size: 1rem; margin: 1rem 0 .3rem; color: var(--gris); break-after: avoid; }
p, li { orphans: 3; widows: 3; }
.etiqueta { break-after: avoid; }
ul, ol { padding-left: 1.4rem; }
li { margin: .18rem 0; }
code { font-family: "SF Mono", Menlo, Consolas, monospace; font-size: .88em; background: #f1f3f6;
       border-radius: 3px; padding: .05em .3em; }
pre { background: #0f1724; color: #e6edf6; border-radius: 6px; padding: .7rem .9rem; overflow-x: auto;
      font-size: .86rem; line-height: 1.45; break-inside: avoid; white-space: pre-wrap; word-break: break-all; }
pre code { background: none; color: inherit; padding: 0; font-size: 1em; }
table { border-collapse: collapse; width: 100%; margin: .6rem 0 1rem; font-size: .9rem; break-inside: auto; }
th, td { border: 1px solid var(--borde); padding: .38rem .5rem; vertical-align: top; text-align: left; }
th { background: var(--azul-claro); color: var(--azul); }
tr { break-inside: avoid; }
blockquote { margin: .8rem 0; padding: .55rem .8rem; border-left: 4px solid var(--azul);
             background: var(--azul-claro); border-radius: 0 6px 6px 0; break-inside: avoid; }
blockquote p { margin: .25rem 0; }
blockquote.ok { border-color: var(--verde); background: var(--verde-claro); }
blockquote.ojo { border-color: var(--ambar); background: var(--ambar-claro); }
blockquote.no { border-color: var(--rojo); background: var(--rojo-claro); }
hr { border: none; border-top: 1px solid var(--borde); margin: 1.2rem 0; }
.portada { min-height: 245mm; display: flex; flex-direction: column; justify-content: center; }
.portada .sub { font-size: 1.25rem; color: var(--gris); margin-top: .4rem; }
.portada .meta { margin-top: 2.5rem; color: var(--gris); font-size: .95rem; }
.salto { break-before: page; }
a { color: var(--azul); text-decoration: none; }
.toc ul { list-style: none; padding-left: 0; }
.toc ul ul { padding-left: 1.2rem; }
.toc li { margin: .15rem 0; }
thead:has(th:empty) { display: none; }
.toc-titulo { font-size: 1.45rem; color: var(--azul); font-weight: 700; border-bottom: 2px solid var(--azul); padding-bottom: .2rem; }
.resumen table { font-size: .86rem; }
.resumen td:first-child { width: 22%; }
td:first-child strong { white-space: nowrap; }
/* Un comando cortado en dos líneas se copia mal: el código suelto no se corta. */
:not(pre) > code { white-space: nowrap; }
/* «Pega esto en la Terminal:» no se queda al pie de una página, lejos de su comando. */
p:has(+ pre) { break-after: avoid; }
"""


def clases_de_avisos(html):
    """Pinta los recuadros según cómo empiezan: ✅ verde, ⚠️ ámbar, ❌ rojo."""
    for marca, clase in (('✅', 'ok'), ('⚠️', 'ojo'), ('❌', 'no')):
        html = html.replace('<blockquote>\n<p>' + marca, '<blockquote class="{}">\n<p>{}'.format(clase, marca))
    return html


def etiquetas(html):
    """Marca los rótulos cortos («**En la Terminal:**») para que no queden solos al pie de una página."""
    return re.sub(r'<p>(<strong>[^<]*</strong>[^<]{0,40}:?)</p>', r'<p class="etiqueta">\1</p>', html)


def ancla_github(valor, separador):
    """El ancla que GitHub le da a un título: no junta espacios seguidos como slugify_unicode."""
    return re.sub(r'[^\w\- ]', '', valor.strip().lower()).replace(' ', separador)


def anclas_como_github(html):
    """Python-Markdown numera los títulos repetidos con _1, _2…; GitHub, con -1, -2…

    Solo cambia un _N si el ancla sin él ya apareció antes (un título que de verdad termina en
    «_2» queda igual), y cambia también los enlaces que apuntan a ella, como los de un [TOC].
    """
    vistas, cambios = set(), {}
    for ancla in re.findall(r'<h[1-6] id="([^"]+)"', html):
        repetida = re.fullmatch(r'(.+)_(\d+)', ancla)
        if repetida and repetida.group(1) in vistas:
            cambios[ancla] = '{}-{}'.format(*repetida.groups())
        vistas.add(ancla)
    return re.sub(r'(id="|href="#)([^"]+)"',
                  lambda m: m.group(1) + cambios.get(m.group(2), m.group(2)) + '"', html)


def main():
    entrada = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else CARPETA / 'instalar.md'
    salida = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else entrada.with_suffix('.pdf')
    if not salida.resolve().parent.is_dir():
        sys.exit('No existe la carpeta de salida: {}'.format(salida.resolve().parent))
    texto = entrada.read_text(encoding='utf-8')
    encabezado = re.search(r'^# (.+)$', texto, re.M)
    titulo = encabezado.group(1) if encabezado else entrada.stem
    cuerpo = markdown.markdown(texto, extensions=['extra', 'sane_lists', 'toc'],
                               extension_configs={'toc': {'slugify': ancla_github}})
    cuerpo = anclas_como_github(etiquetas(clases_de_avisos(cuerpo)))
    html = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><title>{}</title>'
            '<style>{}</style></head><body>{}</body></html>').format(titulo, CSS, cuerpo)
    with tempfile.TemporaryDirectory() as carpeta:
        pagina = pathlib.Path(carpeta) / 'guia.html'
        pdf = pathlib.Path(carpeta) / 'guia.pdf'
        pagina.write_text(html, encoding='utf-8')
        try:
            chrome = subprocess.run([CHROME, '--headless=new', '--disable-gpu',
                                     '--no-pdf-header-footer', '--print-to-pdf=' + str(pdf),
                                     pagina.as_uri()],
                                    capture_output=True, text=True, timeout=120)
        except OSError as error:
            sys.exit('No pude correr Chrome en {} ({}). Indica el binario con '
                     'CHROME=/ruta/al/binario (dentro del .app: Contents/MacOS/Google Chrome).'
                     .format(CHROME, error))
        # Chrome sale con 0 aunque no haya podido escribir el PDF: hay que mirar el archivo.
        if chrome.returncode or not pdf.is_file() or pdf.stat().st_size == 0:
            sys.exit('Chrome no generó el PDF:\n' + chrome.stderr)
        shutil.move(str(pdf), str(salida))
    print('PDF:', salida)


if __name__ == '__main__':
    main()
