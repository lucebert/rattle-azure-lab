//! Yokai Night: a real-time ASCII night walk through a haunted Japanese village.
//!
//! Written in Rattle's Rust dialect: the compiler proves the whole program free
//! of undefined behavior (no out-of-bounds access, no use-after-free, no data
//! race) without a single handwritten proof. The same source also builds with
//! `cargo`, which is handy for quick play-testing.
//!
//! The terminal must be in raw mode; `play.sh` takes care of that, since
//! Rattle's standard library can read the terminal settings but not change them.

mod game;
mod render;
mod rng;
mod world;

use game::{Game, Input};
use render::Canvas;
use std::io::{Read, Write};
use std::sync::mpsc;
use std::thread;
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

const FRAME: Duration = Duration::from_millis(50);
const MAX_VIEW_W: i32 = 140;
const MAX_VIEW_H: i32 = 46;

fn env_number(name: &str, default: i32) -> i32 {
    match std::env::var(name) {
        Ok(v) => v.trim().parse::<i32>().unwrap_or(default),
        Err(_) => default,
    }
}

/// Turns raw bytes from the terminal into game inputs.
fn parse_keys(buf: &mut Vec<u8>, out: &mut Vec<Input>) {
    let mut i = 0;
    while i < buf.len() {
        let b = buf[i];
        if b == 0x1b {
            // Arrow keys: ESC [ A/B/C/D. Wait for the rest if it is incomplete.
            if i + 2 >= buf.len() && (i + 1 >= buf.len() || buf[i + 1] == b'[') {
                break;
            }
            if buf[i + 1] == b'[' {
                match buf[i + 2] {
                    b'A' => out.push(Input::Move(0, -1)),
                    b'B' => out.push(Input::Move(0, 1)),
                    b'C' => out.push(Input::Move(1, 0)),
                    b'D' => out.push(Input::Move(-1, 0)),
                    _ => {}
                }
                i += 3;
                continue;
            }
            i += 1;
            continue;
        }
        match b {
            // WASD (QWERTY), ZQSD (AZERTY), HJKL (vi).
            b'w' | b'W' | b'z' | b'Z' | b'k' | b'K' => out.push(Input::Move(0, -1)),
            b's' | b'S' | b'j' | b'J' => out.push(Input::Move(0, 1)),
            b'a' | b'A' | b'q' | b'Q' | b'h' | b'H' => out.push(Input::Move(-1, 0)),
            b'd' | b'D' | b'l' | b'L' => out.push(Input::Move(1, 0)),
            b'x' | b'X' | 3 => out.push(Input::Quit),
            b'r' | b'R' => out.push(Input::Restart),
            _ => out.push(Input::Confirm),
        }
        i += 1;
    }
    buf.drain(..i);
}

fn restore_terminal(out: &mut std::io::Stdout) {
    // Show cursor, reset colors, leave the alternate screen.
    let _ = out.write_all(b"\x1b[0m\x1b[?25h\x1b[?1049l");
    let _ = out.flush();
}

fn main() {
    let cols = env_number("COLUMNS", 100).clamp(40, MAX_VIEW_W);
    let rows = env_number("LINES", 32).clamp(16, MAX_VIEW_H);

    let seed = match SystemTime::now().duration_since(UNIX_EPOCH) {
        Ok(d) => d.as_nanos() as u64,
        Err(_) => 7,
    };
    let mut game = Game::new(seed);
    let mut canvas = Canvas::new(cols, rows);
    let mut frame_text = String::new();

    // A reader thread forwards keystrokes so the game loop never blocks.
    let (tx, rx) = mpsc::channel::<Vec<u8>>();
    thread::spawn(move || {
        let mut stdin = std::io::stdin();
        let mut buf = [0u8; 32];
        loop {
            match stdin.read(&mut buf) {
                Ok(0) | Err(_) => break,
                Ok(n) => {
                    if tx.send(buf[..n].to_vec()).is_err() {
                        break;
                    }
                }
            }
        }
    });

    let mut out = std::io::stdout();
    let _ = out.write_all(b"\x1b[?1049h\x1b[?25l\x1b[2J");
    let _ = out.flush();

    let mut pending: Vec<u8> = Vec::new();
    let mut inputs: Vec<Input> = Vec::new();
    'game: loop {
        let started = Instant::now();

        while let Ok(bytes) = rx.try_recv() {
            pending.extend_from_slice(&bytes);
        }
        parse_keys(&mut pending, &mut inputs);
        for input in inputs.drain(..) {
            if !game.handle(input) {
                break 'game;
            }
        }

        game.tick(cols, rows - 2);
        render::draw(&game, &mut canvas);
        canvas.flush(&mut frame_text);
        if out.write_all(frame_text.as_bytes()).is_err() || out.flush().is_err() {
            break;
        }

        let spent = started.elapsed();
        if spent < FRAME {
            thread::sleep(FRAME - spent);
        }
    }

    restore_terminal(&mut out);
    println!("Thanks for walking through the night. Found {}/{} omamori.", game.found, game.total);
    std::process::exit(0);
}
