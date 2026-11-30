// Sparrow Street giving. Everything here is public: no keys, no secrets.
const GIVE = {
  paymentLink: 'https://buy.stripe.com/4gMdR90gdcdvaQVg9q3wQ00', // one-off gifts, the giver can change the amount
  checkout: 'https://sparrow-give.hello-sparrowstreet.workers.dev/checkout', // our checkout service (give-worker)
  sitekey: '0x4AAAAAAGY3s-4CUcvXeZln', // Cloudflare Turnstile site key (public)
  portal: 'https://billing.stripe.com/p/login/4gMdR90gdcdvaQVg9q3wQ00',    // Stripe customer portal login link (public): change or cancel a monthly gift
};
(() => {
  // Links that depend on the portal (the panel and the monthly thank-you page)
  document.querySelectorAll('[data-portal]').forEach((el) => {
    if (GIVE.portal) { el.hidden = false; el.querySelector('a').href = GIVE.portal; }
  });
  document.querySelectorAll('[data-no-portal]').forEach((el) => { el.hidden = Boolean(GIVE.portal); });

  const form = document.querySelector('[data-gift-form]');
  const drawer = document.querySelector('[data-gift-drawer]');
  if (!form || !drawer || !drawer.showModal) return;

  const MIN = 1, MAX = 10000;
  const live = Boolean(GIVE.checkout && GIVE.sitekey);
  const preview = location.hostname === 'localhost';
  const $ = (s) => drawer.querySelector(s);
  const cta = form.querySelector('[data-gift-cta]');
  const otherField = form.querySelector('[data-other-field]');
  const otherInput = form.querySelector('#gift-other');
  const otherError = form.querySelector('[data-other-error]');
  const go = $('[data-checkout]');
  const error = $('[data-checkout-error]');
  const plain = (n) => (Number.isInteger(n) ? String(n) : n.toFixed(2));
  const fmt = (n) => '£' + (Number.isInteger(n) ? n.toLocaleString('en-GB') : n.toLocaleString('en-GB', { minimumFractionDigits: 2, maximumFractionDigits: 2 }));
  let gift = { freq: 'once', amount: 0 };

  document.querySelector('[data-give-simple]').hidden = true;
  form.hidden = false;
  if (!live && !preview) {
    form.querySelector('[data-frequency]').hidden = true;
    form.querySelector('input[value="once"]').checked = true;
  }

  const read = () => {
    const freq = form.querySelector('input[name="frequency"]:checked').value;
    const pick = form.querySelector('input[name="amount"]:checked').value;
    const other = pick === 'other';
    const amount = other ? Math.round(Number(otherInput.value) * 100) / 100 : Number(pick);
    return { freq, other, amount, ok: amount >= MIN && amount <= MAX };
  };
  const update = () => {
    const { freq, other, amount, ok } = read();
    otherField.hidden = !other;
    otherInput.disabled = !other;
    const wrong = other && otherInput.value !== '' && !ok;
    otherError.hidden = !wrong;
    otherInput.setAttribute('aria-invalid', String(wrong));
    cta.textContent = ok ? 'Give ' + fmt(amount) + (freq === 'monthly' ? ' every month' : ' once') : 'Enter an amount';
  };
  form.addEventListener('change', (e) => {
    update();
    if (e.target.matches('[data-other-toggle]')) otherInput.focus();
  });
  otherInput.addEventListener('input', update);

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const { freq, amount, ok } = read();
    if (!ok) { otherError.hidden = false; otherInput.focus(); return; }
    gift = { freq, amount };
    $('[data-summary-amount]').textContent = fmt(amount);
    $('[data-summary-freq]').textContent = freq === 'monthly' ? 'every month' : 'once';
    drawer.querySelectorAll('[data-path]').forEach((p) => { p.hidden = p.dataset.path !== freq; });
    reset();
    drawer.showModal();
    if (live) renderCheck();
  });

  const LABEL = go.textContent;
  function reset() { go.disabled = false; go.textContent = LABEL; error.hidden = true; error.textContent = ''; }
  const simpleUrl = () => GIVE.paymentLink + '?__prefilled_amount=' + Math.round(gift.amount * 100);
  function fail(message) {
    reset();
    error.textContent = message + ' Please try again, or ';
    const a = document.createElement('a');
    if (gift.freq === 'once') { a.href = simpleUrl(); a.textContent = 'use Stripe’s own gift page'; }
    else { a.href = 'mailto:hello@sparrowstreetstories.com'; a.textContent = 'email us'; }
    error.append(a, '.');
    error.hidden = false;
  }

  // Spam check (Cloudflare Turnstile), loaded only when the panel opens. Usually invisible.
  let widget, token = '', waiting = [], loading;
  const settle = (how, value) => { waiting.splice(0).forEach((w) => w[how](value)); };
  function renderCheck() {
    if (widget !== undefined) return;
    if (!window.turnstile) {
      if (!loading) {
        loading = document.createElement('script');
        loading.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
        loading.onload = renderCheck;
        loading.onerror = () => { loading.remove(); loading = undefined; settle('no', new Error('The spam check could not load.')); };
        document.head.append(loading);
      }
      return;
    }
    widget = window.turnstile.render($('[data-turnstile]'), {
      sitekey: GIVE.sitekey, theme: 'light', size: 'flexible', appearance: 'interaction-only',
      callback: (t) => { token = t; settle('yes', t); },
      'expired-callback': () => { token = ''; },
      'error-callback': () => { token = ''; settle('no', new Error('The spam check could not run in this browser.')); },
    });
  }
  const freshCheck = () => { token = ''; if (window.turnstile && widget !== undefined) window.turnstile.reset(widget); };
  const getToken = () => {
    if (token) return Promise.resolve(token);
    renderCheck();
    return new Promise((yes, no) => {
      waiting.push({ yes, no });
      setTimeout(() => no(new Error('The spam check did not finish.')), 20000);
    });
  };

  go.addEventListener('click', async () => {
    if (!live) {
      if (gift.freq === 'once') { location.href = simpleUrl(); return; }
      fail('Monthly giving is not connected yet.');
      return;
    }
    go.disabled = true;
    go.textContent = 'Opening secure checkout…';
    error.hidden = true;
    try {
      const body = new FormData();
      body.set('amount', plain(gift.amount));
      body.set('frequency', gift.freq);
      body.set('cf-turnstile-response', await getToken());
      const res = await fetch(GIVE.checkout, { method: 'POST', body, headers: { Accept: 'application/json' } }).catch(() => null);
      const data = res ? await res.json().catch(() => ({})) : {};
      if (res && res.ok && data.url) { location.href = data.url; return; }
      throw new Error(data.error === 'amount' ? 'Please choose an amount between £1 and £10,000.'
        : data.error === 'turnstile' ? 'The spam check did not pass.' : 'Checkout could not open just now.');
    } catch (err) {
      freshCheck();
      fail(err.message);
    }
  });

  // Coming back with the browser's Back button reuses the old page: make the button usable again.
  window.addEventListener('pageshow', (e) => { if (e.persisted) { reset(); freshCheck(); } });
  drawer.querySelectorAll('[data-drawer-close]').forEach((b) => b.addEventListener('click', () => drawer.close()));
  drawer.addEventListener('click', (e) => { if (e.target === drawer) drawer.close(); });
  drawer.addEventListener('close', () => cta.focus());
  update();
})();
