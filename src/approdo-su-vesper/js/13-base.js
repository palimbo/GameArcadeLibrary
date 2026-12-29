  // ---------- the base: what can be built on the open planet (modelled in Blender, see tools/vesper-modelli/base.py) ----------
  // en: energy made, use: energy needed, bench: needs a workbench first, grid: 2 for the pieces that tile
  const BLD = [
    { id: "floor", camp: true, name: "Pavimento", m: "b_floor", cost: { fe: 2 }, r: 0, grid: 2, desc: "un pezzo di pavimento di 2 × 2 metri" },
    { id: "wall", camp: true, name: "Muro", m: "b_wall", cost: { fe: 3 }, r: 0.45, grid: 2, edge: true, desc: "si allinea ai pavimenti" },
    { id: "door", camp: true, name: "Porta", m: "b_door", cost: { fe: 3, cu: 1 }, r: 0.45, grid: 2, edge: true, deco: true, desc: "come un muro, ma si apre quando arrivi tu: lo sciame resta fuori" },
    { id: "lamp", camp: true, name: "Lampione", m: "b_lamp", cost: { fe: 1, cu: 1 }, r: 0.3, desc: "fa luce di notte" },
    { id: "solar", name: "Pannello solare", m: "b_solar", cost: { fe: 2, qz: 2 }, r: 0.6, en: 2, day: true, desc: "+2 energia, solo di giorno" },
    { id: "gen", name: "Generatore", m: "b_gen", cost: { fe: 4, cu: 2, am: 1 }, r: 0.9, en: 4, desc: "+4 energia, giorno e notte" },
    { id: "store", name: "Deposito", m: "b_store", cost: { fe: 6 }, r: 1.0, desc: "lo zaino tiene 20 unità in più di ogni minerale; e una granata in più, anche nelle missioni" },
    { id: "bench", camp: true, name: "Banco di lavoro", m: "b_bench", cost: { fe: 4, cu: 2 }, r: 0.95, desc: "sblocca estrattore, serra, torrette, radar, teletrasporto, officina e garage; i potenziamenti ai fari costano meno", descC: "sblocca le torrette del campo" },
    { id: "refin", name: "Raffineria", m: "b_refin", cost: { fe: 5, cu: 3 }, r: 1.0, use: 2, desc: "ogni 15 secondi cambia 3 minerali in un cristallo ◆ (2 energia)" },
    { id: "extr", name: "Estrattore", m: "b_extr", cost: { fe: 4, cu: 2, ti: 1 }, r: 0.8, use: 2, bench: true, vein: true, desc: "posalo accanto a una vena: estrae da solo (2 energia)" },
    { id: "green", name: "Serra", m: "b_green", cost: { fe: 3, ic: 3, qz: 2 }, r: 1.35, use: 1, bench: true, desc: "qui vicino ricarica ossigeno e salute; +10 di salute massima, anche nelle missioni (1 energia)" },
    { id: "turret", camp: true, name: "Torretta", m: "b_turret", cost: { fe: 5, cu: 2, ti: 1 }, r: 0.8, use: 1, bench: true, desc: "spara allo sciame che si avvicina (1 energia)" },
    { id: "radar", name: "Radar", m: "b_radar", cost: { fe: 3, cu: 2, qz: 2 }, r: 0.7, use: 1, bench: true, desc: "segna sulla bussola le vene vicine, e nelle missioni i segreti (1 energia)" },
    { id: "tele", name: "Teletrasporto", m: "b_tele", cost: { fe: 4, ti: 2, am: 2 }, r: 1.3, bench: true, desc: "si viaggia in un attimo fra i teletrasporti e la navetta" },
    { id: "roof", name: "Solaio", m: "b_roof", cost: { fe: 4, ti: 1 }, r: 0, grid: 2, flat: true, desc: "un piano di 2 × 2 metri in alto, sopra i muri: ci si sale con la scala, e lassù si posano torrette, lampioni e arredo" },
    { id: "stairs", name: "Scala", m: "b_stairs", cost: { fe: 3 }, r: 0.9, grid: 2, flat: true, desc: "sale al solaio: mettila accanto, rivolta verso di lui (R per girarla)" },
    { id: "batt", camp: true, name: "Batteria", m: "b_batt", cost: { fe: 3, cu: 3, qz: 1 }, r: 0.8, desc: "di giorno si carica con l'energia che avanza; di notte, o quando l'energia non basta, ne dà fino a 3" },
    { id: "pen", name: "Stalla", m: "b_pen", cost: { fe: 4, ic: 2, qz: 1 }, r: 1.3, desc: "tre brucatori vengono a viverci; scavando col muso, ognuno trova un minerale al minuto" },
    { id: "trap", camp: true, name: "Trappola elettrica", m: "b_trap", cost: { fe: 2, cu: 2 }, r: 1.0, flat: true, use: 1, desc: "chi dello sciame ci passa sopra prende la scossa e resta stordito; si ricarica in 5 secondi (1 energia)" },
    { id: "frost", camp: true, name: "Torretta a gelo", m: "b_frost", cost: { fe: 4, ic: 4, qz: 2 }, r: 0.8, use: 1, bench: true, desc: "rallenta lo sciame qui attorno e lo colpisce piano (1 energia)" },
    { id: "laser", camp: true, name: "Torretta laser", m: "b_laser", cost: { fe: 4, cu: 3, ti: 2 }, r: 0.85, use: 2, bench: true, desc: "un raggio continuo che brucia un nemico alla volta, anche da lontano (2 energia)" },
    { id: "shop", name: "Officina della navetta", m: "b_shop", cost: { fe: 6, cu: 3, ti: 1 }, r: 1.4, bench: true, one: true, desc: "una sola, vicino alla navetta: monta sulla navetta i pezzi recuperati, e alla navetta ti ripara anche la tuta (salute)" },
    { id: "bruno", name: "Officina di Bruno", m: "b_bruno", cost: { fe: 6, cu: 4, qz: 2 }, r: 1.4, one: true, crew: "bruno", desc: "Bruno ci lavora: ricicla i minerali che avanzano, ti rende tutto quello che smonti e migliora blaster e tuta" },
    // the posts of the four of the lifeboat (19e), once they live at the base after Astrea
    { id: "cmd", name: "Posto di comando", m: "b_cmd", cost: { fe: 6, cu: 4, qz: 2 }, r: 1.2, one: true, crew: "dario", desc: "Dario coordina la difesa: torrette, trappole e laser fanno il 20% di danni in più, e ti avvisa prima di ogni incursione" },
    { id: "maps", name: "Sala delle mappe", m: "b_maps", cost: { fe: 4, cu: 2, qz: 4 }, r: 1.1, one: true, crew: "livia", desc: "una volta al giorno Livia ti segna sulla mappa un posto da vedere: un santuario, un nido dello sciame o una vena rara" },
    { id: "lab", name: "Laboratorio di Irene", m: "b_lab", cost: { fe: 4, ic: 4, qz: 3 }, r: 1.2, one: true, crew: "irene", desc: "i brucatori della stalla scavano il doppio, e una volta al giorno Irene ti dà 2 di titanio o d'ambra dai suoi studi" },
    { id: "cook", name: "Cucina di Nico", m: "b_cook", cost: { fe: 5, cu: 2, ic: 3 }, r: 1.1, one: true, crew: "nico", desc: "una volta al giorno Nico ti cucina un piatto che dura fino a domani: più salute, più danni o più ossigeno" },
    { id: "garage", name: "Garage e rover", m: "b_garage", cost: { fe: 8, cu: 4, ti: 2 }, r: 2.0, bench: true, one: true, desc: "un rover a sei ruote per girare Vesper in fretta: dentro l'ossigeno non cala, e chi dello sciame gli finisce davanti si fa male" },
    // the camps on the other planets: their own pieces, paid in crystals
    { id: "stilt", only: "nerea", name: "Palafitta", m: "b_stilt", cost: { cr: 6 }, r: 1.5, flat: true, deck: true, desc: "una casetta sui pali: ci sali e resti all'asciutto anche con l'alta marea, e lì la salute torna piano" },
    { id: "tide", only: "nerea", name: "Pompa delle maree", m: "b_tide", cost: { cr: 6 }, r: 0.8, en: 3, desc: "+3 energia, dal su e giù della marea" },
    { id: "canopy", only: "brontea", name: "Tettoia", m: "b_canopy", cost: { cr: 5 }, r: 2.1, flat: true, desc: "un riparo di metallo: sotto non ti colpiscono i fulmini" },
    { id: "brod", only: "brontea", name: "Parafulmine del campo", m: "b_brod", cost: { cr: 6 }, r: 0.5, en: 3, desc: "attira i fulmini che cadono qui attorno (9 metri) e ne fa +3 energia" },
    { id: "filter", only: "limora", name: "Filtro dell'aria", m: "b_filter", cost: { cr: 5 }, r: 0.8, use: 1, desc: "qui vicino la maschera si ricarica (1 energia)" },
    { id: "still", only: "limora", name: "Distillatore di gas", m: "b_still", cost: { cr: 6 }, r: 0.85, en: 3, desc: "+3 energia, bruciando il gas delle paludi" },
    { id: "wanchor", only: "zefira", name: "Ancora del vento", m: "b_wanchor", cost: { cr: 5 }, r: 0.7, desc: "qui attorno (8 metri) le raffiche non ti spingono" },
    { id: "wind", only: "zefira", name: "Turbina del vento", m: "b_wind", cost: { cr: 6 }, r: 0.55, en: 3, desc: "+3 energia, dal vento che qui non manca mai" },
    { id: "tent", only: "arenia", name: "Tenda d'ombra", m: "b_tent", cost: { cr: 5 }, r: 1.9, flat: true, desc: "un telo teso sui pali: sotto (3 metri) c'è ombra e il caldo passa" },
    { id: "smirror", only: "arenia", name: "Specchio solare", m: "b_smirror", cost: { cr: 6 }, r: 0.9, en: 3, desc: "+3 energia, dal sole del deserto che qui non manca mai" },
    { id: "damper", only: "ialina", name: "Smorzatore", m: "b_damper", cost: { cr: 5 }, r: 0.7, desc: "un diapason che tiene quieti i cristalli: qui attorno (8 metri) la risonanza non fa scoppiare schegge" },
    { id: "clamp", only: "ialina", name: "Lanterna di cristallo", m: "b_clamp", cost: { cr: 6 }, r: 0.55, en: 3, desc: "+3 energia, dalla luce dei cristalli che qui non si spegne mai" },
    { id: "flag", camp: true, name: "Bandiera", m: "b_flag", cost: { fe: 1 }, r: 0.2, deco: true, desc: "per segnare un posto" },
    { id: "bed", name: "Branda", m: "b_bed", cost: { fe: 3, cu: 1 }, r: 0.95, deco: true, desc: "di notte ci dormi fino al mattino: salute e ossigeno al massimo, e il viaggio si salva" },
    { id: "table", camp: true, name: "Tavolo", m: "b_table", cost: { fe: 3 }, r: 0.9, deco: true, desc: "arredo: un tavolo con due sgabelli" },
    { id: "crates", camp: true, name: "Casse", m: "b_crates", cost: { fe: 2 }, r: 0.75, deco: true, desc: "arredo: casse e un barile" },
    { id: "plant", name: "Pianta di Vesper", m: "b_plant", cost: { qz: 1, ic: 1 }, r: 0.35, deco: true, desc: "arredo: i suoi bulbi brillano di notte" },
    // more furniture: "under" means it lies on the floor, and other furniture goes on top of it
    { id: "rug", camp: true, name: "Tappeto", m: "b_rug", cost: { ic: 1, qz: 1 }, r: 1.0, flat: true, under: true, deco: true, desc: "arredo: ci si cammina sopra, e sopra ci va altro arredo" },
    { id: "flamp", camp: true, name: "Lampada", m: "b_flamp", cost: { cu: 1, qz: 1 }, r: 0.3, deco: true, desc: "arredo: di sera fa una luce calda, anche dentro casa" },
    { id: "paint", camp: true, name: "Quadro dei pianeti", m: "b_paint", cost: { fe: 1, cu: 1, ic: 1 }, r: 0.5, deco: true, desc: "arredo: dipinge i pianeti che hai visto, e a ogni pianeta nuovo se ne aggiunge uno" },
    { id: "troph", camp: true, name: "Bacheca dei trofei", m: "b_troph", cost: { fe: 4, qz: 2 }, r: 0.85, deco: true, one: true, desc: "arredo: un trofeo per ogni missione compiuta, evento superato e boss sconfitto; ogni trofeo vale 1 di comodità" },
    { id: "ant", name: "Antenna di ORA", m: "b_ant", cost: { fe: 3, cu: 3, qz: 1 }, r: 0.7, use: 1, one: true, desc: "avvicinati per parlare con ORA: consigli sulla base e sul viaggio, e una volta al giorno un rapporto dall'orbita che segna sulla mappa una vena di titanio o d'ambra (1 energia)" },
  ];
  const BI = {}; BLD.forEach((d) => (BI[d.id] = d));
  // the camps: the first zone of each planet after Vesper, near the ship
  const CAMPS = { 6: "nerea", 8: "brontea", 10: "limora", 12: "zefira", 14: "arenia", 16: "ialina" };
  const campZ = () => CAMPS[ZI], baseZ = () => Z.open || !!campZ();
  const canHere = (d) => (Z.open ? !d.only : campZ() && (d.camp || d.only === campZ()));
  // in a camp the Vesper pieces are paid in crystals; "cr" in a cost means crystals
  const costOf = (d) => { if (Z.open || d.cost.cr) return d.cost; let n = 0; for (const k in d.cost) n += d.cost[k]; return { cr: Math.max(1, Math.ceil(n * 0.6)) }; };
  const haveOf = (k) => (k === "cr" ? cur : OW.inv[k] || 0);
  function pay(cost, k2 = 1) { for (const k in cost) { const n = k2 === -2 ? -cost[k] : k2 < 0 ? -Math.floor(cost[k] / 2) : cost[k]; if (k === "cr") cur -= n; else OW.inv[k] = Math.min(k2 < 0 ? cap() + 20 : 1e9, (OW.inv[k] || 0) - n); } }
  // how much it is day on the open planet (0 night, 1 day): day from 0 to 0.66 of OW.day, then night
  const dayAt = (d) => { const t = ((d % 1) + 1) % 1; return smooth(0.0, 0.06, t) * (1 - smooth(0.62, 0.7, t)); };
  let baseSaveT = 10, built = [], placing = null, placeR = 0, placeReq = false, prevFire = false, energy = { make: 0, use: 0 }, OWDAY = 1, raidT = 200;
  const GH = { x: 0, z: 0, ok: false, why: "", y: 0 };
  const cap = () => CAP + (era() >= 4 ? 20 : 0) + built.reduce((a, b) => a + (b.d.id === "store" ? lvOf(b).cap : 0), 0);
  const has = (cost) => Object.keys(cost).every((k) => haveOf(k) >= cost[k]);
  const costStr = (cost) => Object.keys(cost).map((k) => (k === "cr" ? `${cost[k]} ◆` : `${cost[k]} ${MIN[MI[k]].name}`)).join(", ");
  // ---------- the base that grows: the levels of the machines, the upper floor, the comfort ----------
  // the levels of the machines: one entry per level (I, II, ...), with the numbers updateBase, cap and the energy use;
  // "txt" says what that level adds, for the menu. A machine without an entry has no levels.
  const EN3 = [{ en: 3 }, { en: 5, txt: "+5 energia invece di +3" }, { en: 6, txt: "+6 energia" }, { en: 7, txt: "+7 energia" }, { en: 9, txt: "+9 energia" }];
  const MLV = {
    turret: [{ range: 17, cd: 0.55, dmg: 12 }, { range: 17, cd: 0.38, dmg: 17, txt: "spara più spesso e fa più male" }, { range: 19, cd: 0.3, dmg: 22, txt: "colpi più fitti, e fino a 19 metri" }, { range: 21, cd: 0.25, dmg: 28, txt: "colpi più forti, e fino a 21 metri" }, { range: 23, cd: 0.2, dmg: 36, txt: "la torretta migliore: fino a 23 metri" }],
    frost: [{ range: 11, slow: 0.4, dmg: 4 }, { range: 15, slow: 0.25, dmg: 6, txt: "rallenta di più, e fino a 15 metri" }, { range: 17, slow: 0.2, dmg: 8, txt: "gela fino a 17 metri" }, { range: 19, slow: 0.15, dmg: 10, txt: "gela fino a 19 metri, quasi li ferma" }, { range: 21, slow: 0.1, dmg: 13, txt: "gela fino a 21 metri" }],
    laser: [{ range: 24, dmg: 2.6 }, { range: 30, dmg: 3.9, txt: "brucia la metà in più, e arriva a 30 metri" }, { range: 33, dmg: 5.2, txt: "brucia di più, e arriva a 33 metri" }, { range: 36, dmg: 6.5, txt: "brucia di più, e arriva a 36 metri" }, { range: 40, dmg: 8.5, txt: "il raggio più forte, fino a 40 metri" }],
    trap: [{ cd: 5, dmg: 22 }, { cd: 3, dmg: 35, txt: "scossa più forte, si ricarica in 3 secondi" }, { cd: 2.5, dmg: 50, txt: "scossa più forte, si ricarica in 2,5 secondi" }, { cd: 2, dmg: 65, txt: "scossa più forte, si ricarica in 2 secondi" }, { cd: 1.5, dmg: 85, txt: "la scossa più forte, ogni secondo e mezzo" }],
    gen: [{ en: 4 }, { en: 7, txt: "+7 energia invece di +4" }, { en: 9, txt: "+9 energia" }, { en: 11, txt: "+11 energia" }, { en: 14, txt: "+14 energia" }],
    solar: [{ en: 2 }, { en: 3, txt: "+3 energia invece di +2" }, { en: 4, txt: "+4 energia di giorno" }, { en: 5, txt: "+5 energia di giorno" }, { en: 6, txt: "+6 energia di giorno" }],
    batt: [{ out: 3 }, { out: 5, txt: "ne dà fino a 5 invece di 3" }, { out: 6, txt: "ne dà fino a 6" }, { out: 7, txt: "ne dà fino a 7" }, { out: 8, txt: "ne dà fino a 8" }],
    extr: [{ every: 20 }, { every: 12, txt: "estrae ogni 12 secondi invece di 20" }, { every: 9, txt: "estrae ogni 9 secondi" }, { every: 7, txt: "estrae ogni 7 secondi" }, { every: 5, txt: "estrae ogni 5 secondi" }],
    refin: [{ every: 15 }, { every: 10, txt: "un cristallo ogni 10 secondi invece di 15" }, { every: 8, txt: "un cristallo ogni 8 secondi" }, { every: 6, txt: "un cristallo ogni 6 secondi" }, { every: 4.5, txt: "un cristallo ogni 4 secondi e mezzo" }],
    green: [{ hp: 5, o2: 30 }, { hp: 10, o2: 60, txt: "ricarica ossigeno e salute il doppio più in fretta" }, { hp: 14, o2: 80, txt: "ricarica ancora più in fretta" }, { hp: 18, o2: 100, txt: "ricarica ancora più in fretta" }, { hp: 24, o2: 120, txt: "la serra migliore: ricarica in un attimo" }],
    store: [{ cap: 20 }, { cap: 40, txt: "40 in più invece di 20" }, { cap: 60, txt: "60 in più" }, { cap: 80, txt: "80 in più" }, { cap: 100, txt: "100 in più" }],
    tide: EN3, brod: EN3, still: EN3, wind: EN3,
  };
  const ROMAN = ["I", "II", "III", "IV", "V"], NOLV = {};
  const LVCOL = [[1.25, 0.95, 0.4], [0.5, 1.2, 1.25], [1.2, 0.55, 1.2], [1.4, 1.35, 1.2]]; // the badge of levels II, III, IV, V
  const lvOf = (b) => { const l = MLV[b.d.id]; return l ? l[Math.min(b.l, l.length) - 1] : NOLV; }; // the numbers of b's level
  const nextLv = (b) => (MLV[b.d.id] && MLV[b.d.id][b.l]) || null; // the next level, if there is one
  const enOf = (b) => (lvOf(b).en !== undefined ? lvOf(b).en : b.d.en);
  const lvCost = (d, l) => { const c = costOf(d), o = {}; for (const k in c) o[k] = c[k] * l; return o; }; // to reach level l
  // the y of a piece: on the upper floor, or on the ground (a bit higher on a floor)
  const yOf = (b) => (b.u !== undefined ? b.u : baseY(b.d, b.x, b.z));
  // the top of the roof slab under (x, z), if there is one
  const ROOF_H = 2.65;
  function roofTop(x, z) { let y = null; for (const b of built) if (b.top !== undefined && b.d.id === "roof" && Math.abs(x - b.x) < 1.0 && Math.abs(z - b.z) < 1.0) y = y === null ? b.top : Math.max(y, b.top); return y; }
  // standing on the upper floor?
  const upstairs = () => P.y > heightAt(P.x, P.z) + 1.6 && roofTop(P.x, P.z) !== null;
  // what can go up there: the small machines and the furniture
  const UPOK = { turret: 1, frost: 1, laser: 1, lamp: 1, flag: 1, plant: 1, table: 1, crates: 1, solar: 1, batt: 1, radar: 1, bed: 1, trap: 1, rug: 1, flamp: 1, paint: 1 };
  // comfort: the furniture of Vesper's base (any planet: it is how well you rest at home)
  const CMF = [{ n: 8, name: "accogliente", give: "+15 di salute massima" }, { n: 16, name: "una casa", give: "l'ossigeno su Vesper dura un quarto in più" }, { n: 26, name: "casa dolce casa", give: "vicino all'arredo la salute torna da sola" }, { n: 40, name: "una dimora da maestro", give: "ogni mattina, dopo una notte nella branda, ORA ti lascia 5 cristalli ◆" }];
  let cmfArr = null, cmfN = 0, cmfTro = -1;
  function comfort() {
    const list = OW.base || [], nt = trophies().length; if (list === cmfArr && nt === cmfTro) return cmfN; cmfArr = list; cmfTro = nt;
    const n = {}; for (const o of list) n[o.t] = (n[o.t] || 0) + 1;
    let c = 0; for (const id of ["door", "flag", "bed", "table", "crates", "plant", "rug", "flamp", "paint", "troph"]) if (n[id]) c += 2 + Math.min(4, n[id]);
    c += Math.min(4, n.lamp || 0) + 2 * Math.min(2, n.green || 0) + Math.floor(Math.min(8, n.roof || 0) / 2) + (n.stairs ? 1 : 0) + (n.ant ? 2 : 0);
    if (n.troph) c += Math.min(TRO_MAX, nt); // each trophy in the case
    return (cmfN = c);
  }
  // ---------- the trophies: the missions of Vesper, the events of the open planet, the bosses of the planets left behind ----------
  // the missions come from OW.done, the rest is kept in OW.tro; the case shows up to TRO_MAX of them
  const TRO_MAX = 8;
  const TRO_EV = { meteore: "la pioggia di meteoriti", carovana: "la carovana salvata", capsula: "la capsula di ORA", shr0: "il santuario della tavola", shr1: "il santuario del braciere", shr2: "il santuario dell'anello" };
  const BOSSN = ["la Madre dello Sciame", "il Leviatano", "il Nembo", "il Gorgo", "la Velàra", "il Divoradune", "il Colosso di Cristallo"];
  const PLCOL = [[1, 0.72, 0.5], [0.5, 0.94, 1], [0.72, 0.66, 1], [0.72, 0.88, 0.38], [0.6, 0.85, 1], [1, 0.75, 0.42], [0.8, 0.65, 1]];
  function trophies() {
    const o = [];
    if ((OW.tro || []).includes("faro")) o.push({ id: "faro", name: "la lente del faro di Astrea", k: "faro" }); // the end of the journey, first in the case
    for (let q = 0; q <= 3; q++) if (OW.done.includes(q)) o.push({ id: "m" + q, name: ZONES[q].name, k: "piece", q });
    for (const id of OW.tro || []) {
      if (TRO_EV[id]) o.push({ id, name: TRO_EV[id], k: "ev" });
      else if (/^q:/.test(id) && QI[id.slice(2)]) o.push({ id, name: QI[id.slice(2)].tro, k: "q", c: QI[id.slice(2)].col });
      else if (/^boss\d$/.test(id)) { const i = +id[4]; o.push({ id, name: BOSSN[i] || "un boss", k: "boss", q: i }); }
      else if (/^eco\d$/.test(id) && SECRET[+id[3]]) { const i = +id[3]; o.push({ id, name: SECRET[i].boss + " (zona segreta)", k: "eco", q: i }); }
      else if (/^arena\d+$/.test(id)) { const t = AR_TRO.find((q) => "arena" + q[0] === id); if (t) o.push({ id, name: `l'${t[1]} dell'Arena delle Eco (round ${t[0]})`, k: "arena", c: t[2] }); }
    }
    return o;
  }
  function addTrophy(id) {
    OW.tro = OW.tro || []; if (OW.tro.includes(id)) return;
    OW.tro.push(id); const t = trophies().find((q) => q.id === id); if (t) logDiary("t:" + id, `Un trofeo per la bacheca: ${t.name}.`);
    if (t && Z.open) { SND.rare(); say(`Un trofeo nuovo per la bacheca: ${t.name}.${built.some((b) => b.d.id === "troph") ? "" : " Costruisci la bacheca dei trofei per metterlo in mostra."}`); zoneSave({}); }
  }
  // ---------- ORA's antenna: talk to ORA for a tip; once a day a report from orbit pins a rare vein on the map ----------
  function oraTips() {
    const o = [];
    if (EV.k) o.push(EV.k === "meteore" ? "Sta piovendo dal cielo: guarda i cerchi rossi a terra e spostati in fretta." : EV.k === "carovana" ? "La carovana è in cammino: resta vicino ai brucatori e tieni lontano lo sciame." : "La capsula è giù: segui il segno arancione sulla bussola.");
    const nx = nextSite(); if (nx && nx.z <= 3) o.push(`Il prossimo segnale viene da ${ZONES[nx.z].name}, a ${siteDir(nx.z)}.`);
    if (QOBJ.on) o.push(`Missione secondaria, ${QOBJ.label.charAt(0).toLowerCase() + QOBJ.label.slice(1)}: segui il segno verde sulla bussola.`);
    if (built.some((b) => b.d.use && !b.on)) o.push("Alcune macchine sono spente: l'energia non basta. Un generatore o qualche pannello in più le riaccende.");
    const e = era() + 1, miss = ERE[e] ? eraNeeds(e).filter((q) => !q.ok) : [];
    if (miss.length) o.push(`Per l'era ${ERE[e].name} manca ancora: ${miss.map((q) => q.txt).join(", ")}.`);
    else if (ERE[e]) o.push(`La base è pronta per l'era ${ERE[e].name}: dal menu BASE si paga ${costStr(ERE[e].cost)}.`);
    const ck = cmfTier(); if (CMF[ck]) o.push(`La casa ha comodità ${comfort()}. A ${CMF[ck].n}: ${CMF[ck].give}. Conta l'arredo di tipi diversi.`);
    const got = OW.tro || [], ev = Object.keys(TRO_EV).filter((k) => !got.includes(k));
    if (ev.length) o.push(`Nella bacheca manca il trofeo per ${TRO_EV[ev[0]]}: ${{ meteore: "resisti fino alla fine a una pioggia di meteoriti, di notte", carovana: "porta a destinazione almeno quattro brucatori della carovana", capsula: "apri una capsula di rifornimento", shr0: "fra le rovine dell'altopiano c'è una tavola da decifrare", shr1: "fra le rovine dell'altopiano c'è un braciere da accendere al momento giusto", shr2: "fra le rovine dell'altopiano c'è un anello da girare sul segno di un enigma" }[ev[0]]}${/^shr/.test(ev[0]) && shrines[+ev[0][3]] ? `, a ${dirName(shrines[+ev[0][3]].x - P.x, shrines[+ev[0][3]].z - P.z)}` : ""}.`);
    { const k = SECRET.findIndex((q, i) => i <= (OW.reach || 0) && secretOpen(i) && !secretWon(i)); if (k >= 0 && (OW.reach || 0) >= 1) o.push(`Dalla navetta, nel menu del viaggio, c'è una zona segreta che ti aspetta: ${SECRET[k].name}, su ${PLANETS[k].name}, con ${SECRET[k].boss}.`); }
    if (arOpen() && !arBest() && (OW.reach || 0) >= 1) o.push("Dalla navetta, nel menu del viaggio, c'è l'Arena delle Eco: ondate di creature senza fine, e un record da battere.");
    if (astOpen() && !astWon()) o.push("Tea ha trovato la fine della rotta delle stelle: Astrea, il faro dei custodi. Dalla navetta, nel menu del viaggio: la scialuppa del Pellicano è lì.");
    if (!o.length) o.push("Qui va tutto bene. Riposati, ogni tanto: la branda ti aspetta.");
    return o;
  }
  function oraTalk(b) {
    if (!b.on) { say("L'antenna è spenta: non c'è energia per lei. Aggiungi un generatore o un pannello.", true); return; }
    const day = Math.floor(OW.day); let rep = "";
    if (OW.antDay !== day) {
      let best = null, bd = 1e9; for (const v of veins) { if (v.hp <= 0 || (v.m !== MI.ti && v.m !== MI.am)) continue; const d = Math.hypot(v.x - P.x, v.z - P.z); if (d > 8 && d < bd) { bd = d; best = v; } }
      if (best) { OW.antDay = day; MAP.pin = { x: best.x, z: best.z }; rep = `Rapporto dall'orbita: c'è una vena di ${MIN[best.m].name} a ${Math.round(bd)} metri, verso ${dirName(best.x - P.x, best.z - P.z)}. L'ho segnata sulla mappa. `; }
    }
    const tips = oraTips(); OW.oraK = ((OW.oraK || 0) + 1) % tips.length;
    SND.beacon(); b.talk = 1.2; say(rep + tips[OW.oraK], true);
  }
  // the planets seen so far, for the picture: Vesper, then one more for each planet reached
  const planetsSeen = () => Math.max(1, PLANETS.indexOf(planetOf(ZI)) + 1, (OW.reach || 0) + 1);
  const cmfTier = () => { const c = comfort(); let k = 0; for (const t of CMF) if (c >= t.n) k++; return k; };
  // ---------- the eras of the base: from the first shelter to a master base (OW.era, 0 to 4) ----------
  // maxL: the highest level of the machines in that era; need: what the base must have to move on; cost: to move on
  // (needs and costs checked with the simulated games of tools/vesper-bilancia.mjs: about 20, 37, 61 and 96 minutes for a bot that plays well)
  const ERE = [
    { name: "Primordiale", maxL: 2 },
    { name: "Avamposto", maxL: 3, need: { mach: 8, cmf: 8, miss: 2 }, cost: { cr: 15, fe: 10, cu: 6 }, give: "le macchine arrivano al livello III" },
    { name: "Colonia", maxL: 4, need: { mach: 14, lvl: [4, 2], cmf: 16, miss: 3 }, cost: { cr: 40, ti: 6, am: 4 }, give: "le macchine arrivano al livello IV" },
    { name: "Città", maxL: 5, need: { mach: 20, lvl: [6, 3], cmf: 26, miss: 4 }, cost: { cr: 90, ti: 10, am: 8 }, give: "le macchine arrivano al livello V" },
    { name: "Maestra", maxL: 5, need: { mach: 26, lvl: [8, 4], cmf: 32, tro: 6 }, cost: { cr: 180, ti: 15, am: 12 }, give: "+15 di salute massima e lo zaino tiene 20 in più di ogni minerale" },
  ];
  const era = () => Math.min(ERE.length - 1, OW.era || 0);
  const maxLv = () => ERE[era()].maxL;
  const eraFor = (l) => ERE.findIndex((e) => e.maxL >= l); // the first era that allows level l
  // the machines of the base (no floors, walls, stairs, doors or furniture)
  const isMachine = (b) => !b.d.deco && !["floor", "wall", "roof", "stairs"].includes(b.d.id);
  // what the next era asks, each with ok
  function eraNeeds(e) {
    const n = ERE[e] && ERE[e].need; if (!n) return [];
    const out = [], mach = built.filter(isMachine);
    if (n.mach) out.push({ txt: `${n.mach} macchine (ne hai ${mach.length})`, ok: mach.length >= n.mach });
    if (n.lvl) { const k = mach.filter((b) => b.l >= n.lvl[1]).length; out.push({ txt: `${n.lvl[0]} macchine al livello ${ROMAN[n.lvl[1] - 1]} o più (${k})`, ok: k >= n.lvl[0] }); }
    if (n.cmf) out.push({ txt: `comodità ${n.cmf} (${comfort()})`, ok: comfort() >= n.cmf });
    if (n.miss) { const k = OW.done.filter((q) => q >= 0 && q <= 4).length; out.push({ txt: `${n.miss} missioni di Vesper compiute (${k})`, ok: k >= n.miss }); }
    if (n.tro) { const k = built.some((b) => b.d.id === "troph") ? Math.min(TRO_MAX, trophies().length) : 0; out.push({ txt: `${n.tro} trofei nella bacheca (${k})`, ok: k >= n.tro }); }
    return out;
  }
  function advanceEra() {
    const e = era() + 1, E = ERE[e]; if (!Z.open || !E || !eraNeeds(e).every((q) => q.ok) || !has(E.cost)) return;
    pay(E.cost); OW.era = e; SND.rare(); addScore(200 * e); logDiary("e:" + e, `La base entra nell'era ${E.name}: ${E.give}.`);
    const t = eraTower(); if (t) { burst(t.x, t.y + 1.4 * (e + 1), t.z, 60, 6, 1.4, 0.6, [1, 0.85, 0.4], 1, 6); light(t.x, t.y + 3, t.z, 20, 2, 1.6, 0.8); }
    say(`La base entra nell'era ${E.name}: ${E.give}. La torre della base cresce di un piano.`); saveBase(); zoneSave({}); buildMenu();
  }
  // the tower of the base, beside the ship on Vesper: one segment per era
  function eraTower() { if (!Z.open || !Z.ship) return null; const [sx, sz, yaw] = Z.ship, c = Math.cos(yaw), s2 = Math.sin(yaw), x = sx + c * -4.6 + s2 * 2.4, z = sz - s2 * -4.6 + c * 2.4; return { x, z, y: heightAt(x, z) - 0.1 }; }
  function startEraTower() { const t = eraTower(); if (t) addCol(t.x, t.z, 0.75, 8); } // the collisions start again with each zone
  // how the pieces of the base look in each era: a tint, and a glow from the Città on
  const ERA_LOOK = [[1, 1, 1, 0], [1, 1.01, 1.04, 0], [1.02, 1.04, 1.08, 0.03], [1.05, 1.05, 1.1, 0.07], [1.1, 1.07, 1.0, 0.12]];
  const floorAt = (x, z) => built.some((b) => b.d.id === "floor" && Math.abs(b.x - x) <= 1.05 && Math.abs(b.z - z) <= 1.05);
  const baseY = (d, x, z) => heightAt(x, z) + (d.id !== "floor" && floorAt(x, z) ? 0.12 : 0);
  function addBuilt(o) {
    const d = BI[o.t]; if (!d) return null;
    const b = { d, x: o.x, z: o.z, r: o.r || 0, t: Math.random() * 5, on: true, yaw: 0, cols: [], m: o.m, shot: 0, tx: 0, ty: 0, tz: 0, ch: o.c || 0, pt: 0, beam: null, cd: 0, l: o.l || 1, hp: o.h !== undefined ? o.h : MHP };
    b.broken = b.hp <= 0;
    if (o.u !== undefined) b.u = o.u; // on the upper floor: drawn up there, and no collisions down here
    if (d.id === "roof") b.top = baseY(d, b.x, b.z) + ROOF_H;
    if (d.id === "stairs") b.base = baseY(d, b.x, b.z);
    if (b.u !== undefined) { /* nothing to bump into on the ground */ }
    else if (d.id === "wall") { const a = (b.r * Math.PI) / 2, c = Math.cos(a), s2 = Math.sin(a); for (const q of [-0.65, 0, 0.65]) b.cols.push(addCol(b.x + c * q, b.z - s2 * q, 0.42, 2.5)); }
    else if (d.id === "door") { // the two sides always, the leaves only while it is shut
      const a = (b.r * Math.PI) / 2, c = Math.cos(a), s2 = Math.sin(a); b.open = 0;
      for (const q of [-0.8, 0.8]) b.cols.push(addCol(b.x + c * q, b.z - s2 * q, 0.3, 2.5));
      b.leaf = [-0.28, 0.28].map((q) => addCol(b.x + c * q, b.z - s2 * q, 0.34, 2.5)); b.cols.push(...b.leaf);
    }
    else if (d.id === "garage") {
      const a = (b.r * Math.PI) / 2, c = Math.cos(a), s2 = Math.sin(a), wc = (lx, lz, r) => b.cols.push(addCol(b.x + lx * c + lz * s2, b.z - lx * s2 + lz * c, r, 3));
      for (const lx of [-1.2, 0, 1.2]) wc(lx, -1.85, 0.55);
      for (const sx of [-1.68, 1.68]) for (const lz of [-1.3, -0.3, 0.7, 1.85]) wc(sx, lz, 0.32);
    }
    else if (d.id === "canopy") { const a = (b.r * Math.PI) / 2, c = Math.cos(a), sn = Math.sin(a); for (const sx of [-1, 1]) for (const sz of [-1, 1]) b.cols.push(addCol(b.x + c * 1.8 * sx + sn * 1.6 * sz, b.z - sn * 1.8 * sx + c * 1.6 * sz, 0.25, 3)); }
    else if (d.id === "tent") { for (const sx of [-1, 1]) for (const sz of [-1, 1]) b.cols.push(addCol(b.x + 1.6 * sx, b.z + 1.6 * sz, 0.2, 2.5)); }
    else if (d.r && !d.flat) b.cols.push(addCol(b.x, b.z, d.r, 2));
    if (d.deck) b.deck = Math.max(heightAt(b.x, b.z) + 0.7, Z.tide ? Z.tide.mid + Z.tide.amp + 0.35 : 0);
    if (d.vein && b.m === undefined) { let best = null, bd = 4.5; for (const v of veins) { const dd = Math.hypot(v.x - b.x, v.z - b.z); if (dd < bd) { bd = dd; best = v; } } b.m = best ? best.m : MI.fe; }
    built.push(b); return b;
  }
  function startBase() {
    for (const b of built) for (const c of b.cols) c.on = false;
    built = []; placing = null; ROV.on = false; ROV.here = false;
    if (!baseZ()) { startEraTower(); return; }
    for (const o of baseList()) addBuilt(o);
    if (Z.open) { startRover(); logDiary("start", "Fuori, su Vesper: la base si costruisce qui, intorno alla navetta."); }
    startEraTower();
  }
  // Vesper's base, or the camp of this planet
  function baseList() { if (Z.open) return (OW.base = OW.base || []); OW.camps = OW.camps || {}; return (OW.camps[ZI] = OW.camps[ZI] || []); }
  const saveBase = () => { if (!baseZ()) return; const list = built.map((b) => { const o = { t: b.d.id, x: Math.round(b.x * 100) / 100, z: Math.round(b.z * 100) / 100, r: b.r, m: b.m }; if (b.d.id === "batt") o.c = Math.round(b.ch * 100) / 100; if (b.l > 1) o.l = b.l; if (b.hp < MHP) o.h = Math.max(0, Math.round(b.hp)); if (b.u !== undefined) o.u = Math.round(b.u * 100) / 100; return o; }); if (Z.open) OW.base = list; else (OW.camps = OW.camps || {})[ZI] = list; if (Z.open && ROV.here) OW.rover = { x: Math.round(ROV.x * 100) / 100, z: Math.round(ROV.z * 100) / 100, yaw: Math.round(ROV.yaw * 100) / 100 }; };
  // the build menu
  function openBuild() {
    if (!baseZ() || state !== "play") { if (state === "play" && !baseZ()) say("Qui si combatte: la base si costruisce su Vesper, e sugli altri pianeti nel campo della prima zona.", true); return; }
    if (ROV.on) { say("Prima scendi dal rover: la base si costruisce a piedi.", true); return; }
    mining = false; state = "shop"; keysUp(); if (document.pointerLockElement) document.exitPointerLock(); menu = buildMenu; buildMenu(); syncControls();
  }
  function buildMenu() {
    const bench = built.some((b) => b.d.id === "bench");
    const items = BLD.filter(canHere).map((d) => {
      const c = costOf(d), lock = d.bench && !bench, who = d.crew && !crewOk(d.crew), twice = d.one && built.some((b) => b.d === d), can = !lock && !who && !twice && has(c);
      return `<button type="button" class="upg" data-build="${d.id}" ${can ? "" : "disabled"}>${d.name.toUpperCase()}<span>${lock ? "serve il banco di lavoro" : who ? (CREW[d.crew].fin ? `${CREW[d.crew].name}, ${CREW[d.crew].role}, arriva a Vesper alla fine della rotta` : "prima salva " + CREW[d.crew].name + ", " + CREW[d.crew].role + " del Pellicano") : twice ? "l'hai già costruita" : (!Z.open && d.descC) || d.desc} · ${costStr(c)}</span></button>`;
    }).join("");
    const inv = Z.open ? MIN.map((m) => `${m.name} <b>${OW.inv[m.id] || 0}</b>`).join(" · ") : `cristalli <b>◆ ${cur}</b>`;
    const near = nearestBuilt(4), upg = near && nextLv(near) ? near : null, uc = upg && lvCost(upg.d, upg.l + 1), upOk = upg && upg.l + 1 <= maxLv();
    const en = era() + 1, E = ERE[en], need = Z.open && E ? eraNeeds(en) : [], eraOk = need.length && need.every((q) => q.ok) && has(E.cost);
    const eraBox = Z.open ? `<p class="muted">Era della base: <b>${ERE[era()].name}</b> (macchine fino al livello ${ROMAN[maxLv() - 1]})${E ? ` · per l'era ${E.name}: ${need.map((q) => (q.ok ? "✓ " : "✗ ") + q.txt).join(", ")}; costa ${costStr(E.cost)}` : " · l'ultima era"}</p>${E ? `<div class="upgs"><button type="button" class="upg" style="grid-column: 1 / -1" data-era ${eraOk ? "" : "disabled"}>AVANZA ALL'ERA ${E.name.toUpperCase()}<span>${E.give} · ${costStr(E.cost)}</span></button></div>` : ""}` : "";
    const ck = cmfTier(), cnext = CMF[ck], cmf = Z.open ? `<p class="muted">Comodità della casa: <b>${comfort()}</b>${ck ? ` · ${CMF[ck - 1].name}: ${CMF.slice(0, ck).map((t) => t.give).join(", ")}` : ""}${cnext ? ` · a ${cnext.n}: ${cnext.give} (arredo di tipi diversi, lampioni, serre, solai, trofei in bacheca)` : ""}</p>` : "";
    showOverlay(`<h2>${Z.open ? "BASE" : "CAMPO SU " + campZ().toUpperCase()}</h2><p class="muted">${Z.open ? `Nello zaino: ${inv} (al massimo ${cap()} per tipo)` : `Qui si costruisce coi ${inv}`}</p><p class="muted">Energia: ${energy.make} prodotta${energy.bat ? `, ${energy.bat} dalle batterie` : ""}, ${energy.use} usata${OWDAY < 0.5 ? " · di notte i pannelli non vanno" : ""}${batts().length ? ` · batterie cariche al ${Math.round(100 * batts().reduce((a, b) => a + b.ch, 0) / batts().length)}%` : ""}</p>${cmf}
      ${eraBox}${rovMenu()}${upg ? `<div class="upgs"><button type="button" class="upg" style="grid-column: 1 / -1" data-upgrade ${upOk && has(uc) ? "" : "disabled"}>MIGLIORA ${upg.d.name.toUpperCase()} · LIVELLO ${ROMAN[upg.l]}<span>${upOk ? nextLv(upg).txt : "serve l'era " + ERE[eraFor(upg.l + 1)].name} · ${costStr(uc)}</span></button></div>` : ""}
      <div class="upgs">${items}</div>
      <div class="row">${Z.open ? `<button class="alt" type="button" data-diary>DIARIO DELLA BASE</button>` : ""}${near ? `<button class="alt" type="button" data-dismantle>SMONTA ${near.d.name.toUpperCase()} (${bruShop() ? "Bruno ti rende tutti i minerali" : "metà dei minerali indietro"})</button>` : ""}<button class="start" data-close>TORNA ALL'AVVENTURA</button></div>`, true);
  }
  const batts = () => built.filter((b) => b.d.id === "batt");
  function nearestBuilt(r) { let best = null, bd = r; for (const b of built) { const d = Math.hypot(b.x - P.x, b.z - P.z) + Math.abs((b.top !== undefined ? b.top : yOf(b)) - P.y) * 0.6; if (d < bd) { bd = d; best = b; } } return best; }
  function upgrade() {
    const b = nearestBuilt(4), n = b && nextLv(b); if (!n || b.l + 1 > maxLv()) return; const c = lvCost(b.d, b.l + 1); if (!has(c)) return;
    pay(c); b.l++; SND.rare(); logDiary("l:" + b.l, `La prima macchina al livello ${ROMAN[b.l - 1]}: ${lc(b.d.name)}.`); burst(b.x, yOf(b) + 1.2, b.z, 26, 3.5, 0.8, 0.4, [1, 0.85, 0.4], 1, 3); addScore(40, b.x, yOf(b) + 2.5, b.z);
    say(`${b.d.name} al livello ${ROMAN[b.l - 1]}: ${n.txt}.`); saveBase(); zoneSave({}); buildMenu();
  }
  function chooseBuild(id) {
    const d = BI[id]; if (!d || !canHere(d) || !has(costOf(d))) return;
    placing = d; closeShop();
    sayOnce("place", touchMode ? "Muoviti per scegliere il posto: POSA lo mette giù, RUOTA lo gira, ANNULLA torna indietro." : "Muoviti per scegliere il posto: clic per posarlo, R per ruotarlo, B per annullare.");
  }
  function cancelPlace() { placing = null; syncControls(); }
  function dismantle() {
    const b = nearestBuilt(4); if (!b) return;
    const back = bruShop() ? -2 : -1; // with Bruno's workshop everything comes back, otherwise half
    if (b.d.id === "roof") for (const q of built.slice()) if (q !== b && q.u !== undefined && Math.abs(q.x - b.x) < 1.0 && Math.abs(q.z - b.z) < 1.0 && roofTops(q, b)) { built.splice(built.indexOf(q), 1); pay(costOf(q.d), back); }
    for (const c of b.cols) c.on = false; built.splice(built.indexOf(b), 1);
    for (let l = 2; l <= b.l; l++) pay(lvCost(b.d, l), back); // the levels too
    for (const a of ANI) if (a.pen === b) freeGrazer(a);
    if (b.d.id === "garage") { if (ROV.on) leaveRover(); ROV.here = false; ROV.col.on = false; OW.rover = null; }
    if (b.d.crew) CRT[b.d.crew].home = false; // the survivor goes back to the place they had before
    pay(costOf(b.d), back);
    burst(b.x, yOf(b) + 0.8, b.z, 20, 3, 0.8, 0.4, [0.9, 0.9, 1], 0, 4); saveBase(); zoneSave({}); buildMenu();
  }
  // a piece up there loses its roof when no other roof holds it
  const roofTops = (q, b) => !built.some((r) => r !== b && r.d.id === "roof" && Math.abs(q.x - r.x) < 1.0 && Math.abs(q.z - r.z) < 1.0);
  // where the piece would go: in front of the astronaut, on the grid
  function ghostAt() {
    const d = placing, yaw = AIM.on ? AIM.yaw : P.yaw, dist = 2.2 + (d.r || 0.8) * 1.4;
    let x = P.x + Math.sin(yaw) * dist, z = P.z + Math.cos(yaw) * dist;
    const odd = (v) => Math.round((v - 1) / 2) * 2 + 1, even = (v) => Math.round(v / 2) * 2;
    if (d.id === "floor" || d.id === "roof" || d.id === "stairs") { x = odd(x); z = odd(z); }
    else if (d.edge) { if (placeR % 2 === 0) { x = odd(x); z = even(z); } else { x = even(x); z = odd(z); } }
    else { x = Math.round(x * 2) / 2; z = Math.round(z * 2) / 2; }
    GH.x = x; GH.z = z; GH.y = baseY(d, x, z); GH.ok = true; GH.why = ""; GH.u = undefined;
    const no = (w) => { GH.ok = false; GH.why = w; };
    if (upstairs()) { // on the upper floor: only on the roof, only the small pieces
      const top = roofTop(x, z); GH.y = top !== null ? top : P.y; GH.u = GH.y;
      if (!has(costOf(d))) no(Z.open ? "mancano minerali" : "mancano cristalli");
      else if (!UPOK[d.id]) no("lassù vanno solo torrette, macchine piccole e arredo");
      else if (top === null || Math.abs(top - P.y) > 0.5) no("serve il solaio sotto");
      else if (built.some((b) => b.u !== undefined && !b.d.under === !d.under && Math.hypot(b.x - x, b.z - z) < (b.d.r || 0.3) + (d.r || 0.3) - 0.05)) no("qui c'è già qualcosa");
      else if (!d.flat && Math.hypot(P.x - x, P.z - z) < (d.r || 0.3) + 0.6) no("ti stai sopra");
      return;
    }
    if (!has(costOf(d))) no(Z.open ? "mancano minerali" : "mancano cristalli");
    else if (walkAt(x, z) < 1.2) no("terreno troppo ripido");
    else if (Math.hypot(x - Z.ship[0], z - Z.ship[1]) < 6.5) no("troppo vicino alla navetta");
    else if (!Z.open && Math.hypot(x - Z.ship[0], z - Z.ship[1]) > 40) no("il campo va vicino alla navetta");
    else if ((Z.sites || []).some((st) => Math.hypot(x - st.x, z - st.zz) < 8) || beacons.some((b) => Math.hypot(x - b.x, z - b.z) < 2.2)) no("qui c'è già qualcosa");
    else if (d.id === "floor" || d.id === "roof" ? built.some((b) => b.d === d && Math.abs(b.x - x) < 1.5 && Math.abs(b.z - z) < 1.5) : built.some((b) => b.d.id !== "floor" && b.d.id !== "roof" && b.u === undefined && !b.d.under === !d.under && Math.hypot(b.x - x, b.z - z) < (b.d.r || 0.3) + (d.r || 0.3) - 0.05)) no("qui c'è già qualcosa");
    else if (d.id === "stairs" && roofTop(x, z) !== null) no("la scala va accanto al solaio, non sotto");
    else if (d.id !== "floor" && !d.flat && Math.hypot(P.x - x, P.z - z) < (d.r || 0.3) + 0.6) no("ti stai sopra");
    else if (d.vein && !veins.some((v) => v.hp > 0 && Math.hypot(v.x - x, v.z - z) < 4.5)) no("serve una vena qui accanto");
    else if (d.one && built.some((b) => b.d === d)) no("ne puoi costruire una sola");
    else if (d.crew && !crewOk(d.crew)) no(CREW[d.crew].fin ? CREW[d.crew].name + " non è ancora a Vesper" : "prima salva " + CREW[d.crew].name);
    else if (d.id === "shop" && Math.hypot(x, z) > 16) no("l'officina va vicino alla navetta");
  }
  function updatePlacing() {
    if (!placing) return;
    ghostAt();
    const press = IN.fire && !prevFire && !touchMode;
    if ((press || placeReq) && GH.ok) {
      const d = placing, ck = cmfTier(); pay(costOf(d));
      const b = addBuilt({ t: d.id, x: GH.x, z: GH.z, r: placeR, u: GH.u }); if (b) b.fresh = true;
      if (Z.open) logDiary("b:" + d.id, `Costruito per la prima volta: ${lc(d.name)}.`);
      SND.beacon(); burst(GH.x, GH.y + 0.6, GH.z, 18, 3, 0.7, 0.4, [0.5, 1, 0.9], 1, 2); addScore(20, GH.x, GH.y + 2, GH.z);
      saveBase(); zoneSave({});
      if (Z.open && cmfTier() > ck) { const t = CMF[cmfTier() - 1]; SND.rare(); say(`La base ora è ${t.name}: ${t.give}.`); logDiary("c:" + cmfTier(), `La base è diventata ${t.name}: ${t.give}.`); }
      if (b && b.d.id === "roof") sayOnce("roof", "Solaio posato. Mettigli accanto una scala per salirci: lassù le torrette vedono più lontano.");
      if (b && b.d.id === "stairs") sayOnce("stairs", "Scala posata: si sale dal lato basso. Se non arriva al solaio, girala con R prima di posarla.");
      if (built.filter((q) => q.d.id !== "floor").length >= 10) feat("colono");
      if (b && b.d.id === "bench" && !Z.open) say("Banco di lavoro pronto: ora il campo può avere le sue torrette.");
      else if (b && b.d.id === "bench") say("Banco di lavoro pronto: ora puoi costruire estrattori, serre, torrette (anche a gelo e laser), radar, teletrasporti, l'officina della navetta e il garage col rover.");
      if (b && b.d.id === "pen") say("Stalla pronta: i brucatori più vicini la troveranno da soli. Dagli un po' di tempo.");
      if (b && b.d.id === "batt") sayOnce("batt", "Batteria posata: di giorno si carica con l'energia che i pannelli non usano, di notte la restituisce.");
      if (b && b.d.crew) CRT[b.d.crew].home = false; // the survivor moves next to their post
      if (b && POST_SAY[b.d.id]) say(POST_SAY[b.d.id]);
      if (b && b.d.id === "bruno") { say("Bruno: «Un'officina tutta mia! Passa quando vuoi: ricicliamo quello che ti avanza, smontiamo senza buttare niente e ti sistemo blaster e tuta.»"); }
      if (b && b.d.id === "garage") { parkRover(b); say(touchMode ? "Garage pronto, con il rover dentro! Avvicinati e tocca AZIONE per salire." : "Garage pronto, con il rover dentro! Avvicinati e premi E per salire."); }
      if (b && b.d.id === "shop") say(OW.done.some((q) => q >= 0 && q < 4) ? "Officina pronta: monto subito sulla navetta i pezzi che hai recuperato." : "Officina pronta: ogni pezzo che recuperi nelle missioni lo monto sulla navetta.");
      if (b && b.d.use && energy.make < energy.use + b.d.use) sayOnce("power", "Questa macchina ha bisogno di energia: costruisci pannelli solari o un generatore.");
      if (!has(costOf(d)) || d.one) { placing = null; syncControls(); }
    } else if ((press || placeReq) && !GH.ok) say(GH.why ? "Non qui: " + GH.why + "." : "Non qui.", true);
    placeReq = false;
  }
  // energy, machines, oxygen and the raids of the swarm
  function updateBase(dt) {
    prevFire = IN.fire;
    if (!baseZ()) return;
    if (Z.open) OWDAY = dayAt(OW.day); // here too, not only when drawing, so the base works the same without frames
    let make = 0, use = 0, need = 0, bat = 0;
    for (const b of built) if (b.d.en && !b.broken && (!b.d.day || !Z.open || OWDAY > 0.5)) make += enOf(b);
    for (const b of built) if (b.d.use && !b.broken) need += b.d.use;
    // the batteries: they give what is missing (up to 3 each) and charge with what is left over
    if (need > make) for (const b of built) { if (b.d.id !== "batt" || b.ch <= 0) continue; const g = Math.min(lvOf(b).out, need - make - bat); if (g <= 0) break; bat += g; b.ch = Math.max(0, b.ch - g * dt / 360); }
    for (const b of built) { if (!b.d.use) continue; if (b.broken) { b.on = false; continue; } b.on = use + b.d.use <= make + bat; if (b.on) use += b.d.use; }
    if (make > use) for (const b of built) if (b.d.id === "batt") b.ch = Math.min(1, b.ch + (make - use) * dt / 240);
    energy.make = make; energy.use = use; energy.bat = bat;
    baseSaveT -= dt; if (baseSaveT <= 0) { baseSaveT = 10; saveBase(); }
    const night = !Z.open || OWDAY < 0.5;
    for (const b of built) {
      const d = b.d, y = yOf(b), S = lvOf(b), hi = b.u !== undefined ? 5 : 0; b.t += dt; // hi: up on the roof the turrets see farther
      if (d.id === "door") {
        const want = !P.dead && Math.hypot(b.x - P.x, b.z - P.z) < 2.8 ? 1 : 0, was = b.open;
        b.open = clamp(b.open + (want ? dt : -dt) * 3, 0, 1);
        if (was === 0 && b.open > 0 || was === 1 && b.open < 1) tone(want ? 320 : 240, 0.12, "sine", 0.02);
        for (const c of b.leaf) c.on = b.open < 0.5;
      }
      if (d.id === "plant" && night) light(b.x, y + 1.2, b.z, 4, 1.0, 0.45, 0.9);
      if (d.id === "flamp" && night) light(b.x, y + 1.5, b.z, 6, 1.5, 1.05, 0.6);
      if (d.id === "lamp" && night) light(b.x + Math.sin(b.r * Math.PI / 2) * 0.5, y + 2.8, b.z + Math.cos(b.r * Math.PI / 2) * 0.5, 11, 1.5, 1.25, 0.8);
      if (b.broken) { brokenFx(b, y, dt); continue; } // a broken machine does nothing until it is repaired (13d)
      if (!b.on && d.use) continue;
      if (d.id === "refin" && b.t > S.every) {
        b.t = 0; let best = null; for (const m of MIN) if (m.id !== "am" && m.id !== "ti" && (OW.inv[m.id] || 0) >= 3 && (!best || OW.inv[m.id] > OW.inv[best.id])) best = m;
        if (best) { OW.inv[best.id] -= 3; cur++; popup(b.x, y + 2.4, b.z, "+1 ◆"); emit(b.x + 0.5, y + 2.6, b.z - 0.3, 0, 1.5, 0, 2, 0.8, 0.3, 0.28, 0.3, 0.5, 0, -0.3); }
      }
      if (d.id === "extr" && b.t > S.every) { b.t = 0; const m = MIN[b.m]; if ((OW.inv[m.id] || 0) < cap()) { OW.inv[m.id] = (OW.inv[m.id] || 0) + 1; if (Math.hypot(b.x - P.x, b.z - P.z) < 30) popup(b.x, y + 3, b.z, "+1 " + m.name); } }
      if (d.id === "green") { light(b.x, y + 1.2, b.z, 6, 0.3, 0.8, 0.5); if (Math.hypot(b.x - P.x, b.z - P.z) < 7 && !P.dead) { P.hp = Math.min(maxHp(), P.hp + S.hp * dt); P.o2 = Math.min(100, P.o2 + S.o2 * dt); } }
      if (d.id === "pen") updatePen(b, y, dt);
      if (d.id === "stilt" && !P.dead && Math.abs(P.x - b.x) < 1.5 && Math.abs(P.z - b.z) < 1.5 && P.y > b.deck - 0.2) { P.hp = Math.min(maxHp(), P.hp + 3 * dt); sayOnce("stilt", "Sulla palafitta sei all'asciutto, anche con l'alta marea. E qui riprendi fiato."); }
      if (d.id === "filter" && !P.dead && Math.hypot(P.x - b.x, P.z - b.z) < 5) { P.o2 = Math.min(100, P.o2 + 25 * dt); if (Math.random() < 0.3) emit(b.x + fr(-0.4, 0.4), y + 1.1, b.z + 0.5, fr(-0.3, 0.3), fr(0.2, 0.8), fr(0.5, 1.5), 0.8, 0.2, 0.75, 1, 0.5, 0.5, 1, 0); }
      if (d.id === "still" && Math.random() < 0.3) emit(b.x - 0.75, y + 0.45, b.z + 0.3, 0, fr(0.5, 1.2), 0, 0.4, 0.15, 0.55, 0.85, 1, 0.8, 1, 0);
      if (d.id === "brod") { b.glow = Math.max(0, (b.glow || 0) - dt * 2); light(b.x, y + 5.9, b.z, 4 + b.glow * 8, 0.5 + b.glow, 0.8 + b.glow, 1.4 + b.glow); }
      if (d.id === "tide" && night) light(b.x, y + 1, b.z, 3, 0.3, 0.9, 1);
      if (d.id === "frost") {
        const fr2 = S.range + hi; b.shot -= dt; let tgt = null, bd = fr2;
        for (const e of EN) { if (!e.on || e.dead) continue; const dd = Math.hypot(e.x - b.x, e.z - b.z); if (dd < fr2) slowEnemy(e, S.slow, 0.3); if (dd < bd) { bd = dd; tgt = e; } }
        if (tgt) {
          b.yaw = b.yaw + angDiff(b.yaw, Math.atan2(tgt.x - b.x, tgt.z - b.z)) * Math.min(1, dt * 6);
          if (Math.random() < 0.5) { const sx = b.x + Math.sin(b.yaw) * 1.0, sz = b.z + Math.cos(b.yaw) * 1.0; emit(sx, y + 1.23, sz, (tgt.x - sx) * fr(0.8, 1.3), fr(-0.3, 0.6), (tgt.z - sz) * fr(0.8, 1.3), 0.9, 0.35, 0.75, 0.95, 1, 0.7, 1, 0); }
          if (b.shot <= 0) { b.shot = 1.2; SPK[0] = tgt.x; SPK[1] = tgt.y + 0.6; SPK[2] = tgt.z; hurtEnemy(tgt, S.dmg * (1 + 0.1 * up.dmg) * defK(), 0, 0, SPK); if (Math.hypot(b.x - P.x, b.z - P.z) < 40) noise(0.25, 0.012, 2400, 1.5, 0, "highpass"); }
          light(tgt.x, tgt.y + 1, tgt.z, 4, 0.4, 0.8, 1.2);
        } else b.yaw += dt * 0.3;
      }
      if (d.id === "laser") {
        let tgt = null, bd = S.range + hi; b.beam = null;
        for (const e of EN) { if (!e.on || e.dead) continue; const dd = Math.hypot(e.x - b.x, e.z - b.z); if (dd < bd) { bd = dd; tgt = e; } }
        if (tgt) {
          const want = Math.atan2(tgt.x - b.x, tgt.z - b.z); b.yaw = b.yaw + angDiff(b.yaw, want) * Math.min(1, dt * 5);
          if (Math.abs(angDiff(b.yaw, want)) < 0.12) {
            b.beam = [tgt.x, tgt.y + Math.min(1.2, tgt.T.h * 0.5), tgt.z]; b.shot -= dt;
            if (b.shot <= 0) { b.shot = 0.1; hurtEnemy(tgt, S.dmg * (1 + 0.1 * up.dmg) * defK(), 0, 0, null); }
            if (Math.random() < 0.4) emit(b.beam[0], b.beam[1], b.beam[2], fr(-2, 2), fr(0.5, 2.5), fr(-2, 2), 0.3, 0.12, 1, 0.35, 0.3, 1, 1, 6);
            light(b.beam[0], b.beam[1], b.beam[2], 5, 1.6, 0.3, 0.3);
            if (Math.random() < 0.15 && Math.hypot(b.x - P.x, b.z - P.z) < 40) tone(fr(1500, 1700), 0.05, "sawtooth", 0.008);
          }
        } else b.yaw += dt * 0.25;
      }
      if (d.id === "trap") {
        b.cd -= dt;
        if (b.cd <= 0) for (const e of EN) {
          if (!e.on || e.dead || e.type === "fly" || e.type === "gmoth" || e.type === "ray" || e.type === "jelly" || e.type === "eel" || e.type === "worm" || e.type === "nest" || e.y - y > 0.8) continue;
          if (Math.hypot(e.x - b.x, e.z - b.z) > 1.1 + e.T.r * 0.5) continue;
          b.cd = S.cd; SPK[0] = e.x; SPK[1] = y + 0.5; SPK[2] = e.z; hurtEnemy(e, S.dmg * (1 + 0.1 * up.dmg) * defK(), 0, 0, SPK); slowEnemy(e, 0.05, 1.8);
          burst(b.x, y + 0.4, b.z, 24, 4, 0.4, 0.25, [0.5, 1, 1], 1, 6); light(b.x, y + 1, b.z, 8, 0.6, 1.6, 1.8);
          if (Math.hypot(b.x - P.x, b.z - P.z) < 40) noise(0.3, 0.03, 1800, 2, 0, "bandpass");
          break;
        }
        if (b.cd <= 0 && night) light(b.x, y + 0.4, b.z, 2.5, 0.2, 0.6, 0.6);
      }
      if (d.id === "turret") {
        b.shot -= dt; let tgt = null, bd = S.range + hi;
        for (const e of EN) { if (!e.on || e.dead) continue; const dd = Math.hypot(e.x - b.x, e.z - b.z); if (dd < bd) { bd = dd; tgt = e; } }
        if (tgt) {
          b.yaw = b.yaw + angDiff(b.yaw, Math.atan2(tgt.x - b.x, tgt.z - b.z)) * Math.min(1, dt * 8);
          if (b.shot <= 0 && Math.abs(angDiff(b.yaw, Math.atan2(tgt.x - b.x, tgt.z - b.z))) < 0.25) {
            b.shot = S.cd; b.tx = tgt.x; b.ty = tgt.y + 0.6; b.tz = tgt.z; b.flash = 0.07;
            SPK[0] = tgt.x; SPK[1] = tgt.y + 0.6; SPK[2] = tgt.z; hurtEnemy(tgt, S.dmg * (1 + 0.1 * up.dmg) * defK(), Math.sin(b.yaw) * 0.6, Math.cos(b.yaw) * 0.6, SPK);
            if (Math.hypot(b.x - P.x, b.z - P.z) < 40) tone(fr(700, 800), 0.05, "square", 0.015);
          }
        } else b.yaw += dt * 0.4;
        if (b.flash > 0) b.flash -= dt;
      }
    }
    if (!Z.open) return; // the camps: no open-planet oxygen, no raids
    if (cmfTier() >= 3 && !P.dead && P.hp < maxHp() && built.some((b) => b.d.deco && Math.hypot(b.x - P.x, b.z - P.z) < 12)) P.hp = Math.min(maxHp(), P.hp + 2 * dt);
    // oxygen: it runs down outside, comes back at the ship, at the beacons and in the greenhouses
    if (!P.dead) {
      const nearShip = ROV.on || Math.hypot(P.x, P.z) < 11 || beacons.some((q) => q.on && Math.hypot(q.x - P.x, q.z - P.z) < 4);
      if (nearShip) P.o2 = Math.min(100, P.o2 + 30 * dt);
      if (Math.hypot(P.x, P.z) < 11 && baseN("shop")) P.hp = Math.min(maxHp(), P.hp + 4 * dt);
      else P.o2 = Math.max(0, P.o2 - dt * 100 / (difficulty === "facile" ? 480 : difficulty === "difficile" ? 260 : 340) / (cmfTier() >= 2 ? 1.25 : 1) / (1 + bruV("bombole") + mealV("tisana")));
      if (P.o2 < 25 && P.o2 > 0) sayOnce("o2low", "Ossigeno basso! Torna alla navetta, a un faro acceso o a una serra.");
      if (P.o2 <= 0) { hurtPlayerDot(5 * dt); sayOnce("o2out", "Ossigeno finito: la tuta va in riserva e ti fa male. Corri a ricaricarlo!"); }
    }
    // the swarm attacks the base now and then, when there is a base and you are near it
    const machines = built.filter((b) => b.d.id !== "floor" && !b.d.deco && b.d.id !== "wall").length;
    if (machines >= 3 && Math.hypot(P.x, P.z) < 80) {
      raidT -= dt;
      if (raidT <= RAID_WARN && raidA === null && baseN("cmd")) raidWarn();
      if (raidT <= 0) {
        raidT = rr(160, 230); const a0 = raidA; raidA = null;
        for (let t = 0; t < 40; t++) {
          const a = t === 0 && a0 !== null ? a0 : R() * TAU, x = Math.cos(a) * 34, z = Math.sin(a) * 34; if (walkAt(x, z) < 3) continue;
          const id = "raid" + Math.floor(clock), e = era(), g = { id, x, z, t: { swarm: 4 + e, spit: 1 + (e >> 1), armor: (machines >= 8 ? 1 : 0) + Math.max(0, e - 1) } };
          groups[id] = { def: g, active: false, alive: 0, cleared: false }; activateGroup(id);
          say("Lo sciame attacca la base! Arriva da " + dirName(x, z) + ".", true); if (a0 !== null) MAP.pin = null;
          break;
        }
      }
    }
  }
  // the workshop of the rover, at the garage: each upgrade has three levels, level k needs the era k - 1 (OW.rovUp)
  const ROVUP = [
    { id: "mot", name: "Motore", lv: [{ v: 18, txt: "velocità 18 invece di 15" }, { v: 21, txt: "velocità 21" }, { v: 25, txt: "velocità 25" }], cost: { fe: 4, cu: 3 } },
    { id: "gom", name: "Gomme da terreno", lv: [{ turn: 2.8, keep: 0.55, txt: "sterza meglio e frena meno contro gli ostacoli" }, { turn: 3.4, keep: 0.7, txt: "sterza ancora meglio" }, { turn: 4, keep: 0.85, txt: "tiene la strada su tutto" }], cost: { fe: 3, ic: 3 } },
    { id: "cor", name: "Corazza", lv: [{ ram: 1.5, slow: 0.85, txt: "chi investi si fa male la metà in più" }, { ram: 2, slow: 0.92, txt: "investe il doppio più forte" }, { ram: 2.5, slow: 1, txt: "passa attraverso lo sciame senza frenare" }], cost: { fe: 5, ti: 1 } },
    { id: "far", name: "Fari", lv: [{ r: 16, txt: "di notte vedi più lontano" }, { r: 22, txt: "fari più potenti" }, { r: 28, txt: "fari che fanno giorno" }], cost: { cu: 2, qz: 3 } },
    { id: "tor", name: "Torretta del rover", lv: [{ range: 14, dmg: 10, cd: 0.6, txt: "una torretta sul tetto spara allo sciame mentre guidi" }, { range: 17, dmg: 15, cd: 0.45, txt: "spara più forte e più lontano" }, { range: 20, dmg: 22, cd: 0.35, txt: "la torretta migliore" }], cost: { fe: 4, cu: 2, ti: 1 } },
    { id: "nos", name: "NOS", lv: [{ tank: 3, txt: "una spinta forte per 3 secondi (Spazio); si ricarica guidando" }, { tank: 4.5, txt: "serbatoio da 4 secondi e mezzo" }, { tank: 6, txt: "serbatoio da 6 secondi" }], cost: { cu: 3, am: 1 } },
  ];
  const RUI = {}; ROVUP.forEach((u) => (RUI[u.id] = u));
  const rovL = (id) => ((OW.rovUp || {})[id] || 0);
  const rovS = (id) => (rovL(id) ? RUI[id].lv[rovL(id) - 1] : null); // the numbers of the upgrade, or null
  const rovCost = (u, l) => { const o = {}; for (const k in u.cost) o[k] = u.cost[k] * l; return o; };
  function rovUpgrade(id) {
    const u = RUI[id], l = rovL(id) + 1; if (!u || !u.lv[l - 1] || era() < l - 1) return; const c = rovCost(u, l); if (!has(c)) return;
    pay(c); (OW.rovUp = OW.rovUp || {})[id] = l; logDiary("r:" + id + l, `Al rover: ${lc(u.name)} al livello ${ROMAN[l - 1]}.`); if (id === "nos") ROV.nos = rovS("nos").tank;
    SND.rare(); say(`${u.name} del rover al livello ${ROMAN[l - 1]}: ${u.lv[l - 1].txt}.`); zoneSave({}); buildMenu();
  }
  function rovMenu() {
    if (!Z.open || !ROV.here) return "";
    const g = built.find((b) => b.d.id === "garage"); if (!g || (Math.hypot(g.x - P.x, g.z - P.z) > 6 && Math.hypot(ROV.x - P.x, ROV.z - P.z) > 5)) return "";
    const items = ROVUP.map((u) => {
      const l = rovL(u.id) + 1, nx = u.lv[l - 1], c = nx && rovCost(u, l), eraOk = era() >= l - 1;
      return `<button type="button" class="upg" data-rov="${u.id}" ${nx && eraOk && has(c) ? "" : "disabled"}>${u.name.toUpperCase()} ${nx ? "· LIVELLO " + ROMAN[l - 1] : "· AL MASSIMO"}<span>${nx ? (eraOk ? nx.txt : "serve l'era " + ERE[l - 1].name) + " · " + costStr(c) : u.lv[u.lv.length - 1].txt}</span></button>`;
    }).join("");
    return `<p class="muted">Officina del rover</p><div class="upgs">${items}</div>`;
  }
  // the rover: it lives in the garage; you drive it with the same controls you walk with
  const ROV = { here: false, on: false, x: 0, z: 0, yaw: 0, v: 0, spin: 0, bump: 0, col: { on: false }, nos: 0, boost: 0, shot: 0, tyaw: 0, flash: 0, tx: 0, ty: 0, tz: 0 };
  function parkRover(g) { const a = (g.r * Math.PI) / 2; ROV.x = g.x + Math.sin(a) * 0.2; ROV.z = g.z + Math.cos(a) * 0.2; ROV.yaw = a; ROV.v = 0; ROV.here = true; roverCol(); saveBase(); }
  function roverCol() { if (!ROV.col.r) ROV.col = addCol(ROV.x, ROV.z, 1.15, 2); ROV.col.x = ROV.x; ROV.col.z = ROV.z; ROV.col.on = ROV.here && !ROV.on; }
  function startRover() {
    ROV.on = false; ROV.here = false; ROV.col = { on: false }; ROV.v = 0; ROV.boost = 0; ROV.nos = rovS("nos") ? rovS("nos").tank : 0;
    const g = built.find((b) => b.d.id === "garage"); if (!g) return;
    if (OW.rover) { ROV.x = OW.rover.x; ROV.z = OW.rover.z; ROV.yaw = OW.rover.yaw; ROV.here = true; roverCol(); } else parkRover(g);
  }
  function enterRover() {
    if (!ROV.here || ROV.on || P.dead) return;
    ROV.on = true; ROV.v = 0; ROV.col.on = false; mining = false; placing = null; AIM.on = false;
    P.x = ROV.x; P.z = ROV.z; P.y = heightAt(P.x, P.z); P.yaw = ROV.yaw; P.vx = 0; P.vz = 0; P.vy = 0; P.charging = false;
    tone(180, 0.25, "sawtooth", 0.03); tone(260, 0.2, "sawtooth", 0.02, 0.15);
    sayOnce("rover", touchMode ? "Sei sul rover: la levetta di movimento guida, AZIONE ti fa scendere. Dentro l'ossigeno non cala." : "Sei sul rover: WASD guida, E ti fa scendere. Dentro l'ossigeno non cala, e lo sciame che investi si fa male.");
    syncControls();
  }
  function leaveRover() {
    if (!ROV.on) return;
    ROV.on = false; ROV.v = 0;
    const c = Math.cos(ROV.yaw), s2 = Math.sin(ROV.yaw);
    for (const [lx, lz] of [[-1.9, 0], [1.9, 0], [0, 2.8], [0, -2.8]]) { const x = ROV.x + lx * c + lz * s2, z = ROV.z - lx * s2 + lz * c; if (walkAt(x, z) > 0.6 && freeAt(x, z, 0.5)) { P.x = x; P.z = z; break; } }
    P.y = heightAt(P.x, P.z); roverCol(); saveBase(); syncControls();
  }
  function driveRover(p, dt) {
    p.inv = Math.max(0, p.inv - dt); p.hurtT -= dt; p.fireT -= dt; p.dodgeCd -= dt; p.heat = Math.max(0, p.heat - dt * 0.4); p.recoil = 0;
    if (shMax() > 0) { p.shT -= dt; if (p.shT <= 0) p.sh = Math.min(shMax(), p.sh + 16 * dt); }
    let mx = IN.mx, mz = IN.mz; const ml = Math.hypot(mx, mz); if (ml > 1) { mx /= ml; mz /= ml; }
    const cs = Math.sin(cam.yaw), cc = Math.cos(cam.yaw), wx = cs * mz - cc * mx, wz = cc * mz + cs * mx, wl = Math.hypot(wx, wz);
    let thr = 0; const gom = rovS("gom"), cor = rovS("cor"), vmax = rovS("mot") ? rovS("mot").v : 15;
    if (wl > 0.15) {
      const want = Math.atan2(wx, wz), ad = angDiff(ROV.yaw, want);
      if (Math.abs(ad) > 2.3 && ROV.v < 2) { thr = -wl * 0.45; ROV.yaw += clamp(angDiff(ROV.yaw, want + Math.PI), -1.4 * dt, 1.4 * dt); }
      else { thr = wl * Math.max(0.25, Math.cos(ad)); const tr = gom ? gom.turn : 2.2; ROV.yaw += clamp(ad, -tr * dt, tr * dt); }
    }
    // NOS: held (Space, or the NOS button) it pushes hard while the tank lasts; driving fills it again
    const nos = rovS("nos"), boosting = !!nos && IN.boost && thr > 0.3 && ROV.nos > 0;
    if (boosting) { ROV.nos = Math.max(0, ROV.nos - dt); if (ROV.boost <= 0) { tone(120, 0.5, "sawtooth", 0.03); noise(0.5, 0.04, 900, 1, 0, "bandpass"); } ROV.boost = 0.15; sayOnce("nos", "NOS! Tienilo premuto finché dura; guidando il serbatoio si riempie di nuovo."); }
    else if (nos) ROV.nos = Math.min(nos.tank, ROV.nos + dt * (Math.abs(ROV.v) > 4 ? 0.25 : 0.08));
    ROV.boost -= dt;
    ROV.v = damp(ROV.v, thr * vmax * (boosting ? 1.7 : 1), boosting ? 2.6 : thr ? 1.3 : 2.2, dt);
    const ox = p.x, oz = p.z, ex = Math.sin(ROV.yaw) * ROV.v * dt, ez = Math.cos(ROV.yaw) * ROV.v * dt;
    moveBody(p, ex, ez, 1.0);
    const moved = Math.hypot(p.x - ox, p.z - oz), meant = Math.hypot(ex, ez);
    if (meant > 0.05 && moved < meant * 0.5) { if (Math.abs(ROV.v) > 6 && ROV.bump <= 0) { ROV.bump = 0.6; shake = Math.max(shake, 0.25); noise(0.2, 0.05, 300, 1, 0, "lowpass"); } ROV.v *= gom ? gom.keep : 0.4; }
    ROV.bump -= dt;
    p.y = heightAt(p.x, p.z); p.vy = 0; p.grounded = true; p.vx = Math.sin(ROV.yaw) * ROV.v; p.vz = Math.cos(ROV.yaw) * ROV.v; p.spd = Math.abs(ROV.v); p.yaw = ROV.yaw;
    ROV.x = p.x; ROV.z = p.z; ROV.spin += (ROV.v * dt) / 0.45;
    if (p.spd > 5 && Math.random() < 0.5) emit(p.x - Math.sin(ROV.yaw) * 1.8 + fr(-0.8, 0.8), p.y + 0.2, p.z - Math.cos(ROV.yaw) * 1.8, fr(-1, 1), fr(0.5, 1.5), fr(-1, 1), 0.8, 0.5, PAL.dust[0], PAL.dust[1], PAL.dust[2], 0.6, 0, -1);
    if (p.spd > 1 && Math.random() < dt * 6) tone(70 + p.spd * 6, 0.12, "sawtooth", 0.008);
    // running over the swarm
    if (p.spd > 5) for (const e of EN) {
      if (!e.on || e.dead || e.type === "fly" || e.type === "gmoth" || e.type === "ray" || e.type === "jelly" || (e.runT || 0) > clock) continue;
      if (Math.hypot(e.x - p.x, e.z - p.z) > 1.3 + e.T.r) continue;
      e.runT = clock + 0.6; SPK[0] = e.x; SPK[1] = e.y + 0.6; SPK[2] = e.z;
      hurtEnemy(e, (30 + p.spd * 2) * (cor ? cor.ram : 1), Math.sin(ROV.yaw) * 1.5, Math.cos(ROV.yaw) * 1.5, SPK); ROV.v *= cor ? cor.slow : 0.75; shake = Math.max(shake, 0.2);
      sayOnce("runover", "Investito! Il muso del rover è corazzato, ma i corazzati sono duri: frena prima di sbatterci contro.");
    }
    const far = rovS("far"); if (OWDAY < 0.5) light(p.x + Math.sin(ROV.yaw) * (far ? 7 : 4), p.y + 1, p.z + Math.cos(ROV.yaw) * (far ? 7 : 4), far ? far.r : 10, 1.4, 1.3, 1.0);
    if (ROV.boost > 0) { const bx = p.x - Math.sin(ROV.yaw) * 2.1, bz = p.z - Math.cos(ROV.yaw) * 2.1; for (let k = 0; k < 4; k++) { const hot = k < 2; emit(bx + fr(-0.3, 0.3), p.y + 0.9, bz + fr(-0.3, 0.3), -Math.sin(ROV.yaw) * fr(4, 8), fr(0, 1), -Math.cos(ROV.yaw) * fr(4, 8), hot ? 0.3 : 0.5, hot ? 0.5 : 0.8, hot ? 0.5 : 1.4, hot ? 0.8 : 0.7, hot ? 1.6 : 0.3, 1, 1, 0); } light(bx, p.y + 1, bz, 6, 0.5, 0.8, 1.6); shake = Math.max(shake, 0.05); }
    // the turret on the roof: it shoots the nearest of the swarm
    const tor = rovS("tor");
    if (tor) {
      ROV.shot -= dt; ROV.flash -= dt; let tgt = null, bd = tor.range;
      for (const e of EN) { if (!e.on || e.dead) continue; const dd = Math.hypot(e.x - p.x, e.z - p.z); if (dd < bd) { bd = dd; tgt = e; } }
      if (tgt) {
        const want = Math.atan2(tgt.x - p.x, tgt.z - p.z); ROV.tyaw += angDiff(ROV.tyaw, want) * Math.min(1, dt * 8);
        if (ROV.shot <= 0 && Math.abs(angDiff(ROV.tyaw, want)) < 0.25) {
          ROV.shot = tor.cd; ROV.flash = 0.07; ROV.tx = tgt.x; ROV.ty = tgt.y + 0.6; ROV.tz = tgt.z;
          SPK[0] = tgt.x; SPK[1] = tgt.y + 0.6; SPK[2] = tgt.z; hurtEnemy(tgt, tor.dmg * (1 + 0.1 * up.dmg), Math.sin(ROV.tyaw) * 0.5, Math.cos(ROV.tyaw) * 0.5, SPK); tone(fr(700, 800), 0.05, "square", 0.015);
        }
      } else ROV.tyaw += angDiff(ROV.tyaw, ROV.yaw) * Math.min(1, dt * 3);
    }
    updateBase(dt); updateTasks(dt); updateEvents(dt); updateAnimals(dt);
    if (IN.act) { interact(); IN.act = false; }
    IN.dodge = false; IN.gren = false;
  }
  function drawRover() {
    if (!ROV.here || !Z.open) return;
    const c = Math.cos(ROV.yaw), s2 = Math.sin(ROV.yaw), x = ROV.x, z = ROV.z, y = heightAt(x, z);
    const hf = heightAt(x + s2 * 1.3, z + c * 1.3), hb = heightAt(x - s2 * 1.3, z - c * 1.3), hr = heightAt(x + c * 1.0, z - s2 * 1.0), hl = heightAt(x - c * 1.0, z + s2 * 1.0);
    const pitch = Math.atan2(hf - hb, 2.6), roll = Math.atan2(hr - hl, 2.0), bob = ROV.on ? Math.sin(clock * 9) * 0.02 * Math.min(1, Math.abs(ROV.v) / 4) : 0;
    const M = () => { const m = at(x, Math.max(y, (hf + hb) / 2) + bob, z, ROV.yaw); mRX(m, -pitch); mRZ(m, -roll); return m; };
    draw(ME.b_rover, M());
    for (const wz of [-1.2, 0, 1.2]) for (const wx of [-1.2, 1.2]) { const m = M(); mT(m, wx, 0.45, wz); mRX(m, ROV.spin); draw(ME.b_wheel, m); }
    if (rovS("tor")) { const m = M(); mT(m, 0, 1.55, -0.5); mRY(m, ROV.tyaw - ROV.yaw); mS(m, 0.6, 0.6, 0.6); draw(ME.b_turretH, m, 1, 1, 1, 1, ROV.flash > 0 ? 0.6 : 0); }
    if (ROV.flash > 0) { const sx = x + Math.sin(ROV.tyaw) * 0.7, sy = y + 1.9, sz = z + Math.cos(ROV.tyaw) * 0.7, dx = ROV.tx - sx, dy = ROV.ty - sy, dz = ROV.tz - sz, dd = Math.hypot(dx, dy, dz) || 1; const m = at(sx, sy, sz, Math.atan2(dx, dz)); mRX(m, -Math.asin(clamp(dy / dd, -1, 1))); mS(m, 0.04, 0.04, dd); mT(m, 0, 0, 0.5); draw(ME.wall, m, 1, 0.5, 0.3, 1, 0, 0, 2); }
  }
  // the deck of a stilt hut, where the astronaut stands (or -1e9)
  // and the roofs and the stairs, which hold you only when you come from about their height (py)
  function deckAt(x, z, py = 1e9) {
    let y = -1e9;
    for (const b of built) {
      if (b.deck && Math.abs(x - b.x) < 1.45 && Math.abs(z - b.z) < 1.45) y = Math.max(y, b.deck);
      else if (b.top !== undefined && Math.abs(x - b.x) < 1.02 && Math.abs(z - b.z) < 1.02 && py > b.top - 0.6) y = Math.max(y, b.top);
      else if (b.base !== undefined) {
        const a = (b.r * Math.PI) / 2, dx = x - b.x, dz = z - b.z, lx = dx * Math.cos(a) - dz * Math.sin(a), lz = dx * Math.sin(a) + dz * Math.cos(a);
        if (Math.abs(lx) > 0.95 || Math.abs(lz) > 1.08) continue;
        const h = b.base + ROOF_H * clamp((1 - lz) / 2, 0, 1); if (py > h - 0.6) y = Math.max(y, h);
      }
    }
    return y;
  }
  // slowed enemies: the frost turret and the trap (k = how fast they still move and act, for s seconds)
  function slowEnemy(e, k, s) { if (!(e.slow > 0) || k <= e.slowK) { e.slowK = k; } e.slow = Math.max(e.slow || 0, s); }
  // the stable: up to three grazers come to live around it, and now and then they dig up a mineral
  function freeGrazer(a) { a.pen = null; a.hx = a.ohx; a.hz = a.ohz; }
  function updatePen(b, y, dt) {
    let n = 0; for (const a of ANI) if (a.pen === b) n++;
    b.ad = (b.ad || 0) - dt;
    if (n < 3 && (b.ad <= 0 || !b.fresh)) {
      let best = null, bd = 160; for (const a of ANI) { if (a.k !== "g" || a.pen) continue; const dd = Math.hypot(a.x - b.x, a.z - b.z); if (dd < bd) { bd = dd; best = a; } }
      if (best) {
        const q = n * 2.1 + 0.6, hx = b.x + Math.sin(q) * 3.2, hz = b.z + Math.cos(q) * 3.2;
        best.pen = b; best.ohx = best.hx; best.ohz = best.hz; best.hx = hx; best.hz = hz; best.pt = fr(10, 50);
        if (!b.fresh && walkAt(hx, hz) > 1.2) { best.x = hx; best.z = hz; best.st = "graze"; best.t = fr(2, 6); }
        else { best.st = "walk"; best.tx = hx; best.tz = hz; best.t = 30; }
        if (b.fresh && Math.hypot(b.x - P.x, b.z - P.z) < 40) sayOnce("penIn", "Un brucatore ha trovato la stalla! Arriva al passo: non spaventarlo.");
      }
      b.ad = 20; if (n >= 2 || !best) b.fresh = true;
    }
    for (const a of ANI) {
      if (a.pen !== b || Math.hypot(a.x - b.x, a.z - b.z) > 9) continue;
      a.pt -= dt; if (a.pt > 0) continue; a.pt = baseN("lab") ? 30 : 60; // with Irene's lab they dig twice as often
      const m = MIN[MI[["fe", "cu", "qz", "ic"][(Math.random() * 4) | 0]]];
      if ((OW.inv[m.id] || 0) < cap()) { OW.inv[m.id] = (OW.inv[m.id] || 0) + 1; if (Math.hypot(a.x - P.x, a.z - P.z) < 30) popup(a.x, a.y + 2.2, a.z, "+1 " + m.name); }
    }
  }
  // teleporters: from one to any other, or back to the ship
  function openTele(from) {
    state = "shop"; keysUp(); if (document.pointerLockElement) document.exitPointerLock();
    menu = () => {
      const list = built.filter((b) => b.d.id === "tele" && b !== from).map((b) => `<button type="button" class="upg" data-tp="${built.indexOf(b)}">TELETRASPORTO<span>a ${Math.round(Math.hypot(b.x, b.z))} m dalla navetta</span></button>`).join("");
      showOverlay(`<h2>TELETRASPORTO</h2><div class="upgs"><button type="button" class="upg" data-tp="-1">LA NAVETTA<span>il centro della base</span></button>${list}</div><button class="start" data-close>RESTA QUI</button>`, true);
    };
    menu(); syncControls();
  }
  function teleport(i) {
    const b = built[i], x = b ? b.x + 1.8 : 5, z = b ? b.z + 1.8 : 9, ox = P.x, oz = P.z;
    burst(P.x, P.y + 1, P.z, 30, 3, 0.8, 0.4, [0.5, 1, 1], 1, -2);
    P.x = x; P.z = z; P.y = heightAt(x, z); cam.snap = true; closeShop(); SND.beacon(); crewHop(ox, oz);
    burst(P.x, P.y + 1, P.z, 30, 3, 0.8, 0.4, [0.5, 1, 1], 1, -2);
  }
  let AZ = 0; // the zone whose look is around the player: the biome on the open planet
  function buildZone(i) {
    ZI = i; Z = ZONES[i]; ZK = Z.src !== undefined ? Z.src : i; R = mulberry(Z.seed * 97 + 5);
    sizeGrids(Z.half || 72, Z.chunks || 6); AZ = Z.open ? 0 : ZI;
    const P = Z.pal; PAL = P;
    ceilOn = !!Z.cave; cols.length = 0;
    for (let j = 0; j < WN; j++) for (let k = 0; k < WN; k++) WG[j * WN + k] = walkRaw(k - HALF, j - HALF);
    for (let j = 0; j < NV; j++) for (let k = 0; k < NV; k++) {
      const x = k * CELL - HALF, z = j * CELL - HALF, w = walkAt(x, z), h = heightRaw(x, z, w); HG[j * NV + k] = h;
      if (ceilOn) CG[j * NV + k] = Math.max(h + 0.5 - smooth(-4, 2, w) * 99, 8.4 + 3.6 * fbm(x * 0.06, z * 0.06, Z.seed + 9) + smooth(2, 10, w) * 1.5 - smooth(0, -6, w) * 5);
      // an open point in the roof: the ceiling bends up into a funnel round the hole, and over the hole there is none (the sky)
      if (ceilOn && Z.hole) { const d = Math.hypot(x - Z.hole[0], z - Z.hole[1]), r = Z.hole[2]; CG[j * NV + k] += smooth(r + 4, r, d) * 18 + smooth(r, r - 1.5, d) * 900; }
    }
    if (Z.open) owGenerate();
    // keep the key places clear of scenery
    keep = [[Z.start[0], Z.start[1], 5]];
    if (Z.sites) for (const s of Z.sites) keep.push([s.x, s.zz, 9]);
    if (Z.veins) for (const v of Z.veins) keep.push([v.x, v.z, 2.2]);
    for (const b of Z.beacons) keep.push([b[0], b[1], 3.5]);
    for (const c of Z.crystals) keep.push([c[0], c[1], 3]);
    for (const r of Z.rares) keep.push([r[0], r[1], 3]);
    if (Z.crate) keep.push([Z.crate[0], Z.crate[1], 3]);
    if (Z.piece) keep.push([Z.piece[0], Z.piece[1], 6]);
    for (const g of Z.groups) keep.push([g.x, g.z, 4]); for (const g of Z.groups) if (g.nest) keep.push([g.nest[0], g.nest[1], 3]);
    if (Z.pylons) for (const p of Z.pylons) keep.push([p[0], p[1], 5]);
    if (Z.pads) { keep.push([0, 18, 14]); keep.push([0, -38, 10]); }
    if (Z.runes) for (const q of Z.runes) keep.push([q[0], q[1], 2.5]);
    if (Z.portal) keep.push([Z.portal[0], Z.portal[1] - 1, 6]);
    if (Z.shrines) for (const q of Z.shrines) keep.push([q.x, q.z, 7.5]);
    if (Z.drone) for (const w of Z.drone.wp) keep.push([w[0], w[1], 3]);
    if (Z.boss) keep.push([0, 0, 20]);
    if (Z.shells) for (const q of Z.shells) keep.push([q[0], q[1], 3.5]);
    if (Z.rods) for (const q of Z.rods) keep.push([q[0], q[1], 3]);
    if (Z.pods) for (const q of Z.pods) keep.push([q[0], q[1], 2]);
    if (Z.bulbs) for (const q of Z.bulbs) keep.push([q[0], q[1], 4]);
    if (Z.vents) for (const q of Z.vents) { keep.push([q[0], q[1], 2.6]); keep.push([q[2], q[3], 2]); }
    if (Z.anchors) for (const q of Z.anchors) keep.push([q[0], q[1], 4.2]);
    if (Z.pillars) for (const q of Z.pillars) keep.push([q[0], q[1], 2.5]);
    if (Z.shelters) for (const q of Z.shelters) keep.push([q[0], q[1], 3.2]);
    if (Z.lux) for (const q of Z.lux) { if (q.src) keep.push([q.src[0], q.src[1], 2.5]); for (const p of q.prisms) keep.push([p[0], p[1], 2.2]); if (q.gate) keep.push([q.gate[0], q.gate[1], 5]); for (const b of q.blocks || []) keep.push([b[0], b[1], b[2] + 1]); }
    if (Z.heart) keep.push([Z.heart[0], Z.heart[1], 3]);
    if (Z.lenses) { keep.push([0, 0, 8]); keep.push([-37, 48, 6]); for (const q of Z.lenses) keep.push([q[0], q[1], 3]); }
    if (Z.faroPil) { keep.push([0, 0, 5]); for (const q of Z.faroPil) keep.push([q[0], q[1], 2.2]); }
    if (Z.arPil) { keep.push([0, 0, 3.5]); for (const q of Z.arPil) keep.push([q[0], q[1], 2.2]); }
    if (Z.mouth) keep.push([Z.mouth[0], Z.mouth[1], 6]);
    if (Z.ship) keep.push([Z.ship[0], Z.ship[1], liftShip() ? 13 : 7]); // more room around the ship that takes off, for the camera of the scene
    for (const b of chunkB) b.reset();
    buildTerrain();
    if (Z.open) {
      // each biome is decorated like the mission zone it comes from, only inside its own region
      for (let k = 0; k < 5; k++) {
        PAL = ZONES[BIO[k].z].pal; SCAT.k = k === 0 ? 2.2 : 1.5; SCAT.tries = 140; SCAT.reg = (x, z) => bioAt(x, z) === k;
        decorate(BIO[k].z);
      }
      PAL = P; SCAT.k = 1; SCAT.tries = 30; SCAT.reg = null;
    } else decorate();
    if (Z.ship) shipInto(chunkOf(Z.ship[0], Z.ship[1]), Z.ship[0], Z.ship[1], Z.ship[2], Z.ship[3]);
    // static props of the objectives
    for (const b of Z.beacons) addCol(b[0], b[1], 0.6, 3);
    if (Z.pylons) for (const p of Z.pylons) addCol(p[0], p[1], 1.1, 5);
    if (Z.tablet) addCol(Z.tablet[0], Z.tablet[1], 0.9, 2);
    if (Z.pads) for (const p of Z.pads) { const a = Math.atan2(p[0], p[1] - 18); addCol(p[0] + Math.sin(a) * 2.6, p[1] + Math.cos(a) * 2.6, 0.5, 3); }
    // upload the chunks
    for (const c of chunks) if (c.vbo) gl.deleteBuffer(c.vbo);
    chunks.length = 0;
    for (let k = 0; k < CH * CH; k++) {
      const m = chunkB[k].upload(), cx = ((k % CH) + 0.5) * CSZ - HALF, cz = (Math.floor(k / CH) + 0.5) * CSZ - HALF;
      chunks.push({ vbo: m.vbo, n: m.n, x: cx, z: cz });
      chunkB[k].v = [];
    }
    if (farMesh && farMesh.vbo) gl.deleteBuffer(farMesh.vbo);
    farMesh = buildFar();
    buildWater();
    frameColors();
    R = mulberry(Date.now() & 0xffff);
  }

