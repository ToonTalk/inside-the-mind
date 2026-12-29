// The tiny mind on the screen: ask it, open it, find an idea in its numbers, change it, train it again
const Lab = (() => {
  const { STATES, CITIES, SUBJECTS, N } = Mind, ASK = { state: ['What state is it in?', x => `What state is ${x} in?`], capital: ["What is that state's capital?", x => `What is the capital of the state that ${x} is in?`], nickname: ["What is that state's nickname?", x => `What is the nickname of the state that ${x} is in?`] };
  const isState = x => STATES.some(s => s.name === x), wording = (x, q) => isState(x) ? { state: `Which state is ${x}?`, capital: `What is the capital of ${x}?`, nickname: `What is the nickname of ${x}?` }[q] : ASK[q][1](x);
  let net, first, about = 'Dallas', q = 'capital', off = [], out = '', into = '', much = 1, picked = ['Dallas', 'Houston'], ideas = {}, along = 0, busy = false, done = [];
  const examples = name => STATES.find(s => s.name === name)?.cities || ideas[name] || null;
  const change = (o = out, i = into, m = much, f = off) => ({ off1: f.length ? f : null, add: o || i ? Mind.swap(net, o ? examples(o) : null, i ? examples(i) : null, m) : null });
  const pct = v => v > .995 ? 'over 99%' : v < .005 ? 'under 1%' : Math.round(v * 100) + '%', told = (x, k) => Mind.FACTS.find(f => f.x === x && f.q === k).told, near = (list, x) => list.find(s => s.toLowerCase() === String(x || '').trim().toLowerCase());
  const hold = () => { keep.set('lab', { about, q, off, out, into, much, picked, ideas, along, done }); };
  const tick = id => { if (!done.includes(id)) { done.push(id); hold(); tasks(); } };

  function draw() {
    const plain = Mind.run(net, about, q), now = Mind.run(net, about, q, change()), right = Mind.right(about, q), touched = off.length || out || into;
    $('#l-about').value = about; for (const b of $('#l-q').children) b.setAttribute('aria-pressed', String(b.dataset.q === q)); $('#l-asked').textContent = wording(about, q);
    $('#s-city').textContent = about; $('#s-says').textContent = now.says; $('#s-sure').textContent = `${pct(now.sure)} sure`; $('#s-answer').classList.toggle('wrong', now.says !== right);
    cells($('#one'), now.one, 1); cells($('#two'), now.two, 2);
    $('#l-top').replaceChildren(...now.order.slice(0, 3).map(i => el('li', {}, el('span', {}, Mind.WORDS[i]), el('i', {}, el('b', { style: `width:${Math.max(1, now.out[i] * 100)}%` })), el('small', {}, pct(now.out[i])))));
    const st = STATES[Mind.stateOf(about)].name; $('#l-told').replaceChildren(...(touched
      ? [el('b', {}, now.says === plain.says ? `You changed it, and it still says ${plain.says}.` : `Before you changed it: ${plain.says}. Now: ${now.says}.`), ' ', [off.length && `${off.length} ${off.length === 1 ? 'number is' : 'numbers are'} switched off.`, out && `${out} is taken out.`, into && `${into} is put in.`].filter(Boolean).join(' ')]
      : [el('b', {}, now.says === right ? 'Right.' : `Wrong. The answer is ${right}.`), ' ', told(about, q) ? 'It was told this fact in training.' : now.says === right ? `Nobody ever told it this fact. It was only told that ${about} is in ${st}, and that ${right} is the ${q} of ${st}.` : `It was never told this fact, only that ${about} is in ${st}, and that ${right} is the ${q} of ${st}. It has not put the two together.`]));
    $('#l-undo').hidden = !touched;
    if (off.length && !out && !into && now.says !== plain.says) tick('break'); if (now.says === 'Sacramento' && about === 'Dallas' && q === 'capital' && out === 'Texas' && into === 'California') tick('swap'); clearTimeout(rest); if (out && !into && now.says !== plain.says) rest = setTimeout(() => tick('empty'), 2500);          // not in passing, on the way to a swap
    look(); swaps(now, plain); hold();
  }
  let rest; const light = c => { const [r, g, b] = c.match(/\d+/g).map(x => (x /= 255) <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * g + .0722 * b; };
  const shade = v => { const a = Math.min(1, Math.abs(v)); return v >= 0 ? `rgb(${Math.round(22 + a * 214)} ${Math.round(28 + a * 126)} ${Math.round(38 + a * 6)})` : `rgb(${Math.round(20 + a * 70)} ${Math.round(30 + a * 140)} ${Math.round(42 + a * 208)})`; };
  function cells(box, v, layer) {
    if (!box.children.length) box.append(...[...v].map((_, j) => el(layer === 1 ? 'button' : 'span', layer === 1 ? { type: 'button', onclick: () => { off = off.includes(j) ? off.filter(i => i !== j) : [...off, j]; draw(); } } : {})));
    [...box.children].forEach((b, j) => { const no = layer === 1 && off.includes(j), a = Math.abs(v[j]); b.textContent = no ? 'off' : a < .05 ? '0' : (v[j] < 0 ? '−' : '') + a.toFixed(1).replace(/^0/, ''); b.style.background = no ? 'none' : shade(v[j]); b.style.color = !no && light(shade(v[j])) > .179 ? '#000' : '#fff'; b.classList.toggle('no', no); if (layer === 1) { b.setAttribute('aria-pressed', String(no)); b.setAttribute('aria-label', no ? `Number ${j + 1} is switched off` : `Number ${j + 1}: ${v[j].toFixed(2)}. Switch it off`); } });
  }

  // How far every city lies along a direction: the idea made of the picked cities, or just one of the first 24 numbers
  function look() {
    const single = along > 0, far = single ? Object.fromEntries(CITIES.map(c => [c, Mind.first(net, c)[along - 1]])) : picked.length > 1 ? Mind.idea(net, picked).far : null, lo = single ? -1 : -1, hi = single ? 1 : 1.6;
    $('#i-one').textContent = single ? `Just number ${along}` : 'Just one number'; $('#i-mine').setAttribute('aria-pressed', String(!single)); $('#i-one').setAttribute('aria-pressed', String(single)); $('#i-steps').hidden = !single; $('#i-axis').hidden = !far; $('#i-lo').textContent = single ? '−1' : 'far from them'; $('#i-hi').textContent = single ? '1' : 'like the ones you picked';
    for (const s of STATES) { const row = $(`#i-rows [data-s="${s.name}"]`); for (const b of row.querySelectorAll('button')) b.setAttribute('aria-pressed', String(picked.includes(b.textContent))); $('.line', row).replaceChildren(...(far ? s.cities.map(c => el('span', { class: picked.includes(c) ? 'dot mine' : 'dot', title: `${c}: ${far[c].toFixed(2)}`, style: `left:${Math.max(1, Math.min(99, (far[c] - lo) / (hi - lo) * 100))}%` })) : [])); }
    const say = $('#i-say'); $('#i-keep').hidden = single || picked.length < 2;
    if (single) { const hit = STATES.filter(s => { const a = s.cities.map(c => far[c]), b = CITIES.filter(c => !s.cities.includes(c)).map(c => far[c]); return Math.min(...a) > Math.max(...b) || Math.max(...a) < Math.min(...b); }); say.textContent = hit.length ? `By chance this one number tells ${hit.map(s => s.name).join(' and ')} from all other states. Most numbers do not.` : 'The states lie mixed up along this number. By itself it stands for no single state.'; return; }
    if (!far) { say.textContent = 'Pick at least two cities that you think have something in common.'; return; }
    const also = CITIES.filter(c => !picked.includes(c) && far[c] > .6), low = picked.filter(c => far[c] < .6);
    say.replaceChildren(...(also.length ? ['You picked ', String(picked.length), '. These land with them: ', el('b', {}, also.join(', ')), '. Do they fit your idea? If they do, the mind seems to have it. If not, it sorts cities in another way than you.'] : low.length ? [`Even your own cities are spread out (${low.join(', ')}). The mind does not seem to have an idea that holds them together.`] : ['No other city lands with the ones you picked.']));
    if (picked.length === 2 && also.length >= 2 && Mind.stateOf(picked[0]) && Mind.stateOf(picked[0]) === Mind.stateOf(picked[1])) tick('idea');
  }
  function rows() {
    $('#i-rows').replaceChildren(...STATES.map(s => { const r = el('div', { class: 'r' }, el('div', { class: 'cities' }, ...s.cities.map(c => el('button', { type: 'button', onclick: () => { along = 0; picked = picked.includes(c) ? picked.filter(x => x !== c) : [...picked, c]; look(); hold(); } }, c))), el('div', { class: 'line' })); r.dataset.s = s.name; return r; }));
  }

  function options(sel, now, none) { sel.replaceChildren(el('option', { value: '' }, none), el('optgroup', { label: 'States' }, ...STATES.map(s => el('option', { value: s.name }, s.name))), ...(Object.keys(ideas).length ? [el('optgroup', { label: 'Your ideas' }, ...Object.keys(ideas).map(i => el('option', { value: i }, i)))] : [])); sel.value = now; }
  function swaps(now, plain) { options($('#c-out'), out, 'nothing'); options($('#c-in'), into, 'nothing'); $('#c-much').value = much; $('#c-muchsay').textContent = much === 1 ? 'once, a full swap' : much === 0 ? 'not at all' : `${much.toFixed(1)} times`; $('#c-say').replaceChildren(el('span', {}, wording(about, q)), el('b', { class: now.says === plain.says ? '' : 'new' }, now.says), el('small', {}, now.says === plain.says ? `${pct(now.sure)} sure, the same answer as before` : `${pct(now.sure)} sure. Before: ${plain.says}`)); }

  async function train(rounds) {
    if (busy) return; busy = true; for (const b of document.querySelectorAll('#t-go,#t-back')) b.disabled = true; off = []; out = into = ''; much = 1; const T = Mind.FACTS.filter(f => f.told), S = Mind.FACTS.filter(f => !f.told);
    net = Mind.make(1 + Math.floor(Math.random() * 1e6)); const show = () => { score(Mind.score(net, T), Mind.score(net, S)); draw(); }; show(); await new Promise(r => setTimeout(r, 500));
    while (net.step < rounds) { const end = performance.now() + 24; do Mind.practice(net); while (net.step < rounds && net.step % 10 && performance.now() < end); show(); await new Promise(r => setTimeout(r, net.step < 60 ? 45 : 8)); }
    delete net.m; delete net.v; keep.set('net', Mind.pack(net)); busy = false; for (const b of document.querySelectorAll('#t-go,#t-back')) b.disabled = false; show(); if (rounds <= 50) tick('short');
  }
  function score(a, b) { $('#t-score').replaceChildren(...[['Facts it was told', a, 88], ['Facts it was never told', b, 32]].map(([n, v, of]) => el('p', {}, el('span', {}, n), el('i', {}, el('b', { style: `width:${v / of * 100}%` })), el('small', {}, `${v} of ${of}`))), el('p', { class: 'small' }, `${net.step} rounds of practice`)); }

  const TASKS = [['swap', 'Ask about Dallas and make it answer Sacramento, as in the film.'], ['idea', 'Pick only two cities of a state other than Texas. Which others does the mind put with them?'], ['break', 'Switch off numbers until it gets Dallas wrong. How few does it take?'], ['empty', 'Take a state out and put nothing in. What does it say now, and why?'], ['short', 'Stop the training after 50 rounds. What has it learned by then, and what not?']];
  function tasks() { $('#l-tasks').replaceChildren(...TASKS.map(([id, t]) => el('li', { class: done.includes(id) ? 'did' : '' }, t, done.includes(id) ? el('span', {}, ' Done.') : null))); }

  // What the AI may do with it: the same as the student, without touching the screen
  function named(x, what) { if (!x) return ''; const n = near([...STATES.map(s => s.name), ...Object.keys(ideas)], x); if (!n) throw new Error(`${what} must be one of: ${[...STATES.map(s => s.name), ...Object.keys(ideas)].join(', ')}`); return n; }
  function tryOut({ about: x, question, take_out, put_in, strength, switch_off }) {
    const c = near(SUBJECTS, x); if (!c) throw new Error('it only knows these: ' + SUBJECTS.join(', ')); const k = near(Mind.QUESTIONS, question) || 'capital', o = named(take_out, 'take_out'), i = named(put_in, 'put_in'), m = Math.max(0, Math.min(3, strength === undefined || strength === null ? 1 : +strength || 0)), f = [].concat(switch_off || []).map(n => Math.round(+n) - 1).filter(n => n >= 0 && n < N);
    const r = Mind.run(net, c, k, change(o, i, m, f)); return { asked: wording(c, k), says: r.says, sure: pct(r.sure), next: r.order.slice(1, 3).map(j => `${Mind.WORDS[j]} (${pct(r.out[j])})`).join(', '), true_answer: Mind.right(c, k), was_told_this_fact: told(c, k), ...(o || i || f.length ? { without_the_change: Mind.run(net, c, k).says } : {}), rounds_of_practice: net.step };
  }
  function measure(L) {
    const C = [...new Set([].concat(L || []).map(c => near(CITIES, c)).filter(Boolean))]; if (C.length < 2) throw new Error('give at least two of its cities: ' + CITIES.join(', '));
    const { far } = Mind.idea(net, C), order = CITIES.filter(c => !C.includes(c)).sort((a, b) => far[b] - far[a]); return { chosen: C.map(c => `${c} ${far[c].toFixed(2)}`).join(', '), other_cities_that_land_with_them: order.filter(c => far[c] > .6).map(c => `${c} ${far[c].toFixed(2)}`).join(', ') || 'none', next: order.filter(c => far[c] <= .6).slice(0, 5).map(c => `${c} ${far[c].toFixed(2)}`).join(', '), rounds_of_practice: net.step };
  }
  // [[tiny mind Dallas capital, out Texas, in California]]
  Words.marks.tiny = mark => {
    const [head, ...rest] = mark.replace(/,\s*strength\s+[\d.]+/i, '').replace(/,\s*(?:take|taking|with|without)\s+(?:out\s+)?/gi, ', out ').replace(/,\s*(?:put|putting)\s+(?:in\s+)?/gi, ', in ').split(','), k = Mind.QUESTIONS.find(w => new RegExp(`\\b${w}\\b`, 'i').test(head)) || 'capital', x = near(SUBJECTS, head.replace(new RegExp(`\\b(${k}|of|'s)\\b`, 'gi'), '').trim()), get = w => { const m = rest.map(r => new RegExp(`^\\s*${w}\\s+(.+)$`, 'i').exec(r)).find(Boolean); return m ? near([...STATES.map(s => s.name), ...Object.keys(ideas)], m[1]) || null : ''; }, o = get('out'), i = get('in'); if (!x || o === null || i === null || !net || rest.some(r => !/^\s*(out|in)\s/i.test(r))) return null;          // a mark that is only half understood would show something else than the sentence says
    const r = Mind.run(net, x, k, change(o, i, 1, [])), was = Mind.run(net, x, k).says; return el('div', { class: 'mini' }, el('p', {}, wording(x, k), o || i ? ` With ${[o && o + ' taken out', i && i + ' put in'].filter(Boolean).join(' and ')}:` : ''), el('p', {}, el('b', {}, r.says), ` ${pct(r.sure)} sure`, o || i ? `. Before: ${was}` : ''), el('button', { type: 'button', onclick: () => { about = x; q = k; out = o; into = i; much = 1; off = []; draw(); Main.go('mind'); } }, 'Open it in the tiny mind'));
  };
  function start(made) {
    first = Mind.unpack(made); try { net = Mind.unpack(keep.get('net', null) || made); } catch { net = first; }
    const k = keep.get('lab', {}); about = near(SUBJECTS, k.about) || about; q = near(Mind.QUESTIONS, k.q) || q; ideas = k.ideas && typeof k.ideas === 'object' ? Object.fromEntries(Object.entries(k.ideas).map(([n, L]) => [n, [].concat(L).filter(c => CITIES.includes(c))]).filter(([, L]) => L.length > 1)) : {}; off = [].concat(k.off || []).filter(j => j >= 0 && j < N); out = examples(k.out) ? k.out : ''; into = examples(k.into) ? k.into : ''; much = Number.isFinite(k.much) ? k.much : 1; picked = Array.isArray(k.picked) ? k.picked.filter(c => CITIES.includes(c)) : picked; along = k.along > 0 && k.along <= N ? k.along : 0; done = Array.isArray(k.done) ? k.done : [];
    $('#l-about').append(...STATES.map(s => el('optgroup', { label: s.name }, ...s.cities.map(c => el('option', { value: c }, c)))), el('optgroup', { label: 'The states themselves' }, ...STATES.map(s => el('option', { value: s.name }, s.name)))); $('#l-about').onchange = e => { about = e.target.value; draw(); };
    $('#l-q').append(...Object.entries(ASK).map(([id, [t]]) => { const b = el('button', { type: 'button', onclick: () => { q = id; draw(); } }, t); b.dataset.q = id; return b; })); rows();
    $('#l-undo').onclick = () => { off = []; out = into = ''; much = 1; draw(); }; $('#i-mine').onclick = () => { along = 0; look(); hold(); }; $('#i-one').onclick = () => { along = along || 1; look(); hold(); }; const step = d => { along = (along - 1 + d + N) % N + 1; look(); hold(); }; $('#i-less').onclick = () => step(-1); $('#i-more').onclick = () => step(1); $('#i-none').onclick = () => { picked = []; along = 0; look(); hold(); };
    $('#i-keep').onsubmit = e => { e.preventDefault(); const n = $('#i-name').value.trim().slice(0, 40); if (!n || picked.length < 2 || near(STATES.map(s => s.name), n)) { $('#i-kept').textContent = n ? 'Give it a name of its own.' : 'Give your idea a name first.'; return; } ideas[n] = [...picked]; $('#i-name').value = ''; $('#i-kept').textContent = `Kept. You can take "${n}" out or put it in.`; draw(); };
    $('#c-out').onchange = e => { out = e.target.value; draw(); }; $('#c-in').onchange = e => { into = e.target.value; draw(); }; $('#c-much').oninput = e => { much = +e.target.value; draw(); };
    $('#t-go').onclick = () => train(+$('#t-rounds').value); $('#t-back').onclick = () => { net = first; keep.set('net', null); off = []; out = into = ''; score(Mind.score(net, Mind.FACTS.filter(f => f.told)), Mind.score(net, Mind.FACTS.filter(f => !f.told))); draw(); };
    for (const id of ['#asklab', '#asklab2']) $(id).onclick = () => { Main.go('ask'); $('#askbox').placeholder = 'Ask about what the tiny mind did'; $('#askbox').focus(); };
    score(Mind.score(net, Mind.FACTS.filter(f => f.told)), Mind.score(net, Mind.FACTS.filter(f => !f.told))); tasks(); draw(); seen = JSON.stringify(state());
  }
  const state = () => [about, q, off, out, into, much, picked, along, net?.seed, net?.step]; let seen = '';
  function now() { const r = Mind.run(net, about, q, change()), plain = Mind.run(net, about, q); return `the tiny mind${net === first ? '' : ` (the student trained a new one, ${net.step} rounds)`} was asked "${wording(about, q)}" and says ${r.says}, ${pct(r.sure)} sure${out ? `; ${out} is taken out` : ''}${into ? `; ${into} is put in` : ''}${out || into ? ` at strength ${much}` : ''}${off.length ? `; numbers ${off.map(j => j + 1).join(', ')} of the first 24 are switched off` : ''}${r.says !== plain.says ? `; unchanged it says ${plain.says}` : ''}${along ? `; they look along number ${along} alone` : picked.length ? `; for an idea they picked ${picked.join(', ')}` : ''}`; }
  return { start, tryOut, measure, now, train, came: () => net && JSON.stringify(state()) !== seen, busy: () => busy, net: () => net };
})();
