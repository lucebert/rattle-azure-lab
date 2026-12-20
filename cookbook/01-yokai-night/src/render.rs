//! Rendering: 24-bit ANSI colors, dynamic lantern lighting and overlays.

use crate::game::{Game, Kind, Phase, MAX_HEARTS, PLAYER_LIGHT};
use crate::rng::hash2;
use crate::world::{Tile, HEIGHT, SKY_ROWS, WIDTH};
use std::fmt::Write;

#[derive(Clone, Copy, PartialEq, Eq)]
pub struct Rgb(pub u8, pub u8, pub u8);

const BLACK: Rgb = Rgb(6, 6, 14);
const NIGHT: Rgb = Rgb(10, 12, 28);
const HUD_BG: Rgb = Rgb(16, 10, 22);
const AMBIENT: i32 = 70;

#[derive(Clone, Copy)]
struct Cell {
    ch: char,
    fg: Rgb,
    bg: Rgb,
}

/// A grid of colored characters, flushed to the terminal in one write.
pub struct Canvas {
    w: i32,
    h: i32,
    cells: Vec<Cell>,
}

/// Zero-width marker for the second half of a wide (CJK) character.
const SKIP: char = '\0';

fn is_wide(c: char) -> bool {
    let u = c as u32;
    (0x2E80..=0xA4CF).contains(&u) || (0xF900..=0xFAFF).contains(&u) || (0xFF00..=0xFF60).contains(&u)
}

fn scale(c: Rgb, num: i32, den: i32) -> Rgb {
    let f = |v: u8| ((v as i32 * num) / den).clamp(0, 255) as u8;
    Rgb(f(c.0), f(c.1), f(c.2))
}

fn mix(a: Rgb, b: Rgb, t: i32) -> Rgb {
    // t in 0..=256: 0 gives a, 256 gives b.
    let f = |x: u8, y: u8| ((x as i32 * (256 - t) + y as i32 * t) / 256).clamp(0, 255) as u8;
    Rgb(f(a.0, b.0), f(a.1, b.1), f(a.2, b.2))
}

impl Canvas {
    pub fn new(w: i32, h: i32) -> Canvas {
        let blank = Cell { ch: ' ', fg: BLACK, bg: BLACK };
        Canvas { w, h, cells: vec![blank; (w.max(1) * h.max(1)) as usize] }
    }

    fn put(&mut self, x: i32, y: i32, ch: char, fg: Rgb, bg: Rgb) {
        if x >= 0 && y >= 0 && x < self.w && y < self.h {
            let i = (y * self.w + x) as usize;
            self.cells[i] = Cell { ch, fg, bg };
        }
    }

    fn fg_at(&mut self, x: i32, y: i32, ch: char, fg: Rgb) {
        if x >= 0 && y >= 0 && x < self.w && y < self.h {
            let i = (y * self.w + x) as usize;
            self.cells[i].ch = ch;
            self.cells[i].fg = fg;
        }
    }

    /// Writes text starting at column `x`; wide characters take two columns.
    pub fn text(&mut self, x: i32, y: i32, s: &str, fg: Rgb, bg: Rgb) -> i32 {
        let mut cx = x;
        for c in s.chars() {
            if is_wide(c) {
                if cx + 1 >= self.w {
                    break;
                }
                self.put(cx, y, c, fg, bg);
                self.put(cx + 1, y, SKIP, fg, bg);
                cx += 2;
            } else {
                self.put(cx, y, c, fg, bg);
                cx += 1;
            }
        }
        cx
    }

    fn display_width(s: &str) -> i32 {
        s.chars().map(|c| if is_wide(c) { 2 } else { 1 }).sum()
    }

    pub fn centered(&mut self, y: i32, s: &str, fg: Rgb, bg: Rgb) {
        let x = (self.w - Canvas::display_width(s)) / 2;
        self.text(x, y, s, fg, bg);
    }

    fn fill_row(&mut self, y: i32, bg: Rgb) {
        for x in 0..self.w {
            self.put(x, y, ' ', bg, bg);
        }
    }

    /// Darkens a rectangle, for modal panels.
    fn shade(&mut self, x0: i32, y0: i32, x1: i32, y1: i32) {
        for y in y0.max(0)..y1.min(self.h) {
            for x in x0.max(0)..x1.min(self.w) {
                let i = (y * self.w + x) as usize;
                let c = self.cells[i];
                self.cells[i] = Cell { ch: c.ch, fg: scale(c.fg, 1, 5), bg: scale(c.bg, 1, 4) };
            }
        }
    }

    /// Builds the whole frame as one string of ANSI escapes.
    pub fn flush(&self, out: &mut String) {
        out.clear();
        out.push_str("\x1b[H");
        let mut last: Option<(Rgb, Rgb)> = None;
        for y in 0..self.h {
            let _ = write!(out, "\x1b[{};1H", y + 1);
            for x in 0..self.w {
                let c = self.cells[(y * self.w + x) as usize];
                if c.ch == SKIP {
                    continue;
                }
                if last != Some((c.fg, c.bg)) {
                    let _ = write!(
                        out,
                        "\x1b[38;2;{};{};{};48;2;{};{};{}m",
                        c.fg.0, c.fg.1, c.fg.2, c.bg.0, c.bg.1, c.bg.2
                    );
                    last = Some((c.fg, c.bg));
                }
                out.push(c.ch);
            }
        }
        out.push_str("\x1b[0m");
    }
}

/// Glyph and fully lit colors (fg, bg) of a tile.
fn tile_look(t: Tile, x: i32, y: i32, frame: u64) -> (char, Rgb, Rgb) {
    let h = hash2(x, y, 1);
    let ground = Rgb(18, 34, 22);
    match t {
        Tile::Sky => {
            let t = (y * 256 / SKY_ROWS).clamp(0, 256);
            (' ', NIGHT, mix(Rgb(8, 8, 30), Rgb(40, 22, 60), t))
        }
        Tile::Star => {
            let twinkle = (hash2(x, y, (frame / 20) as u32) % 4) as u8;
            let v = 150 + twinkle * 30;
            let ch = if twinkle == 3 { '+' } else { '.' };
            let t = (y * 256 / SKY_ROWS).clamp(0, 256);
            (ch, Rgb(v, v, v.saturating_add(20)), mix(Rgb(8, 8, 30), Rgb(40, 22, 60), t))
        }
        Tile::Moon => ('@', Rgb(255, 250, 210), Rgb(230, 225, 180)),
        Tile::Mountain => {
            let ch = if h % 7 == 0 { '/' } else if h % 11 == 0 { '\\' } else { ' ' };
            (ch, Rgb(60, 60, 110), Rgb(32, 30, 66))
        }
        Tile::Snow => {
            let ch = if h % 5 == 0 { '^' } else { ' ' };
            (ch, Rgb(200, 210, 240), Rgb(150, 160, 205))
        }
        Tile::Grass => {
            let ch = [' ', ' ', '.', ' ', ',', ' ', ' ', '\'', ' '][(h % 9) as usize];
            (ch, Rgb(70, 140, 70), ground)
        }
        Tile::TallGrass => {
            let ch = ['"', ';', '"', ':'][(h % 4) as usize];
            (ch, Rgb(90, 170, 80), ground)
        }
        Tile::Path => {
            let ch = ['.', ' ', ':', ' ', '.'][(h % 5) as usize];
            (ch, Rgb(150, 130, 100), Rgb(70, 60, 48))
        }
        Tile::Water => {
            let phase = ((x as u64 + frame / 6 + (y as u64) * 3) % 8) as usize;
            let ch = ['~', ' ', '-', ' ', '~', ' ', ' ', '-'][phase];
            (ch, Rgb(90, 150, 230), Rgb(14, 40, 90))
        }
        Tile::Bridge => ('=', Rgb(200, 70, 50), Rgb(90, 40, 30)),
        Tile::Bamboo => {
            let ch = ['|', '!', '|', 'l', '|'][(h % 5) as usize];
            (ch, Rgb(110, 190, 90), Rgb(10, 30, 16))
        }
        Tile::Sakura => {
            let ch = ['*', '&', '%', '*'][(h % 4) as usize];
            (ch, Rgb(255, 150, 200), Rgb(70, 30, 50))
        }
        Tile::Pine => ('^', Rgb(40, 120, 70), Rgb(10, 34, 20)),
        Tile::Rock => ('o', Rgb(150, 150, 160), ground),
        Tile::Fence => ('#', Rgb(150, 90, 60), Rgb(50, 30, 20)),
        Tile::Roof => {
            let ch = if (x + y) % 2 == 0 { '/' } else { '\\' };
            (ch, Rgb(220, 70, 60), Rgb(110, 26, 30))
        }
        Tile::HouseWall => ('=', Rgb(200, 180, 140), Rgb(120, 95, 70)),
        Tile::Window => ('#', Rgb(255, 210, 120), Rgb(200, 130, 50)),
        Tile::Door => ('+', Rgb(240, 200, 140), Rgb(100, 60, 30)),
        Tile::Lantern => {
            let flicker = (hash2(x, y, (frame / 3) as u32) % 40) as u8;
            ('i', Rgb(255, 220u8.saturating_sub(flicker), 120), Rgb(90, 80, 70))
        }
        Tile::ToriiPillar => ('H', Rgb(255, 90, 60), Rgb(160, 30, 20)),
        Tile::ToriiBeam => ('=', Rgb(255, 110, 70), Rgb(170, 34, 24)),
        Tile::SealedGate => {
            let pulse = ((frame / 4) % 32) as u8;
            ('%', Rgb(180 + pulse * 2, 120, 255), Rgb(50, 20, 80))
        }
        Tile::ShrineFloor => ('.', Rgb(170, 150, 120), Rgb(60, 50, 44)),
        Tile::Shrine => ('A', Rgb(255, 240, 160), Rgb(200, 60, 50)),
    }
}

struct Light {
    x: i32,
    y: i32,
    r2: i32,
    warm: i32,
}

fn collect_lights(g: &Game, cam_x: i32, cam_y: i32, w: i32, h: i32) -> Vec<Light> {
    let mut lights = Vec::new();
    let margin = 10;
    for y in (cam_y - margin).max(0)..(cam_y + h + margin).min(HEIGHT) {
        for x in (cam_x - margin).max(0)..(cam_x + w + margin).min(WIDTH) {
            if let Some((r, warm)) = g.world.get(x, y).light() {
                let boost = g.found as i32 / 2;
                let rr = r + boost;
                lights.push(Light { x, y, r2: rr * rr, warm: warm as i32 });
            }
        }
    }
    for &(x, y) in &g.omamori {
        let pulse = ((g.frame / 5) % 6) as i32;
        let r = 2 + pulse / 3;
        lights.push(Light { x, y, r2: r * r, warm: 40 });
    }
    let flicker = (hash2(0, 0, (g.frame / 4) as u32) % 3) as i32;
    let r = PLAYER_LIGHT - flicker / 2;
    lights.push(Light { x: g.px, y: g.py, r2: r * r, warm: 230 });
    lights
}

/// Light level (0..=256+) and warmth at a world cell.
fn light_at(lights: &[Light], x: i32, y: i32) -> (i32, i32) {
    let mut level = 0;
    let mut warm = 0;
    for l in lights {
        let dx = x - l.x;
        let dy = y - l.y;
        // Terminal cells are about twice as tall as wide.
        let d2 = dx * dx + dy * dy * 3;
        if d2 < l.r2 {
            let k = (l.r2 - d2) * 256 / l.r2;
            level += k;
            warm += k * l.warm / 256;
        }
    }
    (level.min(300), warm.min(256))
}

fn lit(c: Rgb, level: i32, warm: i32) -> Rgb {
    let base = scale(c, AMBIENT + level, 256 + 40);
    let tint = Rgb(255, 170, 80);
    mix(base, tint, (warm * level / 300) / 5)
}

pub fn draw(g: &Game, canvas: &mut Canvas) {
    let view_h = canvas.h - 2;
    let view_w = canvas.w;
    let cam_x = (g.px - view_w / 2).clamp(0, (WIDTH - view_w).max(0));
    // Keep the player in the lower third so Mount Fuji and the sky stay in view.
    let cam_y = (g.py - view_h * 2 / 3).clamp(0, (HEIGHT - view_h).max(0));
    let lights = collect_lights(g, cam_x, cam_y, view_w, view_h);

    for vy in 0..view_h {
        for vx in 0..view_w {
            let (x, y) = (cam_x + vx, cam_y + vy);
            if x >= WIDTH || y >= HEIGHT {
                canvas.put(vx, vy, ' ', BLACK, BLACK);
                continue;
            }
            let t = g.world.get(x, y);
            let (ch, fg, bg) = tile_look(t, x, y, g.frame);
            if y < SKY_ROWS || t == Tile::Moon {
                canvas.put(vx, vy, ch, fg, bg);
            } else {
                let (level, warm) = light_at(&lights, x, y);
                canvas.put(vx, vy, ch, lit(fg, level, warm), lit(bg, level, warm));
            }
        }
    }

    // Petals drift over everything below the sky.
    for p in &g.petals {
        let (sx, sy) = (p.x / 16, p.y / 16);
        if sx >= 0 && sy >= 0 && sx < view_w && sy < view_h {
            canvas.fg_at(sx, sy, p.glyph, Rgb(255, 170, 210));
        }
    }

    // Omamori charms.
    for &(x, y) in &g.omamori {
        let (sx, sy) = (x - cam_x, y - cam_y);
        let pulse = ((g.frame / 3) % 20) as u8;
        canvas.fg_at(sx, sy, '$', Rgb(255, 200 + pulse * 2, 90));
    }

    // Yokai: fully visible in light, only glowing eyes in the dark.
    for yk in &g.yokai {
        let (sx, sy) = (yk.x - cam_x, yk.y - cam_y);
        if sx < 0 || sy < 0 || sx >= view_w || sy >= view_h {
            continue;
        }
        let (level, _) = light_at(&lights, yk.x, yk.y);
        let (ch, color) = match yk.kind {
            Kind::Kitsune => ('f', Rgb(255, 150, 40)),
            Kind::Oni => ('O', Rgb(255, 60, 60)),
            Kind::Kappa => ('k', Rgb(80, 230, 140)),
            Kind::Yurei => ('Y', Rgb(190, 230, 255)),
        };
        if level > 60 {
            if yk.kind != Kind::Yurei || (g.frame / 2) % 3 != 0 {
                canvas.fg_at(sx, sy, ch, color);
            }
        } else if yk.kind != Kind::Yurei && (g.frame / 25 + yk.x as u64) % 7 != 0 {
            canvas.fg_at(sx, sy, '"', Rgb(200, 30, 30));
        }
    }

    // The player and their paper lantern.
    let blink = g.invulnerable > 0 && (g.frame / 3) % 2 == 0;
    if !blink {
        canvas.fg_at(g.px - cam_x, g.py - cam_y, '@', Rgb(255, 245, 220));
    }

    draw_hud(g, canvas);

    match g.phase {
        Phase::Title => draw_title(canvas),
        Phase::Won => draw_end(canvas, g, true),
        Phase::Lost => draw_end(canvas, g, false),
        Phase::Playing => {}
    }
}

fn draw_hud(g: &Game, canvas: &mut Canvas) {
    let y0 = canvas.h - 2;
    canvas.fill_row(y0, HUD_BG);
    canvas.fill_row(y0 + 1, HUD_BG);

    let mut x = 1;
    for i in 0..MAX_HEARTS {
        let color = if i < g.hearts { Rgb(255, 70, 90) } else { Rgb(70, 40, 50) };
        x = canvas.text(x, y0, "<3 ", color, HUD_BG);
    }
    let charms = format!(" $ {}/{} omamori ", g.found, g.total);
    x = canvas.text(x + 1, y0, &charms, Rgb(255, 210, 100), HUD_BG);
    let (kanji, name) = g.world.region_name(g.px, g.py);
    x = canvas.text(x + 2, y0, kanji, Rgb(255, 120, 150), HUD_BG);
    x = canvas.text(x + 1, y0, name, Rgb(220, 200, 230), HUD_BG);
    let help = "WASD/ZQSD/arrows move  X quit";
    let hx = canvas.w - help.len() as i32 - 1;
    if hx > x + 2 {
        canvas.text(hx, y0, help, Rgb(120, 100, 140), HUD_BG);
    }

    if g.message_ttl > 0 {
        let fade = (g.message_ttl.min(40) * 6) as i32;
        let color = scale(Rgb(240, 225, 200), fade + 16, 256);
        canvas.text(2, y0 + 1, &g.message, color, HUD_BG);
    }
}

fn panel(canvas: &mut Canvas, height: i32) -> i32 {
    let top = (canvas.h - 2 - height) / 2;
    let left = (canvas.w - 72).max(0) / 2;
    canvas.shade(left, top, left + 72i32.min(canvas.w), top + height);
    top
}

fn draw_title(canvas: &mut Canvas) {
    let art = [
        r" __   __  ___   _  __    _    ___     _  _  ___   ___  _  _  _____ ",
        r" \ \ / / / _ \ | |/ /   /_\  |_ _|   | \| ||_ _| / __|| || ||_   _|",
        r"  \ V / | (_) || ' <   / _ \  | |    | .` | | | | (_ || __ |  | |  ",
        r"   |_|   \___/ |_|\_\ /_/ \_\|___|   |_|\_||___| \___||_||_|  |_|  ",
    ];
    let top = panel(canvas, 16);
    let bg = Rgb(8, 6, 14);
    for (i, line) in art.iter().enumerate() {
        let t = (i as i32) * 60;
        canvas.centered(top + 1 + i as i32, line, mix(Rgb(255, 120, 160), Rgb(255, 220, 140), t), bg);
    }
    canvas.centered(top + 6, "妖 怪 の 夜", Rgb(255, 90, 110), bg);
    canvas.centered(top + 8, "A night walk through a haunted Japanese village", Rgb(220, 210, 230), bg);
    canvas.centered(top + 10, "Find every omamori  -  Avoid the yokai  -  Reach the Moon Shrine", Rgb(190, 170, 210), bg);
    canvas.centered(top + 11, "In the dark you only see their eyes \"", Rgb(200, 60, 60), bg);
    canvas.centered(top + 13, "Press any key", Rgb(255, 230, 160), bg);
    canvas.centered(top + 14, "written in Rattle - memory safety proved by the compiler", Rgb(110, 100, 130), bg);
}

fn draw_end(canvas: &mut Canvas, g: &Game, won: bool) {
    let top = panel(canvas, 11);
    let bg = Rgb(8, 6, 14);
    if won {
        canvas.centered(top + 1, "神 社", Rgb(255, 120, 140), bg);
        canvas.centered(top + 3, "You reach the Moon Shrine as dawn breaks over Fuji.", Rgb(255, 230, 180), bg);
        canvas.centered(top + 4, "The yokai bow, and fade into the morning mist.", Rgb(220, 210, 230), bg);
    } else {
        canvas.centered(top + 1, "終", Rgb(255, 70, 70), bg);
        canvas.centered(top + 3, "The yokai have claimed you for their night parade.", Rgb(255, 160, 160), bg);
        canvas.centered(top + 4, "Your lantern rolls into the grass and goes out.", Rgb(200, 180, 200), bg);
    }
    let stats = format!("omamori {}/{}   steps {}   hearts {}", g.found, g.total, g.steps, g.hearts);
    canvas.centered(top + 6, &stats, Rgb(255, 210, 100), bg);
    canvas.centered(top + 8, "R  new night        X  quit", Rgb(200, 190, 220), bg);
}
