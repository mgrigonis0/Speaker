// Offline check of the Speaker panel jsui (Node; Pshaper's tool, adapted): ES5 only (Max 8's JS engine), plain ASCII,
// loads (with the head's data) without errors, paints every state, answers clicks with the right messages, repaints
// only when what it shows changes, and records the drawing so render_view.py can turn it into a PNG for comparing
// with design/mockup_05.png.
//   node check_panel.js <speaker.panel.js> <head.json> <out dir>
"use strict";
const fs = require("fs");
const vm = require("vm");
const path = require("path");

const file = process.argv[2], headFile = process.argv[3], outDir = process.argv[4] || ".";
const src = fs.readFileSync(file, "utf8");
const W = 564, H = 169;
let failures = 0;
function expect(ok, what) { console.log(`  [${ok ? " ok " : "FAIL"}] ${what}`); if (!ok) failures++; }

function stripCode(s) {
    let out = "", i = 0;
    while (i < s.length) {
        const c = s[i], n = s[i + 1];
        if (c === "/" && n === "/") { while (i < s.length && s[i] !== "\n") i++; continue; }
        if (c === "/" && n === "*") { i += 2; while (i < s.length && !(s[i] === "*" && s[i + 1] === "/")) i++; i += 2; continue; }
        if (c === '"' || c === "'") { const q = c; out += q; i++; while (i < s.length && s[i] !== q) { if (s[i] === "\\") i++; i++; } out += q; i++; continue; }
        out += c; i++;
    }
    return out;
}
const code = stripCode(src);
const banned = [[/\blet\s/, "let"], [/\bconst\s/, "const"], [/=>/, "arrow functions"], [/`/, "template strings"], [/\bclass\s/, "classes"],
    [/\.\.\./, "spread"], [/\bof\s/, "for...of"], [/function\s*\w*\s*\([^)]*=/, "default parameters"]];
const found = banned.filter(b => b[0].test(code)).map(b => b[1]);
expect(found.length === 0, "ES5 only (no " + (found.join(", ") || "later syntax") + ")");
expect(!/[^\x00-\x7f]/.test(src), "plain ASCII (non-ASCII text is written as \\u escapes)");

const maxErrors = [];
function makeMax(withHead) {
    const ops = [], sent = [];
    const mg = { size: [W, H], relative_coords: 0, autofill: 0, _font: 10 };
    const rec = name => (...a) => { ops.push([name, ...a]); };
    for (const f of ["init", "set_source_rgba", "rectangle", "rectangle_rounded", "fill", "fill_preserve", "stroke", "stroke_preserve",
        "set_line_width", "move_to", "line_to", "arc", "close_path", "new_path", "show_text", "redraw", "set_line_cap", "set_line_join", "ellipse"])
        mg[f] = rec(f);
    mg.set_font_size = s => { mg._font = s; ops.push(["set_font_size", s]); };
    mg.select_font_face = f => { mg._face = String(f); ops.push(["select_font_face", f]); };
    mg.text_measure = s => {
        s = String(s);
        if (/Menlo/.test(mg._face || "")) return [s.length * mg._font * 0.602, mg._font];
        let w = 0;
        for (const ch of s) w += (/[A-Z]/.test(ch) ? 0.68 : (ch === " " ? 0.26 : 0.54)) * mg._font;
        return [w, mg._font];
    };
    mg.pattern_create_linear = (x0, y0, x1, y1) => {
        const p = { stops: [], add_color_stop_rgba: (...a) => p.stops.push(a) };
        p.geom = [x0, y0, x1, y1];
        return p;
    };
    mg.set_source = p => ops.push(["lingrad", ...p.geom, p.stops.slice()]);
    function File(name) {
        this.isopen = withHead && name === "head.json";
        this.data = this.isopen ? fs.readFileSync(headFile, "utf8") : "";
        this.position = 0; this.eof = this.data.length;
    }
    File.prototype.readstring = function (n) { const s = this.data.substr(this.position, n); this.position += s.length; return s; };
    File.prototype.close = function () {};
    function Task(fn) { this.fn = fn; }
    Task.prototype.schedule = function () {};
    Task.prototype.cancel = function () {};
    const ctx = {
        Task, File, mgraphics: mg, inlets: 1, outlets: 1, messagename: "",
        post: () => {}, cpost: () => {}, messnamed: () => {}, include: () => {},
        error: (...a) => { maxErrors.push(a.join(" ")); },     // Max's own: prints to the Max window
        outlet: (i, ...a) => sent.push(a.join(" ")),
        arrayfromargs: args => Array.prototype.slice.call(args),
        Math, String, Object, Array, JSON, Date,
    };
    vm.createContext(ctx);
    vm.runInContext(src, ctx, { filename: path.basename(file) });
    return { ctx, ops, sent };
}
function msg(m, name, ...args) {      // as Max does: a function named like the message, else anything()
    m.ctx.messagename = name;
    if (typeof m.ctx[name] === "function" && name !== "anything") m.ctx[name](...args); else m.ctx.anything(...args);
}
function paintOps(m) { m.ops.length = 0; m.ctx.paint(); return m.ops.slice(); }
const txt = ops => {
    const out = []; let y = null, run = false;
    for (const o of ops) {
        if (o[0] === "move_to") { run = run && o[2] === y; y = o[2]; continue; }
        if (o[0] !== "show_text") { if (o[0] !== "select_font_face" && o[0] !== "set_font_size" && o[0] !== "set_source_rgba") run = false; continue; }
        const s = String(o[1]);
        if (s.length === 1 && run && out.length) out[out.length - 1] += s; else out.push(s);
        run = s.length === 1;
    }
    return out.join("|");
};
const clean = ops => !/undefined|NaN|Infinity/.test(txt(ops)) && !ops.some(o => o.slice(1).some(v => typeof v === "number" && !isFinite(v)));
const inside = ops => !ops.some(o => (o[0] === "move_to" || o[0] === "line_to") && (o[1] < -0.01 || o[1] > W + 0.01 || o[2] < -0.01 || o[2] > H + 0.01));
const redraws = m => m.ops.filter(o => o[0] === "redraw").length;
const has = (ops, l) => txt(ops).split("|").indexOf(l) >= 0;
const save = (n, ops) => fs.writeFileSync(path.join(outDir, n), JSON.stringify(ops));

let m;
try { m = makeMax(true); expect(true, "loads"); } catch (e) { expect(false, "loads: " + e.message); process.exit(1); }
expect(m.ctx.HEAD !== null && m.ctx.HEAD !== undefined, "reads head.json");
{
    const gen = fs.readFileSync(path.join(path.dirname(file), "..", "tools", "build_device.py"), "utf8");
    const names = [...gen.matchAll(/^\s+\("(\w+)", "/gm)].map(x => x[1]);
    const more = ["mode", "take", "playpos", "error", "syl", "unknown", "progress", "done", "early", "count"];
    const clash = names.concat(more).filter(n => n !== "error" && typeof m.ctx[n] === "function");
    expect(names.length === 10 && clash.length === 0, "no panel function is named like an incoming message (" + (clash.join(", ") || names.join(" ")) + ")");
}

const fresh = paintOps(m);
save("panel_fresh.json", fresh);
expect(["LYRICS", "VOICE", "BODY", "PREVIEW", "TAKE"].every(l => has(fresh, l)), "paints the three panels' titles (" + txt(fresh) + ")");
expect(["LARYNX", "BREATH", "FOLDS", "TONGUE", "JAW", "VIBRATO"].every(l => has(fresh, l)), "labels the six body knobs");
expect(["Ah", "Eh", "Ee", "Oo", "Render", "Stop", "Play"].every(l => has(fresh, l)), "draws the vowel, Render, Stop and Play buttons");
expect(["baritone", "8 mm low", "medium", "neutral", "hard", "closed", "18 c", "0.0 dB", "GAIN"].every(l => has(fresh, l)), "default values");
expect(clean(fresh) && inside(fresh), "nothing undefined or NaN, nothing beyond the box (564 x 169)");
expect(fresh.filter(o => o[0] === "fill_preserve").length > 200, "draws the head (" + fresh.filter(o => o[0] === "fill_preserve").length + " faces)");

// without head.json the panel still paints (the head is left out)
const bare = makeMax(false);
const bareOps = paintOps(bare);
expect(clean(bareOps) && has(bareOps, "VOICE"), "no head.json: the panel paints without the head");

// the knobs move the head and their values
msg(m, "voice", -0.45); msg(m, "larynx", 1.6); msg(m, "jaw", 1.0); msg(m, "breath", 12); msg(m, "folds", 1); msg(m, "tongue", 1); msg(m, "vibrato", 40);
const moved = paintOps(m);
save("panel_moved.json", moved);
expect(["low bass", "16 mm low", "1.0 cm", "strong", "breathy 100%", "soft", "40 c"].every(l => has(moved, l)), "values follow the knobs (" + txt(moved) + ")");
expect(clean(moved) && inside(moved), "moved: nothing undefined, nothing outside");
msg(m, "folds", -1); msg(m, "voice", 0.5); msg(m, "larynx", 0); msg(m, "gain", 6);
const other = paintOps(m);
save("panel_other.json", other);
expect(has(other, "pressed 100%") && has(other, "high tenor") && has(other, "high") && has(other, "+6.0 dB") && clean(other), "pressed, high tenor, larynx high, gain +6");

// repaints: echoes of the same value repaint nothing (but the head's knobs always repaint: the head moves smoothly)
m.ops.length = 0;
msg(m, "vibrato", 40); msg(m, "vibrato", "x"); msg(m, "nosuch", 3); msg(m, "count", -2);
expect(redraws(m) === 1, "an echo, a non-number, an unknown name: no repaint; a new note count: one (" + redraws(m) + ")");
m.ops.length = 0; msg(m, "count", -2);
expect(redraws(m) === 0, "the same note count again: no repaint");

// vowels
for (let i = 0; i < 4; i++) {
    m.sent.length = 0;
    const r = m.ctx.vowelRect(i); m.ctx.onclick(r[0] + r[2] / 2, r[1] + r[3] / 2, 1, 0, 0, 0, 0, 0);
    expect(i === 0 ? m.sent.length === 0 : m.sent.join() === "p vowel " + i, "a click on vowel " + i + ": " + (m.sent.join() || "nothing (lit)"));
    msg(m, "vowel", i);
    const v = paintOps(m);
    if (i === 2) save("panel_ee.json", v);
    if (!clean(v) || !inside(v)) expect(false, "vowel " + i + " paints cleanly");
}

// render: Render, the progress, done, the take, Play; an error
msg(m, "syl", 13, "beau-ti-ful dra-gon / ...");
msg(m, "count", 13);
const ready = paintOps(m);
expect(has(ready, "13 syl · 13 notes") && has(ready, "beau-ti-ful dra-gon / ..."), "header and syllable splits (" + txt(ready) + ")");
m.sent.length = 0;
let r = m.ctx.renderRect(); m.ctx.onclick(r[0] + 5, r[1] + 5, 1, 0, 0, 0, 0, 0);
expect(m.sent.join() === "render", "Render: render");
msg(m, "progress", 1, 2);
const sing = paintOps(m);
save("panel_render.json", sing);
expect(has(sing, "SUNG 1 OF 2 LINES"), "progress: SUNG 1 OF 2 LINES");
m.sent.length = 0; m.ctx.onclick(r[0] + 5, r[1] + 5, 1, 0, 0, 0, 0, 0);
expect(m.sent.length === 0, "Render while singing: nothing");
r = m.ctx.stopRect(); m.ctx.onclick(r[0] + 5, r[1] + 5, 1, 0, 0, 0, 0, 0);
expect(m.sent.join() === "stop", "Stop while singing: stop");
msg(m, "early", 1); msg(m, "done", "/x/y.wav", 9.4, 142); msg(m, "take", 9.4);
const done = paintOps(m);
save("panel_take.json", done);
expect(has(done, "READY") && has(done, "9.4 s  rendered in 2:22") && has(done, "drop it 1 bar before the clip"), "done: READY, the take's length, render time and start (" + txt(done) + ")");
m.sent.length = 0; r = m.ctx.playRect(); m.ctx.onclick(r[0] + 5, r[1] + 5, 1, 0, 0, 0, 0, 0);
expect(m.sent.join() === "play", "Play: play");
m.ops.length = 0; msg(m, "playpos", 0.0); msg(m, "playpos", 0.1); msg(m, "playpos", 0.2);
expect(redraws(m) === 1, "play position: one repaint when playing starts, none while it runs");
m.sent.length = 0; m.ctx.onclick(r[0] + 5, r[1] + 5, 1, 0, 0, 0, 0, 0);
expect(m.sent.join() === "stoptake" && has(paintOps(m), "Stop"), "while playing: the button reads Stop and stops the take");
msg(m, "error", "not", "in", "the", "dictionary:", "zzyzx");
const err = paintOps(m);
save("panel_error.json", err);
m.sent.length = 0; r = m.ctx.syncRect(); m.ctx.onclick(r[0] + 5, r[1] + 5, 1, 0, 0, 0, 0, 0);
expect(m.sent.join() === "p takesync 1", "Sync off: a click turns it on (" + m.sent.join() + ")");
msg(m, "takesync", 1); m.sent.length = 0; m.ctx.onclick(r[0] + 5, r[1] + 5, 1, 0, 0, 0, 0, 0);
expect(m.sent.join() === "p takesync 0" && has(paintOps(m), "Sync"), "Sync on: lit, a click turns it off");
expect(has(err, "ERROR") && clean(err) && maxErrors.length === 0, "an error is shown in the panel (not only in the Max window)");
msg(m, "unknown", "zzyzx");
expect(has(paintOps(m), "not in the dictionary: zzyzx"), "unknown words are named under the lyrics");
m.sent.length = 0; m.ctx.onclick(274, 60, 1, 0, 0, 0, 0, 0); m.ctx.onclick(452, 51, 1, 0, 0, 0, 0, 0); m.ctx.onclick(400, 133, 1, 0, 0, 0, 0, 0); m.ctx.onclick(100, 40, 1, 0, 0, 0, 0, 0);
expect(m.sent.length === 0, "a click on a dial or in the lyrics sends nothing (Live's dials, the textedit)");

console.log(failures ? `\n${failures} failed` : "\npanel: all checks passed");
process.exit(failures ? 1 : 0);
