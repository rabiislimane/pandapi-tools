/* Shopify Theme Detector core. Pure functions; works in the browser (window.PandapiTheme) and in Node (module.exports).
   Every Shopify storefront page carries a small Shopify.theme object with the live theme's own name, its schema name
   (the theme it was built from), its version and, when it came from the Theme Store, its Theme Store id. We read that,
   match it to the Theme Store list (theme-db.js) and also name the apps we can see from their files on the page. */
(function (root, factory) {
  var api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api; else root.PandapiTheme = api;
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  /* Browsers can't read another site's page, so the page is read through Jina Reader (free, CORS-enabled, no key). */
  function readerUrl(origin) { return 'https://r.jina.ai/' + origin + '/'; }

  function parseTheme(html) {
    var m = /Shopify\.theme\s*=\s*(\{[^;<]{0,1200}?\})\s*;/.exec(String(html || ''));
    if (!m) return null;
    try {
      var t = JSON.parse(m[1]);
      if (!t || typeof t !== 'object') return null;
      return {
        name: t.name == null ? null : String(t.name), id: t.id == null ? null : String(t.id),
        schemaName: t.schema_name == null ? null : String(t.schema_name), version: t.schema_version == null ? null : String(t.schema_version),
        themeStoreId: t.theme_store_id == null ? null : String(t.theme_store_id), role: t.role || null,
      };
    } catch (e) { return null; }
  }

  function isShopify(html) {
    return /Shopify\.shop\s*=|cdn\.shopify\.com|\/cdn\/shop\/|shopify-digital-wallet|Shopify\.theme\s*=|myshopify\.com/i.test(String(html || ''));
  }
  function shopDomain(html) {
    var m = /Shopify\.shop\s*=\s*"([a-z0-9-]+\.myshopify\.com)"/i.exec(String(html || ''));
    return m ? m[1].toLowerCase() : null;
  }
  function isHeadless(html) {
    var s = String(html || '');
    return /__remixContext|hydrogen|oxygen|__NEXT_DATA__|data-next-head|_next\/static/i.test(s) && !parseTheme(s);
  }
  function isPasswordPage(html) { return /<form[^>]+action="\/password"|template-password|password-page/i.test(String(html || '')); }

  /* ---------- apps ---------- */
  // Same names as our Website Tech Stack Detector, so the page and the monitor agree.
  var APP_ALIASES = {
    judgeme: 'Judge.me', loox: 'Loox', okendo: 'Okendo', stamped: 'Stamped', junip: 'Junip', klaviyo: 'Klaviyo',
    'klaviyo-onsite': 'Klaviyo', rebuy: 'Rebuy', recharge: 'Recharge', 'recharge-subscriptions': 'Recharge', pushowl: 'PushOwl',
    'swym-relay': 'Swym Wishlist Plus', gorgias: 'Gorgias', privy: 'Privy', smile: 'Smile', 'smile-io': 'Smile', yotpo: 'Yotpo Reviews',
    'yotpo-reviews': 'Yotpo Reviews', 'yotpo-loyalty': 'Yotpo Loyalty & Referrals', 'yotpo-sms': 'Yotpo SMSBump', omnisend: 'Omnisend',
    attentive: 'Attentive', postscript: 'Postscript', growave: 'Growave', 'reviews-io': 'Reviews.io', fera: 'Fera', 'ali-reviews': 'Ali Reviews',
    ryviu: 'Ryviu', pagefly: 'PageFly', gempages: 'GemPages', shogun: 'Shogun Page Builder', 'zipify-pages': 'Zipify Pages', aftership: 'AfterShip',
    loyaltylion: 'LoyaltyLion', tidio: 'Tidio', searchanise: 'Searchanise', 'boost-commerce': 'Boost Commerce', nosto: 'Nosto', 'triple-whale': 'Triple Whale',
    elevar: 'Elevar', vitals: 'Vitals', 'kiwi-sizing': 'Kiwi Sizing', sezzle: 'Sezzle', afterpay: 'Afterpay', bogos: 'Bogos',
  };
  // Apps that load from their own servers (Shopify's asyncLoad list or plain script tags): host -> app.
  var APP_HOSTS = [
    [/(^|\.)klaviyo\.com$/, 'Klaviyo'], [/(^|\.)judge\.me$/, 'Judge.me'], [/(^|\.)loox\.io$/, 'Loox'], [/(^|\.)yotpo\.com$/, 'Yotpo'],
    [/(^|\.)privy\.com$/, 'Privy'], [/(^|\.)smile\.io$/, 'Smile'], [/(^|\.)rechargecdn\.com$|(^|\.)rechargeapps\.com$/, 'Recharge'],
    [/(^|\.)pushowl\.com$/, 'PushOwl'], [/(^|\.)omnisnippet1\.com$|(^|\.)omnisend\.com$/, 'Omnisend'], [/(^|\.)gorgias\.chat$|(^|\.)gorgias\.io$/, 'Gorgias'],
    [/(^|\.)tidio\.co$/, 'Tidio'], [/(^|\.)attn\.tv$/, 'Attentive'], [/(^|\.)postscript\.io$/, 'Postscript'], [/(^|\.)stamped\.io$/, 'Stamped'],
    [/(^|\.)okendo\.io$/, 'Okendo'], [/(^|\.)juniphq\.com$/, 'Junip'], [/(^|\.)reviews\.io$|(^|\.)reviews\.co\.uk$/, 'Reviews.io'],
    [/(^|\.)rebuyengine\.com$/, 'Rebuy'], [/(^|\.)swymrelay\.com$|(^|\.)swym\.it$/, 'Swym Wishlist Plus'], [/(^|\.)searchanise\.com$/, 'Searchanise'],
    [/(^|\.)boostcommerce\.(net|io)$|(^|\.)bc-solutions\.net$/, 'Boost Commerce'], [/(^|\.)nosto\.com$/, 'Nosto'], [/(^|\.)aftership\.com$/, 'AfterShip'],
    [/(^|\.)loyaltylion\.(net|com)$/, 'LoyaltyLion'], [/(^|\.)growave\.io$/, 'Growave'], [/(^|\.)pagefly\.io$/, 'PageFly'], [/(^|\.)gempages\.(net|xyz)$/, 'GemPages'],
    [/(^|\.)getshogun\.com$/, 'Shogun Page Builder'], [/(^|\.)zipify\.com$/, 'Zipify'], [/(^|\.)fera\.ai$/, 'Fera'], [/(^|\.)sezzle\.com$/, 'Sezzle'],
    [/(^|\.)afterpay\.com$/, 'Afterpay'], [/(^|\.)kiwisizing\.com$/, 'Kiwi Sizing'], [/(^|\.)vitals\.(co|app)$/, 'Vitals'], [/(^|\.)triplewhale\.com$|(^|\.)triplepixel\.com$/, 'Triple Whale'],
    [/(^|\.)elevar\.io$|getelevar\.com$/, 'Elevar'], [/(^|\.)hotjar\.com$/, 'Hotjar'], [/(^|\.)intercom(cdn)?\.(io|com)$/, 'Intercom'], [/(^|\.)zdassets\.com$/, 'Zendesk'],
    [/(^|\.)crazyegg\.com$/, 'Crazy Egg'], [/(^|\.)instafeed\.net$/, 'Instafeed'], [/(^|\.)bogos\.io$/, 'Bogos'], [/(^|\.)shopifyapps\.com$/, null],
  ];
  var HTML_SIGNS = [
    ['Yotpo Reviews', /cdn-widgetsrepository\.yotpo\.com\/v1\/loader\/|staticw2\.yotpo\.com\//],
    ['Loox', /loox\.io\/widget|class="loox-rating/],
    ['Judge.me', /class="jdgm-(?:widget|preview-badge|rev-widg)/],
    ['Okendo', /okeReviews|oke-reviews-widget|api\.okendo\.io/],
    ['Stamped', /cdn1\.stamped\.io\/|stamped-main-widget/],
    ['Junip', /scripts\.juniphq\.com|junip-product-review/],
    ['Reviews.io', /widget\.reviews\.io\/|widget\.reviews\.co\.uk\//],
  ];
  function prettyHandle(h) {
    return h.split('-').filter(Boolean).map(function (w) {
      return w.length <= 3 && /^[a-z]+$/.test(w) && ['app', 'and', 'for', 'the', 'pro'].indexOf(w) < 0 ? w.toUpperCase() : w.charAt(0).toUpperCase() + w.slice(1);
    }).join(' ');
  }
  function asyncLoadUrls(html) {
    var m = /function\s+asyncLoad\s*\(\)\s*\{[\s\S]{0,400}?var\s+urls\s*=\s*(\[[^\]]*\])/.exec(String(html || ''));
    if (!m) return [];
    try { return JSON.parse(m[1]).filter(function (u) { return typeof u === 'string'; }).slice(0, 100); } catch (e) { return []; }
  }
  function hostOf(u) { try { return new URL(u, 'https://x.invalid/').hostname.toLowerCase(); } catch (e) { return ''; } }

  /** Apps seen on the page: [{ name, how }] in the order found, one per app. */
  function findApps(html) {
    var s = String(html || ''), out = [], seen = {};
    function add(name, how) { if (!name || seen[name]) return; seen[name] = 1; out.push({ name: name, how: how }); }
    var re = /cdn\.shopify\.com\/extensions\/[0-9a-f-]{8,}\/([a-z0-9][a-z0-9-]*?)-(\d+)\/assets\//gi, m;
    while ((m = re.exec(s)) !== null) {
      var handle = m[1].toLowerCase(), base = handle.replace(/-(app|theme-app-extension|theme-extension|extension|embed|app-embed|blocks?)$/, '');
      add(APP_ALIASES[handle] || APP_ALIASES[base] || prettyHandle(base), 'app extension "' + handle + '"');
    }
    var hosts = asyncLoadUrls(s).map(hostOf);
    var srcRe = /<script[^>]+src=["']([^"']+)["']/gi;
    while ((m = srcRe.exec(s)) !== null) hosts.push(hostOf(m[1]));
    hosts.forEach(function (h) {
      if (!h) return;
      for (var i = 0; i < APP_HOSTS.length; i++) if (APP_HOSTS[i][0].test(h)) { add(APP_HOSTS[i][1], 'script from ' + h); return; }
    });
    HTML_SIGNS.forEach(function (x) { if (x[1].test(s)) add(x[0], 'widget code'); });
    return out;
  }

  /* ---------- the Theme Store list ---------- */
  function key(s) { return String(s || '').toLowerCase().replace(/&/g, 'and').replace(/[^a-z0-9]/g, ''); }
  /** db rows: [id, name, handle, price, designer, positive%, reviews, latestVersion, versionDate, examples[]] */
  function indexDb(raw) {
    var byId = {}, byName = {}, list = [];
    (raw && raw.themes || []).forEach(function (r) {
      var t = { id: r[0], name: r[1], handle: r[2], price: r[3], designer: r[4], positive: r[5], reviews: r[6], latest: r[7], latestDate: r[8], examples: r[9] || [] };
      list.push(t);
      if (t.id) byId[t.id] = t;
      if (!byName[key(t.name)]) byName[key(t.name)] = t;
    });
    return { byId: byId, byName: byName, list: list, updated: raw && raw.updated };
  }
  function storeUrl(t) { return 'https://themes.shopify.com/themes/' + t.handle; }

  function parseVersion(v) {
    var m = /^\s*v?(\d+)(?:\.(\d+))?(?:\.(\d+))?/.exec(String(v || ''));
    return m ? [+m[1], +(m[2] || 0), +(m[3] || 0)] : null;
  }
  /** How the installed version compares to the newest one in the Theme Store. */
  function versionGap(installed, latest) {
    var a = parseVersion(installed), b = parseVersion(latest);
    if (!a || !b) return { state: 'unknown' };
    if (a[0] === b[0] && a[1] === b[1] && a[2] === b[2]) return { state: 'current' };
    if (a[0] > b[0] || (a[0] === b[0] && (a[1] > b[1] || (a[1] === b[1] && a[2] > b[2])))) return { state: 'newer' };
    if (a[0] < b[0]) return { state: 'major', behind: b[0] - a[0] };
    return { state: 'minor' };
  }

  /** Everything the page shows about one store's theme. */
  function describe(theme, db) {
    if (!theme) return null;
    var byStore = theme.themeStoreId && db.byId[theme.themeStoreId];
    var byName = !byStore && db.byName[key(theme.schemaName)];
    var t = byStore || byName || null;
    var r = {
      themeName: t ? t.name : (theme.schemaName || theme.name || 'Unknown'),
      kind: byStore ? 'store' : byName ? 'uploaded' : 'custom',
      entry: t, installed: theme.version, latest: t ? t.latest : null,
      merchantName: theme.name, schemaName: theme.schemaName, themeStoreId: theme.themeStoreId,
    };
    // A Theme Store id we don't know (a theme newer than our list, or retired): still a Theme Store theme.
    if (!t && theme.themeStoreId) r.kind = 'store-unknown';
    r.gap = t ? versionGap(theme.version, t.latest) : { state: 'unknown' };
    return r;
  }

  function priceText(p) { return !p ? '' : /free/i.test(p) ? 'Free' : p + ' one-time'; }

  /** One flat row for the CSV / several-stores table. */
  function row(store, d, apps) {
    var e = d && d.entry;
    return {
      Store: store,
      Theme: d ? d.themeName : '',
      'Theme type': !d ? '' : { store: 'Shopify Theme Store', uploaded: 'Theme Store theme, uploaded copy', custom: 'Custom', 'store-unknown': 'Shopify Theme Store' }[d.kind],
      'Theme designer': e ? e.designer || '' : '',
      'Theme price': e ? priceText(e.price) : '',
      'Installed version': d ? d.installed || '' : '',
      'Latest version': e ? e.latest || '' : '',
      'Up to date': !d ? '' : { current: 'Yes', newer: 'Yes', major: 'No, ' + (d.gap.behind || '') + ' major version' + (d.gap.behind === 1 ? '' : 's') + ' behind', minor: 'No, minor update available', unknown: '' }[d.gap.state],
      "Store's name for the theme": d ? d.merchantName || '' : '',
      'Theme Store page': e ? storeUrl(e) : '',
      'Apps seen on the home page': (apps || []).map(function (a) { return a.name; }).join(', '),
    };
  }

  function toCsv(rows) {
    if (!rows.length) return '';
    var cols = Object.keys(rows[0]);
    function q(v) { v = String(v == null ? '' : v); return /[",\n\r]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; }
    return [cols.map(q).join(',')].concat(rows.map(function (r) { return cols.map(function (c) { return q(r[c]); }).join(','); })).join('\r\n') + '\r\n';
  }

  return {
    readerUrl: readerUrl, parseTheme: parseTheme, isShopify: isShopify, shopDomain: shopDomain, isHeadless: isHeadless, isPasswordPage: isPasswordPage,
    findApps: findApps, indexDb: indexDb, storeUrl: storeUrl, versionGap: versionGap, describe: describe, priceText: priceText, row: row, toCsv: toCsv, key: key,
  };
});
