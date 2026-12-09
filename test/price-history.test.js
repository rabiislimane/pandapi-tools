// Shopify Price History core tests (pure functions, no network). Run: node --test test/price-history.test.js
const { test } = require('node:test');
const assert = require('node:assert/strict');
const H = require('../shopify-price-history/core.js');

const ref = H.parseProductUrl('https://rothys.com/products/cozy-clog');
const js = (o) => Object.assign({ id: 1, title: 'Cozy Clog', vendor: "Rothy's", published_at: '2026-09-25T15:54:51-07:00', created_at: '2026-09-01T00:00:00Z',
  featured_image: '//cdn.shopify.com/a.jpg?v=1', variants: [
    { id: 11, public_title: '6', price: 11900, compare_at_price: null, available: true },
    { id: 12, public_title: '7', price: 11900, compare_at_price: null, available: false }] }, o);
const json = { product: { updated_at: '2026-11-20T10:00:00Z', variants: [{ id: 11, price_currency: 'USD', updated_at: '2026-11-27T08:00:00Z' }, { id: 12, price_currency: 'USD', updated_at: '2026-11-26T08:00:00Z' }] } };
const DAY = 86400000, T0 = Date.parse('2026-11-25T12:00:00Z');

test('parseProductUrl accepts product links in their common shapes', () => {
  assert.equal(ref.url, 'https://rothys.com/products/cozy-clog');
  assert.equal(H.parseProductUrl('www.allbirds.com/collections/men/products/Wool-Runners?variant=123#x').url, 'https://www.allbirds.com/products/wool-runners');
  assert.equal(H.parseProductUrl('http://shop.com/products/tee.json').handle, 'tee');
  assert.equal(H.parseProductUrl(' https://shop.com/en-ca/products/tee ').url, 'https://shop.com/products/tee');
  assert.equal(H.jsUrl(ref), 'https://rothys.com/products/cozy-clog.js');
  assert.equal(H.jsonUrl(ref), 'https://rothys.com/products/cozy-clog.json');
});

test('parseProductUrl explains what is wrong', () => {
  assert.match(H.parseProductUrl('').error, /Paste/);
  assert.match(H.parseProductUrl('allbirds.com').error, /not a product page/);
  assert.match(H.parseProductUrl('not a link').error, /does not look like a link/);
  assert.match(H.parseProductUrl('https://apps.shopify.com/products/x').error, /shopify\.com/);
});

test('snapshot reads cents, stock, currency and the last change date', () => {
  const s = H.snapshot(js(), json, ref, T0);
  assert.equal(s.min, 119); assert.equal(s.max, 119);
  assert.equal(s.currency, 'USD');
  assert.equal(s.inStock, 1);
  assert.equal(s.sale, null);
  assert.equal(s.updated, '2026-11-27T08:00:00Z');
  assert.equal(s.image, 'https://cdn.shopify.com/a.jpg?v=1');
  assert.equal(s.variants[1].available, false);
});

test('snapshot: the deepest was-price wins; a was-price not above the price is ignored', () => {
  const s = H.snapshot(js({ variants: [
    { id: 1, title: 'A', price: 9900, compare_at_price: 11900, available: true },
    { id: 2, title: 'B', price: 6000, compare_at_price: 12000, available: true },
    { id: 3, title: 'C', price: 5000, compare_at_price: 5000, available: true }] }), null, ref, T0);
  assert.deepEqual(s.sale, { was: 120, now: 60, pct: 50, variant: 'B' });
  assert.equal(s.variants[2].compareAt, null);
  assert.equal(s.min, 50); assert.equal(s.max, 99);
  assert.equal(s.currency, '');
});

test('snapshot rejects data that is not a product', () => {
  assert.equal(H.snapshot(null, null, ref, T0), null);
  assert.equal(H.snapshot({ title: 'x' }, null, ref, T0), null);
  assert.equal(H.snapshot(js({ variants: [{ id: 1, price: null }] }), null, ref, T0), null);
});

test('record keeps one point per change and moves the last-checked time otherwise', () => {
  const h = H.emptyHistory();
  const at = (cents, t, was) => H.snapshot(js({ variants: [{ id: 1, title: 'x', price: cents, compare_at_price: was || null, available: true }] }), null, ref, t);
  assert.equal(H.record(h, at(11900, T0)), 'new');
  assert.equal(H.record(h, at(11900, T0 + DAY)), 'same');
  assert.equal(H.record(h, at(9900, T0 + 2 * DAY, 11900)), 'changed');
  assert.equal(H.record(h, at(11900, T0 + 5 * DAY)), 'changed');
  const it = h.items[ref.url];
  assert.equal(it.points.length, 3);
  assert.equal(it.checked, T0 + 5 * DAY);
  const st = H.stats(it);
  assert.equal(st.now, 119); assert.equal(st.lowest, 99); assert.equal(st.highest, 119);
  assert.equal(st.lowestAt, T0 + 2 * DAY); assert.equal(st.changes, 2); assert.equal(st.isLowest, false);
  assert.equal(H.series(it).length, 3);
  H.record(h, at(11900, T0 + 7 * DAY));
  assert.equal(H.series(h.items[ref.url]).length, 4);   // a final point at the last check
});

test('history survives a round trip and bad storage starts empty', () => {
  const h = H.emptyHistory();
  H.record(h, H.snapshot(js(), json, ref, T0));
  const back = H.parseHistory(JSON.stringify(h));
  assert.equal(H.list(back).length, 1);
  assert.deepEqual(H.parseHistory('{oops'), H.emptyHistory());
  assert.deepEqual(H.parseHistory(JSON.stringify({ v: 99, items: {} })), H.emptyHistory());
  H.remove(back, ref.url);
  assert.equal(H.list(back).length, 0);
});

test('the oldest-checked product is dropped past the limit', () => {
  const h = H.emptyHistory();
  for (let i = 0; i <= H.MAX_ITEMS; i++) {
    const r = H.parseProductUrl('shop.com/products/p' + i);
    H.record(h, H.snapshot(js(), null, r, T0 + i));
  }
  assert.equal(H.list(h).length, H.MAX_ITEMS);
  assert.equal(h.items['https://shop.com/products/p0'], undefined);
});

test('CSV has one row per price point plus the last check, and is formula-safe', () => {
  const h = H.emptyHistory();
  H.record(h, H.snapshot(js({ title: '=HYPERLINK("x")' }), json, ref, T0));
  H.record(h, H.snapshot(js({ title: '=HYPERLINK("x")', variants: [{ id: 11, title: '6', price: 9900, compare_at_price: 11900, available: true }] }), json, ref, T0 + DAY));
  H.record(h, H.snapshot(js({ title: '=HYPERLINK("x")', variants: [{ id: 11, title: '6', price: 9900, compare_at_price: 11900, available: true }] }), json, ref, T0 + 3 * DAY));
  const lines = H.toCsv(h).trim().split('\r\n');
  assert.equal(lines.length, 4);
  assert.match(lines[0], /^Product,Store,Link,Date/);
  assert.match(lines[1], /^"=HYPERLINK\(""x""\)",rothys\.com,https:\/\/rothys\.com\/products\/cozy-clog,2026-11-25,119,119,,1 of 2,USD$/);
  assert.match(lines[2], /2026-11-26,99,99,119,1 of 1,USD$/);
  assert.match(lines[3], /2026-11-28,99,99,119/);
});

test('sparkline draws a step line with one dot per point', () => {
  const svg = H.sparkline([{ t: 0, v: 119 }, { t: 2, v: 99 }, { t: 5, v: 119 }], 120, 36);
  assert.match(svg, /^<svg viewBox="0 0 120 36"/);
  assert.equal((svg.match(/<circle/g) || []).length, 3);
  assert.match(H.sparkline([{ t: 1, v: 5 }], 120, 36), /H114/);
  assert.equal(H.sparkline([], 120, 36), '');
  assert.equal(H.waybackUrl('https://rothys.com/products/x'), 'https://web.archive.org/web/*/rothys.com/products/x');
});
