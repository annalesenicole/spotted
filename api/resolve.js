// follows a shared short map link (google / apple) to its full address
const { err, body, need, handler } = require('../lib/core');
const ok = h => h === 'goo.gl' || h === 'maps.app.goo.gl' || h === 'maps.apple.com' || h === 'maps.apple' || /^([a-z0-9-]+\.)*google\.com$/.test(h);
module.exports = handler(async (req, res) => {
  if (req.method !== 'POST') throw err(405, 'post only');
  need(req);
  let u;
  try { u = new URL(String(body(req).url || '')); } catch (e) { throw err(400, 'not a link'); }
  for (let i = 0; i < 6; i++) {
    if (u.protocol !== 'https:' || u.port || !ok(u.hostname)) throw err(400, 'only google or apple maps links');
    const cont = u.hostname === 'consent.google.com' && u.searchParams.get('continue');
    if (cont) { u = new URL(cont); continue; }
    if (u.hostname.endsWith('google.com') && /\/maps\/(place|search)\//.test(u.pathname)) break;
    const r = await fetch(u, { redirect: 'manual', signal: AbortSignal.timeout(6000), headers: { 'user-agent': 'Mozilla/5.0' } });
    const next = r.headers.get('location');
    if (r.body) r.body.cancel().catch(() => {});
    if (!next) break;
    u = new URL(next, u);
  }
  if (!ok(u.hostname)) throw err(400, 'only google or apple maps links');
  res.json({ url: u.href });
});
