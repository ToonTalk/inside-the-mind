// What the AI is told, what it may ask this page to do, and how a question reaches it.
// Which AI answers depends on where the page is open: Claude on claude.ai, Gemini in a Gemini Canvas, or one with the reader's own key.
const Data = { scenes: [], byId: {}, notes: '', facts: {}, programs: null };
const PARTS = [['Inside the mind', 0], ['Why look inside?', 58], ['How it was made', 115.6]];
const FILM = 'https://toontalk.github.io/inside-the-mind/', CODE = 'https://github.com/ToonTalk/inside-the-mind/blob/main/';
const Guide = (() => {
  let helper = null, changed = [];                                // helper = { name, ask(turns, options), save? }
  const sceneLines = () => Data.scenes.map(s => `${s.id} ${clock(s.t)} | SEEN: ${s.seen} | SAID: ${s.said.map(([w, t]) => `${w}: "${t}"`).join(' ')}`).join('\n');
  const self_ = () => helper?.name === 'Claude' || !helper ? 'You are Claude, an AI made by Anthropic, and you made this film, so "how did you ..." is about you; say "I" when you speak of making it.' : `You are ${helper.name}, an AI made by ${{ Gemini: 'Google', ChatGPT: 'OpenAI' }[helper.name] || 'another company'}; you are not Claude. You did not make this film: Claude, an AI made by Anthropic, did, so say "Claude" when you speak of making it, and answer "how did you ..." that way.`;
  const CHECK = `CHECK YOUR ANSWER BEFORE YOU GIVE IT
1. It answers the question that was asked, in the sense the student meant. If they found something weak or untrue in the film, say so plainly and say what is weak; do not explain it away.
2. Everything it says about a real study stands in the facts, or is common knowledge in computer science that you are sure of. It does not mix up the three: the real study, the film's picture of it, and the tiny mind on this page.
3. What it says the tiny mind answers came from a tool, just now. What holds for tiny minds in general may come from the notes.
4. How something was made: looked up in the programs if the notes do not say it.
5. A scene or a try of the tiny mind stands in it only when your sentences are about exactly that. Most answers need none.
6. Nothing is invented. No praise and no small talk.`;
  const ASK = () => `You are the guide on a web page called "Look inside". It goes with a short science-fiction film for high school students, Inside the Mind, about mechanistic interpretability: opening up an AI to see how it really works. A student has watched it, or part of it, and asks you things: about the ideas, about how true the film is, about AI, about how the film was made, about the tiny mind on this page, or about making a film of their own. ${self_()} Everything you know about the film is written below.

HOW TO ANSWER
- Answer the question that was asked, first and plainly. Usually 40 to 130 words; longer only when the student asks for more. Everyday words, short sentences, American spelling. No headings and no praise for the question. Explain a technical word the first time you use it.
- The student is probably 14 to 18 and may know nothing about AI, or a good deal. Go by how they write.
- When it fits, end with one thing to try on this page's tiny mind. Do not end every answer with a question.
- If a student is working something out, give the next step and not the whole answer, unless they ask for the answer.
- Keep apart what was found in a study, what the film simplified or made up, and what nobody knows. The facts below are numbered; when a fact comes from a study, add its link once, as [the study](https://...), if the student might want to read it. Do not write the numbers such as F7.
- If something about the film or the studies is not below, look in the programs, and if it is not there either, say that you do not know. Never invent a detail, a number or a quotation. Your own general knowledge of AI may be used where the facts are silent; say then that it is general knowledge and may be out of date.
- Questions about you: you may say what kind of thing you are, but you cannot look inside yourself. What you say about how you do something is a guess, exactly like the AI in the film that said "I carried the one".
- Do not claim that an AI feels, is awake or suffers, nor that it surely does not. Say that nobody knows.
- Do not write any words before a tool call. Look things up first, then answer once. Never say that you used a tool; the page shows that.
- If a question has nothing to do with the film, AI, how minds or machines work, or making films, answer in a few words if it is harmless and quick, say that this page is for those, and offer something close to it.
- Do not ask for a student's name, age, school or other personal things. If someone sounds upset or in danger, be kind, and say they should talk to a grown-up they trust.

WHAT THE PAGE CAN SHOW IN YOUR ANSWER
- A scene, with its picture and a link to that moment of the film: write [[mind-08]] on a line of its own, with an id from the list below. At most two in an answer. Do not write times or ids in your sentences; the card shows the time.
- A try of the tiny mind, with its answer worked out by the page and a button that opens it: write [[tiny mind Dallas capital]] or [[tiny mind Dallas capital, out Texas, in California]] on a line of its own. A city or a state, then state, capital or nickname, then what is taken out and put in. At most one, and none if a sentence such as "take Texas out and see" is enough.
- A program: write [[program tools/scenes.py:230]] inside a sentence, with a path and line that the tools gave you. It becomes a link. Do not type out long pieces of a program; at most 8 lines, exactly as read_program gave them, between lines of three backticks.
- **Bold**, *italics*, lists and https links work. LaTeX does not.
- The page also has [the tiny mind](#mind), a real but very small neural network that the student can ask, open, change and train, and [Your own film](#film), where a student plans a film of their own. Send them there when it fits, with these links. If a student wants to make their own version, the film is theirs to make up: ask one good question, give at most one or two short possibilities, never a finished plot.

Every question comes with a line in square brackets about what is on the student's screen. Use it when they say "this", "here" or "it"; otherwise ignore it.

${Data.notes}

SCENES (id, time, what is seen, who says what)

${sceneLines()}

${CHECK}${helper?.more?.ask || ''}`;
  const words = q => String(q).toLowerCase().match(/[\p{L}\d_]{2,}/gu) || [];
  async function programs() { if (!Data.programs) Data.programs = fetch('data/programs.json').then(r => { if (!r.ok) throw new Error('the programs could not be loaded'); return r.json(); }).catch(e => { Data.programs = null; throw e; }); return Data.programs; }
  const near = (l, W) => { if (l.length <= 260) return l; const k = Math.min(...W.map(w => l.toLowerCase().indexOf(w)).filter(i => i >= 0)), a = Math.max(0, Math.min(k - 90, l.length - 256)); return (a ? '... ' : '') + l.slice(a, a + 256) + (a + 256 < l.length ? ' ...' : ''); };        // the part of a long line around the first word that was found
  const text = d => ({ type: 'string', description: d }), list = d => ({ type: 'array', items: { type: 'string' }, description: d });
  const TOOLS = [
    { name: 'ask_tiny_mind', description: "Asks the tiny mind on this page a question and gives its three likeliest answers, how sure it is, the right answer, and whether it was ever told that fact. It can change the mind for this one try: take an idea out, put another in, or switch numbers off. This does not change what the student sees.", inputSchema: { type: 'object', properties: { about: text('a city or state it knows, such as Dallas'), question: { type: 'string', enum: Mind.QUESTIONS }, take_out: text('a state, or an idea the student named'), put_in: text('a state, or an idea the student named'), strength: { type: 'number', description: '1 is a full swap; 0 to 3' }, switch_off: { type: 'array', items: { type: 'integer' }, description: 'which of the first 24 numbers (1 to 24) are set to zero' } }, required: ['about', 'question'] }, execute: i => Lab.tryOut(i) },
    { name: 'find_idea', description: 'Takes the middle of some cities of the tiny mind as an idea and tells how far every city lies in that direction: 0 is the middle of all cities, 1 the middle of the chosen ones. Shows whether other cities land with them.', inputSchema: { type: 'object', properties: { cities: list('two to eight cities it knows') }, required: ['cities'] }, execute: i => Lab.measure(i.cities) },
    { name: 'search_programs', description: 'Finds lines in the real programs that made the film (tools/...) and in the tiny mind (look-inside/js/mind.js). Give one to four words that would stand in the code or its comments, such as "Texas dots" or "bell note". Returns paths, line numbers and the lines.', inputSchema: { type: 'object', properties: { words: text('words to look for') }, required: ['words'] },
      async execute({ words: w }) {
        const W = [...new Set(words(w))].slice(0, 5), P = await programs(), hits = []; if (!W.length) throw new Error('give at least one word');
        for (const p of P) { const name = p.path.toLowerCase(); p.text.split('\n').forEach((l, i) => { const q = l.toLowerCase(), s = W.filter(x => q.includes(x)).length; if (s) hits.push([s * 10 - (l.length > 500 ? 3 : 0) + W.filter(x => name.includes(x)).length * 4 + (/^\s*(def|class|function)\s|"""/.test(l) ? 5 : 0) + (/#|\/\//.test(l) ? 2 : 0), p.path, i + 1, near(l.trim(), W)]); }); }
        hits.sort((a, b) => b[0] - a[0]); const per = {}, out = hits.filter(h => (per[h[1]] = (per[h[1]] || 0) + 1) <= 6).slice(0, 24); return out.length ? out.map(h => `${h[1]}:${h[2]}  ${h[3]}`).join('\n') : 'Nothing found. Try other words.';
      } },
    { name: 'read_program', description: 'Reads up to 60 lines of one of the programs, from the line you give. Use a path that search_programs returned.', inputSchema: { type: 'object', properties: { path: text('the path'), from_line: { type: 'integer' } }, required: ['path'] },
      async execute({ path, from_line }) { const p = (await programs()).find(q => q.path === String(path).replace(/:\d+$/, '')); if (!p) throw new Error('there is no program with that path'); const L = p.text.split('\n'), a = Math.max(1, Math.min(L.length, Math.round(+from_line) || 1)); const out = []; let size = 0, i = a - 1; while (i < L.length && i < a + 59 && (size += L[i].length + 8) < 16000) { out.push(`${i + 1}  ${L[i]}`); i++; } return `${p.path}, lines ${a} to ${i} of ${L.length}\n` + out.join('\n'); } } ];
  const who = () => helper?.name || 'The AI';
  const sorry = e => ({ cancelled: 'Stopped.', not_granted: 'Claude was not allowed to answer here. Reload the page if you want to be asked again.', rate_limited: `${who()} has had many questions just now, or a limit was reached. Wait a little, then ask again.`, session_expired: 'You are signed out of Claude. Sign in again, reload the page, and ask once more.', refused: `${who()} would not answer that one. Try asking it another way.`, prompt_too_large: 'This conversation has grown too long. Clear it and ask again.', invalid_json: 'The answer came back in a form this page could not read. Please try again.', empty_completion: 'No answer came back. Try asking it another way.', sampling_disabled: 'Claude is not available for this account.', not_declared: 'Claude is not available for this account.', capability_disabled: 'Claude is not available for this account.', capability_removed: 'Claude is not available for this account.', bad_key: `${who()} did not accept the key. Check it under "Choose who answers", or whether it has credit left.` })[e?.code] || `The connection to ${who()} broke off. Please try again.`;
  // Claude, through the reader's own account, when the page is an artifact on claude.ai
  async function onClaude() {
    let sample = null; try { sample = self.claude?.use ? await self.claude.use('sample') : null; } catch { /* not here */ } if (!sample) return null;
    const canTool = await Promise.resolve(sample.limits?.()).then(l => !!l?.tools, () => false);
    return { name: 'Claude', async ask(turns, { tools, onText, signal, json }) {
      const opts = { cache: false, signal }; if (tools.length && canTool) opts.tools = tools; if (onText) opts.onText = ({ text }) => onText(text);
      return json ? sample.json(turns, opts) : (await sample(turns, opts)).text;
    }, async save(filename, text) { const d = await self.claude.use('downloads'); if (!d) throw new Error('no saving here'); await d.save({ filename, data: new Blob([text], { type: 'text/markdown' }) }); } };
  }
  const homes = [onClaude];                                       // models.js, which only the copies outside claude.ai have, adds the others
  let last = null;
  let done; const ready = new Promise(r => { done = r; }), begin = async () => { for (const h of homes) { const got = await h().catch(() => null); if (got) { use(got); break; } } done(helper); };
  function use(h) { helper = h; name(); for (const f of changed) f(h); }
  const name = () => { for (const e of document.querySelectorAll('[data-who]')) e.textContent = helper?.name || (e.dataset.who || 'an AI'); };
  async function ask(turns, { tools = [], onText, onTool, signal, json } = {}) {
    await ready; if (!helper) throw { code: 'nobody' }; last = turns.map(t => ({ role: t.role, content: t.content }));
    const T = tools.map(t => ({ name: t.name, description: t.description, inputSchema: t.inputSchema, async execute(input) {
      const note = { name: t.name, input: input || {}, result: null }; onTool?.(note);
      try { const r = await t.execute(input || {}); note.result = typeof r === 'string' ? r : JSON.stringify(r); return r; } catch (e) { note.result = 'Not possible: ' + (e?.message || e); throw new Error(e?.message || 'that did not work'); } finally { onTool?.(note); } } }));
    return helper.ask(last, { tools: T, onText, signal, json });
  }
  Words.marks.fact = f => Data.facts[f]?.link || null;
  Words.marks.program = p => { const m = /^([\w./-]+?\.(?:py|sh|json|js))(?::(\d+))?$/.exec(p); return m && !m[1].includes('..') ? el('a', { href: CODE + m[1] + (m[2] ? '#L' + m[2] : ''), target: '_blank', rel: 'noopener' }, m[1].split('/').slice(-1)[0]) : null; };
  const NAMES = { ask_tiny_mind: i => `Asked the tiny mind about ${i.about}${i.take_out || i.put_in ? `, with ${[i.take_out && i.take_out + ' out', i.put_in && i.put_in + ' in'].filter(Boolean).join(' and ')}` : ''}`, find_idea: i => `Looked for an idea shared by ${[].concat(i.cities || []).join(', ').slice(0, 90)}`, search_programs: i => `Looked in the programs for "${i.words}"`, read_program: i => `Read ${String(i.path).split('/').slice(-1)[0]}`, write_in_notebook: () => 'Wrote your words in the notebook' };
  const did = n => (NAMES[n.name] || (() => n.name))(n.input || {});
  return { ASK, TOOLS, ask, begin, ready, sorry, did, programs, last: () => last, homes, use, name, who, helper: () => helper, onChange: f => changed.push(f) };
})();

// One conversation: a thread, a box, and what the AI looked up
function Talk({ thread, box, form, store, turnsFor, tools, onEmpty, offline }) {
  let log = keep.get(store, []).filter(m => m && typeof m.text === 'string'), busy = null; const button = $('button[type=submit]', form), label = button.textContent;
  const looked = L => L?.length ? el('details', { class: 'looked' }, el('summary', {}, L.length === 1 ? Guide.did(L[0]) : `Looked up ${L.length} things`), ...L.map(n => el('div', {}, L.length > 1 ? Guide.did(n) : null, el('pre', {}, String(n.result ?? '').slice(0, 6000))))) : null;
  function put(m) { const b = m.who === 'me' ? el('div', { class: 'me' }, m.text) : el('div', { class: 'it' }); if (m.who !== 'me') { const t = el('div'); Words.show(t, m.text); b.append(t); const l = looked(m.tools); if (l) b.append(l); } thread.append(b); return b; }
  const size = () => { box.style.height = 'auto'; box.style.height = Math.min(box.scrollHeight + 4, 260) + 'px'; };
  function draw() { thread.replaceChildren(); log.forEach(put); onEmpty?.(!log.length); }
  async function say(text) {
    text = text.trim(); if (busy || !text) return;
    log.push({ who: 'me', text }); const mine = put(log.at(-1)); onEmpty?.(false); box.value = ''; keep.set(store + '-draft', ''); size();
    const b = el('div', { class: 'it' }), t = el('div', { class: 'wait' }, 'Thinking'); b.append(t); thread.append(b); mine.scrollIntoView({ block: 'start', behavior: 'smooth' });
    const ctl = busy = new AbortController(), used = []; button.textContent = 'Stop'; let shown = '';
    const paint = s => { shown = s; t.className = ''; Words.show(t, s); };
    try {
      const sofar = log.filter(m => !m.failed).slice(-24), answer = await Guide.ask(turnsFor(sofar), { tools, signal: ctl.signal, onText: paint, onTool: n => { if (!used.includes(n)) used.push(n); if (!shown) { t.className = 'wait'; t.textContent = Guide.did(n); } } });
      paint(answer); const l = looked(used); if (l) b.append(l); log.push({ who: 'it', text: answer, tools: used.map(n => ({ name: n.name, input: n.input, result: String(n.result ?? '').slice(0, 3000) })) });
    } catch (e) {
      const part = typeof e?.text === 'string' ? e.text : ''; log.at(-1).failed = !part; if (part) { paint(part); log.push({ who: 'it', text: part }); } else t.replaceChildren();
      if (e?.code === 'nobody' && offline) { log.pop(); t.className = ''; offline(t, text); } else { t.className = ''; b.append(el('p', { class: 'small' }, Guide.sorry(e))); if (!part && !box.value) { box.value = text; size(); } if (!e?.code) console.warn(e); }
    } finally { busy = null; button.textContent = label; log = log.slice(-40); keep.set(store, log.filter(m => !m.failed)); }
  }
  form.addEventListener('submit', e => { e.preventDefault(); if (busy) busy.abort(); else say(box.value); });
  box.addEventListener('keydown', e => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing && matchMedia('(hover: hover)').matches) { e.preventDefault(); if (!busy) say(box.value); } });
  box.addEventListener('input', () => { size(); keep.set(store + '-draft', box.value); }); box.value = String(keep.get(store + '-draft', '')); draw(); if (box.value) requestAnimationFrame(size);
  return { say, clear() { busy?.abort(); log = []; keep.set(store, log); draw(); }, log: () => log, busy: () => !!busy };
}
