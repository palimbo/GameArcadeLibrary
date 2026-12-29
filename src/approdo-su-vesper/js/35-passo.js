  // =====================================================================
  // 16. One step of the game
  // =====================================================================
  let objTick = 0;
  function update(dt) {
    clock += dt;
    nLI = 0;
    if (state !== "play") { updateParticles(dt); return; }
    zoneT += dt;
    if (LIFT.on) { updateLift(dt); updateParticles(dt); flashT = 0; return; }
    readInput();
    updatePlayer(dt);
    updateCamera(dt);
    updateAim();
    groupTriggers();
    updateTide(dt);
    updateBolts(dt); updateEnemies(dt); updateVoices(dt); updateShots(dt); updateGrenades(dt); updatePickups(dt); updateZoneObjects(dt);
    const bdt = Z.secret !== undefined ? dt * SECRET_K.spd : dt; // the bosses of the secret zones are quicker
    updateBoss(bdt); updateLev(bdt); updateStorm(dt); updateNembo(bdt); updateSwamp(dt); updateGorgo(bdt); updateSky(dt); updateVelara(bdt); updateDune(dt); updateDivo(bdt); updateLux(dt); updateColosso(bdt); updateFaro(bdt); updateArena(dt);
    updateParticles(dt); updateSteps(); updateQuests(dt); updateMessages(dt);
    for (const p of POP) if (p.on) { p.t += dt; p.y += dt * 1.2; if (p.t > 1.1) p.on = false; }
    flashT = Math.max(0, flashT - dt);
    if ((objTick -= dt) <= 0) { objTick = 0.15; objTarget(OBJ); taskTarget(TOBJ); questTarget(QOBJ); }
    if (ending > 0) { ending += dt; if (liftShip() && !P.dead) { if (ending > 0.8) liftStart(); } else if (ending > 3.5) finishAdventure(); }
    if (P.charging) { grenadeTarget(_gt); }
  }
  const _gt = [0, 0, 0];
  function updateParticles(dt) {
    for (let i = 0; i < PMAX; i++) {
      if (pL[i] <= 0) continue; pL[i] -= dt;
      pVY[i] -= pGr[i] * dt; const dr = 1 - dt * 1.5; pVX[i] *= dr; pVZ[i] *= dr;
      pX[i] += pVX[i] * dt; pY[i] += pVY[i] * dt; pZ[i] += pVZ[i] * dt;
    }
  }

