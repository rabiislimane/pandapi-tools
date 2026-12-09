/* Shopify Price History core. Pure functions; works in the browser (window.PandapiPriceHistory) and in Node (module.exports).
   Reads the public product files every Shopify store serves (/products/<handle>.js and .json) and keeps a price history
   in the visitor's own browser (localStorage). Nothing is sent to us: the browser asks the store directly. */
(function (root, factory) {
  var api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api; else root.PandapiPriceHistory = api;
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var MAX_POINTS = 400;     // per product; one point per change, so this is years of daily checks
  var MAX_ITEMS = 50;       // products kept in one browser
  var VERSION = 1;

  function num(v) { if (v === null || v === undefined || v === '') return null; var n = parseFloat(v); return isFinite(n) ? n : null; }
  function round2(n) { return Math.round(n * 100) / 100; }

  /** Turn a pasted product link into { origin, host, handle, url }. Needs a /products/<handle> path. */
  function parseProductUrl(input) {
    var s = String(input || '').trim();
    if (!s) return { error: 'Paste a product link from a Shopify store, like allbirds.com/products/mens-wool-runners.' };
    s = s.replace(/^[a-z]+:\/\//i, function (m) { return m.toLowerCase(); });
    if (!/^https?:\/\//.test(s)) s = 'https://' + s;
    var u;
    try { u = new URL(s); } catch (e) { return { error: 'That does not look like a link. Paste the address of a product page.' }; }
    var host = u.hostname.toLowerCase().replace(/\.$/, '');
    if (!/^[a-z0-9.-]+\.[a-z]{2,}$/.test(host) && !/^xn--/.test(host)) return { error: 'That does not look like a link. Paste the address of a product page.' };
    if (/(^|\.)shopify\.com$/.test(host)) return { error: 'Paste a link from the shop itself (like allbirds.com/products/...), not a shopify.com page.' };
    var m = u.pathname.match(/\/products\/([^\/?#]+)/);
    if (!m) return { error: 'That link is not a product page. Open the product in the store and copy the address: it contains /products/.' };
    var handle = decodeURIComponent(m[1]).replace(/\.(js|json|oembed|xml)$/i, '').toLowerCase();
    if (!/^[\p{L}\p{N}][\p{L}\p{N}_-]*$/u.test(handle)) return { error: 'That product link looks broken. Copy it again from the store.' };
    var origin = 'https://' + host;
    return { origin: origin, host: host, handle: handle, url: origin + '/products/' + encodeURIComponent(handle) };
  }

  function jsUrl(p) { return p.url + '.js'; }
  function jsonUrl(p) { return p.url + '.json'; }

  /** Build one snapshot from the store's product .js (prices in cents) and, when available, its .json (dates, currency). */
  function snapshot(js, json, ref, now) {
    if (!js || typeof js !== 'object' || !Array.isArray(js.variants)) return null;
    var jv = {};
    var jp = json && json.product && typeof json.product === 'object' ? json.product : null;
    if (jp && Array.isArray(jp.variants)) jp.variants.forEach(function (v) { if (v && v.id != null) jv[v.id] = v; });
    var currency = '';
    var variants = js.variants.map(function (v) {
      var x = jv[v.id] || {};
      if (!currency && x.price_currency) currency = String(x.price_currency);
      var price = num(v.price), cmp = num(v.compare_at_price);
      price = price === null ? null : round2(price / 100);
      cmp = cmp === null || cmp === 0 ? null : round2(cmp / 100);
      return {
        id: v.id, title: String(v.public_title || v.title || 'Default').trim() || 'Default', sku: v.sku || '',
        price: price, compareAt: cmp !== null && price !== null && cmp > price ? cmp : null,
        available: v.available !== false, updated: x.updated_at ? String(x.updated_at) : ''
      };
    }).filter(function (v) { return v.price !== null; });
    if (!variants.length) return null;
    var prices = variants.map(function (v) { return v.price; });
    var min = Math.min.apply(null, prices), max = Math.max.apply(null, prices);
    var best = null;   // the deepest "was" saving the store shows
    variants.forEach(function (v) {
      if (v.compareAt) { var pct = (v.compareAt - v.price) / v.compareAt * 100; if (!best || pct > best.pct) best = { was: v.compareAt, now: v.price, pct: Math.round(pct), variant: v.title }; }
    });
    var lastChange = variants.map(function (v) { return v.updated; }).concat(jp && jp.updated_at ? [String(jp.updated_at)] : [])
      .filter(Boolean).sort().pop() || '';
    var img = js.featured_image || (Array.isArray(js.images) && js.images[0]) || '';
    if (img && img.indexOf('//') === 0) img = 'https:' + img;
    return {
      at: now, url: ref.url, host: ref.host, handle: ref.handle,
      title: String(js.title || ref.handle).trim(), vendor: String(js.vendor || '').trim(),
      image: /^https:\/\//.test(img) ? img : '', currency: currency,
      published: String(js.published_at || (jp && jp.published_at) || ''), created: String(js.created_at || (jp && jp.created_at) || ''),
      updated: lastChange, variants: variants, min: min, max: max, sale: best,
      inStock: variants.filter(function (v) { return v.available; }).length
    };
  }

  /* ---------- the history kept in this browser ---------- */

  function emptyHistory() { return { v: VERSION, items: {} }; }

  function parseHistory(text) {
    try {
      var h = JSON.parse(text);
      if (h && h.v === VERSION && h.items && typeof h.items === 'object') return h;
    } catch (e) { /* fall through */ }
    return emptyHistory();
  }

  function point(s) { return { t: s.at, min: s.min, max: s.max, was: s.sale ? s.sale.was : null, stock: s.inStock, n: s.variants.length }; }
  function samePoint(a, b) { return a && b && a.min === b.min && a.max === b.max && a.was === b.was && (a.stock > 0) === (b.stock > 0); }

  /** Add a snapshot to the history. A new point is stored only when the price, was-price or stock changed; otherwise only the
      "last checked" time moves, so the history stays small and every point is a real change. Returns 'new', 'changed' or 'same'. */
  function record(h, s) {
    var key = s.url, it = h.items[key], p = point(s);
    if (!it) {
      var keys = Object.keys(h.items);
      if (keys.length >= MAX_ITEMS) {
        keys.sort(function (a, b) { return h.items[a].checked - h.items[b].checked; });
        delete h.items[keys[0]];
      }
      h.items[key] = { url: s.url, host: s.host, title: s.title, image: s.image, currency: s.currency, added: s.at, checked: s.at, points: [p] };
      return 'new';
    }
    it.title = s.title || it.title; it.image = s.image || it.image; it.currency = s.currency || it.currency; it.checked = s.at;
    var last = it.points[it.points.length - 1];
    if (samePoint(last, p)) { last.stock = p.stock; return 'same'; }
    it.points.push(p);
    if (it.points.length > MAX_POINTS) it.points.splice(0, it.points.length - MAX_POINTS);
    return 'changed';
  }

  function remove(h, url) { delete h.items[url]; }

  function list(h) {
    return Object.keys(h.items).map(function (k) { return h.items[k]; }).sort(function (a, b) { return b.added - a.added; });
  }

  /** Now, lowest and highest seen, first seen and how many times the price changed. */
  function stats(it) {
    var pts = it.points, last = pts[pts.length - 1], lo = pts[0], hi = pts[0], changes = 0;
    pts.forEach(function (p, i) {
      if (p.min < lo.min) lo = p;
      if (p.min > hi.min) hi = p;
      if (i && p.min !== pts[i - 1].min) changes++;
    });
    return { now: last.min, was: last.was, inStock: last.stock > 0, lowest: lo.min, lowestAt: lo.t, highest: hi.min, highestAt: hi.t,
      since: it.added, checked: it.checked, changes: changes, isLowest: last.min <= lo.min && changes > 0 };
  }

  function day(t) { return new Date(t).toISOString().slice(0, 10); }

  function csvCell(v) { var s = v === null || v === undefined ? '' : String(v); return /[",\n\r]/.test(s) || /^[=+\-@]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; }

  /** One row per saved price point, for Excel or Google Sheets. */
  function toCsv(h) {
    var rows = [['Product', 'Store', 'Link', 'Date', 'Lowest variant price', 'Highest variant price', 'Was price shown by the store', 'Variants in stock', 'Currency']];
    list(h).forEach(function (it) {
      it.points.forEach(function (p) { rows.push([it.title, it.host, it.url, day(p.t), p.min, p.max, p.was, p.stock + ' of ' + p.n, it.currency]); });
      var last = it.points[it.points.length - 1];
      if (it.checked > last.t) rows.push([it.title, it.host, it.url, day(it.checked), last.min, last.max, last.was, last.stock + ' of ' + last.n, it.currency]);
    });
    return rows.map(function (r) { return r.map(csvCell).join(','); }).join('\r\n') + '\r\n';
  }

  /** Points for a step chart: each saved change, then a final point at the last check. */
  function series(it) {
    var pts = it.points.map(function (p) { return { t: p.t, v: p.min }; });
    var last = pts[pts.length - 1];
    if (it.checked > last.t) pts.push({ t: it.checked, v: last.v });
    return pts;
  }

  /** A small SVG step chart (string). Width/height in px. */
  function sparkline(pts, w, h, color) {
    if (!pts.length) return '';
    var t0 = pts[0].t, t1 = pts[pts.length - 1].t, lo = Infinity, hi = -Infinity;
    pts.forEach(function (p) { lo = Math.min(lo, p.v); hi = Math.max(hi, p.v); });
    if (hi === lo) { hi += 1; lo -= 1; }
    var pad = 6, x = function (t) { return t1 === t0 ? w - pad : pad + (t - t0) / (t1 - t0) * (w - 2 * pad); };
    var y = function (v) { return pad + (hi - v) / (hi - lo) * (h - 2 * pad); };
    var d = 'M' + x(pts[0].t).toFixed(1) + ' ' + y(pts[0].v).toFixed(1);
    for (var i = 1; i < pts.length; i++) d += ' H' + x(pts[i].t).toFixed(1) + ' V' + y(pts[i].v).toFixed(1);
    if (pts.length === 1) d += ' H' + (w - pad);
    var dots = pts.map(function (p) { return '<circle cx="' + x(p.t).toFixed(1) + '" cy="' + y(p.v).toFixed(1) + '" r="2.5"/>'; }).join('');
    return '<svg viewBox="0 0 ' + w + ' ' + h + '" width="' + w + '" height="' + h + '" aria-hidden="true" focusable="false">' +
      '<path d="' + d + '" fill="none" stroke="' + (color || 'currentColor') + '" stroke-width="2" stroke-linejoin="round"/>' +
      '<g fill="' + (color || 'currentColor') + '">' + dots + '</g></svg>';
  }

  function waybackUrl(url) { return 'https://web.archive.org/web/*/' + url.replace(/^https?:\/\//, ''); }

  return { parseProductUrl: parseProductUrl, jsUrl: jsUrl, jsonUrl: jsonUrl, snapshot: snapshot, emptyHistory: emptyHistory,
    parseHistory: parseHistory, record: record, remove: remove, list: list, stats: stats, toCsv: toCsv, series: series,
    sparkline: sparkline, waybackUrl: waybackUrl, MAX_ITEMS: MAX_ITEMS, MAX_POINTS: MAX_POINTS };
});
