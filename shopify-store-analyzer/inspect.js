/* Shopify Store Analyzer core. Pure functions; works in the browser (window.PandapiShop) and in Node (module.exports).
   Reads the public files every Shopify store serves (/meta.json and /products.json) and turns them into a store summary
   and one row per product. Nothing is sent to us: the browser asks the store directly. */
(function (root, factory) {
  var api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api; else root.PandapiShop = api;
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var PAGE_SIZE = 250;          // the most products.json returns per page
  var DAY = 86400000;

  /** Turn what someone pastes ("allbirds.com", a product link, "x.myshopify.com") into the store's origin. */
  function normalizeStore(input) {
    var s = String(input || '').trim();
    if (!s) return { error: 'Type a store address, like allbirds.com.' };
    s = s.replace(/^[a-z]+:\/\//i, function (m) { return m.toLowerCase(); });
    if (!/^https?:\/\//.test(s)) s = 'https://' + s;
    var u;
    try { u = new URL(s); } catch (e) { return { error: 'That does not look like a web address. Try something like allbirds.com.' }; }
    var host = u.hostname.toLowerCase().replace(/\.$/, '');
    if (!/^[a-z0-9.-]+\.[a-z]{2,}$/.test(host) && !/^xn--/.test(host)) return { error: 'That does not look like a web address. Try something like allbirds.com.' };
    if (/(^|\.)apps\.shopify\.com$/.test(host)) return { error: 'That is the Shopify App Store. Paste a shop\'s own address instead, like allbirds.com.' };
    if (/(^|\.)shopify\.com$/.test(host) && host !== 'shopify.com') return { error: 'Paste a shop\'s own address (like allbirds.com or name.myshopify.com), not a shopify.com page.' };
    return { origin: 'https://' + host, host: host };
  }

  function productsUrl(origin, page) { return origin + '/products.json?limit=' + PAGE_SIZE + '&page=' + page; }
  function metaUrl(origin) { return origin + '/meta.json'; }


  /* Best sellers: many stores keep a "Best sellers" collection, sorted by the store. We look for it by handle and title. */
  var BEST_FIRST = ['best-sellers', 'bestsellers', 'best-seller', 'bestseller', 'best-selling', 'all-time-best-sellers', 'top-sellers', 'best-sellers-shop'];
  var BEST_RE = /(^|[-_ ])(best[-_ ]?sell(ers?|ing)|bestsell(ers?|ing)|top[-_ ]?sell(ers?|ing)|most[-_ ]?popular)([-_ ]|$)/i;
  var BEST_SKIP = /test|data|sale|gift|anniversary|baby|(^|-)(eu|uk|gb|de|fr|ca|au|aus|us|nz)(-|$)/i;
  function pickBestSellers(collections) {
    var list = (collections || []).filter(function (c) { return c && c.handle && (c.products_count === undefined || c.products_count > 0); });
    for (var i = 0; i < BEST_FIRST.length; i++) {
      for (var j = 0; j < list.length; j++) if (list[j].handle === BEST_FIRST[i]) return list[j];
    }
    var hits = list.filter(function (c) { return BEST_RE.test(c.handle) || BEST_RE.test(c.title || ''); })
      .filter(function (c) { return !BEST_SKIP.test(c.handle); });
    hits.sort(function (a, b) { return a.handle.length - b.handle.length; });
    return hits[0] || null;
  }
  function collectionsUrl(origin, page) { return origin + '/collections.json?limit=250&page=' + page; }
  function collectionProductsUrl(origin, handle, limit) { return origin + '/collections/' + encodeURIComponent(handle) + '/products.json?limit=' + (limit || 24); }

  function num(v) { var n = parseFloat(v); return isFinite(n) ? n : null; }
  function round2(n) { return Math.round(n * 100) / 100; }
  function day(iso) { return iso ? String(iso).slice(0, 10) : ''; }
  function time(iso) { var t = Date.parse(iso); return isFinite(t) ? t : null; }

  function median(arr) {
    if (!arr.length) return null;
    var a = arr.slice().sort(function (x, y) { return x - y; }), m = a.length >> 1;
    return a.length % 2 ? a[m] : round2((a[m - 1] + a[m]) / 2);
  }

  /** One flat row per product: the cheapest variant's price, its compare-at price, discount and stock. */
  function productRow(p, origin) {
    var vs = Array.isArray(p.variants) ? p.variants : [];
    var prices = vs.map(function (v) { return num(v.price); }).filter(function (n) { return n !== null; });
    var low = prices.length ? Math.min.apply(null, prices) : null;
    var high = prices.length ? Math.max.apply(null, prices) : null;
    // Discount: the best saving across variants that have a compare-at price above their price.
    var was = null, pct = 0;
    vs.forEach(function (v) {
      var pr = num(v.price), cmp = num(v.compare_at_price);
      if (pr !== null && cmp !== null && cmp > pr) {
        var d = (cmp - pr) / cmp * 100;
        if (d > pct) { pct = d; was = cmp; }
      }
    });
    var inStock = vs.filter(function (v) { return v.available !== false; }).length;
    var img = Array.isArray(p.images) && p.images[0] ? p.images[0].src : '';
    var published = p.published_at || p.created_at || '';
    return {
      Product: String(p.title || '').trim(),
      Type: String(p.product_type || '').trim(),
      Vendor: String(p.vendor || '').trim(),
      Price: low,
      'Highest price': high !== low ? high : null,
      'Compare-at price': was,
      'Discount %': pct ? Math.round(pct) : null,
      'In stock': vs.length ? (inStock === 0 ? 'Sold out' : inStock === vs.length ? 'Yes' : 'Some sizes (' + inStock + ' of ' + vs.length + ')') : '',
      Variants: vs.length,
      Published: day(published),
      'Last updated': day(p.updated_at),
      Tags: Array.isArray(p.tags) ? p.tags.join(', ') : String(p.tags || ''),
      URL: origin + '/products/' + p.handle,
      Image: img,
      _published: time(published),
      _soldOut: vs.length > 0 && inStock === 0,
      _onSale: pct > 0,
    };
  }

  var COLUMNS = ['Product', 'Type', 'Vendor', 'Price', 'Highest price', 'Compare-at price', 'Discount %', 'In stock', 'Variants', 'Published', 'Last updated', 'Tags', 'URL', 'Image'];

  function countBy(rows, key, top) {
    var m = {};
    rows.forEach(function (r) { var k = r[key] || '(none)'; m[k] = (m[k] || 0) + 1; });
    return Object.keys(m).map(function (k) { return { name: k, count: m[k] }; })
      .sort(function (a, b) { return b.count - a.count || a.name.localeCompare(b.name); }).slice(0, top || 8);
  }

  /** Products published per calendar month for the last `months` months, oldest first. */
  function launchesByMonth(rows, now, months) {
    months = months || 12;
    var d = new Date(now), out = [];
    for (var i = months - 1; i >= 0; i--) {
      var m = new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth() - i, 1));
      out.push({ key: m.toISOString().slice(0, 7), label: m.toLocaleString('en', { month: 'short', timeZone: 'UTC' }) + (m.getUTCMonth() === 0 || i === months - 1 ? ' ' + m.getUTCFullYear() : ''), count: 0 });
    }
    var idx = {}; out.forEach(function (o, i) { idx[o.key] = i; });
    rows.forEach(function (r) { if (r._published) { var k = new Date(r._published).toISOString().slice(0, 7); if (k in idx) out[idx[k]].count++; } });
    return out;
  }

  /** Everything the page shows above the table. meta may be null (some stores hide /meta.json). */
  function summarize(meta, rows, opts) {
    opts = opts || {};
    var now = opts.now || Date.now();
    var prices = rows.map(function (r) { return r.Price; }).filter(function (n) { return n !== null && n > 0; });
    var sale = rows.filter(function (r) { return r._onSale; });
    var dated = rows.filter(function (r) { return r._published; }).sort(function (a, b) { return a._published - b._published; });
    var m = meta || {};
    var place = [m.city, m.province, m.country].filter(Boolean).join(', ');
    return {
      name: m.name || '',
      domain: m.domain || '',
      myshopifyDomain: m.myshopify_domain || '',
      place: place,
      currency: m.currency || '',
      description: m.description || '',
      shipsTo: Array.isArray(m.ships_to_countries) ? m.ships_to_countries.length : null,
      publishedProducts: typeof m.published_products_count === 'number' ? m.published_products_count : null,
      collections: typeof m.published_collections_count === 'number' ? m.published_collections_count : null,
      shopPay: m.offers_shop_pay_installments === true,
      loaded: rows.length,
      complete: !!opts.complete,
      new30: rows.filter(function (r) { return r._published && now - r._published <= 30 * DAY; }).length,
      new7: rows.filter(function (r) { return r._published && now - r._published <= 7 * DAY; }).length,
      onSale: sale.length,
      avgDiscount: sale.length ? Math.round(sale.reduce(function (a, r) { return a + r['Discount %']; }, 0) / sale.length) : null,
      soldOut: rows.filter(function (r) { return r._soldOut; }).length,
      minPrice: prices.length ? Math.min.apply(null, prices) : null,
      maxPrice: prices.length ? Math.max.apply(null, prices) : null,
      medianPrice: median(prices),
      oldest: dated.length ? day(new Date(dated[0]._published).toISOString()) : '',
      newest: dated.length ? day(new Date(dated[dated.length - 1]._published).toISOString()) : '',
      types: countBy(rows, 'Type'),
      vendors: countBy(rows, 'Vendor'),
      months: launchesByMonth(rows, now, 12),
    };
  }

  /** The table views. view: newest | sale | soldout | all. query matches title, type, vendor and tags. */
  function view(rows, which, query) {
    var q = String(query || '').trim().toLowerCase();
    var out = rows.filter(function (r) {
      if (which === 'sale' && !r._onSale) return false;
      if (which === 'soldout' && !r._soldOut) return false;
      if (!q) return true;
      return (r.Product + ' ' + r.Type + ' ' + r.Vendor + ' ' + r.Tags).toLowerCase().indexOf(q) !== -1;
    });
    if (which === 'sale') out.sort(function (a, b) { return (b['Discount %'] || 0) - (a['Discount %'] || 0); });
    else if (which === 'cheap') out.sort(function (a, b) { return (a.Price == null) - (b.Price == null) || a.Price - b.Price; });
    else if (which === 'pricey') out.sort(function (a, b) { return (b.Price || 0) - (a.Price || 0); });
    else out.sort(function (a, b) { return (b._published || 0) - (a._published || 0); });
    return out;
  }

  /** Rows without the private _fields, for CSV and Excel. */
  function exportRows(rows) {
    return rows.map(function (r) { var o = {}; COLUMNS.forEach(function (c) { o[c] = r[c]; }); return o; });
  }

  /** Format a price with the store's currency when we know it. */
  function money(n, currency) {
    if (n === null || n === undefined) return '';
    try { if (currency) return new Intl.NumberFormat('en', { style: 'currency', currency: currency, maximumFractionDigits: n % 1 ? 2 : 0 }).format(n); } catch (e) { /* unknown code */ }
    return (n % 1 ? n.toFixed(2) : String(n)) + (currency ? ' ' + currency : '');
  }

  return { PAGE_SIZE: PAGE_SIZE, COLUMNS: COLUMNS, normalizeStore: normalizeStore, productsUrl: productsUrl, metaUrl: metaUrl,
    productRow: productRow, pickBestSellers: pickBestSellers, BEST_FIRST: BEST_FIRST, collectionsUrl: collectionsUrl, collectionProductsUrl: collectionProductsUrl, summarize: summarize, launchesByMonth: launchesByMonth, view: view, exportRows: exportRows, money: money };
});
