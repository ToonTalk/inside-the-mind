// A very small mind: a real neural network of 2,256 numbers. It starts as noise and learns facts about eight states by practice.
// Nothing here says how to answer. Training only nudges every number a little, thousands of times, toward fewer mistakes.
const Mind = (() => {
  const STATES = [
    ['Texas', ['Dallas', 'Houston', 'San Antonio', 'El Paso'], 'Austin', 'the Lone Star State'],
    ['California', ['Oakland', 'Los Angeles', 'San Diego', 'Fresno'], 'Sacramento', 'the Golden State'],
    ['Georgia', ['Savannah', 'Macon', 'Athens', 'Marietta'], 'Atlanta', 'the Peach State'],
    ['Florida', ['Miami', 'Orlando', 'Tampa', 'Jacksonville'], 'Tallahassee', 'the Sunshine State'],
    ['New York', ['Buffalo', 'Rochester', 'Syracuse', 'Yonkers'], 'Albany', 'the Empire State'],
    ['Washington', ['Seattle', 'Spokane', 'Tacoma', 'Bellevue'], 'Olympia', 'the Evergreen State'],
    ['Illinois', ['Chicago', 'Peoria', 'Rockford', 'Joliet'], 'Springfield', 'the Prairie State'],
    ['Pennsylvania', ['Pittsburgh', 'Philadelphia', 'Erie', 'Scranton'], 'Harrisburg', 'the Keystone State'] ].map(([name, cities, capital, nickname]) => ({ name, cities, capital, nickname }));
  const N = 24, S = STATES.length, SUBJECTS = [...STATES.flatMap(s => s.cities), ...STATES.map(s => s.name)], CITIES = SUBJECTS.slice(0, S * 4);
  const QUESTIONS = ['state', 'capital', 'nickname'], WORDS = [...STATES.map(s => s.name), ...STATES.map(s => s.capital), ...STATES.map(s => s.nickname)];
  const stateOf = x => STATES.findIndex(s => s.name === x || s.cities.includes(x)), right = (x, q) => STATES[stateOf(x)][{ state: 'name' }[q] || q];
  // Every fact it could be asked. The first two cities of each state are kept secret for capitals and nicknames: it is told that Dallas
  // is in Texas and that the capital of Texas is Austin, but never what the capital of Dallas's state is.
  const FACTS = SUBJECTS.flatMap(x => QUESTIONS.map(q => ({ x, q, answer: right(x, q), told: q === 'state' || CITIES.indexOf(x) < 0 || STATES[stateOf(x)].cities.indexOf(x) > 1 })));
  const chance = seed => () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const X = SUBJECTS.length, Q = QUESTIONS.length, W = WORDS.length;
  // a: city or state -> 24 numbers; b: those and the question -> 24 more; c: those -> a score for each of the 24 words it can say
  const SIZE = { a: [X, N], a0: [1, N], b: [N + Q, N], b0: [1, N], c: [N, W], c0: [1, W] }, COUNT = Object.values(SIZE).reduce((s, [m, n]) => s + m * n, 0);
  function make(seed = 1) { const r = chance(seed), normal = () => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r()), net = { seed, step: 0 }; for (const [k, [m, n]] of Object.entries(SIZE)) net[k] = Float64Array.from({ length: m * n }, () => k.length > 1 ? 0 : normal() * 0.3); return net; }
  // change = { off1: [which of the first numbers are switched off], off2, add: numbers to add to the first 24 }
  function run(net, x, q, change = {}) {
    const xi = SUBJECTS.indexOf(x), qi = QUESTIONS.indexOf(q), one = new Float64Array(N), two = new Float64Array(N), out = new Float64Array(W);
    for (let j = 0; j < N; j++) { one[j] = Math.tanh(net.a[xi * N + j] + net.a0[j]) + (change.add ? change.add[j] : 0); if (change.off1?.includes(j)) one[j] = 0; }
    for (let j = 0; j < N; j++) { let s = net.b0[j] + net.b[(N + qi) * N + j]; for (let i = 0; i < N; i++) s += one[i] * net.b[i * N + j]; two[j] = change.off2?.includes(j) ? 0 : Math.tanh(s); }
    let top = -Infinity; for (let j = 0; j < W; j++) { let s = net.c0[j]; for (let i = 0; i < N; i++) s += two[i] * net.c[i * W + j]; out[j] = s; top = Math.max(top, s); }
    let sum = 0; for (let j = 0; j < W; j++) sum += out[j] = Math.exp(out[j] - top); for (let j = 0; j < W; j++) out[j] /= sum;
    const order = [...out.keys()].sort((i, j) => out[j] - out[i]); return { one, two, out, order, says: WORDS[order[0]], sure: out[order[0]] };
  }
  // One round of practice: try every told fact, and nudge each number against its share of the mistakes (Adam, with a pull toward zero)
  function practice(net, told = FACTS.filter(f => f.told), rate = 0.01, pull = 0.03) {
    const g = {}; for (const [k, [m, n]] of Object.entries(SIZE)) g[k] = new Float64Array(m * n); let loss = 0; net.m ||= {}; net.v ||= {};
    for (const f of told) {
      const xi = SUBJECTS.indexOf(f.x), qi = QUESTIONS.indexOf(f.q), wi = WORDS.indexOf(f.answer), r = run(net, f.x, f.q), e = r.out; loss -= Math.log(e[wi] + 1e-12); e[wi] -= 1; const d2 = new Float64Array(N), d1 = new Float64Array(N);
      for (let i = 0; i < N; i++) { let s = 0; for (let j = 0; j < W; j++) { g.c[i * W + j] += r.two[i] * e[j]; s += net.c[i * W + j] * e[j]; } d2[i] = s * (1 - r.two[i] ** 2); } for (let j = 0; j < W; j++) g.c0[j] += e[j];
      for (let i = 0; i < N; i++) { let s = 0; for (let j = 0; j < N; j++) { g.b[i * N + j] += r.one[i] * d2[j]; s += net.b[i * N + j] * d2[j]; } d1[i] = s * (1 - r.one[i] ** 2); } for (let j = 0; j < N; j++) { g.b0[j] += d2[j]; g.b[(N + qi) * N + j] += d2[j]; g.a[xi * N + j] += d1[j]; g.a0[j] += d1[j]; }
    }
    net.step++; const c1 = 1 - 0.9 ** net.step, c2 = 1 - 0.99 ** net.step;
    for (const k in g) { const P = net[k], M = net.m[k] ||= new Float64Array(P.length), V = net.v[k] ||= new Float64Array(P.length); for (let i = 0; i < P.length; i++) { const d = g[k][i] / told.length; M[i] = 0.9 * M[i] + 0.1 * d; V[i] = 0.99 * V[i] + 0.01 * d * d; P[i] -= rate * (M[i] / c1 / (Math.sqrt(V[i] / c2) + 1e-8) + (k.length > 1 ? 0 : pull * P[i])); } }
    return loss / told.length;
  }
  const score = (net, facts = FACTS) => facts.filter(f => run(net, f.x, f.q).says === f.answer).length;
  // An idea is a direction: the middle of the examples, seen from the middle of all the cities. How far something lies that way is a dot product.
  const mid = L => { const s = new Float64Array(N); for (const v of L) for (let j = 0; j < N; j++) s[j] += v[j] / L.length; return s; }, dot = (a, b) => a.reduce((s, v, j) => s + v * b[j], 0);
  const first = (net, x) => run(net, x, 'state').one;
  function idea(net, examples) {
    const all = mid(CITIES.map(c => first(net, c))), some = mid(examples.map(c => first(net, c))), dir = some.map((v, j) => v - all[j]), len = Math.sqrt(dot(dir, dir)) || 1;
    const far = Object.fromEntries(SUBJECTS.map(c => [c, dot(first(net, c).map((v, j) => v - all[j]), dir) / (len * len)])); return { dir, len, far };          // 0 = the middle of all, 1 = the middle of the examples
  }
  const swap = (net, out, into, much = 1) => { const a = out ? idea(net, out).dir : new Float64Array(N), b = into ? idea(net, into).dir : new Float64Array(N); return a.map((v, j) => much * (b[j] - v)); };
  const pack = net => ({ seed: net.seed, step: net.step, ...Object.fromEntries(Object.keys(SIZE).map(k => [k, [...net[k]].map(v => +v.toFixed(4))])) });
  const unpack = o => ({ ...o, ...Object.fromEntries(Object.keys(SIZE).map(k => { if (o[k]?.length !== SIZE[k][0] * SIZE[k][1]) throw new Error('not a mind of this shape'); return [k, Float64Array.from(o[k])]; })) });
  return { STATES, SUBJECTS, CITIES, QUESTIONS, WORDS, FACTS, N, COUNT, stateOf, right, make, run, practice, score, idea, swap, first, pack, unpack };
})();
if (typeof module !== 'undefined') module.exports = Mind;
