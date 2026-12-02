// Offline check of speaker.live.js (Node): a stand-in Live API with an Arrangement clip and a Session clip. Checks the
// notes it reads, and the synced playback: where in the take Live is ("sync <beats>"), "syncplay" on and off.
//   node check_live.js <speaker.live.js>
"use strict";
const fs = require("fs");
const vm = require("vm");

let failures = 0;
function expect(ok, what) { console.log(`  [${ok ? " ok " : "FAIL"}] ${what}`); if (!ok) failures++; }
const src = fs.readFileSync(process.argv[2], "utf8");
expect(!/[^\x00-\x7f]/.test(src), "plain ASCII");

function setup(arr) {
    const live = { playing: 0, songTime: 0, tempo: 120 };
    const clip = { id: 42, arr, start_time: arr ? 16 : 0, start_marker: arr ? 2 : 0, is_playing: 0, playing_position: 0,
        notes: [[2, 1, 50], [3, 1, 52]] };
    function LiveAPI(a, b) {
        const path = typeof a === "string" ? a : b;
        if (path === "live_set view detail_clip" || path === "id 42") {
            this.id = 42;
            this.path = arr ? '"live_set tracks 0 arrangement_clips 0"' : '"live_set tracks 0 clip_slots 0 clip"';
            this.unquotedpath = this.path.replace(/"/g, "");
            this.get = (p) => p === "is_midi_clip" ? [1] : p === "length" ? [8] : [clip[p]];
            this.call = (m) => m === "get_notes_extended"
                ? JSON.stringify({ notes: clip.notes.map(n => ({ start_time: n[0], duration: n[1], pitch: n[2], mute: 0 })) }) : [];
        } else if (path === "live_set") {
            this.id = 1;
            this.get = (p) => p === "is_playing" ? [live.playing] : p === "current_song_time" ? [live.songTime] : p === "tempo" ? [live.tempo] : [0];
        } else this.id = 0;
    }
    const sent = [];
    const tasks = [];
    function Task(fn) { this.fn = fn; tasks.push(this); this.on = false; }
    Task.prototype.repeat = function () { this.on = true; };
    Task.prototype.cancel = function () { this.on = false; };
    const ctx = { LiveAPI, Task, inlets: 1, outlets: 1, post: () => {}, outlet: (i, ...a) => sent.push((Array.isArray(a[0]) ? a[0] : a).join(" ")),
        JSON, String, Number, Math };
    vm.createContext(ctx);
    vm.runInContext(src, ctx);
    const tick = () => tasks.forEach(t => { if (t.on) t.fn(); });
    return { ctx, sent, live, clip, tick };
}

for (const arr of [1, 0]) {
    const name = arr ? "Arrangement" : "Session";
    const T = setup(arr);
    T.ctx.getnotes();
    expect(T.sent[0] === "notes 120 2 1 50 3 1 52", name + ": notes read (" + T.sent[0] + ")");
    T.ctx.takeinfo(-4, 120);                          // the take starts 1 bar before the clip's beat 0
    expect(T.sent.indexOf("taketempo 120") >= 0, name + ": the take's tempo to speaker~");
    T.ctx.takesync(1); T.sent.length = 0;
    T.tick();
    expect(T.sent.length === 0, name + ": Live stopped: nothing");
    T.live.playing = 1;
    if (arr) T.live.songTime = 15.5;                  // clip at 16 with start marker 2: clip beat 1.5
    else { T.clip.is_playing = 1; T.clip.playing_position = 1.5; }
    T.tick();
    expect(T.sent.join() === "sync 5.5,syncplay 1", name + ": playing at clip beat 1.5 -> 5.5 beats into the take (" + T.sent.join() + ")");
    T.sent.length = 0;
    if (arr) T.live.songTime = 13; else T.clip.playing_position = -1;   // before the clip: the take's breath
    T.tick();
    expect(T.sent.join() === "sync 3", name + ": a moment before the clip -> 3 beats in (" + T.sent.join() + ")");
    T.sent.length = 0;
    if (arr) T.live.playing = 0; else T.clip.is_playing = 0;
    T.tick();
    expect(T.sent.join() === "syncplay 0", name + ": stopped -> syncplay 0 (" + T.sent.join() + ")");
    T.live.playing = 1; T.clip.is_playing = 1; T.tick(); T.sent.length = 0;
    T.ctx.takesync(0);
    expect(T.sent.join() === "syncplay 0", name + ": Sync off -> syncplay 0");
}
console.log(failures ? `\n${failures} failed` : "\nlive: all checks passed");
process.exit(failures ? 1 : 0);
