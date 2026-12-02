/* Shopify Store Compare core. Pure functions; works in the browser (window.PandapiCompare) and in Node (module.exports).
   Builds on the Store Analyzer core (PandapiShop): each store is read the same way, then put side by side. */
(function (root, factory) {
  var api = factory(typeof module === 'object' && module.exports ? require('../shopify-store-analyzer/inspect.js') : root.PandapiShop);
  if (typeof module === 'object' && module.exports) module.exports = api; else root.PandapiCompare = api;
})(typeof self !== 'undefined' ? self : this, function (S) {
  'use strict';

  var MAX_STORES = 4;
  var DAY = 86400000;

  /** Split what someone pastes (one per box, or several separated by commas, spaces or new lines) into unique stores. */
  function parseStores(inputs) {
    var parts = [];
    (Array.isArray(inputs) ? inputs : [inputs]).forEach(function (v) {
      String(v || '').split(/[\s,;]+/).forEach(function (p) { if (p.trim()) parts.push(p.trim()); });
    });
    var stores = [], errors = [], seen = {};
    parts.forEach(function (p) {
      var st = S.normalizeStore(p);
      if (st.error) { errors.push(p + ': ' + st.error); return; }
      var key = st.host.replace(/^www\./, '');
      if (seen[key]) return;
      seen[key] = true;
      stores.push(st);
    });
    if (stores.length > MAX_STORES) { errors.push('Compare up to ' + MAX_STORES + ' stores at a time. Using the first ' + MAX_STORES + '.'); stores = stores.slice(0, MAX_STORES); }
    return { stores: stores, errors: errors };
  }

  function round(n) { return Math.round(n); }
  function median(arr) {
    if (!arr.length) return null;
    var a = arr.slice().sort(function (x, y) { return x - y; }), m = a.length >> 1;
    return a.length % 2 ? a[m] : Math.round((a[m - 1] + a[m]) / 2 * 100) / 100;
  }

  var BANDS = [[0, 25], [25, 50], [50, 100], [100, 200], [200, Infinity]];
  function bandLabel(b) { return b[1] === Infinity ? b[0] + '+' : b[0] + '-' + b[1]; }

  /** Everything the comparison needs for one store. */
  function storeStats(store, meta, rows, opts) {
    opts = opts || {};
    var now = opts.now || Date.now();
    var s = S.summarize(meta, rows, { now: now, complete: opts.complete });
    var prices = rows.map(function (r) { return r.Price; }).filter(function (n) { return n !== null && n > 0; });
    var bands = BANDS.map(function (b) { return { label: bandLabel(b), count: prices.filter(function (p) { return p >= b[0] && p < b[1]; }).length }; });
    var n = rows.length;
    return {
      host: store.host,
      origin: store.origin,
      name: s.name || store.host,
      currency: s.currency,
      place: s.place,
      shipsTo: s.shipsTo,
      products: s.publishedProducts !== null ? s.publishedProducts : n,
      loaded: n,
      complete: !!opts.complete,
      new30: s.new30,
      new90: rows.filter(function (r) { return r._published && now - r._published <= 90 * DAY; }).length,
      onSale: s.onSale,
      salePct: n ? round(s.onSale / n * 100) : null,
      avgDiscount: s.avgDiscount,
      maxDiscount: rows.reduce(function (m, r) { return Math.max(m, r['Discount %'] || 0); }, 0) || null,
      soldOut: s.soldOut,
      soldOutPct: n ? round(s.soldOut / n * 100) : null,
      medianPrice: s.medianPrice,
      minPrice: s.minPrice,
      maxPrice: s.maxPrice,
      bands: bands,
      types: s.types,
      vendors: s.vendors,
      months: s.months,
      oldest: s.oldest,
      shopPay: s.shopPay,
      rows: rows,
    };
  }

  /* Metrics shown side by side. best: 'max' or 'min' marks the leader; none for plain facts. */
  var METRICS = [
    { key: 'products', label: 'Products', best: 'max' },
    { key: 'new30', label: 'New in the last 30 days', best: 'max' },
    { key: 'new90', label: 'New in the last 90 days', best: 'max' },
    { key: 'salePct', label: 'Share of products on sale', best: 'max', unit: '%' },
    { key: 'avgDiscount', label: 'Average discount on sale items', best: 'max', unit: '%' },
    { key: 'maxDiscount', label: 'Deepest discount', best: 'max', unit: '%' },
    { key: 'soldOutPct', label: 'Share of products sold out', best: 'max', unit: '%' },
    { key: 'medianPrice', label: 'Typical (median) price', best: 'min', money: true },
    { key: 'minPrice', label: 'Cheapest product', money: true },
    { key: 'maxPrice', label: 'Most expensive product', money: true },
    { key: 'shipsTo', label: 'Ships to (countries)', best: 'max' },
    { key: 'oldest', label: 'Oldest listing' },
  ];

  /** Rows for the side-by-side table. Prices are only ranked when every store uses the same currency. */
  function compareRows(stats) {
    var sameCurrency = stats.every(function (s) { return s.currency && s.currency === stats[0].currency; });
    return METRICS.map(function (m) {
      var vals = stats.map(function (s) { return s[m.key]; });
      var nums = vals.filter(function (v) { return typeof v === 'number'; });
      var leader = -1;
      if (m.best && nums.length >= 2 && (!m.money || sameCurrency)) {
        var target = m.best === 'max' ? Math.max.apply(null, nums) : Math.min.apply(null, nums);
        var hits = vals.filter(function (v) { return v === target; }).length;
        if (hits === 1 && target !== 0) leader = vals.indexOf(target);
      }
      return { key: m.key, label: m.label, unit: m.unit || '', money: !!m.money, values: vals, leader: leader };
    });
  }

  /** Median price per product type, for types that at least two stores sell. Shows who is cheaper for the same kind of product. */
  function priceByType(stats, top) {
    var byStore = stats.map(function (s) {
      var m = {};
      s.rows.forEach(function (r) {
        var t = String(r.Type || '').trim().toLowerCase();
        if (!t || r.Price === null || !(r.Price > 0)) return;
        (m[t] = m[t] || { name: r.Type, prices: [] }).prices.push(r.Price);
      });
      return m;
    });
    var all = {};
    byStore.forEach(function (m) { Object.keys(m).forEach(function (k) { all[k] = all[k] || m[k].name; }); });
    var out = Object.keys(all).map(function (k) {
      var cells = byStore.map(function (m) { return m[k] ? { count: m[k].prices.length, median: median(m[k].prices) } : null; });
      return { type: all[k], cells: cells, stores: cells.filter(Boolean).length, total: cells.reduce(function (a, c) { return a + (c ? c.count : 0); }, 0) };
    }).filter(function (r) { return r.stores >= 2; });
    out.sort(function (a, b) { return b.stores - a.stores || b.total - a.total || a.type.localeCompare(b.type); });
    return out.slice(0, top || 12);
  }

  /** Flat rows for the Excel "Comparison" sheet. */
  function comparisonSheet(stats) {
    var rows = compareRows(stats).map(function (r) {
      var o = { Metric: r.label + (r.unit ? ' (' + r.unit + ')' : '') };
      stats.forEach(function (s, i) { o[s.name] = r.values[i] == null ? '' : r.values[i]; });
      o.Leader = r.leader >= 0 ? stats[r.leader].name : '';
      return o;
    });
    rows.push((function () { var o = { Metric: 'Currency' }; stats.forEach(function (s) { o[s.name] = s.currency; }); o.Leader = ''; return o; })());
    return { rows: rows, columns: ['Metric'].concat(stats.map(function (s) { return s.name; })).concat(['Leader']) };
  }

  function typeSheet(stats) {
    var cols = ['Product type'];
    stats.forEach(function (s) { cols.push(s.name + ' median price', s.name + ' products'); });
    var rows = priceByType(stats, 50).map(function (t) {
      var o = { 'Product type': t.type };
      stats.forEach(function (s, i) { var c = t.cells[i]; o[s.name + ' median price'] = c ? c.median : ''; o[s.name + ' products'] = c ? c.count : 0; });
      return o;
    });
    return { rows: rows, columns: cols };
  }

  /** Sheet names: Excel allows 31 characters and no []:*?/\ ; names must be unique. */
  function sheetName(name, used) {
    var base = String(name || 'Store').replace(/[\[\]:*?\/\\]/g, ' ').trim().slice(0, 28) || 'Store', n = base, i = 2;
    while (used[n.toLowerCase()]) n = base.slice(0, 26) + ' ' + (i++);
    used[n.toLowerCase()] = true;
    return n;
  }

  return { MAX_STORES: MAX_STORES, METRICS: METRICS, parseStores: parseStores, storeStats: storeStats, compareRows: compareRows,
    priceByType: priceByType, comparisonSheet: comparisonSheet, typeSheet: typeSheet, sheetName: sheetName };
});
