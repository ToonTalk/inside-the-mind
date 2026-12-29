// The film planner: a notebook the student fills in, a partner who asks, facts sorted into true, simplified and made up, and a brief for a film
const Story = (() => {
  const F = [
    ['world', "What stands for the AI's mind, and who goes in?", 'A place you know a lot about works best.', [['mind-01', 'A giant glowing brain in space. A pilot in a tiny ship.'], ['mind-23', 'It is a stack of slices, because a real network has layers.']]],
    ['numbers', 'What is there so much of that nobody understands it at first?', 'In a real AI it is billions of numbers. One alone means almost nothing.', [['mind-02', 'Numbers float everywhere. The pilot looks at one: 0.0417. So what?'], ['mind-21', 'In the Making Of it is pages and pages of code.']]],
    ['feature', 'What snaps into place when somebody looks the right way?', 'A feature: many small things that together stand for one idea.', [['mind-03', 'Scattered dots ...'], ['mind-04', '... that make Texas from exactly one spot.']]],
    ['circuit', 'What sets off what?', 'A circuit: one idea lights up the next, until there is an answer.', [['mind-06', 'Dallas lights up Texas. Texas and Capital light up Austin.'], ['mind-14', 'A rough guess and a last digit meet at 95.']]],
    ['test', 'How do they find out whether they are right?', 'Seeing a pattern is not enough. They change something inside, and say beforehand what should happen.', [['mind-08', 'They take Texas out ...'], ['mind-10', '... put California in, and the answer turns into Sacramento.']]],
    ['why', 'Why does somebody need to look inside? What goes wrong if they only ask?', 'This is what makes it a story.', [['mind-13', 'The AI says it carried the one. That is not what happened inside.'], ['mind-17', 'A made-up answer and a hidden goal, before they do harm.']]],
    ['limits', 'What does your picture get wrong about real AIs?', 'Every picture does. Good films know where.', [['mind-06', 'There is also a shortcut from Dallas to Austin. The film leaves it out.'], ['mind-25', 'Real features do not look like maps.']]],
    ['ending', 'What is different at the end?', 'What do they know, or do, that they did not before?', [['mind-11', 'Circuits shine all over the mind: there is much more to find.'], ['mind-19', 'More minds, as far as one can see. Should we not know how they work?']]] ];
  const IDS = ['title', ...F.map(f => f[0]), 'story'], box = id => $('#f-in-' + id), val = id => box(id).value.trim(), save = () => keep.set('story', Object.fromEntries(IDS.map(i => [i, box(i).value]))), empty = () => IDS.every(i => !val(i));
  const notebook = () => `NAME: ${val('title') || '(none yet)'}\n${F.map(([id, q]) => `[${id}] ${q}\n  ${val(id) || '(empty)'}`).join('\n')}\n[story] The story, scene by scene\n${val('story') || '(empty)'}`;
  const PARTNER = () => `You are ${Guide.who()}, a partner for a student who plans a short film of their own about looking inside an AI (mechanistic interpretability), in a world the student chooses. A film called Inside the Mind did it before: a tiny ship flies into a giant glowing brain, finds the feature "Texas", follows the circuit from Dallas to Austin, and tests it by putting California in.

THE STUDENT IS THE AUTHOR. YOU ASK, NOTICE AND ENCOURAGE THINKING.
- Ask one question at a time, about the thing that matters most now. Short: usually 20 to 70 words in all.
- Never write scenes, lines or endings for them, even if they ask for "the whole story"; say that it is theirs, and ask for the next small piece. If they are stuck, offer two or three very short possibilities to choose from or to argue with.
- Say what already works, in particular terms ("the librarian who swaps two cards is your test"), not with praise words.
- Everyday words, American spelling, no headings. Never ask for the student's real name, age, school or other personal things.

WHAT EVERY VERSION NEEDS (the places in the notebook)
${F.map(([id, q, h, X]) => `[${id}] ${q} ${h} In the film: ${X.map(x => x[1]).join(' / ')}`).join('\n')}

HOLD THE STORY TO THE TRUTH
- Nobody wrote what is inside; it came from training. If in their world somebody built or hid the ideas there on purpose, point that out and ask how else they got there. The same goes for a recipe book, a manual, a program or a library that holds the answers: somebody wrote it. Say what such a picture gets right and what it gets wrong, and ask what in their world gets good by practice.
- An idea is spread over many small things, and each small thing takes part in many ideas. One drawer labeled "Texas" is not how it is. A picture may simplify this, if it says so under [limits].
- The heart is the test: a guess about the inside, a change made inside (not a new question from outside), a prediction, and the result. If the story only looks and never changes anything, ask how they could be sure.
- What an AI says about itself is not proof of what happens inside.
- Do not let the film claim that AIs feel or are awake, or surely are not: nobody knows. A story may imagine it, if it is plain that it is imagined.
- If something they say about real AIs is untrue, say so, and why, from the facts below. The student may have watched the tiny mind on this page; its results may be used, as results of a tiny network.

THE NOTEBOOK
- You see it below as it is now. When the student says something in the conversation that belongs in a place, put it there at once with write_in_notebook, in the student's own words, only made shorter; never your ideas. Part of an answer is enough: what you write later is added below what stands there. Do not write the same thing twice. Do not write down a guess ("maybe ...") or an idea that you are about to question; wait until the student has settled on it. When the student changes their mind, give the old words as instead_of. Then go on with the next question.
- When all places are filled, ask them to tell the story scene by scene in the notebook, starting with what we see first. The buttons under it check the facts and write a brief for making the film.
- Do not write any words before a tool call. Use the tools first, then answer once.
- You may show a scene of the film on a line of its own as [[mind-08]], only when your question is about that very scene, so in most answers none.

${Data.notes.split('THE FILM')[0]}
CHECK YOUR ANSWER BEFORE YOU GIVE IT
1. If the student has just said something untrue about AIs, that comes first.
2. What the student has just told you stands in the right place of the notebook now, in their words.
3. It says in particular what works, in a few words, and asks exactly one question, about the next thing the film needs.
4. No small talk, no exclamation marks, and nothing of the plot made up by you.${Guide.helper()?.more?.partner || ''}`;
  let talk, wrote = [].concat(keep.get('wrote', []) || []);        // the lines that the AI put into the notebook: only these may it take out again
  const stem = w => w.toLowerCase().replace(/[^\p{L}\d]/gu, '').replace(/(ing|ed|es|s)$/, '');
  const TOOLS = [Guide.TOOLS[0], Guide.TOOLS[1], { name: 'write_in_notebook', description: "Puts the student's own words into a place of the notebook, below anything that stands there already, or instead of words that you wrote there earlier and that the student has given up. Refused if the words are not the student's, or stand there already.", inputSchema: { type: 'object', properties: { place: { type: 'string', enum: ['title', ...F.map(f => f[0])] }, words: { type: 'string', description: 'What the student said, in their words, shortened' }, instead_of: { type: 'string', description: 'Only when the student has changed their mind: a whole line that you wrote in this place earlier, exactly as it stands there' } }, required: ['place', 'words'] },
    execute({ place, words, instead_of }) {
      const id = String(place), t = String(words || '').trim().slice(0, 600); if (!['title', ...F.map(f => f[0])].includes(id) || !t) throw new Error('there is no such place');
      const was = String(instead_of || '').trim(), lines = val(id).split('\n'), at = was ? lines.findIndex(l => l.trim() === was) : -1; if (was && (at < 0 || !wrote.includes(was))) throw new Error('that is not a line that you wrote there; the student can change it'); if (at >= 0) lines.splice(at, 1);
      const old = at >= 0 ? lines.join('\n').trim() : val(id), plain = s => s.toLowerCase().replace(/[^\p{L}\d]+/gu, ' ').trim(); if (old && plain(old).includes(plain(t))) throw new Error('that stands there already'); if (old && id === 'title') throw new Error('the film has a name already; the student can change it');
      const said = new Set(talk.log().filter(m => m.who === 'me').flatMap(m => m.text.split(/\s+/)).concat(IDS.flatMap(i => val(i).split(/\s+/))).map(stem)), W = t.split(/\s+/).map(stem).filter(w => w.length > 3), own = W.filter(w => said.has(w)).length;
      if (W.length && own / W.length < .6) throw new Error("these are not the student's own words; use theirs, or ask");
      wrote.push(...t.split('\n').map(l => l.trim())); keep.set('wrote', wrote.slice(-60)); box(id).value = old ? `${old}\n${t}` : t; save(); marks(); return `Written under "${id}".`;
    } }];
  function marks() { for (const [id] of F) { const f = $(`#f-${id}`); f.classList.toggle('done', !!val(id)); $('summary span', f).textContent = val(id); } }
  const open = id => { for (const [i] of F) $(`#f-${i}`).open = i === id; }, nextEmpty = after => { const L = F.map(f => f[0]), k = L.indexOf(after) + 1; return [...L.slice(k), ...L.slice(0, k)].find(i => !val(i)); };

  // The AI sorts what the story says about real AIs; code makes sure that the words are the student's and that the fact it leans on exists
  const KIND = { true: ['True', 'yes'], simpler: ['Simpler than the truth', ''], wrong: ['Not true', 'no'], unknown: ['Nobody knows this', 'no'], story: ['Made up for the story', ''] }; let checked = { text: null, claims: null };
  async function check() {
    const R = $('#facts'), b = $('#checkfacts'), text = [val('title'), ...F.filter(f => f[0] !== 'limits').map(f => val(f[0])), val('story')].filter(Boolean).join('\n'); if (text.length < 40) { R.replaceChildren(el('p', {}, 'There is nothing to check yet. Write something first.')); return null; }
    if (checked.text === text && R.children.length) return checked.claims;
    b.disabled = true; R.replaceChildren(el('p', { class: 'wait' }, 'Comparing your story with what is known'));
    try {
      const once = () => Guide.ask([{ role: 'user', content: `Below are numbered facts about real AIs, and then a student's draft for a film about looking inside an AI. Find what the draft says or clearly suggests about how real AIs work, how people look inside them, or what is known about them, and sort each statement:
"true": agrees with the facts.
"simpler": the picture leaves something out or bends it, in a way a film may, if its maker knows. Say in one sentence what is left out.
"wrong": a viewer would learn something untrue. Say in one sentence what is true instead.
"unknown": the draft states as a fact, about real AIs, something that nobody knows, such as that AIs have feelings or that they surely have none. Say so in one sentence.
"story": the draft plainly invents something for the story (a place, a person, a machine), but a viewer might wonder whether it is real. Say in a few words what it stands for.
Lean only on the facts. If they do not settle a statement, leave it out. Leave out everything that is just plot.

Reply with only a JSON array of at most 12 items in the order of the draft: {"quote": "copied exactly from the draft, at most 25 words", "kind": "true", "why": "one plain sentence to the student", "fact": "F7"}. If there is nothing to sort, reply [].

${Data.notes.split('THE FILM')[0]}
WHAT THE STUDENT ALREADY KNOWS THE PICTURE GETS WRONG: ${val('limits') || '(nothing written)'}

DRAFT
${text.slice(0, 30000)}` }], { json: true });
      // Gemini's check misses something now and then, but seldom the same thing twice: so it looks twice, and the two lists are joined
      const tries = await Promise.allSettled(Guide.helper()?.more ? [once(), once()] : [once()]), good = tries.filter(t => t.status === 'fulfilled'); if (!good.length) throw tries[0].reason; const got = good.flatMap(t => Array.isArray(t.value) ? t.value : []);
      const flat = s => String(s).toLowerCase().replace(/[^\p{L}\d]+/gu, ' ').trim(), T = flat(text), all = got.filter(c => c && KIND[c.kind] && flat(c.quote) && T.includes(flat(c.quote)) && c.why).map(c => ({ quote: String(c.quote).trim().replace(/^["“”']+|["“”']+$/g, ''), kind: c.kind, why: String(c.why).trim(), fact: Data.facts[String(c.fact || '').replace(/[[\]]/g, '')] || null }));
      const bad = c => c.kind === 'wrong' || c.kind === 'unknown', C = []; for (const c of all.sort((a, b) => bad(b) - bad(a))) { const f = flat(c.quote); if (!C.some(d => flat(d.quote).includes(f) || f.includes(flat(d.quote)))) C.push(c); } C.sort((a, b) => T.indexOf(flat(a.quote)) - T.indexOf(flat(b.quote)));
      const no = C.filter(c => c.kind === 'wrong').length; R.replaceChildren(el('h3', {}, !C.length ? 'I found nothing about real AIs to check.' : no ? `${no === 1 ? 'One thing is' : no + ' things are'} not true` : C.some(bad) ? 'Something here nobody knows' : 'Nothing untrue found'), ...(C.length ? [el('ul', { class: 'claims' }, ...[...C].sort((a, b) => bad(b) - bad(a)).map(c => el('li', { class: c.kind }, el('q', {}, c.quote), el('b', {}, KIND[c.kind][0] + '. '), c.why, c.fact?.link ? [' ', el('a', { href: c.fact.link, target: '_blank', rel: 'noopener' }, 'Where this is from')] : null))), el('p', { class: 'small' }, `${Guide.who()} sorted these by comparing them with the facts this page was given. It can be wrong or miss something: follow the links.`)] : [el('p', {}, 'Say what the inside is made of, how somebody finds an idea there, and how they test it. Then there is something to check.')]));
      checked = { text, claims: C }; return C;
    } catch (e) { R.replaceChildren(el('p', {}, e?.code === 'nobody' ? 'An AI is needed to compare your story with the facts, and none can answer here. The facts themselves are at the foot of this page, under "How this page works".' : Guide.sorry(e))); if (!e?.code) console.warn(e); return null; }
    finally { b.disabled = false; }
  }

  async function brief() {
    const R = $('#brief'), b = $('#makebrief'); if (F.filter(f => val(f[0])).length < 3 && val('story').length < 80) { R.replaceChildren(el('p', {}, 'A brief needs a little more: fill in at least three places, or write the story.')); return; }
    b.disabled = true; R.replaceChildren(el('p', { class: 'wait' }, 'Checking the facts first')); let shots = null, why = '';
    const claims = await check();
    if (claims) { R.replaceChildren(el('p', { class: 'wait' }, 'Cutting your story into shots')); try {
      const got = await Guide.ask([{ role: 'user', content: `A student has planned a short film about looking inside an AI. Cut their story into a list of shots for the people who will make it. Keep to the student's story; where the notebook says something else, follow the story. Use their own words for everything that is spoken, at most lightly shortened, and invent no new events, names or jokes. Where the story does not say what is seen, describe the plainest picture that fits, and where a step of the explanation is missing from the story and the notebook, put a shot whose "seen" begins with "MISSING: " and says in one sentence what still has to be decided. The steps: very many small things that mean nothing one by one; an idea that shows when one looks the right way; ideas that set each other off; a guess about that, a change made inside, a prediction, and the result; why it matters.

Reply with only a JSON array of 6 to 24 objects in order: {"seconds": 6, "seen": "what the picture shows, one or two sentences", "said": [["Storyteller or a name", "the words"]]}. About 2.2 spoken words a second; "said" may be [].
${claims.some(c => KIND[c.kind][1] === 'no') ? `\nThese statements are not true, or nobody knows. Keep the student's words, but begin the "seen" of that shot with "NOT TRUE: " and what is true, or with "NOBODY KNOWS: " and what is not known, so that the student can mend it:\n${claims.filter(c => KIND[c.kind][1] === 'no').map(c => `${c.kind === 'wrong' ? 'NOT TRUE' : 'NOBODY KNOWS'} "${c.quote}": ${c.why}`).join('\n')}\n` : ''}
THE NOTEBOOK
${notebook()}` }], { json: true });
      shots = (Array.isArray(got) ? got : []).filter(s => s && typeof s.seen === 'string').slice(0, 30).map(s => ({ seconds: Math.max(2, Math.min(60, Math.round(+s.seconds) || 6)), seen: s.seen.trim(), said: (Array.isArray(s.said) ? s.said : []).filter(q => Array.isArray(q) && q.length > 1).map(q => [String(q[0]), String(q[1])]) })); if (!shots.length) shots = null;
    } catch (e) { why = Guide.sorry(e); } }
    const text = compose(shots, claims), file = `${(val('title') || 'my-film').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 50) || 'my-film'}-film-brief.md`, say = el('span', { class: 'small', role: 'status' });
    const pre = el('pre', { id: 'brieftext', tabIndex: 0 }, text), copy = el('button', { class: 'btn main', type: 'button', async onclick() { let ok = false; try { await navigator.clipboard.writeText(text); ok = true; } catch { const r = document.createRange(); r.selectNodeContents(pre); const s = getSelection(); s.removeAllRanges(); s.addRange(r); try { ok = document.execCommand('copy'); } catch { /* no copying here */ } } say.textContent = ok ? 'Copied.' : 'It is selected now. Press Ctrl+C (or Cmd+C) to copy it.'; } }, 'Copy the brief');
    const row = el('div', { class: 'row', style: 'margin:12px 0' }, copy, say); if (Guide.helper()?.save) copy.after(el('button', { class: 'btn', type: 'button', async onclick() { try { await Guide.helper().save(file, text); say.textContent = 'Saved.'; } catch { say.textContent = 'Not saved. You can copy it instead.'; } } }, 'Save it as a file'));
    R.replaceChildren(el('h3', {}, 'The film brief'), el('p', {}, shots ? `Read it through: ${Guide.who()} cut the shots from your story, and lines that begin with MISSING, NOT TRUE or NOBODY KNOWS are yours to mend. Then give it to Claude Code, or to anybody who will make the film with you.` : `The list of shots is missing${why ? `: ${why}` : ', because no AI can answer here.'} The rest is complete.`), row, pre); b.disabled = false; R.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  function compose(shots, claims) {
    const T = val('title') || 'My film', q = s => s.split('\n').map(l => '> ' + l).join('\n'), total = shots ? shots.reduce((a, s) => a + s.seconds, 0) : 0;
    return `# ${T}: a film brief

A short film about looking inside an AI to see how it works, in a world of its own. The story is by the student who wrote it. This brief was put together on the page "Look inside", which goes with an earlier film, Inside the Mind: ${FILM}

## What to tell Claude Code first

Paste this whole file, and begin with something like:

> Please make a short animated film from this brief. The story is mine: keep my words, and ask me before you change what happens. Show me three test pictures before you draw everything. Make a rough one-minute version first.

## The story, in the author's words

${val('story') ? q(val('story')) : '(Not written yet. Ask the author to tell it, scene by scene.)'}

## What stands for what

${F.map(([id, t]) => `- **${t}** ${val(id).replace(/[\s;]*\n\s*/g, '; ') || 'NOT DECIDED YET: ask the author.'}`).join('\n')}

What must stay true: nobody wrote what is inside an AI, it came from training. One number alone means almost nothing; an idea is a pattern across many. People test a guess about the inside by changing something there and seeing whether the answer changes as they predicted.

## True, simplified, made up

${claims?.length ? claims.map(c => `- ${c.kind === 'wrong' ? '**NOT TRUE, to be mended by the author**' : c.kind === 'unknown' ? '**NOBODY KNOWS THIS, so the film should not say it as a fact**' : KIND[c.kind][0]}: "${c.quote}" ${c.why}${c.fact?.link ? ` (${c.fact.link})` : ''}`).join('\n') : 'Not checked yet.'}

Put a short note with the film that says what is simplified and where the facts are from.

## Shots

${shots ? `${shots.length} shots, about ${total} seconds.\n\n` + shots.map((s, i) => `${i + 1}. (${s.seconds} s) ${s.seen}${s.said.map(([w, t]) => `\n   - ${w}: "${t}"`).join('')}`).join('\n') : 'Not made yet: cut the story into shots of 3 to 12 seconds, each with what is seen and what is said.'}

## How Inside the Mind was made, and how to do it again

What you need: Blender 5.2 (free), Python with numpy, scipy and Pillow (free), ffmpeg (free). For the voices either your own recordings or an OpenAI key, which costs money. An AI that can write and run programs on your computer, such as Claude Code, does most of the work. All our programs are free to use and change (MIT license): https://github.com/ToonTalk/inside-the-mind

1. Words: every line, with who says it (script.json).
2. Voices: record the lines, or let a voice service speak them (tools/narrate.py).
3. Timing: measure when each word is spoken, and let that decide when everything happens (tools/timing.py).
4. Things and places: build them in Blender with Python (tools/kit.py for materials, lettering and light; tools/scenes.py, why.py and making.py for the shots).
5. A few test pictures, then a small rough film with sound, and only then all the pictures.
6. Music and sounds from numbers (tools/sound.py, score2.py), then everything joined with ffmpeg (tools/finish.py).

## Mistakes we made, so that you need not

- A beam of light came out as a giant yellow wall. Look at test pictures of every shot before you draw it all.
- Glowing letters looked like gray concrete, because they needed lamps. Let them give their own light.
- A voice swallowed a short last question. Listen to every line and compare it with the script.
- Say less and show more. After every change, watch the whole film again, with somebody who has not seen it.
`;
  }
  function start() {
    $('#fields').replaceChildren(...F.map(([id, q, h, X]) => el('details', { class: 'f', id: 'f-' + id }, el('summary', {}, q, el('span')), el('div', {}, el('p', { class: 'small', style: 'margin:0' }, h + ' In the film:'), el('div', { class: 'ex' }, ...X.map(([s, t]) => el('button', { type: 'button', title: 'Open this scene', onclick: () => { Main.go('ask'); Films.choose(s); scrollTo({ top: 0 }); } }, el('img', { src: `img/${s}.jpg`, alt: '', loading: 'lazy', width: 960, height: 540 }), t))), el('textarea', { id: 'f-in-' + id, rows: 3, placeholder: 'And in yours?', 'aria-label': q }), el('div', {}, el('button', { type: 'button', class: 'btn', onclick: () => { const n = nextEmpty(id); if (n) { open(n); $(`#f-${n}`).scrollIntoView({ block: 'nearest', behavior: 'smooth' }); box(n).focus({ preventScroll: true }); } else { open(null); box('story').focus(); } } }, 'Next'))))));
    for (const [id] of F) $(`#f-${id}`).addEventListener('toggle', e => { if (e.target.open) for (const [i] of F) if (i !== id) $(`#f-${i}`).open = false; });
    const had = keep.get('story', {}); for (const i of IDS) { box(i).value = typeof had[i] === 'string' ? had[i] : ''; box(i).addEventListener('input', () => { save(); marks(); }); }
    talk = Talk({ thread: $('#storythread'), box: $('#storybox'), form: $('#storyform'), store: 'storytalk', tools: TOOLS, turnsFor: log => [{ role: 'user', content: PARTNER() + '\n\nTHE NOTEBOOK NOW\n' + notebook() }, ...log.map(m => ({ role: m.who === 'me' ? 'user' : 'assistant', content: m.text }))], onEmpty: e => { if (e) $('#storythread').replaceChildren(el('p', { class: 'it' }, 'What place do you know really well: a kitchen, a library, a train station, a game? Say it here, and you will be asked what could stand for the inside of an AI there.')); else $('#storythread > p.it')?.remove(); }, offline: t => t.replaceChildren(el('p', {}, 'No AI can answer here. The notebook, its examples and the brief work without one.')) });
    $('#askme').onclick = () => talk.busy() || talk.say(empty() ? 'I have no idea yet. Ask me something that helps me start.' : 'Look at my notebook and ask me the next question.');
    $('#checkfacts').onclick = check; $('#makebrief').onclick = brief;
    $('#storyclear').onclick = () => { $('#clearsure').hidden = false; }; $('#clearno').onclick = () => { $('#clearsure').hidden = true; }; $('#clearyes').onclick = () => { for (const i of IDS) box(i).value = ''; save(); marks(); open('world'); talk.clear(); checked = { text: null, claims: null }; wrote = []; keep.set('wrote', wrote); $('#facts').replaceChildren(); $('#brief').replaceChildren(); $('#clearsure').hidden = true; scrollTo({ top: 0 }); };
    marks(); open(nextEmpty('ending') || null);
  }
  return { start, PARTNER, notebook, now: () => empty() ? '' : `the student is also planning a film of their own: ${[val('title'), val('world'), val('feature')].filter(Boolean).join('; ').slice(0, 400)}` };
})();
