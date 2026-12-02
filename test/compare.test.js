// Compare Shopify Stores core tests (pure functions, no network).
const { test } = require('node:test');
const assert = require('node:assert/strict');
const S = require('../shopify-store-analyzer/inspect.js');
const C = require('../compare-shopify-stores/compare.js');

const NOW = Date.parse('2026-12-01T12:00:00Z');
const prod = (o) => Object.assign({ id: 1, title: 'Tee', handle: 'tee', product_type: 'Shirts', vendor: 'Acme', tags: [],
  published_at: '2026-11-20T10:00:00Z', updated_at: '2026-11-30T10:00:00Z', images: [], variants: [{ price: '20.00', compare_at_price: null, available: true }] }, o);
const rowsOf = (list, origin) => list.map((p) => S.productRow(prod(p), origin));
const store = (h) => S.normalizeStore(h);

test('parseStores: boxes, commas, duplicates, www, bad input, max 4', () => {
  const r = C.parseStores(['allbirds.com', 'www.allbirds.com', 'rothys.com, b.com', '', 'nope']);
  assert.deepEqual(r.stores.map((s) => s.host), ['allbirds.com', 'rothys.com', 'b.com']);
  assert.equal(r.errors.length, 1);
  const many = C.parseStores('a.com b.com c.com d.com e.com');
  assert.equal(many.stores.length, 4);
  assert.match(many.errors[0], /up to 4/);
});

test('storeStats: shares, discounts, new launches, bands', () => {
  const rows = rowsOf([
    { published_at: '2026-11-28T00:00:00Z', variants: [{ price: '10', compare_at_price: '20', available: true }] },
    { published_at: '2026-10-01T00:00:00Z', variants: [{ price: '60', available: false }] },
    { published_at: '2025-01-01T00:00:00Z', variants: [{ price: '250', compare_at_price: '300', available: true }] },
    { published_at: '2025-01-02T00:00:00Z', variants: [{ price: '30', available: true }] },
  ], 'https://a.com');
  const s = C.storeStats(store('a.com'), { name: 'A', currency: 'USD', published_products_count: 4 }, rows, { now: NOW, complete: true });
  assert.equal(s.name, 'A');
  assert.equal(s.products, 4);
  assert.equal(s.new30, 1);
  assert.equal(s.new90, 2);
  assert.equal(s.salePct, 50);
  assert.equal(s.maxDiscount, 50);
  assert.equal(s.avgDiscount, 34);   // (50 + 17) / 2 rounded up
  assert.equal(s.soldOutPct, 25);
  assert.equal(s.medianPrice, 45);
  assert.deepEqual(s.bands.map((b) => b.count), [1, 1, 1, 0, 1]);
});

test('storeStats: no meta falls back to host and loaded count', () => {
  const s = C.storeStats(store('b.com'), null, rowsOf([{}], 'https://b.com'), { now: NOW });
  assert.equal(s.name, 'b.com');
  assert.equal(s.products, 1);
  assert.equal(s.complete, false);
});

test('compareRows: leader marks max, cheapest median, ties and mixed currencies', () => {
  const a = C.storeStats(store('a.com'), { name: 'A', currency: 'USD' }, rowsOf([{ variants: [{ price: '10', compare_at_price: '20' }] }, {}], 'https://a.com'), { now: NOW });
  const b = C.storeStats(store('b.com'), { name: 'B', currency: 'USD' }, rowsOf([{ variants: [{ price: '50' }] }], 'https://b.com'), { now: NOW });
  const rows = C.compareRows([a, b]);
  const get = (k) => rows.find((r) => r.key === k);
  assert.equal(get('products').leader, 0);
  assert.equal(get('medianPrice').leader, 0);   // A is cheaper (15 vs 50)
  assert.equal(get('new30').leader, 0);         // A launched 2, B 1
  assert.equal(get('soldOutPct').leader, -1);   // both 0: no leader
  assert.equal(get('shipsTo').leader, -1);      // unknown for both
  const c = C.storeStats(store('c.com'), { name: 'C', currency: 'EUR' }, rowsOf([{ variants: [{ price: '5' }] }], 'https://c.com'), { now: NOW });
  assert.equal(C.compareRows([a, c]).find((r) => r.key === 'medianPrice').leader, -1);   // different currencies: not ranked
});

test('priceByType: only shared types, case-insensitive, median per store', () => {
  const a = C.storeStats(store('a.com'), { name: 'A' }, rowsOf([{ product_type: 'Shoes', variants: [{ price: '100' }] }, { product_type: 'shoes', variants: [{ price: '120' }] }, { product_type: 'Socks', variants: [{ price: '10' }] }], 'https://a.com'), { now: NOW });
  const b = C.storeStats(store('b.com'), { name: 'B' }, rowsOf([{ product_type: 'Shoes', variants: [{ price: '90' }] }, { product_type: 'Hats', variants: [{ price: '30' }] }], 'https://b.com'), { now: NOW });
  const t = C.priceByType([a, b]);
  assert.equal(t.length, 1);
  assert.equal(t[0].type, 'Shoes');
  assert.deepEqual(t[0].cells.map((c) => c.median), [110, 90]);
  assert.deepEqual(t[0].cells.map((c) => c.count), [2, 1]);
});

test('sheets: comparison columns per store, unique Excel-safe sheet names', () => {
  const a = C.storeStats(store('a.com'), { name: 'Shop: A/B' }, rowsOf([{}], 'https://a.com'), { now: NOW });
  const b = C.storeStats(store('b.com'), { name: 'B' }, rowsOf([{}], 'https://b.com'), { now: NOW });
  const cmp = C.comparisonSheet([a, b]);
  assert.deepEqual(cmp.columns, ['Metric', 'Shop: A/B', 'B', 'Leader']);
  assert.equal(cmp.rows.find((r) => r.Metric === 'Products')['B'], 1);
  const used = { comparison: true };
  assert.equal(C.sheetName('Shop: A/B', used), 'Shop  A B');
  assert.equal(C.sheetName('Comparison', used), 'Comparison 2');
  assert.ok(C.sheetName('x'.repeat(40), used).length <= 31);
  assert.ok(Array.isArray(C.typeSheet([a, b]).rows));
});
