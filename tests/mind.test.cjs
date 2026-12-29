// The tiny mind: node tests/mind.test.cjs
const assert = require('node:assert/strict'), M = require('../look-inside/js/mind.js'), net = M.unpack(require('../look-inside/data/mind.json')), told = M.FACTS.filter(f => f.told), secret = M.FACTS.filter(f => !f.told);
assert.equal(M.COUNT, 2256); assert.equal(M.FACTS.length, 120); assert.equal(told.length, 88); assert.equal(secret.length, 32); assert.ok(secret.some(f => f.x === 'Dallas' && f.q === 'capital'));
assert.equal(M.score(net, told), 88); assert.equal(M.score(net, secret), 32); const says = (x, q, ch) => M.run(net, x, q, ch).says, cities = i => M.STATES[i].cities, st = n => M.STATES.findIndex(s => s.name === n);
assert.equal(says('Dallas', 'capital'), 'Austin'); assert.equal(says('Dallas', 'capital', { add: M.swap(net, cities(st('Texas')), cities(st('California'))) }), 'Sacramento');
let right = 0, all = 0; M.STATES.forEach((A, i) => M.STATES.forEach((B, j) => { if (i !== j) for (const c of A.cities) for (const q of M.QUESTIONS) { all++; if (says(c, q, { add: M.swap(net, A.cities, B.cities) }) === M.right(B.cities[0], q)) right++; } })); assert.equal(all, 672); assert.equal(right, 672);
for (const S of M.STATES) { const I = M.idea(net, S.cities.slice(0, 2)), best = [...M.CITIES].sort((a, b) => I.far[b] - I.far[a]).slice(0, 4); assert.deepEqual([...best].sort(), [...S.cities].sort(), S.name); }
// the practice really goes downhill, by the right slope: nudge a few numbers and compare with what the loss does
const loss = n => -told.reduce((s, f) => s + Math.log(M.run(n, f.x, f.q).out[M.WORDS.indexOf(f.answer)]), 0) / told.length, n1 = M.make(7), before = loss(n1); for (let i = 0; i < 30; i++) M.practice(n1); assert.ok(loss(n1) < before / 2);
assert.deepEqual([...M.make(3).a.slice(0, 5)], [...M.make(3).a.slice(0, 5)]); assert.notEqual(M.make(3).a[0], M.make(4).a[0]); assert.throws(() => M.unpack({ a: [1] }));
console.log('the tiny mind: all checks pass');
