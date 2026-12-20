  // =====================================================================
  // 9. ORA's voice (short messages on the radio)
  // =====================================================================
  const msgQ = []; let msgCur = "", msgT = 0, msgDur = 0;
  function tok(s) {
    const T = touchMode;
    return s
      .replace("@move", T ? "Cammina con la levetta a sinistra." : "Muoviti con W A S D.")
      .replace("@shoot", T ? "Trascina la levetta a destra: mira e spara finché la tieni. Se il blaster scotta, lascialo raffreddare." : "Mira col mouse e tieni premuto il clic per sparare. Se il blaster scotta, lascialo raffreddare.")
      .replace("@dodge", T ? "Il tasto SCATTO ti fa schivare: per un attimo niente ti tocca." : "Con Spazio fai uno scatto: per un attimo niente ti tocca.")
      .replace("@gren", T ? "GRANATA: tieni premuto per lanciarla più lontano." : "Q lancia una granata: tieni premuto per tirarla più lontano.")
      .replace("@act", T ? "il tasto AZIONE" : "E");
  }
  function say(s, now = false) { if (now) msgQ.length = 0, (msgT = msgDur); msgQ.push(tok(s)); }
  function sayOnce(id, s) { if (seen[id]) return; seen[id] = 1; say(s); }
  function updateMessages(dt) {
    msgT += dt;
    if (msgT >= msgDur && msgQ.length) { msgCur = msgQ.shift(); msgT = 0; msgDur = Math.max(3.4, msgCur.length * 0.06); SND.ora(); }
    else if (msgT >= msgDur + 0.4) msgCur = "";
  }

