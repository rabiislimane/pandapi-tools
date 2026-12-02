// Shopify Store Analyzer core tests (pure functions, no network).
const { test } = require('node:test');
const assert = require('node:assert/strict');
const S = require('../shopify-store-analyzer/inspect.js');

const NOW = Date.parse('2026-12-01T12:00:00Z');
const prod = (o) => Object.assign({ id: 1, title: 'Tee', handle: 'tee', product_type: 'Shirts', vendor: 'Acme', tags: ['a', 'b'],
  published_at: '2026-11-20T10:00:00-05:00', created_at: '2026-11-19T10:00:00-05:00', updated_at: '2026-11-30T10:00:00-05:00',
  images: [{ src: 'https://cdn.shopify.com/x.jpg?v=1' }], variants: [{ price: '20.00', compare_at_price: null, available: true }] }, o);

test('normalizeStore accepts domains, links and myshopify addresses', () => {
  assert.equal(S.normalizeStore('allbirds.com').origin, 'https://allbirds.com');
  assert.equal(S.normalizeStore(' https://www.Allbirds.com/products/x?y=1 ').origin, 'https://www.allbirds.com');
  assert.equal(S.normalizeStore('name.myshopify.com').origin, 'https://name.myshopify.com');
  assert.ok(S.normalizeStore('').error);
  assert.ok(S.normalizeStore('not a url').error);
  assert.ok(S.normalizeStore('https://apps.shopify.com/judgeme').error);
  assert.ok(S.normalizeStore('admin.shopify.com/store/x').error);
});

test('productRow: cheapest price, best discount, stock', () => {
  const r = S.productRow(prod({ variants: [
    { price: '30.00', compare_at_price: '40.00', available: true },
    { price: '25.00', compare_at_price: '50.00', available: false },
    { price: '25.00', compare_at_price: '', available: true }] }), 'https://s.com');
  assert.equal(r.Price, 25);
  assert.equal(r['Highest price'], 30);
  assert.equal(r['Compare-at price'], 50);
  assert.equal(r['Discount %'], 50);
  assert.equal(r['In stock'], 'Some sizes (2 of 3)');
  assert.equal(r.URL, 'https://s.com/products/tee');
  assert.equal(r.Published, '2026-11-20');
  assert.equal(r._onSale, true);
  assert.equal(r._soldOut, false);
});

test('productRow: sold out, no discount when compare-at is not higher', () => {
  const r = S.productRow(prod({ variants: [{ price: '10', compare_at_price: '10', available: false }] }), 'https://s.com');
  assert.equal(r['Discount %'], null);
  assert.equal(r['In stock'], 'Sold out');
  assert.equal(r._soldOut, true);
});

test('summarize: counts, prices, launches by month, meta fields', () => {
  const rows = [
    prod({ published_at: '2026-11-28T00:00:00Z' }),
    prod({ published_at: '2026-10-05T00:00:00Z', product_type: 'Hats', variants: [{ price: '40', compare_at_price: '80', available: true }] }),
    prod({ published_at: '2025-01-05T00:00:00Z', variants: [{ price: '60', available: false }] }),
  ].map((p) => S.productRow(p, 'https://s.com'));
  const meta = { name: 'Shop', city: 'Toronto', province: 'Ontario', country: 'CA', currency: 'CAD', ships_to_countries: ['CA', 'US'], published_products_count: 3, published_collections_count: 2 };
  const s = S.summarize(meta, rows, { now: NOW, complete: true });
  assert.equal(s.name, 'Shop');
  assert.equal(s.place, 'Toronto, Ontario, CA');
  assert.equal(s.shipsTo, 2);
  assert.equal(s.new30, 1);
  assert.equal(s.new7, 1);
  assert.equal(s.onSale, 1);
  assert.equal(s.avgDiscount, 50);
  assert.equal(s.soldOut, 1);
  assert.equal(s.minPrice, 20);
  assert.equal(s.maxPrice, 60);
  assert.equal(s.medianPrice, 40);
  assert.equal(s.oldest, '2025-01-05');
  assert.equal(s.months.length, 12);
  assert.equal(s.months[11].key, '2026-12');
  assert.equal(s.months[10].count, 1);   // November
  assert.equal(s.months[9].count, 1);    // October
  assert.deepEqual(s.types[0], { name: 'Shirts', count: 2 });
});

test('summarize works without meta.json', () => {
  const s = S.summarize(null, [S.productRow(prod({}), 'https://s.com')], { now: NOW });
  assert.equal(s.name, '');
  assert.equal(s.publishedProducts, null);
  assert.equal(s.loaded, 1);
});

test('view: sale sorted by discount, search, sold out', () => {
  const rows = [
    prod({ title: 'A', variants: [{ price: '9', compare_at_price: '10', available: true }] }),
    prod({ title: 'B wool', variants: [{ price: '5', compare_at_price: '10', available: true }] }),
    prod({ title: 'C', variants: [{ price: '5', available: false }] }),
  ].map((p) => S.productRow(p, 'https://s.com'));
  assert.deepEqual(S.view(rows, 'sale').map((r) => r.Product), ['B wool', 'A']);
  assert.deepEqual(S.view(rows, 'soldout').map((r) => r.Product), ['C']);
  assert.deepEqual(S.view(rows, 'all', 'WOOL').map((r) => r.Product), ['B wool']);
  assert.equal(Object.keys(S.exportRows(rows)[0]).some((k) => k.startsWith('_')), false);
});

test('money formats with the store currency', () => {
  assert.equal(S.money(20, 'USD'), '$20');
  assert.equal(S.money(19.5, 'USD'), '$19.50');
  assert.equal(S.money(null, 'USD'), '');
  assert.equal(S.money(5, 'XXX1'), '5 XXX1');
});

test('pickBestSellers prefers the plain best-sellers collection and skips test, sale and country copies', () => {
  const h = (list) => (S.pickBestSellers(list.map((x) => (typeof x === 'string' ? { handle: x } : x))) || {}).handle;
  assert.equal(h(['shoes', 'eu-best-sellers', 'best-sellers', 'best-selling-bras']), 'best-sellers');
  assert.equal(h(['all-time-best-sellers-ca', 'all-time-best-sellers', 'activewear-best-sellers']), 'all-time-best-sellers');
  assert.equal(h(['collection-data-anni-test-best-sellers', 'bestsellers-sale', 'mens-bestsellers']), 'mens-bestsellers');
  assert.equal(h([{ handle: 'best-sellers', products_count: 0 }, 'top-sellers']), 'top-sellers');
  assert.equal(h(['shoes', 'new-arrivals']), undefined);
});
