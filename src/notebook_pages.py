"""Publish static pages from the executed notebooks. No runtime or API keys needed."""
from html import escape
from pathlib import Path
import re

import mistune
import nbformat
from pygments import highlight
from pygments.lexers import PythonLexer
from pygments.formatters import HtmlFormatter

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / 'docs/notebooks'
REPO = 'https://github.com/Tanmay322004/zippto-midnight-review'
SITE = 'https://zippto-midnight-review-26.growingcairn512.chatgpt.site/'
DASHBOARD = 'https://zippto-midnight-review-cawac6nsvjrbm7abrsuy8n.streamlit.app/'
FILES = ['index.html', 'margin.html']
LABELS = ['12 SQL answers', 'Margin & experiment']
render = mistune.create_markdown(escape=True)
fmt = HtmlFormatter(nowrap=True, style='friendly')


def cell_html(cell):
    assert cell.execution_count and cell.outputs, 'Execute every cell before publishing.'
    language = 'SQL and Python' if cell.source.startswith('sql = ') else 'Python'
    src = highlight(cell.source, PythonLexer(), fmt)
    parts = [f'<details><summary>View {language}</summary><pre class="highlight">{src}</pre></details>']
    for item in cell.outputs:
        if item.output_type == 'stream':
            assert item.name == 'stdout'
            parts.append('<pre class="result">'+escape(item.text.strip())+'</pre>')
        elif 'image/png' in item.data:
            alt = escape(item.metadata.get('image/png',{}).get('alt','Chart'))
            parts.append(f'<img alt="{alt}" src="data:image/png;base64,{item.data["image/png"]}">')
        elif 'text/html' in item.data:
            raw = re.sub(r'<style.*?</style>', '', item.data['text/html'], flags=re.S)
            assert '<table' in raw and '<script' not in raw
            parts.append('<div class="scroll">'+raw+'</div>')
        else:
            raise ValueError('Unknown output in this notebook')
    return '\n'.join(parts)


def write_page(src, index):
    book = nbformat.read(src, as_version=4)
    nbformat.validate(book)
    links, body = [], []
    title = book.cells[0].source.splitlines()[0][2:]
    tabs = ''.join(f'<a class="{"active" if j==index else ""}" href="{file}">{escape(LABELS[j])}</a>'
                   for j,file in enumerate(FILES))
    for i, cell in enumerate(book.cells):
        if cell.cell_type == 'code':
            body.append(cell_html(cell))
            continue
        md = cell.source.replace(SITE+'notebooks/margin.html','margin.html').replace(
            SITE+'notebooks/','index.html')
        if i == 0:
            body.append('<section id="start"><div class="label">Analysis notebooks</div>')
        if md.startswith('## '):
            heading = md.splitlines()[0][3:]
            anchor = 'section-'+str(len(links)+1)
            links.append(f'<a href="#{anchor}">{escape(heading)}</a>')
            body.append(f'</section><section id="{anchor}">')
        body.append(render(md))
    body.append('</section>')
    path = 'Tanmay322004/zippto-midnight-review/blob/main/notebooks/'+src.name
    css = (ROOT/'dashboard/notebook.css').read_text()+fmt.get_style_defs('.highlight')
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} | Zippto</title><style>{css}</style></head>
<body>
<header><div class="wrap"><a class="logo" href="../index.html">zippto</a>
<nav aria-label="Notebook pages">{tabs}</nav><a class="dashboard" href="{DASHBOARD}">Dashboard</a></div></header>
<main class="wrap">
<aside><div class="label">Contents</div><a href="#start">Overview</a>{''.join(links)}</aside>
<article>
<div class="tools">
<button id="toggle" type="button">Show all code</button>
<a href="https://github.com/{path}">View on GitHub</a>
<a class="run" href="https://colab.research.google.com/github/{path}">Open in Colab</a></div>
{''.join(body)}
<footer><a href="#start">Back to top</a><a href="../Zippto_Report.pdf">Report PDF</a>
<a href="{REPO}/tree/main/notebooks">Notebook folder</a></footer>
</article></main>
<script>
const btn=document.querySelector('#toggle');
btn.onclick=()=>{{
 const show=btn.textContent==='Show all code';
 document.querySelectorAll('details').forEach(el=>el.open=show);
 btn.textContent=show?'Hide all code':'Show all code';
}};
</script></body></html>"""
    (WEB/FILES[index]).write_text(page,encoding='utf8')


if __name__ == '__main__':
    WEB.mkdir(exist_ok=True,parents=True)
    books = sorted((ROOT/'notebooks').glob('*.ipynb'))
    assert len(books)==2
    for i,src in enumerate(books):
        write_page(src,i)
