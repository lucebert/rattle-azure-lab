# AKARI 灯り — a lantern for the way home

A short, poetic isometric ASCII game about the last night of Obon, written in pure Rattle.

- [DESIGN.md](DESIGN.md): story, characters, the four memories, art and audio direction
- [SPEC.md](SPEC.md): modules, contracts, proof plan

## Status

The first playable milestone runs: the village of Kawabe at night, rendered as voxels and
turned into colored ASCII, with Mio, her lantern, Kon the fox, the wisps to lead to the torii,
floating lanterns and fireflies. It is built **without its proofs** for now
(`//app:akari_unproved`, as Rattle's guide advises: run and tune first, then prove). The
proofs follow SPEC.md's plan, module by module. The memories, the kage and the audio page
come next.

## Layout

| Path | What |
|---|---|
| `core/` | `akari_core`: colors, voxel world, framebuffer, isometric renderer, lights, ASCII encoder, scenes, game rules. No IO. |
| `app/` | The shell: keys, game loop, terminal output, sound cues (OSC 7701). |
| `play.sh` | Puts the terminal in raw, non-blocking mode and runs the game. |
| `web/index.html` | The browser page served by ttyd (`--index`): xterm.js, held-key tracking for 8 directions, and the generative Web Audio score and sound effects. Not verified. |

## Build and play

Rattle's repository must be cloned next to this one, in the same parent folder
(`MODULE.bazel` points at `../../../rattle/rattle`), and its compiler built.

```bash
bazel build //app:akari_unproved
./play.sh
```

Keys: WASD or ZQSD (or arrows) move Mio up, left, down and right on the screen; in the browser,
two held keys walk diagonally. Space rings the bell, X quits. The mouse wheel or `+` / `-`
zoom (voxels from 4 to 32 pixels wide); in the browser, `[` / `]` change the resolution (the
font size, so the number of cells, up to 1600 x 400).

Each pixel remembers what it shows (roof, water, grass, wood, paper...), and the ASCII step
picks glyphs that suit it: slashes on roofs, dashes on water, ticks on grass, bars on wood.
In the browser, the haiku and the HUD are HTML captions sent by the game as OSC 7701 cues, so
they stay readable at any resolution.

In a browser, with sound: serve it with ttyd and this repository's page.

```bash
ttyd --port 7681 --writable --index web/index.html ./play.sh
```

A terminal repeats only the last key pressed, so it can't report two held keys. The page
tracks them itself and sends one byte, `0x80 | up 1 | down 2 | left 4 | right 8`, when they
change and every 50 ms while any is held; the game stops Mio as soon as they are released.

With `AKARI_SHOT=40 SHOT_W=480 SHOT_H=300`, the binary plays 40 scripted frames and writes the
last framebuffer to standard output as a PPM picture, to look at the scene before it becomes
ASCII.
