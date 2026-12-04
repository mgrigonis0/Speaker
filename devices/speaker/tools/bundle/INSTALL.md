# Speaker: install and first use

For Live 11 with Max 8 on an Intel Mac, macOS 10.15 or newer (Apple Silicon works too). Everything runs on this
computer; nothing connects to the internet.

## Install

1. On the repository's Releases page, open **"Speaker — latest build"**, download **speaker-mac.zip** and unzip it.
   You get a folder `Speaker`.
2. Copy the whole `Speaker` folder into `~/Documents/Max 8/Library` (Finder: Cmd+Shift+G).
3. Open **Terminal** and paste (nothing is printed when it works). It lets macOS run the downloaded program:

```
xattr -dr com.apple.quarantine ~/Documents/Max\ 8/Library/Speaker
```

4. In Live, drag `Speaker.amxd` from that folder onto an empty **MIDI track**.

## Use

- **Hear the voice now:** turn any knob, or play a key on your MIDI keyboard. It holds the chosen vowel (Ah Eh Ee
  Oo) at once. The line under the vowels says "full body", or "light" if your computer needed the lighter version
  (a bit brighter).
- **Hear the notes as you write them:** in the clip's note editor, switch on Live's **Preview** button (the
  headphones). Every note you click or draw is then sung on the chosen vowel, at exactly its pitch, the way Live
  plays any instrument. Playing the clip sings the whole tune on that vowel. The render sings the same pitches.
  (The deepest Voice settings can't reach the top notes, from about A4 up.)
- **Lyrics:** click the dark box and type. Separate the song's lines with `/`, for example
  `give me the moon / and I will sing`. Under the box you see how Speaker splits the words into syllables. Words
  with a `?` are not in its dictionary yet.
- **Words it doesn't know:** write them in square brackets the way they sound, with a hyphen between syllables:
  `my friend is a [dee-jay]`. Each piece is one syllable (one note). Spell the sounds as in a dictionary's
  pronunciation guide: `ee` as in see, `ay` as in day, `oo` as in food, `ah` as in father, `oh` as in go, `j` as in
  jam. Capitalise the stressed syllable: `[dee-JAY]`; otherwise the first one is stressed.
- **Tune and rhythm:** in a MIDI clip on Speaker's track, write one note per syllable, in order. Line 1 of the lyrics
  (up to the first `/`) takes the first notes, line 2 the next, and so on. Each line starts where its first note is.
- **Render:** click the clip so it shows in Live's clip view, then press **Render**. Singing takes longer than the
  song itself (a few seconds of work for each second of singing; the lines of a clip are sung side by side). The take is saved in **Music / Speaker Takes**.
  **Play** plays it in the device. To put it in your song, add that folder to Live's browser (drag it into
  Places) and drag the take onto an audio track, at the bar where the clip starts. The device says where: "drop it
  at the clip's start", or "drop it 1 bar before the clip" when the first breath comes before the first note.
  Each take is made exactly 1, 2, 4, 8 or 16 bars long at the clip's tempo, which is what Live expects of a short
  file, so Live plays it at the right speed. If a take ever plays too fast or too slow, switch **Warp** off on its
  clip: the take is already at your song's tempo.
- **Sync:** switch it on, and the take in the device plays in time with Live whenever Live plays the take's clip:
  from wherever the playhead is, so you hear it with your song without dragging it in. (Turn it off once the take
  is on an audio track, or you hear it twice.) **Play** still plays the take alone, from its start, when Live is
  stopped.
- **Gain:** the preview's loudness (starts at 0 dB). It doesn't change the takes.
- **Knobs:** Voice (deep to high), Larynx (how low it sits), Breath (soft to strong), Folds (pressed to breathy),
  Tongue (hard to soft; only heard in the render), Jaw (how far it opens), Vibrato (how deep).

The first Render after installing takes a little longer (about 10 seconds extra: it prepares the code for your computer, once).
If something fails, the device shows ERROR with a short reason. Max's window (right-click the device, Open in Max,
then Window > Max Console) has the details: copy them and send them.

## Optional check without Live

Paste this into Terminal. It sings "Give me the moon" into a file on your Desktop:

```
~/Documents/Max\ 8/Library/Speaker/speaker-render --selftest ~/Desktop/speaker-test.wav
```

It ends with a line `speaker: done ... 2.01 <seconds>`.
