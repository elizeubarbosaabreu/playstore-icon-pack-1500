#!/usr/bin/env python3
"""Renderiza PNGs 512px, monta galeria, README, LICENSE e CREDITS."""
import json, os, sys, collections, datetime, io
import cairosvg
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "repo")

def main():
    man = json.load(open(os.path.join(REPO, "manifest.json"), encoding="utf-8"))
    os.makedirs(os.path.join(REPO, "icons/png"), exist_ok=True)
    for i, item in enumerate(man, 1):
        src = os.path.join(REPO, item["svg"])
        dst = os.path.join(REPO, item["png"])
        buf = cairosvg.svg2png(url=src, output_width=512, output_height=512)
        im = Image.open(io.BytesIO(buf)).convert("RGBA")
        q = im.quantize(colors=64, method=Image.FASTOCTREE, dither=Image.NONE)
        q.save(dst, "PNG", optimize=True)
        if i % 250 == 0:
            print(f"  png {i}/{len(man)}", flush=True)

    # -------------------------------------------------- galeria
    data = [{k: it[k] for k in ("rank", "appId", "name", "genrePt", "installsText", "motif", "palette", "png")}
            for it in man]
    cats = sorted({d["genrePt"] for d in data})
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    opts = "".join(f'<option value="{c}">{c}</option>' for c in cats)
    html = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ícones Geométricos · Top {len(data)} apps da Play Store</title>
<style>
:root {{ color-scheme: dark; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  background: #0b1020; color: #e8ecf8; }}
header {{ position: sticky; top: 0; z-index: 10; backdrop-filter: blur(14px);
  background: rgba(11,16,32,.82); border-bottom: 1px solid #1e2742; padding: 18px 22px; }}
h1 {{ margin: 0 0 4px; font-size: 19px; letter-spacing: -.2px; }}
.sub {{ color: #8b96b8; font-size: 13px; }}
.bar {{ display: flex; gap: 10px; margin-top: 14px; flex-wrap: wrap; }}
input, select {{ background: #141c33; color: #e8ecf8; border: 1px solid #26304f; border-radius: 10px;
  padding: 9px 12px; font-size: 14px; outline: none; }}
input {{ flex: 1; min-width: 220px; }}
input:focus, select:focus {{ border-color: #3b82f6; }}
.count {{ font-size: 13px; color: #8b96b8; align-self: center; }}
main {{ padding: 22px; display: grid; gap: 18px;
  grid-template-columns: repeat(auto-fill, minmax(118px, 1fr)); }}
figure {{ margin: 0; text-align: center; }}
figure img {{ width: 100%; max-width: 108px; aspect-ratio: 1; border-radius: 24px; display: block; margin: 0 auto;
  box-shadow: 0 6px 18px rgba(0,0,0,.35); transition: transform .16s ease; }}
figure:hover img {{ transform: translateY(-3px) scale(1.04); }}
figcaption {{ font-size: 11.5px; color: #aab3ce; margin-top: 7px; line-height: 1.3;
  overflow: hidden; text-overflow: ellipsis; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; }}
figcaption b {{ display: block; color: #e8ecf8; font-weight: 600; }}
footer {{ padding: 26px 22px 50px; color: #6f7a99; font-size: 12.5px; border-top: 1px solid #1e2742; }}
</style>
</head>
<body>
<header>
  <h1>Ícones Geométricos · Top {len(data)} apps da Play Store</h1>
  <div class="sub">Arte original gerada algoritmicamente — nenhum ícone copia a marca do app.</div>
  <div class="bar">
    <input id="q" type="search" placeholder="Buscar app, package ou motivo…" autocomplete="off">
    <select id="cat"><option value="">Todas as categorias ({len(cats)})</option>{opts}</select>
    <span class="count" id="count"></span>
  </div>
</header>
<main id="grid"></main>
<footer>MIT · arte original · nomes e marcas dos apps pertencem aos seus donos e aparecem aqui apenas como rótulo.</footer>
<script id="data" type="application/json">{payload}</script>
<script>
const ALL = JSON.parse(document.getElementById('data').textContent);
const grid = document.getElementById('grid'), q = document.getElementById('q'),
      cat = document.getElementById('cat'), cnt = document.getElementById('count');
let shown = [];
function render() {{
  const t = q.value.trim().toLowerCase(), c = cat.value;
  shown = ALL.filter(d => (!c || d.genrePt === c) &&
    (!t || d.name.toLowerCase().includes(t) || d.appId.includes(t) || d.motif.includes(t)));
  cnt.textContent = shown.length + ' de ' + ALL.length;
  const frag = document.createDocumentFragment();
  shown.forEach(d => {{
    const f = document.createElement('figure');
    const img = document.createElement('img');
    img.src = d.png; img.alt = d.name; img.loading = 'lazy'; img.decoding = 'async';
    img.title = d.name + ' — ' + d.appId + ' · ' + d.genrePt + ' · ' + d.installsText;
    const cap = document.createElement('figcaption');
    cap.innerHTML = '<b></b>' + (d.installsText || '');
    cap.querySelector('b').textContent = d.name;
    f.append(img, cap); frag.append(f);
  }});
  grid.replaceChildren(frag);
}}
q.addEventListener('input', render);
cat.addEventListener('change', render);
render();
</script>
</body>
</html>
"""
    with open(os.path.join(REPO, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

    # -------------------------------------------------- README
    by_cat = collections.Counter(d["genrePt"] for d in data)
    by_pal = collections.Counter(it["palette"] for it in man)
    by_motif = collections.Counter(it["motif"] for it in man)
    top = data[:10]
    pool = len(json.load(open(os.path.join(HERE, "data", "apps_raw.json"), encoding="utf-8"))) if os.path.exists(os.path.join(HERE, "data", "apps_raw.json")) else len(man)
    _min = f"{man[-1]['installs']/1e6:.1f}".replace(".", ",") + " milhões"
    _max = f"{man[0]['installs']/1e9:.1f}".replace(".", ",") + " bilhões"
    hoje = datetime.date.today().isoformat()
    rows = "\n".join(f"| {i+1} | **{d['name']}** | `{d['appId']}` | {d['genrePt']} | {d['installsText']} |" for i, d in enumerate(top))
    cat_rows = "\n".join(f"| {c} | {n} |" for c, n in by_cat.most_common())
    readme = f"""# Ícones Geométricos — Top {len(data)} apps da Play Store

Pacote de **{len(data)} ícones originais**, em estilo **geométrico flat**, um para cada um dos
{len(data)} aplicativos mais baixados da Google Play Store. Cada ícone é **arte original gerada
algoritmicamente**: nenhum deles reproduz, copia ou deriva do ícone real do aplicativo.

![amostra](docs/sample.svg)

## O que tem aqui

| Pasta / arquivo | Conteúdo |
| --- | --- |
| `icons/svg/` | {len(data)} ícones vetoriais (512×512, um `<rect>` de fundo + marca geométrica) |
| `icons/png/` | {len(data)} PNGs 512×512 com fundo arredondado, prontos para uso direto |
| `manifest.json` | metadados: ranking, package, nome, categoria, downloads, motivo e paleta |
| `index.html` | galeria navegável (busca + filtro por categoria), abre sem servidor |
| `docs/sample.svg` | amostra com 24 ícones em grade |
| `build.py`, `finish.py`, `scrape.py`, `details.py`, `merge.py` | gerador completo (reproduz o pacote a partir de `data/apps_final.json`) |
| `data/apps_final.json` | lista final usada (ranking, package, nome, categoria, downloads) |

## Como os ícones foram feitos

1. **Ranking** — os apps foram coletados da própria Google Play Store (busca por ~480 termos em
   5 países: US, BR, IN, ID, MX; {pool} candidatos únicos) e ordenados pelo **número exato de
   downloads** de cada um. O {len(data)}º colocado tem {_min} downloads; o 1º, {_max}.
2. **Desenho** — cada ícone é gerado a partir de um `SHA-256` do *package name*, que escolhe:
   - um de **14 motivos geométricos** (`ring`, `stack`, `fan`, `orbit`, `grid`, `chevron`, `hex`,
     `quad`, `stair`, `lens`, `cross`, `wave`, `tri`, `split`);
   - a contagem de elementos (3–6), a variante interna e a rotação (0–90°);
   - uma de **16 paletas**, escolhida pela categoria do app (Comunicação = azul, Finanças = verde,
     Jogos = roxo, Fotografia = âmbar, …).
   As {len(data)} combinações são verificadas como **únicas** na geração.
3. **Consistência** — todos usam o mesmo grid de 512px, canto arredondado de 116px, marca branca
   com um acento de cor e fundo chapado, o que mantém a leitura em 48px.

### Distribuição

| Categoria | Ícones |
| --- | --- |
{cat_rows}

Motivos: {", ".join(f"{m} ({n})" for m, n in by_motif.most_common())}

## Top 10 do ranking

| # | App | Package | Categoria | Downloads |
| --- | --- | --- | --- | --- |
{rows}

## Uso

```html
<img src="icons/svg/com_whatsapp.svg" width="96" alt="WhatsApp">
```

```python
import json
apps = json.load(open("manifest.json"))
print(apps[0]["appId"], apps[0]["installsText"])
```

Para regenerar tudo: `python3 build.py && python3 finish.py`.

## Licença e marcas

- **Arte: MIT** — use, modifique e redistribua livremente (veja `LICENSE`).
- **Marcas:** nomes, packages e categorias dos aplicativos são propriedade dos respectivos donos e
  aparecem aqui **apenas como rótulo/identificador** do ícone correspondente. Não há afiliação,
  endosso ou reprodução das marcas visuais originais.

Dados coletados da Google Play Store em {hoje}. Downloads exatos via campo `realInstalls`.
"""
    with open(os.path.join(REPO, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme)

    mit = """MIT License

Copyright (c) 2026 Elizeu Barbosa Abreu

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
    with open(os.path.join(REPO, "LICENSE"), "w", encoding="utf-8") as f:
        f.write(mit)

    credits = f"""# Créditos e aviso legal

- **Arte dos ícones:** original, gerada algoritmicamente para este projeto (MIT). Nenhum ícone
  reproduz a identidade visual dos aplicativos originais.
- **Metadados** (nome, package, categoria, faixa de downloads): coletados da Google Play Store em
  {hoje} via consultas públicas de busca da loja. Usados apenas como referência descritiva.
- **Marcas registradas:** todas as marcas citadas pertencem aos seus respectivos proprietários.
  Este projeto não é afiliado, patrocinado ou endossado pelo Google nem por qualquer desenvolvedor
  listado.
- Gerado por `build.py` + `finish.py` (Python 3, cairosvg).
"""
    with open(os.path.join(REPO, "CREDITS.md"), "w", encoding="utf-8") as f:
        f.write(credits)

    with open(os.path.join(REPO, ".gitignore"), "w", encoding="utf-8") as f:
        f.write("__pycache__/\n*.pyc\n.venv/\n")

    # -------------------------------------------------- amostra em grade
    picks = man[::max(1, len(man) // 24)][:24]
    cells = []
    for i, it in enumerate(picks):
        svg = open(os.path.join(REPO, it["svg"]), encoding="utf-8").read()
        inner = svg.split(">", 1)[1].rsplit("</svg>", 1)[0]
        gx, gy = (i % 6) * 540, (i // 6) * 540
        cells.append(f'<g transform="translate({gx},{gy})">{inner}</g>')
    sample = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 3240 2160" width="1620" height="1080">'
              '<rect width="3240" height="2160" fill="#0b1020"/>' + "".join(cells) + "</svg>")
    os.makedirs(os.path.join(REPO, "docs"), exist_ok=True)
    open(os.path.join(REPO, "docs/sample.svg"), "w", encoding="utf-8").write(sample)

    print(f"ok: {len(man)} ícones, galeria, README, LICENSE, CREDITS")

if __name__ == "__main__":
    main()
