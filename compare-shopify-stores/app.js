(function () {
  'use strict';
  var P = window.Pandapi, S = window.PandapiShop, C = window.PandapiCompare, T = window.PandapiTables, J = window.PandapiJson, $ = P.$;
  var form = $('#cmp-form'), status = $('#status'), out = $('#results');
  var inputs = Array.prototype.slice.call(document.querySelectorAll('.cmp-in'));
  var MAX_PAGES = 8;   // up to 2,000 products per store, read politely one page at a time
  var state = null, controller = null;

  function plural(n, one, many) { return Number(n).toLocaleString() + ' ' + (n === 1 ? one : many); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }

  function getJson(url, signal) {
    return fetch(url, { signal: signal, credentials: 'omit', headers: { Accept: 'application/json' } }).then(function (res) {
      if (!res.ok) { var e = new Error('HTTP ' + res.status); e.status = res.status; throw e; }
      return res.json();
    });
  }

  function why(e, host) {
    if (e.status === 404 || e.status === 'shape') return host + ' doesn\'t share a product list (it may not be a Shopify store)';
    if (e.status === 430 || e.status === 429) return host + ' is limiting requests right now';
    if (e.status === 401 || e.status === 403) return host + ' refused the request (password-protected or blocks outside visitors)';
    if (e.status === 'empty') return host + ' has no products published';
    return 'couldn\'t read ' + host + ' (not a Shopify store, or it blocks requests from other websites)';
  }

  /* Read one store: /meta.json, then /products.json page by page. */
  function readStore(st, signal, onPage) {
    var meta = null, rows = [], complete = false;
    return getJson(S.metaUrl(st.origin), signal).then(function (m) { meta = m && typeof m === 'object' ? m : null; }, function (e) { if (e.name === 'AbortError') throw e; })
      .then(function next(page) {
        page = page || 1;
        return getJson(S.productsUrl(st.origin, page), signal).then(function (data) {
          var list = data && Array.isArray(data.products) ? data.products : null;
          if (!list) throw Object.assign(new Error('not a product list'), { status: 'shape' });
          list.forEach(function (p) { rows.push(S.productRow(p, st.origin)); });
          onPage(rows.length);
          if (list.length < S.PAGE_SIZE) { complete = true; return; }
          if (page >= MAX_PAGES) return;
          return sleep(350).then(function () { return next(page + 1); });
        });
      })
      .then(function () {
        if (!rows.length) throw Object.assign(new Error('empty'), { status: 'empty' });
        return C.storeStats(st, meta, rows, { complete: complete });
      }, function (e) {
        if (e.name === 'AbortError') throw e;
        if (rows.length) return C.storeStats(st, meta, rows, { complete: false });   // a later page failed: keep what we have
        throw e;
      });
  }

  function compare(values) {
    var parsed = C.parseStores(values);
    if (parsed.stores.length < 2) { P.setStatus(status, parsed.errors[0] || 'Type at least two stores to compare, like allbirds.com and rothys.com.', 'error'); return; }
    if (controller) controller.abort();
    controller = new AbortController();
    var signal = controller.signal, stats = [], skipped = parsed.errors.slice();
    out.hidden = true; $('#btn-xlsx').disabled = true;
    try { history.replaceState(null, '', '?stores=' + parsed.stores.map(function (s) { return encodeURIComponent(s.host); }).join(',')); } catch (e) { /* file:// or sandbox */ }
    var chain = Promise.resolve();
    parsed.stores.forEach(function (st, i) {
      chain = chain.then(function () {
        P.setStatus(status, 'Reading store ' + (i + 1) + ' of ' + parsed.stores.length + ': ' + st.host + '...');
        return readStore(st, signal, function (n) { P.setStatus(status, 'Reading store ' + (i + 1) + ' of ' + parsed.stores.length + ': ' + st.host + ', ' + plural(n, 'product', 'products') + ' so far...'); })
          .then(function (s) { stats.push(s); }, function (e) { if (e.name === 'AbortError') throw e; skipped.push(why(e, st.host)); });
      });
    });
    chain.then(function () {
      if (stats.length < 2) {
        P.setStatus(status, 'Need two stores that answer to compare. ' + skipped.join('. ') + '.', 'error');
        return;
      }
      state = { stats: stats };
      draw();
      P.setStatus(status, 'Compared ' + stats.length + ' stores.' + (skipped.length ? ' Skipped: ' + skipped.join('; ') + '.' : ''), skipped.length ? 'error' : 'ok');
    }).catch(function (e) { if (e.name !== 'AbortError') P.setStatus(status, 'Something went wrong: ' + e.message, 'error'); });
  }

  function fmt(v, r, s) {
    if (v === null || v === undefined || v === '') return 'n/a';
    if (r.money) return S.money(v, s.currency);
    if (typeof v === 'number') return v.toLocaleString() + (r.unit || '');
    return String(v).slice(0, 7);
  }

  function draw() {
    var stats = state.stats;
    var head = '<tr><th></th>' + stats.map(function (s) { return '<th><a href="' + esc(s.origin) + '" rel="noopener nofollow" target="_blank">' + esc(s.name) + '</a><br><span class="meta">' + esc(s.host) + (s.currency ? ' · ' + esc(s.currency) : '') + '</span></th>'; }).join('') + '</tr>';
    $('#cmp-table').innerHTML = head + C.compareRows(stats).map(function (r) {
      return '<tr><th scope="row">' + esc(r.label) + '</th>' + r.values.map(function (v, i) {
        return '<td class="num' + (r.leader === i ? ' lead' : '') + '">' + esc(fmt(v, r, stats[i])) + (r.leader === i ? ' <span class="crown" title="Highest' + (r.key === 'medianPrice' ? ' (lowest price)' : '') + '">★</span>' : '') + '</td>';
      }).join('') + '</tr>';
    }).join('');
    var partial = stats.filter(function (s) { return !s.complete; });
    $('#cmp-note').textContent = (partial.length ? 'For big stores the page reads the newest ' + (MAX_PAGES * S.PAGE_SIZE).toLocaleString() + ' products (' + partial.map(function (s) { return s.name; }).join(', ') + '); the shares and prices cover those. ' : '') +
      (stats.some(function (s) { return s.currency !== stats[0].currency; }) ? 'The stores use different currencies, so prices are not ranked. ' : '') + '★ marks the leader on each line (for the typical price, the cheapest store).';

    var types = C.priceByType(stats, 12);
    $('#types-box').hidden = !types.length;
    $('#type-table').innerHTML = '<tr><th>Product type</th>' + stats.map(function (s) { return '<th>' + esc(s.name) + '</th>'; }).join('') + '</tr>' + types.map(function (t) {
      var meds = t.cells.map(function (c) { return c ? c.median : null; }).filter(function (v) { return v !== null; });
      var low = Math.min.apply(null, meds);
      return '<tr><th scope="row">' + esc(t.type) + '</th>' + t.cells.map(function (c, i) {
        return c ? '<td class="num' + (c.median === low && meds.length > 1 ? ' lead' : '') + '">' + esc(S.money(c.median, stats[i].currency)) + '<br><span class="meta">' + plural(c.count, 'product', 'products') + '</span></td>' : '<td class="meta">none</td>';
      }).join('') + '</tr>';
    }).join('');

    var max = 1;
    stats.forEach(function (s) { s.months.forEach(function (m) { if (m.count > max) max = m.count; }); });
    $('#launch-table').innerHTML = '<tr><th>Month</th>' + stats.map(function (s) { return '<th>' + esc(s.name) + '</th>'; }).join('') + '</tr>' + stats[0].months.slice(-6).reverse().map(function (m, k) {
      return '<tr><th scope="row">' + esc(m.key) + '</th>' + stats.map(function (s) {
        var c = s.months[s.months.length - 1 - k].count;
        return '<td><span class="hbar" style="width:' + Math.max(2, Math.round(c / max * 100)) + '%"></span> ' + c + '</td>';
      }).join('') + '</tr>';
    }).join('');

    $('#watch-stores').textContent = stats.map(function (s) { return s.name; }).join(', ');
    out.hidden = false;
    $('#btn-xlsx').disabled = false;
  }

  $('#btn-xlsx').addEventListener('click', function () {
    if (!state) return;
    var stats = state.stats, used = { comparison: true, 'price by type': true, 'launches by month': true };
    var cmp = C.comparisonSheet(stats), ty = C.typeSheet(stats);
    var launches = stats[0].months.map(function (m, k) { var o = { Month: m.key }; stats.forEach(function (s) { o[s.name] = s.months[k].count; }); return o; });
    var sheets = [{ name: 'Comparison', rows: cmp.rows, columns: cmp.columns }, { name: 'Price by type', rows: ty.rows, columns: ty.columns },
      { name: 'Launches by month', rows: launches, columns: ['Month'].concat(stats.map(function (s) { return s.name; })) }]
      .concat(stats.map(function (s) { return { name: C.sheetName(s.name, used), rows: S.exportRows(s.rows), columns: S.COLUMNS }; }));
    var wb = T.workbook(sheets, { numbers: true });
    var enc = new TextEncoder(), zip = {};
    Object.keys(wb.files).forEach(function (k) { zip[k] = enc.encode(wb.files[k]); });
    P.downloadBlob(new Blob([window.fflate.zipSync(zip, { level: 6 })], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' }), 'shopify-store-comparison-' + new Date().toISOString().slice(0, 10) + '.xlsx');
    P.setStatus(status, 'Excel file downloaded: the comparison, price by product type, launches by month and every product of each store.', 'ok');
  });

  form.addEventListener('submit', function (e) { e.preventDefault(); compare(inputs.map(function (i) { return i.value; })); });
  Array.prototype.forEach.call(document.querySelectorAll('[data-stores]'), function (b) {
    b.addEventListener('click', function () {
      var list = b.getAttribute('data-stores').split(',');
      inputs.forEach(function (i, k) { i.value = list[k] || ''; });
      compare(list);
    });
  });
  var q = new URLSearchParams(location.search).get('stores');
  if (q) { var list = q.split(',').slice(0, C.MAX_STORES); inputs.forEach(function (i, k) { i.value = list[k] || ''; }); compare(list); }
})();
