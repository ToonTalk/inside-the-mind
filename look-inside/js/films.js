// The film viewer: the scenes, the picture and the words of one of them, and the way into the film at that second
const Films = (() => {
  const TRY = [['How much of this film is true?', 'Does an AI really have a mind?', 'What is a feature, exactly?', 'How do they know the circuit is real?'], ["Why can't they just ask the AI?", 'Can this catch an AI that lies?', 'How do you do 36 + 59?', 'What did the chess players learn?'], ['Did you really make this film?', 'What were your first mistakes?', 'How do the dots line up into Texas?', 'How can music be code?']];
  let at = 'mind-07'; const part = s => PARTS.findLastIndex(p => s.t >= Math.floor(p[1])), link = s => `${FILM}?t=${s.t}#film`, picture = id => `img/${id}.jpg`;
  function choose(id, { scroll = true } = {}) { if (!Data.byId[id]) return; at = id; keep.set('scene', id); draw(); if (scroll) center(); }
  function center(calm) { const b = $(`#strip [data-id="${at}"]`), box = $('#strip'); if (b) box.scrollTo({ left: b.offsetLeft - box.clientWidth / 2 + b.offsetWidth / 2, behavior: calm || matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); }
  function strip() { $('#strip').replaceChildren(...Data.scenes.map(s => { const b = el('button', { type: 'button', title: s.seen, onclick: () => choose(s.id) }, el('img', { src: picture(s.id), alt: '', loading: 'lazy', width: 112, height: 63 }), clock(s.t)); b.dataset.id = s.id; if (Data.scenes.find(q => part(q) === part(s)) === s && part(s)) b.className = 'first'; return b; })); }
  function draw() {
    const s = Data.byId[at], img = $('#shot'), P = part(s); img.src = picture(at); img.alt = s.seen;
    $('#said').replaceChildren(...s.said.flatMap(([w, t], i) => [i ? ' ' : '', el('b', {}, w + ': '), t])); $('#watch').href = link(s); $('#watch').textContent = `Watch from ${clock(s.t)}`;
    for (const b of $('#strip').querySelectorAll('button')) { if (b.dataset.id === at) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); }
    $('#parts').replaceChildren(...PARTS.map(([n], i) => el('button', { type: 'button', 'aria-pressed': String(i === P), onclick: () => choose(Data.scenes.find(q => part(q) === i).id) }, n)));
    $('#tryask').replaceChildren(...TRY[P].map(q => el('button', { type: 'button', onclick: () => Main.ask(q) }, q)));
  }
  const step = d => { const i = Data.scenes.findIndex(s => s.id === at) + d; if (Data.scenes[i]) choose(Data.scenes[i].id); };
  Words.marks.moment = id => { const s = Data.byId[id]; return s ? [`${clock(s.t)} in the film`, link(s)] : null; };
  Words.marks.scene = id => { const s = Data.byId[id]; if (!s) return null; const words = s.said.map(x => x[1]).join(' '); return el('div', { class: 'card' }, el('img', { src: picture(id), alt: s.seen, width: 960, height: 540 }), el('div', {}, el('small', {}, `Inside the Mind, ${clock(s.t)}`), el('p', {}, words.length > 150 ? words.slice(0, 147).replace(/\s+\S*$/, '') + ' …' : words), el('a', { href: link(s), target: '_blank', rel: 'noopener' }, 'Watch it'), el('button', { type: 'button', onclick: () => { Main.go('ask'); choose(id); $('.stage').scrollIntoView({ behavior: 'smooth' }); } }, 'Open it above'))); };
  function start() { const k = keep.get('scene', at); at = Data.byId[k] ? k : at; $('#stripback').onclick = () => step(-1); $('#stripon').onclick = () => step(1); $('#strip').addEventListener('keydown', e => { if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); step(e.key === 'ArrowLeft' ? -1 : 1); $(`#strip [data-id="${at}"]`)?.focus({ preventScroll: true }); } }); strip(); draw(); center(true); }
  function find(text) {                                          // the search used when no AI can answer
    const stop = new Set('the a an is are was were do does did how why what who when where of in on to and it that this there with for about can could be not you i they she he film films scene really they their'.split(' ')), W = [...new Set((text.toLowerCase().match(/[\p{L}\d]+/gu) || []).filter(w => !stop.has(w)))].map(w => w.length > 4 ? w.replace(/(ing|ed|es|s)$/, '') : w); if (!W.length) return { scenes: [], facts: [] };
    const rank = (L, f) => L.map(x => { const q = f(x).toLowerCase(); return [W.filter(w => q.includes(w)).length, x]; }).filter(x => x[0]).sort((a, b) => b[0] - a[0]).map(x => x[1]);
    return { scenes: rank(Data.scenes, s => s.said.map(x => x[1]).join(' ') + ' ' + s.seen).slice(0, 2), facts: rank(Object.values(Data.facts), f => f.text).slice(0, 3) };
  }
  return { start, choose, center, find, picture, now: () => { const s = Data.byId[at]; return `the film's scene ${at} at ${clock(s.t)}, in the part "${PARTS[part(s)][0]}"`; } };
})();
