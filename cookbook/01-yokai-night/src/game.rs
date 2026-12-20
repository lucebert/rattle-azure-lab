//! Game state and rules: the player, the yokai, omamori and petals.

use crate::rng::Rng;
use crate::world::{Tile, World, HEIGHT, WIDTH};

pub const MAX_HEARTS: u32 = 3;
pub const PLAYER_LIGHT: i32 = 9;
const INVULNERABLE_FRAMES: u32 = 36;

#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Kind {
    /// Fox spirit: quick and curious.
    Kitsune,
    /// Ogre: slow but relentless once it sees you.
    Oni,
    /// River imp: never strays far from water.
    Kappa,
    /// Ghost: drifts through walls, only visible in light.
    Yurei,
}

impl Kind {
    /// Frames between two steps (lower is faster).
    fn pace(self) -> u32 {
        match self {
            Kind::Kitsune => 4,
            Kind::Oni => 9,
            Kind::Kappa => 6,
            Kind::Yurei => 11,
        }
    }

    fn sight(self) -> i32 {
        match self {
            Kind::Kitsune => 9,
            Kind::Oni => 12,
            Kind::Kappa => 7,
            Kind::Yurei => 14,
        }
    }

    pub fn name(self) -> &'static str {
        match self {
            Kind::Kitsune => "a kitsune",
            Kind::Oni => "an oni",
            Kind::Kappa => "a kappa",
            Kind::Yurei => "a yurei",
        }
    }
}

pub struct Yokai {
    pub x: i32,
    pub y: i32,
    pub kind: Kind,
    pub home: (i32, i32),
    timer: u32,
}

pub struct Petal {
    /// Screen position in 1/16 cell units.
    pub x: i32,
    pub y: i32,
    pub dx: i32,
    pub dy: i32,
    pub glyph: char,
}

#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Phase {
    Title,
    Playing,
    Won,
    Lost,
}

pub struct Game {
    pub world: World,
    pub phase: Phase,
    pub px: i32,
    pub py: i32,
    pub hearts: u32,
    pub omamori: Vec<(i32, i32)>,
    pub found: u32,
    pub total: u32,
    pub yokai: Vec<Yokai>,
    pub petals: Vec<Petal>,
    pub frame: u64,
    pub message: String,
    pub message_ttl: u32,
    pub invulnerable: u32,
    pub steps: u32,
    rng: Rng,
    seed: u64,
}

pub enum Input {
    Move(i32, i32),
    Confirm,
    Quit,
    Restart,
}

impl Game {
    pub fn new(seed: u64) -> Game {
        let world = World::generate(seed);
        let mut rng = Rng::new(seed ^ 0xA5A5_5A5A);
        let kinds = [Kind::Kitsune, Kind::Oni, Kind::Kappa, Kind::Yurei];
        let mut yokai = Vec::new();
        for (i, &(x, y)) in world.yokai_spots.iter().enumerate() {
            let mut kind = kinds[i % kinds.len()];
            if kind == Kind::Kappa {
                // Kappa live by the pond.
                kind = if x > 95 && y > 30 { Kind::Kappa } else { Kind::Kitsune };
            }
            yokai.push(Yokai { x, y, kind, home: (x, y), timer: rng.below(10) });
        }
        // Two kappa guaranteed near the pond banks.
        for &(x, y) in &[(99, 36), (99, 50)] {
            if world.can_walk(x, y) {
                yokai.push(Yokai { x, y, kind: Kind::Kappa, home: (x, y), timer: 0 });
            }
        }
        let omamori = world.omamori_spots.clone();
        let total = omamori.len() as u32;
        let (px, py) = world.start;
        Game {
            world,
            phase: Phase::Title,
            px,
            py,
            hearts: MAX_HEARTS,
            omamori,
            found: 0,
            total,
            yokai,
            petals: Vec::new(),
            frame: 0,
            message: String::from("Find the omamori charms. The shrine gate is sealed."),
            message_ttl: 200,
            invulnerable: 0,
            steps: 0,
            rng,
            seed,
        }
    }

    pub fn say(&mut self, text: &str) {
        self.message = String::from(text);
        self.message_ttl = 140;
    }

    /// Returns false when the player asked to quit.
    pub fn handle(&mut self, input: Input) -> bool {
        match (self.phase, input) {
            (_, Input::Quit) => return false,
            (Phase::Title, _) => self.phase = Phase::Playing,
            (Phase::Won, Input::Restart) | (Phase::Lost, Input::Restart) => {
                let next = self.seed.wrapping_mul(6364136223846793005).wrapping_add(1);
                *self = Game::new(next);
                self.phase = Phase::Playing;
            }
            (Phase::Playing, Input::Move(dx, dy)) => self.step(dx, dy),
            _ => {}
        }
        true
    }

    fn step(&mut self, dx: i32, dy: i32) {
        let (nx, ny) = (self.px + dx, self.py + dy);
        if self.world.can_walk(nx, ny) {
            self.px = nx;
            self.py = ny;
            self.steps += 1;
        } else {
            match self.world.get(nx, ny) {
                Tile::SealedGate => self.say("The gate is sealed. It hums, waiting for every omamori."),
                Tile::Water => self.say("Dark water. Something moves beneath the surface."),
                Tile::Lantern => self.say("A stone toro lantern. Its flame never goes out."),
                Tile::Door | Tile::HouseWall | Tile::Window => self.say("The villagers have barred their doors tonight."),
                _ => {}
            }
            return;
        }

        if let Some(i) = self.omamori.iter().position(|&p| p == (self.px, self.py)) {
            self.omamori.swap_remove(i);
            self.found += 1;
            if self.found == self.total {
                self.world.open_gate();
                self.say("All omamori found! The shrine gate opens with a soft chime.");
            } else {
                let text = format!("Omamori found ({}/{}). The lanterns burn brighter.", self.found, self.total);
                self.say(&text);
            }
        }

        if self.world.get(self.px, self.py) == Tile::Shrine {
            self.phase = Phase::Won;
        }
    }

    pub fn tick(&mut self, screen_w: i32, screen_h: i32) {
        self.frame += 1;
        if self.message_ttl > 0 {
            self.message_ttl -= 1;
        }
        self.update_petals(screen_w, screen_h);
        if self.phase != Phase::Playing {
            return;
        }
        if self.invulnerable > 0 {
            self.invulnerable -= 1;
        }
        self.update_yokai();
        self.check_contact();
    }

    fn update_yokai(&mut self) {
        let (px, py) = (self.px, self.py);
        for i in 0..self.yokai.len() {
            let (x, y, kind, home, timer) = {
                let y = &self.yokai[i];
                (y.x, y.y, y.kind, y.home, y.timer)
            };
            if timer > 0 {
                self.yokai[i].timer = timer - 1;
                continue;
            }
            self.yokai[i].timer = kind.pace();

            let dist = (px - x).abs() + (py - y).abs();
            let chasing = dist <= kind.sight();
            let (mut dx, mut dy) = if chasing {
                ((px - x).signum(), (py - y).signum())
            } else {
                match self.rng.below(5) {
                    0 => (1, 0),
                    1 => (-1, 0),
                    2 => (0, 1),
                    3 => (0, -1),
                    _ => (0, 0),
                }
            };
            // Leashed yokai drift back home.
            let leash = if kind == Kind::Kappa { 8 } else { 22 };
            if !chasing && (x - home.0).abs() + (y - home.1).abs() > leash {
                dx = (home.0 - x).signum();
                dy = (home.1 - y).signum();
            }
            // Move along one axis at a time, preferring the longer one.
            let try_first_x = (px - x).abs() >= (py - y).abs() || !chasing;
            let moves = if try_first_x { [(dx, 0), (0, dy)] } else { [(0, dy), (dx, 0)] };
            for (mx, my) in moves {
                if mx == 0 && my == 0 {
                    continue;
                }
                let (nx, ny) = (x + mx, y + my);
                let ok = if kind == Kind::Yurei {
                    nx > 1 && ny > crate::world::SKY_ROWS && nx < WIDTH - 2 && ny < HEIGHT - 2
                } else {
                    self.world.can_walk(nx, ny) && self.world.get(nx, ny) != Tile::Shrine
                };
                if ok && !self.occupied(nx, ny, i) {
                    self.yokai[i].x = nx;
                    self.yokai[i].y = ny;
                    break;
                }
            }
        }
    }

    fn occupied(&self, x: i32, y: i32, except: usize) -> bool {
        self.yokai.iter().enumerate().any(|(j, o)| j != except && o.x == x && o.y == y)
    }

    fn check_contact(&mut self) {
        if self.invulnerable > 0 {
            return;
        }
        let hit = self.yokai.iter().find(|y| y.x == self.px && y.y == self.py).map(|y| y.kind);
        if let Some(kind) = hit {
            self.hearts = self.hearts.saturating_sub(1);
            self.invulnerable = INVULNERABLE_FRAMES;
            if self.hearts == 0 {
                self.phase = Phase::Lost;
            } else {
                let text = format!("You were caught by {}! Run!", kind.name());
                self.say(&text);
            }
        }
    }

    fn update_petals(&mut self, screen_w: i32, screen_h: i32) {
        let target = ((screen_w * screen_h) / 90).clamp(10, 70) as usize;
        while self.petals.len() < target {
            let glyph = match self.rng.below(4) {
                0 => '\'',
                1 => '`',
                2 => ',',
                _ => '.',
            };
            let start_y = if self.petals.is_empty() || self.rng.chance(30) {
                self.rng.range(0, screen_h * 16)
            } else {
                -16
            };
            self.petals.push(Petal {
                x: self.rng.range(-screen_w * 4, screen_w * 16),
                y: start_y,
                dx: self.rng.range(3, 9),
                dy: self.rng.range(2, 6),
                glyph,
            });
        }
        let sway = ((self.frame / 12) % 4) as i32 - 1;
        for p in self.petals.iter_mut() {
            p.x += p.dx + sway;
            p.y += p.dy;
        }
        let (w, h) = (screen_w * 16, screen_h * 16);
        self.petals.retain(|p| p.x < w && p.y < h);
    }
}
