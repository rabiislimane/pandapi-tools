// Shopify Theme Detector core tests (pure functions, no network).
const { test } = require('node:test');
const assert = require('node:assert/strict');
const D = require('../shopify-theme-detector/detect.js');
const RAW = require('../shopify-theme-detector/theme-db.js');

const DB = D.indexDb(RAW);
const page = (theme, extra = '') => `<!doctype html><html><head><script>var Shopify = Shopify || {};
Shopify.shop = "demo-shop.myshopify.com";
Shopify.theme = ${JSON.stringify(theme)};
Shopify.theme.handle = "null";</script>${extra}</head><body></body></html>`;

test('the Theme Store list loaded and has the big themes', () => {
  assert.ok(DB.list.length > 200, 'expected 200+ themes, got ' + DB.list.length);
  assert.equal(DB.byId['887'].name, 'Dawn');
  assert.equal(DB.byId['857'].name, 'Impulse');
  assert.match(DB.byId['857'].latest, /^\d+\.\d+\.\d+$/);
  assert.ok(DB.byName.dawn);
});

test('parseTheme reads the Shopify.theme object', () => {
  const t = D.parseTheme(page({ name: 'Split v1.0 [kb]', id: 196653810034, schema_name: 'Split', schema_version: '3.1.0', theme_store_id: 842, role: 'main' }));
  assert.deepEqual(t, { name: 'Split v1.0 [kb]', id: '196653810034', schemaName: 'Split', version: '3.1.0', themeStoreId: '842', role: 'main' });
  assert.equal(D.parseTheme('<html>no theme</html>'), null);
  assert.equal(D.parseTheme('Shopify.theme = {broken;'), null);
});

test('describe: Theme Store theme, version gap', () => {
  const latest = DB.byId['857'].latest;
  const d = D.describe({ name: 'Live copy', schemaName: 'Impulse', version: '1.0.0', themeStoreId: '857' }, DB);
  assert.equal(d.kind, 'store');
  assert.equal(d.themeName, 'Impulse');
  assert.equal(d.gap.state, 'major');
  assert.equal(d.gap.behind, +latest.split('.')[0] - 1);
  const cur = D.describe({ name: 'x', schemaName: 'Impulse', version: latest, themeStoreId: '857' }, DB);
  assert.equal(cur.gap.state, 'current');
});

test('describe: uploaded copy of a Theme Store theme, custom theme, unknown Theme Store id', () => {
  assert.equal(D.describe({ name: 'VD Sale', schemaName: 'Dawn', version: '10.0.0', themeStoreId: null }, DB).kind, 'uploaded');
  const c = D.describe({ name: '12/04 - Homepage', schemaName: 'SEED', version: '1.0.0', themeStoreId: null }, DB);
  assert.equal(c.kind, 'custom');
  assert.equal(c.themeName, 'SEED');
  assert.equal(c.entry, null);
  assert.equal(D.describe({ name: 'x', schemaName: 'Brand New', version: '1.0.0', themeStoreId: '999999' }, DB).kind, 'store-unknown');
});

test('versionGap', () => {
  assert.deepEqual(D.versionGap('15.0.0', '15.0.0'), { state: 'current' });
  assert.deepEqual(D.versionGap('12.1.0', '15.4.0'), { state: 'major', behind: 3 });
  assert.deepEqual(D.versionGap('15.1.0', '15.4.0'), { state: 'minor' });
  assert.deepEqual(D.versionGap('16.0.0', '15.4.0'), { state: 'newer' });
  assert.deepEqual(D.versionGap('custom', '15.4.0'), { state: 'unknown' });
});

test('findApps: app extensions, asyncLoad scripts, widget code', () => {
  const html = page({ schema_name: 'Dawn' }, `
<script src="https://cdn.shopify.com/extensions/0199a1b2-1111-2222-3333-444455556666/judgeme-123/assets/loader.js"></script>
<link href="https://cdn.shopify.com/extensions/01aa0000-1111-2222-3333-444455556666/size-chart-pro-12/assets/app.css">
<script>(function(){function asyncLoad(){var urls=["https:\\/\\/static.klaviyo.com\\/onsite\\/js\\/klaviyo.js?company_id=x","https:\\/\\/unknown-app.example\\/x.js?shop=demo"];}})();</script>
<div class="loox-rating" data-id="1"></div>`);
  const names = D.findApps(html).map((a) => a.name);
  assert.deepEqual(names, ['Judge.me', 'Size Chart Pro', 'Klaviyo', 'Loox']);
});

test('isShopify, headless, shop domain', () => {
  assert.equal(D.isShopify('<script src="//cdn.shopify.com/s/x.js"></script>'), true);
  assert.equal(D.isShopify('<html>wordpress</html>'), false);
  assert.equal(D.shopDomain(page({})), 'demo-shop.myshopify.com');
  assert.equal(D.isHeadless('<script id="__NEXT_DATA__"></script><img src="https://cdn.shopify.com/x.jpg">'), true);
  assert.equal(D.isHeadless(page({ schema_name: 'Dawn' }, '<script id="__NEXT_DATA__"></script>')), false);
});

test('row and CSV', () => {
  const d = D.describe({ name: 'Live', schemaName: 'Dawn', version: '1.0.0', themeStoreId: '887' }, DB);
  const r = D.row('shop.com', d, [{ name: 'Klaviyo' }, { name: 'Loox, Inc' }]);
  assert.equal(r.Theme, 'Dawn');
  assert.equal(r['Theme type'], 'Shopify Theme Store');
  assert.equal(r['Theme price'], 'Free');
  assert.match(r['Up to date'], /^No, \d+ major versions? behind$/);
  const csv = D.toCsv([r]);
  assert.match(csv, /^Store,Theme,/);
  assert.match(csv, /"Klaviyo, Loox, Inc"/);
});

test('readerUrl', () => {
  assert.equal(D.readerUrl('https://kith.com'), 'https://r.jina.ai/https://kith.com/');
});
