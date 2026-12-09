// Google Review Calculator: pure functions (no DOM, no network). Used by app.js and test/reviews.test.js.
(function (root) {
  'use strict';
  var HALF = 0.05; // Google shows the rating with one decimal, so a shown 4.2 is a real average from about 4.15 to 4.25

  function num(v) { var n = parseFloat(String(v == null ? '' : v).replace(',', '.')); return isFinite(n) ? n : NaN; }
  function clamp(x, lo, hi) { return Math.min(hi, Math.max(lo, x)); }

  // How many new reviews averaging `avgNew` stars lift a real average `cur` over `n` reviews to at least `target`.
  function exactNeeded(cur, n, target, avgNew) {
    if (cur >= target - 1e-9) return 0;
    if (avgNew <= target) return Infinity;
    return Math.max(0, Math.ceil(n * (target - cur) / (avgNew - target) - 1e-9));
  }

  // Shown rating -> reviews needed to reach a real average of `target`.
  // Google shows the rating with one decimal, so the real average is anywhere in shown +/- 0.05:
  // likely: real = shown; safe: real at the bottom of that range; fewest: real at the top.
  function needed(shown, n, target, avgNew) {
    avgNew = avgNew == null ? 5 : avgNew;
    if (n === 0) { var one = target <= avgNew ? 1 : Infinity; return { likely: one, safe: one, fewest: one }; }
    var lo = clamp(shown - HALF, 1, 5), hi = clamp(shown + HALF - 0.0001, 1, 5);
    return { likely: exactNeeded(shown, n, target, avgNew), safe: exactNeeded(lo, n, target, avgNew), fewest: exactNeeded(hi, n, target, avgNew) };
  }

  // Targets from the next tenth up to 4.9, with the reviews needed for each.
  function ladder(shown, n, avgNew) {
    var out = [];
    for (var t = Math.round(shown * 10) + 1; t <= 49; t++) {
      var r = needed(shown, n, t / 10, avgNew);
      out.push({ target: t / 10, likely: r.likely, safe: r.safe, fewest: r.fewest });
    }
    return out;
  }

  // What one new 1-star review does to a place with a real average `r` over `n` reviews.
  function oneStar(r, n) {
    var after = (r * n + 1) / (n + 1);
    return { after: after, drop: r - after, fiveToRecover: r >= 5 ? Infinity : Math.ceil((r - 1) / (5 - r) - 1e-9) };
  }

  // Rating adjusted for how few reviews a place has: as if every place had PRIOR_N extra reviews at PRIOR_R stars.
  var PRIOR_N = 20, PRIOR_R = 4.2;
  function strength(rating, n) { return (rating * n + PRIOR_R * PRIOR_N) / (n + PRIOR_N); }

  // places: [{name, rating, reviews, you}] -> rows sorted by strength, with what "you" need to pass each place above you.
  function compare(places, avgNew) {
    avgNew = avgNew == null ? 5 : avgNew;
    var ok = places.filter(function (p) { return isFinite(p.rating) && isFinite(p.reviews) && p.rating >= 1 && p.rating <= 5 && p.reviews >= 0; });
    var you = ok.filter(function (p) { return p.you; })[0] || null;
    var rows = ok.map(function (p) { return Object.assign({}, p, { score: strength(p.rating, p.reviews) }); });
    rows.sort(function (a, b) { return b.score - a.score || b.reviews - a.reviews; });
    rows.forEach(function (r, i) { r.rank = i + 1; });
    var byRating = rows.slice().sort(function (a, b) { return b.rating - a.rating || b.reviews - a.reviews; });
    var byCount = rows.slice().sort(function (a, b) { return b.reviews - a.reviews; });
    rows.forEach(function (r) { r.ratingRank = byRating.indexOf(r) + 1; r.countRank = byCount.indexOf(r) + 1; });
    if (you) {
      rows.forEach(function (r) {
        if (r.you) return;
        r.reviewGap = Math.max(0, r.reviews - you.reviews + 1);
        r.toMatchRating = r.rating > you.rating ? needed(you.rating, you.reviews, r.rating, avgNew).likely : 0;
        // fewest 5-star reviews that put you above this place in the strength order, if they stood still
        var k = 0, cap = 100000;
        while (k < cap && strength((you.rating * you.reviews + avgNew * k) / (you.reviews + k), you.reviews + k) <= r.score + 1e-9) {
          k = k < 50 ? k + 1 : Math.ceil(k * 1.02);
        }
        r.toPass = k >= cap ? Infinity : k;
      });
    }
    var avg = rows.length ? rows.reduce(function (s, r) { return s + r.rating; }, 0) / rows.length : NaN;
    var avgCount = rows.length ? rows.reduce(function (s, r) { return s + r.reviews; }, 0) / rows.length : NaN;
    return { rows: rows, you: you && rows.filter(function (r) { return r.you; })[0], avgRating: avg, avgReviews: avgCount };
  }

  // Google Maps link or place id -> what we can read from it, without any network call.
  function parsePlace(input) {
    var s = String(input || '').trim();
    var out = { input: s, name: '', placeId: '', cid: '', isShort: false, reviewLink: '' };
    if (!s) return out;
    if (/^ChIJ[\w-]{10,}$/.test(s)) { out.placeId = s; return withLinks(out); }
    if (/^https?:\/\/(maps\.app\.goo\.gl|goo\.gl\/maps|g\.co\/kgs)\//i.test(s)) { out.isShort = true; return out; }
    if (/^https?:\/\/(g\.page\/r\/[\w-]+\/review|g\.page\/[\w-]+\/review)/i.test(s)) { out.reviewLink = s.split(/[?#]/)[0]; return out; }
    var m = s.match(/\/maps\/place\/([^/@?]+)/);
    if (m) { try { out.name = decodeURIComponent(m[1].replace(/\+/g, ' ')).trim(); } catch (e) { out.name = m[1].replace(/\+/g, ' '); } }
    m = s.match(/place_?id[=:]([\w-]{20,})/i); if (m) out.placeId = m[1];
    m = s.match(/!1s0x[0-9a-f]+:(0x[0-9a-f]+)/i);
    if (m && typeof BigInt === 'function') { try { out.cid = BigInt(m[1]).toString(); } catch (e) { /* not a number */ } }
    m = s.match(/[?&]cid=(\d+)/); if (m) out.cid = m[1];
    return withLinks(out);
  }
  function withLinks(p) {
    if (p.placeId) {
      p.reviewLink = 'https://search.google.com/local/writereview?placeid=' + encodeURIComponent(p.placeId);
      p.readLink = 'https://search.google.com/local/reviews?placeid=' + encodeURIComponent(p.placeId);
    } else if (p.cid) {
      p.mapsLink = 'https://maps.google.com/?cid=' + p.cid;
    }
    return p;
  }

  // Reply ideas for a review. stars 1-5, who = reviewer's first name (optional), biz = business name, topic = what they mentioned.
  function replies(stars, who, biz, topic) {
    var hi = who ? 'Hi ' + who + ', ' : 'Hi, ';
    var Hi = who ? 'Hi ' + who + '! ' : 'Hi! ';
    var us = biz || 'us';
    var team = biz ? 'the ' + biz + ' team' : 'the team';
    var t = topic ? String(topic).trim().replace(/[.!]+$/, '') : '';
    if (stars >= 5) return [
      Hi + 'Thank you so much for the 5 stars' + (t ? ' and for the kind words about ' + t : '') + '. It means a lot to ' + team + '. See you again soon!',
      hi + 'we\'re so glad you had a great time at ' + us + '!' + (t ? ' We\'ll pass your note about ' + t + ' on to the team.' : '') + ' Thanks for taking a minute to write this.',
      'Thank you' + (who ? ', ' + who : '') + '! Reviews like yours help other people find ' + us + '. We look forward to your next visit.',
    ];
    if (stars === 4) return [
      Hi + 'Thanks for the 4 stars' + (t ? ' and for mentioning ' + t : '') + '. We\'d love to earn that fifth star: if anything could have been better, tell us next time you visit.',
      hi + 'thank you for the review! We\'re glad you enjoyed your visit to ' + us + '.' + (t ? ' Good to hear about ' + t + '.' : '') + ' Hope to see you again soon.',
      'Thanks' + (who ? ', ' + who : '') + '! We appreciate the feedback. If there\'s one thing we could do better, we\'d really like to hear it.',
    ];
    if (stars === 3) return [
      hi + 'thank you for the honest review. We\'re sorry your visit wasn\'t a 5-star one' + (t ? ', and we hear you about ' + t : '') + '. Could you tell us more? We\'d like to fix it.',
      hi + 'thanks for letting us know. ' + (t ? 'We\'re looking into ' + t + ' right now. ' : '') + 'We hope you\'ll give ' + us + ' another try, and we\'d love to make it a better visit.',
      'Thank you for the feedback' + (who ? ', ' + who : '') + '. ' + (t ? 'Your point about ' + t + ' is fair, and ' : 'It ') + 'it helps us improve. Please reach out to us directly if there\'s anything more we can do.',
    ];
    return [
      hi + 'we\'re truly sorry about your experience' + (t ? ' with ' + t : '') + '. This isn\'t the standard we hold ourselves to. Please contact us directly so we can make it right.',
      hi + 'thank you for telling us, and we apologize. ' + (t ? 'We\'ve shared what happened with ' + t + ' with the team. ' : '') + 'We\'d like to hear more and fix this: please get in touch with us.',
      'We\'re sorry' + (who ? ', ' + who : '') + '. ' + (t ? 'What you describe about ' + t + ' should not have happened. ' : '') + 'We take this seriously and would appreciate the chance to talk with you directly and put it right.',
    ];
  }

  var api = { num: num, needed: needed, exactNeeded: exactNeeded, ladder: ladder, oneStar: oneStar, strength: strength, compare: compare, parsePlace: parsePlace, replies: replies, PRIOR_N: PRIOR_N, PRIOR_R: PRIOR_R };
  if (typeof module === 'object' && module.exports) module.exports = api; else root.GRC = api;
})(this);
