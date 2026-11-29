// Captures du ticket v2-ecran-match/22d : node 22d-captures.cjs <url> <dossier figées> <dossier sortie> <étiquette>
// Même trace figée (22-trace-figee.json), lecture mise en pause 85 s après le lancement (bouton « Pause »), image
// figée vérifiée, puis 6 tailles d'écran sur la même page ; contrôle fonctionnel : clic joueur, survol banc.
const fs = require("fs");
const { chromium } = require(require.resolve("playwright", { paths: [process.cwd(), "/opt/node_modules", "/usr/lib/node_modules"] }));
let res0;
(async () => {
  const [base, dir, out, label] = process.argv.slice(2);
  const clubs = fs.readFileSync(`${dir}/clubs.json`, "utf8");
  const names = JSON.parse(fs.readFileSync(`${dir}/names.json`, "utf8"));
  const lineups = { [names.home]: fs.readFileSync(`${dir}/lineup-home.json`, "utf8"), [names.away]: fs.readFileSync(`${dir}/lineup-away.json`, "utf8") };
  const trace = JSON.parse(fs.readFileSync(`${dir}/trace.json`, "utf8"));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
  await page.route("**/api/**", async (route) => {
    const url = new URL(route.request().url());
    const json = (body) => route.fulfill({ status: 200, contentType: "application/json", body });
    if (url.pathname === "/api/clubs") return json(clubs);
    if (url.pathname === "/api/v2/lineup") return json(lineups[url.searchParams.get("club")]);
    if (url.pathname === "/api/v2/matches/start") return json(JSON.stringify({ id: "fps" }));
    if (url.pathname === "/api/v2/matches/fps") {
      const q = (k) => Number(url.searchParams.get(k) || 0);
      return json(JSON.stringify({ ...trace, done: true, error: null, first_tick: q("from_tick"),
        ticks: trace.ticks.slice(q("from_tick")), ball_track: trace.ball_track.slice(q("from_ball")), events: trace.events.slice(q("from_event")) }));
    }
    return route.fulfill({ status: 404, body: "{}" });
  });
  await page.goto(`${base}/v2`);
  await page.getByRole("button", { name: "Lancer le match" }).click();
  await page.mouse.move(1, 1);
  await page.waitForSelector("svg circle", { state: "attached", timeout: 60000 });
  await page.waitForTimeout(85000);
  // lecture mise en pause (bouton « Pause »), puis le pointeur remis hors du terrain : image figée pour toutes les tailles
  const pause = page.getByRole("button", { name: "Pause" });
  if (await pause.count()) await pause.click();
  await page.mouse.move(1, 1);
  await page.waitForTimeout(1500);
  const t0 = await page.screenshot(); await page.waitForTimeout(2000); const t1 = await page.screenshot();
  res0 = { fige: Buffer.compare(t0, t1) === 0, pause: await pause.count() };
  const res = { label, sizes: {}, ...res0 };
  for (const [w, h] of [[1280, 800], [1920, 1080], [1366, 768], [1024, 768], [390, 844], [1280, 801]]) {
    await page.setViewportSize({ width: w, height: h });
    await page.waitForTimeout(1500);
    await page.screenshot({ path: `${out}/${label}-${w}x${h}.png` });
    res.sizes[`${w}x${h}`] = await page.evaluate(() => [...document.querySelectorAll("[data-pitch-layer]")].map((s) => {
      const r = s.getBoundingClientRect(); return [s.dataset.pitchLayer, r.x, r.y, r.width, r.height].join(",");
    }));
  }
  // fonctionnel, à 1280 × 801 : survol d'un siège de banc (couche du fond) et clic sur un joueur (couche du jeu)
  res.fonctionnel = await page.evaluate(() => {
    const seat = [...document.querySelectorAll("title")].find((t) => t.textContent === "Entraîneur")?.parentElement;
    const r = seat?.getBoundingClientRect();
    const hit = r && document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
    const g = document.querySelector('[data-pitch-layer="jeu"] g[style*="cursor"]');
    const rp = g?.querySelector("circle")?.getBoundingClientRect();
    const hitP = rp && document.elementFromPoint(rp.x + rp.width / 2, rp.y + rp.height / 2);
    return { banc: hit ? hit.closest("g")?.querySelector("title")?.textContent ?? hit.tagName : null, banc_couche: hit?.closest("[data-pitch-layer]")?.dataset.pitchLayer,
      joueur_touche: !!(hitP && g.contains(hitP)) };
  });
  fs.writeFileSync(`${out}/${label}.json`, JSON.stringify(res, null, 1));
  console.log(JSON.stringify(res));
  await browser.close();
})();
