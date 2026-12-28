  // ---------- shared meshes (created once) ----------
  const ME = {};
  const WHITE = [1, 1, 1];
  function glyphInto(b, g) {
    b.jit = 0; const W = WHITE, disc = (cx, cy, r, n) => { for (let i = 0; i < n; i++) { const a0 = (i / n) * TAU, a1 = ((i + 1) / n) * TAU; b.tri(cx, cy, 0, cx + Math.cos(a0) * r, cy + Math.sin(a0) * r, 0, cx + Math.cos(a1) * r, cy + Math.sin(a1) * r, 0, W, 0); } };
    const band = (pts, w) => { for (let i = 0; i + 1 < pts.length; i++) { const [x0, y0] = pts[i], [x1, y1] = pts[i + 1], dx = x1 - x0, dy = y1 - y0, l = Math.hypot(dx, dy) || 1, nx = (-dy / l) * w, ny = (dx / l) * w; b.quad([x0 - nx, y0 - ny, 0], [x1 - nx, y1 - ny, 0], [x1 + nx, y1 + ny, 0], [x0 + nx, y0 + ny, 0], W, 0); } };
    if (g === 0) { disc(0, 0, 0.2, 12); for (let i = 0; i < 8; i++) { const a = (i / 8) * TAU; b.tri(Math.cos(a - 0.17) * 0.28, Math.sin(a - 0.17) * 0.28, 0, Math.cos(a + 0.17) * 0.28, Math.sin(a + 0.17) * 0.28, 0, Math.cos(a) * 0.5, Math.sin(a) * 0.5, 0, W, 0); } }
    else if (g === 1) { for (const y0 of [-0.27, 0, 0.27]) { const pts = []; for (let i = 0; i <= 12; i++) { const x = -0.46 + (i / 12) * 0.92; pts.push([x, y0 + Math.sin(x * 8) * 0.07]); } band(pts, 0.045); } }
    else if (g === 2) { const n = 14; for (let i = 0; i < n; i++) { const p = (k) => { const a = 0.75 + (k / n) * (TAU - 1.5), c = 1.25 + (k / n) * (TAU - 2.5); return [[Math.cos(a) * 0.46, Math.sin(a) * 0.46, 0], [0.2 + Math.cos(c) * 0.37, Math.sin(c) * 0.37, 0]]; }; const [o0, i0] = p(i), [o1, i1] = p(i + 1); b.quad(o0, o1, i1, i0, W, 0); } }
    else { const up = [], dn = []; for (let i = 0; i <= 12; i++) { const x = -0.48 + (i / 12) * 0.96, y = 0.24 * (1 - (x / 0.48) ** 2); up.push([x, y]); dn.push([x, -y]); } band(up, 0.04); band(dn, 0.04); disc(0, 0, 0.11, 10); }
    b.jit = 0.07;
  }
  function buildMeshes() {
    // the astronaut, the creatures and the objects are modelled in Blender: see loadRigs()
    // projectiles, pickups and props
    ME.bolt = mesh((b) => { b.at(0, 0, 0, 0, 1, 1, 1, Math.PI / 2); b.prism(0.07, 0, 0.5, 4, WHITE, 0); b.at(0, 0, 0, 0, 1, 1, 1, -Math.PI / 2); b.prism(0.07, 0, 0.25, 4, WHITE, 0); });
    ME.ball = mesh((b) => b.sphere(0.25, 0.25, 0.25, 6, 4, WHITE, 0, 0.3, 41));
    ME.gren = mesh((b) => { b.sphere(0.16, 0.16, 0.16, 6, 4, hex("#4a5262")); b.at(0, -0.03, 0); b.prism(0.165, 0.165, 0.06, 6, hex("#ffb040"), 1.5); });
    ME.cry = mesh((b) => { b.crystal(0.16, 0.6, WHITE, 0.7, 5); b.at(0.14, 0, 0.05, 0, 1, 1, 1, 0, -0.4); b.crystal(0.1, 0.36, WHITE, 0.7, 4); b.at(-0.12, 0, -0.04, 0, 1, 1, 1, 0.3, 0.45); b.crystal(0.09, 0.3, WHITE, 0.7, 4); });
    ME.rare = mesh((b) => { b.crystal(0.3, 1.2, WHITE, 0.9, 6); for (let i = 0; i < 4; i++) { const a = (i / 4) * TAU; b.at(Math.cos(a) * 0.25, 0, Math.sin(a) * 0.25, 0, 1, 1, 1, Math.sin(a) * 0.5, -Math.cos(a) * 0.5); b.crystal(0.14, 0.6, WHITE, 0.9, 4); } });
    ME.orb = mesh((b) => b.sphere(0.2, 0.2, 0.2, 6, 4, WHITE, 1.2));
    ME.vein = [0, 1].map((k) => MIN.map((m) => mesh((b) => b.model(RG["vein" + k], hex("#8f8278"), hex(m.col)))));
    for (const n of ["b_floor", "b_wall", "b_lamp", "b_solar", "b_gen", "b_store", "b_refin", "b_bench", "b_extr", "b_green", "b_turret", "b_turretH", "b_radar", "b_radarD", "b_tele", "b_flag", "b_door", "b_doorP", "b_bed", "b_table", "b_crates", "b_plant", "b_batt", "b_battL", "b_pen", "b_shop", "b_frost", "b_frostH", "b_laser", "b_laserH", "b_trap", "b_garage", "b_rover", "b_wheel", "b_stilt", "b_tide", "b_brod", "b_filter", "b_still", "b_wanchor", "b_wind", "b_windR", "b_roof", "b_stairs", "b_lvl", "b_eraS", "b_eraT", "b_rug", "b_flamp", "b_paint", "b_troph", "b_ant", "b_bruno", "b_cmd", "b_maps", "b_lab", "b_cook", "b_tent", "b_smirror", "b_damper", "b_clamp"]) { ME[n] = mesh((b) => b.model(RG[n])); TOPH[n] = 0; const v = RG[n] && RG[n].v; if (v) for (let k = 1; k < v.length; k += SK) TOPH[n] = Math.max(TOPH[n], v[k]); }
    ME.b_canopy = mesh((b) => b.model(RG.shelter, hex("#7a7e8a"), hex("#b86a3a")));
    ME.crate = mesh((b) => b.model(RG.crate));
    ME.anchorOff = mesh((b) => b.model(RG.anchor, hex("#4a5062"))); ME.anchorOn = mesh((b) => b.model(RG.anchor, hex("#9af4ff")));
    ME.pod = mesh((b) => b.model(RG.pod)); ME.bulb = mesh((b) => b.model(RG.bulb, hex("#b8d050"), hex("#5a4a2a")));
    ME.rod = mesh((b) => b.model(RG.rod, hex("#9aa0ac"), hex("#c87a40"))); ME.rodC = mesh((b) => b.model(RG.rodC));
    ME.shellB = mesh((b) => b.model(RG.shellB)); ME.shellL = mesh((b) => b.model(RG.shellL));
    for (let k = 0; k < 4; k++) ME['piece' + k] = mesh((b) => b.model(RG['piece' + k]));
    ME.beacon = mesh((b) => b.model(RG.beacon));
    ME.lampTop = mesh((b) => { b.at(0, 2.75, 0); b.crystal(0.2, 0.6, WHITE, 1, 6); b.at(0, 2.75, 0, 0, 1, -1, 1); b.crystal(0.2, 0.3, WHITE, 1, 6); });
    // Arenia: the soft dunes that drift with the wind (a flattened half sphere, tinted like the sand) and the dish of the mirrors
    ME.drift = mesh((b) => b.sphere(1, 1, 1, 16, 6, WHITE, 0, 0.08, 3, 0, null, true));
    ME.mirrorP = mesh((b) => b.model(RG.mirrorP));
    // Ialina: the stand and the crystal of the prisms, the heart of the forest, the gate of crystal (a row of crystals, the eye apart)
    ME.prismB = mesh((b) => b.model(RG.prism)); ME.prismC = mesh((b) => b.model(RG.prismC)); ME.coC = mesh((b) => b.model(RG.coC));
    ME.gateW = mesh((b) => { for (let i = -4; i <= 4; i++) { const h = 4.6 + hash2(i, 3, 11) * 2.6; b.at(i * 0.95, -0.3, (hash2(i, 5, 11) - 0.5) * 0.6, i, 1, 1, 1, (hash2(i, 7, 11) - 0.5) * 0.3, (hash2(i, 8, 11) - 0.5) * 0.4); b.crystal(0.7, h, hex(i % 2 ? "#b89aff" : "#9ae8ff"), 0.3, 6); } });
    ME.beam = mesh((b) => b.prism(0.5, 0.25, 40, 8, WHITE, 0, 0, 0, WHITE, false));
    ME.pylon = mesh((b) => b.model(RG.pylon));
    ME.pyGlow = mesh((b) => { for (let i = 0; i < 4; i++) { const a = Math.PI / 4 + (i / 4) * TAU; b.at(Math.cos(a) * 0.42, 1.2, Math.sin(a) * 0.42, -a); b.box(0.06, 2.8, 0.12, WHITE, 1.2); } b.at(0, 4.8, 0); b.sphere(0.46, 0.46, 0.46, 6, 4, WHITE, 1.5); });
    ME.wall = mesh((b) => { b.box(1, 1, 1, WHITE, 0); });
    ME.fence = mesh((b) => { for (let i = 0; i <= 12; i++) { const x = -0.5 + i / 12, h = 0.75 + hash2(i, 1, 4) * 0.25; b.at(x, 0, 0); b.box(0.012, h, 0.02, WHITE, 0); } for (let j = 1; j < 6; j++) { b.at(0, j / 6.5, 0); b.box(1, 0.008, 0.02, WHITE, 0); } });
    ME.iceWall = mesh((b) => { for (let i = -4; i <= 4; i++) { const h = 4.5 + hash2(i, 3, 9) * 3; b.at(i * 0.95, -0.3, (hash2(i, 5, 9) - 0.5) * 0.8, i, 1, 1, 1, (hash2(i, 7, 9) - 0.5) * 0.4, (hash2(i, 8, 9) - 0.5) * 0.5); b.crystal(0.75, h, hex(i % 2 ? "#9adcff" : "#c8f0ff"), 0.25, 6); } });
    ME.bpil = mesh((b) => { b.at(0, -0.6, 0); b.crystal(1.3, 8.5, hex("#c8409a"), 0.25, 6); for (let i = 0; i < 6; i++) { const a = (i / 6) * TAU + 0.4, h = 2.6 + hash2(i, 2, 7) * 3; b.at(Math.cos(a) * 1.15, -0.4, Math.sin(a) * 1.15, a, 1, 1, 1, Math.sin(a) * 0.5, -Math.cos(a) * 0.5); b.crystal(0.55, h, hex(i % 2 ? "#8a44c8" : "#e070b8"), 0.35, 5); } });
    ME.disc = mesh((b) => { const n = 14; for (let i = 0; i < n; i++) { const a0 = (i / n) * TAU, a1 = ((i + 1) / n) * TAU; b.tri(0, 0, 0, Math.cos(a0), 0, Math.sin(a0), Math.cos(a1), 0, Math.sin(a1), WHITE, 0); } });
    ME.ring = mesh((b) => { const n = 28; for (let i = 0; i < n; i++) { const a0 = (i / n) * TAU, a1 = ((i + 1) / n) * TAU; b.quad([Math.cos(a0) * 0.86, 0, Math.sin(a0) * 0.86], [Math.cos(a1) * 0.86, 0, Math.sin(a1) * 0.86], [Math.cos(a1), 0, Math.sin(a1)], [Math.cos(a0), 0, Math.sin(a0)], WHITE, 0); } });
    ME.drone = mesh((b) => b.model(RG.drone));
    ME.ship = mesh((b) => b.model(RG.ship)); // the ship that takes off (35b-decollo.js)
    ME.pedestal = mesh((b) => b.model(RG.pedestal));
    ME.pedGlyph = mesh((b) => { b.at(0, 0.26, 0); b.prism(0.85, 0.85, 0.03, 8, WHITE, 1.2, 0, 0.2, WHITE, true); });
    ME.brazier = mesh((b) => b.model(RG.brazier));
    ME.flame = mesh((b) => { b.at(0, 3.0, 0); b.sphere(0.32, 0.4, 0.32, 6, 4, WHITE, 1.6); });
    ME.door = mesh((b) => b.model(RG.door));
    ME.tablet = mesh((b) => b.model(RG.tablet));
    ME.portal = mesh((b) => b.model(RG.portal));
    for (let k = 0; k < 3; k++) ME["portalR" + k] = mesh((b) => b.model(RG["portalR" + k]));
    // the four symbols of the sanctuary (the Sun, the Wave, the Moon, the Eye): flat, about 1 across, facing +z
    ME.glyph = [0, 1, 2, 3].map((g) => mesh((b) => glyphInto(b, g)));
    ME.flash = mesh((b) => { b.at(0, 0, 0, 0, 1, 1, 1, Math.PI / 2); b.prism(0.16, 0, 0.6, 5, WHITE, 0, 0, 0, WHITE, false); b.at(0, 0, 0, 0, 1, 1, 1, -Math.PI / 2); b.prism(0.16, 0, 0.1, 5, WHITE, 0, 0, 0, WHITE, false); });
    // Astrea: the lenses of the lighthouse (the lens of the light wells of Ialina) and the Heart of the Lighthouse
    ME.faroLens = mesh((b) => b.model(RG.lens)); ME.faroCore = mesh((b) => b.sphere(1, 1, 1, 14, 9, WHITE, 1.4));
    ME.cone = mesh((b) => { b.at(0, 0, 0, 0, 1, 1, 1, Math.PI / 2); b.prism(0.0, 1, 1, 10, WHITE, 0, 0, 0, WHITE, false); });
  }

