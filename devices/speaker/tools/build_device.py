#!/usr/bin/env python3
"""Generate the Speaker Max for Live device (never hand-edit the outputs).

Writes devices/speaker/Speaker/Speaker.maxpat (plain patcher) and Speaker.amxd (the same, as a Live instrument).
Pshaper's generator (Cshaper's, Tshaper's, Lifegiver-audio's), for an instrument on a MIDI track.

Sound:    speaker~ (the live preview and the take player) -> plugout~. No audio in.
Preview:  notein -> speaker.press.js ("key p v") and every Live parameter's change ("knob") -> speaker.press.js ->
          "note p" / "press 0|1" -> speaker~: a held key sings the chosen vowel at its pitch; a turned knob sings it
          for 600 ms. Knobs only sound once the device has loaded (armed 1 a second after live.thisdevice).
Render:   the panel's Render -> speaker.node.js (node.script, Max's own Node) -> "getnotes" -> speaker.live.js (the
          MIDI clip in Live's clip view) -> "notes ..." -> speaker.node.js -> speaker-render (the body's Python model,
          bundled in this folder) -> the take, saved in ~/Music/Speaker Takes -> "take <path>" -> speaker~ (Play).
Lyrics:   a textedit over the panel's well (lines separated with "/"); speaker.lyrics.js keeps its text in the Live
          set by [pattr lyrics] (a blob Live parameter, hidden from automation; written back into the box only on
          load or undo) and passes it to speaker.node.js, which counts the syllables (speaker-render --syllables).
Knobs:    Live's own dials (right-click, automation and mapping work only on those): Voice 40 x 40, the six body dials
          24 x 24. Every parameter -> [prepend <name>] -> speaker~ and the panel; [prepend set <name>] -> speaker.node.js.
Buttons:  the preview vowel (Ah Eh Ee Oo) is a hidden Live parameter; the panel draws its buttons ("p vowel i").
View:     one jsui in the background layer (Speaker/speaker.panel.js, 564 x 169), after design/mockup_05.png.
Saving:   the Live parameters and the lyrics, with Max's own parameter table (Cshaper 11b).
"""
import json
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "Speaker"
VERSION = re.search(r'VERSION = "([^"]+)"', (ROOT / "source/core/version.h").read_text()).group(1)

boxes, lines = [], []
_n = [0]


def box(maxclass, rect, text=None, ins=1, outs=1, outtypes=None, pres=None, **extra):
    _n[0] += 1
    bid = f"obj-{_n[0]}"
    b = {"id": bid, "maxclass": maxclass, "numinlets": ins, "numoutlets": outs, "patching_rect": [float(v) for v in rect]}
    if outs:
        b["outlettype"] = outtypes if outtypes is not None else [""] * outs
    if text is not None:
        b["text"] = text
    if pres is not None:
        b["presentation"] = 1
        b["presentation_rect"] = [float(v) for v in pres]
    b.update(extra)
    boxes.append({"box": b})
    return bid


def obj(text, rect, ins=1, outs=1, outtypes=None, **extra):
    return box("newobj", rect, text=text, ins=ins, outs=outs, outtypes=outtypes, **extra)


def msg(text, rect):
    return box("message", rect, text=text, ins=2, outs=1)


def wire(src, so, dst, di):
    lines.append({"patchline": {"source": [src, so], "destination": [dst, di]}})


def valueof(longname, short, ptype, lo, hi, init, unitstyle=1, exponent=1.0, enum=None, invisible=0):
    v = {"parameter_longname": longname, "parameter_shortname": short, "parameter_type": ptype,
         "parameter_mmin": lo, "parameter_mmax": hi, "parameter_initial_enable": 1, "parameter_initial": [init],
         "parameter_unitstyle": unitstyle}
    if exponent != 1.0:
        v["parameter_exponent"] = exponent
    if enum:
        v["parameter_enum"] = enum
    if invisible:
        v["parameter_invisible"] = invisible
    return {"valueof": v}


def c255(r, g, b, a=1.0):
    return [r / 255, g / 255, b / 255, a]


# --------------------------------------------------------------------------------------------- core
eng = obj("speaker~", (40, 300, 120, 22), ins=1, outs=3, outtypes=["signal", "signal", ""])
plug_out = obj("plugout~", (40, 350, 60, 22), ins=2, outs=0)
wire(eng, 0, plug_out, 0); wire(eng, 1, plug_out, 1)

thisdev = obj("live.thisdevice", (40, 20, 90, 22), ins=1, outs=3, outtypes=["bang", "int", "int"])
tinit = obj("t b b b", (40, 50, 60, 22), ins=1, outs=3, outtypes=["bang", "bang", "bang"])
wire(thisdev, 0, tinit, 0)
vmsg = msg(f"patch {VERSION}", (160, 80, 110, 22))
vprint = obj("print speaker", (160, 110, 90, 22), ins=1, outs=0)
wire(tinit, 0, vmsg, 0); wire(vmsg, 0, vprint, 0)

# the preview's trigger
press = obj("js speaker.press.js", (300, 250, 120, 22))
wire(press, 0, eng, 0)
notein = obj("notein", (300, 160, 50, 22), ins=1, outs=3, outtypes=["int", "int", "int"])
kpack = obj("pack 0 0", (300, 190, 60, 22), ins=2, outs=1)
kpre = obj("prepend key", (300, 220, 80, 22))
wire(notein, 1, kpack, 1); wire(notein, 0, kpack, 0); wire(kpack, 0, kpre, 0); wire(kpre, 0, press, 0)
arm_delay = obj("delay 1000", (420, 160, 70, 22), ins=2, outs=1, outtypes=["bang"])
arm_msg = msg("armed 1", (420, 190, 60, 22))
wire(tinit, 0, arm_delay, 0); wire(arm_delay, 0, arm_msg, 0); wire(arm_msg, 0, press, 0)
knob_msg = msg("knob", (500, 220, 40, 22))
# speaker~ reports its mode once it has loaded, possibly before the panel had: ask again after the device has loaded
st_delay = obj("delay 1500", (160, 160, 70, 22), ins=2, outs=1, outtypes=["bang"])
st_msg = msg("status", (160, 190, 50, 22))
wire(tinit, 0, st_delay, 0); wire(st_delay, 0, st_msg, 0); wire(st_msg, 0, eng, 0)
wire(knob_msg, 0, press, 0)

# Live: the clip's notes, and their count every second (once the device has loaded: LiveAPI needs it)
live = obj("js speaker.live.js", (600, 250, 120, 22))
lmetro_on = msg("1", (600, 160, 30, 22))
lmetro = obj("metro 1000", (600, 190, 70, 22), ins=2, outs=1, outtypes=["bang"])
lcount = msg("count", (600, 220, 50, 22))
wire(tinit, 0, lmetro_on, 0); wire(lmetro_on, 0, lmetro, 0); wire(lmetro, 0, lcount, 0); wire(lcount, 0, live, 0)
lroute = obj("route notes sync syncplay taketempo", (600, 280, 200, 22), ins=2, outs=5)
wire(live, 0, lroute, 0)
# synced playback: Live's beat ramp (sample-exact) into speaker~, and where it is (speaker.live.js, 25 a second)
phasor = obj("plugphasor~", (40, 260, 80, 22), ins=1, outs=1, outtypes=["signal"])
wire(phasor, 0, eng, 0)
for i, nm in enumerate(("sync", "syncplay", "taketempo")):
    pp = obj(f"prepend {nm}", (620 + i * 95, 340, 90, 22))
    wire(lroute, 1 + i, pp, 0); wire(pp, 0, eng, 0)
lnotes = obj("prepend notes", (600, 310, 90, 22))
wire(lroute, 0, lnotes, 0)

# Node: the lyrics' syllables and the render
node = obj("node.script speaker.node.js @autostart 1 @watch 0", (800, 340, 260, 22), ins=1, outs=2)
wire(lnotes, 0, node, 0)
nroute = obj("route getnotes take ready takeinfo", (800, 380, 220, 22), ins=2, outs=5)
wire(node, 0, nroute, 0)
gmsg = msg("getnotes", (800, 410, 60, 22))
wire(nroute, 0, gmsg, 0); wire(gmsg, 0, live, 0)
tpre = obj("prepend take", (880, 410, 80, 22))
wire(nroute, 1, tpre, 0); wire(tpre, 0, eng, 0)

# --------------------------------------------------------------------------------------------- the Live parameters
# New parameters go at the END of this list (old sets keep opening: CONVENTIONS).
# (message name, long name, short name, type 0 float / 2 enum, min, max, initial, unit style, exponent, enum)
# The ranges are the live preview's (tools/core/make_preview_tables.py's grid: voice -0.5..0.5, larynx 0..1.6 cm,
# jaw 0..1 cm), so the preview and the render cover the same body.
PARAMS = [
    ("voice", "Voice", "Voice", 0, -0.5, 0.5, 0.0, 1, 1.0, None),          # V2_VOICE: deep (-) .. high (+)
    ("larynx", "Larynx", "Larynx", 0, 0.0, 1.6, 0.8, 1, 1.0, None),        # V2_LARYNX: cm lowered
    ("breath", "Breath", "Breath", 0, 2.0, 12.0, 5.7, 1, 1.0, None),       # SPEAKER_BREATH_P: cmH2O
    ("folds", "Folds", "Folds", 0, -1.0, 1.0, 0.0, 1, 1.0, None),          # pressed (-) .. breathy (+)
    ("tongue", "Tongue", "Tongue", 0, -1.0, 1.0, -1.0, 1, 1.0, None),      # SPEAKER_CBODY: hard (-1) .. soft (+1)
    ("jaw", "Jaw", "Jaw", 0, 0.0, 1.0, 0.0, 1, 1.0, None),                 # SPEAKER_SINGJAW: cm
    ("vibrato", "Vibrato", "Vibrato", 0, 0.0, 50.0, 18.0, 1, 1.0, None),   # SPEAKER_VIB2_EXT: cents
    ("vowel", "Preview Vowel", "Vowel", 2, 0, 3, 0, 0, 1.0, ["Ah", "Eh", "Ee", "Oo"]),
    ("gain", "Preview Gain", "Gain", 0, -18.0, 18.0, 0.0, 4, 1.0, None),  # the preview's level (dB; not the take); 0 points up
    ("takesync", "Take Sync", "Sync", 2, 0, 1, 0, 0, 1.0, ["Off", "On"]),   # the take plays in time with Live (2026-12-03)
]
NAMES = [p[0] for p in PARAMS]
BUTTONS = ["vowel", "takesync"]   # hidden: the panel draws their buttons
NO_PREVIEW = ["gain", "takesync"]  # user: "the gain knob should not react to the preview, it should just control the level"
TO_NODE = ["voice", "larynx", "breath", "folds", "tongue", "jaw", "vibrato"]

INFO = ("Speaker sings: a physical model of a man's voice (lungs, vocal folds, throat, tongue, jaw and lips). Type the "
        "lyrics (separate the song's lines with /), put Speaker on a MIDI track and write the tune in a clip, one note per "
        "syllable, then open the clip and press Render: the take is saved in Music / Speaker Takes, to drag onto an "
        "audio track, and Play plays it here. Rendering takes longer than the song. Turn a knob, or hold a key, to "
        "hear the voice at once on the chosen vowel. Voice: deep to high. Larynx: how low it sits. Breath: the lungs' "
        "pressure (louder, brighter). Folds: pressed to breathy. Tongue: hard to soft (heard in the render only). "
        "Jaw: how far it opens on open vowels. Vibrato: its depth. Gain: the preview's level (not the take's).")

# the layout (design/make_mockup_05.py, 1x): the panel 0..564; Voice's dial centred at (274, 60); the body's six dials
# on 40 px columns at y 51 and 129 (Larynx Breath Folds / Tongue Jaw Vibrato).
DEVICE_W, DEV_H = 564, 169
DIAL, BIG = 24, 40
VOICE_XY = [274, 60]
GAIN_XY = [400, 133]   # the preview's level, in the VOICE panel's lower half
ROW_X, ROW_Y1, ROW_Y2 = [452, 492, 532], 51, 129
WELL, WELL_EDIT = [12, 26, 220, 68], 50
view = box("jsui", (40, 520, 300, 60), ins=1, outs=1, pres=(0, 0, DEVICE_W, DEV_H), filename="speaker.panel.js",
           parameter_enable=0, border=0, annotation=INFO, annotation_name="Speaker", background=1)
wire(eng, 2, view, 0)
for r in (lroute,):
    wire(r, 4, view, 0)            # count / error from speaker.live.js
wire(nroute, 4, view, 0)           # syl unknown progress done early error from speaker.node.js
tinfo = obj("prepend takeinfo", (1040, 410, 100, 22))
wire(nroute, 3, tinfo, 0); wire(tinfo, 0, live, 0)

vroute = obj("route p render stop play stoptake", (40, 600, 220, 22), ins=2, outs=6)
wire(view, 0, vroute, 0)
proute = obj("route " + " ".join(BUTTONS), (40, 640, 120, 22), ins=2, outs=len(BUTTONS) + 1)
wire(vroute, 0, proute, 0)
for i, (m, dst) in enumerate((("render", node), ("stop", node), ("play", eng), ("stop", eng))):
    mm = msg(m, (280 + i * 60, 640, 50, 22))
    wire(vroute, 1 + i, mm, 0); wire(mm, 0, dst, 0)

# the lyrics: a textedit over the well (Return ends the typing; the song's lines are separated with "/"; it is read
# 300 ms after the last key). speaker.lyrics.js passes it on and keeps it in the set through a pattr blob, writing
# into the box only what comes back from the set (a loaded set, an undo): typing is never fed back into the box.
PANEL, WELLC, TRACK, NEEDLE, TEXT = (c255(0x1f, 0x1f, 0x20), c255(0x10, 0x0f, 0x11), c255(0x4b, 0x4c, 0x4e),
                                      c255(0xef, 0xee, 0xef), c255(0xef, 0xee, 0xef))
ACCENT = (0xd8, 0xc9, 0xa8)   # ivory (Speaker's, the user's choice)
ted = box("textedit", (40, 760, 220, 50), ins=1, outs=4, outtypes=["", "int", "", ""],
          pres=(WELL[0] + 3, WELL[1] + 3, WELL[2] - 6, WELL_EDIT - 4), keymode=0, outputmode=1, wordwrap=1, lines=0,
          border=0, rounded=0, bgcolor=WELLC, textcolor=TEXT, fontname="Menlo", fontsize=8.0, tabmode=0,
          varname="lyrics_edit")
tkey = obj("t b", (280, 760, 30, 22), outtypes=["bang"])
tdel = obj("delay 300", (280, 790, 60, 22), ins=2, outs=1, outtypes=["bang"])
wire(ted, 1, tkey, 0); wire(tkey, 0, tdel, 0); wire(tdel, 0, ted, 0)
lyr = obj("js speaker.lyrics.js", (40, 830, 130, 22), ins=2, outs=3)
wire(ted, 0, lyr, 0)
pat = obj("pattr lyrics", (40, 860, 80, 22), ins=1, outs=3, outtypes=["", "", ""], parameter_enable=1,
          saved_attribute_attributes=valueof("Lyrics", "Lyrics", 3, 0, 1, 0, 0, invisible=1))
pat_box = next(b["box"] for b in boxes if b["box"]["id"] == pat)
pat_box["saved_attribute_attributes"]["valueof"]["parameter_initial_enable"] = 0
pat_box["saved_attribute_attributes"]["valueof"].pop("parameter_initial")
wire(lyr, 0, ted, 0); wire(lyr, 1, pat, 0); wire(pat, 0, lyr, 1); wire(lyr, 2, node, 0)
resend = msg("resend", (980, 410, 50, 22))
wire(nroute, 2, resend, 0); wire(resend, 0, lyr, 0)


# The dials: Live paints a live.dial at least 24 units across and grows a smaller box from its top-left corner
# (MultiFX, measured in Live), so every box is exactly its size, centred where speaker.panel.js lays the knob out.
def knob_style(accent, cx, cy, size=DIAL):
    """Carbon (Rshaper's knob_style): the track in the dial grey, the value arc in the accent, the pointer in the
    text colour"""
    return dict(pres=(round(cx - size / 2, 1), round(cy - size / 2, 1), size, size), showname=0, shownumber=0,
                panelcolor=PANEL, dialcolor=TRACK, activefgdialcolor=TRACK, activedialcolor=c255(*accent),
                needlecolor=NEEDLE, activeneedlecolor=NEEDLE, focusbordercolor=c255(0, 0, 0, 0))


ROW1, ROW2 = ["larynx", "breath", "folds"], ["tongue", "jaw", "vibrato"]
KNOBS = {"voice": knob_style(ACCENT, VOICE_XY[0], VOICE_XY[1], BIG), "gain": knob_style(ACCENT, GAIN_XY[0], GAIN_XY[1])}
for i, n in enumerate(ROW1):
    KNOBS[n] = knob_style(ACCENT, ROW_X[i], ROW_Y1)
for i, n in enumerate(ROW2):
    KNOBS[n] = knob_style(ACCENT, ROW_X[i], ROW_Y2)
dials = []
for i, (name, longn, short, ptype, lo, hi, init, ustyle, expo, enum) in enumerate(PARAMS):
    px, py = 40 + (i % 6) * 90, 960 + (i // 6) * 130
    d = box("live.dial", (px, py, 44, 48), ins=1, outs=2, outtypes=["", "float"], varname=longn, parameter_enable=1,
            saved_attribute_attributes=valueof(longn, short, ptype, lo, hi, init, ustyle, exponent=expo, enum=enum),
            **KNOBS.get(name, {}))
    if name in BUTTONS:
        wire(proute, BUTTONS.index(name), d, 0)
    pre = obj(f"prepend {name}", (px, py + 55, 80, 22))
    wire(d, 0, pre, 0)
    wire(pre, 0, eng, 0)
    wire(pre, 0, view, 0)
    if name not in NO_PREVIEW:
        wire(d, 0, knob_msg, 0)      # turning it sings the preview for a moment
    if name == "takesync":
        wire(pre, 0, live, 0)          # speaker.live.js follows Live's playhead while it is on
    if name in TO_NODE:
        pn = obj(f"prepend set {name}", (px, py + 80, 90, 22))
        wire(d, 0, pn, 0); wire(pn, 0, node, 0)
    dials.append(d)
for d in dials:
    wire(tinit, 2, d, 0)   # at load: every parameter's value to the engine, the panel and node (before arming)

patcher = {
    "patcher": {
        "fileversion": 1,
        "appversion": {"major": 8, "minor": 6, "revision": 4, "architecture": "x64", "modernui": 1},
        "classnamespace": "box",
        "rect": [60.0, 60.0, 1200.0, 1000.0],
        "openrect": [0.0, 0.0, float(DEVICE_W), float(DEV_H)],
        "bglocked": 0, "openinpresentation": 1,
        "default_fontsize": 10.0, "default_fontface": 0, "default_fontname": "Arial Bold",
        "gridonopen": 1, "gridsize": [8.0, 8.0], "gridsnaponopen": 1, "objectsnaponopen": 1,
        "statusbarvisible": 2, "toolbarvisible": 1, "boxanimatetime": 200, "enablehscroll": 1,
        "enablevscroll": 1, "devicewidth": float(DEVICE_W), "description": "Speaker",
        "digest": "", "tags": "", "style": "", "subpatcher_template": "",
        "boxes": boxes, "lines": lines,
        "dependency_cache": [
            {"name": n, "bootpath": ".", "patcherrelativepath": ".", "type": "TEXT", "implicit": 1}
            for n in ("speaker.panel.js", "speaker.live.js", "speaker.press.js", "speaker.lyrics.js", "speaker.node.js")
        ] + [{"name": "speaker~.mxo", "type": "iLaX"}],
        "latency": 0, "is_mpe": 0, "minimum_live_version": "", "minimum_max_version": "",
        "platform_compatibility": 0,
        "project": {
            "version": 1, "creationdate": 3590052493, "modificationdate": 3590052493,
            "viewrect": [0.0, 0.0, 300.0, 500.0], "autoorganize": 1, "hideprojectwindow": 1,
            "showdependencies": 1, "autolocalize": 0, "contents": {"patchers": {}},
            "layout": {}, "searchpath": {}, "detailsvisible": 0,
            "amxdtype": int.from_bytes(b"iiii", "big"), "readonly": 0, "devpathtype": 0, "devpath": ".",
            "sortmode": 0, "viewmode": 0, "includepackages": 0,
        },
        "autosave": 0,
    }
}


def parameter_table():
    """Max's own table of the patcher's parameters (Cshaper 11b): box id -> [long name, short name, 0]"""
    t = {}
    for b in boxes:
        bb = b["box"]
        if bb.get("parameter_enable") == 1:
            v = bb["saved_attribute_attributes"]["valueof"]
            t[bb["id"]] = [v["parameter_longname"], v["parameter_shortname"], 0]
    t["parameterbanks"] = {"0": {"index": 0, "name": "", "parameters": ["-"] * 8}}
    t["inherited_shortname"] = 1
    return t


def amxd(patch_json: bytes, devtype: bytes = b"iiii") -> bytes:
    """Unfrozen device container: ampf(type) + meta + ptch(JSON, NUL-terminated). Type "iiii" = instrument."""
    body = patch_json + b"\x00"
    return (b"ampf" + struct.pack("<I", 4) + devtype +
            b"meta" + struct.pack("<I", 4) + struct.pack("<I", 0) +
            b"ptch" + struct.pack("<I", len(body)) + body)


def check():
    ids = {b["box"]["id"] for b in boxes}
    byid = {b["box"]["id"]: b["box"] for b in boxes}
    for l in lines:
        s, d = l["patchline"]["source"], l["patchline"]["destination"]
        assert s[0] in ids and d[0] in ids, l
        assert s[1] < byid[s[0]]["numoutlets"], (byid[s[0]].get("text"), s)
        assert d[1] < byid[d[0]]["numinlets"], (byid[d[0]].get("text"), d)
    for b in boxes:
        r = b["box"].get("presentation_rect")
        if r:
            assert r[0] >= 0 and r[1] >= 0 and r[0] + r[2] <= DEVICE_W + 0.01 and r[1] + r[3] <= DEV_H + 0.01, (b["box"].get("text"), r)
    for b in boxes:   # every name shared inside a device starts with --- (duplicates must never crosstalk)
        t = b["box"].get("text", "")
        if b["box"]["maxclass"] == "newobj" and re.match(r"^(send|s|receive|r|buffer~|dict|value|v|table)\b", t):
            assert " ---" in t, f"shared name without ---: {t}"
    longnames = [b["box"]["saved_attribute_attributes"]["valueof"]["parameter_longname"]
                 for b in boxes if b["box"].get("parameter_enable") == 1]
    assert len(longnames) == len(set(longnames)) == len(PARAMS) + 1, f"Live parameter names: {longnames}"
    # the panel's layout and the dials agree (speaker.panel.js: VOICE_XY, ROW_X, ROW_Y1, ROW_Y2, WELL, WELL_EDIT)
    js = (OUT / "speaker.panel.js").read_text()

    def jsval(k):
        m = re.search(rf"\b{k} = (\[[^\]]*\]|[\d.]+)", js)
        assert m, f"speaker.panel.js has no {k}"
        return json.loads(m.group(1))
    for k, v in (("VOICE_XY", VOICE_XY), ("GAIN_XY", GAIN_XY), ("ROW_X", ROW_X), ("ROW_Y1", ROW_Y1), ("ROW_Y2", ROW_Y2), ("WELL", WELL),
                 ("WELL_EDIT", WELL_EDIT)):
        assert jsval(k) == v, f"the panel's {k} differs from the generator's ({v})"
    assert re.search(r"var W = %d, H = %d;" % (DEVICE_W, DEV_H), js), "speaker.panel.js's size differs"
    gain_box = next(b["box"]["id"] for b in boxes if b["box"].get("varname") == "Preview Gain")
    assert not any(l["patchline"]["source"][0] == gain_box and l["patchline"]["destination"][0] == knob_msg for l in lines), "Gain must not sing"
    assert patcher["patcher"]["project"]["amxdtype"] == int.from_bytes(b"iiii", "big")
    # the panel's vowel buttons and the parameter's names; the scripts are plain ASCII ES5 (Max 8's js)
    assert next(p for p in PARAMS if p[0] == "vowel")[9] == ["Ah", "Eh", "Ee", "Oo"]
    assert re.search(r'VOWELS = \["Ah", "Eh", "Ee", "Oo"\]', js)
    for n in ("speaker.panel.js", "speaker.live.js", "speaker.press.js", "speaker.lyrics.js"):
        s = (OUT / n).read_text()
        assert all(ord(c) < 128 for c in s), f"{n} is not plain ASCII"
        code = re.sub(r"//[^\n]*", "", s)
        assert not re.search(r"\b(let|const|class)\s|=>|`", code), f"{n} is not ES5"
    # a dial's message never names a panel function (Max would call it instead of anything())
    for name in NAMES:
        assert not re.search(rf"\nfunction {name}\(", js), f"speaker.panel.js defines {name}()"
    # (11b) Max's parameter table lists exactly the Live parameters
    tab = patcher["patcher"]["parameters"]
    assert sorted(k for k in tab if k.startswith("obj-")) == sorted(b["box"]["id"] for b in boxes if b["box"].get("parameter_enable") == 1)


def main():
    OUT.mkdir(exist_ok=True)
    boxes.sort(key=lambda b: 0 if b["box"].get("background") == 1 else 1)   # the background view drawn first
    patcher["patcher"]["parameters"] = parameter_table()
    check()
    text = json.dumps(patcher, indent="\t").encode("utf-8")
    (OUT / "Speaker.maxpat").write_bytes(text)
    (OUT / "Speaker.amxd").write_bytes(amxd(text))
    dl = [{"name": n, "rect": KNOBS[n]["pres"], "arc": KNOBS[n]["activedialcolor"][:3], "track": KNOBS[n]["dialcolor"][:3],
           "needle": KNOBS[n]["needlecolor"][:3], "lo": p[4], "hi": p[5], "exp": p[8], "init": p[6]} for n, p in zip(NAMES, PARAMS) if n in KNOBS]
    (ROOT / "tools/ui/dials.json").write_text(json.dumps(dl, indent=1))
    nparams = sum(1 for b in boxes if b["box"].get("parameter_enable") == 1)
    print(f"speaker patch {VERSION}: {len(boxes)} boxes, {len(lines)} connections, {nparams} Live parameters, "
          f"device {DEVICE_W}x{DEV_H}, instrument")


if __name__ == "__main__":
    main()
