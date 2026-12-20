  // =====================================================================
  // 3. WebGL: context, shaders
  // =====================================================================
  const canvas = document.getElementById("game"), hudC = document.getElementById("hud"), hc = hudC.getContext("2d");
  const stage = document.getElementById("stage");
  let gl = null, glWhy = "";
  try {
    gl = canvas.getContext("webgl2", { antialias: false, alpha: false, powerPreference: "high-performance" })
      || canvas.getContext("webgl", { antialias: true, alpha: false }) || canvas.getContext("experimental-webgl");
  } catch { gl = null; }
  if (!gl) glWhy = "Questo browser non riesce ad aprire WebGL, il disegno 3D che serve al gioco.";

  const VS_MAIN = `
attribute vec3 aPos; attribute vec3 aNor; attribute vec3 aCol; attribute float aEmi;
uniform mat4 uVP; uniform mat4 uM; uniform vec4 uTint; uniform float uEmit; uniform vec3 uWind;
varying vec3 vW; varying vec3 vN; varying vec3 vC; varying float vE;
void main() {
  vec4 w = uM * vec4(aPos, 1.0);
  float sw = length(aNor) - 1.0; // 0 for everything but plants: how far above its root the vertex is
  if (sw > 0.001) {
    float g = sin(uWind.z * 1.6 + w.x * 0.35 + w.z * 0.27) * 0.6 + sin(uWind.z * 2.9 + w.x * 0.8 - w.z * 0.5) * 0.3 + 0.35;
    w.xz += uWind.xy * sw * g * 0.25; w.y -= sw * length(uWind.xy) * 0.03;
  }
  vW = w.xyz; vN = mat3(uM) * aNor; vC = aCol * uTint.rgb; vE = aEmi + uEmit;
  gl_Position = uVP * w;
}`;
  const FS_MAIN = `
#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
varying vec3 vW; varying vec3 vN; varying vec3 vC; varying float vE;
uniform vec4 uTint; uniform float uMode; uniform float uSpec;
uniform vec3 uSunDir; uniform vec3 uSunCol; uniform vec3 uSkyAmb; uniform vec3 uGndAmb;
uniform vec3 uFogCol; uniform vec3 uFogSun; uniform float uFogDen; uniform vec3 uCam;
uniform vec4 uTorch; uniform vec3 uTorchDir;
uniform vec4 uPL[4]; uniform vec3 uPLC[4];
uniform vec3 uSkyTop;
uniform float uCut; uniform vec3 uHead;
uniform sampler2D uShadow; uniform mat4 uLVP; uniform vec4 uShP; uniform float uExp; uniform vec2 uRip;
uniform float uRim;
uniform vec4 uFx; // x: time, y: glow breathing (static scenery), z: gloss of the ground (ice), w: lava cracks
uniform vec4 uWater; // x: level of the sea, y: 1 on Nerea, z: glow of the sea, w: unused
// sun shadow: the depth map seen from the sun, read with four taps blended by hand (soft edges)
float sunShadow(vec3 w, vec3 n) {
  if (uShP.x < 0.5) return 1.0;
  vec4 q = uLVP * vec4(w + n * uShP.w, 1.0); vec3 c = q.xyz / q.w * 0.5 + 0.5;
  vec2 e = abs(c.xy - 0.5); float edge = smoothstep(0.5, 0.42, max(e.x, e.y));
  if (edge <= 0.0 || c.z >= 1.0) return 1.0;
  float ts = uShP.y; vec2 t = c.xy / ts - 0.5, f = fract(t), b = (floor(t) + 0.5) * ts;
  float z = c.z - uShP.z;
  float s00 = step(z, texture2D(uShadow, b).r), s10 = step(z, texture2D(uShadow, b + vec2(ts, 0.0)).r);
  float s01 = step(z, texture2D(uShadow, b + vec2(0.0, ts)).r), s11 = step(z, texture2D(uShadow, b + vec2(ts)).r);
  float s = mix(mix(s00, s10, f.x), mix(s01, s11, f.x), f.y);
  return mix(1.0, s, edge);
}
// small noise for the ground detail
float hs(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hs(i), hs(i + vec2(1.0, 0.0)), f.x), mix(hs(i + vec2(0.0, 1.0)), hs(i + vec2(1.0)), f.x), f.y); }
void main() {
  // the scenery between the camera and the astronaut turns into a see-through screen, so it never hides him
  if (uCut > 0.5) {
    vec3 sg = uHead - uCam; float L = length(sg); vec3 sd = sg / max(L, 0.001);
    float t = dot(vW - uCam, sd);
    if (t > 0.05 && t < L - 0.5) {
      float R = 0.85 + 0.5 * (t / L), d = length(vW - uCam - sd * t);
      float a = 0.8 * (1.0 - smoothstep(R * 0.5, R, d)) * smoothstep(0.05, 0.35, t) * smoothstep(L - 0.5, L - 1.3, t);
      vec2 q = mod(floor(gl_FragCoord.xy), 2.0);
      if (a > mod(q.x * 2.0 + q.y * 3.0, 4.0) * 0.25 + 0.125) discard;
    }
  }
  vec3 v = vW - uCam; float dist = length(v); v /= dist;
  float fog = 1.0 - exp(-dist * dist * uFogDen * uFogDen);
  if (uMode > 2.5) { // the sea: waves from moving noise, colour by depth, the sky reflected, foam on the shore
    float t = uFx.x, dep = uWater.x - (vC.r * 40.0 - 20.0);
    vec2 p = vW.xz; float fade = 1.0 - smoothstep(20.0, 90.0, dist);
    vec2 o1 = vec2(t * 0.23, t * 0.11), o2 = vec2(-t * 0.31, t * 0.19);
    float h0 = vn(p * 0.32 + o1) * 0.6 + vn(p * 0.95 + o2) * 0.3, hx = vn((p + vec2(0.15, 0.0)) * 0.32 + o1) * 0.6 + vn((p + vec2(0.15, 0.0)) * 0.95 + o2) * 0.3, hz = vn((p + vec2(0.0, 0.15)) * 0.32 + o1) * 0.6 + vn((p + vec2(0.0, 0.15)) * 0.95 + o2) * 0.3;
    vec3 n = normalize(vec3((h0 - hx) * 2.4 * fade, 1.0, (h0 - hz) * 2.4 * fade));
    float sh = sunShadow(vW, n);
    vec3 deep = vec3(0.02, 0.17, 0.24), mid = vec3(0.05, 0.38, 0.44), shal = vec3(0.3, 0.78, 0.72);
    if (uWater.w > 0.5) { deep = vec3(0.04, 0.05, 0.02); mid = vec3(0.1, 0.13, 0.04); shal = vec3(0.24, 0.26, 0.1); } // the mud of the swamp
    vec3 col = mix(shal, mix(mid, deep, smoothstep(1.5, 6.0, dep)), smoothstep(0.0, 1.4, dep));
    col *= mix(uGndAmb, uSkyAmb, 0.7) + uSunCol * max(dot(n, uSunDir), 0.0) * (0.3 + 0.7 * sh) * 0.6;
    vec3 r = reflect(v, n);
    vec3 env = mix(uFogCol, uSkyTop, smoothstep(0.0, 0.6, r.y));
    float fres = 0.05 + 0.95 * pow(1.0 - max(dot(-v, n), 0.0), 5.0);
    col = mix(col, env, clamp(fres, 0.0, 0.8));
    col += uSunCol * pow(max(dot(r, uSunDir), 0.0), 140.0) * 3.0 * sh;
    float w3 = vn(p * 2.6 + vec2(t * 0.6, -t * 0.4));
    float foam = (1.0 - smoothstep(0.0, 0.5, dep)) * smoothstep(0.35, 0.7, w3 + 0.35 * sin(t * 2.2 - dep * 9.0));
    foam = max(foam, 1.0 - smoothstep(0.0, 0.08, dep));
    col = mix(col, (uSkyAmb + uSunCol * 0.7) * 0.95, foam * 0.85);
    foam *= 1.0 - uWater.w * 0.7;
    col += mix(vec3(0.15, 0.85, 0.95), vec3(0.55, 0.9, 0.15), uWater.w) * pow(vn(p * 0.6 - o2 * 0.5), 9.0) * uWater.z * 2.5; // the glowing plankton
    float al = clamp(0.5 + dep * 0.22 + uWater.w * 0.35, 0.0, 0.96);
    al = max(al, foam * 0.9) * smoothstep(-0.03, 0.04, dep);
    vec3 fc = mix(uFogCol, uFogSun, pow(max(dot(v, uSunDir), 0.0), 5.0));
    col = mix(col, fc, fog);
    gl_FragColor = vec4(col * uExp, al * (1.0 - fog * 0.6) + fog * 0.6); return;
  }
  if (uMode > 1.5) { // additive glow (beams, bolts, barriers): fades out in the fog
    gl_FragColor = vec4(vC * uTint.a * (1.0 - fog) * (1.0 + vE) * uExp, 1.0); return;
  }
  if (uMode > 0.5) { // multiply (blob shadows): fades to white far away
    gl_FragColor = vec4(mix(vC, vec3(1.0), fog), 1.0); return;
  }
  vec3 n = normalize(vN);
  // the ground is marked with emission -1: its normals already point up, softened between the facets
  float terr = vE < -0.5 ? 1.0 : 0.0, em = max(vE, 0.0);
  if (terr < 0.5 && dot(n, v) > 0.0) n = -n; // two-sided: the face looking at the camera
  vec3 base = vC; float lava = 0.0;
  if (uFx.y > 0.0 && em > 0.0) em *= 1.0 + uFx.y * 0.3 * sin(uFx.x * 2.1 + vW.x * 0.4 + vW.z * 0.3);
  if (terr > 0.5) {
    // ground detail painted here: grain, pebbles, little bumps, strata on the slopes, ripples in the sand
    float fade = 1.0 - smoothstep(16.0, 60.0, dist);
    vec2 p = vW.xz;
    float n1 = vn(p * 0.45), n2 = vn(p * 2.2), n3 = vn(p * 6.5 + 17.0);
    float steep = 1.0 - smoothstep(0.55, 0.85, n.y);
    float bx = vn((p + vec2(0.18, 0.0)) * 2.2), bz = vn((p + vec2(0.0, 0.18)) * 2.2);
    n = normalize(n + vec3(n2 - bx, 0.0, n2 - bz) * 1.05 * fade);
    float g = (n1 - 0.5) * 0.18 + ((n2 - 0.5) * 0.1 + (n3 - 0.5) * 0.08) * fade;
    g -= smoothstep(0.8, 0.9, n3) * 0.16 * fade * (1.0 - steep);
    float st = sin(vW.y * 4.2 + n1 * 5.0 + n2 * 1.5);
    g += steep * (st * 0.09 - smoothstep(0.85, 1.0, st) * 0.12);
    float r = sin(dot(p, vec2(0.78, 0.62)) * uRip.y + n1 * 7.0 + n2 * 0.8);
    g += uRip.x * (1.0 - steep) * fade * (smoothstep(0.55, 1.0, r) * 0.08 - smoothstep(-0.2, -0.9, r) * 0.05);
    base *= 1.0 + g;
    if (uWater.y > 0.5) base *= 1.0 - 0.3 * smoothstep(-0.25, 0.1, uWater.x - vW.y); // wet sand under the water
    if (uFx.w > 0.0) { // glowing cracks: the edges of a slow noise, only on the flat ground
      float cr = abs(vn(p * 0.3 + 5.0) - 0.5) + (n2 - 0.5) * 0.02;
      lava = (1.0 - smoothstep(0.004, 0.03, cr)) * (1.0 - steep) * uFx.w * (0.75 + 0.35 * sin(uFx.x * 1.3 + p.x * 0.15 + p.y * 0.1));
      base *= 1.0 - (1.0 - smoothstep(0.0, 0.09, cr)) * 0.35 * uFx.w * (1.0 - steep);
    }
  }
  float sh = sunShadow(vW, n);
  float d = max(dot(n, uSunDir), 0.0);
  vec3 light = mix(uGndAmb, uSkyAmb, n.y * 0.5 + 0.5) + uSunCol * d * (0.22 + 0.78 * sh); // a little sun still reaches the shadows, so they never turn black
  // torch on the helmet: a soft spot
  if (uTorch.w > 0.0) {
    vec3 tl = uTorch.xyz - vW; float td = length(tl); tl /= td;
    float cone = smoothstep(0.78, 0.94, dot(-tl, uTorchDir));
    light += vec3(1.0, 0.92, 0.78) * uTorch.w * (cone * max(dot(n, tl), 0.0) * 1.4 + 0.12 * max(dot(n, tl), 0.0)) / (1.0 + td * td * 0.012);
    if (uFx.z > 0.0) light += vec3(0.75, 0.9, 1.0) * uFx.z * terr * uTorch.w * pow(max(dot(reflect(v, n), tl), 0.0), 18.0) * (cone + 0.15) * 2.2 / (1.0 + td * td * 0.02) / max(dot(base, vec3(0.33)), 0.2);
  }
  for (int i = 0; i < 4; i++) {
    vec3 l = uPL[i].xyz - vW; float dd = length(l);
    float att = max(0.0, 1.0 - dd / uPL[i].w); att *= att;
    light += uPLC[i] * att * (0.35 + 0.65 * max(dot(n, l / max(dd, 0.001)), 0.0));
  }
  vec3 col = base * light;
  if (uSpec > 0.0) { // glossy: the helmet visor reflects sky and suns
    vec3 r = reflect(v, n);
    vec3 env = mix(uGndAmb * 0.8, mix(uFogCol, uSkyTop, smoothstep(0.0, 0.7, r.y)), smoothstep(-0.25, 0.15, r.y));
    float fr = 0.35 + 0.65 * pow(1.0 - max(dot(-v, n), 0.0), 3.0);
    col = mix(col, env * 1.1, uSpec * fr) + uSunCol * pow(max(dot(r, uSunDir), 0.0), 60.0) * 1.6 * uSpec * sh;
  }
  col += (uFogCol * 0.22 + uSunCol * uRim) * pow(1.0 - max(dot(-v, n), 0.0), 4.0); // a soft rim from the sky (stronger on the characters)
  col += vC * em * (1.0 + em * 0.35); // lights and glowing parts go above white: the post pass makes them bloom
  col += vec3(1.0, 0.36, 0.08) * lava * 2.2;
  if (uFx.z > 0.0 && terr > 0.5) col += mix(uSkyAmb, uFogCol, 0.5) * uFx.z * 0.35 * pow(1.0 - max(dot(-v, n), 0.0), 3.0); // the ice sheen
  vec3 fc = mix(uFogCol, uFogSun, pow(max(dot(v, uSunDir), 0.0), 5.0));
  col = mix(col, fc, fog);
  gl_FragColor = vec4(col * uExp, 1.0);
}`;
  // the characters (modelled in Blender) have a skeleton: every vertex follows one or two bones,
  // with its position given in the space of each bone; the bones are the joints moved by the animation code
  const VS_SKIN = `
attribute vec3 aPos; attribute vec3 aPos1; attribute vec3 aNor; attribute vec3 aCol; attribute float aEmi; attribute vec3 aBW;
uniform mat4 uVP; uniform mat4 uB[12]; uniform vec4 uTint; uniform float uEmit;
varying vec3 vW; varying vec3 vN; varying vec3 vC; varying float vE;
void main() {
  mat4 b0 = uB[int(aBW.x + 0.5)], b1 = uB[int(aBW.y + 0.5)];
  vec4 w = b0 * vec4(aPos, 1.0) * aBW.z + b1 * vec4(aPos1, 1.0) * (1.0 - aBW.z);
  vW = w.xyz; vN = mat3(b0) * aNor; vC = aCol * uTint.rgb; vE = aEmi + uEmit;
  gl_Position = uVP * w;
}`;
  const VS_SKY = `
attribute vec2 aP; varying vec2 vP;
void main() { vP = aP; gl_Position = vec4(aP, 0.9999, 1.0); }`;
  const FS_SKY = `
#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
varying vec2 vP;
uniform mat4 uInv; uniform vec3 uSkyTop; uniform vec3 uFogCol; uniform vec3 uFogSun; uniform vec3 uSunDir; uniform vec3 uSunCol;
uniform vec3 uSun2; uniform vec4 uPlanet; uniform vec3 uPlCol; uniform vec3 uPlCol2; uniform float uStars; uniform float uTime; uniform float uExp;
uniform vec2 uCloud; // x: how many clouds, y: storm haze
float h3(vec3 p) { return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453); }
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0)), f.x), f.y); }
float fbm2(vec2 p) { float a = 0.5, s = 0.0; for (int i = 0; i < 4; i++) { s += n2(p) * a; p = p * 2.03 + 7.1; a *= 0.5; } return s; }
void main() {
  vec4 a = uInv * vec4(vP, -1.0, 1.0), b = uInv * vec4(vP, 1.0, 1.0);
  vec3 d = normalize(b.xyz / b.w - a.xyz / a.w);
  float up = d.y;
  vec3 col = mix(uFogCol, uSkyTop, smoothstep(-0.02, 0.55, up));
  col = mix(col, uFogSun, pow(max(dot(d, uSunDir), 0.0), 5.0) * smoothstep(0.6, -0.05, up));
  // stars
  if (uStars > 0.0) {
    vec3 q = floor(d * 260.0); float s = h3(q);
    if (s > 0.9965) col += vec3(0.8, 0.85, 1.0) * uStars * (0.4 + 0.6 * fract(s * 91.0 + uTime * 0.3)) * smoothstep(0.0, 0.3, up);
  }
  // the planet with its ring
  vec3 pd = normalize(uPlanet.xyz); vec3 pr = normalize(cross(pd, vec3(0.0, 1.0, 0.0))); vec3 pu = cross(pr, pd);
  float fw = dot(d, pd);
  if (fw > 0.0) {
    vec2 p = vec2(dot(d, pr), dot(d, pu)) / uPlanet.w;
    float rr = length(p);
    vec2 q = vec2(p.x * 0.94 + p.y * 0.34, (p.y * 0.94 - p.x * 0.34) * 4.2);
    float rq = length(q);
    float ring = smoothstep(1.32, 1.38, rq) * smoothstep(2.15, 2.0, rq) * (0.6 + 0.4 * sin(rq * 16.0)) * 0.7;
    bool behind = q.y > 0.0 && rr < 1.0;
    if (ring > 0.0 && !behind) col = mix(col, uPlCol2 * 1.1, ring * 0.75);
    if (rr < 1.0) {
      vec3 n = vec3(p, sqrt(1.0 - rr * rr));
      vec3 sl = normalize(vec3(dot(uSunDir, pr), dot(uSunDir, pu), dot(uSunDir, pd)));
      float lit = clamp(dot(n, vec3(sl.xy, -sl.z * 0.2 + 0.55)) * 0.9 + 0.25, 0.08, 1.15);
      float band = sin(p.y * 13.0 + sin(p.x * 4.0 + p.y * 2.0) * 1.3) * 0.5 + 0.5;
      vec3 pc = mix(uPlCol, uPlCol2, band * 0.55) * lit;
      pc += uPlCol2 * pow(1.0 - n.z, 3.0) * 0.5; // atmosphere rim
      col = mix(col, pc, smoothstep(1.0, 0.985, rr));
      if (ring > 0.0 && behind) col = mix(col, uPlCol2 * 1.1, ring * 0.75);
    } else col += uPlCol2 * 0.25 * smoothstep(1.25, 1.0, rr);
  }
  // two suns
  float s1 = dot(d, uSunDir), s2 = dot(d, normalize(uSun2));
  col += uSunCol * (smoothstep(0.9993, 0.9997, s1) * 2.0 + pow(max(s1, 0.0), 220.0) * 0.8 + pow(max(s1, 0.0), 18.0) * 0.18);
  if (length(uSun2) > 0.0) col += vec3(1.0, 0.75, 0.9) * (smoothstep(0.99975, 0.99988, s2) * 1.6 + pow(max(s2, 0.0), 300.0) * 0.6);
  // clouds on a high plane, drifting; lit on the side of the sun
  if (uCloud.x > 0.0 && up > 0.0) {
    vec2 cp = d.xz / (up + 0.06) * 0.55 + vec2(uTime * 0.012, uTime * 0.004);
    float c = fbm2(cp), cov = smoothstep(0.62 - uCloud.x * 0.22, 0.95 - uCloud.x * 0.15, c) * smoothstep(0.0, 0.22, up);
    float lit = pow(max(dot(d, uSunDir), 0.0), 3.0);
    vec3 cc = mix(mix(uFogCol, uSkyTop, 0.35) * 1.05, uFogSun * 1.15, lit * 0.8 + (fbm2(cp + 0.35) - c) * 1.5);
    col = mix(col, cc, cov * 0.85);
  }
  col = mix(col, uFogCol, uCloud.y * smoothstep(0.5, -0.1, up)); // the storm hides the horizon
  gl_FragColor = vec4(col * uExp, 1.0);
}`;
  const VS_PART = `
attribute vec3 aPos; attribute vec4 aCol; attribute float aSize;
uniform mat4 uVP; uniform float uScale; varying vec4 vCol; varying float vAdd;
void main() {
  gl_Position = uVP * vec4(aPos, 1.0);
  vAdd = aSize < 0.0 ? 1.0 : 0.0;
  gl_PointSize = clamp(abs(aSize) * uScale / max(gl_Position.w, 0.1), 1.0, 90.0);
  vCol = aCol;
}`;
  const FS_PART = `
precision mediump float;
varying vec4 vCol; varying float vAdd; uniform float uExp;
void main() {
  float d = length(gl_PointCoord - 0.5) * 2.0;
  float a = smoothstep(1.0, 0.25, d) * vCol.a;
  gl_FragColor = vec4(vCol.rgb * a * uExp * (1.0 + vAdd * 0.6), vAdd > 0.5 ? 0.0 : a);
}`;

  // the shadow pass only writes depth
  const FS_DEPTH = `
precision mediump float;
void main() { gl_FragColor = vec4(1.0); }`;
  // post pass (WebGL2): the frame is drawn in a picture of its own, then the bright parts bloom,
  // the highlights are rolled off gently and each zone gets its own colour grade
  const VS_POST = `
attribute vec2 aP; varying vec2 vU;
void main() { vU = aP * 0.5 + 0.5; gl_Position = vec4(aP, 0.0, 1.0); }`;
  const FS_BRIGHT = `
precision mediump float;
varying vec2 vU; uniform sampler2D uT; uniform vec2 uPx; uniform vec2 uThr; uniform float uInv;
void main() {
  vec3 c = (texture2D(uT, vU + vec2(-uPx.x, -uPx.y)).rgb + texture2D(uT, vU + vec2(uPx.x, -uPx.y)).rgb
    + texture2D(uT, vU + vec2(-uPx.x, uPx.y)).rgb + texture2D(uT, vU + uPx).rgb) * 0.25 * uInv;
  float l = max(c.r, max(c.g, c.b)), k = clamp(l - uThr.x + uThr.y, 0.0, 2.0 * uThr.y);
  k = max(k * k / (4.0 * uThr.y + 0.0001), l - uThr.x);
  gl_FragColor = vec4(c * k / max(l, 0.0001), 1.0);
}`;
  const FS_BLUR = `
precision mediump float;
varying vec2 vU; uniform sampler2D uT; uniform vec2 uDir;
void main() {
  vec3 c = texture2D(uT, vU).rgb * 0.227;
  c += (texture2D(uT, vU + uDir * 1.385).rgb + texture2D(uT, vU - uDir * 1.385).rgb) * 0.316;
  c += (texture2D(uT, vU + uDir * 3.231).rgb + texture2D(uT, vU - uDir * 3.231).rgb) * 0.070;
  gl_FragColor = vec4(c, 1.0);
}`;
  const FS_FINAL = `
#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
varying vec2 vU; uniform sampler2D uT; uniform sampler2D uB1; uniform sampler2D uB2;
uniform float uInv; uniform float uBloom; uniform vec4 uGrade; uniform vec3 uTintC; uniform vec2 uRes; uniform vec3 uSunUV;
vec3 roll(vec3 x) { return mix(x, 0.82 + 0.18 * (1.0 - exp(-(x - 0.82) / 0.18)), step(0.82, x)); }
void main() {
  vec3 c = texture2D(uT, vU).rgb * uInv;
  c += (texture2D(uB1, vU).rgb * 0.55 + texture2D(uB2, vU).rgb * 0.45) * uBloom;
  if (uSunUV.z > 0.0) { // light shafts: the bright parts smeared toward the sun, cut by whatever stands in front
    vec2 dv = (uSunUV.xy - vU) / 20.0; vec2 q = vU; vec3 r = vec3(0.0); float w = 1.0;
    for (int i = 0; i < 20; i++) { q += dv; r += texture2D(uB1, q).rgb * w; w *= 0.93; }
    c += r / 20.0 * uSunUV.z;
  }
  c = roll(max(c, 0.0));
  float l = dot(c, vec3(0.299, 0.587, 0.114));
  c = mix(vec3(l), c, uGrade.x);                       // saturation
  c = (c - 0.5) * uGrade.y + 0.5;                      // contrast
  c *= uTintC;                                         // tint
  vec2 q = vU - 0.5; q.x *= uRes.x / uRes.y;
  c *= 1.0 - uGrade.z * smoothstep(0.35, 1.05, length(q)); // vignette
  c += (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5) / 255.0; // dither
  gl_FragColor = vec4(clamp(c, 0.0, 1.0), 1.0);
}`;

  function makeProgram(vs, fs) {
    const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) || "shader"); return s; };
    const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p) || "link");
    const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
    for (let i = 0; i < n; i++) { const info = gl.getActiveUniform(p, i), name = info.name.replace(/\[0\]$/, ""); u[name] = gl.getUniformLocation(p, name); }
    const a = {}, na = gl.getProgramParameter(p, gl.ACTIVE_ATTRIBUTES);
    for (let i = 0; i < na; i++) { const info = gl.getActiveAttrib(p, i); a[info.name] = gl.getAttribLocation(p, info.name); }
    return { p, u, a };
  }
  let PM = null, PSK = null, PS = null, PP = null, skyBuf = null, partBuf = null;
  let PMD = null, PSKD = null, PQ = null; // depth from the sun, post pass (WebGL2 only)
  if (gl) {
    try {
      PM = makeProgram(VS_MAIN, FS_MAIN); PSK = makeProgram(VS_SKIN, FS_MAIN); PS = makeProgram(VS_SKY, FS_SKY); PP = makeProgram(VS_PART, FS_PART);
      skyBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, skyBuf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
      partBuf = gl.createBuffer();
    } catch (e) { gl = null; glWhy = "La scheda grafica di questo dispositivo non riesce a preparare il disegno 3D del gioco."; }
  }
