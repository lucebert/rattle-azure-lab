# AKARI 灯り — a lantern for the way home

*A short, poetic ASCII game about letting go, written in pure Rattle.*

> The river is dark —
> one paper lantern drifting,
> no flame to follow.

## Pitch

It is the last night of **Obon**, the summer festival when the dead come home to visit
and are guided back by lanterns floating down the river (*tōrō nagashi*).
This year, the river lanterns will not light. The spirits are lost between the worlds.

**Mio**, a young girl from a mountain village, takes her late grandmother's paper lantern
and walks into four memories of the seasons she spent with her. In each one she finds a
paper crane her grandmother folded, and guides the lost spirits back to the light.

At dawn, Mio sets the last lantern on the river, and says goodbye.

- **Length:** 15 to 20 minutes. One sitting, no grind, no fail state that sends you back far.
- **Tone:** quiet, warm, bittersweet. *Mono no aware*: the gentle sadness of things that pass.
- **No combat.** Light, sound and patience are the only tools.
- **Audience:** fans of anime, manga and Japanese culture. Every scene should read
  instantly as "Japan at night, festival season, Ghibli-like warmth", without copying any
  existing work.

## Characters

| | Who | Role |
|---|---|---|
| **Mio** 澪 | 12 years old, yukata with a goldfish pattern, straw sandals. Her name means "waterway". | The player. Carries the lantern. |
| **Grandmother Fumi** 文 | Never seen directly. Her name means "letters". She wrote a haiku for every season. | Present through memories, cranes and haiku. |
| **Kon** コン | A small white fox spirit with a red bib and one ember-orange tail tip. Named after the sound a fox makes in Japanese. | Guide. Trots ahead, waits, yips at secrets. Never speaks. |
| **Hitodama** 人魂 | Pale blue-white wisps: the lost spirits of the village's dead. | Follow Mio while they stay in her light. |
| **Kage** 影 | Shadow shapes that drink light. Faceless, ink-like, they slide along walls. | The only threat: they dim the lantern and scatter the wisps. |

## The core loop

1. **Walk** a small isometric scene with the lantern. Its light is Mio's *hope*: a radius
   that grows with every wisp she carries and shrinks when a kage touches it.
2. **Gather wisps.** A hitodama drifts toward Mio when it enters her light, and follows
   her as long as it stays inside it.
3. **Ring the bell.** Mio's *suzu* bell (`Space`) sends a ripple of sound that pushes kage
   back for a few seconds. It needs a few seconds to recharge.
4. **Find the crane.** Each memory hides one paper crane (*orizuru*). Picking it up shows
   one of Grandmother Fumi's haiku and reveals the way to the season's shrine.
5. **Bring the wisps home.** Leading the wisps through the shrine's torii completes the
   memory. The season dissolves into the night village.

If the lantern goes out, Mio kneels, Kon nuzzles her, and the flame relights at the last
torii she passed. The wisps she lost wait where she dropped them. Nothing else is lost.

## The village: the hub

**Night of Obon, Kawabe village.** A hill village on a river under a huge summer moon.
Paper lanterns on strings between houses, a festival stall with goldfish and masks, a
drum tower (*yagura*) in the square with no one dancing.

Four old torii gates stand around the village, each veiled in a different color of mist.
Each leads into one memory. They can be visited in any order. When all four are done,
the path to the river opens.

## The four memories

Each memory is one small scene (two or three screens), with its own palette, weather,
music mode and one new idea.

### 春 Spring — Sakura Hill

- **Scene:** a hillside shrine under cherry trees in full bloom, stone steps, a tea house.
- **Weather:** petals drifting on the wind.
- **New idea:** wind gusts push the wisps. Use the tea house and the trees as windbreaks.
- **Memory:** the afternoon Grandmother taught Mio to fold her first crane.

> Your hands folding paper —
> a crane takes wing from your lap,
> petals in my tea.

### 夏 Summer — Firefly Paddies

- **Scene:** terraced rice paddies at dusk, a scarecrow, a wooden water wheel, frogs.
- **Weather:** fireflies, heat shimmer on the water.
- **New idea:** fireflies and wisps look alike. Only the true wisps follow the bell's echo.
- **Memory:** catching fireflies in a jar, and letting them go.

> Fireflies in the rice —
> you said each one is a name
> someone still recalls.

### 秋 Autumn — Maple Temple

- **Scene:** a mountain temple in a bamboo grove, red maple trees, a stone garden raked
  in waves, a huge temple bell.
- **Weather:** falling red leaves, a little rain.
- **New idea:** the kage hide in the bamboo. The temple bell, rung once, lights the whole
  garden for a moment.
- **Memory:** sweeping leaves from the temple steps, again and again, laughing at the wind.

> Red leaves on the steps —
> you swept them, and swept again,
> smiling at the wind.

### 冬 Winter — The Snow Bridge

- **Scene:** a frozen stream, a red arched bridge, snow on stone lanterns, a lone
  persimmon tree with one fruit left.
- **Weather:** heavy snow, breath visible, silence.
- **New idea:** footprints. Kage follow Mio's tracks; walk in Grandmother's old
  footprints, glowing faintly in the snow, to leave none.
- **Memory:** the last winter, walking slowly together across the bridge.

> Snow on the old bridge —
> your footprints end where mine start.
> I carry the light.

## The finale: the river

With all four cranes, the village lanterns light one by one and the villagers' silhouettes
appear, dancing slowly around the yagura (*Bon odori*). The path to the river opens.

At the water, every wisp Mio guided rises, and becomes a floating lantern. Mio unfolds the
four cranes, and finds Grandmother Fumi's last haiku written inside, across all four.
She sets her grandmother's lantern on the water, the last one. The camera rises slowly as
hundreds of lanterns drift down the river toward the sea, and the sky turns pink.

> Go gently, Grandma.
> The lantern knows the river.
> Dawn. The first cicada.

**Credits** roll over the morning river, with Kon asleep on Mio's lap.

This is the shot for social media: a slow, wide pan over a river of ASCII lanterns at dawn.

## Art direction

**Technique.** Each scene is a small world of voxels (little cubes) drawn in isometric view
into a pixel framebuffer, then turned into ASCII: every terminal cell becomes a character
chosen by brightness (` .:-=+*#%@`, then dense letters `MNH`) and colored with the pixel's
true 24-bit color. Shown in a browser terminal with a tiny font (6 to 7 px), the result
is about 250 x 120 characters: dense enough to read as painted pixel art, while every
character stays visible up close.

**Rules.**

- **Night first.** Deep indigo and teal shadows, with warm amber light from lanterns.
  Every light source flickers slightly.
- **One accent color per season:** sakura pink, firefly green-gold, maple red, snow
  blue-white. The village hub is amber and festival red.
- **Faces of voxels are shaded** in three tones: top lit, left mid, right dark, as in a
  woodblock print. Edges of roofs get a thin bright highlight.
- **Particles everywhere, but sparse:** petals, fireflies, leaves, snow, embers from the
  lantern, ripples on water.
- **Characters are tiny and readable:** Mio is a small silhouette with a glowing lantern;
  Kon is a white shape with an orange tail tip. The light, not the sprite, draws the eye.
- **Japanese typography** in the interface: chapter titles in kanji with their reading
  (`春 haru`), haiku shown line by line, fading in.
- **Camera:** slow follow with a soft lag. A short zoom-in on each crane and haiku.

**Signature moments to design first** (they sell the game):

1. The title screen: Mio's lantern, alone, on the dark river.
2. The first crane: the scene dims, the haiku appears line by line.
3. The temple bell lighting the whole autumn garden at once.
4. The river of lanterns at dawn.

## Audio direction

All music and sound is **generated in real time** in the browser with the Web Audio API:
no samples, no licensed music, so everything is original and the game stays tiny.

**Music.** Slow, sparse, built on the Japanese *in* (miyako-bushi) scale:
E, F, A, B, C. Each layer fades in with the player's progress.

| Layer | Instrument (synthesized) | When |
|---|---|---|
| Base | Koto-like pluck (Karplus-Strong string synthesis) | Always, a few notes per bar |
| Breath | Shakuhachi-like flute: sine with breath noise and slow vibrato | When Mio carries wisps |
| Pulse | Soft taiko heartbeat | When a kage is near |
| Air | Furin wind chimes, random and rare | In the village and in spring |

| Scene | Mode and tempo | Color |
|---|---|---|
| Village | *In* scale on E, 60 bpm | Festival drum far away, chimes |
| Spring | *Yo* scale (brighter), 72 bpm | Airy, flute leads |
| Summer | *In* on A, 66 bpm | Frogs and cicadas as rhythm |
| Autumn | *In* on B, 54 bpm | Temple bell drones, rain |
| Winter | *In* on E, 40 bpm, very sparse | Almost silence, a single koto |
| Finale | *Yo* on E, slowly building | All layers, then a single held note at dawn |

**Sound effects.**

| Event | Sound |
|---|---|
| Steps | Gravel, wood, grass, snow: short filtered noise bursts |
| Lantern | Soft crackle loop; a breath when it shrinks, a whoosh when it grows |
| Wisp joins | A rising two-note chime on the scale |
| Wisp lost | The same two notes, falling |
| Suzu bell | Bright metallic ring with a long tail |
| Kage near | A low, slow rumble under everything |
| Crane found | Paper rustle, then a koto arpeggio |
| Torii | A deep temple bell |
| Kon | A small "kon!" yip: a quick pitch drop |

## Controls

| Key | Action |
|---|---|
| `W A S D`, `Z Q S D` or arrows | Walk |
| `Space` | Ring the suzu bell |
| `E` | Interact: read, pick up, pass a torii |
| `M` | Mute music / sound |
| `X` | Pause and quit |

## Scope

The game is deliberately small, so that it can be finished, verified and polished.

| | Count |
|---|---|
| Scenes | 6: title, village, four memories, river finale |
| Characters | Mio, Kon, wisps, kage |
| Mechanics | Walk, light radius, follow, bell, interact |
| Text | 7 haiku, a few lines of village signs |
| Play time | 15 to 20 minutes |

## What is proved

The game is written in pure Rattle, so the compiler checks these properties on every build.
They are what we can honestly say on social media:

- The renderer never reads or writes outside the framebuffer or the voxel world.
- No arithmetic in the game overflows, and nothing in the game loop can crash.
- Mio, Kon and the kage can only stand on walkable ground.
- The lantern's light radius always stays between its minimum and maximum.
- A finished memory stays finished: progress never goes backward.
- Every frame terminates: the game cannot freeze.

The browser page that plays the audio is JavaScript, outside Rattle, and is not verified.
