#!/usr/bin/env python3
"""Gera as prévias a partir dos arquivos JSON em dados/.

Uso:
  python3 gerador/build.py            # gera tudo
  python3 gerador/build.py slug-x     # gera só um
Cada JSON vira site/<pasta>/<slug>/index.html.
"""
import json, sys, datetime, pathlib
from jinja2 import Environment, FileSystemLoader, select_autoescape

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CONFIG = json.loads((RAIZ / "gerador" / "config.json").read_text(encoding="utf-8"))
FAMILIA = {"estetica": "clinica", "odonto": "clinica", "barbearia": "barbearia", "marcenaria": "marcenaria", "oficina": "oficina", "pet": "pet"}

def img(ref, w):
    if ref.startswith(("http://", "https://", "/")):
        return ref
    return f"https://images.unsplash.com/{ref}?auto=format&fit=crop&w={w}&q=75"

env = Environment(loader=FileSystemLoader(RAIZ / "gerador"), autoescape=select_autoescape(["html", "j2"]))
tpl = env.get_template("site.html.j2")

def gerar(arq):
    d = json.loads(arq.read_text(encoding="utf-8"))
    pasta = d.get("pasta", "")
    destino = RAIZ / "site" / pasta / d["slug"]
    profundidade = len(pathlib.Path(pasta, d["slug"]).parts)
    html = tpl.render(d=d, familia=FAMILIA[d["tipo"]], img=img, root="../" * profundidade,
                      preview=d.get("previa", True), agencia=CONFIG["agencia"], ano=datetime.date.today().year)
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "index.html").write_text(html, encoding="utf-8")
    print(f"ok  {destino.relative_to(RAIZ)}")

alvos = sys.argv[1:]
for arq in sorted((RAIZ / "dados").glob("*.json")):
    if not alvos or arq.stem in alvos:
        gerar(arq)
