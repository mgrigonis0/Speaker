#!/usr/bin/env python3
"""Speaker mockup 02 in the Carbon theme v2 (mgrigonis0/Rshaper THEME.md), 2026-12-02.
Uses Rshaper's theme helpers (devices/rshaper/design/make_themes.py), as Pshaper's and Cshaper's images do.
   ACC=c47ad8 python3 make_mockup_02.py <rshaper>/devices/rshaper/design out.png
Accent orchid #c47ad8 (hue ~285, between Wanderer's violet and Fshaper's rose; 5.6:1 on the panel).

Layout (device 524 x 169, three panels, one 40 px grid, bottom rows aligned):
  LYRICS  the lyrics as typed (one line = one sung phrase), each with its syllables under it; the header counts
          syllables against the MIDI clip's notes. Render and Stop, the progress and what was rendered last.
  VOICE   the voice, deep <-> squeaky, as the main control; the live preview: the vowel it sustains while a knob
          is held, and whether the preview runs the full body or the light grid.
  BODY    the organs: larynx height, breath pressure, folds breathy <-> pressed; tongue hard <-> soft (the d65 body),
          jaw (closed <-> open, unfinished), vibrato.
"""
import math
import os
import sys

sys.path.insert(0, sys.argv[1])
import cairosvg  # noqa: E402
from make_themes import THEMES, Pic, S, Y, H, hx, MONO  # noqa: E402

TH = dict(THEMES["5_carbon"])
TH.update(dict(bg="#19181a", panel="#1f1f20", well="#100f11", grid="#1c1c1d", track="#4b4c4e", divider="#2e2e30",
               text="#efeeef", label="#b7b7b8", dim="#5e5f60", second="#cdcdcf"))   # THEME.md v2
ACC = tuple(int(os.environ.get("ACC", "c47ad8")[i:i + 2], 16) for i in (0, 2, 4))
W = 676
p = Pic(W, 169, TH, ACC)
t = p.t
mono = 'font-family="%s"' % MONO
lsp = 'letter-spacing="%.1f"' % (0.25 * S)
rgb = lambda h: tuple(int(h[k:k + 2], 16) for k in (1, 3, 5))
p.rect(0, 0, W, 169, t["bg"], t["radius"])

TOP1 = Y + 22             # the upper knob row
TOP2 = Y + 100            # the lower knob row (all panels)
DIV = Y + 95              # the divider above it
lab = rgb(t["label"])
tint = tuple(int(ACC[i] * 0.45 + lab[i] * 0.55) for i in range(3))   # THEME v2 display fills


def divider(x0, x1):
    p.rect(x0, DIV, x1 - x0, 0.8, t["divider"])


# ---------------------------------------------------------------- LYRICS
AX, AW = 4, 236
p.panel(AX, AW, "LYRICS", "13 syl &#183; 13 notes")
WX, WY, WW, WH = AX + 8, Y + 22, AW - 16, 68
p.rect(WX, WY, WW, WH, t["well"], 1)
lines = [("Give me a beautiful dragon", "give &#183; me &#183; a &#183; beau-ti-ful &#183; dra-gon", True),
         ("When alone is night", "when &#183; a-lone &#183; is &#183; night", False)]
for i, (txt, syl, done) in enumerate(lines):
    y0 = WY + 14 + i * 28
    p.text(WX + 7, y0, txt, 8.5, t["text"], "start", 500)
    p.text(WX + 7, y0 + 10, syl, 6.5, t["label"], "start", 500, mono)
    # rendered lines get a small accent mark at the left (what is already sung)
    if done:
        p.rect(WX + 2, y0 - 7, 1.6, 19, hx(ACC))
divider(AX + 8, AX + AW - 8)
# Render / Stop, side by side (layout rule 5), then the progress
bx = AX + 8
p.button(bx, TOP2 + 6, 52, 13, "Render", True)
p.button(bx + 56, TOP2 + 6, 52, 13, "Stop", False)
PX0, PX1 = bx + 116, AX + AW - 8
p.text(PX0, TOP2 + 10, "SINGING LINE 2 OF 2", 6.8, t["label"], "start", 600, lsp)
p.rect(PX0, TOP2 + 14, PX1 - PX0, 5, t["grid"])
p.add('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>'
      % (PX0 * S, (TOP2 + 14) * S, (PX1 - PX0) * 0.4 * S, 5 * S, hx(tint, 0.55)))
p.rect(PX0 + (PX1 - PX0) * 0.4 - 0.45, TOP2 + 14, 0.9, 5, hx(tint, 0.9))
p.text(PX1, TOP2 + 10, "40 %", 7.5, t["text"], "end", 500, mono)
# what the last render gave: the take, waiting in the device, playing with Live
p.text(AX + 8, TOP2 + 34, "TAKE", 6.8, t["label"], "start", 600, lsp)
p.text(AX + 8 + 30, TOP2 + 34, "line 1  4.1 s  rendered in 0:38", 7.5, t["text"], "start", 500, mono)
p.text(AX + 8, TOP2 + 48, "plays in time with Live  &#183;  drag to an audio track", 6.5, t["label"], "start", 500, mono)

# ---------------------------------------------------------------- VOICE
BX, BW = AX + AW + 4, 136
p.panel(BX, BW, "VOICE")
cy = Y + 56
# the block (dial 36, gap 7, text ~48) centred in the panel (layout rule 2)
bw = 36 + 7 + 48
cx = BX + (BW - bw) / 2 + 18
p.dial(cx, cy, 0.42, True, r=18)
x = cx + 18 + 7
p.text(x, cy - 5, "VOICE", 6.8, t["label"], "start", 600, lsp)
p.text(x, cy + 6, "baritone", 7.5, t["text"], "start", 500, mono)
p.text(x, cy + 16, "deep &#8596; high", 6.5, t["dim"], "start", 500, mono)
divider(BX + 8, BX + BW - 8)
# the live preview: which vowel it sustains while a knob is held
p.text(BX + BW / 2, TOP2 + 8, "PREVIEW", 6.8, t["label"], "middle", 600, lsp)
x0 = BX + 10
for i, (vl, on) in enumerate((("Ah", True), ("Eh", False), ("Ee", False), ("Oo", False))):
    p.button(x0 + i * 30, TOP2 + 14, 26, 13, vl, on)
p.text(BX + BW / 2, TOP2 + 42, "hold a knob to hear", 6.5, t["label"], "middle", 500, mono)
p.text(BX + BW / 2, TOP2 + 52, "full body", 6.5, t["label"], "middle", 500, mono)

# ---------------------------------------------------------------- BODY
CX, CW = BX + BW + 4, 136
p.panel(CX, CW, "BODY")
cols = [CX + 8 + 20 + 40 * i for i in range(3)]
p.knob(cols[0], TOP1, "Larynx", "&#8722;3 mm", 0.38, bipolar=True)
p.knob(cols[1], TOP1, "Breath", "medium", 0.5)
p.knob(cols[2], TOP1, "Folds", "breathy", 0.36, bipolar=True)
divider(CX + 8, CX + CW - 8)
p.knob(cols[0], TOP2, "Tongue", "hard", 0.3, bipolar=True)
p.knob(cols[1], TOP2, "Jaw", "half", 0.45)
p.knob(cols[2], TOP2, "Vibrato", "30 %", 0.3)


# ---------------------------------------------------------------- TRACT (display: the model's own side view)
import json
DX, DW = CX + CW + 4, 148
p.panel(DX, DW, "TRACT", "ah")
TX, TY, TW = DX + 8, Y + 22, DW - 16
TH_ = Y + H - 8 - TY
p.rect(TX, TY, TW, TH_, t["well"], 1)
fr = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tract_frames_01.json")))[os.environ.get("VOWEL", "ah")]
X0, X1, Y0, Y1 = -0.6, 10.6, -2.9, 8.1          # cm shown (back of the pharynx .. lips, larynx .. palate)
sc = min(TW / (X1 - X0), TH_ / (Y1 - Y0))
ox = TX + (TW - sc * (X1 - X0)) / 2
oy = TY + (TH_ - sc * (Y1 - Y0)) / 2
P = lambda x, y: (ox + (x - X0) * sc, oy + (Y1 - y) * sc)
def path(pts, close=False):
    q = [P(*a) for a in pts]
    return "M" + " L".join("%.1f %.1f" % (a * S, b * S) for a, b in q) + (" Z" if close else "")
for k in range(1, 4):                            # a barely visible 2 cm grid
    yy = oy + k * 2 * sc * 1.25
    p.rect(TX, yy, TW, 0.6, t["grid"])
outer, inner = fr["outer"], fr["inner"]
inc = fr["incisor"]
bottom = -2.7
# the airway, the tube the voice sings through: the device's moving shape (accent-tinted gradient, THEME v2)
air = outer + inner[::-1]
p.add('<defs><linearGradient id="ag" x1="0" y1="%.1f" x2="0" y2="%.1f" gradientUnits="userSpaceOnUse">'
      '<stop offset="0" stop-color="%s" stop-opacity="0.55"/><stop offset="1" stop-color="%s" stop-opacity="0.12"/>'
      '</linearGradient></defs>' % (TY * S, (TY + TH_) * S, hx(ACC), hx(ACC)))
p.add('<path d="%s" fill="url(#ag)" stroke="none"/>' % path(air, True))
# the tongue (accent line: it is what moves) and the palate / back wall (thin `second` line)
p.add('<path d="%s" fill="none" stroke="%s" stroke-width="%.1f" stroke-linejoin="round"/>' % (path(inner), hx(ACC), 1.3 * S))
p.add('<path d="%s" fill="none" stroke="%s" stroke-width="%.1f" stroke-linejoin="round"/>' % (path(outer), t["second"], 1.1 * S))
# the upper incisor
a_, b_ = P(inc[0] - 0.15, inc[1] + 0.9); c_, d_ = P(inc[0] + 0.15, inc[1])
p.add('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s"/>' % (a_ * S, b_ * S, (c_ - a_) * S, (d_ - b_) * S, 0.8 * S, t["second"]))
# the lips: the lip tube's opening (lip_h) in front of the incisors
lh, lt = fr["lip_h"], 1.47
for sgn in (1, -1):
    y0 = inc[1] - 0.25 + sgn * (lh / 2 + 0.25)
    a, b = P(inc[0] + 0.1, y0 + 0.25); c, d = P(inc[0] + 0.1 + lt, y0 - 0.25)
    p.add('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="none" stroke="%s" stroke-width="%.1f"/>'
          % (a * S, b * S, (c - a) * S, (d - b) * S, 2 * S, t["second"], 1.1 * S))
# the vocal folds at the bottom of the airway (accent ticks: they vibrate)
gx = (outer[-1][0] + inner[-1][0]) / 2
for dx in (-0.25, 0.25):
    a, b = P(gx + dx * 0.9, bottom + 0.3); c, d = P(gx + dx * 0.25, bottom + 0.3)
    p.add('<path d="M%.1f %.1f L%.1f %.1f" stroke="%s" stroke-width="%.1f"/>' % (a * S, b * S, c * S, d * S, hx(ACC), 1.4 * S))
p.text(TX + TW - 5, TY + TH_ - 6, "larynx &#8722;3 mm", 6.5, t["label"], "end", 500, mono)

assert abs(DX + DW + 4 - W) < 0.01, (DX + DW + 4, W)
cairosvg.svg2png(bytestring=p.svg().encode(), write_to=sys.argv[2])
print("wrote", sys.argv[2])
