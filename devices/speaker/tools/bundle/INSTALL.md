# Speaker: install and first check

For an Intel Mac, macOS 10.15 or newer (also runs on Apple Silicon through Rosetta). Everything runs on this
computer; nothing connects to the internet.

## This build (2026-12-02a): the render program only

The Live device itself comes next. This build is the part it will call: the singing body as a program. You can check
it on your Mac now with one command, or skip that and wait for the device.

1. On the repository's Releases page, open **"Speaker — latest build"**, download **speaker-mac.zip** and unzip it.
   You get a folder `Speaker`.
2. Copy the whole `Speaker` folder into `~/Documents/Max 8/Library` (Finder: Cmd+Shift+G).
3. Open **Terminal** and paste (nothing is printed when it works):

```
xattr -dr com.apple.quarantine ~/Documents/Max\ 8/Library/Speaker
```

4. Optional check: paste this into Terminal. It sings "Give me the moon" into a file on your Desktop:

```
~/Documents/Max\ 8/Library/Speaker/speaker-render --selftest ~/Desktop/speaker-test.wav
```

The first run takes longer (about half a minute: it prepares the body's code for your computer, once). It ends with
a line `speaker: done ... 2.01 <seconds>`. If it ends with `speaker: error`, copy the last lines and send them.
