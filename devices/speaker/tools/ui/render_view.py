#!/usr/bin/env python3
"""Pshaper's render_view.py, with linear gradients, ellipses, caps and joins (the head). Render a recorded drawing (check_panel.js) to a PNG with cairo (what mgraphics
and jgraphics are built on), with stand-ins for Live's own dials where tools/build_device.py places them
(tools/ui/dials.json).
   python3 render_view.py <ops.json> <out.png> [scale] [values: one per dial in dials.json, "init" = the defaults |
                                                         -: no dials] [width] [height]
Fonts differ from Live's (Ableton Sans -> DejaVu Sans), and Live paints the real dials; layout, colours and states are
as the view draws them."""
import ctypes
import json
import sys

cairo = ctypes.CDLL("libcairo.so.2")
D = ctypes.c_double
for fn, args in {
    "cairo_set_source_rgba": [D, D, D, D], "cairo_rectangle": [D, D, D, D], "cairo_move_to": [D, D], "cairo_line_to": [D, D],
    "cairo_arc": [D, D, D, D, D], "cairo_set_line_width": [D], "cairo_set_font_size": [D], "cairo_scale": [D, D],
    "cairo_curve_to": [D, D, D, D, D, D],
}.items():
    getattr(cairo, fn).argtypes = [ctypes.c_void_p] + args
cairo.cairo_image_surface_create.restype = ctypes.c_void_p
cairo.cairo_create.restype = ctypes.c_void_p
cairo.cairo_translate.argtypes = [ctypes.c_void_p, D, D]
cairo.cairo_pattern_create_linear.restype = ctypes.c_void_p
cairo.cairo_pattern_create_linear.argtypes = [D, D, D, D]
cairo.cairo_pattern_add_color_stop_rgba.argtypes = [ctypes.c_void_p, D, D, D, D, D]
cairo.cairo_set_source.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
cairo.cairo_pattern_destroy.argtypes = [ctypes.c_void_p]
for fn in ("cairo_save", "cairo_restore", "cairo_clip"):
    getattr(cairo, fn).argtypes = [ctypes.c_void_p]
for fn in ("cairo_fill", "cairo_fill_preserve", "cairo_stroke", "cairo_stroke_preserve", "cairo_new_path", "cairo_close_path"):
    getattr(cairo, fn).argtypes = [ctypes.c_void_p]
cairo.cairo_select_font_face.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int, ctypes.c_int]
cairo.cairo_show_text.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
cairo.cairo_set_line_cap.argtypes = [ctypes.c_void_p, ctypes.c_int]
cairo.cairo_set_line_join.argtypes = [ctypes.c_void_p, ctypes.c_int]
cairo.cairo_surface_write_to_png.argtypes = [ctypes.c_void_p, ctypes.c_char_p]


def rounded(cr, x, y, w, h, ow, oh):
    r = max(0.0, min(ow / 2, oh / 2, w / 2, h / 2))
    if r <= 0:
        cairo.cairo_rectangle(cr, x, y, w, h)
        return
    import math
    cairo.cairo_new_path(cr)
    cairo.cairo_arc(cr, x + w - r, y + r, r, -math.pi / 2, 0)
    cairo.cairo_arc(cr, x + w - r, y + h - r, r, 0, math.pi / 2)
    cairo.cairo_arc(cr, x + r, y + h - r, r, math.pi / 2, math.pi)
    cairo.cairo_arc(cr, x + r, y + r, r, math.pi, 3 * math.pi / 2)
    cairo.cairo_close_path(cr)


def main():
    ops = json.load(open(sys.argv[1]))
    scale = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
    w = int(sys.argv[5]) if len(sys.argv) > 5 else 564
    h = int(sys.argv[6]) if len(sys.argv) > 6 else 169
    import os
    dials = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dials.json")))
    arg = sys.argv[4] if len(sys.argv) > 4 else "init"
    vals = [] if arg == "-" else ([d["init"] for d in dials] if arg == "init" else [float(v) for v in arg.split(",")])
    surf = cairo.cairo_image_surface_create(0, int(w * scale), int(h * scale))
    cr = cairo.cairo_create(surf)
    cairo.cairo_scale(cr, scale, scale)
    cairo.cairo_set_line_cap(cr, 1)   # round, like the mockup's strokes
    bold = False
    for op in ops:
        n, a = op[0], op[1:]
        if n == "set_source_rgba": cairo.cairo_set_source_rgba(cr, *map(float, a))
        elif n == "rectangle": cairo.cairo_rectangle(cr, *map(float, a))
        elif n == "rectangle_rounded": rounded(cr, *map(float, a))
        elif n == "fill": cairo.cairo_fill(cr)
        elif n == "fill_preserve": cairo.cairo_fill_preserve(cr)
        elif n == "stroke": cairo.cairo_stroke(cr)
        elif n == "stroke_preserve": cairo.cairo_stroke_preserve(cr)
        elif n == "set_line_width": cairo.cairo_set_line_width(cr, float(a[0]))
        elif n == "move_to": cairo.cairo_move_to(cr, float(a[0]), float(a[1]))
        elif n == "line_to": cairo.cairo_line_to(cr, float(a[0]), float(a[1]))
        elif n == "arc": cairo.cairo_arc(cr, *map(float, a))
        elif n == "new_path": cairo.cairo_new_path(cr)
        elif n == "close_path": cairo.cairo_close_path(cr)
        elif n == "select_font_face":
            bold = "Bold" in str(a[0])
            # Menlo -> DejaVu Sans Mono (Menlo is built on it), Ableton Sans -> Inter (the theme's mockup stand-ins)
            face = b"DejaVu Sans Mono" if "Menlo" in str(a[0]) else b"Inter"
            cairo.cairo_select_font_face(cr, face, 0, 1 if bold else 0)
        elif n == "scale": cairo.cairo_scale(cr, float(a[0]), float(a[1]))
        # compose.py: one box's drawing, clipped to the box and moved to its place in the device
        elif n == "vgrad":   # strip.h: a vertical gradient of one colour (jgraphics' linear pattern)
            y0, y1, r, g, b, a0, a1 = map(float, a)
            pat = cairo.cairo_pattern_create_linear(D(0), D(y0), D(0), D(y1))
            cairo.cairo_pattern_add_color_stop_rgba(pat, D(0), D(r), D(g), D(b), D(a0))
            cairo.cairo_pattern_add_color_stop_rgba(pat, D(1), D(r), D(g), D(b), D(a1))
            cairo.cairo_set_source(cr, pat)
            cairo.cairo_pattern_destroy(pat)
        elif n == "lingrad":   # mgraphics.pattern_create_linear + its stops, set as the source
            x0, y0, x1, y1, stops = a
            pat = cairo.cairo_pattern_create_linear(D(x0), D(y0), D(x1), D(y1))
            for st in stops:
                cairo.cairo_pattern_add_color_stop_rgba(pat, *[D(v) for v in st])
            cairo.cairo_set_source(cr, pat)
            cairo.cairo_pattern_destroy(pat)
        elif n == "ellipse":
            x, y, ew, eh = map(float, a)
            cairo.cairo_save(cr); cairo.cairo_translate(cr, x + ew / 2, y + eh / 2); cairo.cairo_scale(cr, ew / 2, eh / 2)
            cairo.cairo_arc(cr, 0.0, 0.0, 1.0, 0.0, 6.283185307179586); cairo.cairo_restore(cr)
        elif n == "set_line_cap": cairo.cairo_set_line_cap(cr, {"butt": 0, "round": 1, "square": 2}.get(a[0], 1))
        elif n == "set_line_join": cairo.cairo_set_line_join(cr, {"miter": 0, "round": 1, "bevel": 2}.get(a[0], 1))
        elif n == "save": cairo.cairo_save(cr)
        elif n == "restore": cairo.cairo_restore(cr)
        elif n == "translate": cairo.cairo_translate(cr, float(a[0]), float(a[1]))
        elif n == "clip_rect":
            cairo.cairo_new_path(cr); cairo.cairo_rectangle(cr, *map(float, a)); cairo.cairo_clip(cr); cairo.cairo_new_path(cr)
        elif n == "set_font_size": cairo.cairo_set_font_size(cr, float(a[0]))
        elif n == "show_text": cairo.cairo_show_text(cr, str(a[0]).encode("utf-8"))
    # Live's dials (stand-ins, as THEME.md draws a dial): radius 9.5 in a 24 box (scaled with the box: Live grows the
    # dial with it), a 270-degree track and the value arc 2.8 px with square ends (from the centre on centre-zero
    # ranges), the pointer 1.5 px from 0.25 r to 0.95 r; the position from Live's exponent (value = lo + span * t^exp)
    import math
    cairo.cairo_set_line_cap(cr, 0)
    for d, v in zip(dials, vals):
        x, y, s, _ = d["rect"]
        cx, cy, r = x + s / 2, y + s / 2, 9.5 * s / 24
        a0, a1 = math.radians(135), math.radians(405)
        f = max(0.0, min(1.0, (v - d["lo"]) / (d["hi"] - d["lo"]))) ** (1.0 / d.get("exp", 1.0))
        av = a0 + (a1 - a0) * f
        start = math.radians(270) if d["lo"] < 0 < d["hi"] else a0
        cairo.cairo_set_line_width(cr, 2.8 * s / 24)
        cairo.cairo_set_source_rgba(cr, *d["track"], 1)
        cairo.cairo_new_path(cr); cairo.cairo_arc(cr, cx, cy, r, a0, a1); cairo.cairo_stroke(cr)
        cairo.cairo_set_source_rgba(cr, *d["arc"], 1)
        if abs(av - start) > 1e-3:
            cairo.cairo_new_path(cr); cairo.cairo_arc(cr, cx, cy, r, min(start, av), max(start, av)); cairo.cairo_stroke(cr)
        cairo.cairo_set_source_rgba(cr, *d["needle"], 1)
        cairo.cairo_set_line_width(cr, 1.5)
        cairo.cairo_new_path(cr); cairo.cairo_move_to(cr, cx + 0.25 * r * math.cos(av), cy + 0.25 * r * math.sin(av))
        cairo.cairo_line_to(cr, cx + 0.95 * r * math.cos(av), cy + 0.95 * r * math.sin(av)); cairo.cairo_stroke(cr)
    cairo.cairo_surface_write_to_png(surf, sys.argv[2].encode())


if __name__ == "__main__":
    main()
