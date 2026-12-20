// Renders Mio's 3D body from the page's own code into a contact sheet (PPM on stdout): rows
// of walk frames at several headings, then a katana cut. Each cell is a block of its color,
// as the page would color the glyph. Usage: node tools/mio-sheet.js > sheet.ppm
const fs = require("fs");
const html = fs.readFileSync(__dirname + "/../web/index.html", "utf8");
const cut = (a, b) => html.slice(html.indexOf(a), html.indexOf(b));
const src = [
  cut("function hash(x, y) {", "// ---------------------------------------------------------------- glyph atlases"),
  cut("const PAL = {", "const RIGID"),
  cut("// ---------------------------------------------------------------- Mio, in 3D", "function drawMio("),
  "return { mio, buildMio, PAL, startSlash: () => { mio.attack = 0; mio.trail = []; } };",
].join("\n");
const window = {};
const lib = new Function("window", "slashSound", src)(window, () => {});
const { mio, buildMio, PAL } = lib;

const CELL_W = 3, CELL_H = 5, k = +(process.env.K || 2.6), BLOCK = 1; // cells as the game makes them, drawn 2x
const frames = [];
function snap(label) {
  const R = buildMio(1 / 60, 3.7, 0, 0, k, CELL_W, CELL_H);
  frames.push({ R: { W: R.W, H: R.H, key: R.b.key.slice(), shade: R.b.shade.slice(), warm: R.b.warm.slice() }, label });
}
function reset(yaw) { mio.yaw = yaw; mio.yawSet = true; mio.dist = 0; mio.walk = 0; mio.speed = 0; mio.attack = -1; for (const r of [mio.hair, mio.scarfA, mio.scarfB, mio.lamp]) r.init = false; }
const headings = [["right", 0], ["down", Math.PI / 2], ["up", -Math.PI / 2], ["left-up", Math.PI * 1.25]];
const rows = [];
for (const [name, yaw] of headings) {
  reset(yaw);
  const speed = 245; // units a second, as she walks in the game
  for (let i = 0; i < 60; i++) buildMio(1 / 60, i / 60, Math.cos(yaw) * speed / 60, Math.sin(yaw) * speed / 60, k, CELL_W, CELL_H);
  const row = [];
  for (let f = 0; f < 6; f++) {
    for (let i = 0; i < 5; i++) buildMio(1 / 60, 1 + f * 0.1 + i / 60, Math.cos(yaw) * speed / 60, Math.sin(yaw) * speed / 60, k, CELL_W, CELL_H);
    const R = buildMio(1 / 60, 1 + f * 0.1, Math.cos(yaw) * speed / 60, Math.sin(yaw) * speed / 60, k, CELL_W, CELL_H);
    row.push({ W: R.W, H: R.H, key: R.b.key.slice(), shade: R.b.shade.slice(), warm: R.b.warm.slice() });
  }
  rows.push(row);
}
{
  reset(Math.PI / 6);
  for (let i = 0; i < 30; i++) buildMio(1 / 60, i / 60, 0, 0, k, CELL_W, CELL_H);
  mio.attack = 0; mio.trail = [];
  const row = [];
  let t = 0;
  for (const at of [0.0, 0.08, 0.16, 0.22, 0.3, 0.45]) {
    while (mio.attack >= 0 && mio.attack < at) { buildMio(1 / 120, 2 + t, 0, 0, k, CELL_W, CELL_H); t += 1 / 120; }
    const R = buildMio(0.0001, 2 + t, 0, 0, k, CELL_W, CELL_H);
    row.push({ W: R.W, H: R.H, key: R.b.key.slice(), shade: R.b.shade.slice(), warm: R.b.warm.slice() });
  }
  rows.push(row);
}
{
  // Stopping: a run toward the viewer, then frames 0, 50, 100, 170, 300 and 500 ms after it ends.
  const yaw = Math.PI / 3, speed = 245;
  reset(yaw);
  for (let i = 0; i < 67; i++) buildMio(1 / 60, i / 60, Math.cos(yaw) * speed / 60, Math.sin(yaw) * speed / 60, k, CELL_W, CELL_H);
  const row = [];
  let t = 0;
  for (const at of [0, 0.05, 0.1, 0.17, 0.3, 0.5]) {
    while (t < at) { buildMio(1 / 60, 3 + t, 0, 0, k, CELL_W, CELL_H); t += 1 / 60; }
    const R = buildMio(0.0001, 3 + t, 0, 0, k, CELL_W, CELL_H);
    row.push({ W: R.W, H: R.H, key: R.b.key.slice(), shade: R.b.shade.slice(), warm: R.b.warm.slice() });
  }
  rows.push(row);
}
{
  // Standing, at six headings, after a few seconds at rest (the scarf settled).
  const row = [];
  for (let hI = 0; hI < 6; hI++) {
    reset(hI * Math.PI / 3 + 0.3);
    for (let i = 0; i < 240; i++) buildMio(1 / 60, i / 60, 0, 0, k, CELL_W, CELL_H);
    const R = buildMio(1 / 60, 4, 0, 0, k, CELL_W, CELL_H);
    row.push({ W: R.W, H: R.H, key: R.b.key.slice(), shade: R.b.shade.slice(), warm: R.b.warm.slice() });
  }
  rows.push(row);
}
const C0 = Math.floor(rows[0][0].W * 0.22), C1 = Math.ceil(rows[0][0].W * 0.78); // the middle of each frame
const fw = (C1 - C0) * CELL_W * BLOCK, fh = rows[0][0].H * CELL_H * BLOCK;
const cols = 6, WW = fw * cols, HH = fh * rows.length;
const img = Buffer.alloc(WW * HH * 3);
for (let i = 0; i < WW * HH; i++) { img[i * 3] = 14; img[i * 3 + 1] = 16; img[i * 3 + 2] = 22; }
rows.forEach((row, ry) => row.forEach((R, cx) => {
  for (let r = 0; r < R.H; r++) for (let c = C0; c < C1; c++) {
    const i = r * R.W + c, key = R.key[i];
    if (!key) continue;
    const pal = PAL[key] || PAL.C, s = R.shade[i], lo = pal[0], hi = pal[1], w = key === "Y" ? 0 : R.warm[i] * 0.22;
    const col = [0, 1, 2].map((j) => Math.min(255, lo[j] + (hi[j] - lo[j]) * s + w * [70, 40, 5][j]) | 0);
    for (let y = 0; y < CELL_H * BLOCK - 1; y++) for (let x = 0; x < CELL_W * BLOCK - 1; x++) {
      const X = cx * fw + (c - C0) * CELL_W * BLOCK + x, Y = ry * fh + r * CELL_H * BLOCK + y;
      const o = (Y * WW + X) * 3; img[o] = col[0]; img[o + 1] = col[1]; img[o + 2] = col[2];
    }
  }
}));
process.stdout.write(Buffer.concat([Buffer.from(`P6 ${WW} ${HH} 255\n`), img]));
