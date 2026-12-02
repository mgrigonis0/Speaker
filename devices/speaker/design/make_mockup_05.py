#!/usr/bin/env python3
"""Speaker mockup 05 in the Carbon theme v2 (mgrigonis0/Rshaper THEME.md), 2026-12-02.
Uses Rshaper's theme helpers (devices/rshaper/design/make_themes.py), as Pshaper's and Cshaper's images do.
   ACC=c47ad8 python3 make_mockup_05.py <rshaper>/devices/rshaper/design out.png
Accent ivory #d8c9a8 (user 05:50; 10:1 on the panel; clear of every accent in use).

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
ACC = tuple(int(os.environ.get("ACC", "d8c9a8")[i:i + 2], 16) for i in (0, 2, 4))
W = 564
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
BX, BW = AX + AW + 4, 176
p.panel(BX, BW, "VOICE")
cy = Y + 56
# the block (dial 36, gap 7, text ~48) centred in the panel (layout rule 2)
cx = BX + 12 + 18
p.dial(cx, cy, 0.42, True, r=18)
x = cx + 18 + 7
p.text(x, cy - 5, "VOICE", 6.8, t["label"], "start", 600, lsp)
p.text(x, cy + 6, "baritone", 7.5, t["text"], "start", 500, mono)
p.text(x, cy + 16, "deep &#8596; high", 6.5, t["dim"], "start", 500, mono)
# the tract: the model's own organs, small, turned toward the user (tract3d.py); moves with the preview and the take
import json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tract3d
HERE = os.path.dirname(os.path.abspath(__file__))
fr = json.load(open(os.path.join(HERE, "tract_frames_01.json")))[os.environ.get("VOWEL", "ah")]
MRI = json.load(open(os.path.join(HERE, "mri_s4_outlines.json")))["frames"]
p.add(tract3d.draw(fr, BX + BW - 8 - 33, Y + 57, 68, ACC, S, mri=MRI[tract3d.pick_frame(fr, MRI)], panel=(31, 31, 32)))
divider(BX + 8, BX + BW - 8)
# the live preview: which vowel it sustains while a knob is held
p.text(BX + BW / 2, TOP2 + 8, "PREVIEW", 6.8, t["label"], "middle", 600, lsp)
x0 = BX + (BW - 116) / 2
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

assert abs(CX + CW + 4 - W) < 0.01, (CX + CW + 4, W)
cairosvg.svg2png(bytestring=p.svg().encode(), write_to=sys.argv[2])
print("wrote", sys.argv[2])
