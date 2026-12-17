# Paw on the keys, eyes on you: the keyboard typed itself

[![make.fun · u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/bmbngn/cat-on-keyboard-wasnt-me/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/bmbngn/cat-on-keyboard-wasnt-me/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

A single-file Python program (`main.py`, standard library only) that draws
one original 1024×1024 picture to `/output/entry.png`: a huge blue-grey
cat sitting squarely on a keyboard, caught mid-crime, denying everything.
Enormous innocent eyes roll up at the viewer under raised brows, a tiny
o-shaped mouth says nothing, and a crooked golden halo tilts over one
ear. One paw is still planted on a glowing red keycap — hard enough to
pop the neighbouring "p" key clean off — while the other paw is raised
beside its cheek, pads out, in the universal "wasn't me" gesture. Behind
it the monitor glows with the evidence: home-row gibberish, a long run of
p's where the paw rested, and a big green SEND button the cursor is about
to hit.

## Run it

```sh
python3 main.py            # writes /output/entry.png
python3 main.py /tmp/e.png # local test override
```

## How it is drawn

Everything is procedural: an RGB buffer at 2× supersampling, scanline
span fills, circle-stamped thick lines, a tiny hand-made 5×7 bitmap font
for the screen gibberish, a 2×2 box downsample, and a hand-written PNG
encoder (`zlib` + `struct`). One large saturated subject (blue-grey cat,
coral desk, teal wall, warm glow behind the monitor) with ink outlines on
every main shape, so the eyes, the planted paw and the gibberish read at
thumbnail size. Output is deterministic and well under the 1 MiB gate.
