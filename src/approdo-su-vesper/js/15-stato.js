  // =====================================================================
  // 8. Game state
  // =====================================================================
  let state = "menu", menu = null, clock = 0, zoneT = 0, score = 0, cur = 0, lives = 3;
  let touchMode = !!(window.matchMedia && matchMedia("(pointer: coarse)").matches);
  const P = { x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, yaw: 0, hp: 100, sh: 0, shT: 0, heat: 0, over: false, fireT: 0, gren: 3, charge: 0, charging: false,
    dodgeT: 0, dodgeCd: 0, dx: 0, dz: 0, inv: 0, hurtT: 0, dead: false, deadT: 0, walk: 0, spd: 0, recoil: 0, grounded: true, lastFire: -9, aimP: 0, airT: 0, airW: 0, landT: 9, dodgeA: 9 };
  const AIM = { x: 0, y: 0, z: 0, yaw: 0, on: false, sx: 0, sy: 0, enemy: null };
  const IN = { mx: 0, mz: 0, fire: false, dodge: false, act: false, gren: false, aimX: 0, aimY: 0, aimOn: false };
  let zoneHurt = false, secrets = 0, secretsTot = 0, stepI = 0, lastBeacon = -1, kills = 0, zoneKills = 0, zoneCr = 0, shake = 0, flashT = 0, hint = "";
  let shells = [];
  let beacons = [], pylons = [], barrier = null, drone = null, ice = [], pads = [], door = null, crate = null, piece = null, tablet = null;
  const groups = {};
  let collected = new Set(), cleared = new Set();
  let ending = 0, deathMsg = 0, seen = {};

  // ---------- pools ----------
  const EN = []; for (let i = 0; i < 48; i++) EN.push({ on: false });
  const BO = []; for (let i = 0; i < 64; i++) BO.push({ on: false, x: 0, y: 0, z: 0, dx: 0, dy: 0, dz: 0, life: 0, dmg: 0 });
  const ES = []; for (let i = 0; i < 96; i++) ES.push({ on: false, x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, life: 0, big: false });
  const GR = []; for (let i = 0; i < 8; i++) GR.push({ on: false, x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, t: 0 });
  const PU = []; for (let i = 0; i < 14; i++) PU.push({ on: false, x: 0, z: 0, r: 0, t: 0 });
  const SW = []; for (let i = 0; i < 6; i++) SW.push({ on: false, x: 0, z: 0, r: 0, max: 0, t: 0, hit: false, dmg: 0 });
  const PK = []; for (let i = 0; i < 140; i++) PK.push({ on: false });
  const POP = []; for (let i = 0; i < 16; i++) POP.push({ on: false, x: 0, y: 0, z: 0, t: 0, s: "" });
  const LI = []; for (let i = 0; i < 40; i++) LI.push({ x: 0, y: 0, z: 0, r: 0, c0: 0, c1: 0, c2: 0, d: 0 });
  let nLI = 0;
  // particles: structure of arrays
  const PMAX = 900, pX = new Float32Array(PMAX), pY = new Float32Array(PMAX), pZ = new Float32Array(PMAX), pVX = new Float32Array(PMAX), pVY = new Float32Array(PMAX), pVZ = new Float32Array(PMAX);
  const pL = new Float32Array(PMAX), pML = new Float32Array(PMAX), pS = new Float32Array(PMAX), pR = new Float32Array(PMAX), pG = new Float32Array(PMAX), pB = new Float32Array(PMAX), pA = new Float32Array(PMAX), pGr = new Float32Array(PMAX), pAdd = new Uint8Array(PMAX);
  let pNext = 0;
  const pData = new Float32Array(PMAX * 8);
  function emit(x, y, z, vx, vy, vz, life, size, r, g, b, a = 1, add = 1, grav = 0) {
    const i = pNext; pNext = (pNext + 1) % PMAX;
    pX[i] = x; pY[i] = y; pZ[i] = z; pVX[i] = vx; pVY[i] = vy; pVZ[i] = vz; pL[i] = life; pML[i] = life; pS[i] = size; pR[i] = r; pG[i] = g; pB[i] = b; pA[i] = a; pAdd[i] = add; pGr[i] = grav;
  }
  function burst(x, y, z, n, spd, life, size, c, add = 1, grav = 6) { for (let i = 0; i < n; i++) emit(x, y, z, fr(-1, 1) * spd, fr(-0.2, 1.2) * spd, fr(-1, 1) * spd, life * fr(0.6, 1.2), size * fr(0.7, 1.3), c[0], c[1], c[2], 1, add, grav); }
  function light(x, y, z, r, c0, c1, c2) { if (nLI >= LI.length) return; const l = LI[nLI++]; l.x = x; l.y = y; l.z = z; l.r = r; l.c0 = c0; l.c1 = c1; l.c2 = c2; }
  function popup(x, y, z, s) { for (const p of POP) if (!p.on) { p.on = true; p.x = x; p.y = y; p.z = z; p.t = 0; p.s = s; return; } }
  const popStr = new Map(); const plus = (n) => { let s = popStr.get(n); if (!s) { s = "+" + n; popStr.set(n, s); } return s; };
  function addScore(n, x, y, z) { n = Math.round(n * diff.mul); score += n; if (x !== undefined) popup(x, y, z, plus(n)); }

