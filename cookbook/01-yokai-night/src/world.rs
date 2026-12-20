//! The world map: tiles, procedural generation and the movement rules.
//!
//! This module is the "verified core" of the game: `index`, `in_bounds` and
//! `can_walk` are the functions we will give Rattle contracts to, so that the
//! player provably never reads outside the map and never walks through a wall.

use crate::rng::{hash2, Rng};

pub const WIDTH: i32 = 150;
pub const HEIGHT: i32 = 60;

/// Number of sky rows at the top of the map (moon, Mount Fuji).
pub const SKY_ROWS: i32 = 11;

pub const SHRINE_X: i32 = 75;
pub const GATE_Y: i32 = 21;

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Tile {
    Sky,
    Star,
    Moon,
    Mountain,
    Snow,
    Grass,
    TallGrass,
    Path,
    Water,
    Bridge,
    Bamboo,
    Sakura,
    Pine,
    Rock,
    Fence,
    Roof,
    HouseWall,
    Window,
    Door,
    Lantern,
    ToriiPillar,
    ToriiBeam,
    SealedGate,
    ShrineFloor,
    Shrine,
}

impl Tile {
    pub fn walkable(self) -> bool {
        matches!(
            self,
            Tile::Grass
                | Tile::TallGrass
                | Tile::Path
                | Tile::Bridge
                | Tile::Door
                | Tile::ToriiBeam
                | Tile::ShrineFloor
                | Tile::Shrine
        )
    }

    /// Light emitted by the tile: (radius, warmth 0..=255).
    pub fn light(self) -> Option<(i32, u8)> {
        match self {
            Tile::Lantern => Some((7, 255)),
            Tile::Window => Some((4, 200)),
            Tile::Shrine => Some((6, 160)),
            Tile::SealedGate => Some((3, 60)),
            _ => None,
        }
    }
}

pub struct World {
    tiles: Vec<Tile>,
    pub start: (i32, i32),
    pub omamori_spots: Vec<(i32, i32)>,
    pub yokai_spots: Vec<(i32, i32)>,
}

pub fn in_bounds(x: i32, y: i32) -> bool {
    x >= 0 && y >= 0 && x < WIDTH && y < HEIGHT
}

/// Row-major index of a cell. Callers must check `in_bounds` first.
pub fn index(x: i32, y: i32) -> usize {
    (y * WIDTH + x) as usize
}

impl World {
    pub fn get(&self, x: i32, y: i32) -> Tile {
        if in_bounds(x, y) {
            self.tiles[index(x, y)]
        } else {
            Tile::Bamboo
        }
    }

    fn set(&mut self, x: i32, y: i32, t: Tile) {
        if in_bounds(x, y) {
            let i = index(x, y);
            self.tiles[i] = t;
        }
    }

    /// The one movement rule of the game: a creature may enter a cell only if
    /// it is inside the map and its tile is walkable.
    pub fn can_walk(&self, x: i32, y: i32) -> bool {
        in_bounds(x, y) && self.get(x, y).walkable()
    }

    /// Opens the sealed shrine gate once every omamori has been found.
    pub fn open_gate(&mut self) {
        for x in (SHRINE_X - 1)..=(SHRINE_X + 1) {
            if self.get(x, GATE_Y) == Tile::SealedGate {
                self.set(x, GATE_Y, Tile::ShrineFloor);
            }
        }
    }

    pub fn region_name(&self, x: i32, y: i32) -> (&'static str, &'static str) {
        if y <= GATE_Y {
            ("神社", "Moon Shrine")
        } else if x < 52 && y < 34 {
            ("村", "Lantern Village")
        } else if x < 60 && y >= 34 {
            ("竹林", "Bamboo Grove")
        } else if x > 96 && y > 30 {
            ("池", "Koi Pond")
        } else if x > 100 {
            ("桜", "Sakura Hill")
        } else {
            ("道", "Old Road")
        }
    }

    pub fn generate(seed: u64) -> World {
        let mut rng = Rng::new(seed);
        let mut w = World {
            tiles: vec![Tile::Grass; (WIDTH * HEIGHT) as usize],
            start: (SHRINE_X, 27),
            omamori_spots: Vec::new(),
            yokai_spots: Vec::new(),
        };

        w.sky_and_fuji(&mut rng);
        w.meadow();
        w.borders(&mut rng);
        w.bamboo_grove(&mut rng);
        w.pond();
        w.roads();
        w.village();
        w.shrine();
        w.trees_and_rocks(&mut rng);
        w.lanterns();
        w.place_spots(&mut rng);
        w
    }

    fn sky_and_fuji(&mut self, rng: &mut Rng) {
        for y in 0..SKY_ROWS {
            for x in 0..WIDTH {
                let t = if rng.chance(3) { Tile::Star } else { Tile::Sky };
                self.set(x, y, t);
            }
        }
        // Distant ridge.
        for x in 0..WIDTH {
            let h = 2 + (hash2(x / 6, 0, 7) % 3) as i32;
            for y in (SKY_ROWS - h)..SKY_ROWS {
                self.set(x, y, Tile::Mountain);
            }
        }
        // Mount Fuji: a wide triangle with a snow cap.
        let peak = 1;
        for y in peak..SKY_ROWS {
            let half = (y - peak) * 3 + 2;
            for x in (SHRINE_X - half)..=(SHRINE_X + half) {
                let snowy = y < peak + 3 || (y < peak + 4 && hash2(x, y, 3) % 3 != 0);
                self.set(x, y, if snowy { Tile::Snow } else { Tile::Mountain });
            }
        }
        // Moon.
        for (dx, dy) in [(0, 0), (1, 0), (0, 1), (1, 1), (-1, 0), (2, 1)] {
            self.set(124 + dx, 2 + dy, Tile::Moon);
        }
    }

    fn meadow(&mut self) {
        for y in SKY_ROWS..HEIGHT {
            for x in 0..WIDTH {
                let t = if hash2(x, y, 11) % 10 == 0 { Tile::TallGrass } else { Tile::Grass };
                self.set(x, y, t);
            }
        }
    }

    fn borders(&mut self, rng: &mut Rng) {
        for y in SKY_ROWS..HEIGHT {
            for x in 0..WIDTH {
                let edge = x.min(WIDTH - 1 - x).min(HEIGHT - 1 - y);
                let thick = 2 + (hash2(x / 3, y / 3, 5) % 3) as i32;
                if edge < thick || (y == SKY_ROWS) {
                    let t = if y == SKY_ROWS || rng.chance(70) { Tile::Bamboo } else { Tile::Pine };
                    self.set(x, y, t);
                }
            }
        }
    }

    fn bamboo_grove(&mut self, rng: &mut Rng) {
        for y in 36..(HEIGHT - 3) {
            for x in 3..56 {
                // Winding trails keep the grove explorable.
                let trail = (x + y / 2) % 9 == 0 || (y % 7 == 0 && x % 13 > 2);
                if !trail && rng.chance(48) {
                    self.set(x, y, Tile::Bamboo);
                }
            }
        }
    }

    fn pond(&mut self) {
        let (cx, cy, rx, ry) = (118, 43, 18, 8);
        for y in (cy - ry)..=(cy + ry) {
            for x in (cx - rx)..=(cx + rx) {
                let dx = (x - cx) * ry;
                let dy = (y - cy) * rx;
                if dx * dx + dy * dy <= rx * rx * ry * ry {
                    self.set(x, y, Tile::Water);
                }
            }
        }
        // Island and bridge.
        for y in (cy - 1)..=(cy + 1) {
            for x in (cx - 3)..=(cx + 3) {
                self.set(x, y, Tile::Grass);
            }
        }
        for x in (cx - rx - 1)..(cx - 3) {
            self.set(x, cy, Tile::Bridge);
        }
    }

    fn roads(&mut self) {
        // East-west road.
        for x in 3..(WIDTH - 3) {
            self.set(x, 27, Tile::Path);
            if x % 2 == 0 {
                self.set(x, 28, Tile::Path);
            }
        }
        // North to the shrine, south into the grove.
        for y in GATE_Y..(HEIGHT - 4) {
            self.set(SHRINE_X, y, Tile::Path);
        }
        // Path to the pond bridge.
        for y in 27..=43 {
            self.set(98, y, Tile::Path);
        }
        for x in 98..100 {
            self.set(x, 43, Tile::Path);
        }
    }

    fn house(&mut self, x0: i32, y0: i32, w: i32) {
        // Roof (two rows, flaring out), walls with windows, a door.
        for x in (x0 - 1)..=(x0 + w) {
            self.set(x, y0, Tile::Roof);
        }
        for x in x0..(x0 + w) {
            self.set(x, y0 + 1, Tile::Roof);
            self.set(x, y0 + 2, Tile::HouseWall);
            self.set(x, y0 + 3, Tile::HouseWall);
        }
        self.set(x0 + 1, y0 + 2, Tile::Window);
        self.set(x0 + w - 2, y0 + 2, Tile::Window);
        self.set(x0 + w / 2, y0 + 3, Tile::Door);
    }

    fn village(&mut self) {
        let houses = [(8, 14, 9), (21, 13, 11), (36, 15, 8), (10, 20, 10), (25, 19, 8), (38, 21, 9)];
        for (x, y, w) in houses {
            self.house(x, y, w);
        }
        // Low fences around gardens.
        for x in 6..50 {
            if x % 5 != 0 {
                self.set(x, 31, Tile::Fence);
            }
        }
    }

    fn shrine(&mut self) {
        let (x0, x1, y0, y1) = (SHRINE_X - 10, SHRINE_X + 10, SKY_ROWS + 1, GATE_Y);
        for y in y0..=y1 {
            for x in x0..=x1 {
                let border = x == x0 || x == x1 || y == y0 || y == y1;
                self.set(x, y, if border { Tile::Fence } else { Tile::ShrineFloor });
            }
        }
        // The shrine itself.
        for x in (SHRINE_X - 4)..=(SHRINE_X + 4) {
            self.set(x, y0 + 2, Tile::Roof);
        }
        for x in (SHRINE_X - 3)..=(SHRINE_X + 3) {
            self.set(x, y0 + 3, Tile::Roof);
            self.set(x, y0 + 4, Tile::HouseWall);
        }
        self.set(SHRINE_X, y0 + 4, Tile::Shrine);
        self.set(SHRINE_X - 7, y0 + 5, Tile::Lantern);
        self.set(SHRINE_X + 7, y0 + 5, Tile::Lantern);
        // Sealed gate in the south wall.
        for x in (SHRINE_X - 1)..=(SHRINE_X + 1) {
            self.set(x, GATE_Y, Tile::SealedGate);
        }
        // Torii in front of the gate.
        let ty = GATE_Y + 2;
        for x in (SHRINE_X - 4)..=(SHRINE_X + 4) {
            self.set(x, ty, Tile::ToriiBeam);
        }
        self.set(SHRINE_X - 3, ty + 1, Tile::ToriiPillar);
        self.set(SHRINE_X + 3, ty + 1, Tile::ToriiPillar);
        self.set(SHRINE_X - 3, ty + 2, Tile::ToriiPillar);
        self.set(SHRINE_X + 3, ty + 2, Tile::ToriiPillar);
    }

    fn trees_and_rocks(&mut self, rng: &mut Rng) {
        for y in (SKY_ROWS + 1)..(HEIGHT - 2) {
            for x in 2..(WIDTH - 2) {
                let t = self.get(x, y);
                if t != Tile::Grass && t != Tile::TallGrass {
                    continue;
                }
                let sakura_zone = x > 100 && y < 34;
                let p = if sakura_zone { 9 } else { 2 };
                if rng.chance(p) {
                    self.set(x, y, Tile::Sakura);
                } else if rng.chance(1) {
                    self.set(x, y, if rng.chance(50) { Tile::Rock } else { Tile::Pine });
                }
            }
        }
    }

    fn lanterns(&mut self) {
        for x in (6..(WIDTH - 6)).step_by(12) {
            self.set(x, 26, Tile::Lantern);
        }
        for y in ((GATE_Y + 4)..(HEIGHT - 6)).step_by(8) {
            self.set(SHRINE_X - 2, y, Tile::Lantern);
        }
        self.set(96, 41, Tile::Lantern);
        self.set(30, 44, Tile::Lantern);
    }

    /// Flood fill from the start: every omamori and yokai is placed on a cell
    /// the player can actually reach.
    fn reachable(&self) -> Vec<bool> {
        let mut seen = vec![false; (WIDTH * HEIGHT) as usize];
        let mut stack = vec![self.start];
        while let Some((x, y)) = stack.pop() {
            if !self.can_walk(x, y) || seen[index(x, y)] {
                continue;
            }
            seen[index(x, y)] = true;
            stack.push((x + 1, y));
            stack.push((x - 1, y));
            stack.push((x, y + 1));
            stack.push((x, y - 1));
        }
        seen
    }

    fn place_spots(&mut self, rng: &mut Rng) {
        let seen = self.reachable();
        // One omamori per region of interest: (x0, y0, x1, y1).
        let regions = [
            (5, 13, 50, 30),    // village
            (5, 37, 30, 56),    // west grove
            (30, 37, 56, 56),   // east grove
            (112, 41, 124, 45), // pond island
            (100, 13, 145, 33), // sakura hill
            (60, 30, 95, 56),   // southern fields
            (125, 34, 146, 56), // far east
        ];
        for (x0, y0, x1, y1) in regions {
            for _ in 0..500 {
                let x = rng.range(x0, x1);
                let y = rng.range(y0, y1);
                if in_bounds(x, y) && seen[index(x, y)] && (x, y) != self.start {
                    self.omamori_spots.push((x, y));
                    break;
                }
            }
        }
        let mut tries = 0;
        while self.yokai_spots.len() < 11 && tries < 5000 {
            tries += 1;
            let x = rng.range(3, WIDTH - 4);
            let y = rng.range(GATE_Y + 2, HEIGHT - 4);
            let far = (x - self.start.0).abs() + (y - self.start.1).abs() > 18;
            if far && seen[index(x, y)] {
                self.yokai_spots.push((x, y));
            }
        }
    }
}
