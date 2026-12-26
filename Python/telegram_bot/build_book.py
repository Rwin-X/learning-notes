"""Wraps the skill builder: expands {{code:...}} and adds syntax highlighting."""
import re, sys, subprocess
from pathlib import Path
sys.path.insert(0, "/mnt/skills/plugins/minimal-pdf-design-pt3/scripts")
import build
from bs4 import BeautifulSoup
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name

ROOT = Path(__file__).parent
LANG = {".py": "python", ".toml": "toml", ".ini": "ini", ".txt": "text"}

def expand(m):
    path = ROOT / "code" / m[1]
    lang = m[2] or LANG.get(path.suffix, "text")
    return f"```{lang}\n{path.read_text().rstrip()}\n```"

text = "\n\n".join(p.read_text() for p in sorted((ROOT / "md").glob("*.md")))
text = re.sub(r"\{\{code:([^}:]+)(?::(\w+))?\}\}", expand, text)
(ROOT / "book.md").write_text(text)

original_transform, original_compose = build.transform, build.compose

def transform(soup, *args):
    out = original_transform(soup, *args)
    for code in soup.select("pre > code[class]"):
        name = code["class"][0].removeprefix("language-")
        if name == "text":
            continue
        html = highlight(code.get_text(), get_lexer_by_name(name), HtmlFormatter(nowrap=True))
        code.clear()
        for node in list(BeautifulSoup(f"<pre>{html}</pre>", "html.parser").pre.contents):
            code.append(node)
    return out

def compose(*a, **k):
    css = HtmlFormatter(style="friendly").get_style_defs("pre")
    css = "\n".join(l for l in css.splitlines() if l.startswith("pre ."))
    return original_compose(*a, **k).replace("</head>", f"<style>{css}\npre span{{font-style:normal}}</style></head>")

build.transform, build.compose = transform, compose
sys.argv = ["build.py", str(ROOT / "book.md"), "-o", str(ROOT / "book.pdf"), "--check", "--keep-html"]
sys.exit(build.main())
