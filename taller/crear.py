"""Dibuja el banner, las tarjetas y las etiquetas del perfil.

Para sumar un proyecto, agrega un bloque a PROYECTOS, corre
    pip install fonttools brotli
    python taller/crear.py
y copia una linea de tarjeta en README.md
"""
import json, math, random
from html import escape
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

AQUI = Path(__file__).parent
SALIDA = AQUI.parent / "assets"

NOCHE, PANEL, VIOLETA, LILA, CLARO = "#150D2C", "#1C1239", "#7A4BDD", "#BBA3FF", "#F5EEFF"
LUZ, ROSA, APAGADA = "#FFD58A", "#FF7FB0", "#3A2769"

# ---------------------------------------------------------------- texto
class Fuente:
    def __init__(self, archivo):
        self.f = TTFont(AQUI / archivo); self.g = self.f.getGlyphSet()
        self.c = self.f.getBestCmap(); self.u = self.f["head"].unitsPerEm
    def ancho(self, t, s):
        return sum(self.g[self.c[ord(x)]].width for x in t) * s / self.u
    def trazo(self, t, x, y, s, color):
        k = s / self.u; pen = SVGPathPen(self.g, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for ch in t:
            gl = self.g[self.c[ord(ch)]]
            gl.draw(TransformPen(pen, (k, 0, 0, -k, x, y))); x += gl.width * k
        return f'<path fill="{color}" d="{pen.getCommands()}"/>'
    def lineas(self, t, s, maximo):
        out, act = [], ""
        for p in t.split():
            n = (act + " " + p).strip()
            if self.ancho(n, s) <= maximo: act = n
            else: out.append(act); act = p
        return out + [act]

PIX = Fuente("jersey-10-latin-400-normal.woff2")
T4, T5, T6 = (Fuente(f"onest-latin-{w}-normal.woff2") for w in (400, 500, 600))

class Pixeles:
    """Junta pixeles por color para que el archivo quede liviano."""
    def __init__(self, u): self.u, self.d = u, {}
    def r(self, x, y, w, h, c):
        u = self.u; self.d.setdefault(c, []).append(f"M{x*u:g} {y*u:g}h{w*u:g}v{h*u:g}h{-w*u:g}z")
    def dibujo(self, x, y, filas, col):
        for j, fila in enumerate(filas):
            i = 0
            while i < len(fila):
                k = i
                while k < len(fila) and fila[k] == fila[i]: k += 1
                if fila[i] in col: self.r(x + i, y + j, k - i, 1, col[fila[i]])
                i = k
    def svg(self): return "".join(f'<path fill="{c}" d="{"".join(p)}"/>' for c, p in self.d.items())

def luna(p, cx, cy, r, claro="#FBEFD6", sombra="#E9CFB4"):
    for y in range(-r, r + 1):
        w = int(math.sqrt(r * r - y * y) + .35); p.r(cx - w, cy + y, 2 * w + 1, 1, claro)
    for dx, dy, s in ((-.45, -.3, .26), (.25, .1, .34), (-.2, .5, .18)):
        s = max(2, round(r * s)); p.r(round(cx + dx * r), round(cy + dy * r), s, s - 1, sombra)

def abrir(w, h, titulo, extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
            f'<title>{escape(titulo)}</title>{extra}')

# ---------------------------------------------------------------- datos CASEN 2024, de norte a sur
# region, ingreso per capita del hogar en miles de pesos, porcentaje de personas en pobreza
REGIONES = [("Arica", 510, 21.4), ("Tarapacá", 559, 20.8), ("Antofagasta", 661, 16.4), ("Atacama", 567, 18.6),
            ("Coquimbo", 521, 20.7), ("Valparaíso", 579, 17.8), ("Metropolitana", 802, 13.3), ("O'Higgins", 539, 17.9),
            ("Maule", 457, 24.3), ("Ñuble", 481, 23.9), ("Biobío", 558, 19.3), ("Araucanía", 464, 28.6),
            ("Los Ríos", 535, 22.3), ("Los Lagos", 565, 16.5), ("Aysén", 752, 14.3), ("Magallanes", 795, 9.9)]
CODIGO = [15, 1, 2, 3, 4, 5, 13, 6, 7, 16, 8, 9, 14, 10, 11, 12]

def banner(W, H, u, columnas, luna_en, alto_max, letra):
    """Cada edificio es una region. La altura es el ingreso y las ventanas apagadas son la pobreza.

    letra es la caja (x, y, ancho, alto) en pixeles que se deja sin estrellas para que el nombre se lea."""
    libre = lambda x, y: not (letra[0] <= x <= letra[0] + letra[2] and letra[1] <= y <= letra[1] + letra[3]) and math.hypot(x - luna_en[0], y - luna_en[1]) > luna_en[2] + 4
    rng = random.Random(11); cw, ch = W // u, H // u; agua = 8; piso = ch - agua
    p = Pixeles(u); fondo = ["#150D2C", "#1B1138", "#231646", "#2F1C58", "#432368", "#5F2C74", "#823A7B"]
    cortes = [0, .30, .48, .62, .73, .82, .90, 1.0]
    for i, c in enumerate(fondo):
        a, b = round(cortes[i] * piso), round(cortes[i + 1] * piso); p.r(0, a, cw, b - a, c)
        if i:                                                   # borde tramado entre franjas
            for x in range(i % 2, cw, 2): p.r(x, a - 1, 1, 1, c)
    luna(p, *luna_en)
    estrellas = []
    for _ in range(int(cw * .34)):
        x, y = rng.randrange(cw), rng.randrange(2, int(piso * .60))
        if not libre(x, y): continue
        p.r(x, y, 1, 1, rng.choice(["#8E78D8", "#CDBDFF", "#6A53B4"]))
    while len(estrellas) < 7:
        x, y = rng.randrange(6, cw - 6), rng.randrange(3, int(piso * .52))
        if libre(x, y): estrellas.append((x, y))
    # cordillera
    alt = 0
    for x in range(cw):
        t = x / cw; h = 12 + 6 * math.sin(t * 9 + 1) + 4 * math.sin(t * 23) + 2.4 * math.sin(t * 57)
        h = round(h * piso / 82); p.r(x, piso - h, 1, h, "#2A1950")
        if h > 15 * piso / 82: p.r(x, piso - h, 1, 1 + (x % 3 == 0), "#8A6FC9")
    vent = columnas * 2 + 1; paso = (cw - 6) / 16
    for i, (reg, ing, pob) in enumerate(REGIONES):
        x = round(3 + i * paso + (paso - vent) / 2); h = round(ing / 802 * alto_max); y = piso - h
        mio = reg == "Biobío"
        p.r(x, y, vent, h, "#1A1036"); p.r(x, y, vent, 1, "#6E4FC2"); p.r(x + vent - 1, y + 1, 1, h - 1, "#100926")
        celdas = [(x + 1 + 2 * a, y + 2 + 2 * b) for b in range((h - 2) // 2) for a in range(columnas)]
        apag = set(rng.sample(range(len(celdas)), round(len(celdas) * pob / 100)))
        for k, (a, b) in enumerate(celdas):
            p.r(a, b, 1, 1, APAGADA if k in apag else (ROSA if mio else LUZ))
        rw = max(1, h // 9)
        for r in range(1, agua):                                # reflejo en el rio
            if rng.random() < .75: p.r(x + rng.randrange(0, 3), piso + r, vent - rng.randrange(1, 4), 1, "#33205F" if not mio else "#5A2B66")
    base = Pixeles(u); base.r(0, piso, cw, agua, "#1D1240"); base.r(0, piso, cw, 1, "#4B3189")
    for r in range(2, agua, 2):
        for x in range(r, cw, 13): base.r(x + rng.randrange(6), piso + r, rng.randrange(2, 6), 1, "#2C1B59")
    reflejos = {c: p.d.pop(c) for c in ("#33205F", "#5A2B66") if c in p.d}
    s = abrir(W, H, "Constanza Luarte. Ingeniería Civil Industrial con foco en datos, BI e IA", "<style>@media(prefers-reduced-motion:no-preference){.e{animation:t 4s steps(3) infinite}}@keyframes t{50%{opacity:.15}}</style>")
    s += f'<clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath><g clip-path="url(#c)">' + p.svg() + base.svg()
    s += "".join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in reflejos.items())
    for k, (x, y) in enumerate(estrellas):
        s += f'<path class="e" style="animation-delay:{-k*.7:.1f}s" fill="#FFF3D6" d="M{(x)*u} {(y-1)*u}h{u}v{u}h{u}v{u}h{-u}v{u}h{-u}v{-u}h{-u}v{-u}h{u}z"/>'
    return s

def guardar(nombre, s): (SALIDA / nombre).write_text(s, encoding="utf-8")

def hacer_banners():
    s = banner(1280, 460, 5, 5, (226, 21, 12), 42, (8, 8, 208, 34))
    s += PIX.trazo("Constanza Luarte", 58, 136, 158, CLARO) + T5.trazo("Ingeniería Civil Industrial con foco en datos, BI e IA", 62, 190, 33, "#D9CBFF")
    guardar("banner.svg", s + "</g></svg>")
    s = banner(720, 620, 5, 3, (120, 47, 11), 46, (5, 5, 122, 60))
    s += PIX.trazo("Constanza", 38, 124, 158, CLARO) + PIX.trazo("Luarte", 38, 220, 158, CLARO)
    s += T5.trazo("Ingeniería Civil Industrial", 42, 272, 36, "#D9CBFF") + T5.trazo("con foco en datos, BI e IA", 42, 316, 36, "#D9CBFF")
    guardar("banner-celular.svg", s + "</g></svg>")

# ---------------------------------------------------------------- escenas de las tarjetas
AN, AL = 276, 141
def cielo(p, w, h, semilla, sin=None, colores=("#1B1138", "#261849", "#37205F", "#4D2870")):
    rng = random.Random(semilla); n = len(colores)
    for i, c in enumerate(colores):
        a = round(h * i / n); p.r(0, a, w, round(h * (i + 1) / n) - a, c)
        if i:
            for x in range(i % 2, w, 2): p.r(x, a - 1, 1, 1, c)
    for _ in range(w // 4):
        x, y, tono = rng.randrange(w), rng.randrange(1, int(h * .7)), rng.choice(["#8E78D8", "#CDBDFF", "#6A53B4"])
        if not (sin and sin[0] <= x <= sin[2] and sin[1] <= y <= sin[3]): p.r(x, y, 1, 1, tono)

def escena_simu():
    """Alguien busca su carrera con un telescopio y encuentra un birrete en las estrellas."""
    p = Pixeles(3); w, h = 92, 47; cielo(p, w, h, 4, (32, 3, 82, 31))
    A, B, C, D = (37, 14), (57, 6), (77, 14), (57, 22); E, F, G, I = (45, 18), (45, 28), (69, 28), (69, 18); J = (77, 27)
    def linea(a, b):
        n = max(abs(a[0] - b[0]), abs(a[1] - b[1]))
        for k in range(2, n - 1, 3): p.r(round(a[0] + (b[0] - a[0]) * k / n), round(a[1] + (b[1] - a[1]) * k / n), 1, 1, "#BBA3FF")
    for a, b in ((A, B), (B, C), (C, D), (D, A), (E, F), (F, G), (G, I), (C, J)): linea(a, b)
    for x, y in (A, B, C, D, F, G, J): p.r(x - 1, y, 3, 1, LUZ); p.r(x, y - 1, 1, 3, LUZ); p.r(x, y, 1, 1, "#FFFFFF")
    for x in range(w):
        t = 13 if x < 24 else round(8 + 5 * math.cos((x - 24) / 14) + math.sin(x / 5)); p.r(x, h - t, 1, t, "#140C2B"); p.r(x, h - t, 1, 1, "#5B3FA8")
    p.dibujo(4, 21, ["...HHHH..............", "..HHHHHS.............", "..HHHSSS.......MM....", "..HHSSSS....MMMMM....", "..HH.SS..MMMMMM......", "..H.TTTSSMMM.........",
                     "....TTTTS..K.........", "....TTT....KK........", "....TTT...K.K........", "....PPP...K..K.......", "....P.P..K...K.......", "....P.P..K....K......", "....Z.Z..K....K......"],
             {"H": "#A8558C", "S": "#F6C39B", "T": ROSA, "P": "#8E63E8", "Z": CLARO, "M": "#E4D9FF", "K": "#9C86E0"})
    return p.svg()

def escena_casen():
    """Chile acostado, de norte a sur, pintado por ingreso per capita del hogar."""
    p = Pixeles(2); w, h = 138, 71; mapa = json.loads((AQUI / "chile.json").read_text())
    p.r(0, 0, w, h, "#1B1138"); rng = random.Random(3)
    for _ in range(46): p.r(rng.randrange(w - 5), rng.randrange(h), rng.randrange(2, 5), 1, "#291A50")
    esc = ["#7A4BDD", "#A34FC4", "#CF5AA6", "#F0748B", "#FF9F7D", LUZ]; v = {c: r[1] for c, r in zip(CODIGO, REGIONES)}
    orden = sorted(v, key=v.get); tono = {c: esc[min(5, int(i / 16 * 6))] for i, c in enumerate(orden)}
    y0 = (h - len(mapa)) // 2
    for j, fila in enumerate(mapa):
        i = 0
        while i < len(fila):
            k = i
            while k < len(fila) and fila[k] == fila[i]: k += 1
            if fila[i]: p.r(5 + i, y0 + j, k - i, 1, tono[fila[i]])
            i = k
    return p.svg()

def escena_apptivate():
    """Treinta y un dias de reto en el cielo y alguien que sale a correr."""
    p = Pixeles(3); w, h = 92, 47; cielo(p, w, h, 9, (6, 3, 40, 31))
    luna(p, 80, 9, 5)
    for k in range(31):
        c, f = k // 5, k % 5; p.r(8 + c * 5, 5 + f * 5, 4, 4, ["#7A4BDD", "#CF5AA6", LUZ][(k * 7 + k // 3) % 3])
    for x in range(w):
        t = round(12 + 3 * math.sin(x / 13)); p.r(x, h - t, 1, t, "#2A1950")
    p.r(0, h - 7, w, 7, "#140C2B"); p.r(0, h - 7, w, 1, "#5B3FA8")
    for x in range(3, w, 9): p.r(x, h - 3, 4, 1, "#5B3FA8")
    p.dibujo(52, 23, ["......HHHH......", ".....HHHHHS.....", "..HHHHHSSSS.....", ".HH...HSSS......", ".......SS.......", ".....TTTTT......", "...SSTTTTTSS....", "..SS.TTTT..SSS..", "..S..TTTT.......",
                      ".....TTTT.......", ".....PPPPP......", "....PPP.PPPP....", ".PPPPP....PPP...", "ZPP........PP...", "ZZ.........PP...", "...........ZZZZ."],
             {"H": "#A8558C", "S": "#F6C39B", "T": LUZ, "P": ROSA, "Z": CLARO})
    return p.svg()

PROYECTOS = [
    dict(archivo="apptivate", nombre="Apptivate", escena=escena_apptivate, boton="Conocer la app",
         texto="App para sostener el hábito de ejercicio. Creé sus rutinas, analizo los datos y usaré machine learning para diseñar intervenciones.",
         etiquetas=[["Python", "SQL", "R"], ["Análisis factorial"]]),
    dict(archivo="simu", nombre="SIMU", escena=escena_simu, boton="Ver proyecto",
         texto="Recomienda carreras según tus puntajes e intereses. Limpié los datos, diseñé la interfaz y entrené los primeros modelos.",
         etiquetas=[["Python", "pandas", "Streamlit"], ["scikit-learn", "NLP"]]),
    dict(archivo="brechas", nombre="Brechas en Chile", escena=escena_casen, boton="Ver proyecto",
         texto="Dashboard en dupla sobre ingreso, pobreza y empleo por región. Preparé los datos, los gráficos y el análisis espacial.",
         etiquetas=[["Python", "pandas", "Plotly"], ["Streamlit", "Índice de Moran"]]),
]
ALTO = 398

def tarjeta(q):
    s = abrir(AN, ALTO, f'{q["nombre"]}. {q["texto"]}')
    s += (f'<clipPath id="c"><rect x="1" y="1" width="{AN-2}" height="{ALTO-2}" rx="12"/></clipPath><rect x="1" y="1" width="{AN-2}" height="{ALTO-2}" rx="12" fill="{PANEL}"/>'
          f'<g clip-path="url(#c)">{q["escena"]()}<path fill="#4B3189" d="M0 {AL}h{AN}v2H0z"/></g><rect x="1" y="1" width="{AN-2}" height="{ALTO-2}" rx="12" fill="none" stroke="#5B3FA8" stroke-width="1.5"/>')
    s += PIX.trazo(q["nombre"], 18, 181, 37, CLARO); y = 206
    for l in T4.lineas(q["texto"], 13.6, AN - 36): s += T4.trazo(l, 18, y, 13.6, "#D6CBEF"); y += 19.5
    assert y <= 286, (q["nombre"], y)
    for n, fila in enumerate(q["etiquetas"]):
        x, yy = 18, 281.5 + 30 * n
        for e in fila:
            a = T5.ancho(e, 11.8) + 18
            s += f'<rect x="{x:.1f}" y="{yy}" width="{a:.1f}" height="23" rx="4" fill="none" stroke="#7F63D2"/>' + T5.trazo(e, x + 9, yy + 15.7, 11.8, LILA); x += a + 7
        assert x < AN - 8, q["nombre"]
    t = q["boton"]; s += f'<rect x="18" y="346" width="{AN-36}" height="34" rx="6" fill="{VIOLETA}"/>' + T6.trazo(t, (AN - T6.ancho(t, 14)) / 2, 368, 14, "#FFFFFF")
    guardar(f'proyecto-{q["archivo"]}.svg', s + "</svg>")

HERRAMIENTAS = ["Python", "SQL", "R", "pandas", "scikit-learn", "Power BI", "Excel", "Streamlit", "FastAPI", "Git", "IA generativa"]
def pildora(texto, archivo, s=15, alto=34, fondo=PANEL, borde="#5B3FA8", color=CLARO, f=None, aire=14):
    f = f or T5; a = round(f.ancho(texto, s) + 2 * aire)
    guardar(archivo, abrir(a, alto, texto) + f'<rect x=".75" y=".75" width="{a-1.5}" height="{alto-1.5}" rx="6" fill="{fondo}" stroke="{borde}" stroke-width="1.5"/>' + f.trazo(texto, aire, alto / 2 + s * .355, s, color) + "</svg>")
    return a

if __name__ == "__main__":
    SALIDA.mkdir(exist_ok=True); hacer_banners()
    for q in PROYECTOS: tarjeta(q)
    for h in HERRAMIENTAS: pildora(h, f'h-{h.lower().replace(" ", "-")}.svg')
    pildora("Conversemos en LinkedIn", "linkedin.svg", 17, 44, VIOLETA, VIOLETA, "#FFFFFF", T6, 22)
    print(sum(f.stat().st_size for f in SALIDA.iterdir()) // 1024, "KB en", len(list(SALIDA.iterdir())), "archivos")
