// Offline check of speaker.node.js (Node, outside Max): a stand-in for Max's max-api module feeds it what the patch
// would (lyrics, knobs, Render, the clip's notes) and checks what it answers: the syllable count, a refused job (too few
// notes, an unknown word), then a real render through speaker-render (SPEAKER_RENDER: the bundle's launcher, or a
// shell script that runs prototype/render_job.py) with a take in ~/Music/Speaker Takes.
//   SPEAKER_RENDER=<launcher> node check_node.js <speaker.node.js>
"use strict";
const fs = require("fs");
const path = require("path");
const os = require("os");
const Module = require("module");

let failures = 0;
function expect(ok, what) { console.log(`  [${ok ? " ok " : "FAIL"}] ${what}`); if (!ok) failures++; }

const handlers = {}, out = [];
const waiters = [];
const maxApi = {
    addHandler: (name, fn) => { handlers[name] = fn; },
    outlet: (...a) => { out.push(a); waiters.slice().forEach(w => w(a)); },
    post: (...a) => console.log("    max: " + a.join(" ")),
};
const origLoad = Module._load;
Module._load = function (req, ...rest) { return req === "max-api" ? maxApi : origLoad.call(this, req, ...rest); };
require(path.resolve(process.argv[2]));

function waitFor(pred, ms) {
    return new Promise((resolve) => {
        const hit = out.find(pred);
        if (hit) return resolve(hit);
        const t = setTimeout(() => { waiters.splice(waiters.indexOf(w), 1); resolve(null); }, ms);
        const w = a => { if (pred(a)) { clearTimeout(t); waiters.splice(waiters.indexOf(w), 1); resolve(a); } };
        waiters.push(w);
    });
}

(async () => {
    // the syllables, as typed
    handlers.lyrics("Hello my darling\nzzyzx");
    let syl = await waitFor(a => a[0] === "syl", 60000);
    expect(syl && syl[1] === 5, "lyrics: 'Hello my darling / zzyzx': " + (syl ? syl.slice(1).join(" ") : "no answer"));
    let unk = await waitFor(a => a[0] === "unknown", 1000);
    expect(unk && unk[1] === "zzyzx", "the unknown word is named (" + (unk || []).join(" ") + ")");
    // an unknown word refuses the render
    out.length = 0;
    handlers.render();
    expect(out.some(a => a[0] === "getnotes"), "Render asks Live for the notes");
    handlers.notes(120, 0, 1, 50, 1, 1, 52, 2, 1, 53, 3, 1, 55, 4, 1, 57, 5, 1, 55);
    let err = await waitFor(a => a[0] === "error", 2000);
    expect(err && /dictionary: zzyzx/.test(err[1]), "an unknown word refuses the render (" + (err || []).join(" ") + ")");
    // too few notes
    out.length = 0;
    handlers.lyrics("Hello my darling");
    await waitFor(a => a[0] === "syl", 60000);
    handlers.render();
    handlers.notes(120, 0, 1, 50, 1, 1, 52);
    err = await waitFor(a => a[0] === "error", 2000);
    expect(err && /5 syllables but only 2 notes/.test(err[1]), "too few notes: " + (err || []).join(" "));
    // notes starting together (a chord, a doubled note): one is sung, no zero-length note reaches the render
    out.length = 0;
    handlers.lyrics("my"); await waitFor(a => a[0] === "syl" && a[1] === 1, 60000);
    out.length = 0;
    handlers.render(); handlers.notes(120, 0, 1, 50, 0, 1, 50, 0, 1, 45);
    const dd = await waitFor(a => a[0] === "done" || a[0] === "error", 900000);
    expect(dd && dd[0] === "done", "a doubled note and a chord: sung as one note (" + (dd || []).join(" ") + ")");
    out.length = 0;
    handlers.lyrics("Hello my darling"); await waitFor(a => a[0] === "syl" && a[1] === 5, 60000);
    // a real render: 5 syllables on 5 notes (90 bpm), deep voice, some vibrato
    out.length = 0;
    handlers.set("voice", -0.25); handlers.set("vibrato", 25);
    handlers.render();
    handlers.notes(90, 0, 0.5, 50, 0.5, 0.5, 52, 1, 1, 53, 2, 0.5, 52, 2.5, 1.5, 50);
    const done = await waitFor(a => a[0] === "done" || a[0] === "error", 900000);
    expect(done && done[0] === "done", "renders: " + (done || []).join(" "));
    if (done && done[0] === "done") {
        const wav = done[1];
        expect(wav.indexOf(path.join(os.homedir(), "Music", "Speaker Takes")) === 0 && fs.existsSync(wav) && fs.statSync(wav).size > 100000,
               "the take is in ~/Music/Speaker Takes (" + wav + ")");
        expect(out.some(a => a[0] === "progress" && a[1] === 1) && out.some(a => a[0] === "take" && a[1] === wav), "progress, then the take for speaker~");
        const side = JSON.parse(fs.readFileSync(wav + ".json", "utf8"));
        const early = out.find(a => a[0] === "early");
        const bar = 4 * 60 / 90;
        expect(side.start <= 0 && Math.abs(side.start / bar - Math.round(side.start / bar)) < 1e-9 && early && early[1] === Math.round(-side.start / bar),
               "the take starts on a bar line at the clip's start or whole bars before it (" + side.start + " s), and the panel is told (" + (early || []).join(" ") + ")");
        expect([1, 2, 4, 8, 16].indexOf(side.bars) >= 0 && Math.abs(side.seconds - side.bars * bar) < 1.5 / 44100,
               "the take is exactly " + side.bars + " bars of 4/4 at the clip's tempo (" + side.seconds + " s), so Live reads its tempo right");
    }
    {   // a first note a bar in: the take starts at the clip's start (silence before the breath)
        out.length = 0;
        handlers.lyrics("my"); await waitFor(a => a[0] === "syl" && a[1] === 1, 60000);
        handlers.render(); handlers.notes(120, 4, 1, 50);
        const d2 = await waitFor(a => a[0] === "done" || a[0] === "error", 900000);
        const e2 = out.find(a => a[0] === "early");
        expect(d2 && d2[0] === "done" && e2 && e2[1] === 0 && d2[2] > 2.0, "first note at 2 s: the take starts at the clip's start (" + (d2 || []).join(" ") + ")");
    }
    console.log(failures ? `\n${failures} failed` : "\nnode: all checks passed");
    process.exit(failures ? 1 : 0);
})();
