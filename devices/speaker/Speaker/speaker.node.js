// speaker.node.js - Speaker's helper in Max's own Node (node.script, built into Max 8; no packages). It runs the render
// program that ships in the device folder (speaker-render: the body's Python model, bundled; nothing is installed and
// nothing connects anywhere) and turns the lyrics, the clip's notes and the knobs into a render job.
//
// in:  lyrics <text>                 the lyrics box (the song's lines separated with "/"); counted at once (speaker-render --syllables)
//      notes <tempo> <s d p ...>      the clip's notes from speaker.live.js (start / duration in beats, pitch)
//      set <name> <value>             a knob (voice larynx jaw breath folds vibrato tongue)
//      render | stop
// out: syl <total> <split text>      the syllable count and the written words' splits, for the panel
//      unknown <words>                words the dictionary does not know (they cannot be sung yet)
//      progress <k> <n>               k of the n lines are sung (they are sung side by side, one per core)      done <path> <seconds> <render seconds>
//      early <bars>                   the take starts this many bars before the clip (its first breath); 0: at its start
//      take <path>                    (to speaker~) load it            error <text>
//      ready                          (once, at start) the patch sends the lyrics again
//      takeinfo <beats> <tempo>       (to speaker.live.js) where the take starts in the clip's beats, its tempo
// Takes go to ~/Music/Speaker Takes/ (the user adds the folder to Live's browser and drags them onto an audio track).
"use strict";
const maxApi = require("max-api");
const { spawn } = require("child_process");
const fs = require("fs");
const os = require("os");
const path = require("path");

const RENDER = process.env.SPEAKER_RENDER || path.join(__dirname, "speaker-render");   // (the env: tests only)
const TAKES = path.join(os.homedir(), "Music", "Speaker Takes");
const TMP = path.join(os.tmpdir(), "speaker-device");
fs.mkdirSync(TMP, { recursive: true });

let lyrics = "";
let lines = [];            // [{line, n, words: [{w, n, known, split}]}] from --syllables
let notes = null;          // {tempo, list: [[start, dur, pitch], ...]} (beats)
const knobs = { voice: 0, larynx: 0.8, jaw: 0, breath: 5.7, folds: 0, vibrato: 18, tongue: -1 };
let child = null;
let sylTimer = null;

// the knobs as the model's switches (the same mapping as the live preview, source/core/preview.h)
function settings() {
    const s = {
        V2_LARYNX: knobs.larynx, SPEAKER_BREATH_P: knobs.breath, SPEAKER_VIB2_EXT: knobs.vibrato,
        SPEAKER_CBODY: knobs.tongue,
    };
    if (Math.abs(knobs.voice) > 1e-6) s.V2_VOICE = knobs.voice;
    if (knobs.jaw > 1e-6) s.SPEAKER_SINGJAW = knobs.jaw;
    if (knobs.folds > 0) s.V2_AADD = 0.12 * knobs.folds;                 // breathy: a rest gap up to 0.12 cm^2
    if (knobs.folds < 0) s.V2_GEO_CHINK = 0.5 * (1 + knobs.folds);       // pressed: the chink closes (male 0.5)
    return s;
}

function runSyllables() {
    const f = path.join(TMP, "lyrics.txt");
    fs.writeFileSync(f, lyrics, "utf8");
    const p = spawn(RENDER, ["--syllables", f]);
    let out = "";
    p.stdout.on("data", (d) => { out += d.toString(); });
    p.on("error", (e) => maxApi.outlet("error", "the render program is missing: " + e.message));
    p.on("close", () => {
        const last = out.trim().split("\n").pop();
        try {
            lines = JSON.parse(last).lines;
        } catch (e) { return; }
        const total = lines.reduce((a, l) => a + l.n, 0);
        const split = lines.map((l) => l.words.map((w) => w.split + (w.known ? "" : "?")).join(" ")).join("  /  ");
        maxApi.outlet("syl", total, split);
        const unk = [];
        lines.forEach((l) => l.words.forEach((w) => { if (!w.known) unk.push(w.w); }));
        maxApi.outlet("unknown", unk.length ? unk.join(" ") : "-");
    });
}

maxApi.addHandler("lyrics", (...a) => {
    lyrics = a.join(" ").replace(/\r\n?/g, "\n").replace(/\s*\/\s*/g, "\n");   // the song's lines: "/" (or new lines)
    clearTimeout(sylTimer);
    sylTimer = setTimeout(runSyllables, 300);
});

maxApi.addHandler("set", (name, v) => { if (name in knobs && isFinite(v)) knobs[name] = Number(v); });

maxApi.addHandler("notes", (tempo, ...a) => {
    const list = [];
    for (let i = 0; i + 2 < a.length; i += 3) list.push([Number(a[i]), Number(a[i + 1]), Number(a[i + 2])]);
    // one voice sings one note at a time: notes starting together (a chord, a doubled note) -> the highest one
    list.sort((x, y) => x[0] - y[0] || y[2] - x[2]);
    const mono = [];
    for (const n of list) {
        if (mono.length && n[0] - mono[mono.length - 1][0] < 1e-4) continue;
        if (n[1] > 1e-4) mono.push(n);
    }
    if (mono.length < list.length)
        maxApi.post(`speaker: ${list.length - mono.length} note(s) start together with another one: the highest of each is sung`);
    maxApi.post(`speaker: ${mono.length} notes at ${Number(tempo)} bpm`);
    notes = { tempo: Number(tempo), list: mono };
    if (pending) { pending = false; startRender(); }
});

// the job: lyric line k takes the next notes, one per syllable; a phrase starts on its first note's beat; inside a
// phrase each note lasts until the next one starts (rests are held through: legato), the last one its own length
function job() {
    if (!lines.length) throw new Error("no lyrics");
    if (!notes || !notes.list.length) throw new Error("no notes: open the MIDI clip to sing in Live's clip view");
    const unknown = [];
    lines.forEach((l) => l.words.forEach((w) => { if (!w.known) unknown.push(w.w); }));
    if (unknown.length) throw new Error("not in the dictionary: " + unknown.join(", "));
    const spb = 60 / notes.tempo, phrases = [];
    let k = 0;
    for (const l of lines) {
        if (k + l.n > notes.list.length) throw new Error(`"${l.line}": ${l.n} syllables but only ${notes.list.length - k} notes left`);
        const ns = notes.list.slice(k, k + l.n);
        const nn = ns.map((n, j) => [n[2], (j + 1 < ns.length ? ns[j + 1][0] - n[0] : n[1]) * spb]);
        phrases.push({ text: l.line, t0: ns[0][0] * spb, notes: nn });
        k += l.n;
    }
    return { phrases, tempo: notes.tempo, settings: settings() };
}

let pending = false;
function startRender() {
    let j;
    try { j = job(); } catch (e) { maxApi.outlet("error", e.message); return; }
    fs.mkdirSync(TAKES, { recursive: true });
    const d = new Date(), z = (v) => String(v).padStart(2, "0");      // local time
    const stamp = `${d.getFullYear()}${z(d.getMonth() + 1)}${z(d.getDate())}-${z(d.getHours())}${z(d.getMinutes())}${z(d.getSeconds())}`;
    const words = j.phrases[0].text.replace(/[^A-Za-z0-9 ]/g, "").split(" ").slice(0, 4).join(" ");
    const out = path.join(TAKES, `${stamp} ${words}.wav`);
    const jf = path.join(TMP, "job.json");
    fs.writeFileSync(jf, JSON.stringify(j));
    maxApi.outlet("progress", 0, j.phrases.length);
    child = spawn(RENDER, [jf, out]);
    let buf = "", err = "";
    child.stdout.on("data", (d) => {
        buf += d.toString();
        let i;
        while ((i = buf.indexOf("\n")) >= 0) {
            const line = buf.slice(0, i).trim(); buf = buf.slice(i + 1);
            let m;
            if ((m = line.match(/^speaker: phrase (\d+) of (\d+)/))) maxApi.outlet("progress", Number(m[1]), Number(m[2]));
            else if ((m = line.match(/^speaker: done (.+) ([\d.]+) ([\d.]+)$/))) {
                let early = 0;                                   // whole bars the take starts before the clip
                try {
                    const side = JSON.parse(fs.readFileSync(m[1] + ".json", "utf8"));
                    early = Math.max(0, Math.round(-side.start / (4 * 60 / side.tempo)));
                } catch (e) { }
                maxApi.outlet("early", early);
                try {                                            // where the take starts in the clip's beats, its tempo
                    const side = JSON.parse(fs.readFileSync(m[1] + ".json", "utf8"));
                    maxApi.outlet("takeinfo", side.start * side.tempo / 60, side.tempo);
                } catch (e) { }
                maxApi.outlet("done", m[1], Number(m[2]), Number(m[3]));
                maxApi.outlet("take", m[1]);
            } else if ((m = line.match(/^speaker: error (.*)$/))) maxApi.outlet("error", m[1]);
        }
    });
    child.stderr.on("data", (d) => { err = (err + d.toString()).slice(-2000); });
    child.on("error", (e) => maxApi.outlet("error", "the render program is missing: " + e.message));
    child.on("close", (code, sig) => {
        if (sig) maxApi.outlet("error", "stopped");
        else if (code !== 0 && err) maxApi.post("speaker-render: " + err);
        child = null;
    });
}

maxApi.addHandler("render", () => {
    if (child) return;
    pending = true;                                   // speaker.live.js answers with the notes, then it starts
    maxApi.outlet("getnotes");
});
maxApi.addHandler("stop", () => { if (child) child.kill(); });

maxApi.post("speaker.node.js ready: takes go to " + TAKES);
maxApi.outlet("ready");                                  // the lyrics come again (they may have been sent before this started)
