// Approdo su Vesper: a third-person adventure in real 3D (hand-written WebGL, no libraries).
// The astronaut is seen from behind the shoulder; four zones and a final boss.
// Hall conventions: records in "vesp-best-<difficulty>", the difficulty in "vesp-difficulty",
// the adventure's progress in "vesp-save"; menus in #overlay ([data-start] / [data-resume]);
// "sala:termina" ends the game like a game over; feats through "sala:impresa".
(() => {
  "use strict";

