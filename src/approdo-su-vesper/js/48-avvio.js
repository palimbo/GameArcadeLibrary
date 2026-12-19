  // ---------- start ----------
  if (gl) { loadRigs(); loadAnims(); buildMeshes(); buildZone(0); frameColors(); P.x = ZONES[0].start[0] + 1; P.z = ZONES[0].start[1] - 2; P.y = heightAt(P.x, P.z); P.yaw = 2.6; cam.yaw = 2.2; }
  resize();
  showTitle();
  requestAnimationFrame(frame);
})();
