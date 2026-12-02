// speaker.live.js - Speaker's window on Live (a [js] object; Max 8 / ES5, plain ASCII): the notes of the MIDI clip
// shown in Live's clip view, for the render, and their count, for the panel's header.
// in:  getnotes      read the clip now: out "notes <tempo> <start dur pitch> ..." (beats) or "error <text>"; the clip is
//                    remembered as the take's (where it lies: Arrangement or Session)
//      count         (every second, from a metro) out "count <n>" (-1: no MIDI clip in the clip view)
//      takeinfo <start beats> <tempo>   the take just made: where it starts in the clip's beats (0 or before), its tempo
//      takesync <0|1>  the Sync switch: while on, 25 times a second while Live plays the take's clip (an Arrangement
//                    clip: Live's playhead anywhere; a Session clip: while that clip plays), out "sync <beats into the
//                    take>" and "syncplay 1"; "syncplay 0" when it stops (speaker~ plays the take in time: takesync.h)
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

var take = { id: 0, arr: 0, start: 0, marker: 0, tstart: 0, have: 0 };
var pending = null;

function getnotes() {
    var c = clipApi();
    if (!c) { outlet(0, "error", "open the MIDI clip to sing in Live's clip view"); return; }
    // where this clip lies (an Arrangement clip: its place on the timeline; its start marker)
    var p = String(c.unquotedpath || c.path || "");
    pending = { id: Number(c.id), arr: p.indexOf("arrangement_clips") >= 0 ? 1 : 0,
                start: Number(c.get("start_time")[0]) || 0, marker: Number(c.get("start_marker")[0]) || 0 };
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


// ------------------------------------------------------------------------------------------------- synced playback
var syncOn = 0, wasPlaying = 0, song = null, clipObj = null;
var poller = new Task(poll, this);
poller.interval = 40;

function takeinfo(startBeats, tempo) {
    if (!pending) return;
    take = { id: pending.id, arr: pending.arr, start: pending.start, marker: pending.marker, tstart: startBeats, have: 1 };
    clipObj = null;
    outlet(0, "taketempo", tempo);
}

function takesync(v) {
    syncOn = v ? 1 : 0;
    if (syncOn) poller.repeat(); else { poller.cancel(); stopSync(); }
}

function stopSync() { if (wasPlaying) { wasPlaying = 0; outlet(0, "syncplay", 0); } }

function poll() {
    if (!take.have) { stopSync(); return; }
    if (!song) song = new LiveAPI("live_set");
    var beats = null;
    if (Number(song.get("is_playing")[0]) === 1) {
        if (take.arr) {
            beats = Number(song.get("current_song_time")[0]) - take.start + take.marker;    // the clip's own beats
        } else {
            if (!clipObj) clipObj = new LiveAPI("id " + take.id);
            if (clipObj && Number(clipObj.id) !== 0 && Number(clipObj.get("is_playing")[0]) === 1)
                beats = Number(clipObj.get("playing_position")[0]);
        }
    }
    if (beats === null) { stopSync(); return; }
    outlet(0, "sync", beats - take.tstart);
    if (!wasPlaying) { wasPlaying = 1; outlet(0, "syncplay", 1); }
}
