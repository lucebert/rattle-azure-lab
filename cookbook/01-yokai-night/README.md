# Yokai Night 妖怪の夜

A real-time ASCII night walk through a haunted Japanese village, written in
[Rattle](https://github.com/anthropics/rattle)'s Rust dialect.

Wander a moonlit village under Mount Fuji with a paper lantern. Collect every
**omamori** charm hidden in the village, the bamboo grove, the koi pond and on
sakura hill, avoid the **yokai** that roam the night, and reach the **Moon Shrine**
once its sealed gate opens.

## Features

- 24-bit color ASCII rendering with dynamic lighting: your lantern, stone toro
  lanterns, glowing windows and the shrine all cast warm, flickering light
- A procedurally generated 150x60 world: village, bamboo grove, koi pond with a
  bridge and an island, sakura hill, Mount Fuji and a starry sky
- Four yokai with their own behavior:
  - `f` **kitsune**: fast and curious
  - `O` **oni**: slow but relentless once it spots you
  - `k` **kappa**: never strays far from the pond
  - `Y` **yurei**: drifts through walls and flickers in the light
- In the dark you only see their red eyes `"`
- Falling sakura petals, twinkling stars, shimmering water
- Lanterns burn brighter with every omamori you find

## Controls

| Key | Action |
|---|---|
| `W A S D`, `Z Q S D`, `H J K L` or arrows | Move |
| `R` | New night (after winning or losing) |
| `X` or `Ctrl-C` | Quit |

## Why Rattle?

The game is written in Rattle's **Rust dialect**, so the compiler proves the
whole program free of undefined behavior (no out-of-bounds access, no
use-after-free, no data race) without a single handwritten proof.

The next step is to give the movement core in [`src/world.rs`](src/world.rs)
plain-Rattle contracts, so that it is **proved** that:

- the game never reads outside the map (`index` is only called on cells that
  satisfy `in_bounds`)
- no creature except the yurei ever stands on a non-walkable tile (`can_walk`
  is the only way to move)

## Build and play

Rattle only targets x86-64 Linux. Use the VM from this repository's
[Terraform setup](../../README.md), then build the Rattle toolchain.

With Rattle, from a Bazel module that depends on `@rattle`
(see [`tests/outside`](https://github.com/anthropics/rattle/tree/main/rattle/tests/outside)):

```bash
bazel build //cookbook/01-yokai-night:yokai-night
YOKAI_BIN=bazel-bin/cookbook/01-yokai-night/yokai-night ./play.sh
```

The same source also builds with plain Rust, which is handy for play-testing:

```bash
cargo build --release
./play.sh
```

`play.sh` puts the terminal in raw mode and always restores it: Rattle's
standard library can read terminal settings (`TCGETS`) but cannot change them.

A terminal of at least 100x32 with true-color support looks best.

## License

MIT
