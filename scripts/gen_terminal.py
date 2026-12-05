#!/usr/bin/env python3
"""Génère assets/terminal.svg : une fenêtre de terminal qui s'écrit toute seule.

Modifie SESSION ci-dessous puis lance :  python3 scripts/gen_terminal.py
"""
from pathlib import Path
from xml.sax.saxutils import escape

# ── Palette ────────────────────────────────────────────────────────────────
CYAN, VIOLET, RED = "#00e5ff", "#b026ff", "#ff2a55"
TEXT, DIM, GREEN = "#e6fbff", "#8a8fa8", "#39ff88"

PROMPT = [("cyberone", CYAN), ("@", DIM), ("sec", VIOLET), (":~$ ", DIM)]

# ── Contenu ────────────────────────────────────────────────────────────────
# ("cmd", "texte")              -> ligne de commande tapée caractère par caractère
# ("out", [(texte, couleur)])   -> sortie affichée d'un coup
SESSION = [
    ("cmd", "whoami"),
    ("out", [("CyberOneFR", TEXT), (" — cybersecurity student & CTF player", DIM)]),
    ("cmd", "cat focus.txt"),
    ("out", [("[+] ", CYAN), ("Offensive security & pentest", TEXT)]),
    ("out", [("[+] ", CYAN), ("Reverse engineering & binary exploitation", TEXT)]),
    ("out", [("[+] ", CYAN), ("Linux internals & system hardening", TEXT)]),
    ("cmd", "./status --now"),
    ("out", [("[*] ", VIOLET), ("learning  ", DIM), ("heap exploitation, AD attacks", TEXT)]),
    ("out", [("[!] ", RED), ("open to  ", DIM), ("internships · CTF teams · collabs", TEXT)]),
]

# ── Mise en page ───────────────────────────────────────────────────────────
W = 850
FONT = 14
CHAR_W = 8.4          # largeur forcée d'un caractère (textLength) -> pas exact
LINE_H = 23
PAD_X, TOP = 26, 66
TYPE_SPEED = 0.07     # s par caractère
PAUSE_CMD = 0.35      # pause avant de taper une commande
PAUSE_OUT = 0.12      # délai entre lignes de sortie

H = TOP + LINE_H * (len(SESSION) + 1) + 4


def text_el(segments, y, extra=""):
    plain = "".join(t for t, _ in segments)
    spans = "".join(f'<tspan fill="{c}">{escape(t)}</tspan>' for t, c in segments)
    return (f'<text x="{PAD_X}" y="{y}" textLength="{len(plain) * CHAR_W:.1f}" '
            f'lengthAdjust="spacingAndGlyphs" xml:space="preserve"{extra}>{spans}</text>'), plain


def build():
    t = 0.5
    defs, body = [], []
    prompt_len = sum(len(s) for s, _ in PROMPT)

    for i, (kind, content) in enumerate(SESSION):
        y = TOP + i * LINE_H
        cid = f"l{i}"
        if kind == "cmd":
            t += PAUSE_CMD
            segs = PROMPT + [(content, TEXT)]
            widths = [(prompt_len + k) * CHAR_W + 4 for k in range(len(content) + 1)]
            dur = TYPE_SPEED * (len(content) + 1)
            values = ";".join(f"{w:.1f}" for w in widths)
            defs.append(
                f'<clipPath id="{cid}"><rect x="{PAD_X - 2}" y="{y - FONT}" width="0" height="{LINE_H}">'
                f'<animate attributeName="width" values="{values}" begin="{t:.2f}s" dur="{dur:.2f}s" '
                f'calcMode="discrete" fill="freeze"/></rect></clipPath>'
            )
            t += dur
        else:
            t += PAUSE_OUT
            segs = content
            defs.append(
                f'<clipPath id="{cid}"><rect x="{PAD_X - 2}" y="{y - FONT}" width="0" height="{LINE_H}">'
                f'<set attributeName="width" to="{W}" begin="{t:.2f}s" fill="freeze"/></rect></clipPath>'
            )
        el, _ = text_el(segs, y, f' clip-path="url(#{cid})"')
        body.append(el)

    # Dernière ligne : prompt + curseur clignotant
    y = TOP + len(SESSION) * LINE_H
    t += PAUSE_CMD
    el, _ = text_el(PROMPT, y, ' opacity="0"')
    el = el.replace('opacity="0">', f'opacity="0"><set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/>', 1)
    body.append(el)
    cx = PAD_X + prompt_len * CHAR_W + 1
    body.append(
        f'<rect x="{cx:.1f}" y="{y - FONT + 2}" width="{CHAR_W:.1f}" height="{FONT + 2}" fill="{CYAN}" opacity="0">'
        f'<animate attributeName="opacity" values="1;0" dur="1s" begin="{t:.2f}s" '
        f'repeatCount="indefinite" calcMode="discrete"/></rect>'
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="terminal: whoami">
  <defs>
    <style>
      text {{ font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', Consolas, 'DejaVu Sans Mono', monospace; font-size: {FONT}px; }}
      .title {{ font-size: 12px; fill: {DIM}; letter-spacing: 1px; }}
    </style>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{RED}"/>
    </linearGradient>
    <pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="2" fill="#000" opacity=".22"/>
    </pattern>
    {"".join(defs)}
  </defs>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="#0a0a10" stroke="url(#edge)" stroke-opacity=".45"/>
  <path d="M1 34H{W - 1}" stroke="#1d1d2b"/>
  <rect x="1" y="1" width="{W - 2}" height="33" rx="9" fill="#0e0e17"/>
  <circle cx="22" cy="17.5" r="5.5" fill="{RED}"/>
  <circle cx="41" cy="17.5" r="5.5" fill="{VIOLET}"/>
  <circle cx="60" cy="17.5" r="5.5" fill="{CYAN}"/>
  <text class="title" x="{W / 2}" y="22" text-anchor="middle">cyberone@sec: ~ — zsh</text>
  {chr(10).join("  " + b for b in body)}
  <rect x="1" y="35" width="{W - 2}" height="{H - 36}" rx="9" fill="url(#scanlines)" pointer-events="none"/>
</svg>
'''


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets" / "terminal.svg"
    out.write_text(build(), encoding="utf-8")
    print(f"wrote {out}")
