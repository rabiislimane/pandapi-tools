// Google Review Calculator core tests (pure functions, no network).
const { test } = require('node:test');
const assert = require('node:assert/strict');
const G = require('../google-review-calculator/calc.js');

test('exactNeeded matches the textbook formula', () => {
  assert.equal(G.exactNeeded(4.2, 50, 4.5, 5), 30); // 50*0.3/0.5
  assert.equal(G.exactNeeded(4.6, 50, 4.5, 5), 0);
  assert.equal(G.exactNeeded(4.2, 50, 4.9, 4.8), Infinity);
});

test('needed gives a range because Google rounds the shown rating', () => {
  const r = G.needed(4.2, 50, 4.5);
  assert.equal(r.likely, 30);  // same as the textbook formula
  assert.equal(r.safe, 35);    // real 4.15: 50*0.35/0.5
  assert.equal(r.fewest, 26);  // real ~4.2499: 50*0.2501/0.5 -> 25.01 -> 26
  assert.equal(G.needed(4.8, 10, 4.5).likely, 0);
  assert.equal(G.needed(3, 0, 4.5).likely, 1);
});

test('ladder goes from the next tenth to 4.9 and grows', () => {
  const l = G.ladder(4.2, 50);
  assert.equal(l[0].target, 4.3); assert.equal(l[l.length - 1].target, 4.9);
  for (let i = 1; i < l.length; i++) assert.ok(l[i].likely >= l[i - 1].likely && l[i].safe >= l[i].likely && l[i].fewest <= l[i].likely);
});

test('oneStar: drop and recovery', () => {
  const o = G.oneStar(4.5, 100);
  assert.ok(Math.abs(o.after - (450 + 1) / 101) < 1e-12);
  assert.equal(o.fiveToRecover, 7);
  assert.equal(G.oneStar(4.0, 10).fiveToRecover, 3);
});

test('compare ranks places and says what you need to pass each one', () => {
  const c = G.compare([
    { name: 'Me', rating: 4.3, reviews: 40, you: true },
    { name: 'Big', rating: 4.6, reviews: 900 },
    { name: 'New', rating: 5.0, reviews: 4 },
    { name: 'Bad', rating: 3.6, reviews: 200 },
  ]);
  assert.deepEqual(c.rows.map((r) => r.name), ['Big', 'New', 'Me', 'Bad']);
  const big = c.rows[0];
  assert.equal(big.reviewGap, 861);
  assert.ok(big.toMatchRating > 0 && isFinite(big.toMatchRating));
  assert.ok(isFinite(big.toPass) && big.toPass > 0);
  assert.equal(c.rows.find((r) => r.name === 'Bad').toPass, 0);
  assert.equal(c.you.name, 'Me');
});

test('parsePlace reads Maps links without the network', () => {
  const p = G.parsePlace('https://www.google.com/maps/place/CN+Tower/@43.64,-79.38,17z/data=!4m2!3m1!1s0x882b34d68bf33a9b:0x15edd8c4de1c7581');
  assert.equal(p.name, 'CN Tower');
  assert.equal(p.cid, BigInt('0x15edd8c4de1c7581').toString());
  assert.equal(p.mapsLink, 'https://maps.google.com/?cid=' + p.cid);
  const q = G.parsePlace('https://www.google.com/maps/place/?q=place_id:ChIJmzrzi9Y0K4gRgXUc3sTY7RU');
  assert.equal(q.placeId, 'ChIJmzrzi9Y0K4gRgXUc3sTY7RU');
  assert.equal(q.reviewLink, 'https://search.google.com/local/writereview?placeid=ChIJmzrzi9Y0K4gRgXUc3sTY7RU');
  assert.equal(G.parsePlace('ChIJmzrzi9Y0K4gRgXUc3sTY7RU').placeId, 'ChIJmzrzi9Y0K4gRgXUc3sTY7RU');
  assert.equal(G.parsePlace('https://maps.app.goo.gl/abc123').isShort, true);
  assert.equal(G.parsePlace('https://g.page/r/CabcDEF123/review?x=1').reviewLink, 'https://g.page/r/CabcDEF123/review');
  assert.equal(G.parsePlace('https://www.google.com/maps/place/Caf%C3%A9+Olé/@1,2').name, 'Café Olé');
});

test('replies: 3 ideas per star level, with names', () => {
  for (const s of [1, 2, 3, 4, 5]) assert.equal(G.replies(s, 'Ana', 'Joe Pizza', 'the crust').length, 3);
  assert.match(G.replies(5, 'Ana', 'Joe Pizza', 'the crust')[0], /Ana.*the crust/);
  assert.match(G.replies(1, '', '', '')[0], /^Hi, we're truly sorry/);
});
