(function () {
  'use strict';
  var P = window.Pandapi, H = window.PandapiPriceHistory, $ = P.$;
  var KEY = 'pandapi-price-history';
  var RECHECK_AFTER = 6 * 3600 * 1000;   // re-check saved products on a visit when the last check is older than this
  var form = $('#ph-form'), input = $('#ph-in'), status = $('#ph-status'), out = $('#ph-result');
  var savedBox = $('#ph-saved'), savedList = $('#ph-list'), savedStatus = $('#ph-saved-status');
  var current = null, busy = false;

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function money(v, cur) {
    if (v === null || v === undefined) return '';
    try { if (cur) return new Intl.NumberFormat(undefined, { style: 'currency', currency: cur }).format(v); } catch (e) { /* unknown code */ }
    return (Math.round(v * 100) / 100).toFixed(2).replace(/\.00$/, '');
  }
  function date(iso) { var t = typeof iso === 'number' ? iso : Date.parse(iso); return isFinite(t) ? new Date(t).toLocaleDateString(undefined, { year: 'numeric', month: 'short', day: 'numeric' }) : ''; }
  function ago(t) {
    var d = Math.round((Date.now() - t) / 86400000);
    return d <= 0 ? 'today' : d === 1 ? 'yesterday' : d + ' days ago';
  }
  function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }

  function load() { try { return H.parseHistory(localStorage.getItem(KEY) || ''); } catch (e) { return H.emptyHistory(); } }
  function save(h) { try { localStorage.setItem(KEY, JSON.stringify(h)); return true; } catch (e) { return false; } }

  function getJson(url) {
    return fetch(url, { credentials: 'omit', headers: { Accept: 'application/json' } }).then(function (res) {
      if (!res.ok) { var e = new Error('HTTP ' + res.status); e.status = res.status; throw e; }
      return res.json();
    });
  }

  /** Read one product now: .js for prices and stock, .json (optional) for currency and last-changed dates. */
  function read(ref) {
    return Promise.all([getJson(H.jsUrl(ref)), getJson(H.jsonUrl(ref)).catch(function () { return null; })]).then(function (r) {
      var s = H.snapshot(r[0], r[1], ref, Date.now());
      if (!s) throw Object.assign(new Error('no prices'), { status: 'shape' });
      return s;
    });
  }

  function why(e, ref) {
    if (e && e.status === 404) return 'The store says that product does not exist (anymore). Check the link, or the product may have been removed.';
    if (e && (e.status === 401 || e.status === 403 || e.status === 423)) return ref.host + ' is password-protected or blocks this kind of request.';
    if (e && e.status === 429) return ref.host + ' asked us to slow down. Wait a minute and try again.';
    if (e && e.status === 'shape') return 'That page did not return Shopify product data. Is ' + ref.host + ' a Shopify store?';
    return 'Could not read ' + ref.host + '. It may not be a Shopify store, or it blocks requests from other websites.';
  }

  function verdict(s, it) {
    var cur = s.currency, bits = [];
    if (s.sale) bits.push('The store shows a <b>was price of ' + esc(money(s.sale.was, cur)) + '</b> (' + s.sale.pct + '% off' + (s.variants.length > 1 ? ' on the variant \u201c' + esc(s.sale.variant) + '\u201d' : '') + '). That is the "compare-at" price the store typed in: Shopify does not check that the product ever sold at it.');
    else bits.push('No sale price is shown right now: the store has not set a higher "was" price on any variant.');
    if (it) {
      var st = H.stats(it);
      if (st.changes) bits.push('Your saved history: ' + st.changes + ' price change' + (st.changes === 1 ? '' : 's') + ' since ' + esc(date(st.since)) + ', lowest <b>' + esc(money(st.lowest, cur)) + '</b> (' + esc(date(st.lowestAt)) + '), highest ' + esc(money(st.highest, cur)) + '.' + (st.isLowest ? ' <b>Today is the lowest price you have seen.</b>' : ''));
      else bits.push('You have been tracking it since ' + esc(date(st.since)) + ' and the price has not changed.');
    }
    if (s.updated) bits.push('The store last changed this product (price, stock or details) on <b>' + esc(date(s.updated)) + '</b>.');
    return bits.map(function (b) { return '<p>' + b + '</p>'; }).join('');
  }

  function showResult(s) {
    current = s;
    var h = load(), it = h.items[s.url], cur = s.currency;
    var price = s.min === s.max ? money(s.min, cur) : money(s.min, cur) + ' to ' + money(s.max, cur);
    var rows = s.variants.slice(0, 60).map(function (v) {
      return '<tr><td>' + esc(v.title) + '</td><td class="num">' + esc(money(v.price, cur)) + '</td><td class="num">' + (v.compareAt ? '<s>' + esc(money(v.compareAt, cur)) + '</s>' : '') +
        '</td><td>' + (v.available ? 'In stock' : 'Sold out') + '</td><td>' + esc(v.updated ? date(v.updated) : '') + '</td></tr>';
    }).join('');
    out.innerHTML =
      '<div class="ph-head">' + (s.image ? '<img class="ph-img" src="' + esc(s.image + (s.image.indexOf('?') >= 0 ? '&' : '?') + 'width=160') + '" alt="" width="80" height="80" loading="lazy">' : '') +
      '<div><h2 class="ph-title">' + esc(s.title) + '</h2><p class="meta">' + esc(s.vendor ? s.vendor + ' · ' : '') + esc(s.host) +
      (s.published ? ' · on sale since ' + esc(date(s.published)) : '') + '</p>' +
      '<p class="ph-price"><b>' + esc(price) + '</b>' + (s.sale ? ' <s>' + esc(money(s.sale.was, cur)) + '</s> <span class="ph-off">-' + s.sale.pct + '%</span>' : '') +
      ' <span class="meta ph-stock">' + (s.inStock ? s.inStock + ' of ' + s.variants.length + ' in stock' : 'Sold out') + '</span></p></div></div>' +
      '<div class="ph-verdict">' + verdict(s, it) + '</div>' +
      '<div class="row"><button type="button" id="ph-track">' + (it ? 'Saved: update my history' : 'Track this price in my browser') + '</button>' +
      '<a class="btn secondary" href="' + esc(H.waybackUrl(s.url)) + '" target="_blank" rel="noopener nofollow">See archived copies (Wayback Machine)</a></div>' +
      '<details class="ph-variants"' + (s.variants.length <= 6 ? ' open' : '') + '><summary>All ' + s.variants.length + ' variant' + (s.variants.length === 1 ? '' : 's') + '</summary>' +
      '<div class="table-wrap"><table class="preview"><thead><tr><th>Variant</th><th>Price</th><th>Was</th><th>Stock</th><th>Last changed</th></tr></thead><tbody>' + rows + '</tbody></table></div>' +
      (s.variants.length > 60 ? '<p class="meta">Showing the first 60 variants.</p>' : '') + '</details>';
    out.hidden = false;
    $('#ph-track').addEventListener('click', function () { track(s); });
  }

  function track(s) {
    var h = load(), r = H.record(h, s);
    if (!save(h)) { P.setStatus(status, 'Your browser would not let this page save (private mode or storage turned off).', 'error'); return; }
    P.setStatus(status, r === 'new' ? 'Saved. Open this page again any day and it re-checks the price and adds any change to the chart below.' :
      r === 'changed' ? 'The price changed since your last check, and the change is saved.' : 'Checked again: no change since your last check.', 'ok');
    showResult(s); renderSaved();
  }

  function check(raw) {
    var ref = H.parseProductUrl(raw);
    if (ref.error) { P.setStatus(status, ref.error, 'error'); return; }
    out.hidden = true;
    P.setStatus(status, 'Asking ' + ref.host + ' for the product\'s current prices...');
    try { history.replaceState(null, '', '?url=' + encodeURIComponent(ref.url)); } catch (e) { /* sandbox */ }
    read(ref).then(function (s) {
      P.setStatus(status, '');
      var h = load();
      if (h.items[s.url]) { H.record(h, s); save(h); renderSaved(); }
      showResult(s);
    }, function (e) { P.setStatus(status, why(e, ref), 'error'); });
  }

  function renderSaved() {
    var items = H.list(load());
    savedBox.hidden = !items.length;
    if (!items.length) return;
    savedList.innerHTML = items.map(function (it) {
      var st = H.stats(it), cur = it.currency;
      var trend = st.changes ? (st.isLowest ? '<span class="ph-low">lowest seen</span>' : 'lowest ' + esc(money(st.lowest, cur))) : 'no change yet';
      return '<li><div class="ph-row-main"><a href="' + esc(it.url) + '" target="_blank" rel="noopener nofollow">' + esc(it.title) + '</a>' +
        '<span class="meta">' + esc(it.host) + ' · since ' + esc(date(st.since)) + ' · checked ' + esc(ago(st.checked)) + (st.inStock ? '' : ' · sold out') + '</span></div>' +
        '<span class="ph-spark">' + H.sparkline(H.series(it), 120, 36) + '</span>' +
        '<span class="ph-now"><b>' + esc(money(st.now, cur)) + '</b><span class="meta">' + trend + '</span></span>' +
        '<span class="ph-acts"><button type="button" class="linklike" data-open="' + esc(it.url) + '">Open</button> <button type="button" class="linklike" data-remove="' + esc(it.url) + '" aria-label="Remove ' + esc(it.title) + '">Remove</button></span></li>';
    }).join('');
  }

  /** Re-check every saved product, one at a time, politely. */
  function recheckAll(onlyStale) {
    if (busy) return Promise.resolve();
    var h = load(), items = H.list(h).filter(function (it) { return !onlyStale || Date.now() - it.checked > RECHECK_AFTER; });
    if (!items.length) { if (!onlyStale) P.setStatus(savedStatus, 'Nothing to check.'); return Promise.resolve(); }
    busy = true;
    var changed = 0, failed = 0, i = 0;
    return (function next() {
      if (i >= items.length) return Promise.resolve();
      var it = items[i++], ref = H.parseProductUrl(it.url);
      P.setStatus(savedStatus, 'Checking ' + i + ' of ' + items.length + ': ' + it.title + '...');
      return read(ref).then(function (s) {
        var hh = load(); if (hh.items[it.url] && H.record(hh, s) === 'changed') changed++; save(hh);
      }, function () { failed++; }).then(function () { return sleep(600); }).then(next);
    })().then(function () {
      busy = false; renderSaved();
      P.setStatus(savedStatus, 'Checked ' + items.length + ' product' + (items.length === 1 ? '' : 's') + ': ' +
        (changed ? changed + ' price change' + (changed === 1 ? '' : 's') + ' saved' : 'no price changes') + (failed ? ', ' + failed + ' could not be read' : '') + '.', failed ? 'error' : 'ok');
    });
  }

  form.addEventListener('submit', function (e) { e.preventDefault(); check(input.value); });
  document.querySelectorAll('[data-try]').forEach(function (b) { b.addEventListener('click', function () { input.value = b.getAttribute('data-try'); check(input.value); }); });
  savedList.addEventListener('click', function (e) {
    var o = e.target.closest('[data-open]'), r = e.target.closest('[data-remove]');
    if (o) { input.value = o.getAttribute('data-open'); check(input.value); form.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
    if (r) { var h = load(); H.remove(h, r.getAttribute('data-remove')); save(h); renderSaved(); if (current && current.url === r.getAttribute('data-remove')) showResult(current); }
  });
  $('#ph-recheck').addEventListener('click', function () { recheckAll(false); });
  $('#ph-csv').addEventListener('click', function () { P.downloadText(H.toCsv(load()), 'shopify-price-history.csv', 'text/csv;charset=utf-8'); });

  renderSaved();
  var q = new URLSearchParams(location.search).get('url');
  if (q) { input.value = q; check(q); }
  recheckAll(true);
})();
