(function () {
  'use strict';
  var P = window.Pandapi, S = window.PandapiShop, D = window.PandapiTheme, $ = P.$;
  var DB = D.indexDb(window.PandapiThemeDB);
  var form = $('#td-form'), input = $('#td-in'), status = $('#status'), out = $('#td-result');
  var pasteBox = $('#td-paste'), pasteSrc = $('#td-src');
  var many = $('#td-many'), listIn = $('#td-list'), mStatus = $('#td-many-status'), mTable = $('#td-table'), csvBtn = $('#td-csv');
  var MAX_MANY = 10, GAP_MS = 3500;   // the free page reader allows 20 pages a minute from one visitor
  var controller = null, manyRows = [];

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
  function num(n) { return Number(n).toLocaleString('en-US'); }

  function getMeta(origin, signal) {
    return fetch(S.metaUrl(origin), { signal: signal, credentials: 'omit', headers: { Accept: 'application/json' } })
      .then(function (r) { return r.ok ? r.json() : null; }).then(function (m) { return m && typeof m === 'object' && m.myshopify_domain ? m : null; }, function (e) { if (e.name === 'AbortError') throw e; return null; });
  }

  /* The store's home page as HTML, through the free Jina Reader (browsers can't read another site's page directly). */
  function getPage(origin, signal, tries) {
    tries = tries || 0;
    return fetch(D.readerUrl(origin), { signal: signal, credentials: 'omit', headers: { 'X-Return-Format': 'html' } }).then(function (r) {
      if (!r.ok) {
        if (tries < 1 && (r.status === 401 || r.status === 429 || r.status >= 500)) return sleep(4000).then(function () { return getPage(origin, signal, tries + 1); });
        var e = new Error('HTTP ' + r.status); e.status = r.status; throw e;
      }
      return r.text();
    }).then(function (html) {
      if (typeof html !== 'string' || html.length < 200 || !/<(html|head|body|script)\b/i.test(html)) { var e = new Error('no page'); e.status = 'empty'; throw e; }
      return html;
    });
  }

  function look(origin, signal) {
    return Promise.all([getMeta(origin, signal), getPage(origin, signal)]).then(function (x) { return analyse(x[1], x[0]); });
  }
  function analyse(html, meta) {
    var theme = D.parseTheme(html);
    return { meta: meta, theme: theme, d: D.describe(theme, DB), apps: D.findApps(html), shopify: !!meta || D.isShopify(html),
      headless: D.isHeadless(html), password: D.isPasswordPage(html), shop: (meta && meta.myshopify_domain) || D.shopDomain(html) };
  }

  /* ---------- one store ---------- */
  function check(raw) {
    var st = S.normalizeStore(raw);
    if (st.error) { P.setStatus(status, st.error, 'error'); return; }
    if (controller) controller.abort();
    controller = new AbortController();
    out.hidden = true;
    try { history.replaceState(null, '', '?store=' + encodeURIComponent(st.host)); } catch (e) { /* file:// or sandbox */ }
    P.setStatus(status, 'Reading ' + st.host + '... (about 5 seconds)');
    look(st.origin, controller.signal).then(function (r) {
      if (!r.theme) {
        if (r.shopify && r.headless) return fail(st.host + ' runs on Shopify but doesn\'t use a theme: its shop pages are a custom-built ("headless") storefront, made with Hydrogen or another web framework. There is no theme to detect.', false);
        if (r.shopify) return fail(st.host + ' is a Shopify store, but its home page didn\'t show which theme it uses (it may be behind a password or a country check). Try a product link from the store, or paste the page source below.', true);
        return fail(st.host + ' doesn\'t look like a Shopify store. To see what any website is built with, use our free', false, true);
      }
      P.setStatus(status, '');
      render(st, r);
    }).catch(function (e) {
      if (e.name === 'AbortError') return;
      if (e.status === 429) return fail('The free page reader is busy (it allows about 20 checks a minute). Wait a minute and try again, or paste the page source below.', true);
      fail('Couldn\'t read ' + st.host + ' right now. Check the address, or paste the page source below (it works for any store).', true);
    });
  }

  function fail(msg, offerPaste, offerLookup) {
    P.setStatus(status, msg, 'error');
    if (offerLookup) status.insertAdjacentHTML('beforeend', ' <a href="../website-technology-lookup/">website technology lookup</a>.');
    if (offerPaste) pasteBox.open = true;
  }

  function render(st, r) {
    var d = r.d, e = d.entry, name = (r.meta && r.meta.name) || st.host, h = [];
    h.push('<h2 class="td-title">' + esc(name) + ' uses <span class="td-theme">' + esc(d.themeName) + '</span></h2>');
    var kind = {
      store: 'An official theme from the Shopify Theme Store.',
      'store-unknown': 'A theme from the Shopify Theme Store (Theme Store number ' + esc(d.themeStoreId) + ').',
      uploaded: 'Built on <b>' + esc(e && e.name) + '</b>, a Shopify Theme Store theme, but installed from a file or GitHub (often by a developer or agency) rather than straight from the Theme Store, so it doesn\'t get one-click theme updates.',
      custom: 'A <b>custom theme</b>: it isn\'t in the Shopify Theme Store. It was built for this store, or bought from a seller outside the Theme Store. "' + esc(d.schemaName || d.merchantName) + '" is the name its developer gave it.',
    }[d.kind];
    h.push('<p>' + kind + '</p><dl class="td-facts">');
    if (e) {
      h.push('<dt>Made by</dt><dd>' + esc(e.designer || 'Unknown') + '</dd>');
      h.push('<dt>Price</dt><dd>' + esc(D.priceText(e.price) || 'See the Theme Store') + '</dd>');
      if (e.reviews) h.push('<dt>Reviews</dt><dd>' + esc(e.positive) + '% positive from ' + num(e.reviews) + ' reviews</dd>');
    }
    if (d.installed) {
      var g = d.gap, ver = esc(d.installed);
      if (e && e.latest) {
        if (g.state === 'current' || g.state === 'newer') ver += ' <span class="td-ok">up to date</span>';
        else if (g.state === 'major') ver += ' <span class="td-warn">' + g.behind + ' major version' + (g.behind === 1 ? '' : 's') + ' behind</span> (newest is ' + esc(e.latest) + (e.latestDate ? ', ' + esc(e.latestDate) : '') + ')';
        else if (g.state === 'minor') ver += ' <span class="td-warn">small update available</span> (newest is ' + esc(e.latest) + ')';
      }
      h.push('<dt>Version</dt><dd>' + ver + '</dd>');
    }
    if (d.merchantName && d.merchantName !== d.themeName) h.push('<dt>Store\'s name for it</dt><dd>' + esc(d.merchantName) + '</dd>');
    if (r.shop) h.push('<dt>Shopify address</dt><dd>' + esc(r.shop) + '</dd>');
    h.push('</dl>');
    if (e) h.push('<p class="row"><a class="btn" href="' + esc(D.storeUrl(e)) + '" target="_blank" rel="noopener">See ' + esc(e.name) + ' in the Theme Store</a></p>');

    h.push('<h3>Apps we can see on the home page</h3>');
    if (r.apps.length) h.push('<ul class="td-apps">' + r.apps.map(function (a) { return '<li title="' + esc(a.how) + '">' + esc(a.name) + '</li>'; }).join('') + '</ul><p class="meta">Review, upsell and size-chart apps often load only on product pages, so a store can run more apps than this.</p>');
    else h.push('<p class="meta">None that load on the home page. Many apps load only on product pages or in the checkout.</p>');

    var ex = e ? (e.examples || []).filter(function (u) { return u.replace(/^https?:\/\/(www\.)?/, '') !== st.host.replace(/^www\./, ''); }).slice(0, 5) : [];
    if (ex.length) h.push('<h3>Other stores using ' + esc(e.name) + '</h3><p class="meta">Examples listed in the Theme Store. ' + ex.map(function (u) { var host = u.replace(/^https?:\/\//, ''); return '<button type="button" class="linklike" data-store="' + esc(host) + '">' + esc(host.replace(/^www\./, '')) + '</button>'; }).join(' · ') + '</p>');

    h.push('<p class="watch"><b>Want to know if ' + esc(st.host) + ' switches theme or adds an app?</b> <a href="../shopify-app-install-alerts/">Get an email when it changes</a>.</p>');
    h.push('<p class="row"><button type="button" class="secondary" id="td-copy">Copy link to this result</button></p>');
    out.innerHTML = h.join('');
    out.hidden = false;
    $('#td-copy').addEventListener('click', function () { P.copyText(location.href).then(function () { P.setStatus(status, 'Link copied.', 'ok'); }); });
  }

  /* ---------- pasted page source ---------- */
  $('#td-paste-go').addEventListener('click', function () {
    var html = pasteSrc.value;
    var r = analyse(html, null);
    if (!r.theme) { P.setStatus(status, r.shopify ? 'That source is from a Shopify store, but it has no theme details (a headless storefront, or not the full page source).' : 'That doesn\'t look like the source of a Shopify store page. Open the store, press Ctrl+U (Cmd+Option+U on a Mac), select all and copy.', 'error'); return; }
    var host = (/<link[^>]+rel="canonical"[^>]+href="https?:\/\/([^/"]+)/i.exec(html) || [])[1] || r.shop || 'This store';
    P.setStatus(status, '');
    render({ host: host }, r);
    out.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });

  /* ---------- several stores ---------- */
  $('#td-many-go').addEventListener('click', function () {
    var seen = {}, stores = [];
    listIn.value.split(/[\s,;]+/).forEach(function (s) { var st = s && S.normalizeStore(s); if (st && !st.error && !seen[st.host]) { seen[st.host] = 1; stores.push(st); } });
    if (!stores.length) { P.setStatus(mStatus, 'Paste store addresses, one per line.', 'error'); return; }
    if (stores.length > MAX_MANY) { stores = stores.slice(0, MAX_MANY); }
    if (controller) controller.abort();
    controller = new AbortController();
    var signal = controller.signal;
    manyRows = []; csvBtn.disabled = true; mTable.innerHTML = '';
    var i = 0;
    (function next() {
      if (i >= stores.length) {
        P.setStatus(mStatus, 'Done: ' + manyRows.length + ' store' + (manyRows.length === 1 ? '' : 's') + ' checked.' + (listIn.value.split(/[\s,;]+/).filter(Boolean).length > MAX_MANY ? ' This page checks ' + MAX_MANY + ' at a time; paste the rest next.' : ''), 'ok');
        csvBtn.disabled = !manyRows.length; return;
      }
      var st = stores[i++];
      P.setStatus(mStatus, 'Checking ' + st.host + ' (' + i + ' of ' + stores.length + ')...');
      look(st.origin, signal).then(function (r) {
        var row = D.row(st.host, r.d, r.apps);
        if (!r.theme) row.Theme = r.shopify ? (r.headless ? 'No theme (headless storefront)' : 'Shopify, theme not shown') : 'Not a Shopify store';
        return row;
      }, function (e) { if (e.name === 'AbortError') throw e; var row = D.row(st.host, null, []); row.Theme = 'Could not read the store'; return row; })
        .then(function (row) { manyRows.push(row); drawTable(); return i < stores.length ? sleep(GAP_MS) : null; })
        .then(next, function () { /* aborted */ });
    })();
  });
  function drawTable() {
    var cols = ['Store', 'Theme', 'Theme type', 'Installed version', 'Latest version', 'Theme price', 'Apps seen on the home page'];
    mTable.innerHTML = '<thead><tr>' + cols.map(function (c) { return '<th>' + esc(c) + '</th>'; }).join('') + '</tr></thead><tbody>'
      + manyRows.map(function (r) { return '<tr>' + cols.map(function (c) { return '<td>' + esc(r[c]) + '</td>'; }).join('') + '</tr>'; }).join('') + '</tbody>';
  }
  csvBtn.addEventListener('click', function () { P.downloadText('﻿' + D.toCsv(manyRows), 'shopify-themes.csv', 'text/csv;charset=utf-8'); });

  /* ---------- wiring ---------- */
  form.addEventListener('submit', function (ev) { ev.preventDefault(); check(input.value); });
  document.addEventListener('click', function (ev) {
    var b = ev.target.closest && ev.target.closest('[data-store]');
    if (!b) return;
    input.value = b.getAttribute('data-store');
    check(input.value);
    form.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
  var q = new URLSearchParams(location.search).get('store');
  if (q) { input.value = q; check(q); }
})();
