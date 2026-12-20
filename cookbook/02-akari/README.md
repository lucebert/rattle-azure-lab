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
`World::ground`, `light::reach`...) carry bounds to callers.

**Gameplay rules proved so far** (each one is checked by every build, like the rest):

- **The lantern and the bell stay in their bounds.** A ghost field of `Game` (its invariant)
  says that Mio's lantern radius is always between `R_MIN` and `R_MAX` and the bell's cooldown
  between 0 and `BELL_COOLDOWN`. Every function that makes or changes a `Game` proves it.
- **Progress never goes back.** `Game::step` ensures that the phase only moves forward (title,
  intro, play, dawn) and that the count of freed wisps never decreases.
- **Every frame ends.** `Game::step` is `#[total]`: it never panics and always returns, whatever
  the input. So do the helpers it calls (`try_walk`, `can_step`, `World::ground`, `walkable`...),
  and each of its loops has a measure that shrinks.

- **Everyone stands on walkable ground.** A second ghost field of `Game` says that Mio, Kon,
  every wisp and every kage always stand on a tile of the walk map, which `Game::new` builds once from the
  world (`specs/Lib.antt` defines `Standable`). Moves go only through checks: `try_walk` ensures
  that Mio stays on walkable tiles, and Kon and the wisps step onto a tile only if it is
  walkable, or wait. `Game::new` refuses a scene where Mio has no walkable tile to start on.
- **The light always protects.** Kage, shadows that creep toward Mio while she plays, move only
  through `move_kage`, which ensures that a kage either stays put or ends on a tile lit at most
  `KAGE_FEAR` in the light map; `kage_step` checks each step with `dark`. The light map is what
  the game computes each tick from the lamps, the river's lanterns, the wisps and Mio's lantern
  (`Game::light_map`); its own arithmetic is checked, its faithfulness to the drawn light is not.
  So a kage never enters a lit tile, and in practice waits at the edge of her lantern; the
  bell's flash widens it and makes them back off.

Not proved yet: that the ending can always be reached. SPEC.md also describes cranes, which
the game does not have yet; nothing is claimed about them.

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
the camera (`Screen::encode_canvas` documents the format). The figures are not in those cells:
the game sends their drawings once, as high-resolution material masks (`core/src/art.rt`,
generated by `tools/figures.py`), then where they stand each frame. The game still decides
everything that is seen; the page sets it in glyphs, the way Cinder Vigil does:

- each solid thing is a dark painted shape with letters on it, chosen and colored from a
  palette per material, with contours where materials meet;
- flat ground is a blurred painting under large, sparse glyphs fixed to the world;
- The page grades the world so it reads as Japan at night: vermilion torii, pink blossom, red
  maple, kawara roofs as rows of round tile ends, paper walls as shoji (a dark lattice on light
  washi), a haze over the water, sakura petals drifting on the wind against the camera.
- Mio is a body in 3D, built like Cinder Vigil's keeper: surfaces (a long coat open in front
  whose sides follow the legs, a torso lathed around the spine, bag sleeves lined in red, a
  wide sugegasa) and rounded parts on a skeleton, posed every frame (a ninja run driven by
  the distance run: leaning in, each foot down only as it passes under her, knees and heels high, both arms streaming back, the coat flying out behind; a katana cut on `J` or a click, leaving a crescent of light), turned to face where
  she walks, rasterized into cells with depth and normals, lit by the moon and her lantern,
  with contours where one part passes in front of another; her hair, scarf and lantern hang
  on ropes that the wind and her steps swing;
  `node tools/mio-sheet.js > sheet.ppm` renders her from the page's own code into a contact
  sheet (walk frames at four headings, then a cut), to judge the body and the gait;
- Kon is typeset from its drawings, shaded from the masks;
- cloth hangs from a chain of springs: each row follows the one above, late, so it sways in
  gusts and trails when Mio walks or stops; the lantern swings on its pole;
- what stands in front of a figure is drawn again over it, see-through: the game compares
  depths over the figure's box and flags those cells (the high bit of the material), and the
  page lays them over the figure's silhouette only;
- the view eases after the game's camera, which moves by whole cells;
- the game ticks 15 times a second; the page shows 60 by drawing a moment 110 ms in the
  past, between the two frames around it (camera and figures), with the walk cycle driven by
  the distance walked so feet don't slide;
- zoom scales the cells (the page asks the game for 32 or 16 pixel voxels), so the world and
  the figures keep their proportions at every zoom.
- when the camera moves by whole cells, the game says so first (`F5`) and both sides scroll
  what they have: only the edges that come into view and the cells that really changed are
  sent and set again. On the canvas page a cell depends only on the world under it (no
  vignette from the game, and Mio's lantern pool is painted by the page), so a walk costs a
  few thousand cells a frame, not the whole screen.

The haiku and the HUD are HTML captions sent by the game as OSC 7701 cues.
