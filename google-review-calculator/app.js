/* Google Review Calculator page. Everything runs in the browser; nothing is sent anywhere. */
(function () {
  'use strict';
  var P = window.Pandapi, G = window.GRC, $ = P.$;
  var MAX_CMP = 5;
  var form = $('#grc-form'), list = $('#cmp-list'), statusEl = $('#grc-status');

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function fmt(n) { return n === Infinity ? 'not reachable' : Number(n).toLocaleString('en-US'); }
  function stars(n) { return n === Infinity ? 'not reachable' : fmt(n) + ' five-star review' + (n === 1 ? '' : 's'); }

  // ---------- goal select ----------
  function fillGoals(current) {
    var sel = $('#me-goal'), keep = sel.value;
    sel.innerHTML = '';
    for (var t = 40; t <= 49; t++) { var o = document.createElement('option'); o.value = (t / 10).toFixed(1); o.textContent = (t / 10).toFixed(1) + ' stars'; sel.appendChild(o); }
    var def = keep || (isFinite(current) && current < 4.9 ? Math.max(4.0, Math.min(4.9, Math.round(current * 10 + 3) / 10)).toFixed(1) : '4.5');
    if (!keep && isFinite(current) && current >= 4.9) def = '4.9';
    sel.value = def;
  }
  fillGoals(NaN); $('#me-goal').value = '4.5';

  // ---------- competitor rows ----------
  function addRow(v) {
    if (list.children.length >= MAX_CMP) return;
    v = v || {};
    var row = document.createElement('div');
    row.className = 'cmp-row';
    var i = list.children.length + 1;
    row.innerHTML = '<input class="c-name" type="text" placeholder="Competitor ' + i + ' name or Maps link" aria-label="Competitor ' + i + ' name or Google Maps link" spellcheck="false">' +
      '<input class="c-rating" type="number" min="1" max="5" step="0.1" placeholder="4.6" inputmode="decimal" aria-label="Competitor ' + i + ' rating">' +
      '<input class="c-count" type="number" min="0" step="1" placeholder="230" inputmode="numeric" aria-label="Competitor ' + i + ' number of reviews">' +
      '<button type="button" class="secondary" aria-label="Remove competitor ' + i + '">×</button>';
    row.querySelector('.c-name').value = v.name || '';
    row.querySelector('.c-rating').value = v.rating != null ? v.rating : '';
    row.querySelector('.c-count').value = v.reviews != null ? v.reviews : '';
    row.querySelector('button').addEventListener('click', function () { row.remove(); $('#cmp-add').hidden = false; });
    row.querySelector('.c-name').addEventListener('change', function (e) { nameFromLink(e.target); });
    list.appendChild(row);
    $('#cmp-add').hidden = list.children.length >= MAX_CMP;
  }
  $('#cmp-add').addEventListener('click', function () { addRow(); list.lastElementChild.querySelector('input').focus(); });
  addRow(); addRow();

  function nameFromLink(input) {
    var v = input.value.trim();
    if (!/^https?:\/\//i.test(v)) return;
    var p = G.parsePlace(v);
    if (p.name) { input.value = p.name; setStatus(''); }
    else if (p.isShort) setStatus('Short maps.app.goo.gl links do not include the name. Type the name instead (the link is only used for the name).', 'error');
  }
  $('#me-link').addEventListener('change', function () {
    var p = G.parsePlace(this.value);
    if (p.name && !$('#me-name').value) $('#me-name').value = p.name;
    if (p.name && !$('#qr-name').value) $('#qr-name').value = p.name;
    if (p.reviewLink && !$('#qr-in').value) { $('#qr-in').value = p.reviewLink; drawQr(); }
    if (p.isShort) setStatus('This short link does not include the name, so type your business name. Everything else works the same.', '');
  });
  $('#me-rating').addEventListener('change', function () { if (!$('#me-goal').dataset.touched) { $('#me-goal').value = ''; fillGoals(G.num(this.value)); } });
  $('#me-goal').addEventListener('change', function () { this.dataset.touched = '1'; });
  function setStatus(t, k) { P.setStatus(statusEl, t, k); }

  // ---------- read + validate ----------
  function readInput() {
    var me = { name: $('#me-name').value.trim() || 'Your business', rating: G.num($('#me-rating').value), reviews: G.num($('#me-count').value), you: true };
    var goal = G.num($('#me-goal').value), avg = G.num($('#me-avg').value), pace = G.num($('#me-pace').value);
    var cmps = [], bad = [];
    Array.prototype.forEach.call(list.children, function (row, i) {
      var name = row.querySelector('.c-name').value.trim(), r = G.num(row.querySelector('.c-rating').value), c = G.num(row.querySelector('.c-count').value);
      if (!name && !isFinite(r) && !isFinite(c)) return;
      if (!(r >= 1 && r <= 5) || !(c >= 0)) { bad.push(name || 'Competitor ' + (i + 1)); return; }
      cmps.push({ name: name || 'Competitor ' + (i + 1), rating: Math.round(r * 10) / 10, reviews: Math.round(c) });
    });
    return { me: me, goal: goal, avg: avg, pace: pace, cmps: cmps, bad: bad };
  }

  // ---------- render ----------
  function run(d) {
    var me = d.me;
    if (!(me.rating >= 1 && me.rating <= 5)) { setStatus('Type your Google rating, a number from 1 to 5 like 4.2.', 'error'); $('#me-rating').focus(); return; }
    if (!(me.reviews >= 0)) { setStatus('Type your number of Google reviews, like 87.', 'error'); $('#me-count').focus(); return; }
    me.rating = Math.round(me.rating * 10) / 10; me.reviews = Math.round(me.reviews);
    setStatus(d.bad.length ? 'Skipped ' + d.bad.join(', ') + ': each competitor needs a rating from 1 to 5 and a review count.' : '', d.bad.length ? 'error' : '');
    var goal = d.goal, avg = d.avg;
    var need = G.needed(me.rating, me.reviews, goal, avg);
    var name = esc(me.name === 'Your business' ? 'you' : me.name);

    // headline
    var ans;
    if (me.rating >= goal) ans = '<b>You already show ' + me.rating.toFixed(1) + '.</b> Keep the reviews coming to protect it: see below what one bad review costs.';
    else if (need.likely === Infinity) ans = 'With new reviews averaging ' + avg + ' stars, ' + goal.toFixed(1) + ' is <b>not reachable</b>. Pick “All 5 stars” or a lower goal.';
    else ans = 'To show <b>' + goal.toFixed(1) + '★</b> on Google, ' + name + ' need' + (name === 'you' ? '' : 's') + ' about <b>' + fmt(need.likely) + '</b> more ' + (avg >= 5 ? '5-star reviews' : 'reviews averaging ' + avg + ' stars') + '.';
    $('#grc-answer').innerHTML = ans;
    $('#grc-answer-note').textContent = me.rating < goal && need.safe !== Infinity && need.fewest < need.safe
      ? 'Somewhere between ' + fmt(need.fewest) + ' and ' + fmt(need.safe) + ': Google rounds the rating it shows, so your real average is between about ' + (me.rating - 0.05).toFixed(2) + ' and ' + (me.rating + 0.05).toFixed(2) + '.'
      : '';

    // stats
    var one = G.oneStar(me.rating, me.reviews);
    var s = [];
    s.push(['Rating now', me.rating.toFixed(1) + '★', fmt(me.reviews) + ' reviews']);
    if (me.rating < goal && need.likely !== Infinity) {
      var months = d.pace > 0 ? Math.ceil(need.likely / d.pace) : null;
      s.push(['Time to ' + goal.toFixed(1), months ? (months <= 1 ? '1 month' : months + ' months') : '—', months ? 'at ' + fmt(d.pace) + ' new reviews a month' : 'type your reviews per month to see it']);
    }
    s.push(['One 1-star review', '−' + one.drop.toFixed(2) + '★', 'takes your average to ' + one.after.toFixed(2)]);
    s.push(['To make up one 1-star', one.fiveToRecover === Infinity ? '—' : fmt(one.fiveToRecover), 'new 5-star reviews']);
    $('#grc-stats').innerHTML = s.map(function (x) { return '<div class="stat"><span>' + esc(x[0]) + '</span><b>' + esc(x[1]) + '</b><span>' + esc(x[2]) + '</span></div>'; }).join('');

    // ladder
    var lad = G.ladder(me.rating, me.reviews, avg);
    $('#grc-ladder').innerHTML = lad.length
      ? '<thead><tr><th>To reach</th><th class="num">' + (avg >= 5 ? '5-star reviews needed' : 'Reviews needed (avg ' + avg + '★)') + '</th><th class="num">Range (Google rounds)</th>' + (d.pace > 0 ? '<th class="num">At your pace</th>' : '') + '</tr></thead><tbody>' +
        lad.map(function (r) {
          var m = d.pace > 0 && r.likely !== Infinity ? Math.ceil(r.likely / d.pace) : null;
          return '<tr' + (r.target === goal ? ' class="you"' : '') + '><td>' + r.target.toFixed(1) + '★</td><td class="num">' + fmt(r.likely) + '</td><td class="num">' + (r.likely === Infinity ? '—' : fmt(r.fewest) + ' to ' + fmt(r.safe)) + '</td>' + (d.pace > 0 ? '<td class="num">' + (m == null ? '—' : m + ' mo') + '</td>' : '') + '</tr>';
        }).join('') + '</tbody>'
      : '<tbody><tr><td>You show 4.9 or more already.</td></tr></tbody>';

    // competitors
    var tips = [];
    var cmp = d.cmps.length ? G.compare([me].concat(d.cmps), avg) : null;
    $('#grc-cmp').hidden = !cmp;
    if (cmp) {
      var maxN = Math.max.apply(null, cmp.rows.map(function (r) { return r.reviews; })) || 1;
      $('#grc-cmp-table').innerHTML = '<thead><tr><th class="num">#</th><th>Place</th><th class="num">Rating</th><th>Reviews</th><th>What it takes to pass them</th></tr></thead><tbody>' +
        cmp.rows.map(function (r) {
          var what = r.you ? '(you)' : r.rank > cmp.you.rank ? 'You are ahead' : r.toPass === Infinity ? 'Not reachable with these reviews' :
            fmt(r.toPass) + ' more 5-star reviews' + (r.rating > me.rating ? '; ' + fmt(r.toMatchRating) + ' to match their ' + r.rating.toFixed(1) + '★' : '');
          return '<tr' + (r.you ? ' class="you"' : '') + '><td class="num">' + r.rank + '</td><td>' + esc(r.name) + '</td><td class="num">' + r.rating.toFixed(1) + '★</td>' +
            '<td><span class="bar-cell"><i style="width:' + Math.max(2, Math.round(80 * r.reviews / maxN)) + 'px"></i>' + fmt(r.reviews) + '</span></td><td>' + esc(what) + '</td></tr>';
        }).join('') + '</tbody>';
      var you = cmp.you, leader = cmp.rows[0];
      if (leader.you) tips.push('You look like the <b>strongest choice</b> of these ' + cmp.rows.length + ' places. The risk now is a competitor catching up quietly: watch their new reviews, not just yours.');
      else tips.push('<b>' + esc(leader.name) + '</b> looks strongest to a customer. Passing them takes about <b>' + fmt(leader.toPass) + '</b> new 5-star reviews, if they stand still.');
      if (you.reviews < cmp.avgReviews) tips.push('You have <b>fewer reviews than the average here</b> (' + fmt(Math.round(cmp.avgReviews)) + '). Review count is where you can catch up fastest: ask every customer, every day, with a QR code at the counter (section 2).');
      if (you.rating < cmp.avgRating - 0.05) tips.push('Your rating is <b>below the average here</b> (' + cmp.avgRating.toFixed(2) + '★). Read your last 1 to 3-star reviews for a repeated complaint: fixing one cause beats chasing more reviews.');
    }
    if (me.reviews < 50) tips.push('With ' + fmt(me.reviews) + ' reviews, <b>each review moves your rating a lot</b> (one 1-star costs ' + one.drop.toFixed(2) + '★). The first goal is volume: 50+ reviews make your rating much more stable.');
    if (me.rating < 4.0) tips.push('Many customers filter out places under 4 stars. Reaching <b>4.0</b> takes ' + stars(G.needed(me.rating, me.reviews, 4.0, avg).likely) + '.');
    tips.push('<b>Answer every review</b>, especially the low ones, within a day (section 3 has reply ideas). Customers read replies, and a calm answer often wins back the next customer.');
    tips.push('<b>Ask everyone</b>, never only happy customers, and never offer a discount or gift for a review: Google can remove reviews collected that way.');
    $('#grc-tips').innerHTML = tips.map(function (t) { return '<li>' + t + '</li>'; }).join('');

    var places = 1 + d.cmps.length;
    $('#grc-watch').innerHTML = '<b>Want to know the day ' + (d.cmps.length ? 'you or a competitor gets' : 'you get') + ' a new review?</b> <a href="../google-review-alerts/">Get a morning email</a> with each new review and its stars, rating changes and who is collecting reviews fastest. Watching these ' + places + ' place' + (places === 1 ? '' : 's') + ' daily costs about $' + Math.max(0.06, places * 0.06).toFixed(2) + ' a month.';

    $('#grc-results').hidden = false;
    saveHash(d);
  }

  // ---------- share link (state lives in the address, never sent anywhere) ----------
  function saveHash(d) {
    var o = { n: d.me.name === 'Your business' ? '' : d.me.name, r: d.me.rating, c: d.me.reviews, g: d.goal, a: d.avg, p: isFinite(d.pace) ? d.pace : '', x: d.cmps.map(function (c) { return [c.name, c.rating, c.reviews]; }) };
    try { history.replaceState(null, '', '#r=' + encodeURIComponent(JSON.stringify(o))); } catch (e) { /* file:// */ }
  }
  function loadHash() {
    var m = location.hash.match(/^#r=(.+)$/); if (!m) return false;
    try {
      var o = JSON.parse(decodeURIComponent(m[1]));
      setForm({ name: o.n, rating: o.r, reviews: o.c, goal: o.g, avg: o.a, pace: o.p, cmps: (o.x || []).slice(0, MAX_CMP).map(function (x) { return { name: x[0], rating: x[1], reviews: x[2] }; }) });
      return true;
    } catch (e) { return false; }
  }
  function setForm(v) {
    $('#me-name').value = v.name || ''; $('#me-rating').value = v.rating; $('#me-count').value = v.reviews;
    fillGoals(G.num(v.rating)); if (v.goal) { $('#me-goal').value = Number(v.goal).toFixed(1); $('#me-goal').dataset.touched = '1'; }
    if (v.avg) $('#me-avg').value = String(v.avg);
    $('#me-pace').value = v.pace != null ? v.pace : '';
    list.innerHTML = ''; (v.cmps.length ? v.cmps : [{}, {}]).forEach(addRow);
    if (v.name && !$('#qr-name').value) $('#qr-name').value = v.name;
  }

  form.addEventListener('submit', function (e) { e.preventDefault(); run(readInput()); $('#grc-results').scrollIntoView({ behavior: 'smooth', block: 'start' }); });
  $('#grc-sample').addEventListener('click', function () {
    setForm({ name: "Joe's Pizza", rating: 4.3, reviews: 64, goal: 4.5, avg: 5, pace: 6, cmps: [
      { name: 'Mario Pizza', rating: 4.6, reviews: 412 }, { name: 'Slice House', rating: 4.4, reviews: 129 }, { name: 'New Crust Co.', rating: 4.9, reviews: 11 }] });
    run(readInput());
  });
  $('#grc-copy-link').addEventListener('click', function () {
    var b = this; P.copyText(location.href).then(function (ok) { b.textContent = ok ? 'Link copied' : 'Copy failed: copy the address bar'; setTimeout(function () { b.textContent = 'Copy a link to this result'; }, 2500); });
  });
  $('#grc-print').addEventListener('click', function () { window.print(); });

  // ---------- QR code ----------
  var qrLink = '';
  function qrMatrix(text) { var q = window.qrcode(0, 'M'); q.addData(text); q.make(); return q; }
  function paintQr(ctx, q, x, y, size) {
    var n = q.getModuleCount(), quiet = 4, cell = size / (n + quiet * 2);
    ctx.fillStyle = '#fff'; ctx.fillRect(x, y, size, size);
    ctx.fillStyle = '#000';
    for (var r = 0; r < n; r++) for (var c = 0; c < n; c++) if (q.isDark(r, c)) ctx.fillRect(Math.floor(x + (c + quiet) * cell), Math.floor(y + (r + quiet) * cell), Math.ceil(cell), Math.ceil(cell));
  }
  function reviewLinkFrom(v) {
    v = v.trim(); if (!v) return { link: '' };
    var p = G.parsePlace(v);
    if (p.reviewLink) return { link: p.reviewLink };
    if (p.isShort) return { link: v, note: 'Short Maps links open your place page, not the review form. If you can, use the link from “Ask for reviews” instead.' };
    if (/^https:\/\/(g\.page|search\.google\.com|www\.google\.[a-z.]+|maps\.google\.[a-z.]+|goo\.gl|maps\.app\.goo\.gl)\//i.test(v)) return { link: v, note: p.mapsLink ? 'This Maps link opens your place page; customers then tap Reviews. A link from “Ask for reviews” opens the review form directly.' : '' };
    if (/^https?:\/\//i.test(v)) return { link: v, note: 'This is not a Google link. The QR code will open it as it is.' };
    return { link: '', error: 'Paste a link that starts with https://, or a Place ID that starts with ChIJ.' };
  }
  function drawQr() {
    var r = reviewLinkFrom($('#qr-in').value), cv = $('#qr-canvas'), ctx = cv.getContext('2d');
    ctx.clearRect(0, 0, cv.width, cv.height);
    qrLink = r.link || '';
    ['#qr-png', '#qr-card', '#qr-copy'].forEach(function (id) { $(id).disabled = !qrLink; });
    P.setStatus($('#qr-status'), r.error || r.note || (qrLink ? 'Scan it with your phone camera to test it before you print.' : ''), r.error ? 'error' : qrLink ? 'ok' : '');
    if (!qrLink) return;
    paintQr(ctx, qrMatrix(qrLink), 0, 0, cv.width);
  }
  $('#qr-in').addEventListener('input', drawQr);
  $('#qr-png').addEventListener('click', function () {
    var cv = document.createElement('canvas'); cv.width = cv.height = 1024;
    paintQr(cv.getContext('2d'), qrMatrix(qrLink), 0, 0, 1024);
    cv.toBlob(function (b) { P.downloadBlob(b, 'google-review-qr-code.png'); });
  });
  $('#qr-card').addEventListener('click', function () {
    var W = 1240, H = 1754, cv = document.createElement('canvas'); cv.width = W; cv.height = H; // A5-ish at 150 dpi
    var c = cv.getContext('2d'), name = $('#qr-name').value.trim();
    c.fillStyle = '#fff'; c.fillRect(0, 0, W, H);
    c.fillStyle = '#4c1d95'; c.fillRect(0, 0, W, 24); c.fillRect(0, H - 24, W, 24);
    c.textAlign = 'center'; c.fillStyle = '#111';
    c.font = '700 78px system-ui, -apple-system, Segoe UI, Arial, sans-serif';
    wrapText(c, name ? 'Enjoyed ' + name + '?' : 'Enjoyed your visit?', W / 2, 200, W - 160, 92);
    c.font = '400 54px system-ui, -apple-system, Segoe UI, Arial, sans-serif'; c.fillStyle = '#333';
    c.fillText('Leave us a review on Google', W / 2, 400);
    c.fillStyle = '#f59e0b'; c.font = '400 96px system-ui, Arial, sans-serif'; c.fillText('★★★★★', W / 2, 530);
    paintQr(c, qrMatrix(qrLink), (W - 820) / 2, 600, 820);
    c.fillStyle = '#333'; c.font = '400 46px system-ui, -apple-system, Segoe UI, Arial, sans-serif';
    c.fillText('Point your phone camera here', W / 2, 1500);
    c.font = '400 38px system-ui, -apple-system, Segoe UI, Arial, sans-serif'; c.fillStyle = '#666';
    c.fillText('It takes 30 seconds. Thank you!', W / 2, 1570);
    cv.toBlob(function (b) { P.downloadBlob(b, 'google-review-card.png'); });
  });
  function wrapText(c, text, x, y, maxW, lh) {
    var words = text.split(' '), line = '', lines = [];
    words.forEach(function (w) { var t = line ? line + ' ' + w : w; if (c.measureText(t).width > maxW && line) { lines.push(line); line = w; } else line = t; });
    lines.push(line); lines.slice(0, 2).forEach(function (l, i) { c.fillText(l, x, y + i * lh); });
  }
  $('#qr-copy').addEventListener('click', function () { var b = this; P.copyText(qrLink).then(function (ok) { b.textContent = ok ? 'Copied' : 'Copy failed'; setTimeout(function () { b.textContent = 'Copy link'; }, 2000); }); });

  // ---------- replies ----------
  function drawReplies() {
    var biz = $('#me-name').value.trim() || $('#qr-name').value.trim();
    var out = G.replies(+$('#rp-stars').value, $('#rp-who').value.trim(), biz, $('#rp-topic').value.trim());
    $('#rp-out').innerHTML = out.map(function (t, i) { return '<div class="reply"><p>' + esc(t) + '</p><button type="button" class="secondary" data-i="' + i + '">Copy</button></div>'; }).join('');
    Array.prototype.forEach.call($('#rp-out').querySelectorAll('button'), function (b) {
      b.addEventListener('click', function () { P.copyText(out[+b.dataset.i]).then(function (ok) { b.textContent = ok ? 'Copied' : 'Copy failed'; setTimeout(function () { b.textContent = 'Copy'; }, 2000); }); });
    });
  }
  ['#rp-stars', '#rp-who', '#rp-topic', '#me-name'].forEach(function (id) { $(id).addEventListener('input', drawReplies); });
  drawReplies();

  if (loadHash()) run(readInput());
})();
