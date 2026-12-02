// speaker.lyrics.js - the lyrics box's memory (a [js] object; Max 8 / ES5, plain ASCII).
// The textedit's text goes to the render helper as it is typed and is kept in the Live set by [pattr lyrics] in a
// safe form (one word, URL-escaped: no spaces, quotes or commas for Max to quote). Only text coming back from the set
// (a loaded set, an undo) is written into the box: never what was just typed, so typing is never disturbed.
// Lines of the song are separated with "/" (the box has no new lines: Return just ends the typing).
// in 0: text <the box's text>      (the textedit, 300 ms after the last key, and on Return)
//       resend                     (the render helper has started: send it the lyrics again)
// in 1: <stored>                   (the pattr: a loaded set's value, or the echo of what was stored)
// out 0: set <words>  -> the textedit        out 1: <stored> -> the pattr        out 2: lyrics <text> -> speaker.node.js

inlets = 2;
outlets = 3;

var current = "";
var stored = "";

function encode(t) { return "L:" + encodeURIComponent(t); }

function text() {
    var a = arrayfromargs(arguments), t = a.join(" ");
    if (t === current) return;
    current = t;
    stored = encode(t);
    outlet(2, "lyrics", t);
    outlet(1, stored);
}

function resend() { outlet(2, "lyrics", current); }

function anything() {
    if (inlet !== 1) return;
    var a = arrayfromargs(arguments);
    var v = (messagename === "symbol" || messagename === "list") ? a.join(" ") : (a.length ? messagename + " " + a.join(" ") : messagename);
    restore(String(v));
}
function msg_int(v) { }        // the pattr's 0 before anything was stored
function msg_float(v) { }

function restore(v) {
    if (v === stored || v.substr(0, 2) !== "L:") return;
    var t;
    try { t = decodeURIComponent(v.substr(2)); } catch (e) { return; }
    stored = v;
    current = t;
    // the words one by one (a symbol with spaces would be shown in quotes); commas, semicolons, quotes and
    // backslashes left out (Max would show them escaped)
    var words = t.replace(/[,;"\\]/g, " ").split(/\s+/), out = ["set"];
    for (var i = 0; i < words.length; i++) if (words[i].length) out.push(words[i]);
    outlet(0, out);
    outlet(2, "lyrics", t);
}
