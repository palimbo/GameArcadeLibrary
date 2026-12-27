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
  const SHOP_MIN = [{ id: "ti", n: 5, cost: 50 }, { id: "am", n: 5, cost: 60 }];
  const LIFE_COST = 40;
  const suitOf = () => SUITS.find((q) => q.id === OW.suit) || SUITS[0];
  const suitHas = (id) => id === "bianca" || (OW.suits || []).includes(id);
  const boltDmg = () => 10 * (1 + 0.32 * up.dmg) * (1 + qB("dmg"));
  const fireInt = () => 1 / (6.5 + 1.6 * up.rate);
  const heatPer = () => 0.072 * (1 - 0.13 * up.rate);
  // the side missions (19b) add their rewards to these: health, grenades, shield, damage
  // the base helps everywhere: greenhouses give health, a store one more grenade, the workbench cheaper upgrades, the radar shows the secrets
  const baseN = (id) => (OW.base || []).filter((o) => o.t === id).length;
  const maxHp = () => 100 + 25 * up.hp + 10 * Math.min(2, baseN("green")) + (cmfTier() >= 1 ? 15 : 0) + (era() >= 4 ? 15 : 0) + qB("hp");
  const grenMax = () => 3 + up.gren + (baseN("store") ? 1 : 0) + qB("gren");
  const upCost = (u, lv) => Math.ceil(u.cost[lv] * (baseN("bench") ? 0.8 : 1));
  const grenR = () => 4.6 + 0.7 * up.gren;
  const shMax = () => [0, 30, 55][up.sh] + qB("sh");
  function readSave() { try { const s = JSON.parse(load(SAVE_KEY)); return s && typeof s.z === "number" && s.z >= 0 && s.z < ZONES.length ? s : null; } catch { return null; } }

