// speaker.panel.js - the Speaker panel: the whole device (jsui in the background layer; Max 8 / ES5: no let, const,
// arrows, classes or template strings; plain ASCII). Look: the Carbon v2 theme (mgrigonis0/Rshaper THEME.md), Speaker's
// accent ivory #d8c9a8, after design/mockup_05.png (564 x 169):
//   | LYRICS ............... 13 syl . 13 notes | VOICE ........................ | BODY ..........................
//   | [ the lyrics box (a textedit on top) ]   |  (O) VOICE  baritone   [head]  | LARYNX  BREATH  FOLDS
//   |  beau-ti-ful dra-gon / ...                |      deep <-> high             |  (o)     (o)     (o)
//   | [Render][Stop]  SINGING 1 OF 2 [====  ]  |  PREVIEW [Ah][Eh][Ee][Oo]      | TONGUE  JAW     VIBRATO
//   | TAKE 4.1 s  0:38        [Sync][Play]      |  hold a knob or a key to hear  |  (o)     (o)     (o)
// Live's own dials sit on top (Voice 40 x 40, the six body dials 24 x 24 on 40 px columns, Gain 24 x 24): this view draws the
// panels, labels, values, buttons and the head around them. The head (the TRACT accent) is the model's organs (its
// tongue, palate and throat walls) in a head drawn from the Ruthven subject-4 scan (head.json, tools/ui/
// make_head_data.py), as design/tract3d.py draws it, moving with the knobs.
//
// in:  the Live parameters' values ("voice 0", "larynx 0.8", "vowel 2", ...); from speaker~: "mode full|light x",
//      "take <s>", "playpos <s>", "error <text>"; from speaker.node.js: "syl <n> <split>", "unknown <words>",
//      "progress <k> <n>", "early <bars>", "done <path> <s> <t>", "error <text>"; from speaker.live.js: "count <n>"
// out: "p vowel <0..3>", "p takesync <0|1>" (hidden Live parameters; Sync: the take plays in time with Live), "render", "stop", "play", "stoptake"
// Max calls a function named like an incoming message instead of anything() (error() is Max's own: redefined
// below for the error message); no other function here is named voice, gain, takesync,
// larynx, jaw, breath, folds, vibrato, tongue, vowel, mode, take, playpos, error, syl, unknown, progress, done, early, count (nor post).

inlets = 1;
outlets = 1;
mgraphics.init();
mgraphics.relative_coords = 0;
mgraphics.autofill = 0;

var FONT = "Ableton Sans Medium", BOLD = "Ableton Sans Bold", MONO = "Menlo";
function hex(h) { return [parseInt(h.substr(1, 2), 16) / 255, parseInt(h.substr(3, 2), 16) / 255, parseInt(h.substr(5, 2), 16) / 255]; }
var C = {
    bg: hex("#19181a"), panel: hex("#1f1f20"), well: hex("#100f11"), grid: hex("#1c1c1d"), track: hex("#4b4c4e"),
    divider: hex("#2e2e30"), text: hex("#efeeef"), label: hex("#b7b7b8"), dim: hex("#5e5f60"), accent: hex("#d8c9a8")
};

// layout (1x, design/make_mockup_05.py). tools/build_device.py checks VOICE_XY, ROW_X, ROW_Y1, ROW_Y2, WELL here.
var W = 564, H = 169;
var Y = 4, PH = 161;
var AX = 4, AW = 236, BX = 244, BW = 176, CX = 424, CW = 136;
var TOP2 = Y + 100, DIV = Y + 95;
var VOICE_XY = [274, 60];                                  // Live's 40 x 40 Voice dial
var GAIN_XY = [400, 133];                                  // Live's 24 x 24 preview Gain dial
var ROW_X = [452, 492, 532], ROW_Y1 = 51, ROW_Y2 = 129;   // the body dials (24 x 24): Larynx Breath Folds / Tongue Jaw Vibrato
var WELL = [12, 26, 220, 68];                              // the lyrics well; the textedit covers its top WELL_EDIT px
var WELL_EDIT = 50;
var HEAD_XY = [379, 61], HEAD_SIZE = 68;
function renderRect() { return [12, TOP2 + 6, 52, 13]; }
function stopRect() { return [68, TOP2 + 6, 52, 13]; }
function playRect() { return [192, TOP2 + 38, 40, 13]; }
function syncRect() { return [148, TOP2 + 38, 40, 13]; }
function vowelRect(i) { return [BX + 10 + i * 30, TOP2 + 14, 26, 13]; }

var P = { voice: 0, larynx: 0.8, jaw: 0, breath: 5.7, folds: 0, vibrato: 18, tongue: -1, vowel: 0, gain: 0, takesync: 0 };
var S = { mode: "", modex: 0, take: 0, playpos: -1, syl: -1, split: "", unknown: "", notes: -1, prog: -1, progn: 0,
          rendering: 0, err: "", lastRender: 0, lastSecs: 0, early: 0 };
var VOWELS = ["Ah", "Eh", "Ee", "Oo"], VKEY = ["ah", "eh", "ee", "oo"];

// ------------------------------------------------------------------------------------------------- drawing helpers
function col(c, a) { mgraphics.set_source_rgba(c[0], c[1], c[2], a === undefined ? 1 : a); }
function rect(x, y, w, h, r, c, a) {
    col(c, a);
    if (r > 0) mgraphics.rectangle_rounded(x, y, w, h, r * 2, r * 2); else mgraphics.rectangle(x, y, w, h);
    mgraphics.fill();
}
function frame(x, y, w, h, r, c, lw) { col(c); mgraphics.set_line_width(lw); mgraphics.rectangle_rounded(x + lw / 2, y + lw / 2, w - lw, h - lw, r * 2, r * 2); mgraphics.stroke(); }
function font(size, f) { mgraphics.select_font_face(f === 2 ? MONO : (f ? BOLD : FONT)); mgraphics.set_font_size(size); }
function tw(s) { return mgraphics.text_measure(s)[0]; }
function spacedW(s, sp) { var w = 0; for (var i = 0; i < s.length; i++) w += tw(s.charAt(i)); return w + sp * Math.max(0, s.length - 1); }
function text(s, x, y, size, c, f, align, sp) {
    font(size, f);
    sp = sp || 0;
    var w = sp > 0 ? spacedW(s, sp) : tw(s), xx = align === 1 ? x - w / 2 : (align === 2 ? x - w : x);
    col(c);
    if (!(sp > 0)) { mgraphics.move_to(xx, y); mgraphics.show_text(s); return; }
    for (var i = 0; i < s.length; i++) { var ch = s.charAt(i); mgraphics.move_to(xx, y); mgraphics.show_text(ch); xx += tw(ch) + sp; }
}
// fit a text into a width: cut at the end with an ellipsis
function fit(s, width, size, f) {
    font(size, f);
    if (tw(s) <= width) return s;
    while (s.length > 1 && tw(s + "...") > width) s = s.substr(0, s.length - 1);
    return s + "...";
}
function button(r, label, on, dim) {
    if (on) {
        rect(r[0], r[1], r[2], r[3], 1, C.accent);
        text(label, r[0] + r[2] / 2, r[1] + 9.3, 7.5, C.bg, 1, 1);
    } else {
        frame(r[0], r[1], r[2], r[3], 1, C.track, 1);
        text(label, r[0] + r[2] / 2, r[1] + 9.3, 7.5, dim ? C.dim : C.label, 0, 1);
    }
}
function panel(x, w, title, right) {
    rect(x, Y, w, PH, 1, C.panel);
    rect(x + 8, Y + 7, 2, 10, 0, C.accent);
    text(title, x + 14, Y + 15, 7.5, C.text, 1, 0, 1.2);
    if (right) text(right, x + w - 8, Y + 15, 7.5, C.text, 2, 2);
}

var MINUS = "\u2212", ARROWS = "\u2194", DOT = "\u00b7";
function voiceName(v) {
    if (v <= -0.38) return "low bass";
    if (v <= -0.13) return "bass";
    if (v < 0.11) return "baritone";
    if (v < 0.36) return "tenor";
    return "high tenor";
}
function valueText(name) {
    var v = P[name];
    if (name === "voice") return voiceName(v);
    if (name === "larynx") return v < 0.05 ? "high" : Math.round(v * 10) + " mm low";
    if (name === "jaw") return v < 0.05 ? "closed" : v.toFixed(1) + " cm";
    if (name === "breath") return v < 4.5 ? "soft" : (v < 8.0 ? "medium" : "strong");
    if (name === "folds") return Math.abs(v) < 0.05 ? "neutral" : (v < 0 ? "pressed " : "breathy ") + Math.round(Math.abs(v) * 100) + "%";
    if (name === "vibrato") return Math.round(v) + " c";
    if (name === "gain") return (v > 0.05 ? "+" : (v < -0.05 ? MINUS : "")) + Math.abs(v).toFixed(1) + " dB";
    if (name === "tongue") return v <= -0.5 ? "hard" : (v >= 0.5 ? "soft" : "middle");
    return String(v);
}
function mmss(s) { s = Math.max(0, Math.round(s)); var m = Math.floor(s / 60), r = s % 60; return m + ":" + (r < 10 ? "0" : "") + r; }

// ------------------------------------------------------------------------------------------------- the head (TRACT)
var HEAD = null;
function loadHead() {
    var f = new File("head.json", "read");
    if (!f.isopen) return;
    var s = "";
    while (f.position < f.eof) s += f.readstring(4096);
    f.close();
    try { HEAD = JSON.parse(s); } catch (e) { HEAD = null; }
}
loadHead();

var YAW = 30 * Math.PI / 180, PITCH = -4 * Math.PI / 180, PERSP = 60.0;
var LIGHT = (function () { var v = [0.55, 0.65, 0.55], n = Math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]); return [v[0] / n, v[1] / n, v[2] / n]; })();
function rot(p) {
    var x = p[0], y = p[1], z = p[2], t;
    t = x * Math.cos(YAW) - z * Math.sin(YAW); z = x * Math.sin(YAW) + z * Math.cos(YAW); x = t;
    t = y * Math.cos(PITCH) - z * Math.sin(PITCH); z = y * Math.sin(PITCH) + z * Math.cos(PITCH); y = t;
    var k = PERSP / (PERSP - z);
    return [x * k, y * k, z];
}
function rot2(p, c, deg) {
    var a = deg * Math.PI / 180, x = p[0] - c[0], y = p[1] - c[1];
    return [c[0] + x * Math.cos(a) - y * Math.sin(a), c[1] + x * Math.sin(a) + y * Math.cos(a)];
}
function smooth(poly, k) {
    var out = [], n = poly.length;
    for (var i = 0; i < n; i++) {
        var sx = 0, sy = 0, m = 0;
        for (var j = Math.max(0, i - k); j <= Math.min(n - 1, i + k); j++) { sx += poly[j][0]; sy += poly[j][1]; m++; }
        out.push([sx / m, sy / m]);
    }
    out[0] = poly[0];
    return out;
}
function slab(poly, z0, z1) {
    var quads = [], n = poly.length;
    for (var i = 0; i < n; i++) {
        var a = poly[i], b = poly[(i + 1) % n];
        quads.push([[a[0], a[1], z0], [b[0], b[1], z0], [b[0], b[1], z1], [a[0], a[1], z1]]);
    }
    var cap = [];
    for (var k = 0; k < n; k++) cap.push([poly[k][0], poly[k][1], z1]);
    return { sides: quads, cap: cap };
}
function bevel(poly, z0, z1, inset, bz) {
    var n = poly.length, cx = 0, cy = 0, i;
    for (i = 0; i < n; i++) { cx += poly[i][0]; cy += poly[i][1]; }
    cx /= n; cy /= n;
    var inner = [];
    for (i = 0; i < n; i++) {
        var a = poly[(i - 1 + n) % n], b = poly[(i + 1) % n], tx = b[0] - a[0], ty = b[1] - a[1], ln = Math.sqrt(tx * tx + ty * ty) || 1;
        var nx = -ty / ln, ny = tx / ln;
        if ((cx - poly[i][0]) * nx + (cy - poly[i][1]) * ny < 0) { nx = -nx; ny = -ny; }
        inner.push([poly[i][0] + nx * inset, poly[i][1] + ny * inset]);
    }
    var s = slab(poly, z0, z1 - bz), ring = [];
    for (i = 0; i < n; i++) {
        var p = poly[i], q = poly[(i + 1) % n], pi = inner[i], qi = inner[(i + 1) % n];
        ring.push([[p[0], p[1], z1 - bz], [q[0], q[1], z1 - bz], [qi[0], qi[1], z1], [pi[0], pi[1], z1]]);
    }
    var cap = [];
    for (i = 0; i < n; i++) cap.push([inner[i][0], inner[i][1], z1]);
    return { sides: s.sides.concat(ring), cap: cap };
}
function normal(q) {
    var u = [q[1][0] - q[0][0], q[1][1] - q[0][1], q[1][2] - q[0][2]], v = [q[2][0] - q[0][0], q[2][1] - q[0][1], q[2][2] - q[0][2]];
    var n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
    var l = Math.sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]) || 1;
    return [n[0] / l, n[1] / l, n[2] / l];
}

// the knobs as the head's state (the same mapping as design/tract3d.py's STATE)
function headState() {
    return { larynx: P.larynx - 0.8, jaw: P.jaw * 10, tongue: -P.tongue * 0.2, breath: Math.max(0, Math.min(1, (P.breath - 2) / 10)),
             folds: -P.folds, voice: P.voice * 2 };
}

function drawHead(cx, cy, size) {
    if (!HEAD) return;
    var V = HEAD.vowels[VKEY[Math.max(0, Math.min(3, Math.round(P.vowel)))]];
    var st = headState(), TMJ = [2.6, 5.6], jaw = st.jaw, ldrop = st.larynx - 0.8 * st.voice, D = 1.6, bottom = -2.4;
    var objs = [];                                        // {layer, plane, sides, cap, cs (side colour), cc (cap colour)}
    function add(layer, s, cs, cc, plane) { objs.push({ layer: layer, plane: plane, sides: s.sides, cap: s.cap, cs: cs, cc: cc }); }
    var i, p;
    // the head: the scan's outline above its cut, the neck below running into the fade; chin and lower lip on the jaw
    var hd = [];
    for (i = 0; i < V.head.length; i++) { p = V.head[i]; hd.push(p[1] < 4.7 && p[0] > 5.5 ? rot2(p, TMJ, -jaw) : p); }
    var back = V.head[0];
    hd.push([5.6, -1.2], [5.0, -3.5], [4.9, -12.5], [-6.0, -12.5], [-6.2, -3.5], [back[0] + 1.6, -0.8]);
    add(0, slab(smooth(hd, 2), -3.4, 0.0), [78, 77, 82], [46, 46, 49], 0);
    // the jaw with the lower lip and the floor of the mouth; the soft palate; the teeth
    var jw = [];
    for (i = 0; i < V.jaw.length; i++) jw.push(rot2(V.jaw[i], TMJ, -jaw));
    add(1, bevel(smooth(jw, 2), -2.2, -0.05, 0.18, 0.25), [92, 88, 92], [100, 94, 98], -0.05);
    add(1, bevel(smooth(V.velum, 2), -1.6, 0.0, 0.12, 0.2), [170, 116, 112], [176, 120, 116], 0);
    add(1, slab(V.teeth, -1.2, 0.0), [225, 224, 226], [235, 234, 236], 0);
    // the palate / back wall: the model's outer wall, a 0.5 cm shell; its lowest part follows the larynx
    var sh = smooth(V.outer, 4), shell = [], off = [];
    for (i = 0; i < sh.length; i++) { var yy = sh[i][1]; shell.push([sh[i][0], yy - ldrop * Math.max(0, Math.min(1, (1.0 - yy) / 3.0))]); }
    for (i = 0; i < shell.length; i++) {
        var a = shell[Math.max(0, i - 1)], b = shell[Math.min(shell.length - 1, i + 1)], tx = b[0] - a[0], ty = b[1] - a[1], n = Math.sqrt(tx * tx + ty * ty) || 1;
        off.push([shell[i][0] - ty / n * 0.5, shell[i][1] + tx / n * 0.5]);
    }
    add(1, slab(shell.concat(off.slice().reverse()), -D, 0.0), [190, 189, 192], [190, 189, 192], 0);
    // the tongue: the model's contour (moved back by a hard tongue) + the scan's underside, carried part-way by the jaw
    var mc = [];
    for (i = 0; i < V.inner.length; i++) {
        p = V.inner[i];
        if (p[1] > V.tongue_ybot) mc.push([p[0] - st.tongue * Math.max(0, Math.min(1, (p[1] - 1.0) / 3.0)), p[1]]);
    }
    mc = smooth(mc, 4);
    var low = V.tongue_low.slice(), r0 = mc[mc.length - 1];
    var d0 = Math.pow(low[0][0] - r0[0], 2) + Math.pow(low[0][1] - r0[1], 2), d1 = Math.pow(low[low.length - 1][0] - r0[0], 2) + Math.pow(low[low.length - 1][1] - r0[1], 2);
    if (d1 < d0) low.reverse();
    var tb = [], all = mc.concat(low);
    for (i = 0; i < all.length; i++) tb.push(rot2(all[i], TMJ, -jaw * 0.6));
    add(1, bevel(smooth(tb, 3), -D, 0.0, 0.25, 0.35), [190, 128, 120], [190, 128, 120], 0);
    // the larynx: the thyroid cartilage and the cricoid ring, riding on the larynx and the voice
    var gx = (shell[shell.length - 1][0] + V.inner[V.inner.length - 1][0]) / 2, gy = bottom + 0.4 - ldrop;
    var thy = [[gx + 0.6, gy + 1.0], [gx + 1.8, gy + 0.8], [gx + 2.0, gy - 0.2], [gx + 1.6, gy - 1.2], [gx + 0.7, gy - 1.3], [gx + 0.45, gy - 0.2]];
    add(1, slab(smooth(thy, 1), -D * 0.9, -0.1), [150, 149, 153], [168, 167, 171], -0.1);
    var ring = [];
    for (i = 0; i < 16; i++) ring.push([gx + 0.55 * Math.cos(i * Math.PI / 8), gy - 1.1 + 0.3 * Math.sin(i * Math.PI / 8)]);
    add(1, slab(ring, -D * 0.8, 0.0), [120, 119, 123], [135, 134, 138], 0);

    // fit (the neck below the fade not counted), project
    var mnx = 1e9, mxx = -1e9, mny = 1e9, mxy = -1e9, o, k, q;
    for (o = 0; o < objs.length; o++) {
        var polys = objs[o].sides.concat([objs[o].cap]);
        for (k = 0; k < polys.length; k++) for (q = 0; q < polys[k].length; q++) {
            if (polys[k][q][1] <= -9.3) continue;
            var r = rot(polys[k][q]);
            if (r[0] < mnx) mnx = r[0]; if (r[0] > mxx) mxx = r[0]; if (r[1] < mny) mny = r[1]; if (r[1] > mxy) mxy = r[1];
        }
    }
    var sc = size / Math.max(mxx - mnx, mxy - mny), mx = (mxx + mnx) / 2, my = (mxy + mny) / 2;
    function proj(r) { return [cx + (r[0] - mx) * sc, cy - (r[1] - my) * sc]; }
    // faces: organ by organ (the head first; then by plane, then depth), inside an organ its sides, its front last
    var faces = [], z0 = 1e9, z1 = -1e9;
    for (o = 0; o < objs.length; o++) {
        var ob = objs[o], capR = [];
        for (q = 0; q < ob.cap.length; q++) capR.push(rot(ob.cap[q]));
        var cd = 0; for (q = 0; q < capR.length; q++) cd += capR[q][2]; cd /= capR.length;
        var list = [];
        for (k = 0; k < ob.sides.length; k++) {
            var rr = []; for (q = 0; q < 4; q++) rr.push(rot(ob.sides[k][q]));
            var dd = (rr[0][2] + rr[1][2] + rr[2][2] + rr[3][2]) / 4;
            list.push({ r: rr, d: dd, cap: 0, c: ob.cs });
        }
        list.sort(function (u, v) { return u.d - v.d; });
        list.push({ r: capR, d: cd, cap: 1, c: ob.cc });
        for (k = 0; k < list.length; k++) { if (list[k].d < z0) z0 = list[k].d; if (list[k].d > z1) z1 = list[k].d; }
        faces.push({ key: [ob.layer, ob.plane, cd], list: list, layer: ob.layer });
    }
    faces.sort(function (u, v) { for (var t = 0; t < 3; t++) if (u.key[t] !== v.key[t]) return u.key[t] - v.key[t]; return 0; });
    var BG = [31, 31, 32];
    for (o = 0; o < faces.length; o++) {
        for (k = 0; k < faces[o].list.length; k++) {
            var f = faces[o].list[k], nm = normal(f.r.length >= 3 ? f.r : [[0, 0, 0], [1, 0, 0], [0, 1, 0]]);
            if (nm[2] < 0) nm = [-nm[0], -nm[1], -nm[2]];
            var lit = 0.40 + 0.70 * Math.max(0, nm[0] * LIGHT[0] + nm[1] * LIGHT[1] + nm[2] * LIGHT[2]);
            var fog = 0.45 * (z1 - f.d) / Math.max(z1 - z0, 1e-6);
            var cc = [];
            for (q = 0; q < 3; q++) cc.push((BG[q] * fog + Math.min(255, f.c[q] * lit) * (1 - fog)) / 255);
            mgraphics.new_path();
            var p0 = proj(f.r[0]); mgraphics.move_to(p0[0], p0[1]);
            for (q = 1; q < f.r.length; q++) { var pp = proj(f.r[q]); mgraphics.line_to(pp[0], pp[1]); }
            mgraphics.close_path();
            mgraphics.set_source_rgba(cc[0], cc[1], cc[2], 1);
            mgraphics.set_line_width(0.3);
            mgraphics.fill_preserve();
            mgraphics.stroke_preserve();
            if (f.cap) {
                var g = mgraphics.pattern_create_linear(cx - size / 2, cy - size / 2, cx + size / 2, cy + size / 2);
                g.add_color_stop_rgba(0, 1, 1, 1, 0.16); g.add_color_stop_rgba(0.55, 1, 1, 1, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.28);
                mgraphics.set_source(g);
                mgraphics.fill_preserve();
                if (faces[o].layer === 0) {
                    var gr = mgraphics.pattern_create_linear(cx - size / 2, cy - size / 2, cx + size / 2, cy + size / 2);
                    gr.add_color_stop_rgba(0, C.accent[0], C.accent[1], C.accent[2], 0.95);
                    gr.add_color_stop_rgba(0.6, C.accent[0], C.accent[1], C.accent[2], 0.25);
                    gr.add_color_stop_rgba(1, C.accent[0], C.accent[1], C.accent[2], 0);
                    mgraphics.set_source(gr); mgraphics.set_line_width(0.7); mgraphics.stroke_preserve();
                }
            }
            mgraphics.new_path();
        }
    }
    // the breath: a glow up the airway (midway between the wall and the tongue), larynx -> lips
    var tng = []; for (i = 0; i < mc.length; i++) tng.push(rot2(mc[i], TMJ, -jaw * 0.6));
    var cl = [[gx, gy + 0.2]];
    for (i = shell.length - 1; i >= 0; i -= 2) {
        var sx = shell[i][0], sy = shell[i][1];
        if (sy < gy + 0.3) continue;
        var best = null, bd = 1e9;
        for (q = 0; q < tng.length; q += 2) { var dd2 = Math.pow(tng[q][0] - sx, 2) + Math.pow(tng[q][1] - sy, 2); if (dd2 < bd) { bd = dd2; best = tng[q]; } }
        if (best) cl.push([(sx + best[0]) / 2, (sy + best[1]) / 2]);
    }
    cl = smooth(cl, 2);
    cl.push([V.incisor[0] + 1.6, V.incisor[1] - 0.2]);
    var br = st.breath, core = [], widths = [[6.0, 0.07, 0], [3.6, 0.13, 0], [2.0, 0.26, 1], [0.9, 0.8, 1]];
    for (q = 0; q < 3; q++) core.push(C.accent[q] * 0.35 + 0.65);
    for (k = 0; k < widths.length; k++) {
        var cw = widths[k][2] ? core : C.accent;
        mgraphics.new_path();
        var c0 = proj(rot([cl[0][0], cl[0][1], -0.4])); mgraphics.move_to(c0[0], c0[1]);
        for (i = 1; i < cl.length; i++) { var ci = proj(rot([cl[i][0], cl[i][1], -0.4])); mgraphics.line_to(ci[0], ci[1]); }
        mgraphics.set_source_rgba(cw[0], cw[1], cw[2], widths[k][1] * (0.2 + 0.8 * br));
        mgraphics.set_line_width(widths[k][0] * (0.6 + 0.6 * br) * size / 190);
        mgraphics.set_line_cap("round"); mgraphics.set_line_join("round");
        mgraphics.stroke();
    }
    // the folds at the larynx: a haze of leaking air when breathy, a tight point when pressed
    var lx = proj(rot([gx, gy, -0.4])), leak = (1.0 - st.folds) / 2;
    for (k = 0; k < 8; k++) {
        mgraphics.set_source_rgba(core[0], core[1], core[2], 0.07 * (0.3 + 0.7 * leak));
        mgraphics.ellipse(lx[0] - size * (0.010 + 0.007 * k) * (0.3 + leak), lx[1] - size * (0.010 + 0.007 * k) * (0.3 + leak),
                          2 * size * (0.010 + 0.007 * k) * (0.3 + leak), 2 * size * (0.010 + 0.007 * k) * (0.3 + leak));
        mgraphics.fill();
    }
    // the neck fades into the panel (it continues into a body)
    var yt = proj(rot([2.0, -0.2, -1.7]))[1], ys = proj(rot([0.0, -8.8, -1.7]))[1];
    var fd = mgraphics.pattern_create_linear(0, yt, 0, ys);
    fd.add_color_stop_rgba(0, C.panel[0], C.panel[1], C.panel[2], 0);
    fd.add_color_stop_rgba(0.85, C.panel[0], C.panel[1], C.panel[2], 1);
    fd.add_color_stop_rgba(1, C.panel[0], C.panel[1], C.panel[2], 1);
    mgraphics.set_source(fd);
    mgraphics.rectangle(cx - size / 2 - 4, yt, size + 8, DIV - yt);
    mgraphics.fill();
}

// ------------------------------------------------------------------------------------------------- paint
function paint() {
    rect(0, 0, W, H, 0, C.bg);

    // LYRICS: the well (the textedit lies on its top part), the syllables, Render / Stop, the progress, the take
    var hdr = S.syl >= 0 ? S.syl + " syl" + (S.notes >= 0 ? " " + DOT + " " + S.notes + " notes" : "") : "";
    panel(AX, AW, "LYRICS", hdr);
    rect(WELL[0], WELL[1], WELL[2], WELL[3], 1, C.well);
    var sp = S.unknown && S.unknown !== "-" ? "not in the dictionary: " + S.unknown : S.split;
    text(fit(sp, WELL[2] - 14, 6.5, 2), WELL[0] + 7, WELL[1] + WELL_EDIT + 11, 6.5, S.unknown && S.unknown !== "-" ? C.accent : C.label, 2, 0);
    rect(AX + 8, DIV, AW - 16, 0.8, 0, C.divider);
    button(renderRect(), "Render", S.rendering === 1);
    button(stopRect(), "Stop", false, S.rendering !== 1);
    var px0 = 128, px1 = 232;
    var plabel = S.err ? "ERROR" : (S.rendering === 1 ? (S.progn > 0 ? "SUNG " + S.prog + " OF " + S.progn + " LINES" : "STARTING") : (S.take > 0 ? "READY" : "NO TAKE YET"));
    text(plabel, px0, TOP2 + 10, 6.8, S.err ? C.accent : C.label, 0, 0, 0.25);
    rect(px0, TOP2 + 14, px1 - px0, 5, 0, C.grid);
    var frac = S.rendering === 1 && S.progn > 0 ? S.prog / S.progn : (S.take > 0 ? 1 : 0);
    if (frac > 0) rect(px0, TOP2 + 14, (px1 - px0) * frac, 5, 0, C.accent, 0.5);
    text("TAKE", AX + 8, TOP2 + 34, 6.8, C.label, 0, 0, 0.25);
    var tk = S.err ? fit(S.err, 190, 7, 2) : (S.take > 0 ? S.take.toFixed(1) + " s  rendered in " + mmss(S.lastRender) : "Render sings the clip in the clip view");
    text(tk, AX + 8 + 30, TOP2 + 34, S.err ? 7 : 7.5, S.err ? C.accent : C.text, 2, 0);
    button(playRect(), S.playpos >= 0 ? "Stop" : "Play", S.playpos >= 0, S.take <= 0);
    button(syncRect(), "Sync", P.takesync > 0.5, S.take <= 0);
    var where = S.take > 0 ? (S.early > 0 ? "drop it " + S.early + " bar" + (S.early > 1 ? "s" : "") + " before the clip" : "drop it at the clip's start") : "in Music / Speaker Takes";
    text(where, AX + 8, TOP2 + 48, 6.5, C.label, 2, 0);

    // VOICE: the voice dial's name and value, the head, the live preview
    panel(BX, BW, "VOICE");
    var vx = VOICE_XY[0] + 18 + 7;
    text("VOICE", vx, VOICE_XY[1] - 5, 6.8, C.label, 0, 0, 0.25);
    text(valueText("voice"), vx, VOICE_XY[1] + 6, 7.5, C.text, 2, 0);
    text("deep " + ARROWS + " high", vx, VOICE_XY[1] + 16, 6.5, C.dim, 2, 0);
    drawHead(HEAD_XY[0], HEAD_XY[1], HEAD_SIZE);
    rect(BX + 8, DIV, BW - 16, 0.8, 0, C.divider);
    text("PREVIEW", BX + 10, TOP2 + 8, 6.8, C.label, 0, 0, 0.25);
    var vi = Math.max(0, Math.min(3, Math.round(P.vowel)));
    for (var i = 0; i < 4; i++) button(vowelRect(i), VOWELS[i], i === vi);
    text("turn a knob, play a key", BX + 10, TOP2 + 42, 6.5, C.label, 2, 0);
    text(S.mode === "light" ? "light (brighter) " + S.modex.toFixed(2) + " x" : (S.mode === "full" ? "full body" : "starting"), BX + 10, TOP2 + 52, 6.5, S.mode === "light" ? C.accent : C.label, 2, 0);
    text("GAIN", GAIN_XY[0], GAIN_XY[1] - 17, 6.8, C.label, 0, 1, 0.25);
    text(valueText("gain"), GAIN_XY[0], GAIN_XY[1] + 23, 6.8, C.text, 2, 1);

    // BODY: the six dials' labels and values
    panel(CX, CW, "BODY");
    var L1 = ["LARYNX", "BREATH", "FOLDS"], N1 = ["larynx", "breath", "folds"], L2 = ["TONGUE", "JAW", "VIBRATO"], N2 = ["tongue", "jaw", "vibrato"];
    for (var k = 0; k < 3; k++) {
        text(L1[k], ROW_X[k], ROW_Y1 - 17, 6.8, C.label, 0, 1, 0.25);
        text(valueText(N1[k]), ROW_X[k], ROW_Y1 + 23, N1[k] === "folds" ? 6.2 : 7.5, C.text, 2, 1);
        text(L2[k], ROW_X[k], ROW_Y2 - 17, 6.8, C.label, 0, 1, 0.25);
        text(valueText(N2[k]), ROW_X[k], ROW_Y2 + 23, 7.5, C.text, 2, 1);
    }
    rect(CX + 8, DIV, CW - 16, 0.8, 0, C.divider);
}

// ------------------------------------------------------------------------------------------------- messages
var HEAD_KNOBS = { voice: 1, larynx: 1, jaw: 1, breath: 1, folds: 1, tongue: 1, vowel: 1, takesync: 1 };
function anything() {
    var a = arrayfromargs(arguments), name = messagename;
    if (P.hasOwnProperty(name)) {
        var v = a[0];
        if (typeof v !== "number" || !isFinite(v)) return;
        var before = valueText(name);
        P[name] = v;
        if (valueText(name) !== before || HEAD_KNOBS[name]) mgraphics.redraw();
        return;
    }
    if (name === "mode") { S.mode = String(a[0]); S.modex = a[1] || 0; }
    else if (name === "take") { S.take = a[0] || 0; S.err = ""; }
    else if (name === "playpos") { var was = S.playpos >= 0; S.playpos = a[0]; if ((S.playpos >= 0) === was) return; }
    else if (name === "syl") { S.syl = a[0]; S.split = a.slice(1).join(" "); }
    else if (name === "unknown") { S.unknown = a.join(" "); }
    else if (name === "progress") { S.rendering = 1; S.prog = a[0]; S.progn = a[1]; S.err = ""; if (a[0] === 0) S.t0 = new Date().getTime(); }
    else if (name === "done") { S.rendering = 0; S.lastRender = a[2] || 0; S.lastSecs = a[1] || 0; }
    else if (name === "early") { S.early = a[0] || 0; }
    else if (name === "count") { if (S.notes === a[0]) return; S.notes = a[0]; }
    else return;
    mgraphics.redraw();
}

// "error" is a function of Max's own js (it prints to the Max window): Max calls it, not anything(), so it is
// redefined here
function error() { S.err = arrayfromargs(arguments).join(" "); S.rendering = 0; mgraphics.redraw(); }

function inRect(x, y, r) { return x >= r[0] - 1.5 && x < r[0] + r[2] + 1.5 && y >= r[1] - 3 && y < r[1] + r[3] + 3; }

function onclick(x, y, but, cmd, shift, capslock, option, ctrl) {
    var i;
    for (i = 0; i < 4; i++) if (inRect(x, y, vowelRect(i))) { if (i !== Math.round(P.vowel)) outlet(0, "p", "vowel", i); return; }
    if (inRect(x, y, renderRect())) { if (S.rendering !== 1) { S.err = ""; outlet(0, "render"); } return; }
    if (inRect(x, y, stopRect())) { if (S.rendering === 1) outlet(0, "stop"); return; }
    if (inRect(x, y, playRect())) { if (S.take > 0) outlet(0, S.playpos >= 0 ? "stoptake" : "play"); return; }
    if (inRect(x, y, syncRect())) { outlet(0, "p", "takesync", P.takesync > 0.5 ? 0 : 1); return; }
}
