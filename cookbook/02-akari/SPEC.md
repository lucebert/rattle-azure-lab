# AKARI — technical specification

How [the design](DESIGN.md) is built in **pure Rattle** (no Rust dialect), and what each
part promises. Contracts are written here in plain words first, with Rattle sketches. The
exact AnTT definitions are written in `specs/` and checked by the compiler once it is
built: treat the sketches below as the intent, not final syntax.

## Principles

- **Spec first.** Every module starts as its contracts and `specs/` definitions. Code is
  written against them, and a function is done when `bazel build` proves it.
- **Integers only.** No `f32` or `f64` anywhere: Rattle's default tactic cannot reason
  about floats. Positions use fixed point (`i32` in 1/256 units), colors are `u8`.
- **Bounded values.** Every quantity has a documented range, so overflow goals are easy:
  world coordinates fit in `0..64`, screen coordinates in `0..512`, light in `0..=255`.
- **Indices, not pointers.** Worlds and buffers are `Vec`s indexed by `y * w + x`.
- **Plain loops.** `for` and `while` with invariants; no iterator chains, no closures that
  capture `&mut`, no `dyn`, no `Rc`, no `RefCell`.
- **One thread.** No `mpsc`. Input is read without blocking, the terminal being set up by
  the launcher with `stty raw -echo min 0 time 0`.
- **Pure core, thin shell.** Everything but `main` is total and does no IO, so it can carry
  strong contracts. Only `main` is `#[unconfined]`.
- **`#![targets("x86_64-linux")]`** in every crate, so `usize` is 64-bit in proofs.

## Crate layout

One Bazel module, `cookbook/02-akari`, that depends on `@rattle` through
`local_path_override` (as in `rattle/tests/outside`).

```
02-akari/
  MODULE.bazel           bazel_dep(rattle) + local_path_override to ~/rattle/rattle
  core/                  rattle_library "akari_core": the verified game
    BUILD.bazel
    src/lib.rt
    src/fixed.rt         fixed-point numbers
    src/color.rt         RGB, shading, mixing
    src/world.rt         voxel world and walkability
    src/scenes.rt        the six scenes, built from voxel "stamps"
    src/frame.rt         RGB framebuffer
    src/iso.rt           isometric projection and voxel drawing
    src/light.rt         light sources and per-pixel light
    src/ascii.rt         framebuffer to colored characters
    src/actors.rt        Mio, Kon, wisps, kage
    src/game.rt          game state and the step function
    src/events.rt        audio and text events
    specs/*.antt         definitions used by contracts
    proofs/*.antt        invariants, measures, lemmas
  app/                   rattle_binary "akari": terminal IO, the loop
    BUILD.bazel
    src/main.rt
  web/                   browser page served by ttyd (JavaScript, not verified)
    index.html           xterm.js + Web Audio engine
  play.sh                raw terminal + launch
```

## Modules and contracts

### `fixed` — fixed-point numbers

`Fx` is an `i32` counting 1/256 of a unit, with invariant `|value| ≤ 2^20`
(so products of two values fit in `i64` before rescaling).

| Function | Contract |
|---|---|
| `Fx::from_int(n)` | requires `|n| ≤ 4096`; ensures value = `n * 256` |
| `add`, `sub` | ensures exact result; requires that it stays in range |
| `mul(a, b)` | ensures value = `(a * b) / 256`, rounded toward zero |
| `floor(a)` | ensures `floor(a) * 256 ≤ a < (floor(a) + 1) * 256` |

### `color` — colors

```rattle
#[derive(Copy, Clone)]
pub struct Rgb { pub r: u8, pub g: u8, pub b: u8 }
```

| Function | Contract |
|---|---|
| `scale(c, k)` with `k` in `0..=255` | each channel = `channel * k / 255`: never brighter than `c` |
| `mix(a, b, t)` with `t` in `0..=256` | each channel between `a`'s and `b`'s |
| `luma(c)` | `(2 * r + 5 * g + b) / 8`, in `0..=255` |
| `shade(c, face)` | top face = `c`, left = 3/4, right = 1/2 of `c` |

### `world` — voxels

```rattle
pub const W: usize = 64;  // x
pub const D: usize = 64;  // y (depth)
pub const H: usize = 24;  // z (height)

#[derive(Copy, Clone)]
pub enum Voxel { Air, Grass, Path, Stone, Wood, RoofTile, Paper, Water, Snow, Leaves, Bark, Torii, Lantern, ... }

pub struct World {
    cells: Vec<Voxel>,
    ghost len: { length cells ≡ W * D * H },
}
```

| Function | Contract |
|---|---|
| `in_bounds(x, y, z)` | true exactly when `x < W ∧ y < D ∧ z < H` |
| `index(x, y, z)` | requires `in_bounds`; ensures result = `(z * D + y) * W + x` and result `< W * D * H` |
| `get(x, y, z)` | requires `in_bounds`; ensures result = the list element at `index` |
| `get_or_air(x, y, z)` | total for any input; Air outside the world |
| `set(x, y, z, v)` | requires `in_bounds`; ensures only that one cell changes |
| `ground(x, y)` | the height of the highest solid voxel in the column, or none |
| `walkable(x, y)` | true exactly when the column is in the world, has solid ground of a walkable kind, and two cells of air above it |

The invariant `length cells ≡ W * D * H` is kept by every function that takes `&mut World`.

### `scenes` — building the six scenes

Scenes are built from **stamps**: small functions that place a house, a torii, a cherry tree,
a stone lantern, a bridge, a stretch of water. Each stamp takes an origin and writes only
inside its own bounding box, clipped to the world.

| Function | Contract |
|---|---|
| `stamp_*(world, x, y)` | the world keeps its length; cells outside the stamp's box are unchanged |
| `build(scene)` | returns a world whose spawn point, crane, shrine and every wisp start are walkable |
| `reachable(world, from, to)` | flood fill; ensures that a `true` comes with a walkable path |

The last two give the scene-level guarantee: **every scene can be finished**.

### `frame` — the framebuffer

```rattle
pub struct Frame {
    w: usize,
    h: usize,
    pixels: Vec<Rgb>,
    depth: Vec<u16>,
    ghost sized: { length pixels ≡ w * h × length depth ≡ w * h × w ≤ 1024 × h ≤ 512 },
}
```

| Function | Contract |
|---|---|
| `Frame::new(w, h)` | requires `w ≤ 1024 ∧ h ≤ 512`; every pixel black, every depth at the farthest |
| `put(x, y, d, c)` | total for any `x`, `y`; writes the pixel only if `x < w ∧ y < h ∧ d` is nearer than the stored depth; nothing else changes |
| `clear(c)` | every pixel = `c` |

`put` is the **only** way to draw, so "the renderer never writes outside the framebuffer"
follows from its contract alone.

### `iso` — isometric projection and voxel drawing

A voxel at `(x, y, z)` is drawn as a small 2:1 diamond-topped block, `TW = 8` pixels wide
and `TH = 4` pixels tall per face, relative to a camera offset `(cx, cy)`.

| Function | Contract |
|---|---|
| `project(x, y, z, cam)` | ensures `sx = (x - y) * TW / 2 - cx` and `sy = (x + y) * TH / 2 - z * TH - cy` |
| `depth(x, y, z)` | ensures `depth = x + y + z`, so nearer voxels have larger depth: drawing order is back to front |
| `draw_voxel(frame, x, y, z, v, light)` | draws the three visible faces through `Frame::put` only |
| `draw_world(frame, world, cam, lights)` | visits each visible voxel once; terminates (`#[total]`, measure = voxels left) |

Faces hidden by a neighbor (air test on `x+1`, `y+1`, `z+1`) are skipped, which keeps a
frame under budget.

### `light` — light

```rattle
pub struct Light { pub x: Fx, pub y: Fx, pub z: Fx, pub radius: u16, pub warmth: u8, pub flicker: u8 }
```

| Function | Contract |
|---|---|
| `level_at(lights, x, y, z, ambient)` | result in `ambient..=255`; adding a light never lowers it |
| `tint(c, level, warmth)` | result channels in `0..=255`; with `level = 0` equals ambient-scaled `c` |

Light falls off quadratically (`r² - d²`), computed per voxel face, not per pixel.

### `ascii` — framebuffer to characters

The terminal grid is `cols x rows`; each cell covers `cw x ch` pixels (by default 4 x 8,
matching a character's 1:2 aspect).

| Function | Contract |
|---|---|
| `ramp(l)` for `l` in `0..=255` | ensures the result is one of the ramp's characters, and is monotone: a brighter luma never gives a sparser glyph |
| `cell(frame, col, row)` | averages the cell's pixels; result glyph and color only depend on that cell |
| `encode(frame, out)` | writes exactly `rows` lines, each with `cols` glyphs and the color escapes between them; skips an escape when the color did not change |

The ramp, from sparse to dense: `` .,:;-=+*cxoaHNM#%@`` (tuned on screen).

### `actors` — Mio, Kon, wisps, kage

| Rule | Contract |
|---|---|
| `try_move(world, actor, dx, dy)` | the only way to move; ensures the new tile is walkable, or the actor stays |
| Wisp follow | a wisp moves toward Mio only while within her light radius; ensures it stays on walkable ground |
| Kage | moves toward the nearest light; never enters a cell lit above `KAGE_FEAR` |
| Kon | follows a path to the next goal, waits when more than 6 cells ahead |

### `game` — state and step

```rattle
pub struct Game {
    scene: Scene,
    world: World,
    mio: Actor,
    kon: Actor,
    wisps: Vec<Wisp>,
    kage: Vec<Kage>,
    radius: u16,
    bell_cooldown: u16,
    cranes: [bool; 4],
    events: Vec<Event>,
    ghost ok: { Invariant ... },
}
```

**The game invariant**, kept by every step and stated once in `specs/Game.antt`:

1. Mio, Kon, every wisp and every kage stand on walkable ground of the current world.
2. `R_MIN ≤ radius ≤ R_MAX`.
3. `bell_cooldown ≤ BELL_COOLDOWN`.
4. The number of following wisps is at most the scene's wisp count.

| Function | Contract |
|---|---|
| `Game::new(seed)` | ensures the invariant; scene is Title |
| `step(&mut self, input)` | `#[total]`; keeps the invariant; ensures `cranes.new` contains `cranes.old` (progress never goes back) |
| `finished(&self)` | true exactly when all four cranes are found and the finale has played |

### `events` — sound and text

The core never does IO. Each step pushes events (`Step(Surface)`, `WispJoined`, `Bell`,
`CraneFound(n)`, `Torii`, `KageNear(level)`, `Music(scene, layers)`), and `main` turns them
into terminal output:

- **Audio:** an OSC escape sequence that xterm.js ignores by default:
  `ESC ] 7701 ; sfx=bell BEL`, `ESC ] 7701 ; music=autumn;layers=3 BEL`.
- **Text:** haiku lines are part of the frame, drawn by the core into reserved rows.

| Function | Contract |
|---|---|
| `encode_event(e, out)` | writes one well-formed OSC sequence whose name is from the fixed list |

### `app` — the shell

`main` is `#[unconfined]` and holds no game logic:

1. Read `COLUMNS` and `LINES`, clamp them to the frame limits.
2. Loop at 20 frames per second: read the available input bytes, parse keys, call
   `Game::step`, render, encode, write once, flush, sleep the rest of the frame.
3. On `X`: restore the screen and exit.

## The browser page (not verified)

`web/index.html` replaces ttyd's default page (`ttyd --index`):

- **xterm.js** with a 6 to 7 px monospace font, dark background, no scrollback.
- An **OSC handler** (`term.parser.registerOscHandler(7701, ...)`) that forwards events to
  the audio engine.
- The **audio engine** in Web Audio: Karplus-Strong koto, breathy sine shakuhachi, noise
  bursts for steps and rain, bell partials for the suzu and temple bell, a scheduler that
  plays the *in* scale per scene with layers faded in and out.
- A **"click to begin"** overlay, since browsers only allow sound after a user gesture.

## Performance budget

At 250 x 120 characters with 4 x 8 pixel cells, the framebuffer is 1000 x 960 pixels.
Per frame at 20 fps:

- about 64 x 64 x 3 visible voxel faces at most, culled to about 8,000, each a few hundred
  pixels through `put`: well under 50 ms on one core with `o3 = True`;
- `encode` emits about 30,000 glyphs and fewer color escapes, roughly 150 to 300 KB per
  frame before compression. ttyd compresses its WebSocket stream; if bandwidth is a
  problem, `encode` will only resend rows that changed (still a pure function of two
  frames, so still provable).

## Proof plan

Order of work, each step ending with a green `bazel build`:

1. `fixed`, `color`: arithmetic lemmas, the base of everything.
2. `world`: `in_bounds`, `index`, `get`, `set`, `walkable`.
3. `frame`: `new`, `put`, `clear` (the key safety property).
4. `iso` and `ascii`: drawing and encoding, with loop invariants and measures.
5. `light`.
6. `actors` and `game`: the game invariant and monotone progress.
7. `scenes`: stamps, then the "every scene can be finished" check.
8. `app`: the unconfined shell, then the browser page and audio.

Visual milestones along the way: after step 4 the first voxel scene renders in ASCII on the
game URL; after step 6 it is playable; after step 8 it has sound.
