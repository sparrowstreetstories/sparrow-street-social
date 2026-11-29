// node --test give-worker/test/   (Stripe and Turnstile are faked: no network, no money)
import test from 'node:test';
import assert from 'node:assert/strict';
import worker from '../worker.js';
const env = { STRIPE_SECRET_KEY: 'x', TURNSTILE_SECRET: 'y' };
let sent, human = true, stripeOk = true;
globalThis.fetch = async (u, o) => {
  if (String(u).includes('turnstile')) return Response.json({ success: human });
  sent = Object.fromEntries(o.body); return stripeOk ? Response.json({ url: 'https://checkout.stripe.com/c/x' }) : Response.json({ error: {} }, { status: 400 });
};
const post = (f, { origin = 'https://sparrowstreetstories.com', e = env } = {}) => {
  const body = new FormData(); for (const k in f) body.set(k, f[k]);
  sent = undefined; return worker.fetch(new Request('https://give.sparrowstreetstories.com/checkout', { method: 'POST', body, headers: { Origin: origin } }), e);
};
test('monthly', async () => { const r = await post({ amount: '30', frequency: 'monthly' }); assert.equal(r.status, 200); assert.equal(sent.mode, 'subscription'); assert.equal(sent['line_items[0][price_data][unit_amount]'], '3000'); assert.equal(sent['line_items[0][price_data][recurring][interval]'], 'month'); assert.match(sent.success_url, /thank-you-monthly$/); });
test('once, pence', async () => { const r = await post({ amount: '12.5', frequency: 'once' }); assert.equal(r.status, 200); assert.equal(sent.mode, 'payment'); assert.equal(sent['line_items[0][price_data][unit_amount]'], '1250'); assert.match(sent['payment_intent_data[description]'], /£12\.50/); assert.equal('line_items[0][price_data][recurring][interval]' in sent, false); });
test('custom text fits Stripe limit', async () => { await post({ amount: '1', frequency: 'monthly' }); assert.ok(sent['custom_text[submit][message]'].length <= 1200); });
test('amount edges', async () => { for (const a of ['1', '10000', '19.99']) assert.equal((await post({ amount: a, frequency: 'once' })).status, 200, a); for (const a of ['0', '0.99', '10000.01', '-5', '1.234', 'abc', '', '1e3', 'Infinity']) { assert.equal((await post({ amount: a, frequency: 'once' })).status, 422, a); assert.equal(sent, undefined); } });
test('frequency must be exact', async () => assert.equal((await post({ amount: '5', frequency: 'weekly' })).status, 422));
test('other websites refused', async () => { for (const o of ['https://evil.com', 'https://sparrowstreetstories.com.evil.com', 'http://localhost:8125', '']) assert.equal((await post({ amount: '5', frequency: 'once' }, { origin: o })).status, 403, o); });
test('preview origin only when set', async () => assert.equal((await post({ amount: '5', frequency: 'once' }, { origin: 'http://localhost:8125', e: { ...env, PREVIEW_ORIGIN: 'http://localhost:8125' } })).status, 200));
test('bots refused before Stripe', async () => { human = false; assert.equal((await post({ amount: '5', frequency: 'once' })).status, 403); assert.equal(sent, undefined); human = true; });
test('stripe failure and missing keys', async () => { stripeOk = false; assert.equal((await post({ amount: '5', frequency: 'once' })).status, 502); stripeOk = true; assert.equal((await post({ amount: '5', frequency: 'once' }, { e: {} })).status, 503); });
