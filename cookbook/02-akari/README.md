# AKARI 灯り — a lantern for the way home

A short, poetic isometric ASCII game about the last night of Obon, written in pure Rattle.

- [DESIGN.md](DESIGN.md): story, characters, the four memories, art and audio direction
- [SPEC.md](SPEC.md): modules, contracts, proof plan

## Status

The first playable milestone runs: the village of Kawabe at night, rendered as voxels and
turned into colored ASCII, with Mio, her lantern, Kon the fox, the wisps to lead to the torii,
floating lanterns and fireflies.

**Every build is proved.** `bazel build //app:akari` checks both crates with Rattle's prover,
and there is no unproved target: if a proof fails, there is no binary. What is proved today
is that the program never panics: no integer overflow, no out-of-bounds index, no division by
zero, every cast fits, every system call meets its contract (buffer sizes, allowed requests).
The way it gets there is visible in the code: each function brings its inputs into a known
range at entry (`core/src/num.rt`: `coord`, `tile`, `zoom`, `at_most`...), loops over signed
coordinates are driven by unsigned counters, and a few `ensures` (on `depth`, `project16`,
`World::ground`, `light::reach`...) carry bounds to callers. Functional properties from
SPEC.md (the world stays in bounds, the trail is followed, the ending is reachable) come next.

## Layout

| Path | What |
|---|---|
| `core/` | `akari_core`: colors, voxel world, framebuffer, isometric renderer, lights, ASCII encoder, scenes, game rules. No IO. |
| `app/` | The shell: keys, game loop, terminal output, sound cues (OSC 7701). |
| `build.sh` | Builds the proved game and installs it; nothing is installed if a proof fails. |
| `tools/` | `mio.py` generates Mio's sprite from shapes; `preview.py` renders it to a PNG. |
| `play.sh` | Puts the terminal in raw, non-blocking mode and runs the game. |
| `web/index.html` | The browser page served by ttyd (`--index`): a canvas display that styles the game's cells, held-key tracking for 8 directions, and the generative Web Audio score and sound effects. Not verified. |

## Build and play

Rattle's repository must be cloned next to this one, in the same parent folder
(`MODULE.bazel` points at `../../../rattle/rattle`), and its compiler built.

```bash
./build.sh   # bazel build //app:akari, then installs the proved binary as ./akari
./play.sh
```

Keys: WASD or ZQSD (or arrows) move Mio up, left, down and right on the screen; in the browser,
two held keys walk diagonally. Space rings the bell, X quits. The mouse wheel or `+` / `-`
zoom (voxels from 4 to 32 pixels wide); in the browser, `[` / `]` change the resolution (the
font size, so the number of cells, up to 1600 x 400).

## Two displays

In a terminal, the game writes colored ASCII itself: each pixel remembers what it shows (roof,
water, grass, wood...) and the encoder picks glyphs that suit it.

In the browser, the page announces itself (byte `0x90`) and the game switches to cells: for
each changed span of a row it sends, per cell, the material and the lit color (RGB 565), plus
the camera (`Screen::encode_canvas` documents the format). The game still decides everything
that is seen: the scene, light, sprites, camera. The page only styles it, in layers:

1. a painted ground: the cell colors, blurred and darkened;
2. flat ground as large, sparse glyphs on a lattice fixed to the world (`/ | i !` grass,
   `-->` water that flows, `+ = < >` stone and paths);
3. everything that stands (walls, roofs, trees, lanterns) as small, dense glyphs;
4. characters as small glyphs that ripple in the wind, shedding streams of letters;
5. a bloom around lanterns and a vignette.

The haiku and the HUD are HTML captions sent by the game as OSC 7701 cues.
