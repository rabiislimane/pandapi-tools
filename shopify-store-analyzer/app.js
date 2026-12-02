(function () {
  'use strict';
  var P = window.Pandapi, S = window.PandapiShop, T = window.PandapiTables, J = window.PandapiJson, $ = P.$;
  var form = $('#store-form'), input = $('#store-in'), status = $('#status'), out = $('#results');
  var viewSel = $('#f-view'), fQuery = $('#f-q'), table = $('#preview'), note = $('#preview-note');
  var buttons = ['#btn-xlsx', '#btn-csv'].map(function (s) { return $(s); });
  var MAX_PAGES = 20, SHOW = 100;   // 20 pages x 250 = up to 5,000 products, read politely one page at a time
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

  function inspect(raw) {
    var st = S.normalizeStore(raw);
    if (st.error) { P.setStatus(status, st.error, 'error'); return; }
    if (controller) controller.abort();
    controller = new AbortController();
    var signal = controller.signal;
    out.hidden = true; $('#best').hidden = true; buttons.forEach(function (b) { b.disabled = true; });
    P.setStatus(status, 'Asking ' + st.host + ' for its store details...');
    try { history.replaceState(null, '', '?store=' + encodeURIComponent(st.host)); } catch (e) { /* file:// or sandbox */ }
    var meta = null, rows = [], complete = false;
    getJson(S.metaUrl(st.origin), signal).then(function (m) { meta = m && typeof m === 'object' ? m : null; }, function (e) { if (e.name === 'AbortError') throw e; })
      .then(function next(page) {
        page = page || 1;
        P.setStatus(status, 'Reading products' + (rows.length ? ': ' + plural(rows.length, 'product', 'products') + ' so far' : '') + '...');
        return getJson(S.productsUrl(st.origin, page), signal).then(function (data) {
          var list = data && Array.isArray(data.products) ? data.products : null;
          if (!list) throw Object.assign(new Error('not a product list'), { status: 'shape' });
          list.forEach(function (p) { rows.push(S.productRow(p, st.origin)); });
          if (list.length < S.PAGE_SIZE) { complete = true; return; }
          if (page >= MAX_PAGES) return;
          return sleep(350).then(function () { return next(page + 1); });
        });
      })
      .then(function () {
        if (!rows.length && !meta) throw Object.assign(new Error('empty'), { status: 'empty' });
        state = { store: st, meta: meta, rows: rows, summary: S.summarize(meta, rows, { complete: complete }), best: null };
        draw();
        return findBestSellers(st, signal).then(function (best) {
          if (best && state && state.store === st) { state.best = best; drawBest(); }
        }, function () { /* best sellers are a bonus: ignore failures */ });
      })
      .catch(function (e) {
        if (e.name === 'AbortError') return;
        if (rows.length) {   // a later page failed: show what we have
          state = { store: st, meta: meta, rows: rows, summary: S.summarize(meta, rows, { complete: false }) };
          draw();
          P.setStatus(status, 'The store stopped answering after ' + plural(rows.length, 'product', 'products') + ' (it may limit how fast it can be read). Showing those.', 'error');
          return;
        }
        var msg;
        if (e.status === 404 || e.status === 'shape') msg = st.host + ' doesn\'t share a product list. Either it isn\'t a Shopify store, or it has switched the list off.';
        else if (e.status === 430 || e.status === 429) msg = st.host + ' is limiting requests right now. Wait a minute and try again.';
        else if (e.status === 401 || e.status === 403) msg = st.host + ' refused the request (it may be password-protected or block outside visitors).';
        else if (e.status === 'empty') msg = st.host + ' answered, but has no products published.';
        else msg = 'Couldn\'t read ' + st.host + '. It may not be a Shopify store, or it blocks requests from other websites. Check the address, or try the store\'s main domain.';
        P.setStatus(status, msg, 'error');
      });
  }


  /* The store's own "Best sellers" collection, in the order the store shows it. */
  function findBestSellers(st, signal) {
    var found = [];
    function page(n) {
      return getJson(S.collectionsUrl(st.origin, n), signal).then(function (d) {
        var list = d && Array.isArray(d.collections) ? d.collections : [];
        found = found.concat(list);
        if (list.length === 250 && n < 4) return sleep(300).then(function () { return page(n + 1); });
      });
    }
    function tryHandle(i) {
      if (i >= 2) return null;
      var h = S.BEST_FIRST[i];
      return getJson(S.collectionProductsUrl(st.origin, h), signal).then(function (d) { return d && d.products && d.products.length ? { handle: h, title: 'Best sellers', products: d.products } : tryHandle(i + 1); },
        function (e) { if (e.name === 'AbortError') throw e; return tryHandle(i + 1); });
    }
    return page(1).catch(function (e) { if (e.name === 'AbortError') throw e; }).then(function () {
      var c = S.pickBestSellers(found);
      if (!c) return tryHandle(0);
      return getJson(S.collectionProductsUrl(st.origin, c.handle), signal).then(function (d) { return { handle: c.handle, title: c.title || c.handle, products: (d && d.products) || [] }; });
    }).then(function (b) {
      if (!b || !b.products.length) return null;
      return { handle: b.handle, title: b.title, rows: b.products.map(function (p, i) { var r = S.productRow(p, st.origin); r.Rank = i + 1; return r; }) };
    });
  }

  function drawBest() {
    var b = state.best, cur = state.summary.currency, box = $('#best');
    box.hidden = false;
    $('#best-src').innerHTML = 'From the store\'s own <a href="' + esc(state.store.origin + '/collections/' + b.handle) + '" rel="noopener nofollow" target="_blank">' + esc(b.title) + '</a> collection, in the order the store shows it (the store chooses this order; it is usually its sales ranking).';
    $('#best-list').innerHTML = b.rows.slice(0, 12).map(function (r) {
      return '<li><span class="rank">' + r.Rank + '</span>' + (r.Image ? '<img class="thumb" loading="lazy" alt="" width="40" height="40" src="' + esc(r.Image + (r.Image.indexOf('?') === -1 ? '?' : '&') + 'width=80') + '">' : '<span class="thumb"></span>') +
        '<a href="' + esc(r.URL) + '" rel="noopener nofollow" target="_blank">' + esc(r.Product) + '</a><b>' + esc(S.money(r.Price, cur)) + (r['Discount %'] ? ' <span class="meta">(' + r['Discount %'] + '% off)</span>' : '') + '</b></li>';
    }).join('');
  }

  function stat(label, value, sub) {
    return '<div class="stat"><span class="stat-label">' + esc(label) + '</span><b>' + esc(value) + '</b>' + (sub ? '<span class="stat-sub">' + esc(sub) + '</span>' : '') + '</div>';
  }

  function draw() {
    var s = state.summary, cur = s.currency, name = s.name || state.store.host;
    $('#store-title').textContent = name;
    var bits = [];
    if (s.place) bits.push(s.place);
    if (cur) bits.push('prices in ' + cur);
    if (s.shipsTo) bits.push('ships to ' + plural(s.shipsTo, 'country', 'countries'));
    if (s.shopPay) bits.push('Shop Pay instalments');
    $('#store-sub').innerHTML = '<a href="' + esc(state.store.origin) + '" rel="noopener nofollow" target="_blank">' + esc(s.domain || state.store.host) + '</a>' + (bits.length ? ' · ' + esc(bits.join(' · ')) : '');
    $('#store-desc').textContent = s.description;
    var total = s.publishedProducts !== null ? s.publishedProducts : s.loaded;
    var cards = [
      stat('Products', total.toLocaleString(), s.collections !== null ? plural(s.collections, 'collection', 'collections') : ''),
      stat('New in 30 days', s.new30.toLocaleString(), s.new7 ? s.new7 + ' in the last 7 days' : 'none in the last 7 days'),
      stat('On sale now', s.onSale.toLocaleString(), s.avgDiscount ? 'average ' + s.avgDiscount + '% off' : ''),
      stat('Sold out', s.soldOut.toLocaleString(), s.loaded ? Math.round(s.soldOut / s.loaded * 100) + '% of products' : ''),
      stat('Typical price', s.medianPrice !== null ? S.money(s.medianPrice, cur) : 'n/a', s.minPrice !== null ? S.money(s.minPrice, cur) + ' to ' + S.money(s.maxPrice, cur) : ''),
      stat('Oldest listing', s.oldest ? s.oldest.slice(0, 7) : 'n/a', s.newest ? 'newest ' + s.newest : ''),
    ];
    $('#stats').innerHTML = cards.join('');
    var max = Math.max.apply(null, s.months.map(function (m) { return m.count; }).concat([1]));
    $('#chart').innerHTML = s.months.map(function (m) {
      return '<div class="bar" title="' + esc(m.key + ': ' + plural(m.count, 'product', 'products')) + '"><span class="bar-n">' + (m.count || '') + '</span><span class="bar-fill" style="height:' + Math.round(m.count / max * 100) + '%"></span><span class="bar-label">' + esc(m.label) + '</span></div>';
    }).join('');
    function list(items) { return items.map(function (i) { return '<li><span>' + esc(i.name) + '</span><b>' + i.count.toLocaleString() + '</b></li>'; }).join(''); }
    $('#types').innerHTML = list(s.types);
    $('#vendors').innerHTML = list(s.vendors);
    var partial = !s.complete && s.loaded;
    $('#coverage').textContent = partial ? 'Read the newest ' + plural(s.loaded, 'product', 'products') + ' of this store (the analyzer stops at ' + (MAX_PAGES * S.PAGE_SIZE).toLocaleString() + '). The numbers below cover those.' : (s.loaded ? 'All ' + plural(s.loaded, 'product', 'products') + ' read.' : '');
    $('#watch-store').textContent = name;
    out.hidden = false;
    buttons.forEach(function (b) { b.disabled = !state.rows.length; });
    P.setStatus(status, 'Done: ' + plural(s.loaded, 'product', 'products') + ' from ' + (s.name || state.store.host) + '.', 'ok');
    renderTable();
  }

  function rowsInView() { return state ? S.view(state.rows, viewSel.value, fQuery.value) : []; }

  function renderTable() {
    var rows = rowsInView(), cur = state.summary.currency;
    var head = '<tr><th></th><th>Product</th><th>Type</th><th>Price</th><th>Was</th><th>Off</th><th>In stock</th><th>Published</th></tr>';
    table.innerHTML = head + rows.slice(0, SHOW).map(function (r) {
      return '<tr><td>' + (r.Image ? '<img class="thumb" loading="lazy" alt="" width="40" height="40" src="' + esc(r.Image + (r.Image.indexOf('?') === -1 ? '?' : '&') + 'width=80') + '">' : '') + '</td>' +
        '<td><a href="' + esc(r.URL) + '" rel="noopener nofollow" target="_blank">' + esc(r.Product) + '</a>' + (r.Vendor ? '<br><span class="meta">' + esc(r.Vendor) + '</span>' : '') + '</td>' +
        '<td>' + esc(r.Type) + '</td><td class="num">' + esc(S.money(r.Price, cur)) + (r['Highest price'] ? '+' : '') + '</td>' +
        '<td class="num">' + esc(S.money(r['Compare-at price'], cur)) + '</td><td class="num">' + (r['Discount %'] ? r['Discount %'] + '%' : '') + '</td>' +
        '<td>' + esc(r['In stock']) + '</td><td>' + esc(r.Published) + '</td></tr>';
    }).join('');
    note.textContent = rows.length > SHOW ? 'Showing ' + SHOW + ' of ' + plural(rows.length, 'product', 'products') + '. Download Excel or CSV for all of them.' : plural(rows.length, 'product', 'products') + '.';
  }

  function fileBase() { return String(state.summary.name || state.store.host).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40) + '-products'; }

  $('#btn-xlsx').addEventListener('click', function () {
    if (!state) return;
    var s = state.summary, rows = S.exportRows(rowsInView());
    var info = [
      ['Store', s.name], ['Address', s.domain || state.store.host], ['Location', s.place], ['Currency', s.currency], ['Products published', s.publishedProducts], ['Products read', s.loaded],
      ['New in 30 days', s.new30], ['On sale', s.onSale], ['Average discount %', s.avgDiscount], ['Sold out', s.soldOut], ['Median price', s.medianPrice], ['Lowest price', s.minPrice],
      ['Highest price', s.maxPrice], ['Oldest product', s.oldest], ['Read on', new Date().toISOString().slice(0, 10)], ['Made with', 'Pandapi Shopify Store Analyzer']]
      .map(function (x) { return { Field: x[0], Value: x[1] == null ? '' : x[1] }; });
    var months = s.months.map(function (m) { return { Month: m.key, 'Products published': m.count }; });
    var wb = T.workbook([{ name: 'Products', rows: rows, columns: S.COLUMNS }, { name: 'Summary', rows: info, columns: ['Field', 'Value'] }, { name: 'Launches by month', rows: months, columns: ['Month', 'Products published'] }].concat(state.best ? [{ name: 'Best sellers', rows: state.best.rows.map(function (r) { var o = { Rank: r.Rank }; S.COLUMNS.forEach(function (c) { o[c] = r[c]; }); return o; }), columns: ['Rank'].concat(S.COLUMNS) }] : []), { numbers: true });
    var enc = new TextEncoder(), zip = {};
    Object.keys(wb.files).forEach(function (k) { zip[k] = enc.encode(wb.files[k]); });
    P.downloadBlob(new Blob([window.fflate.zipSync(zip, { level: 6 })], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' }), fileBase() + '.xlsx');
    P.setStatus(status, 'Excel file downloaded: ' + plural(rows.length, 'product', 'products') + ', a Summary sheet and launches by month.', 'ok');
  });
  $('#btn-csv').addEventListener('click', function () {
    if (!state) return;
    var rows = S.exportRows(rowsInView());
    P.downloadText(J.toCSV(rows, S.COLUMNS, { delimiter: ',', protectFormulas: true }), fileBase() + '.csv', 'text/csv;charset=utf-8');
    P.setStatus(status, 'CSV downloaded: ' + plural(rows.length, 'product', 'products') + '.', 'ok');
  });

  form.addEventListener('submit', function (e) { e.preventDefault(); inspect(input.value); });
  Array.prototype.forEach.call(document.querySelectorAll('[data-store]'), function (b) {
    b.addEventListener('click', function () { input.value = b.getAttribute('data-store'); inspect(input.value); });
  });
  viewSel.addEventListener('change', function () { if (state) renderTable(); });
  var t = null;
  fQuery.addEventListener('input', function () { clearTimeout(t); t = setTimeout(function () { if (state) renderTable(); }, 150); });

  var q = new URLSearchParams(location.search).get('store');
  if (q) { input.value = q; inspect(q); }
})();
