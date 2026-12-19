#!/usr/bin/env python3
"""Gera o pacote de ícones geométricos flat: SVG + PNG 512 + manifest + galeria."""
import hashlib, json, math, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "repo")
TARGET = 1500

# ---------------------------------------------------------------- paletas
PALETTES = {
    "azul":      ("#1D4ED8", "#93C5FD"),
    "ciano":     ("#0E7490", "#67E8F9"),
    "teal":      ("#0F766E", "#5EEAD4"),
    "verde":     ("#15803D", "#86EFAC"),
    "lima":      ("#4D7C0F", "#D9F99D"),
    "ambar":     ("#B45309", "#FCD34D"),
    "laranja":   ("#C2410C", "#FDBA74"),
    "vermelho":  ("#B91C1C", "#FCA5A5"),
    "rosa":      ("#BE185D", "#F9A8D4"),
    "roxo":      ("#6D28D9", "#C4B5FD"),
    "violeta":   ("#4C1D95", "#A78BFA"),
    "indigo":    ("#3730A3", "#A5B4FC"),
    "ardosia":   ("#334155", "#CBD5E1"),
    "grafite":   ("#1F2937", "#9CA3AF"),
    "marrom":    ("#78350F", "#FDE68A"),
    "petroleo":  ("#155E75", "#7DD3FC"),
}

GENRE_PALETTE = {
    "communication": "azul", "social": "rosa", "dating": "rosa",
    "tools": "teal", "productivity": "indigo", "business": "petroleo",
    "finance": "verde", "shopping": "laranja", "food & drink": "laranja",
    "education": "ciano", "books & reference": "ciano",
    "entertainment": "vermelho", "video players & editors": "vermelho",
    "music & audio": "violeta", "health & fitness": "lima", "medical": "lima",
    "photography": "ambar", "art & design": "ambar",
    "news & magazines": "ardosia", "weather": "ardosia",
    "travel & local": "petroleo", "maps & navigation": "petroleo",
    "auto & vehicles": "petroleo", "lifestyle": "marrom", "beauty": "marrom",
    "house & home": "marrom", "events": "marrom", "parenting": "marrom",
    "comics": "violeta", "personalization": "roxo", "libraries & demo": "grafite",
}
GAME_PALETTES = ["roxo", "violeta", "indigo", "vermelho"]
# a Play Store devolve o gênero do jogo sem o prefixo "game"
GAME_GENRES = {
    "action", "adventure", "arcade", "board", "card", "casino", "casual",
    "educational", "family", "music", "puzzle", "racing", "role playing",
    "simulation", "strategy", "trivia", "word", "action & adventure",
    "cards", "casino games", "sports games", "brain", "hidden object",
    "sports", "word games", "trivia games", "board games", "racing games",
}


# A Play Store devolve o gênero no idioma do país consultado; normalizamos para inglês.
GENRE_CANON = {
    "ferramentas": "Tools", "herramientas": "Tools", "alat": "Tools", "alat ": "Tools",
    "finanças": "Finance", "keuangan": "Finance", "finanzas": "Finance",
    "compras": "Shopping", "belanja": "Shopping",
    "produtividade": "Productivity", "produktivitas": "Productivity", "productividad": "Productivity",
    "entretenimento": "Entertainment", "entretenimiento": "Entertainment", "hiburan": "Entertainment",
    "sosial": "Social",
    "comunicação": "Communication", "komunikasi": "Communication", "comunicación": "Communication",
    "fotografia": "Photography", "fotografía": "Photography", "fotografi": "Photography",
    "música e áudio": "Music & Audio", "musik & audio": "Music & Audio", "música y audio": "Music & Audio",
    "saúde e fitness": "Health & Fitness", "kesehatan & kebugaran": "Health & Fitness",
    "salud y bienestar": "Health & Fitness",
    "esportes": "Sports", "deportes": "Sports", "olahraga": "Sports",
    "casuais": "Casual", "casuales": "Casual", "kasual": "Casual", "kasual ": "Casual",
    "personalização": "Personalization", "personalisasi": "Personalization",
    "personalización": "Personalization",
    "educação": "Education", "pendidikan": "Education", "educación": "Education",
    "negócios": "Business", "bisnis": "Business", "negocios": "Business", "empresa": "Business",
    "livros e referências": "Books & Reference", "libros y obras de consulta": "Books & Reference",
    "educativos": "Educational", "educativo": "Educational", "edukasi": "Educational",
    "encontros": "Dating", "citas": "Dating", "kencan": "Dating",
    "simulador": "Simulation", "simulasi": "Simulation", "simulación": "Simulation",
    "viajes y guías": "Travel & Local", "viagem e turismo": "Travel & Local", "wisata": "Travel & Local",
    "estilo de vida": "Lifestyle", "gaya hidup": "Lifestyle",
    "reproduzir e editar vídeos": "Video Players & Editors",
    "pemutar & editor video": "Video Players & Editors",
    "aplicaciones de vídeo": "Video Players & Editors",
    "ação": "Action", "aksi": "Action", "acción": "Action",
    "corrida": "Racing", "balapan": "Racing", "carreras": "Racing",
    "quebra-cabeças": "Puzzle", "teka-teki": "Puzzle", "puzles": "Puzzle",
    "mapas y navegación": "Maps & Navigation", "peta & navigasi": "Maps & Navigation",
    "cassino": "Casino",
    "comer e beber": "Food & Drink", "comer y beber": "Food & Drink", "makanan & minuman": "Food & Drink",
    "rol": "Role Playing", "rpg": "Role Playing", "role playing": "Role Playing",
    "notícias e revistas": "News & Magazines", "noticias y revistas": "News & Magazines",
    "strategi": "Strategy", "estrategia": "Strategy", "estrategia ": "Strategy",
    "música": "Music", "musik": "Music",
    "tabuleiros": "Board", "papan": "Board", "juegos de mesa": "Board",
    "medicina": "Medical",
    "aventura": "Adventure", "petualangan": "Adventure",
    "arte y diseño": "Art & Design", "arte e design": "Art & Design",
    "criação de filhos": "Parenting", "mengasuh anak": "Parenting",
    "kartu": "Card", "cartas": "Card",
    "palavras": "Word",
    "otomotif": "Auto & Vehicles",
}

def norm_genre(g):
    g = (g or "").strip()
    if not g:
        return ""
    low = g.lower()
    if low in GENRE_CANON:
        return GENRE_CANON[low]
    for k, v in GENRE_CANON.items():
        if k.strip() == low:
            return v
    return g

GENRE_PT = {
    "communication": "Comunicação", "social": "Social", "dating": "Namoro",
    "tools": "Ferramentas", "productivity": "Produtividade", "business": "Negócios",
    "finance": "Finanças", "shopping": "Compras", "food & drink": "Comida e bebida",
    "education": "Educação", "books & reference": "Livros e referência",
    "entertainment": "Entretenimento", "video players & editors": "Vídeo",
    "music & audio": "Música e áudio", "health & fitness": "Saúde e fitness",
    "medical": "Medicina", "photography": "Fotografia", "art & design": "Arte e design",
    "news & magazines": "Notícias", "weather": "Clima",
    "travel & local": "Viagem e local", "maps & navigation": "Mapas",
    "auto & vehicles": "Automotivo", "lifestyle": "Estilo de vida", "beauty": "Beleza",
    "house & home": "Casa", "events": "Eventos", "parenting": "Família",
    "comics": "Quadrinhos", "personalization": "Personalização",
    "libraries & demo": "Bibliotecas", "medical ": "Medicina",
    "action": "Jogos de ação", "adventure": "Jogos de aventura", "arcade": "Jogos arcade",
    "board": "Jogos de tabuleiro", "card": "Jogos de cartas", "casino": "Cassino",
    "casual": "Jogos casuais", "educational": "Jogos educativos", "family": "Jogos infantis",
    "music": "Jogos de música", "puzzle": "Quebra-cabeças", "racing": "Corrida",
    "role playing": "RPG", "simulation": "Simulação", "strategy": "Estratégia",
    "trivia": "Perguntas e respostas", "word": "Jogos de palavras", "sports": "Jogos de esporte",
    "action & adventure": "Ação e aventura",
}

def palette_for(app, h):
    g = (app.get("genre") or "").strip().lower()
    if g in GENRE_PALETTE:
        return GENRE_PALETTE[g]
    if g.startswith("game") or g in GAME_GENRES:
        return GAME_PALETTES[h % len(GAME_PALETTES)]
    return "grafite"

# ---------------------------------------------------------------- motivos
def _circ(cx, cy, r, fill="none", stroke=None, sw=None, extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}"{s}{extra}/>'

def m_ring(count, variant, fg, acc):
    n, out = count, []
    for i in range(n):
        r = 170 - i * (150 / max(n, 1) * 0.72)
        frac = [0.78, 0.62, 0.70, 0.55][(variant + i) % 4]
        start = (variant * 37 + i * 52) % 360
        a0, a1 = math.radians(start), math.radians(start + 360 * frac)
        x0, y0 = 256 + r * math.cos(a0), 256 + r * math.sin(a0)
        x1, y1 = 256 + r * math.cos(a1), 256 + r * math.sin(a1)
        large = 1 if 360 * frac > 180 else 0
        col = fg if i % 2 == 0 else acc
        out.append(f'<path d="M{x0:.1f} {y0:.1f} A{r:.1f} {r:.1f} 0 {large} 1 {x1:.1f} {y1:.1f}" '
                   f'fill="none" stroke="{col}" stroke-width="{40 - i * 4}" stroke-linecap="round"/>')
    return "".join(out)

def m_stack(count, variant, fg, acc):
    out, n = [], count
    gap = 30
    h = min(46, (300 - gap * (n - 1)) / n)
    total = n * h + (n - 1) * gap
    y = 256 - total / 2
    widths = [300, 236, 178, 122, 88, 62]
    for i in range(n):
        w = widths[(i + variant) % len(widths)]
        x = 256 - w / 2 if variant % 2 == 0 else 106
        col = fg if i != (variant % n) else acc
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h:.1f}" rx="{h/2:.1f}" fill="{col}"/>')
        y += h + gap
    return "".join(out)

def m_fan(count, variant, fg, acc):
    n = count + 2
    cx, cy = (96, 416) if variant % 2 == 0 else (256, 256)
    out = []
    for i in range(n):
        a = math.radians(-90 + (variant * 11) + i * (120 / max(n - 1, 1)))
        L = 250 - i * 14
        x, y = cx + L * math.cos(a), cy + L * math.sin(a)
        col = fg if i % 2 == 0 else acc
        out.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="{col}" '
                   f'stroke-width="42" stroke-linecap="round"/>')
    return "".join(out)

def m_orbit(count, variant, fg, acc):
    r = 132
    out = [_circ(256, 256, r, stroke=fg, sw=38)]
    n = count
    for i in range(n - 1):
        a = math.radians(variant * 40 + i * (360 / max(n - 1, 1)))
        out.append(_circ(256 + r * math.cos(a), 256 + r * math.sin(a),
                         46 if i == 0 else 30, fill=acc if i == 0 else fg))
    return "".join(out)

def m_grid(count, variant, fg, acc):
    n = 3 if count <= 3 else 4
    step = 300 / (n - 1)
    big = (variant * 5) % (n * n)
    out = []
    for i in range(n):
        for j in range(n):
            idx = i * n + j
            r = 46 if idx == big else 26
            col = acc if idx == big else fg
            out.append(_circ(106 + j * step, 106 + i * step, r, fill=col))
    return "".join(out)

def m_chevron(count, variant, fg, acc):
    n = count
    step = 200 / max(n - 1, 1)
    sw = min(42, step * 0.55)
    total = 150 + (n - 1) * step
    x0 = 256 - total / 2
    out = []
    for i in range(n):
        x = x0 + i * step
        col = acc if i == variant % n else fg
        out.append(f'<path d="M{x:.1f} 148 L{x + 150:.1f} 256 L{x:.1f} 364" fill="none" '
                   f'stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round" stroke-linejoin="round"/>')
    return "".join(out)

def m_hex(count, variant, fg, acc):
    pts = []
    for i in range(6):
        a = math.radians(60 * i - 30 + variant * 10)
        pts.append(f"{256 + 168*math.cos(a):.1f},{256 + 168*math.sin(a):.1f}")
    inner = f'<rect x="{256-70:.1f}" y="{256-70:.1f}" width="140" height="140" rx="24" fill="{acc}" transform="rotate({45+variant*15} 256 256)"/>'
    if count % 2 == 0:
        inner = _circ(256, 256, 74, fill=acc)
    return f'<polygon points="{" ".join(pts)}" fill="none" stroke="{fg}" stroke-width="42" stroke-linejoin="round"/>{inner}'

def m_quad(count, variant, fg, acc):
    s, gap = 132, 34
    coords = [(256 - gap/2 - s, 256 - gap/2 - s), (256 + gap/2, 256 - gap/2 - s),
              (256 - gap/2 - s, 256 + gap/2), (256 + gap/2, 256 + gap/2)]
    acc_i = variant % 4
    out = []
    for i, (x, y) in enumerate(coords):
        if i == acc_i:
            out.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{22 if count%2 else 66}" fill="{acc}"/>')
        else:
            out.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{22 if count%2 else 66}" fill="{fg}"/>')
    return "".join(out)

def m_stair(count, variant, fg, acc):
    n = count
    s = min(96, 300 / n * 0.86)
    step = (300 - s) / max(n - 1, 1)
    out = []
    for i in range(n):
        x = 106 + i * step
        y = 406 - s - i * step
        col = acc if i == variant % n else fg
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}" rx="{s*0.22:.1f}" fill="{col}"/>')
    return "".join(out)

def m_lens(count, variant, fg, acc):
    r = 118
    d = 92 + variant * 12
    return (_circ(256 - d/2, 256, r, fill=fg) +
            _circ(256 + d/2, 256, r, fill=acc, extra=' fill-opacity="0.95"'))

def m_cross(count, variant, fg, acc):
    n = count
    out = []
    for i in range(n):
        a = variant * 15 + i * (180 / n)
        col = acc if i == 0 else fg
        out.append(f'<rect x="{256-22}" y="96" width="44" height="320" rx="22" fill="{col}" '
                   f'transform="rotate({a:.1f} 256 256)"/>')
    return "".join(out)

def m_wave(count, variant, fg, acc):
    n = count
    gap = 300 / max(n - 1, 1) if n > 1 else 0
    out = []
    for i in range(n):
        y = 256 - 150 + i * gap
        amp = 26 + variant * 6
        col = acc if i == n // 2 else fg
        out.append(f'<path d="M116 {y:.1f} Q256 {y-amp:.1f} 396 {y:.1f}" fill="none" stroke="{col}" '
                   f'stroke-width="40" stroke-linecap="round"/>')
    return "".join(out)

def m_tri(count, variant, fg, acc):
    n = count
    out = []
    cy = 262
    for i in range(n):
        side = 330 - i * (220 / max(n - 1, 1))          # triângulos aninhados em contorno
        h = side * 0.866
        apex = cy - h * 0.62
        base = cy + h * 0.38
        col = acc if i == n - 1 else fg
        sw = max(30, 44 - i * 3)
        out.append(f'<polygon points="256,{apex:.1f} {256 - side / 2:.1f},{base:.1f} {256 + side / 2:.1f},{base:.1f}" '
                   f'fill="none" stroke="{col}" stroke-width="{sw}" stroke-linejoin="round"/>')
    return "".join(out)

def m_split(count, variant, fg, acc):
    ang = 45 + variant * 15
    return (f'<rect x="0" y="0" width="512" height="512" fill="{fg}" '
            f'transform="rotate({ang} 256 256)" opacity="0.16"/>' +
            f'<path d="M-20 {300+variant*10} L532 {140+variant*10}" stroke="{fg}" stroke-width="86" stroke-linecap="round"/>' +
            _circ(256, 256, 96 - variant * 8, fill=acc))

MOTIFS = [
    ("ring", m_ring), ("stack", m_stack), ("fan", m_fan), ("orbit", m_orbit),
    ("grid", m_grid), ("chevron", m_chevron), ("hex", m_hex), ("quad", m_quad),
    ("stair", m_stair), ("lens", m_lens), ("cross", m_cross), ("wave", m_wave),
    ("tri", m_tri), ("split", m_split),
]

def build_svg(app, sig):
    motif_i, count, variant, rot, pal = sig
    name, fn = MOTIFS[motif_i]
    base, accent = PALETTES[pal]
    fg = "#FFFFFF"
    body = fn(count, variant, fg, accent)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" '
        'role="img" aria-label="ícone geométrico">\n'
        f'  <clipPath id="c"><rect width="512" height="512" rx="116"/></clipPath>\n'
        f'  <rect width="512" height="512" rx="116" fill="{base}"/>\n'
        f'  <circle cx="256" cy="256" r="206" fill="{accent}" opacity="0.07"/>\n'
        f'  <g clip-path="url(#c)" transform="rotate({rot} 256 256)">{body}</g>\n'
        '</svg>\n'
    )

def signature(app, salt=0):
    h = hashlib.sha256((app["appId"] + "|" + str(salt)).encode()).digest()
    pal = palette_for(app, h[0])
    return (h[1] % len(MOTIFS), 3 + h[2] % 4, h[3] % 4, [0, 15, 30, 45, 60, 90][h[4] % 6], pal)

def main():
    fin = os.path.join(HERE, "data", "apps_final.json")
    src = fin if os.path.exists(fin) else os.path.join(HERE, "data", "apps_raw.json")
    apps = json.load(open(src, encoding="utf-8"))
    apps = [a for a in apps if a.get("appId") and a.get("name")]
    for a in apps:
        a["genre"] = norm_genre(a.get("genre"))
    # ranking: downloads desc; empates dentro da mesma faixa são resolvidos por hash (amostra determinística)
    apps.sort(key=lambda a: (-a["installs"], hashlib.sha256(a["appId"].encode()).hexdigest()))
    apps = apps[:TARGET]

    for d in ("icons/svg", "icons/png"):
        p = os.path.join(REPO, d)
        shutil.rmtree(p, ignore_errors=True)
        os.makedirs(p, exist_ok=True)

    seen, manifest = {}, []
    for rank, app in enumerate(apps, 1):
        salt = 0
        sig = signature(app, salt)
        key = sig                      # assinatura completa (motivo, contagem, variante, rotação, paleta)
        while key in seen:
            salt += 1
            sig = signature(app, salt)
            key = sig
        seen[key] = app["appId"]
        svg = build_svg(app, sig)
        fname = app["appId"].replace(".", "_")
        with open(os.path.join(REPO, "icons/svg", fname + ".svg"), "w", encoding="utf-8") as f:
            f.write(svg)
        g = (app.get("genre") or "").strip().lower()
        manifest.append({
            "rank": rank,
            "appId": app["appId"],
            "name": app["name"],
            "genre": app.get("genre") or "",
            "genrePt": GENRE_PT.get(g, app.get("genre") or "Outros"),
            "installs": app["installs"],
            "installsText": app.get("installsText") or "",
            "developer": app.get("developer") or "",
            "motif": MOTIFS[sig[0]][0],
            "palette": PALETTES[sig[4]][0],
            "svg": f"icons/svg/{fname}.svg",
            "png": f"icons/png/{fname}.png",
        })
        if rank % 300 == 0:
            print(f"  svg {rank}/{len(apps)}", flush=True)

    json.dump(manifest, open(os.path.join(REPO, "manifest.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"manifest: {len(manifest)} apps, {len(seen)} assinaturas únicas")

if __name__ == "__main__":
    main()
