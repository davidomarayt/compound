import { createHash, randomBytes } from 'node:crypto';
const ORIGINS = new Set(['https://compound.ie', 'https://www.compound.ie']);
const PLACEMENTS = new Set(['home','article','tool','popup','club','inline']);
const TOPICS = new Set(['general','pia','mortgages','pensions','tax','investing']);
const MAX_WINDOW = 600000;
const salt = randomBytes(32);
const attempts = new Map();
let windowStart = 0, total = 0;
function rateAllowed(req, now) {
  // Best-effort per-instance throttle, not a durable distributed rate limiter.
  if (now - windowStart >= MAX_WINDOW) { attempts.clear(); windowStart = now; total = 0; }
  const ip = String(req.headers['x-vercel-forwarded-for'] || req.headers['x-forwarded-for'] || 'unknown').split(',')[0].trim();
  const key = createHash('sha256').update(salt).update(ip).digest('hex');
  const count = attempts.get(key) || 0;
  if (count >= 8 || total >= 80) return false;
  attempts.set(key, count + 1);
  total++;
  return true;
}
export function subscriptionPayload(body) {
  const {email, consent, website, placement, topic} = body || {};
  if (typeof email !== 'string' || email.length > 254 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim()) || consent !== true || website) return null;
  const safePlacement = PLACEMENTS.has(placement) ? placement : 'inline';
  const safeTopic = TOPICS.has(topic) ? topic : 'general';
  return {email: email.trim(), double_opt_override: 'off', send_welcome_email: true,
    reactivate_existing: false, utm_source: 'compound.ie', utm_medium: 'website',
    utm_campaign: 'compound_club_' + safeTopic, utm_content: safePlacement};
}
export function createHandler({fetcher = globalThis.fetch, env = process.env, allowRate = rateAllowed} = {}) {
  return async function handler(req, res) {
    const origin = req.headers.origin;
    if (!ORIGINS.has(origin)) return res.status(403).json({error: 'Origin not allowed'});
    res.setHeader('Access-Control-Allow-Origin', origin);
    res.setHeader('Vary', 'Origin');
    res.setHeader('Access-Control-Allow-Methods', 'POST, OPTIONS');
    res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
    res.setHeader('Cache-Control', 'no-store');
    if (req.method === 'OPTIONS') return res.status(204).end();
    if (req.method !== 'POST') return res.status(405).end();
    const payload = subscriptionPayload(req.body);
    if (!payload) return res.status(400).json({error: 'Enter a valid email and confirm consent.'});
    if (!allowRate(req, Date.now())) { res.setHeader('Retry-After', '600'); return res.status(429).json({error: 'Please try again later.'}); }
    if (!env.BEEHIIV_API_KEY || !env.BEEHIIV_PUBLICATION_ID) return res.status(503).json({error: 'Signup unavailable. Try again later.'});
    try {
      const r = await fetcher('https://api.beehiiv.com/v2/publications/' + encodeURIComponent(env.BEEHIIV_PUBLICATION_ID) + '/subscriptions', {
        method: 'POST', headers: {Authorization: 'Bearer ' + env.BEEHIIV_API_KEY, 'Content-Type': 'application/json'},
        body: JSON.stringify(payload), signal: AbortSignal.timeout(10000)
      });
      if (!r.ok) return res.status(r.status === 429 ? 429 : 502).json({error: 'Signup unavailable. Try again later.'});
      const result = await r.json();
      const status = result?.data?.status;
      if (!result?.data?.id || !['active','validating','pending'].includes(status)) return res.status(502).json({error: 'Signup could not be completed.'});
      return res.status(200).json({ok: true, subscription_status: status});
    } catch (_) {
      return res.status(502).json({error: 'Signup unavailable. Try again later.'});
    }
  };
}
export default createHandler();
