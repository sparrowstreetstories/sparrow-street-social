// Sparrow Street gifts: one-off and monthly, by card, through Stripe Checkout.
// The website posts an amount; this asks Stripe for a hosted checkout page and sends the giver there.
// Card details only ever go to Stripe. Secrets live in Cloudflare, never here: STRIPE_SECRET_KEY, TURNSTILE_SECRET.
// Optional variable: PREVIEW_ORIGIN (e.g. http://localhost:8125), only while testing.

const SITE = 'https://sparrowstreetstories.com';
const ORIGINS = [SITE, 'https://www.sparrowstreetstories.com'];
const MIN_PENCE = 100; // £1
const MAX_PENCE = 1_000_000; // £10,000

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/' && request.method === 'GET') return Response.redirect(`${SITE}/support`, 302);

    const origin = request.headers.get('Origin') || '';
    const allowed = ORIGINS.includes(origin) || (Boolean(env.PREVIEW_ORIGIN) && origin === env.PREVIEW_ORIGIN);
    const cors = allowed
      ? { 'Access-Control-Allow-Origin': origin, 'Access-Control-Allow-Methods': 'POST, OPTIONS', 'Access-Control-Allow-Headers': 'Accept', Vary: 'Origin' }
      : {};
    const reply = (status, body) => Response.json(body, { status, headers: cors });

    if (url.pathname !== '/checkout') return reply(404, { ok: false, error: 'not_found' });
    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors });
    if (request.method !== 'POST') return reply(405, { ok: false, error: 'method' });
    if (!allowed) return reply(403, { ok: false, error: 'origin' });
    if (!env.STRIPE_SECRET_KEY || !env.TURNSTILE_SECRET) return reply(503, { ok: false, error: 'not_configured' });

    let form;
    try { form = await request.formData(); } catch { return reply(400, { ok: false, error: 'bad_request' }); }

    const frequency = String(form.get('frequency') || '');
    if (frequency !== 'monthly' && frequency !== 'once') return reply(422, { ok: false, error: 'frequency' });

    const raw = String(form.get('amount') || '').trim();
    const pence = /^\d{1,5}(\.\d{1,2})?$/.test(raw) ? Math.round(Number(raw) * 100) : NaN;
    if (!(pence >= MIN_PENCE && pence <= MAX_PENCE)) return reply(422, { ok: false, error: 'amount' });

    // Spam check, so scripts can't open checkouts in bulk to test stolen cards.
    const check = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', {
      method: 'POST',
      body: new URLSearchParams({ secret: env.TURNSTILE_SECRET, response: String(form.get('cf-turnstile-response') || '').slice(0, 4096), remoteip: request.headers.get('CF-Connecting-IP') || '' }),
    }).then((r) => r.json()).catch(() => ({ success: false }));
    if (!check.success) return reply(403, { ok: false, error: 'turnstile' });

    const res = await fetch('https://api.stripe.com/v1/checkout/sessions', {
      method: 'POST',
      headers: { Authorization: `Bearer ${env.STRIPE_SECRET_KEY}`, 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams(session(pence, frequency === 'monthly')),
    }).catch(() => null);
    const data = res ? await res.json().catch(() => ({})) : {};
    if (!res || !res.ok || !data.url) {
      console.error('stripe checkout failed', res && res.status, data.error && data.error.message);
      return reply(502, { ok: false, error: 'stripe' });
    }
    return reply(200, { ok: true, url: data.url });
  },
};

function session(pence, monthly) {
  const pounds = (pence / 100).toFixed(pence % 100 ? 2 : 0);
  const common = {
    locale: 'en-GB',
    'line_items[0][quantity]': '1',
    'line_items[0][price_data][currency]': 'gbp',
    'line_items[0][price_data][unit_amount]': String(pence),
    // Show and charge exactly the £ amount the giver chose (no automatic local-currency conversion).
    'adaptive_pricing[enabled]': 'false',
    billing_address_collection: 'auto',
    cancel_url: `${SITE}/support`,
  };
  return monthly ? {
    ...common,
    mode: 'subscription',
    'line_items[0][price_data][recurring][interval]': 'month',
    'line_items[0][price_data][product_data][name]': 'Monthly gift to Sparrow Street',
    'line_items[0][price_data][product_data][description]': 'A voluntary gift towards the next Bible stories and songs. Cancel at any time.',
    'subscription_data[description]': `Monthly gift of £${pounds} to Sparrow Street`,
    'subscription_data[metadata][source]': 'website support page',
    'custom_text[submit][message]': 'This is a voluntary monthly gift to Sparrow Street, which is not a registered charity. It is not a purchase, and you can cancel at any time.',
    success_url: `${SITE}/thank-you-monthly`,
  } : {
    ...common,
    mode: 'payment',
    'line_items[0][price_data][product_data][name]': 'Gift to Sparrow Street',
    'line_items[0][price_data][product_data][description]': 'A one-off voluntary gift towards the next Bible stories and songs.',
    'payment_intent_data[description]': `One-off gift of £${pounds} to Sparrow Street`,
    'payment_intent_data[metadata][source]': 'website support page',
    'custom_text[submit][message]': 'This is a one-off voluntary gift to Sparrow Street, which is not a registered charity. It is not a purchase.',
    success_url: `${SITE}/thank-you`,
  };
}
