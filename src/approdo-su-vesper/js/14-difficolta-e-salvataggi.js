  // =====================================================================
  // 7. Difficulty, upgrades, saved progress
  // =====================================================================
  const DIFFICULTIES = {
    facile: { label: "FACILE", color: "#7ee0a0", desc: "nemici più deboli e meno numerosi, mira molto assistita, 5 riserve", ehp: 0.7, edmg: 0.55, count: 0.7, assist: 0.22, tassist: 0.6, lives: 5, mul: 1 },
    normale: { label: "NORMALE", color: "#7ef0d8", desc: "3 riserve, un po' di mira assistita", ehp: 1, edmg: 1, count: 1, assist: 0.1, tassist: 0.45, lives: 3, mul: 1.25 },
    difficile: { label: "DIFFICILE", color: "#ff6a5a", desc: "nemici tosti e numerosi, quasi nessun aiuto, 2 riserve", ehp: 1.35, edmg: 1.4, count: 1.35, assist: 0, tassist: 0.3, lives: 2, mul: 1.5 },
  };
  const DIFF_IDS = Object.keys(DIFFICULTIES);
  const DIFF_KEY = "vesp-difficulty", SAVE_KEY = "vesp-save";
  const bestKey = (id) => `vesp-best-${id}`;
  let difficulty = DIFFICULTIES[load(DIFF_KEY)] ? load(DIFF_KEY) : "normale";
  let diff = DIFFICULTIES[difficulty];
  const UPG = [
    { id: "dmg", name: "Danno", desc: "colpi più forti", max: 3, cost: [12, 24, 40] },
    { id: "rate", name: "Cadenza", desc: "spari più rapidi, meno calore", max: 3, cost: [12, 24, 40] },
    { id: "hp", name: "Salute", desc: "+25 di salute massima", max: 3, cost: [10, 22, 36] },
    { id: "gren", name: "Granate", desc: "+1 granata, scoppio più ampio", max: 2, cost: [14, 30] },
    { id: "sh", name: "Scudo", desc: "uno scudo che si ricarica", max: 2, cost: [18, 36] },
  ];
  let up = { dmg: 0, rate: 0, hp: 0, gren: 0, sh: 0 };
  // ORA's shop, the second page of the beacon (45-menu): where the crystals go once the upgrades are full.
  // Suits to wear (bought once, then worn for free, kept in OW.suits), rare minerals on the open planet, a lost reserve back.
  // t: the colour the astronaut's rig is multiplied by; c: the swatch in the menu
  const SUITS = [
    { id: "bianca", name: "Bianca", cost: 0, t: [1, 1, 1], c: "#e8eef0" },
    { id: "ambra", name: "Ambra", cost: 80, t: [1.15, 0.78, 0.42], c: "#f0a050" },
    { id: "corallo", name: "Corallo", cost: 120, t: [1.2, 0.58, 0.52], c: "#f07a6a" },
    { id: "smeraldo", name: "Smeraldo", cost: 160, t: [0.5, 1.05, 0.68], c: "#5ed08a" },
    { id: "notte", name: "Notte", cost: 220, t: [0.42, 0.48, 0.72], c: "#4a5a9a" },
    { id: "cosmo", name: "Cosmo", cost: 300, t: [0.85, 0.55, 1.2], c: "#b07af0" },
    { id: "astrea", name: "Oro di Astrea", cost: 450, t: [1.3, 1.08, 0.5], c: "#ffd060" },
  ];
  // Bruno's workshop (19d): the gear of the astronaut improved with minerals, three levels each, level k needs the era k - 1;
  // the cost of level k is k times "cost". The levels are in OW.bru, so they count in the missions and on the other planets too.
  const BRU = [
    { id: "canna", name: "Canna rinforzata", k: "dmg", lv: [{ v: 0.08, txt: "il blaster fa l'8% di danni in più" }, { v: 0.16, txt: "il 16% di danni in più" }, { v: 0.25, txt: "il 25% di danni in più" }], cost: { fe: 4, cu: 4, ti: 1 } },
    { id: "freddo", name: "Raffreddamento", k: "heat", lv: [{ v: 0.12, txt: "il blaster si scalda il 12% in meno" }, { v: 0.22, txt: "si scalda il 22% in meno" }, { v: 0.3, txt: "si scalda il 30% in meno" }], cost: { cu: 4, ic: 5 } },
    { id: "piastre", name: "Piastre della tuta", k: "hp", lv: [{ v: 10, txt: "+10 di salute massima" }, { v: 20, txt: "+20 di salute massima" }, { v: 30, txt: "+30 di salute massima" }], cost: { fe: 6, qz: 2, am: 1 } },
    { id: "bombole", name: "Bombole grandi", k: "o2", lv: [{ v: 0.15, txt: "su Vesper l'ossigeno dura il 15% in più" }, { v: 0.3, txt: "dura il 30% in più" }, { v: 0.5, txt: "dura la metà in più" }], cost: { ic: 4, qz: 3 } },
  ];
  const BRUI = {}; BRU.forEach((u) => (BRUI[u.id] = u));
  const bruL = (id) => Math.min(BRUI[id].lv.length, (OW.bru || {})[id] || 0);
  const bruV = (id) => (bruL(id) ? BRUI[id].lv[bruL(id) - 1].v : 0); // what the level gives, 0 without it
  // Nico's kitchen (19e): one dish a day, it lasts until the next morning (OW.meal = { k, d }: which one, on which day)
  const MEALS = [
    { id: "stufato", name: "Stufato di funghi", v: 25, txt: "+25 di salute massima fino a domani", cost: { ic: 2, qz: 2 } },
    { id: "spiedini", name: "Spiedini piccanti", v: 0.15, txt: "il blaster fa il 15% di danni in più fino a domani", cost: { cu: 2, ic: 2 } },
    { id: "tisana", name: "Tisana di ghiaccio", v: 0.35, txt: "su Vesper l'ossigeno dura il 35% in più fino a domani", cost: { ic: 3, fe: 1 } },
  ];
  const mealV = (id) => (OW.meal && OW.meal.k === id && OW.meal.d === Math.floor(OW.day || 0) ? MEALS.find((m) => m.id === id).v : 0);
  const SHOP_MIN = [{ id: "ti", n: 5, cost: 50 }, { id: "am", n: 5, cost: 60 }];
  const LIFE_COST = 40;
  const suitOf = () => SUITS.find((q) => q.id === OW.suit) || SUITS[0];
  const suitHas = (id) => id === "bianca" || (OW.suits || []).includes(id);
  const boltDmg = () => 10 * (1 + 0.32 * up.dmg) * (1 + qB("dmg")) * (1 + bruV("canna")) * (1 + mealV("spiedini"));
  const fireInt = () => 1 / ((6.5 + 1.6 * up.rate) * (1 + qB("rate")));
  const heatPer = () => 0.072 * (1 - 0.13 * up.rate) * (1 - bruV("freddo"));
  // the side missions (19b) add their rewards to these: health, grenades, shield, damage
  // the base helps everywhere: greenhouses give health, a store one more grenade, the workbench cheaper upgrades, the radar shows the secrets
  const baseN = (id) => (OW.base || []).filter((o) => o.t === id).length;
  const maxHp = () => 100 + 25 * up.hp + 10 * Math.min(2, baseN("green")) + (cmfTier() >= 1 ? 15 : 0) + (era() >= 4 ? 15 : 0) + qB("hp") + bruV("piastre") + mealV("stufato");
  const grenMax = () => 3 + up.gren + (baseN("store") ? 1 : 0) + qB("gren");
  const upCost = (u, lv) => Math.ceil(u.cost[lv] * (baseN("bench") ? 0.8 : 1));
  const grenR = () => 4.6 + 0.7 * up.gren;
  const shMax = () => [0, 30, 55][up.sh] + qB("sh");
  function readSave() { try { const s = JSON.parse(load(SAVE_KEY)); return s && typeof s.z === "number" && s.z >= 0 && s.z < ZONES.length ? s : null; } catch { return null; } }

