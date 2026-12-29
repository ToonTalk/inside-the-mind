// Puts the parts together: which view is open, the questions, who answers, and what to say when nobody does
const HOMES = { Claude: '', Gemini: '' };                         // where an AI answers with no key: filled in when those pages are shared
const Main = (() => {
  const VIEWS = ['ask', 'mind', 'film']; let view = 'ask', talk;
  function show() {
    const h = location.hash.slice(1); view = VIEWS.includes(h) ? h : 'ask'; for (const v of VIEWS) $('#view-' + v).hidden = v !== view;
    for (const a of document.querySelectorAll('.top nav a')) { if (a.dataset.view === view) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); }
    if (view === 'ask' && Data.scenes.length) Films.center(true);
  }
  function go(v) { if (location.hash !== '#' + v) { try { history.pushState(null, '', '#' + v); } catch { location.hash = v; } if (location.hash !== '#' + v) location.hash = v; } show(); scrollTo({ top: 0 }); }
  const screen = () => `[On the student's screen: ${Films.now()}. ${Lab.came() ? `In "The tiny mind", ${Lab.now()}.` : ''}${Story.now() ? ' ' + Story.now()[0].toUpperCase() + Story.now().slice(1) + '.' : ''}]`;
  function ask(q) { go('ask'); talk.say(q); }

  // Outside claude.ai the reader may choose who answers
  function chooser() {
    const say = el('p', { class: 'small', role: 'status' }), who = el('select', { id: 'k-who' }, ...['Gemini', 'Claude', 'ChatGPT'].map(n => el('option', { value: n }, n))), key = el('input', { id: 'k-key', type: 'password', autocomplete: 'off', spellcheck: false }), stay = el('input', { id: 'k-stay', type: 'checkbox', checked: Models.kept() }), W = { Gemini: 'https://aistudio.google.com/apikey', Claude: 'https://platform.claude.com/settings/keys', ChatGPT: 'https://platform.openai.com/api-keys' }, where = el('a', { target: '_blank', rel: 'noopener' }); who.value = Models.company() || 'Gemini';
    const fit = () => { where.href = W[who.value]; where.textContent = `Where to get a key for ${who.value}`; }; who.onchange = fit; fit();
    return el('details', { class: 'keys', id: 'keys' }, el('summary', {}, 'Choose who answers'), el('p', {}, 'With a key of your own, Gemini, Claude or ChatGPT can answer here. A key belongs to an account for adults; its questions may cost money. It stays in this browser and is sent only to the company it belongs to.'),
      el('form', { class: 'row', onsubmit: e => { e.preventDefault(); if (!key.value.trim()) { say.textContent = 'Paste a key first.'; return; } Models.setKey(who.value, key.value, stay.checked); key.value = ''; say.textContent = `${who.value} answers now. Ask something to try the key.`; } }, el('label', {}, 'AI ', who), el('label', { class: 'wide' }, 'Key ', key), el('button', { class: 'btn main', type: 'submit' }, 'Use this key'), el('button', { class: 'plain', type: 'button', onclick: () => { Models.setKey('', '', false); say.textContent = 'The key is forgotten.'; } }, 'Forget the key'), el('label', { class: 'check' }, stay, ' Keep it on this computer after I close the page')), el('p', {}, where), say);
  }
  function outside() {                                             // nobody can answer: say why, and what helps
    if (typeof Models === 'undefined') return [el('p', {}, el('strong', {}, 'Claude cannot answer in this copy of the page.'), ' If you opened it with a public link and are signed in to Claude, press Duplicate at the top right: that makes a copy of your own, where Claude answers with no key. The scenes, the tiny mind and the notebook work without it.')];
    if (Models.canvas) { const say = el('span', { class: 'small', role: 'status' }), code = JSON.parse($('#short')?.textContent || '""'); return [el('p', {}, el('strong', {}, 'Google did not let Gemini answer in this copy of the page.'), ' You can make a copy of your own, where it does:'), el('ol', {}, el('li', {}, 'Copy the code. ', el('button', { class: 'btn main', type: 'button', onclick: () => { say.textContent = Models.copy(code) ? 'Copied.' : 'This browser did not allow copying.'; } }, 'Copy the code'), ' ', say), el('li', {}, 'Open a new chat in Gemini, choose Canvas under Tools, write "Show this page exactly as it is", paste the code below that, and send it.')), el('p', {}, 'The scenes, the tiny mind and the notebook work without Gemini.')]; }
    const L = Object.entries(HOMES).filter(([, u]) => u); return [el('p', {}, el('strong', {}, 'No AI is connected here yet.'), ' The scenes, the tiny mind and the notebook work without one. ', ...(L.length ? ['With no key: ', ...L.flatMap(([n, u], i) => [i ? ' or ' : '', el('a', { href: u, target: '_blank', rel: 'noopener' }, `open this page in ${n}`)]), ', signed in there. ', 'Or use a key of your own here:'] : ['To ask questions, use a key of your own:']))];
  }
  function answers() {
    const h = Guide.helper(), web = typeof Models !== 'undefined' && !Models.canvas;
    $('#asknote').replaceChildren(...(h ? [] : outside()), ...(web ? [keysBox ||= chooser()] : [])); $('#asknote').hidden = !!h && !web; $('#asknote').classList.toggle('calm', !!h); if (web) { keysBox.open = !h; $('summary', keysBox).textContent = h ? `${h.name} answers, with your key. Change that` : 'Choose who answers'; }
    $('#storynote').replaceChildren(el('p', {}, web ? 'No AI is connected here yet. ' : 'No AI can answer here. ', el('a', { href: '#ask', onclick: e => { e.preventDefault(); go('ask'); } }, 'What you can do about it'))); $('#storynote').hidden = !!h;
    $('#about-ai').textContent = !h ? 'When an AI is connected, it gets your question, the words and a description of every scene, and the facts below.' : h.name === 'Claude' && typeof Models === 'undefined' ? 'Your question goes to Claude on your own Claude account and uses its limits; the first time, you are asked to allow it.' : !web ? 'Your question goes to Gemini on your own Google account.' : `Your question goes to ${h.name} with the key you gave.`;
    $('#ages').textContent = web || !h ? 'Accounts and keys for Claude and ChatGPT, and keys for Gemini, are for adults, or have rules about age. If you are younger, use this page together with a teacher or parent. The scenes and the tiny mind need no account.' : h.name === 'Claude' ? 'Claude accounts are for people of 18 and over. If you are younger, use this page together with a teacher or parent.' : 'Google has its own rules about age for Gemini. If you are under 18, use this page together with a teacher or parent.';
  }
  let keysBox;
  async function start() {
    addEventListener('hashchange', show); addEventListener('popstate', show); show(); for (const a of document.querySelectorAll('.top a, a[data-go]')) a.addEventListener('click', e => { e.preventDefault(); go(a.getAttribute('href').slice(1)); });
    const get = async (f, how) => { const r = await fetch('data/' + f); if (!r.ok) throw new Error(f + ' ' + r.status); return r[how](); }; let made;
    try { [Data.scenes, Data.notes, made] = await Promise.all([get('scenes.json', 'json'), get('notes.txt', 'text'), get('mind.json', 'json')]); } catch (e) { $('#asknote').hidden = false; $('#asknote').textContent = 'The scenes could not be loaded. Please reload the page.'; console.warn(e); return; }
    for (const s of Data.scenes) { s.t = Math.ceil(s.a); Data.byId[s.id] = s; } for (const m of Data.notes.matchAll(/^\[(F\d+)\] (.+?) \((https:[^)]+)\)$/gm)) Data.facts[m[1]] = { text: m[2], link: m[3] };
    Lab.start(made); Films.start(); Story.start();
    $('#factlist').replaceChildren(...Object.values(Data.facts).map(f => el('li', {}, f.text, ' ', el('a', { href: f.link, target: '_blank', rel: 'noopener' }, 'Where this is from'))));
    talk = Talk({ thread: $('#askthread'), box: $('#askbox'), form: $('#askform'), store: 'asktalk', tools: Guide.TOOLS,
      turnsFor: log => { const where = screen(); return [{ role: 'user', content: Guide.ASK() }, ...log.map((m, i) => ({ role: m.who === 'me' ? 'user' : 'assistant', content: i === log.length - 1 ? `${where}\n${m.text}` : m.text }))]; },
      onEmpty: e => { $('#askclear').hidden = e; },
      offline: (t, q) => { const { scenes, facts } = Films.find(q); Words.show(t, scenes.map(s => `[[${s.id}]]`).join('\n')); t.prepend(el('p', {}, scenes.length + facts.length ? 'No AI can answer here, but these facts and scenes have words from your question:' : 'No AI can answer here, and no fact or scene has words from your question.'), ...(facts.length ? [el('ul', {}, ...facts.map(f => el('li', {}, f.text, ' ', el('a', { href: f.link, target: '_blank', rel: 'noopener' }, 'Where this is from'))))] : [])); } });
    $('#askclear').onclick = () => { talk.clear(); scrollTo({ top: 0 }); }; $('#askscene').onclick = () => { $('#askbox').placeholder = 'Ask about this scene'; $('#askbox').focus(); };
    $('#askform').addEventListener('submit', () => setTimeout(() => { $('#askbox').placeholder = 'Type a question'; }));
    $('#showtold').onclick = () => { const p = $('#told'), b = $('#showtold'); p.hidden = !p.hidden; b.firstChild.data = p.hidden ? 'Show what the AI is told' : 'Hide it'; if (!p.hidden) p.textContent = (Guide.last() || [{ content: Guide.ASK() }]).map((m, i) => i ? `\n\n----- ${m.role === 'user' ? 'You' : Guide.who()} -----\n${m.content}` : m.content).join(''); };
    Guide.onChange(answers); await Guide.begin(); if (!Guide.helper()) answers(); Guide.name();
  }
  return { start, go, ask };
})();
Main.start();
