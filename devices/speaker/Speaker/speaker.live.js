// speaker.live.js - Speaker's window on Live (a [js] object; Max 8 / ES5, plain ASCII): the notes of the MIDI clip
// shown in Live's clip view, for the render, and their count, for the panel's header.
// in:  getnotes      read the clip now: out "notes <tempo> <start dur pitch> ..." (beats) or "error <text>"
//      count         (every second, from a metro) out "count <n>" (-1: no MIDI clip in the clip view)
// The clip is the one in Live's clip view (live_set view detail_clip): click the MIDI clip to sing, then Render.

inlets = 1;
outlets = 1;

function clipApi() {
    var c = new LiveAPI("live_set view detail_clip");
    if (!c || c.id == 0) return null;
    var midi = c.get("is_midi_clip");
    if (!midi || midi[0] != 1) return null;
    return c;
}

// Live 11: get_notes_extended answers a dictionary as JSON; older Lives: "notes n note p s d v m ... done"
function readNotes(c) {
    var len = c.get("length")[0];
    var res = [];
    var raw = c.call("get_notes_extended", 0, 128, 0, len);
    if (raw && typeof raw === "string" && raw.charAt(0) === "{") {
        var d = JSON.parse(raw);
        var ns = d.notes || [];
        for (var i = 0; i < ns.length; i++) {
            if (ns[i].mute) continue;
            res.push([ns[i].start_time, ns[i].duration, ns[i].pitch]);
        }
        return res;
    }
    var old = c.call("get_notes", 0, 0, len, 128);
    for (var k = 0; k + 5 < old.length; k++) {
        if (old[k] === "note") { res.push([old[k + 2], old[k + 3], old[k + 1]]); k += 5; }
    }
    return res;
}

function getnotes() {
    var c = clipApi();
    if (!c) { outlet(0, "error", "open the MIDI clip to sing in Live's clip view"); return; }
    var ns = readNotes(c);
    if (!ns.length) { outlet(0, "error", "the clip has no notes"); return; }
    var tempo = new LiveAPI("live_set").get("tempo")[0];
    var out = ["notes", tempo];
    for (var i = 0; i < ns.length; i++) out.push(ns[i][0], ns[i][1], ns[i][2]);
    outlet(0, out);
}

var lastCount = -2;
function count() {
    var c = clipApi();
    var n = c ? readNotes(c).length : -1;
    if (n !== lastCount) { lastCount = n; outlet(0, "count", n); }
}
