  // =====================================================================
  // 5. The zones
  // =====================================================================
  // Each zone: rooms [x, z, r] and halls [x1, z1, x2, z2, width] that make the walkable ground
  // (outside them the ground rises into cliffs), a palette, objectives, enemies and secrets.
  // where the workshop mounts the four pieces on the crashed ship (in the ship's own frame, and their size)
  const SHIP_MOUNT = [[0, 1.6, 0.2, 1.0], [-1.0, 1.3, -2.4, 0.8], [0.85, 1.55, -0.9, 0.85], [2.5, 0.3, -0.4, 0.95]];
  const PIECES = ["lo stabilizzatore", "la cella di fusione", "l'antenna a fase", "il nucleo di rotta"];
  const ZONES = [
    {
      name: "Piana dei Cristalli", seed: 11, wallH: 9, terrace: true, par: 300,
      pal: {
        skyTop: "#3f5aa8", fog: "#f0b088", fogSun: "#ffe2b0", fogDen: 0.0115, sunDir: [-0.5, 0.42, 0.62], sunCol: "#ffd8a8", sunK: 1.1,
        skyAmb: "#8a90c8", skyAmbK: 0.7, gndAmb: "#b07058", gndAmbK: 0.48, sun2: [0.62, 0.16, -0.75],
        planet: [0.25, 0.26, -1, 0.3], plCol: "#3a7ab0", plCol2: "#a8f0f0", stars: 0,
        g1: "#d9a184", g2: "#c88a78", top: "#e8b898", r1: "#b0705c", r2: "#8a5a58", far: "#a86a68",
        dust: [1, 0.86, 0.7], torch: 0,
        rip: 1, clouds: 0.5, storms: true, fx: { rays: 0.5, bloom: 0.55, thr: 1.0, sat: 1.08, con: 1.06, vig: 0.26, tint: [1.02, 1, 0.97] },
      },
      rooms: [[0, 50, 13], [0, 18, 11], [-22, -4, 15], [12, -26, 12], [0, -52, 14], [-52, 8, 6], [46, -12, 6], [-36, -42, 5.5]],
      halls: [[0, 44, 0, 20, 7], [0, 18, -20, -2, 7], [-22, -4, 12, -26, 7], [12, -26, 2, -50, 8], [-22, -4, -52, 8, 3.2], [12, -26, 46, -12, 3.2], [0, -52, -36, -42, 3]],
      start: [0, 45, Math.PI], ship: [6, 57, 0.5, true], beacons: [[4, 15], [16, -21]],
      crystals: [[-2, 30, 3], [-6, 18, 2], [-20, -2, 5], [-28, 4, 4], [-14, -12, 4], [6, -30, 3], [-6, -46, 3], [6, -58, 2]],
      rares: [[-53, 9], [-37, -43]], crate: [47, -12],
      groups: [
        { id: "g1", x: 0, z: 4, trig: 9, t: { swarm: 3 }, tut: true },
        { id: "g2", x: -22, z: -8, trig: 14, t: { swarm: 4 }, nest: [-31, -12] },
        { id: "g3", x: 12, z: -30, trig: 11, t: { swarm: 5 } },
        { id: "g4", x: 0, z: -50, trig: 15, t: { swarm: 4 }, nest: [-8, -57] },
        { id: "g5", x: -4, z: -16, trig: 8, t: { swarm: 4 } },
      ],
      piece: [0, -59],
      steps: [
        { t: "beacon", b: 0, obj: "Raggiungi il faro e attivalo", say: ["Qui ORA, la voce di bordo. Sei vivo: bene. La navetta un po' meno.", "Mancano quattro pezzi, sparsi su Vesper. Prima cosa: quel faro laggiù.", "@move"] },
        { t: "kill", g: "g1", obj: "Elimina gli sciamini", say: ["@shoot"] },
        { t: "reach", x: -22, z: -4, r: 9, obj: "Raggiungi la Piana dei Cristalli", say: ["Bel lavoro. I cristalli valgono punti, e al faro li cambi in potenziamenti.", "@dodge"] },
        { t: "crystals", n: 8, obj: "Raccogli i cristalli", say: ["Raccogline un po': ne servono per i potenziamenti."] },
        { t: "kill", g: "g2", obj: "Distruggi il nido", say: ["Quel nido sforna sciamini senza sosta: distruggilo.", "@gren"] },
        { t: "beacon", b: 1, obj: "Attiva il secondo faro", say: ["C'è un altro faro sulla strada. Attivalo: è un punto di salvataggio."] },
        { t: "kill", g: "g4", obj: "Libera il pezzo dallo sciame", say: ["Il segnale dello stabilizzatore è vicino. E anche lo sciame."] },
        { t: "pick", obj: "Recupera lo stabilizzatore", say: ["Eccolo! Avvicinati e prendilo: @act."] },
      ],
    },
    {
      name: "Giungla dei Funghi", seed: 23, wallH: 8, terrace: false, par: 360,
      pal: {
        skyTop: "#0c0a26", fog: "#3a1c5a", fogSun: "#5a3a8a", fogDen: 0.019, sunDir: [0.3, 0.75, 0.4], sunCol: "#7a8cff", sunK: 0.32,
        skyAmb: "#5a3a9a", skyAmbK: 0.5, gndAmb: "#1a4a48", gndAmbK: 0.45, sun2: [0, 0, 0],
        planet: [-0.4, 0.42, -1, 0.36], plCol: "#7a3aa0", plCol2: "#ff9ae0", stars: 1,
        g1: "#2a4a48", g2: "#2c3a5a", top: "#3a5a50", r1: "#3a2f50", r2: "#2a2440", far: "#2a1a40",
        dust: [0.5, 1, 0.8], torch: 0.6,
        rip: 0, clouds: 0.25, wind: 0.6, fx: { bloom: 0.95, thr: 0.75, sat: 1.14, con: 1.08, vig: 0.34, tint: [1, 0.98, 1.04] },
      },
      rooms: [[0, 52, 11], [0, 12, 17], [-42, 14, 10], [42, 4, 10], [-28, -28, 10], [0, -46, 13], [30, 40, 5.5], [-56, 38, 5.5], [54, -26, 5.5]],
      halls: [[0, 46, 0, 22, 7], [-12, 14, -36, 14, 6], [12, 10, 36, 6, 6], [-8, 0, -24, -22, 6], [0, -2, 0, -36, 6], [4, 40, 28, 40, 3], [-42, 14, -54, 34, 3], [42, 4, 52, -22, 3]],
      start: [0, 54, Math.PI], beacons: [[5, 47], [-6, 17]],
      pylons: [[-45, 14], [45, 3], [-31, -30]], barrier: [0, -22, 0, 7],
      crystals: [[0, 34, 3], [-8, 8, 4], [10, 16, 3], [-40, 18, 3], [40, 0, 3], [-26, -24, 3], [0, -42, 3]],
      rares: [[31, 41], [55, -27]], crate: [-57, 39],
      groups: [
        { id: "g1", x: 0, z: 10, trig: 13, t: { swarm: 3, spit: 1 } },
        { id: "p0", x: -42, z: 14, t: { swarm: 3, spit: 1 } },
        { id: "p1", x: 42, z: 4, t: { swarm: 2, fly: 2 } },
        { id: "p2", x: -28, z: -28, t: { swarm: 3, spit: 1, fly: 1 } },
        { id: "g5", x: 0, z: -44, trig: 13, t: { fly: 2, spit: 1, swarm: 2 }, nest: [7, -52] },
        { id: "g6", x: 24, z: 8, trig: 9, t: { spit: 1, swarm: 2, fly: 1 } },
        { id: "g7", x: -16, z: -12, trig: 8, t: { swarm: 3, spit: 1 } },
      ],
      piece: [0, -52],
      steps: [
        { t: "beacon", b: 0, obj: "Attiva il faro", say: ["Giungla dei Funghi. Di notte i funghi si accendono: carino, finché non ti spara qualcosa.", "Attiva il faro, poi raggiungi la radura."] },
        { t: "reach", x: 0, z: 12, r: 10, obj: "Raggiungi la radura", say: [] },
        { t: "pylons", obj: "Attiva i piloni", say: ["Una barriera protegge la cella di fusione. La alimentano tre piloni: attivali con @act.", "Quando un pilone si carica, lo sciame se ne accorge. Difendi la posizione."] },
        { t: "pick", obj: "Recupera la cella di fusione", say: ["La barriera è giù! La cella è proprio dietro."] },
      ],
    },
    {
      name: "Grotte di Ghiaccio", seed: 37, wallH: 13, terrace: false, cave: true, par: 360,
      pal: {
        skyTop: "#020610", fog: "#06121f", fogSun: "#0a1a2a", fogDen: 0.034, sunDir: [0.2, 0.9, 0.3], sunCol: "#4a6a9a", sunK: 0.22,
        skyAmb: "#2a5070", skyAmbK: 0.42, gndAmb: "#0e2030", gndAmbK: 0.4, sun2: [0, 0, 0],
        planet: [0, -1, 0, 0.01], plCol: "#000000", plCol2: "#000000", stars: 0,
        g1: "#9ec8e0", g2: "#7aa8c8", top: "#8ab8d8", r1: "#3a5a78", r2: "#2a4462", far: "#10202e",
        dust: [0.7, 0.9, 1], torch: 1.25,
        rip: 0, gloss: 1, fx: { bloom: 0.8, thr: 0.8, sat: 1.05, con: 1.08, vig: 0.36, tint: [0.97, 1, 1.05] },
      },
      rooms: [[0, 54, 9], [0, 26, 12], [-24, 0, 13], [8, -22, 12], [0, -50, 13], [32, 24, 5.5], [-52, -6, 5.5], [38, -36, 5]],
      halls: [[0, 48, 0, 30, 6], [0, 26, -22, 2, 6], [-24, 0, 6, -20, 6], [8, -22, 2, -46, 6], [0, 26, 30, 24, 3], [-24, 0, -50, -6, 3], [8, -22, 36, -34, 3]],
      start: [0, 55, Math.PI], beacons: [[5, 50], [14, -18]],
      drone: { wp: [[0, 46], [0, 30], [-5, 21], [-16, 8], [-24, 0], [-13, -6], [-3, -13], [7, -22], [6, -28], [4, -40], [0, -48]], cuts: { 2: 0, 5: 1, 8: 2 } },
      ice: [[-11, 14, -22, -24], [-8, -10, 30, -20], [5, -34, -6, -24]],
      crystals: [[4, 22, 3], [-28, 6, 3], [-20, -6, 2], [12, -18, 3], [-4, -52, 3]],
      rares: [[33, 25], [39, -37]], crate: [-53, -6],
      groups: [
        { id: "g1", x: -4, z: 24, wp: 1, t: { swarm: 4 } },
        { id: "g2", x: -16, z: 6, cut: 0, t: { swarm: 3, spit: 1 } },
        { id: "g3", x: -24, z: -2, wp: 4, t: { armor: 1, swarm: 2 } },
        { id: "g4", x: -2, z: -14, cut: 1, t: { swarm: 3, spit: 1 } },
        { id: "g5", x: 8, z: -22, wp: 7, t: { armor: 1, spit: 1, swarm: 2 } },
        { id: "g6", x: 4, z: -36, cut: 2, t: { swarm: 4, fly: 1 } },
        { id: "g7", x: 0, z: -50, wp: 10, t: { armor: 1, swarm: 2 }, nest: [-7, -54] },
      ],
      piece: [0, -57],
      steps: [
        { t: "beacon", b: 0, obj: "Attiva il faro", say: ["Grotte di Ghiaccio. Qui fa buio: ti ho acceso la torcia sul casco.", "Ho mandato giù un drone minatore: col laser apre i muri di ghiaccio."] },
        { t: "escort", obj: "Scorta il drone", say: ["Il drone avanza solo se gli stai vicino. Se lo sciame lo rompe, perde tempo a ripartire: difendilo."] },
        { t: "pick", obj: "Recupera l'antenna a fase", say: ["Il drone ha finito. L'antenna è in fondo alla caverna."] },
      ],
    },
    {
      name: "Rovine Antiche", seed: 53, wallH: 9, terrace: true, par: 360,
      pal: {
        skyTop: "#2a3470", fog: "#e8a070", fogSun: "#ffd090", fogDen: 0.0135, sunDir: [0.7, 0.3, 0.38], sunCol: "#ffc078", sunK: 1.1,
        skyAmb: "#7a88c0", skyAmbK: 0.62, gndAmb: "#806048", gndAmbK: 0.42, sun2: [-0.5, 0.35, -0.8],
        planet: [-0.55, 0.3, -1, 0.42], plCol: "#c05a3a", plCol2: "#ffd0a0", stars: 0.3,
        g1: "#7a8a50", g2: "#8a7a50", top: "#9aa060", r1: "#c8a880", r2: "#a88a68", far: "#9a6a5a",
        dust: [1, 0.9, 0.6], torch: 0,
        rip: 0.4, clouds: 0.6, fx: { rays: 0.7, bloom: 0.55, thr: 1.0, sat: 1.1, con: 1.06, vig: 0.26, tint: [1.03, 1.01, 0.96] },
      },
      rooms: [[0, 54, 10], [0, 18, 18], [0, -38, 14], [-48, 30, 6], [48, -8, 6], [-42, -40, 5.5]],
      halls: [[0, 48, 0, 30, 8], [0, 4, 0, -28, 7], [-12, 26, -46, 30, 3.2], [14, 12, 46, -8, 3.2], [0, -38, -40, -40, 3]],
      start: [0, 55, Math.PI], beacons: [[5, 50], [13, 30]],
      pads: [[-9, 25], [9, 25], [9, 11], [-9, 11]], padStart: [1, 1, 0, 0], tablet: [0, 31], door: [0, -2],
      crystals: [[-3, 40, 3], [-12, 16, 4], [12, 18, 3], [-6, -30, 3], [4, -46, 2]],
      rares: [[-49, 32.5], [-40, -37.5]], crate: [46, -4.5],
      // the trials of the sanctuary (32b-enigmi-delle-rovine.js): the inscriptions in the side rooms, the braziers with
      // their symbol (0 Sun, 1 Wave, 2 Moon, 3 Eye), the portal at the far end and the three pads that turn its rings
      runes: [[-51, 29, Math.PI / 2], [51, -9.5, -Math.PI / 2], [-45.5, -40, Math.PI / 2]],
      fires: [[-6.5, -31, 1], [6.5, -31, 3], [-8, -39, 2], [8, -39, 0]],
      portal: [0, -48], ringPads: [[-3, -43], [0, -42.5], [3, -43]],
      groups: [
        { id: "g1", x: 0, z: 38, trig: 10, t: { swarm: 3, spit: 1 } },
        { id: "g2", x: 0, z: 16, trig: 13, t: { armor: 1, fly: 2, swarm: 2 } },
        { id: "g3", x: 0, z: -36, trig: 12, t: { armor: 1, spit: 2, fly: 2 }, nest: [8, -45] },
        { id: "g4", x: 0, z: -16, trig: 7, t: { swarm: 4, fly: 1 } },
        { id: "g5", x: -30, z: 28, trig: 9, t: { spit: 2, swarm: 2 } },
        { id: "g6", x: 30, z: 2, trig: 9, t: { armor: 1, swarm: 2 } },
        { id: "g7", x: -37, z: -40, trig: 7, t: { swarm: 3, spit: 1 } },
      ],
      piece: [0, -51],
      steps: [
        { t: "beacon", b: 0, obj: "Attiva il faro", say: ["Rovine Antiche. Qualcuno ha costruito tutto questo, prima dello sciame.", "Il nucleo di rotta è chiuso nel santuario, oltre il cortile."] },
        { t: "reach", x: 0, z: 18, r: 12, obj: "Raggiungi il cortile", say: [] },
        { t: "puzzle", obj: "Accendi le quattro luci", say: ["La porta del santuario si apre con le quattro luci del cortile. Le pedane le accendono e spengono.", "C'è un'iscrizione vicino all'entrata: leggila con @act."] },
        { t: "kill", g: "g3", obj: "Ripulisci il santuario", say: ["La porta è aperta! Dentro ci aspettano, però."] },
        { t: "runes", obj: "Decifra le iscrizioni", say: ["Il nucleo di rotta è dietro quel portale sigillato, e i muri sono pieni di scritte antiche.", "Ci sono tre iscrizioni nelle stanze laterali: avvicinati e decifrale con @act. Io leggo, tu mi copri."] },
        { t: "fires", obj: "Accendi i bracieri", say: ["Ora i quattro bracieri, nell'ordine delle iscrizioni. Spara nella coppa o accendili con @act; ognuno ha il suo segno."] },
        { t: "portal", obj: "Apri il portale", say: ["I fuochi hanno svegliato il portale! Sali sulle tre pedane davanti: ognuna gira un anello. I segni giusti vanno in alto, sotto la punta d'oro."] },
        { t: "pick", obj: "Recupera il nucleo di rotta", say: ["Ultimo pezzo! Prendilo con @act."] },
      ],
    },
    {
      name: "Cratere dello Schianto", seed: 71, wallH: 10, terrace: true, boss: true, par: 300,
      pal: {
        skyTop: "#1a0a26", fog: "#7a2a40", fogSun: "#ff9a6a", fogDen: 0.015, sunDir: [0.55, 0.35, 0.5], sunCol: "#ff9a70", sunK: 1.0,
        skyAmb: "#7a4a9a", skyAmbK: 0.5, gndAmb: "#5a2a2a", gndAmbK: 0.45, sun2: [-0.6, 0.3, -0.7],
        planet: [0.1, 0.38, -1, 0.55], plCol: "#c04a2a", plCol2: "#ffc070", stars: 0.6,
        g1: "#5a3a3a", g2: "#4a3038", top: "#6a4038", r1: "#4a2a30", r2: "#3a2028", far: "#5a2030",
        dust: [1, 0.6, 0.4], torch: 0,
        rip: 0.7, clouds: 0.35, lava: 1, fx: { rays: 0.45, bloom: 0.85, thr: 0.9, sat: 1.1, con: 1.08, vig: 0.32, tint: [1.03, 0.98, 0.97] },
      },
      rooms: [[0, 0, 26], [0, 26, 8]],
      halls: [],
      start: [0, 22, Math.PI], ship: [0, 31, Math.PI, false], beacons: [[8, 20]],
      crystals: [[-14, 10, 2], [16, -8, 2]], rares: [], crate: null,
      groups: [],
      piece: null,
      steps: [{ t: "boss", obj: "Sconfiggi la Madre dello Sciame", say: ["La navetta è pronta. Avvio i motori... aspetta. Qualcosa di grosso si muove sotto la sabbia.", "È la Madre dello Sciame! Colpisci le sacche luminose: il resto è corazza."] }],
    },
    {
      // the open planet: five biomes around the wreck, the missions are places on the map;
      // crystals, beacons, secrets and swarms are placed by owGenerate() when the zone is built
      name: "Vesper", open: true, half: 180, chunks: 12, seed: 131, wallH: 13, terrace: true, par: 0,
      pal: {
        skyTop: "#3f5aa8", fog: "#f0b088", fogSun: "#ffe2b0", fogDen: 0.0095, sunDir: [-0.5, 0.42, 0.62], sunCol: "#ffd8a8", sunK: 1.1,
        skyAmb: "#8a90c8", skyAmbK: 0.7, gndAmb: "#b07058", gndAmbK: 0.48, sun2: [0.62, 0.16, -0.75],
        planet: [0.25, 0.26, -1, 0.3], plCol: "#3a7ab0", plCol2: "#a8f0f0", stars: 0,
        g1: "#d9a184", g2: "#c88a78", top: "#e8b898", r1: "#b0705c", r2: "#8a5a58", far: "#a86a68",
        dust: [1, 0.86, 0.7], torch: 0, rip: 0.6, clouds: 0.45, storms: false,
        fx: { rays: 0.45, bloom: 0.6, thr: 1.0, sat: 1.08, con: 1.06, vig: 0.26, tint: [1.02, 1, 0.97] },
      },
      rooms: [], halls: [],
      start: [4, 14, Math.PI], ship: [0, 0, 0.5, true], beacons: [], crystals: [], rares: [], crate: null, groups: [], piece: null,
      sites: [{ z: 1, x: -112, zz: 38 }, { z: 2, x: 18, zz: -124 }, { z: 3, x: 110, zz: 72 }, { z: 4, x: 112, zz: -98 }],
      steps: [{ t: "site", obj: "", say: [] }],
    },
    // ---------- Nerea, the planet of the tides: islands on a glowing sea ----------
    // rooms are islands [x, z, r, height], halls are sandbars [x1, z1, x2, z2, width, height]: the tide covers them
    {
      name: "Isole delle Maree", sea: true, seq: 1, tide: { mid: 0.2, amp: 0.95, T: 44 }, seed: 211, wallH: 4, terrace: false, par: 420,
      pal: {
        skyTop: "#1a3a7a", fog: "#88c0d0", fogSun: "#ffd0a8", fogDen: 0.0105, sunDir: [0.62, 0.3, -0.55], sunCol: "#ffdcb0", sunK: 1.05,
        skyAmb: "#8ab8dc", skyAmbK: 0.66, gndAmb: "#3a7a74", gndAmbK: 0.46, sun2: [-0.55, 0.22, 0.7],
        planet: [-0.35, 0.33, -1, 0.62], plCol: "#e0a0c8", plCol2: "#fff0f8", stars: 0.15,
        g1: "#ecd8ae", g2: "#c8b088", top: "#5aa86a", r1: "#6a6878", r2: "#4a4858", far: "#4a7080", bed: "#2a6670",
        dust: [0.85, 0.97, 1], torch: 0, rip: 0.9, clouds: 0.55, wind: 1.15,
        fx: { rays: 0.5, bloom: 0.7, thr: 0.95, sat: 1.12, con: 1.05, vig: 0.26, tint: [0.98, 1.01, 1.03] },
      },
      rooms: [[0, 50, 13, 2.4], [-34, 16, 11, 2.6], [32, 10, 12, 2.8], [0, -16, 13, 2.5], [-32, -44, 10, 2.6], [34, -46, 10, 2.6], [-56, 46, 5, 1.9], [56, 40, 5, 1.9], [0, -62, 5.5, 1.9]],
      halls: [[-5, 41, -27, 23, 6.5, 0], [5, 41, 25, 17, 6.5, 0], [-27, 8, -8, -8, 6.5, 0], [24, 2, 8, -8, 6.5, 0], [-8, -26, -25, -38, 6, 0], [8, -26, 27, -40, 6, 0],
        [-40, 24, -52, 42, 3.5, 0.1], [38, 19, 52, 36, 3.5, 0.1], [0, -29, 0, -57, 3.5, 0.1]],
      start: [0, 47, Math.PI], ship: [6, 55, 0.5, false], beacons: [[-5, 44], [6, -12]],
      shells: [[-17, 0, 0.8], [16, -3, -0.8], [18, -33, 2.4]],
      crystals: [[0, 38, 3], [-34, 12, 3], [-38, 22, 2], [32, 6, 3], [28, 16, 2], [-6, -18, 3], [-30, -46, 3], [34, -50, 3], [-16, 32, 2]],
      rares: [[-56, 47], [0, -63]], crate: [57, 41],
      groups: [
        { id: "g1", x: 15, z: 29, trig: 9, t: { crab: 2 } },
        { id: "g2", x: -34, z: 16, trig: 12, t: { crab: 3, eel: 1 } },
        { id: "g3", x: 32, z: 10, trig: 12, t: { crab: 2, jelly: 2 } },
        { id: "g4", x: 0, z: -16, trig: 12, t: { crab: 3, jelly: 1 } },
        { id: "g5", x: -32, z: -44, trig: 11, t: { crab: 3, jelly: 2 } },
        { id: "g6", x: 34, z: -46, trig: 11, t: { crab: 2, eel: 1, jelly: 1 } },
        { id: "s0", x: -17, z: 0, t: { eel: 2 } },
        { id: "s1", x: 16, z: -3, t: { eel: 1, crab: 2 } },
        { id: "s2", x: 18, z: -33, t: { eel: 2, jelly: 1 } },
      ],
      piece: null,
      steps: [
        { t: "beacon", b: 0, obj: "Attiva il faro", say: ["Qui ORA. Benvenuto su Nerea, il pianeta delle maree. Il salto da Vesper ha prosciugato la cella di fusione: la navetta non riparte.", "Attiva il faro qui vicino: salva il viaggio anche su questo pianeta."] },
        { t: "reach", x: 0, z: -16, r: 10, obj: "Raggiungi l'isola centrale", say: ["Le isole sono unite da banchi di sabbia. Con l'alta marea l'acqua li copre: si cammina piano, e dove è profonda la corrente fa male.", "In alto a sinistra vedi la marea. Se sale, aspetta sull'isola che riscenda."] },
        { t: "beacon", b: 1, obj: "Attiva il faro dell'isola", say: ["Ecco l'isola centrale. C'è un faro: attivalo."] },
        { t: "shells", obj: "Apri le conchiglie giganti", say: ["Le conchiglie giganti custodiscono perle piene di energia di marea: tre perle fanno una cella nuova.", "Stanno sui banchi di sabbia e si aprono solo con la bassa marea, quando escono dall'acqua. Te le segno sulla bussola."] },
        { t: "home", obj: "Torna alla navetta", say: ["Tre perle! Torna alla navetta: le monto nel motore."] },
      ],
    },
    {
      // the atoll: a ring of sand around a deep lagoon, four rocks that stay dry, the beach with the ship to the south
      name: "Laguna del Leviatano", sea: true, seq: 2, last: true, lev: true, tide: { mid: 0.05, amp: 0.55, T: 38 }, seed: 233, wallH: 4, terrace: false, par: 360,
      pal: {
        skyTop: "#241a5a", fog: "#a088c0", fogSun: "#ffb890", fogDen: 0.0115, sunDir: [0.3, 0.22, -0.8], sunCol: "#ffb890", sunK: 0.95,
        skyAmb: "#9a90d0", skyAmbK: 0.62, gndAmb: "#3a5a74", gndAmbK: 0.46, sun2: [-0.6, 0.25, 0.6],
        planet: [0.4, 0.36, -1, 0.75], plCol: "#e0a0c8", plCol2: "#fff0f8", stars: 0.45,
        g1: "#e4cca8", g2: "#b89c80", top: "#5a9a70", r1: "#5a5870", r2: "#3e3c50", far: "#3a4a6a", bed: "#1e4a62",
        dust: [0.9, 0.9, 1], torch: 0, rip: 0.9, clouds: 0.5, wind: 1.3,
        fx: { rays: 0.55, bloom: 0.8, thr: 0.9, sat: 1.12, con: 1.06, vig: 0.3, tint: [1.0, 0.99, 1.04] },
      },
      rooms: [[0, 41, 8, 1.8], [16.3, 16.3, 3.6, 2.4], [-16.3, 16.3, 3.6, 2.4], [-16.3, -16.3, 3.6, 2.4], [16.3, -16.3, 3.6, 2.4]],
      halls: [[0, 34, 0, 23, 7, 0.5]].concat([0, 1, 2, 3, 4, 5, 6, 7].map((k) => { const a = (k / 8) * TAU + TAU / 16, b = ((k + 1) / 8) * TAU + TAU / 16; return [Math.sin(a) * 23.5, Math.cos(a) * 23.5, Math.sin(b) * 23.5, Math.cos(b) * 23.5, 7, 0.5]; })),
      start: [0, 39, Math.PI], ship: [-5.5, 44.5, Math.PI * 0.8, false], beacons: [[6, 37]],
      crystals: [[-17, 17, 2], [17, -17, 2], [-22, -4, 2]], rares: [], crate: null,
      groups: [], piece: null,
      steps: [{ t: "lev", obj: "Sconfiggi il Leviatano delle Maree", say: ["Il motore ronza, le perle tengono. Ma qualcosa di enorme si muove nella laguna…", "È il Leviatano delle Maree! Le branchie sul collo brillano: colpisci quelle, il resto è corazza."] }],
    },
    // ---------- Brontea, the planet of the storms: metal plateaus under endless lightning ----------
    // storm: the seconds between two strikes near the astronaut; rods [x, z]: lightning rods; shelters [x, z, yaw]: metal canopies
    {
      name: "Altopiani di Ferro", seq: 1, storm: { T: [2.2, 3.4] }, seed: 307, wallH: 8, terrace: true, par: 420,
      pal: {
        skyTop: "#14142e", fog: "#4a5070", fogSun: "#8a90c0", fogDen: 0.0125, sunDir: [-0.4, 0.42, -0.6], sunCol: "#c0c8ff", sunK: 0.95,
        skyAmb: "#6a70a0", skyAmbK: 0.74, gndAmb: "#4a4256", gndAmbK: 0.5, sun2: [0.6, 0.3, 0.6],
        planet: [0.45, 0.4, -1, 0.5], plCol: "#7a8ad0", plCol2: "#e0e8ff", stars: 0.25,
        g1: "#5a5c66", g2: "#6a6460", top: "#4a5a6a", r1: "#4a4c58", r2: "#363844", far: "#2a2c40",
        dust: [0.7, 0.85, 1], torch: 0, rip: 0.2, clouds: 1.0, wind: 1.4,
        fx: { rays: 0.25, bloom: 0.85, thr: 0.85, sat: 1.05, con: 1.1, vig: 0.34, tint: [0.97, 0.99, 1.06] },
      },
      rooms: [[0, 54, 10], [0, 20, 14], [-40, 10, 11], [40, 4, 11], [0, -30, 14], [0, -62, 9], [-46, -38, 5], [46, -40, 5]],
      halls: [[0, 46, 0, 30, 7], [-12, 18, -32, 12, 6], [12, 18, 32, 6, 6], [0, 8, 0, -18, 7], [-36, 0, -46, -34, 3.2], [36, -6, 46, -36, 3.2], [0, -42, 0, -55, 6]],
      start: [0, 56, Math.PI], ship: [6, 60, 0.4, false], beacons: [[-5, 50], [6, -24]],
      rods: [[-44, 10], [44, 3], [0, -64]],
      shelters: [[0, 36, 0], [-24, 15, 1.2], [24, 11, -1.2], [-8, 22, 0.3], [0, -6, 0], [-40, 2, 0.5], [40, -4, -0.5], [0, -44, 0], [6, -32, 0.8]],
      crystals: [[0, 42, 3], [-8, 14, 3], [10, 26, 2], [-40, 14, 3], [40, 8, 3], [-6, -32, 3], [8, -28, 2], [0, -58, 3]],
      rares: [[-47, -39], [47, -41]], crate: [-46, -36],
      groups: [
        { id: "g1", x: 0, z: 22, trig: 11, t: { spark: 3, beetle: 1 } },
        { id: "g2", x: -36, z: 10, trig: 10, t: { beetle: 2, spark: 2 } },
        { id: "g3", x: 36, z: 4, trig: 10, t: { spark: 4 } },
        { id: "g4", x: 0, z: -28, trig: 12, t: { beetle: 2, spark: 3 } },
        { id: "r0", x: -44, z: 10, t: { spark: 3, beetle: 1 } },
        { id: "r1", x: 44, z: 3, t: { spark: 2, beetle: 2 } },
        { id: "r2", x: 0, z: -64, t: { spark: 4, beetle: 2 } },
      ],
      piece: null,
      steps: [
        { t: "beacon", b: 0, obj: "Attiva il faro", say: ["Qui ORA. Benvenuto su Brontea, il pianeta delle tempeste. Il salto da Nerea ha scaricato le perle: ci serve energia nuova.", "Qui l'energia non manca: cade dal cielo. Attiva il faro qui vicino."] },
        { t: "reach", x: 0, z: 20, r: 11, obj: "Raggiungi l'altopiano", say: ["I fulmini cadono di continuo. Dove sta per cadere, il terreno si illumina: spostati, o usa lo scatto.", "Sotto le tettoie di metallo i fulmini non arrivano. E colpiscono anche le creature: attirale lì sotto!"] },
        { t: "rods", obj: "Carica i parafulmini", say: ["Ci sono tre parafulmini sugli altopiani. Accendili con @act: attirano i fulmini e caricano le celle della navetta.", "Mentre si caricano resta vicino, e tieni lontane le creature: la luce le attira."] },
        { t: "home", obj: "Torna alla navetta", say: ["Tre celle piene! Torna alla navetta: le collego al motore."] },
      ],
    },
    {
      // the eye of the storm: a round plateau with four rods and two canopies, the ship on a ledge to the south
      name: "Occhio del Ciclone", seq: 2, last: true, nembo: true, storm: { T: [5, 7] }, seed: 331, wallH: 9, terrace: true, par: 360,
      pal: {
        skyTop: "#100c24", fog: "#3a3458", fogSun: "#9a7ac8", fogDen: 0.0135, sunDir: [0.2, 0.5, -0.8], sunCol: "#c8b0ff", sunK: 0.75,
        skyAmb: "#6a609a", skyAmbK: 0.72, gndAmb: "#463a56", gndAmbK: 0.5, sun2: [-0.6, 0.3, 0.6],
        planet: [-0.4, 0.45, -1, 0.6], plCol: "#7a8ad0", plCol2: "#e0e8ff", stars: 0.2,
        g1: "#565260", g2: "#625a5c", top: "#4a4e66", r1: "#45434f", r2: "#33313d", far: "#26223a",
        dust: [0.75, 0.8, 1], torch: 0, rip: 0.2, clouds: 1.0, wind: 1.6,
        fx: { rays: 0.2, bloom: 0.9, thr: 0.82, sat: 1.05, con: 1.12, vig: 0.38, tint: [0.98, 0.97, 1.07] },
      },
      rooms: [[0, 0, 23], [0, 38, 8]],
      halls: [[0, 32, 0, 18, 7]],
      start: [0, 40, Math.PI], ship: [-5, 43, Math.PI * 0.8, false], beacons: [[6, 36]],
      rods: [[15, 4], [-15, 4], [8, -14], [-8, -14]],
      shelters: [[0, 12, 0], [0, -6, 0]],
      crystals: [[-18, -8, 2], [18, -8, 2], [0, 18, 2]], rares: [], crate: null,
      groups: [], piece: null,
      steps: [{ t: "nembo", obj: "Sconfiggi il Nembo", say: ["Le celle sono cariche, ma il cielo sopra di noi si sta chiudendo…", "È il Nembo, la tempesta viva! La nuvola assorbe i colpi. Accendi un parafulmine e resta vicino: il suo fulmine tornerà contro di lui e scoprirà i nuclei."] }],
    },
    // ---------- Limora, the planet of the swamps: mud islands, toxic gas, a mask that runs out ----------
    // a sea that does not move (tide amp tiny) coloured as mud; gas [x, z, r]: clouds that stay; pods [x, z]: air pods;
    // bulbs [x, z]: the miasma bulbs to destroy
    {
      name: "Paludi di Spore", sea: true, swamp: true, seq: 1, tide: { mid: 0.1, amp: 0.08, T: 50 }, seed: 401, wallH: 4, terrace: false, par: 440,
      pal: {
        skyTop: "#2a3a22", fog: "#7a8a52", fogSun: "#d8d080", fogDen: 0.012, sunDir: [0.5, 0.35, -0.6], sunCol: "#e8e0a0", sunK: 0.95,
        skyAmb: "#8a9a6a", skyAmbK: 0.66, gndAmb: "#4a5a2a", gndAmbK: 0.48, sun2: [-0.6, 0.25, 0.6],
        planet: [-0.4, 0.38, -1, 0.55], plCol: "#c8d080", plCol2: "#fff8d0", stars: 0.05,
        g1: "#5a5030", g2: "#4a4428", top: "#5a7a2a", r1: "#5a5a48", r2: "#44443a", far: "#4a5a3a", bed: "#2a2a14",
        dust: [0.8, 1, 0.4], torch: 0, rip: 0.3, clouds: 0.8, wind: 0.8,
        fx: { rays: 0.6, bloom: 0.7, thr: 0.92, sat: 1.05, con: 1.06, vig: 0.32, tint: [1.0, 1.03, 0.94] },
      },
      rooms: [[0, 52, 11, 2.2], [-30, 22, 10, 2.4], [30, 20, 10, 2.4], [0, 0, 12, 2.6], [-34, -26, 10, 2.4], [32, -30, 10, 2.4], [0, -56, 10, 2.4], [-56, 40, 5, 1.9], [56, -6, 5, 1.9]],
      halls: [[-6, 44, -24, 28, 6, 0], [6, 44, 24, 26, 6, 0], [-24, 16, -8, 6, 6, 0], [24, 14, 8, 6, 6, 0], [-8, -8, -28, -20, 6, 0], [8, -8, 26, -24, 6, 0], [-26, -34, -6, -50, 6, 0], [26, -38, 6, -50, 6, 0],
        [-38, 26, -52, 38, 3.5, 0.1], [36, 14, 52, -4, 3.5, 0.1]],
      start: [0, 50, Math.PI], ship: [6, 58, 0.4, false], beacons: [[-5, 46], [6, -4]],
      pods: [[4, 40], [-26, 26], [26, 16], [-6, 4], [-30, -22], [28, -26], [5, -52], [-12, 46], [8, -10]],
      gas: [[-16, 36, 6], [16, 34, 6], [-18, -12, 7], [18, -14, 7], [-16, -44, 6], [16, -44, 6], [-46, 32, 5], [46, 6, 5]],
      bulbs: [[-35, -28], [33, -32], [0, -59]],
      crystals: [[0, 40, 3], [-30, 18, 3], [30, 24, 3], [-6, -4, 3], [6, 6, 2], [-34, -22, 3], [32, -26, 3], [0, -50, 3]],
      rares: [[-56, 41], [56, -7]], crate: [57, -5],
      groups: [
        { id: "g1", x: -30, z: 22, trig: 10, t: { toad: 2, plant: 2 } },
        { id: "g2", x: 30, z: 20, trig: 10, t: { toad: 3, plant: 1 } },
        { id: "g3", x: 0, z: 0, trig: 11, t: { plant: 3, toad: 2 } },
        { id: "b0", x: -35, z: -28, trig: 13, t: { toad: 2, plant: 2 } },
        { id: "b1", x: 33, z: -32, trig: 13, t: { toad: 3, plant: 1 } },
        { id: "b2", x: 0, z: -59, trig: 13, t: { toad: 3, plant: 2 } },
      ],
      piece: null,
      steps: [
        { t: "beacon", b: 0, obj: "Attiva il faro", say: ["Qui ORA. Benvenuto su Limora, il pianeta delle paludi. Il salto da Brontea ha bruciato i filtri dell'aria: senza maschera qui non si respira.", "Attiva il faro qui vicino: ricarica anche la maschera."] },
        { t: "reach", x: 0, z: 0, r: 11, obj: "Raggiungi l'isola centrale", say: ["La maschera si consuma piano, e in fretta nel gas verde. In alto a sinistra vedi quanto filtro resta.", "Le piante con la bolla d'aria la ricaricano: passaci accanto. Poi ricrescono."] },
        { t: "beacon", b: 1, obj: "Attiva il faro dell'isola", say: ["Ecco l'isola centrale. Attiva il faro."] },
        { t: "bulbs", obj: "Distruggi i bulbi del miasma", say: ["Il gas viene da tre bulbi enormi, a sud. Distruggili: dentro c'è un gas che la navetta può bruciare come carburante.", "Te li segno sulla bussola. Attento, li difendono."] },
        { t: "home", obj: "Torna alla navetta", say: ["Tre bulbi giù, e il serbatoio è pieno di gas! Torna alla navetta."] },
      ],
    },
    {
      // the heart of the mud: a ring of mud around a deep pool, where the Gorgo lives; the ship on the beach to the south
      name: "Cuore del Fango", sea: true, swamp: true, seq: 2, last: true, gorgo: true, tide: { mid: 0.05, amp: 0.06, T: 50 }, seed: 433, wallH: 4, terrace: false, par: 360,
      pal: {
        skyTop: "#22301c", fog: "#6e7e46", fogSun: "#d8c070", fogDen: 0.0125, sunDir: [0.3, 0.3, -0.8], sunCol: "#e8d090", sunK: 0.9,
        skyAmb: "#7a8a5a", skyAmbK: 0.64, gndAmb: "#4a5228", gndAmbK: 0.48, sun2: [-0.6, 0.25, 0.6],
        planet: [0.4, 0.36, -1, 0.6], plCol: "#c8d080", plCol2: "#fff8d0", stars: 0.1,
        g1: "#564c2e", g2: "#463f26", top: "#56722a", r1: "#54544a", r2: "#40403a", far: "#40502e", bed: "#262612",
        dust: [0.8, 1, 0.4], torch: 0, rip: 0.3, clouds: 0.85, wind: 0.9,
        fx: { rays: 0.5, bloom: 0.75, thr: 0.9, sat: 1.05, con: 1.08, vig: 0.36, tint: [1.0, 1.02, 0.93] },
      },
      rooms: [[0, 37, 8, 1.8], [14.8, 14.8, 3.6, 2.2], [-14.8, 14.8, 3.6, 2.2], [-14.8, -14.8, 3.6, 2.2], [14.8, -14.8, 3.6, 2.2]],
      halls: [[0, 31, 0, 21, 7, 0.45]].concat([0, 1, 2, 3, 4, 5, 6, 7].map((k) => { const a = (k / 8) * TAU + TAU / 16, b = ((k + 1) / 8) * TAU + TAU / 16; return [Math.sin(a) * 21, Math.cos(a) * 21, Math.sin(b) * 21, Math.cos(b) * 21, 7, 0.45]; })),
      start: [0, 35, Math.PI], ship: [-5, 39, Math.PI * 0.8, false], beacons: [[6, 34]],
      pods: [[0, 22], [-21, 0], [21, 0], [0, -21]],
      crystals: [[-15, 15, 2], [15, -15, 2], [-20, -6, 2]], rares: [], crate: null,
      groups: [], piece: null,
      steps: [{ t: "gorgo", obj: "Sconfiggi il Gorgo", say: ["Il serbatoio è pieno, ma il fango in mezzo alla palude ribolle…", "È il Gorgo, il signore del fango! Sulla gobba ha tre sacche di gas che brillano: colpisci quelle."] }],
    },
    // ---------- Zefira, the planet of the winds: islands floating in the sky, the void under them, gusts ----------
    // rooms [x, z, r, top]: the islands, each at its own height; halls [x1, z1, x2, z2, w, h1, h2]: stone bridges from one height to the other;
    // vents [x, z, tx, tz]: the wind currents that carry the astronaut from one island to another; anchors [x, z]: the sky anchors
    {
      name: "Arcipelago dei Venti", sky: true, seq: 1, seed: 503, wallH: 4, terrace: false, par: 460, gusts: true,
      pal: {
        skyTop: "#3a78c8", fog: "#c8dcf0", fogSun: "#ffe8c0", fogDen: 0.0115, sunDir: [0.5, 0.55, -0.6], sunCol: "#fff0d0", sunK: 1.1,
        skyAmb: "#a8c8f0", skyAmbK: 0.72, gndAmb: "#8a90a0", gndAmbK: 0.5, sun2: [-0.6, 0.3, 0.6],
        planet: [0.55, 0.75, -1, 0.11], plCol: "#f0d0e8", plCol2: "#fff8f0", stars: 0.0,
        g1: "#6aa84a", g2: "#5a9a44", top: "#9ac85a", r1: "#a89a8a", r2: "#7a6e66", far: "#9aa8c0", bed: "#5a5a6a",
        dust: [0.95, 1, 1], torch: 0, rip: 0, clouds: 1, wind: 1.6,
        fx: { rays: 0.8, bloom: 0.6, thr: 0.92, sat: 1.08, con: 1.04, vig: 0.26, tint: [1.0, 1.0, 1.03] },
      },
      rooms: [[0, 50, 11, 0], [-30, 26, 9, 2.5], [30, 24, 9, 1.5], [0, 0, 12, 5], [-34, -28, 9, 7], [32, -30, 9, 6], [0, -56, 10, 9], [-58, 42, 5, 4], [58, -2, 5, 5]],
      halls: [[-7, 43, -24, 31, 4, 0, 2.5], [7, 43, 24, 30, 4, 0, 1.5], [-24, 20, -9, 7, 3.5, 2.5, 5], [9, -7, 26, -24, 3.5, 5, 6], [28, -37, 7, -50, 3.5, 6, 9]],
      vents: [[28, 18, 5, 8], [9, 3, 28, 28], [-7, -5, -30, -24], [-37, -32, -4, 5], [-35, 29, -57, 42], [-60, 44, -28, 23], [34, 20, 57, -1], [60, -4, 32, 27], [5, -61, -3, 44]],
      start: [0, 48, Math.PI], ship: [5, 57, 0.4, false], beacons: [[-5, 46], [5, -5]],
      anchors: [[-34, -29], [32, -31], [0, -58]],
      crystals: [[0, 40, 3], [-30, 22, 3], [30, 28, 3], [-6, 4, 3], [6, 8, 2], [-31, -24, 3], [29, -27, 3], [4, -51, 3]],
      rares: [[-58, 41], [57, -2]], crate: [59, 1],
      groups: [
        { id: "g1", x: -30, z: 26, trig: 10, t: { ray: 2 } },
        { id: "g2", x: 30, z: 24, trig: 10, t: { puffer: 2 } },
        { id: "g3", x: 0, z: 0, trig: 11, t: { ray: 2, puffer: 1 } },
        { id: "a0", x: -34, z: -28, trig: 11, t: { puffer: 2, ray: 1 } },
        { id: "a1", x: 32, z: -30, trig: 11, t: { ray: 2, puffer: 1 } },
        { id: "a2", x: 0, z: -56, trig: 11, t: { puffer: 2, ray: 2 } },
      ],
      piece: null,
      steps: [
        { t: "beacon", b: 0, obj: "Attiva il faro", say: ["Qui ORA. Benvenuto su Zefira, il pianeta dei venti. Le isole galleggiano nel cielo, e sotto c'è solo il vuoto: occhio ai bordi!", "Attiva il faro qui vicino."] },
        { t: "reach", x: 0, z: 0, r: 11, obj: "Raggiungi l'isola centrale", say: ["Le isole sono legate da ponti di pietra e da correnti d'aria. Sali sulla bocca del vento e la corrente ti porta su un'altra isola.", "Ogni tanto arriva una raffica: ti spinge verso il bordo. Cammina controvento, o riparati dietro una roccia o un albero."] },
        { t: "beacon", b: 1, obj: "Attiva il faro dell'isola", say: ["Ecco l'isola centrale. Attiva il faro."] },
        { t: "anchors", obj: "Riaccendi le ancore del cielo", say: ["Le isole stanno andando alla deriva: tre ancore del cielo le tenevano ferme, e si sono spente.", "Le difendono i vortici dei soffioni: libera ogni ancora e riaccendila con @act. Te le segno sulla bussola."] },
        { t: "home", obj: "Torna alla navetta", say: ["Tre ancore accese: le isole stanno ferme e il vento si calma. Le celle si sono caricate con la corrente! Torna alla navetta: la bocca del vento più a sud ti riporta dritto all'isola di partenza."] },
      ],
    },
    {
      // the eye of the cyclone: one great round island where the Velara hunts, the ship on a small island to the north
      name: "Occhio del Ciclone", sky: true, seq: 2, last: true, velara: true, seed: 541, wallH: 4, terrace: false, par: 380,
      pal: {
        skyTop: "#4a5ab8", fog: "#d0c8e8", fogSun: "#ffd8b0", fogDen: 0.009, sunDir: [0.3, 0.45, -0.8], sunCol: "#ffe0c0", sunK: 1.05,
        skyAmb: "#b0b8e8", skyAmbK: 0.7, gndAmb: "#8a88a8", gndAmbK: 0.5, sun2: [-0.6, 0.3, 0.6],
        planet: [-0.5, 0.7, -1, 0.12], plCol: "#f0d0e8", plCol2: "#fff8f0", stars: 0.05,
        g1: "#6a9a5a", g2: "#5a8a4e", top: "#98b868", r1: "#a898a0", r2: "#786a76", far: "#a8a0c8", bed: "#5a5a6a",
        dust: [0.95, 0.95, 1], torch: 0, rip: 0, clouds: 1, wind: 1.9,
        fx: { rays: 0.7, bloom: 0.65, thr: 0.9, sat: 1.08, con: 1.06, vig: 0.3, tint: [1.0, 0.99, 1.04] },
      },
      rooms: [[0, 0, 24, 0], [0, 40, 7, 0]],
      halls: [[0, 34, 0, 22, 5, 0, 0]],
      vents: [], anchors: [], pillars: [[13, 0], [-13, 0], [0, 13], [0, -13]],
      start: [1.5, 36.5, Math.PI], ship: [-4, 42, Math.PI * 0.8, false], beacons: [[4.5, 39]],
      crystals: [[-10, 10, 2], [10, -10, 2], [-14, -8, 2]], rares: [], crate: null,
      groups: [], piece: null,
      steps: [{ t: "velara", obj: "Sconfiggi la Velàra", say: ["Le celle sono piene, ma qualcosa di enorme vola fra le nuvole…", "È la Velàra, la regina dei venti! Ha tre lanterne, in punta alle ali e sulla coda: colpisci quelle."] }],
    },
    // ---------- Arenia, the planet of the dunes: a sea of sand between mesas, heat by day, sandstorms, worms under the sand ----------
    // dune: ridges of sand on the walkable ground; shades [x, z]: rock umbrellas that give shade; drifts [x, z, r]: the soft dunes
    // that the wind moves around; mirrors [x, z]: the buried solar mirrors; daycycle: the sun crosses the sky (DES_DAY seconds)
    {
      name: "Mare delle Dune", dune: true, daycycle: true, sandstorm: true, seq: 1, seed: 607, wallH: 10, terrace: true, par: 460,
      pal: {
        skyTop: "#5a8ad0", fog: "#f0c890", fogSun: "#fff0c8", fogDen: 0.0105, sunDir: [0.3, 0.8, -0.5], sunCol: "#fff0d0", sunK: 1.25,
        skyAmb: "#b8c0d8", skyAmbK: 0.66, gndAmb: "#c89a6a", gndAmbK: 0.5, sun2: [-0.6, 0.2, 0.6],
        planet: [-0.5, 0.35, -1, 0.42], plCol: "#e0a070", plCol2: "#fff0d8", stars: 0,
        g1: "#e8b878", g2: "#d8a066", top: "#f0c890", r1: "#c0784a", r2: "#8a4e36", far: "#b8805a",
        dust: [1, 0.85, 0.6], torch: 0, rip: 1, clouds: 0.25, wind: 1.1,
        night: { skyTop: "#141a3a", fog: "#3a3a5a", fogSun: "#6a5a7a", sunCol: "#9aa8e0", sunK: 0.35, skyAmb: "#4a5280", gndAmb: "#3a3040" },
        fx: { rays: 0.6, bloom: 0.55, thr: 0.98, sat: 1.1, con: 1.06, vig: 0.28, tint: [1.03, 1.0, 0.95] },
      },
      rooms: [[0, 50, 12], [-30, 24, 13], [30, 20, 13], [0, -2, 15], [-36, -30, 11], [34, -32, 11], [0, -56, 11], [-56, 42, 5], [57, -6, 5]],
      halls: [[-6, 44, -24, 30, 8], [6, 44, 24, 26, 8], [-24, 16, -8, 6, 8], [24, 12, 8, 6, 8], [-8, -10, -28, -24, 8], [8, -10, 26, -26, 8], [0, -16, 0, -46, 8],
        [-40, 30, -54, 40, 3.5], [40, 14, 55, -4, 3.5]],
      start: [0, 48, Math.PI], ship: [6, 57, 0.4, false], beacons: [[-5, 45], [6, -6]],
      shades: [[-10, 38], [12, 34], [-30, 18], [-24, 30], [30, 26], [24, 14], [-8, 4], [9, -10], [-26, -22], [-40, -26], [26, -28], [38, -36], [-6, -40], [6, -52]],
      drifts: [[-16, 32, 5], [18, 30, 5.5], [-4, 6, 6], [-20, -16, 5], [18, -20, 5], [2, -32, 5.5]],
      mirrors: [[-37, -32], [35, -34], [0, -59]],
      crystals: [[0, 40, 3], [-30, 20, 3], [30, 24, 3], [-6, -4, 3], [6, 4, 2], [-34, -26, 3], [32, -28, 3], [4, -52, 3]],
      rares: [[-56, 43], [58, -7]], crate: [55, -4],
      groups: [
        { id: "g1", x: -30, z: 24, trig: 11, t: { scorp: 2 } },
        { id: "g2", x: 30, z: 20, trig: 11, t: { worm: 2 } },
        { id: "g3", x: 0, z: -2, trig: 12, t: { worm: 1, scorp: 2 } },
        { id: "m0", x: -36, z: -30, t: { worm: 2, scorp: 1 } },
        { id: "m1", x: 34, z: -32, t: { scorp: 2, worm: 1 } },
        { id: "m2", x: 0, z: -56, t: { worm: 2, scorp: 2 } },
      ],
      piece: null,
      steps: [
        { t: "beacon", b: 0, obj: "Attiva il faro", say: ["Qui ORA. Benvenuto su Arenia, il pianeta delle dune. Il salto da Zefira ha bruciato i pannelli: ci serve la luce del sole, e qui ce n'è fin troppa.", "Attiva il faro qui vicino."] },
        { t: "reach", x: 0, z: -2, r: 12, obj: "Raggiungi la conca centrale", say: ["Di giorno il sole scalda la tuta: in alto a sinistra vedi il caldo. Smaltiscilo all'ombra delle rocce a ombrello, vicino ai fari o alla navetta. Di notte si respira.", "E occhio alla sabbia che si muove: lì sotto nuotano i vermi."] },
        { t: "beacon", b: 1, obj: "Attiva il faro della conca", say: ["Ecco la conca. Attiva il faro."] },
        { t: "mirrors", obj: "Dissotterra gli specchi solari", say: ["Tre vecchi specchi solari sono sepolti nella sabbia, a sud. Dissotterrali con @act: ci vuole un po', e il rumore sveglia chi vive lì sotto.", "Resta vicino mentre scavi. Te li segno sulla bussola."] },
        { t: "home", obj: "Torna alla navetta", say: ["Tre specchi puntati sulla navetta: le celle si riempiono di sole! Torna a bordo."] },
      ],
    },
    {
      // the hollow of bones: a round basin ringed by the ribs of an ancient worm, four rock umbrellas in the middle; the ship to the north
      name: "Conca delle Ossa", dune: true, noon: true, seq: 2, last: true, divo: true, seed: 643, wallH: 10, terrace: true, par: 380,
      pal: {
        skyTop: "#5a7ac8", fog: "#f0b880", fogSun: "#ffe0b0", fogDen: 0.0095, sunDir: [0.35, 0.75, -0.55], sunCol: "#fff0d0", sunK: 1.2,
        skyAmb: "#b8b8d0", skyAmbK: 0.66, gndAmb: "#c08a5a", gndAmbK: 0.5, sun2: [-0.6, 0.2, 0.6],
        planet: [0.5, 0.4, -1, 0.5], plCol: "#e0a070", plCol2: "#fff0d8", stars: 0,
        g1: "#e4b070", g2: "#d09860", top: "#ecc088", r1: "#b86e44", r2: "#7e4630", far: "#b0784e",
        dust: [1, 0.82, 0.58], torch: 0, rip: 1, clouds: 0.2, wind: 1.3,
        fx: { rays: 0.6, bloom: 0.6, thr: 0.96, sat: 1.1, con: 1.08, vig: 0.32, tint: [1.04, 0.99, 0.94] },
      },
      rooms: [[0, 0, 24], [0, 38, 8]],
      halls: [[0, 32, 0, 20, 7]],
      start: [1.5, 36, Math.PI], ship: [-4, 41, Math.PI * 0.8, false], beacons: [[5, 38]],
      stones: [[11, 6], [-11, 6], [7, -11], [-7, -11]], shades: [],
      crystals: [[-14, 10, 2], [14, -8, 2], [-12, -14, 2]], rares: [], crate: null,
      groups: [], piece: null,
      steps: [{ t: "divo", obj: "Sconfiggi il Divoradune", say: ["Le celle sono piene, ma la sabbia della conca trema…", "È il Divoradune, il verme delle dune! Sulla schiena ha tre sacche d'ambra: colpiscile quando salta fuori dalla sabbia."] }],
    },
    // ---------- Ialina, the planet of crystal: forests of crystal under a violet dusk, gates that open with light, glass creatures ----------
    // lux: the light puzzles. Each one has a light well (src [x, z, dir]) that throws a beam, prisms [x, z, dir, solution] that
    // send the light on where they point (dir in eighths of a turn: 0 north +z, 2 east +x, 4 south, 6 west; a shot turns them by
    // one eighth), and a gate [x, z, yaw] of crystal with an eye in the middle: light on the eye for a moment and the gate opens.
    // resonance: now and then the crystals ring and shards burst out of the ground around you
    {
      name: "Foresta di Cristallo", crystal: true, resonance: true, seq: 1, seed: 701, wallH: 12, terrace: false, par: 520,
      pal: {
        skyTop: "#1a1440", fog: "#3a2a6a", fogSun: "#7a5ab0", fogDen: 0.015, sunDir: [0.4, 0.5, -0.6], sunCol: "#c8b0ff", sunK: 0.6,
        skyAmb: "#7060c0", skyAmbK: 0.58, gndAmb: "#3a6080", gndAmbK: 0.46, sun2: [-0.5, 0.2, 0.6],
        planet: [-0.45, 0.42, -1, 0.55], plCol: "#7ad8ff", plCol2: "#ffd0ff", stars: 1,
        g1: "#54548a", g2: "#40406e", top: "#6a6a9a", r1: "#5a4a8a", r2: "#2e2858", far: "#2a2252",
        dust: [0.75, 0.85, 1], torch: 0.6, rip: 0, gloss: 1, clouds: 0.15, wind: 0.3,
        fx: { rays: 0.3, bloom: 0.95, thr: 0.75, sat: 1.12, con: 1.08, vig: 0.34, tint: [0.98, 0.98, 1.05] },
      },
      rooms: [[0, 50, 12], [0, 20, 13], [-18, 22, 8], [18, 18, 7], [0, -20, 14], [16, -12, 7], [0, -56, 10], [-44, 18, 5], [44, -26, 5]],
      halls: [[0, 44, 0, 30, 7], [0, 8, 0, -8, 7], [0, -32, 0, -48, 7], [-24, 20, -40, 18, 3.2], [20, -16, 40, -24, 3.2]],
      start: [0, 48, Math.PI], ship: [6, 57, 0.4, false], beacons: [[-4, 46], [7, 28], [5, -14]],
      lux: [
        { src: [-9, 44, 2], prisms: [[8, 44, 0, 5]], gate: [0, 36, 0] },
        { src: [-20, 24, 2], prisms: [[10, 24, 0, 4], [10, 16, 2, 5], [-6, 12, 1, -1]], gate: [0, 6, 0] },
        { src: [16, -10, 6], prisms: [[-8, -10, 0, 4], [-8, -22, 7, 3], [0, -30, 2, 4], [8, -20, 6, -1]], gate: [0, -38, 0] },
      ],
      mouth: [0, -60],
      crystals: [[0, 40, 3], [-16, 26, 3], [14, 20, 3], [-6, -4, 2], [-10, -16, 3], [10, -26, 3], [18, -12, 2], [4, -54, 3]],
      rares: [[-45, 19], [45, -27]], crate: [43, -24],
      groups: [
        { id: "g1", x: 0, z: 18, trig: 10, t: { gspider: 2 } },
        { id: "g2", x: 0, z: -18, trig: 11, t: { gspider: 2, gmoth: 1 } },
        { id: "g3", x: 14, z: -12, trig: 7, t: { gmoth: 2 } },
        { id: "g4", x: 0, z: -54, trig: 9, t: { gspider: 2, gmoth: 2 } },
        { id: "g5", x: -18, z: 22, trig: 6, t: { gmoth: 1, gspider: 1 } },
      ],
      piece: null,
      steps: [
        { t: "beacon", b: 0, obj: "Attiva il faro", say: ["Qui ORA. Benvenuto su Ialina, il pianeta di cristallo. Il salto da Arenia ha incrinato la lente del motore: ci serve un cristallo puro.", "Ne sento uno grosso in fondo alla foresta. Attiva il faro qui vicino."] },
        { t: "gate", g: 0, obj: "Apri la porta di luce", say: ["La strada è chiusa da una porta di cristallo con un occhio in mezzo: si apre solo con la luce.", "Quella lampada antica manda un raggio. Il prisma lo raccoglie e lo rimanda dove punta: sparagli, o @act vicino, per girarlo finché la luce centra l'occhio della porta."] },
        { t: "beacon", b: 1, obj: "Attiva il faro della radura", say: ["Porta aperta! Avanti. Attento: qui vive qualcosa di vetro."] },
        { t: "gate", g: 1, obj: "Apri la seconda porta di luce", say: ["Un'altra porta. Stavolta i prismi sono due, più uno che non serve: segui il raggio, un prisma alla volta.", "I ragni di vetro hanno schegge sulla schiena: ogni colpo ne stacca una. E se finiscono nel raggio, il vetro si spacca."] },
        { t: "beacon", b: 2, obj: "Attiva il faro", say: ["Ancora una porta e ci siamo. Salva qui."] },
        { t: "gate", g: 2, obj: "Apri l'ultima porta di luce", say: ["L'ultima porta: tre prismi in fila, e uno in più per confonderti. La lampada è nell'ala a est."] },
        { t: "reach", x: 0, z: -59, r: 3.5, obj: "Scendi nelle caverne", say: ["Porta aperta! Il cristallo puro non è nella foresta: lo sento più giù, sotto terra.", "Laggiù c'è l'imbocco delle caverne. Scendi: ti seguo col segnale."] },
      ],
    },
    {
      // the caverns of light: under the forest, dark and low, but with one open point. In the big hall the roof is broken and
      // the sky shows through (hole: x, z, radius): the sunlight falls in a column on a lens, and that beam, bounced by the
      // prisms, opens the two gates, one after the other (blocks: crystal pillars that stop the beam)
      name: "Caverne di Luce", crystal: true, resonance: true, cave: true, seq: 2, seed: 719, wallH: 12, terrace: false, par: 460,
      hole: [0, 24, 5],
      pal: {
        skyTop: "#6a5ad0", fog: "#120c26", fogSun: "#2a1e50", fogDen: 0.026, sunDir: [0.15, 0.95, -0.2], sunCol: "#a890ff", sunK: 0.3,
        skyAmb: "#4a3a90", skyAmbK: 0.46, gndAmb: "#1a3048", gndAmbK: 0.42, sun2: [0, 0, 0],
        planet: [0.3, 0.9, -0.3, 0.35], plCol: "#7ad8ff", plCol2: "#ffd0ff", stars: 0.4,
        g1: "#4a4a7e", g2: "#363664", top: "#5e5e90", r1: "#4a3a7a", r2: "#241e4a", far: "#1a1438",
        dust: [0.75, 0.8, 1], torch: 1.1, rip: 0, gloss: 1,
        fx: { bloom: 1.0, thr: 0.7, sat: 1.12, con: 1.1, vig: 0.4, tint: [0.98, 0.97, 1.06] },
      },
      rooms: [[0, 52, 9], [0, 24, 13], [0, -8, 13], [0, -44, 10], [-24, -10, 6], [24, 30, 5], [-30, 26, 5]],
      halls: [[0, 46, 0, 34, 6], [0, 11, 0, 4, 6], [0, -20, 0, -34, 6], [-12, -9, -20, -10, 3.2], [12, 28, 21, 30, 3.2], [-12, 25, -27, 26, 3.2]],
      start: [0, 55, Math.PI], beacons: [[5, 50], [6, -17]],
      lux: [
        // the sunlight, from the lens under the hole: east, then down the hall to the first gate
        { src: [0, 24, 2], prisms: [[9, 24, 0, 4], [9, 15, 2, 6], [0, 15, 3, 4]], gate: [0, 8, 0] },
        // past the first gate the same beam goes on: a crystal pillar stands in the way, round it on the west
        { src: null, prisms: [[0, 1, 2, 6], [-9, 1, 0, 4], [-9, -16, 6, 2], [0, -16, 0, 4], [9, -6, 4, -1]], gate: [0, -27, 0], blocks: [[0, -8, 2.2]] },
      ],
      heart: [0, -47],
      crystals: [[4, 44, 3], [-8, 30, 3], [8, 18, 2], [6, -12, 3], [-24, -10, 3], [-4, -40, 3]],
      rares: [[25, 31], [-31, 27]], crate: [-25, -11],
      groups: [
        { id: "g1", x: 0, z: 26, trig: 10, t: { gspider: 2, gmoth: 1 } },
        { id: "g2", x: 0, z: -6, trig: 11, t: { gspider: 2, gmoth: 1 } },
        { id: "g3", x: -24, z: -10, trig: 6, t: { gmoth: 2 } },
        { id: "g4", x: 0, z: -42, trig: 8, t: { gspider: 3, gmoth: 1 } },
      ],
      piece: null,
      steps: [
        { t: "beacon", b: 0, obj: "Attiva il faro", say: ["Le Caverne di Luce. Qui sotto è buio: ti accendo la torcia sul casco.", "Però più avanti il soffitto è crollato: da lì entra il cielo. Attiva il faro qui vicino."] },
        { t: "gate", g: 0, obj: "Porta la luce del cielo alla porta", say: ["Guarda in alto: il punto aperto! La luce del sole cade su quella lente e diventa un raggio.", "Gira i prismi per portarla fino all'occhio della porta, in fondo alla sala."] },
        { t: "beacon", b: 1, obj: "Attiva il faro", say: ["La porta è andata, e il raggio del cielo continua oltre: lo useremo ancora. Salva qui."] },
        { t: "gate", g: 1, obj: "Apri l'ultima porta di luce", say: ["In mezzo alla sala c'è un pilastro di cristallo che ferma la luce: fagli fare il giro dal lato ovest."] },
        { t: "heart", obj: "Prendi il cristallo puro", say: ["Eccolo, il cristallo puro! Prendilo con @act."] },
      ],
    },
    {
      // the heart of the geode: a round crater ringed by giant crystals, four prisms around a light well; the ship to the north
      name: "Cuore della Geode", crystal: true, seq: 2, last: true, colosso: true, seed: 733, wallH: 14, terrace: false, par: 420,
      pal: {
        skyTop: "#1c1648", fog: "#40306e", fogSun: "#8a64c0", fogDen: 0.012, sunDir: [0.35, 0.6, -0.55], sunCol: "#d0b8ff", sunK: 0.7,
        skyAmb: "#7a68c8", skyAmbK: 0.6, gndAmb: "#3a6080", gndAmbK: 0.48, sun2: [-0.5, 0.2, 0.6],
        planet: [0.45, 0.45, -1, 0.6], plCol: "#7ad8ff", plCol2: "#ffd0ff", stars: 1,
        g1: "#5a5a90", g2: "#464676", top: "#6e6ea0", r1: "#5a4a8a", r2: "#2e2858", far: "#2a2252",
        dust: [0.8, 0.85, 1], torch: 0.5, rip: 0, gloss: 1, clouds: 0.1, wind: 0.3,
        fx: { rays: 0.35, bloom: 1.0, thr: 0.72, sat: 1.14, con: 1.08, vig: 0.36, tint: [1.0, 0.97, 1.05] },
      },
      rooms: [[0, 0, 24], [0, 38, 8]],
      halls: [[0, 32, 0, 20, 7]],
      start: [1.5, 36, Math.PI], ship: [-4, 41, Math.PI * 0.8, false], beacons: [[5, 38]],
      lux: [{ src: [0, 21, 4], prisms: [[0, 10, 4, -1], [-10, 0, 1, -1], [10, 0, 7, -1], [0, -10, 0, -1]], gate: null }],
      crystals: [[-14, 10, 2], [14, -8, 2], [-12, -14, 2]], rares: [], crate: null,
      groups: [], piece: null,
      steps: [{ t: "colosso", obj: "Sconfiggi il Colosso di Cristallo", say: ["Il motore è pronto, ma i cristalli della geode si stanno muovendo…", "È il Colosso di Cristallo! I colpi gli rimbalzano addosso: gira i prismi e mandagli contro la luce."] }],
    },
  ];
  const OWI = 5; // the open planet (the zones after it are on Nerea)
  const NEI = 6; // the first zone of Nerea
  // every planet of the adventure, in order. A new planet needs its line here: its zones (in the order of the
  // world picker; after Vesper they are played in a row, flagged seq: 1, 2… and last: true), the kit of upgrades
  // [damage, rate, health, grenades] for a start straight from one of them, the words at the end of each zone
  // (done) and the farewell when the planet is left (bye)
  const PLANETS = [
    { name: "Vesper", sub: "", col: "var(--gold)", zones: [0, 1, 2, 3, 5, 4], kit: { 0: [0, 0, 0, 0], 1: [1, 0, 1, 0], 2: [1, 0, 1, 0], 3: [1, 1, 1, 0], 5: [1, 1, 1, 0], 4: [2, 1, 2, 1] },
      bye: { h3: "MISSIONE COMPIUTA", h2: "ADDIO, VESPER", text: "La navetta si stacca dalla sabbia rossa e punta le stelle. ORA: «Rotta impostata. E grazie: da sola non ce l'avrei fatta… Un momento: il salto ha bruciato più energia del previsto. Scendo sul pianeta più vicino: Nerea, il pianeta delle maree.»" } },
    { name: "Nerea", sub: "il pianeta delle maree", col: "#7ef0ff", zones: [6, 7], kit: { 6: [1, 0, 1, 0], 7: [2, 1, 2, 1] },
      done: { 6: "Hai raccolto le tre perle di marea. ORA: «La cella è carica. Accendo i motori… ma la laguna laggiù si sta agitando.»" },
      bye: { h3: "NEREA LIBERATA", h2: "ADDIO, NEREA", text: "La navetta si alza sopra la laguna che torna calma. ORA: «Perle a bordo, motori al massimo. Il prossimo segnale viene da Brontea, un pianeta di tempeste. Reggiti forte.»" } },
    { name: "Brontea", sub: "il pianeta delle tempeste", col: "#b8a8ff", zones: [8, 9], kit: { 8: [2, 1, 2, 1], 9: [2, 2, 2, 1] },
      done: { 8: "Hai riempito le tre celle con i fulmini. ORA: «Motore carico. Però sopra di noi le nuvole girano in tondo… e ci guardano.»" },
      bye: { h3: "BRONTEA SERENA", h2: "ADDIO, BRONTEA", text: "La navetta buca le ultime nuvole e il cielo di Brontea, per la prima volta, è limpido. ORA: «Celle piene, rotta libera. Il prossimo segnale arriva da Limora, un pianeta di paludi. Dicono che l'aria laggiù non sia proprio respirabile…»" } },
    { name: "Limora", sub: "il pianeta delle paludi", col: "#b8e060", zones: [10, 11], kit: { 10: [2, 2, 2, 1], 11: [3, 2, 3, 2] },
      done: { 10: "Hai distrutto i tre bulbi del miasma e riempito il serbatoio di gas. ORA: «Si parte… anzi no. Il fango laggiù si sta muovendo.»" },
      bye: { h3: "LIMORA RESPIRA", h2: "ADDIO, LIMORA", text: "La navetta si stacca dal fango e sale sopra le nuvole verdi, che si stanno già diradando. ORA: «Serbatoio pieno, filtri nuovi. Il prossimo segnale viene dall'alto: isole che volano nel cielo, dicono. Tieniti stretto il jet-pack.»" } },
    { name: "Zefira", sub: "il pianeta dei venti", col: "#9ad8ff", zones: [12, 13], kit: { 12: [3, 2, 3, 2], 13: [3, 3, 3, 2] },
      done: { 12: "Hai riacceso le tre ancore del cielo e le celle si sono caricate col vento. ORA: «Pronta al decollo… aspetta. Lassù, fra le nuvole, si muove qualcosa di enorme.»" },
      bye: { h3: "ZEFIRA È CALMA", h2: "ADDIO, ZEFIRA", text: "La navetta si lascia portare dall'ultima corrente e sale oltre le nuvole, con le isole che diventano puntini sotto di noi. ORA: «Cinque pianeti! Però il salto ha bruciato i pannelli solari. Il segnale più vicino viene da Arenia, un pianeta di dune: lì il sole non manca di sicuro.»" } },
    { name: "Arenia", sub: "il pianeta delle dune", col: "#ffc070", zones: [14, 15], kit: { 14: [3, 3, 3, 2], 15: [3, 3, 3, 2] },
      done: { 14: "Hai dissotterrato i tre specchi solari e le celle si sono riempite di sole. ORA: «Motori pronti… Senti anche tu? La sabbia della conca laggiù sta tremando.»" },
      bye: { h3: "ARENIA TACE", h2: "ADDIO, ARENIA", text: "La navetta si alza in un vortice di sabbia dorata, e sotto di noi le dune tornano ferme. ORA: «Sei pianeti! Celle piene di sole. Però la lente del motore si è incrinata. Il segnale più vicino brilla come il vetro: Ialina, un pianeta di cristallo.»" } },
    { name: "Ialina", sub: "il pianeta di cristallo", col: "#c8a0ff", zones: [16, 17, 18], kit: { 16: [3, 3, 3, 2], 17: [3, 3, 3, 2], 18: [3, 3, 3, 3] },
      done: { 16: "Hai aperto le tre porte di luce della foresta. ORA: «Il cristallo puro è sotto di noi, nelle caverne. Accendo la torcia del casco.»", 17: "Hai preso il cristallo puro: la lente del motore brilla come nuova. ORA: «Ti vengo a prendere con la navetta nel cratere della geode… Aspetta. Laggiù i cristalli si stanno alzando in piedi.»" },
      bye: { h3: "IALINA BRILLA", h2: "ADDIO, IALINA", text: "La navetta sale fra mille riflessi viola, e la geode sotto di noi si accende come una lanterna. ORA: «Sette pianeti! Lente nuova, motore che canta. Adesso possiamo tornare a casa, su Vesper. E poi… le boe del Pellicano dicevano: chi trova questa boa, ci segua.»" } },
  ];
  // ---------- the secret zones: a reason to go back to the planets already won ----------
  // once the boss of a planet is down, the journey menu of the ship opens its secret zone: the lair of the boss at a
  // darker hour, two grottoes beside the landing with guardians and treasure, then the boss again, stronger
  // (SECRET_K: more health, harder hits, more guardians, a quicker step). Each one is built from the boss zone (src)
  // and added after the other zones, so the saves of before still point at the same zones.
  const SECRET_K = { ehp: 1.6, edmg: 1.3, count: 1.2, spd: 1.18 };
  const SECRET = [
    { src: 4, name: "Nido Profondo", boss: "la Madre Antica", f: true, bar: "LA MADRE ANTICA", foes: [{ swarm: 3, spit: 2 }, { armor: 2, fly: 2 }],
      pal: { skyTop: "#0a0414", fog: "#4a1a30", fogSun: "#c0503a", sunCol: "#ff6a4a", sunK: 0.7, skyAmb: "#5a2a6a", stars: 1 },
      intro: ["Il Cratere, di notte, è un altro posto. ORA: «Sento uno sciame sotto la sabbia: più vecchio, e più grosso, di quello che abbiamo battuto.»", "«Ai lati dell'approdo ci sono due grotte, e qualcosa le sorveglia. Comincia da quella a ovest.»"],
      fight: ["La sabbia dell'arena si gonfia… È la Madre Antica, la madre della Madre!", "Ha le stesse sacche luminose, ma colpisce più forte e si muove più in fretta. Non restare fermo."],
      bye: "La Madre Antica si spegne sotto la sabbia, e il Cratere resta zitto. ORA: «Adesso lo sciame di Vesper non ha più una regina. Torniamo alla base: questa la raccontiamo a tutti.»" },
    { src: 7, name: "Abisso delle Maree", boss: "il Leviatano Abissale", bar: "IL LEVIATANO ABISSALE", foes: [{ crab: 3, eel: 1 }, { crab: 2, jelly: 2, eel: 1 }],
      pal: { skyTop: "#0a0a2a", fog: "#4a4a80", fogSun: "#a080c0", sunCol: "#b0a8ff", sunK: 0.6, skyAmb: "#6a68b0", stars: 0.9 },
      intro: ["La laguna, sotto la luna, è nera come l'inchiostro. ORA: «Il Leviatano che abbiamo battuto era giovane. Qualcosa di più vecchio respira laggiù.»", "«Sulle due isole accanto alla spiaggia ci sono dei guardiani. Prima quella a ovest.»"],
      fight: ["L'acqua si alza in un'onda sola… È il Leviatano Abissale!", "Le branchie brillano ancora sul collo, ma ogni colpo pesa il doppio: tieniti lontano dall'acqua alta."],
      bye: "Il Leviatano Abissale affonda piano, e la laguna torna a specchiare la luna. ORA: «Nerea adesso è davvero tranquilla. Riportiamo a casa le perle e la storia.»" },
    { src: 9, name: "Occhio Nero", boss: "il Nembo Nero", bar: "IL NEMBO NERO", foes: [{ spark: 3, beetle: 2 }, { beetle: 3, spark: 2 }],
      pal: { skyTop: "#06060f", fog: "#2a2440", fogSun: "#6a4a8a", sunCol: "#a08aff", sunK: 0.6, skyAmb: "#4a4070", stars: 0.4 },
      intro: ["Il cielo sopra il ciclone è nero, senza una stella. ORA: «Il Nembo ha lasciato un fratello maggiore. Lo sento crepitare dietro le nuvole.»", "«Accanto all'approdo ci sono due grotte di ferro sorvegliate. Ripuliscile, a cominciare da ovest.»"],
      fight: ["Le nuvole si stringono in un pugno… È il Nembo Nero!", "Funziona come prima: un parafulmine acceso gli rimanda il fulmine e scopre i nuclei. Ma i nuclei reggono di più, e la tempesta è più fitta."],
      bye: "Il Nembo Nero si strappa in mille brandelli, e per la prima volta sopra Brontea si vedono le stelle. ORA: «Bellissimo. Ora però torniamo a casa, prima che cambi idea.»" },
    { src: 11, name: "Fango Antico", boss: "il Gorgo Antico", bar: "IL GORGO ANTICO", foes: [{ toad: 3, plant: 2 }, { plant: 3, toad: 2 }],
      pal: { skyTop: "#0a140a", fog: "#3a4a2a", fogSun: "#8a9a40", sunCol: "#c8d080", sunK: 0.6, skyAmb: "#4a5a3a", stars: 0.6 },
      intro: ["Il fango ribolle più forte di prima. ORA: «Il Gorgo che abbiamo battuto era solo il figlio. Il padre dorme qui sotto da secoli.»", "«Due isolotti accanto all'approdo, con dei guardiani. Comincia da ovest; ho messo una sacca d'aria su ciascuno.»"],
      fight: ["Il fango si apre in una bocca enorme… È il Gorgo Antico!", "Le tre sacche di gas sono sulla gobba come prima, ma la lingua arriva prima e fa più male."],
      bye: "Il Gorgo Antico sprofonda per sempre, e il fango si fa liscio come uno stagno. ORA: «Limora respira meglio di noi, adesso. Torniamo alla base a lavarci la tuta.»" },
    { src: 13, name: "Cielo Spezzato", boss: "la Velàra della Tempesta", f: true, bar: "LA VELÀRA DELLA TEMPESTA", foes: [{ ray: 3, puffer: 1 }, { puffer: 3, ray: 2 }],
      pal: { skyTop: "#1a1030", fog: "#6a5080", fogSun: "#ff9a70", sunCol: "#ffa080", sunK: 0.75, skyAmb: "#7a6aa0", stars: 0.5 },
      intro: ["Il tramonto, quassù, ha il colore di un livido. ORA: «Fra le nuvole vola qualcosa di più grande della Velàra. Le ali fanno vento fin qui.»", "«Due isole accanto all'approdo, sorvegliate. Prima quella a ovest, e attento al vuoto.»"],
      fight: ["Un'ombra copre il sole… È la Velàra della Tempesta!", "Le lanterne sono ancora in punta alle ali e sulla coda, ma vola più svelta e picchia più forte."],
      bye: "La Velàra della Tempesta si lascia cadere fra le nuvole, e il vento di Zefira si fa una brezza. ORA: «Mai visto un cielo così calmo. Andiamo a casa, finché dura.»" },
    { src: 15, name: "Conca d'Ombra", boss: "il Divoradune Nero", bar: "IL DIVORADUNE NERO", foes: [{ scorp: 3, worm: 1 }, { worm: 2, scorp: 2 }],
      pal: { skyTop: "#140a06", fog: "#6a3a20", fogSun: "#ff7a30", sunCol: "#ff8a40", sunK: 0.8, skyAmb: "#7a4a3a", stars: 0.7 },
      intro: ["Una luna copre metà del sole e la conca è color rame. ORA: «Il Divoradune aveva una madre. È lunga il doppio, e ha fame.»", "«Due grotte accanto all'approdo, con dei guardiani e un po' d'ombra. Comincia da ovest.»"],
      fight: ["La sabbia della conca si mette a girare… È il Divoradune Nero!", "Le sacche d'ambra sono sulla schiena come prima, ma salta più spesso e morde più forte."],
      bye: "Il Divoradune Nero si arrotola sotto la sabbia e non si muove più. ORA: «Arenia adesso è solo sabbia e sole. Torniamo alla base: ho bisogno di ombra.»" },
    { src: 18, name: "Geode Oscura", boss: "il Colosso d'Ombra", bar: "IL COLOSSO D'OMBRA", foes: [{ gspider: 3, gmoth: 1 }, { gmoth: 3, gspider: 2 }],
      pal: { skyTop: "#08041a", fog: "#3a2060", fogSun: "#a060ff", sunCol: "#c090ff", sunK: 0.6, skyAmb: "#5a3a8a", stars: 1 },
      intro: ["La geode, al buio, brilla solo dove la tocca la luce. ORA: «I cristalli si sono rimessi in piedi, e questa volta sono neri.»", "«Due grotte accanto all'approdo, sorvegliate da ragni e falene di vetro. Comincia da ovest.»"],
      fight: ["Il cratere trema… È il Colosso d'Ombra!", "La luce dei prismi lo apre ancora, ma ha più piastre da rompere e cammina più svelto."],
      bye: "Il Colosso d'Ombra va in pezzi, e ogni pezzo si accende di viola. ORA: «Sette echi, uno per mondo… se li hai presi tutti. Torniamo a casa.»" },
  ];
  // the secret zone of a planet: the boss zone, darker, with two grottoes west and east of the landing room
  function secretZone(k, S) {
    const b = ZONES[S.src], Z2 = structuredClone(b);
    // the landing room: the one where the zone starts
    const e = b.rooms.reduce((a, r) => (Math.hypot(r[0] - b.start[0], r[1] - b.start[1]) < Math.hypot(a[0] - b.start[0], a[1] - b.start[1]) ? r : a)), ex = e[0], ez = e[1], er = e[2];
    const top = e[3] || 0, hh = b.sea ? 0.5 : 0, gx = 31, gr = 9;
    Object.assign(Z2, { name: S.name, secret: k, src: S.src, seed: b.seed + 900, par: b.par + 120 });
    Object.assign(Z2.pal, S.pal); Z2.pal.fx = Object.assign({}, b.pal.fx, { vig: (b.pal.fx.vig || 0.3) + 0.08 });
    for (const s of [-1, 1]) {
      Z2.rooms.push([ex + s * gx, ez, gr, top]);
      Z2.halls.push([ex + s * (er - 1.5), ez, ex + s * (gx - gr + 1.5), ez, 5.5, hh, hh]);
    }
    Z2.groups = [{ id: "e1", x: ex - gx, z: ez, t: S.foes[0] }, { id: "e2", x: ex + gx, z: ez, t: S.foes[1] }];
    Z2.crystals = b.crystals.concat([[ex - gx + 3, ez - 4, 3], [ex + gx - 3, ez + 4, 3]]);
    Z2.rares = [[ex - gx - 5, ez + 3], [ex + gx + 5, ez - 3]]; Z2.crate = [ex - gx - 4, ez - 4];
    if (b.pods) Z2.pods = b.pods.concat([[ex - gx, ez + 5], [ex + gx, ez - 5]]); // Limora: air for the mask
    if (b.shelters) Z2.shelters = b.shelters.concat([[ex - gx, ez - 5, 0], [ex + gx, ez + 5, 0]]); // Brontea: canopies from the lightning
    if (b.dune) Z2.shades = (b.shades || []).concat([[ex - gx + 1, ez + 4], [ex + gx - 1, ez - 4]]); // Arenia: shade
    const fight = b.steps[b.steps.length - 1];
    Z2.steps = [
      { t: "kill", g: "e1", obj: "Sconfiggi i guardiani della grotta a ovest", say: S.intro },
      { t: "kill", g: "e2", obj: "Sconfiggi i guardiani della grotta a est", say: ["Una grotta ripulita. Ora quella a est, dall'altra parte dell'approdo."] },
      { t: "reach", x: ex, z: ez - er - (b.sea ? 6 : 10), r: 5, obj: "Entra nell'arena", say: ["Le grotte sono libere. Senti? Nell'arena qualcosa si è svegliato. Entra, quando sei pronto."] },
      { t: fight.t, obj: "Sconfiggi " + S.boss, say: S.fight },
    ];
    return Z2;
  }
  SECRET.forEach((S, k) => { S.z = ZONES.length; ZONES.push(secretZone(k, S)); });
  // ---------- the end of the journey: Astrea, the lighthouse of the keepers (see 30d-faro.js) ----------
  // the route of the stars ends on Astrea, a small moon where the keepers (the builders of the ruins of Vesper) raised a
  // lighthouse with a lens for each of the seven worlds. The lifeboat of the Pellicano landed there and the broken
  // lighthouse shut its four people inside. It opens once the bosses of all seven planets are down. Two zones, played in
  // a row like a planet: the plain of the lenses (light the seven lenses again, each one calls the echoes of its world)
  // and the top of the lighthouse (the Heart of the Lighthouse). They come after the secret zones, so the saves of
  // before still point at the same zones.
  const AST_LENS = [ // the seven lenses: the world each one looks at, its colour, and the echoes it calls when it lights up
    { pl: 0, col: [1, 0.72, 0.42], t: { swarm: 3, spit: 1 } }, { pl: 1, col: [0.45, 0.95, 1], t: { crab: 3, jelly: 1 } },
    { pl: 2, col: [0.7, 0.64, 1], t: { spark: 3, beetle: 1 } }, { pl: 3, col: [0.72, 0.9, 0.35], t: { toad: 2, plant: 1 } },
    { pl: 4, col: [0.62, 0.86, 1], t: { ray: 2, puffer: 1 } }, { pl: 5, col: [1, 0.76, 0.4], t: { scorp: 2, worm: 1 } },
    { pl: 6, col: [0.82, 0.62, 1], t: { gspider: 2, gmoth: 1 } },
  ];
  const AST_R = 30, astLensAt = (k) => { const a = ((k + 0.5) / 7) * TAU; return [Math.sin(a) * AST_R, Math.cos(a) * AST_R]; };
  const AST_PAL = {
    skyTop: "#05061a", fog: "#3a3a6a", fogSun: "#b8a0e0", fogDen: 0.0095, sunDir: [-0.35, 0.5, -0.7], sunCol: "#e8e0ff", sunK: 0.85,
    skyAmb: "#6a6aa8", skyAmbK: 0.6, gndAmb: "#5a5068", gndAmbK: 0.45, sun2: [0.5, 0.2, 0.7],
    planet: [0.3, 0.32, -1, 0.75], plCol: "#c86a48", plCol2: "#ffd0a0", stars: 1,
    g1: "#a8a4c0", g2: "#8e8aaa", top: "#c4c0d8", r1: "#6e6a8a", r2: "#4a4664", far: "#3e3a5a",
    dust: [0.85, 0.85, 1], torch: 0.3, rip: 0, clouds: 0, wind: 0.15,
    fx: { rays: 0.4, bloom: 0.9, thr: 0.8, sat: 1.08, con: 1.06, vig: 0.32, tint: [1.0, 0.98, 1.04] },
  };
  const AST_Z = [ZONES.length, ZONES.length + 1];
  {
    const L = AST_LENS.map((q, k) => astLensAt(k));
    const halls = [[0, 52, 0, 26, 7], [0, 52, -32, 44, 6], [0, 27, 0, 7, 7]];
    for (let k = 0; k < 7; k++) { const a = L[k], b = L[(k + 1) % 7]; halls.push([a[0], a[1], b[0], b[1], 7]); }
    ZONES.push({
      // the plain of the lenses: the lighthouse in the middle, the seven lenses on a ring around it, the lifeboat to the west of the landing
      name: "Piana delle Lenti", faro: 1, finale: true, seq: 1, seed: 811, wallH: 11, terrace: false, par: 480, pal: AST_PAL,
      rooms: [[0, 54, 12], [-33, 45, 9], [0, 0, 13]].concat(L.map((p) => [p[0], p[1], 8])),
      halls, start: [0, 50, Math.PI], ship: [7, 59, 0.6, false], beacons: [[-5, 49], [0, 22]],
      crystals: [[-3, 38, 3], [-26, 40, 2], L[1].concat([3]), L[3].concat([3]), L[5].concat([2]), [8, 12, 2], [-8, 12, 2]],
      rares: [[-40, 50], [L[3][0] * 1.17, L[3][1] * 1.17]], crate: [L[4][0] * 1.15, L[4][1] * 1.15],
      groups: [{ id: "g1", x: -30, z: 42, trig: 12, t: { swarm: 2, gmoth: 1, scorp: 1 } }].concat(AST_LENS.map((q, k) => ({ id: "L" + k, x: L[k][0], z: L[k][1], t: q.t }))),
      lenses: L, piece: null,
      steps: [
        { t: "reach", x: -31, z: 44, r: 8, obj: "Raggiungi la scialuppa del Pellicano", say: ["Astrea. Niente vento e niente rumori: c'è solo il faro dei custodi, alto come una montagna.", "La scialuppa del Pellicano è atterrata qui vicino, a ovest. Andiamo a vedere."] },
        { t: "kill", g: "g1", obj: "Scaccia le eco dalla scialuppa", say: ["Ma quelli… sono sciamini? E un ragno di vetro, e uno scorpione delle dune. Qui non dovrebbero esserci!", "Sono eco: il faro ricorda le creature di ogni mondo che illumina, e ne fa delle copie di luce. Scacciale."] },
        { t: "lenses", obj: "Riaccendi le sette lenti", say: ["Registro della scialuppa, il capitano Dario Conti: «Il faro si è acceso appena siamo scesi, e ci ha chiusi dentro. Le sue sette lenti si stanno spegnendo una a una…»", "Sette lenti, una per ogni mondo della rotta. Riaccendile con @act e resta vicino finché si caricano: ogni lente richiamerà le eco del suo mondo."] },
        { t: "reach", x: 0, z: 10, r: 3.5, obj: "Entra nel faro", say: ["Sette su sette! Il faro si è svegliato del tutto, e la sua porta si è aperta.", "Il capitano risponde alla radio: sono vivi, in cima al faro. Entra: io ti raggiungo lassù con la navetta."] },
      ],
    });
    ZONES.push({
      // the top of the lighthouse: a round terrace open to the stars, seven low pillars, the Heart in the middle; the ship to the south
      name: "Cima del Faro", faro: 2, finale: true, seq: 2, last: true, seed: 823, wallH: 16, terrace: false, par: 480, pal: Object.assign({}, AST_PAL, { fogDen: 0.008, skyTop: "#03031a", sunK: 0.7 }),
      rooms: [[0, 0, 24], [0, 38, 8]], halls: [[0, 32, 0, 20, 7]],
      start: [1.5, 36, Math.PI], ship: [-4, 41, Math.PI * 0.8, false], beacons: [[5, 38]],
      faroPil: AST_LENS.map((q, k) => { const a = ((k + 0.5) / 7) * TAU; return [Math.sin(a) * 15.5, Math.cos(a) * 15.5]; }),
      crystals: [[-14, 12, 2], [14, -8, 2], [-12, -14, 2], [10, 16, 2]], rares: [], crate: null, groups: [], piece: null,
      steps: [{ t: "faro", obj: "Ferma il Cuore del Faro", say: ["La cima del faro. E lassù, sopra di noi… quella luce non è una lampada. È viva.", "È il Cuore del Faro, il guardiano dei custodi! Le sette lenti che gli girano intorno lo proteggono: rompile. E stai lontano dal suo raggio, o dietro un pilastro."] }],
    });
  }
  // ---------- the Arena of the Echoes (see 30e-arena.js) ----------
  // a ring of the keepers on a small moon of Vesper: lit up, it remembers the creatures of the worlds already reached and
  // sends their echoes in rounds without end. A round floor with eight low pillars for cover, the ship in a small room to
  // the south. It opens in the journey menu once the Mother of the Swarm is down, and comes after Astrea, so the saves of
  // before still point at the same zones.
  const AR_R = 24, AR_Z = ZONES.length;
  ZONES.push({
    name: "Arena delle Eco", arena: true, seed: 907, wallH: 12, terrace: false, par: 0,
    pal: Object.assign({}, AST_PAL, { skyTop: "#12061a", fog: "#5a2c48", fogSun: "#ff8a5a", fogDen: 0.009, sunCol: "#ffc090", sunK: 0.8, skyAmb: "#7a4a78", planet: [0.4, 0.28, -1, 0.9], plCol: "#3a8ac8", plCol2: "#a8e0ff",
      g1: "#b8a48e", g2: "#9a8674", top: "#d0bea4", r1: "#7a6458", r2: "#54443e", far: "#4a3640", fx: Object.assign({}, AST_PAL.fx, { tint: [1.04, 0.98, 0.98], vig: 0.36 }) }),
    rooms: [[0, 0, AR_R], [0, 38, 8]], halls: [[0, 32, 0, 20, 7]],
    start: [1.5, 36, Math.PI], ship: [-4, 41, Math.PI * 0.8, false], beacons: [],
    arPil: [0, 1, 2, 3, 4, 5, 6, 7].map((k) => { const a = ((k + 0.5) / 8) * TAU; return [Math.sin(a) * 13.5, Math.cos(a) * 13.5]; }),
    crystals: [], rares: [], crate: null, groups: [], piece: null,
    steps: [{ t: "arena", obj: "Entra nell'arena", say: ["L'Arena delle Eco. ORA: «I custodi l'hanno costruita per allenarsi: quando entri, l'anello ricorda le creature dei mondi che abbiamo visto e ne fa delle eco di luce.»", "«Arrivano a ondate, sempre di più. Fra un round e l'altro ti preparo un dono. Quando sei stanco, torna alla navetta.»"] }],
  });
  // the Arena in the lists that want a planet
  const AR_PL = { name: "Arena delle Eco", sub: "le ondate di eco", col: "#ff9a6a", zones: [AR_Z], kit: {}, done: {} };
  // Astrea in the lists that want a planet (the tally, the title of the zone): it is not one of the seven
  const AST_PL = { name: "Astrea", sub: "il faro delle stelle", col: "#ffe6a0", zones: AST_Z, kit: {},
    done: { [AST_Z[0]]: "Le sette lenti brillano di nuovo, e la porta del faro è aperta. ORA: «Il capitano dice che lassù il Cuore del Faro si è svegliato. Sbrigati: ti aspetto in cima.»" } };
  const astOpen = () => [0, 1, 2, 3, 4, 5, 6].every((k) => (OW.tro || []).includes("boss" + k)); // the route opens after the seven bosses
  const astWon = () => !!OW.fin;
  // the planet of a zone (the secret zones and Astrea too)
  const planetOf = (z) => PLANETS.find((pl) => pl.zones.includes(z)) || (ZONES[z] && (ZONES[z].finale ? AST_PL : ZONES[z].arena ? AR_PL : PLANETS[ZONES[z].secret]));
  // the secret zones open after the boss of their planet (Vesper's also with the Crater done, for the saves of before)
  const secretOpen = (k) => (OW.tro || []).includes("boss" + k) || (k === 0 && (OW.done || []).includes(4));
  const secretWon = (k) => (OW.tro || []).includes("eco" + k);
  const bossBar = (name) => (Z.secret !== undefined ? SECRET[Z.secret].bar : name); // the name over the boss bar
  // the biomes of the open planet: each borrows the look (rocks, plants, colours) of a mission zone
  const BIO = [{ z: 0, x: 0, zz: 0, r: 100 }, { z: 1, x: -112, zz: 38, r: 72 }, { z: 2, x: 18, zz: -124, r: 72 }, { z: 3, x: 110, zz: 72, r: 72 }, { z: 4, x: 112, zz: -98, r: 64 }];
  const BW = [0, 0, 0, 0, 0];
  function bioW(x, z, out = BW) {
    let t = 0;
    for (let k = 0; k < 5; k++) {
      const b = BIO[k], d = Math.hypot(x - b.x, z - b.zz) / b.r, j = 0.75 + 0.5 * fbm(x * 0.025, z * 0.025, 300 + k * 17);
      out[k] = Math.exp(-d * d * 2.2) * j + (k === 0 ? 0.04 : 0); t += out[k];
    }
    for (let k = 0; k < 5; k++) out[k] /= t;
    return out;
  }
  function bioAt(x, z) { bioW(x, z); let bk = 0; for (let k = 1; k < 5; k++) if (BW[k] > BW[bk]) bk = k; return bk; }

