#!/usr/bin/env python3
"""Génère assets/profile.svg : tout le profil en une seule image, sur un fond commun.

    python3 scripts/build.py

Règles de DA : formes anguleuses, couleurs pleines, aucun flou, aucune transparence.
Le logotype est dessiné en polygones : il ne dépend d'aucune police installée.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

# ── Palette (opaque uniquement) ────────────────────────────────────────────
BG, PANEL, LINE = "#050507", "#0a0a0e", "#1a1b23"
CANVAS, GRID, GRID2 = "#08080b", "#0d0e13", "#191a22"  # fond général
DIM, TXT = "#4c5062", "#c3c7d1"
RED, BLUE = "#a3223a", "#2a4a96"   # rouge sombre = offensif, bleu profond = reverse
NEUT = "#5b6072"                   # accent neutre = commun aux deux
TINT = {RED: "#c4495d", BLUE: "#5b79c2"}  # mêmes teintes, éclaircies pour le texte
MONO = "'JetBrains Mono','Fira Code','Cascadia Code',Consolas,'DejaVu Sans Mono',monospace"


def d(*polys):
    """Polygones -> attribut d (evenodd pour les trous)."""
    return " ".join("M" + " L".join(f"{x:g},{y:g}" for x, y in p) + "Z" for p in polys)


def pts(p):
    return " ".join(f"{x:g},{y:g}" for x, y in p)


def svg(w, h, body, label, style=""):
    """Un bloc : dimensions + contenu. Assemblé ensuite par profile()."""
    return {"w": w, "h": h, "body": body, "label": label, "style": style}


# ── Logotype : glyphes 56×80, trait 14 ─────────────────────────────────────
GLYPHS = {
    "C": [[(14, 0), (56, 0), (56, 14), (20, 14), (14, 20), (14, 66), (56, 66), (42, 80), (0, 80), (0, 14)]],
    "Y": [[(0, 0), (14, 0), (28, 22), (42, 0), (56, 0), (35, 34), (35, 80), (21, 80), (21, 34)]],
    "B": [[(0, 0), (44, 0), (56, 12), (56, 34), (50, 40), (56, 46), (56, 68), (44, 80), (0, 80)],
          [(14, 14), (42, 14), (42, 33), (14, 33)], [(14, 47), (42, 47), (42, 66), (14, 66)]],
    "E": [[(14, 0), (56, 0), (56, 14), (20, 14), (14, 20), (14, 33), (48, 33), (40, 47), (14, 47),
           (14, 66), (56, 66), (42, 80), (0, 80), (0, 14)]],
    "R": [[(0, 0), (44, 0), (56, 12), (56, 47), (38, 47), (56, 80), (42, 80), (24, 47), (14, 47),
           (14, 80), (0, 80)], [(14, 14), (42, 14), (42, 33), (14, 33)]],
    "O": [[(14, 0), (56, 0), (56, 66), (42, 80), (0, 80), (0, 14)],
          [(20, 14), (42, 14), (42, 60), (36, 66), (14, 66), (14, 20)]],
    "N": [[(0, 14), (14, 0), (42, 46), (42, 0), (56, 0), (56, 66), (42, 80), (14, 34), (14, 80), (0, 80)]],
}
GW, GH, GAP = 56, 80, 12


def wordmark(word):
    polys = []
    for i, ch in enumerate(word):
        dx = i * (GW + GAP)
        polys += [[(x + dx, y) for x, y in p] for p in GLYPHS[ch]]
    return d(*polys), len(word) * (GW + GAP) - GAP


# ── Bannière ───────────────────────────────────────────────────────────────
def banner():
    W, H = 850, 270
    path, ww = wordmark("CYBERONE")
    X, Y = 64, 62

    # règle graduée en bas
    ruler = [f'<path d="M{X},232 H794" stroke="{LINE}"/>']
    for i, x in enumerate(range(X, 795, 16)):
        big = i % 4 == 0
        ruler.append(f'<path d="M{x},232 V{232 - (9 if big else 4)}" stroke="{DIM if big else LINE}"/>')
        if big:
            ruler.append(f'<text x="{x + 3}" y="246" font-size="9" fill="{DIM}">0x{(x - X) * 4:03X}</text>')

    # réticule (droite)
    cx, cy = 742, 104
    reticle = f'''
  <polygon points="{pts([(cx, cy - 40), (cx + 40, cy), (cx, cy + 40), (cx - 40, cy)])}" fill="none" stroke="{BLUE}" stroke-width="2"/>
  <polygon points="{pts([(cx, cy - 9), (cx + 9, cy), (cx, cy + 9), (cx - 9, cy)])}" fill="{RED}"/>
  <path d="M{cx - 62},{cy} H{cx - 18} M{cx + 18},{cy} H{cx + 62} M{cx},{cy - 62} V{cy - 18} M{cx},{cy + 18} V{cy + 62}" stroke="{TXT}" stroke-width="1.5"/>
  <path d="M{cx - 62},{cy - 5} V{cy + 5} M{cx + 62},{cy - 5} V{cy + 5} M{cx - 5},{cy - 62} H{cx + 5} M{cx - 5},{cy + 62} H{cx + 5}" stroke="{TXT}" stroke-width="1.5"/>
  <text x="{cx + 8}" y="{cy + 58}" font-size="9" fill="{DIM}">X{cx:04d} Y{cy:04d}</text>'''

    # bande de glitch : coupe nette, décalage horizontal, aucune transparence
    def band(cid, y0, h, cls):
        return f'''
  <clipPath id="{cid}"><rect x="0" y="{Y + y0}" width="{W}" height="{h}"/></clipPath>
  <g clip-path="url(#{cid})"><g class="{cls}">
    <rect x="-40" y="{Y + y0}" width="{W + 80}" height="{h}" fill="{BG}"/>
    <path transform="translate({X + 5},{Y + 5})" d="{path}" fill="{BLUE}" fill-rule="evenodd"/>
    <path transform="translate({X},{Y})" d="{path}" fill="{TXT}" fill-rule="evenodd"/>
  </g></g>'''

    fr_x = X + ww + 16
    tag = "OFFENSIVE SECURITY", "REVERSE ENGINEERING", "BINARY EXPLOITATION"
    sep = f'<tspan fill="{RED}">  /  </tspan>'
    tagline = sep.join(f'<tspan fill="{TXT}">{t}</tspan>' for t in tag)

    style = """
.ga{visibility:hidden;animation:ga 7s infinite steps(1)}
.gb{visibility:hidden;animation:gb 7s infinite steps(1)}
@keyframes ga{0%,90%{visibility:hidden}91%{visibility:visible;transform:translateX(-12px)}92.5%{transform:translateX(9px)}94%,100%{visibility:hidden}}
@keyframes gb{0%,91.5%{visibility:hidden}92%{visibility:visible;transform:translateX(14px)}93.5%{transform:translateX(-6px)}94.5%,100%{visibility:hidden}}
.bk{animation:bk 1.4s infinite steps(1)}@keyframes bk{50%{visibility:hidden}}"""

    body = f'''<polygon points="{pts([(0, 0), (W - 26, 0), (W, 26), (W, H), (26, H), (0, H - 26)])}" fill="{BG}" stroke="{LINE}"/>
  <text x="{X}" y="34" font-size="10" fill="{DIM}" letter-spacing="2">// PROFILE.README</text>
  <rect class="bk" x="{X - 14}" y="27" width="7" height="7" fill="{RED}"/>
  <text x="794" y="34" font-size="10" fill="{DIM}" letter-spacing="2" text-anchor="end">BUILD 2026.12</text>
  <path d="M{X - 18},{Y} H{X - 10} M{X - 14},{Y} V{Y + GH} M{X - 18},{Y + GH} H{X - 10}" stroke="{DIM}"/>
  <text x="{X - 24}" y="{Y + 44}" font-size="9" fill="{DIM}" text-anchor="end">80</text>
  <path transform="translate({X + 5},{Y + 5})" d="{path}" fill="{RED}" fill-rule="evenodd"/>
  <path transform="translate({X},{Y})" d="{path}" fill="{TXT}" fill-rule="evenodd"/>
  <polygon points="{pts([(fr_x, Y), (fr_x + 34, Y), (fr_x + 34, Y + 16), (fr_x + 28, Y + 22), (fr_x, Y + 22)])}" fill="{RED}"/>
  <text x="{fr_x + 16}" y="{Y + 16}" font-size="12" font-weight="700" fill="{TXT}" text-anchor="middle">FR</text>
  {band("c1", 14, 12, "ga")}
  {band("c2", 52, 9, "gb")}
  <text x="{X}" y="188" font-size="13" letter-spacing="2.5" font-weight="700">{tagline}</text>
  {reticle}
  {"".join(ruler)}'''
    return svg(W, H, body, "CyberOne — offensive security, reverse engineering, binary exploitation", style)


# ── En-têtes de section ────────────────────────────────────────────────────
def header(num, title):
    W, H = 850, 48
    tx = 64
    line_x = tx + len(title) * 15 + 18
    ticks = "".join(f'<path d="M{x},20 V28" stroke="{LINE}"/>' for x in range(line_x + 32, 820, 32))
    body = f'''<polygon points="0,8 50,8 42,40 0,40" fill="{RED}"/>
  <text x="21" y="30" font-size="15" font-weight="700" fill="{TXT}" text-anchor="middle">{num}</text>
  <text x="{tx}" y="31" font-size="18" font-weight="700" fill="{TXT}" letter-spacing="4">{title}</text>
  <path d="M{line_x},24 H826" stroke="{LINE}"/>{ticks}
  <polygon points="830,17 846,24 830,31" fill="{BLUE}"/>'''
    return svg(W, H, body, f"{num} {title}")


# ── Focus : offensif ∩ reverse = binary exploitation ───────────────────────
OFFENSIVE_TARGETS = [
    ("ESCALATE", ["Privesc", "Kernel", "Sandbox escape"]),
    ("MEMORY", ["Stack", "Heap"]),
    ("TECHNIQUE", ["ROP", "BROP", "Race condition"]),
    ("CRAFT", ["Manual shellcoding"]),
]
REVERSE_TARGETS = [
    ("FORMAT", ["ELF", "PE", "APK"]),
    ("ARCH", ["x86-64", "ARM", "MIPS"]),
    ("ENGINE", ["Unity Mono", "Unity IL2CPP", "Godot"]),
]


def focus():
    rows = max(len(OFFENSIVE_TARGETS), len(REVERSE_TARGETS))
    PH = 64 + rows * 30 + 14
    W, H = 850, PH + 26
    L, R = (0, 413), (437, 850)

    def targets(x0, groups, color):
        out = []
        for r, (label, items) in enumerate(groups):
            y = 64 + r * 30
            out.append(f'<text x="{x0 + 26}" y="{y + 16}" font-size="10" fill="{DIM}" letter-spacing="2">{label}</text>')
            x = x0 + 104
            for it in items:
                w = round(len(it) * 7.6 + 22)
                shape = [(x, y), (x + w - 7, y), (x + w, y + 7), (x + w, y + 23), (x + 7, y + 23), (x, y + 16)]
                out.append(f'<polygon points="{pts(shape)}" fill="{BG}" stroke="{LINE}"/>')
                out.append(f'<polygon points="{pts([(x, y), (x + 4, y), (x + 4, y + 20), (x, y + 16)])}" fill="{color}"/>')
                out.append(f'<text x="{x + 13}" y="{y + 16}" font-size="12" font-weight="700" fill="{TXT}">{it}</text>')
                x += w + 8
        return "\n  ".join(out)

    def panel(x0, x1, color, name, idx, groups, chamfer_left):
        if chamfer_left:
            shape = [(x0 + 18, 0), (x1, 0), (x1, PH), (x0, PH), (x0, 18)]
            bar = [(x0 + 18, 0), (x1, 0), (x1, 5), (x0 + 13, 5)]
        else:
            shape = [(x0, 0), (x1, 0), (x1, PH - 18), (x1 - 18, PH), (x0, PH)]
            bar = [(x0, 0), (x1, 0), (x1, 5), (x0, 5)]
        return f'''<polygon points="{pts(shape)}" fill="{PANEL}" stroke="{LINE}"/>
  <polygon points="{pts(bar)}" fill="{color}"/>
  <text x="{x0 + 26}" y="38" font-size="13" font-weight="700" fill="{TINT[color]}" letter-spacing="3">{name}</text>
  <text x="{x1 - 22}" y="38" font-size="10" fill="{DIM}" text-anchor="end">{idx}</text>
  <path d="M{x0 + 26},52 H{x1 - 22}" stroke="{LINE}"/>
  {targets(x0, groups, color)}'''

    by = PH - 16
    left = [(272, by), (434, by), (416, by + 38), (260, by + 38)]
    right = [(434, by), (590, by), (578, by + 38), (416, by + 38)]
    body = f'''{panel(*L, RED, "OFFENSIVE", "0x01", OFFENSIVE_TARGETS, True)}
  {panel(*R, BLUE, "REVERSE", "0x02", REVERSE_TARGETS, False)}
  <polygon points="{pts(left)}" fill="{RED}"/>
  <polygon points="{pts(right)}" fill="{BLUE}"/>
  <text x="425" y="{by + 24}" font-size="15" font-weight="700" fill="{TXT}" text-anchor="middle" letter-spacing="3">BINARY EXPLOITATION</text>'''
    return svg(W, H, body, focus_alt())


def focus_alt():
    fmt = lambda g: "; ".join(f"{k}: {', '.join(v)}" for k, v in g)
    return f"Focus: Offensive ({fmt(OFFENSIVE_TARGETS)}), Reverse ({fmt(REVERSE_TARGETS)}), both: binary exploitation"


# ── Loadout ────────────────────────────────────────────────────────────────
# Couleurs : bleu = reverse, rouge = offensif, neutre = commun (même logique que FOCUS)
LOADOUT = [
    ("LANG", NEUT, ["C", "C++", "Python", "Bash", "Perl"]),
    ("DEBUG", BLUE, ["GDB", "Ghidra"]),
    ("DECOMP", BLUE, ["jadx", "ilspycmd", "unluac", "unpyc"]),
    ("EXPLOIT", RED, ["pwntools", "ROPgadget", "Z3"]),
    ("ENV", NEUT, ["Linux"]),
]


def loadout_alt():
    return "Loadout: " + "; ".join(f"{g}: {', '.join(i)}" for g, _, i in LOADOUT)


def loadout():
    W, ROW = 850, 46
    H = ROW * len(LOADOUT) - 8
    out = []
    for r, (group, color, items) in enumerate(LOADOUT):
        y = r * ROW
        out.append(f'<text x="0" y="{y + 24}" font-size="11" fill="{DIM}" letter-spacing="2">{group}</text>')
        out.append(f'<path d="M82,{y + 19} H90" stroke="{LINE}"/>')
        x = 96
        for it in items:
            w = len(it) * 9 + 44
            shape = [(x, y), (x + w - 10, y), (x + w, y + 10), (x + w, y + 38), (x + 10, y + 38), (x, y + 28)]
            out.append(f'<polygon points="{pts(shape)}" fill="{PANEL}" stroke="{LINE}"/>')
            out.append(f'<polygon points="{pts([(x, y), (x + 8, y), (x + 8, y + 36), (x, y + 28)])}" fill="{color}"/>')
            out.append(f'<text x="{x + 22}" y="{y + 24}" font-size="15" font-weight="700" fill="{TXT}">{it}</text>')
            x += w + 10
    return svg(W, H, "\n  ".join(out), loadout_alt())


# ── Bouton Root-Me ─────────────────────────────────────────────────────────
def rootme():
    W, H = 360, 56
    body = f'''<polygon points="{pts([(0, 0), (W - 16, 0), (W, 16), (W, H), (16, H), (0, H - 16)])}" fill="{PANEL}" stroke="{LINE}"/>
  <polygon points="0,0 56,0 56,{H} 16,{H} 0,{H - 16}" fill="{RED}"/>
  <polygon points="22,18 38,28 22,38" fill="{TXT}"/>
  <text x="74" y="25" font-size="10" fill="{DIM}" letter-spacing="2">ROOT-ME</text>
  <text x="74" y="43" font-size="15" font-weight="700" fill="{TXT}">root-me.org/CyberOne</text>
  <path d="M{W - 16},0 L{W},16" stroke="{BLUE}" stroke-width="3"/>'''
    return svg(W, H, body, "Root-Me: CyberOne")


# ── Assemblage ─────────────────────────────────────────────────────────────
INTRO = [
    "I read binaries instruction by instruction, following the execution flow",
    "the way a symbolic execution engine would — every path, every constraint —",
    "until I know exactly where it breaks.",
]


def intro():
    W, H = 850, 26 * len(INTRO) - 4
    lines = "".join(f'<text x="24" y="{16 + i * 26}" font-size="15" fill="{TXT}">{t}</text>' for i, t in enumerate(INTRO))
    body = f'''<polygon points="0,0 4,0 4,{H} 0,{H - 4}" fill="{RED}"/>{lines}'''
    return svg(W, H, body, " ".join(INTRO))


def background(W, H, marks):
    """Fond : grille fine, croix de repère, rails gradués, hachures, cadre biseauté."""
    c = 28  # biseau du cadre
    frame = [(0, 0), (W - c, 0), (W, c), (W, H), (c, H), (0, H - c)]
    hatch_tr = [(W - 220, 0), (W - c, 0), (W, c), (W, 120)]
    hatch_bl = [(0, H - 64), (0, H - c), (c, H), (110, H)]
    rail = []
    for y in range(48, H - 40, 12):
        big = (y - 48) % 96 == 0
        rail.append(f'M14,{y} H{22 if big else 18} M{W - 14},{y} H{W - (22 if big else 18)}')
    labels = "".join(
        f'<polygon points="6,{y - 6} 14,{y} 6,{y + 6}" fill="{color}"/>'
        for y, n, color in marks)
    return f'''<defs>
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M24,0 H0 V24" fill="none" stroke="{GRID}"/>
    </pattern>
    <pattern id="cross" width="96" height="96" patternUnits="userSpaceOnUse">
      <path d="M0,-4 V4 M-4,0 H4 M96,-4 V4 M92,0 H100 M0,92 V100 M-4,96 H4 M96,92 V100 M92,96 H100" stroke="{GRID2}"/>
    </pattern>
    <pattern id="hatch" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="3" height="10" fill="{GRID2}"/>
    </pattern>
    <clipPath id="frame"><polygon points="{pts(frame)}"/></clipPath>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="{CANVAS}"/>
    <rect width="{W}" height="{H}" fill="url(#grid)"/>
    <rect width="{W}" height="{H}" fill="url(#cross)"/>
    <polygon points="{pts(hatch_tr)}" fill="url(#hatch)"/>
    <polygon points="{pts(hatch_bl)}" fill="url(#hatch)"/>
  </g>
  <polygon points="{pts(frame)}" fill="none" stroke="{LINE}" stroke-width="2"/>
  <polygon points="0,0 22,0 0,22" fill="{RED}"/>
  <polygon points="{W},{H} {W - 22},{H} {W},{H - 22}" fill="{BLUE}"/>
  <path d="M{W - c},0 L{W},{c}" stroke="{BLUE}" stroke-width="3"/>
  <path d="M0,{H - c} L{c},{H}" stroke="{RED}" stroke-width="3"/>
  <path d="M18,48 V{H - 40} M{W - 18},48 V{H - 40} {" ".join(rail)}" stroke="{LINE}"/>
  {labels}'''


def profile():
    PAD = 40
    # (bloc, espace avant, n° de section à repérer sur le rail)
    layout = [
        (banner(), 40, None),
        (intro(), 40, None),
        (header("01", "FOCUS"), 44, "01"),
        (focus(), 10, None),
        (header("02", "LOADOUT"), 40, "02"),
        (loadout(), 12, None),
        (header("03", "PLATFORM"), 40, "03"),
        (rootme(), 12, None),
    ]
    W = 850 + 2 * PAD
    y, placed, marks = 0, [], []
    for part, gap, mark in layout:
        y += gap
        placed.append((part, y))
        if mark:
            marks.append((y + 24, mark, RED if mark != "02" else BLUE))
        y += part["h"]
    H = y + 64

    eof = (f'<path d="M{W / 2 - 150},{H - 30} H{W / 2 - 90} M{W / 2 + 90},{H - 30} H{W / 2 + 150}" stroke="{LINE}"/>'
           f'<text x="{W / 2}" y="{H - 26}" font-size="10" fill="{DIM}" letter-spacing="3" text-anchor="middle">'
           f'EOF // 0x{H:04X}</text>')
    parts = "\n".join(f'<g transform="translate({PAD},{py})">{p["body"]}</g>' for p, py in placed)
    style = "".join(p["style"] for p, _ in placed)
    label = " | ".join(p["label"] for p, _ in placed)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'role="img" aria-label="{label}">\n<style>text{{font-family:{MONO}}}{style}</style>\n'
            f'{background(W, H, marks)}\n{parts}\n{eof}\n</svg>\n')


def alt():
    return "CyberOne — offensive security, reverse engineering, binary exploitation. " + " ".join(INTRO) + \
        f" {focus_alt()}. {loadout_alt()}. Platform: Root-Me (CyberOne)."


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    (OUT / "profile.svg").write_text(profile(), encoding="utf-8")
    print("wrote", OUT / "profile.svg")
