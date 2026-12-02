// speaker.press.js - when the live preview sounds (a [js] object; Max 8 / ES5, plain ASCII).
// The preview holds a vowel while a MIDI key is down (at that key's pitch; the last key held wins) or for HOLD_MS
// after any knob moves (at the last pitch), so turning a knob is heard at once.
// in:  key <pitch> <velocity>   (from notein; velocity 0 = released)
//      knob                     (a Live parameter changed)
//      armed <0|1>              (knobs only sound once the device has loaded: not when Live restores them)
// out: note <pitch> | press <0|1>   -> speaker~

inlets = 1;
outlets = 1;

var HOLD_MS = 600;
var held = [];          // the keys down, oldest first
var armedOn = 0, knobOn = 0, pressed = 0;
var timer = new Task(release, this);

function update() {
    var p = held.length > 0 || knobOn ? 1 : 0;
    if (p !== pressed) { pressed = p; outlet(0, "press", p); }
}
function release() { knobOn = 0; update(); }

function key(pitch, vel) {
    var i = held.indexOf(pitch);
    if (i >= 0) held.splice(i, 1);
    if (vel > 0) held.push(pitch);
    if (held.length > 0) outlet(0, "note", held[held.length - 1]);
    update();
}

function knob() {
    if (!armedOn) return;
    knobOn = 1;
    timer.cancel();
    timer.schedule(HOLD_MS);
    update();
}

function armed(v) { armedOn = v ? 1 : 0; }
