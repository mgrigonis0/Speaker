// Offline check of speaker.lyrics.js (Node): the lyrics box's memory. A stand-in textedit and pattr wired as
// tools/build_device.py wires them (the pattr echoes what it stores), then: typing, deleting, a loaded set, the
// pattr's 0 before anything was stored, the render helper's late start.
//   node check_lyrics.js <speaker.lyrics.js>
"use strict";
const fs = require("fs");
const vm = require("vm");

let failures = 0;
function expect(ok, what) { console.log(`  [${ok ? " ok " : "FAIL"}] ${what}`); if (!ok) failures++; }
const src = fs.readFileSync(process.argv[2], "utf8");
expect(!/[^\x00-\x7f]/.test(src), "plain ASCII");

const box = { sets: [] }, node = [], pattr = { value: 0 };
let ctx;
function send(inlet, name, ...args) {            // Max calls a function named like the message, else anything()
    ctx.inlet = inlet; ctx.messagename = name;
    if (typeof name === "number") { (Number.isInteger(name) ? ctx.msg_int : ctx.msg_float)(name); return; }
    if (typeof ctx[name] === "function" && name !== "anything") ctx[name](...args); else ctx.anything(...args);
}
ctx = {
    inlets: 1, outlets: 1, inlet: 0, messagename: "", post: () => {},
    arrayfromargs: a => Array.prototype.slice.call(a),
    outlet: (i, ...a) => {
        const flat = a.length === 1 && Array.isArray(a[0]) ? a[0] : a;
        if (i === 0) box.sets.push(flat.slice(1).join(" "));
        if (i === 1) { pattr.value = flat[0]; send(1, pattr.value); }   // the pattr outputs what it stores
        if (i === 2) node.push(flat.slice(1).join(" "));
    },
    encodeURIComponent, decodeURIComponent, String, Array,
};
vm.createContext(ctx);
vm.runInContext(src, ctx);

send(1, 0);                                       // the pattr's 0 at load (nothing stored yet)
expect(box.sets.length === 0 && node.length === 0, "the pattr's 0 writes nothing into the box (no stray 0)");
for (const t of ["why ", "why do ", "why do you ", "why do yo", "why do y", "why do you know", "why do you know / give me"]) send(0, "text", t);
expect(box.sets.length === 0, "typing and deleting never write back into the box (" + box.sets.length + " writes)");
expect(node[node.length - 1] === "why do you know / give me", "the render helper gets the text as typed: " + node[node.length - 1]);
expect(/^L:[^ "]*$/.test(pattr.value), "stored as one safe word: " + pattr.value);
const saved = pattr.value;
const n0 = node.length;
send(0, "text", "why do you know / give me");
expect(node.length === n0, "the same text again: nothing sent");

// a loaded set: the pattr outputs the saved value into a fresh script
vm.runInContext(src, ctx);
box.sets.length = 0; node.length = 0;
send(1, saved);
expect(box.sets.length === 1 && box.sets[0] === "why do you know / give me", "a loaded set fills the box: " + box.sets[0]);
expect(node[0] === "why do you know / give me", "and tells the render helper");
send(0, "resend");
expect(node.length === 2 && node[1] === node[0], "resend (the helper started late): the lyrics again");
send(0, "text", "why do you know / give me");
expect(box.sets.length === 1 && node.length === 2, "the box's own echo after a load: nothing");
vm.runInContext(src, ctx); box.sets.length = 0; send(1, "symbol", saved);
expect(box.sets[0] === "why do you know / give me", "the value as 'symbol <it>' works too");
// punctuation survives storing; on a reload commas are left out (Max would show them escaped)
send(0, "text", "Hello, my \"darling\"; yes");
const p2 = pattr.value;
vm.runInContext(src, ctx); box.sets.length = 0; send(1, p2);
expect(box.sets[0] === "Hello my darling yes", "a reload shows plain words: " + box.sets[0]);

console.log(failures ? `\n${failures} failed` : "\nlyrics: all checks passed");
process.exit(failures ? 1 : 0);
