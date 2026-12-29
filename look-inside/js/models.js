// Who answers when the page is not on claude.ai. In a Gemini Canvas: Gemini on the reader's own Google account, with no key.
// Anywhere else: Gemini, Claude or ChatGPT, if the reader gives a key of their own. The copy on claude.ai does not have this file.
const Models = (() => {
  const stopped = signal => new Promise((_, stop) => { const f = () => stop({ code: 'cancelled' }); if (signal?.aborted) f(); else signal?.addEventListener('abort', f, { once: true }); });
  // No signal goes to fetch: Canvas hands the request to its own page as a message, and a signal cannot travel that way
  async function post(url, headers, body, signal) {
    const sent = (async () => { try { const r = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json', ...headers }, body: JSON.stringify(body) }); return { status: r.status, j: await r.json().catch(() => null) }; } catch (e) { throw { code: 'network', message: String(e?.message || e) }; } })();
    return Promise.race([sent, stopped(signal), new Promise((_, late) => setTimeout(() => late({ code: 'timeout' }), 120000))]);
  }
  const parse = s => { try { return JSON.parse(s || '{}'); } catch { return {}; } };
  const capitals = s => !s || typeof s !== 'object' ? s : Array.isArray(s) ? s.map(capitals) : Object.fromEntries(Object.entries(s).map(([k, v]) => [k, k === 'type' && typeof v === 'string' ? v.toUpperCase() : capitals(v)]));       // Google writes the types of a tool's input that way
  // Each company has its own form for a conversation: how it begins, how one answer is asked for and read, and how the results of tools go back
  const FORMS = {
    Gemini: {
      begin(told, turns, tools, json) { const contents = []; for (const t of turns) { const role = t.role === 'assistant' ? 'model' : 'user'; if (contents.at(-1)?.role === role) contents.at(-1).parts.push({ text: t.content }); else contents.push({ role, parts: [{ text: t.content }] }); } return { contents, ...(told ? { systemInstruction: { parts: [{ text: told }] } } : {}), ...(tools.length ? { tools: [{ functionDeclarations: tools.map(t => ({ name: t.name, description: t.description, parameters: capitals(t.inputSchema) })) }] } : {}), generationConfig: { maxOutputTokens: 16000, ...(json ? { responseMimeType: 'application/json' } : {}) } }; },
      send: (b, model, key, signal, enough) => post(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent${key ? '' : '?key='}`, key ? { 'x-goog-api-key': key } : {}, { ...b, ...(enough ? { toolConfig: { functionCallingConfig: { mode: 'NONE' } } } : {}), generationConfig: { ...b.generationConfig, thinkingConfig: /^gemini-2/.test(model) ? { thinkingBudget: 4096 } : { thinkingLevel: 'high' } } }, signal),
      read(j) { const c = j.candidates?.[0], P = c?.content?.parts || [], end = String(c?.finishReason || ''); return { raw: c?.content, text: P.filter(p => p.text && !p.thought).map(p => p.text).join('').trim(), calls: P.filter(p => p.functionCall).map(p => ({ id: p.functionCall.id, name: p.functionCall.name, input: p.functionCall.args || {} })), refused: !!j.promptFeedback?.blockReason || /SAFETY|PROHIBITED|BLOCKLIST|SPII|RECITATION/.test(end), again: /MALFORMED|UNEXPECTED|TOO_MANY/.test(end) }; },
      more(b, a, R) { b.contents.push({ ...a.raw, role: 'model' }, { role: 'user', parts: R.map(r => ({ functionResponse: { name: r.name, ...(r.id ? { id: r.id } : {}), response: r.error ? { error: r.error } : { result: r.result } } })) }); } },
    Claude: {
      begin: (told, turns, tools) => ({ max_tokens: 8000, ...(told ? { system: told } : {}), messages: turns.map(t => ({ ...t })), ...(tools.length ? { tools: tools.map(t => ({ name: t.name, description: t.description, input_schema: t.inputSchema })) } : {}), output_config: { effort: 'low' } }),
      send: (b, model, key, signal, enough) => post('https://api.anthropic.com/v1/messages', { 'x-api-key': key, 'anthropic-version': '2023-06-01', 'anthropic-dangerous-direct-browser-access': 'true' }, { model, ...b, ...(enough ? { tool_choice: { type: 'none' } } : {}) }, signal),
      read: j => ({ raw: j.content, text: (j.content || []).filter(p => p.type === 'text').map(p => p.text).join('').trim(), calls: (j.content || []).filter(p => p.type === 'tool_use'), refused: j.stop_reason === 'refusal' }),
      more(b, a, R) { b.messages.push({ role: 'assistant', content: a.raw }, { role: 'user', content: R.map(r => ({ type: 'tool_result', tool_use_id: r.id, content: r.error || r.result, ...(r.error ? { is_error: true } : {}) })) }); } },
    ChatGPT: {
      begin: (told, turns, tools) => ({ max_completion_tokens: 8000, messages: [...(told ? [{ role: 'developer', content: told }] : []), ...turns.map(t => ({ ...t }))], ...(tools.length ? { tools: tools.map(t => ({ type: 'function', function: { name: t.name, description: t.description, parameters: t.inputSchema } })) } : {}) }),
      send: (b, model, key, signal, enough) => post('https://api.openai.com/v1/chat/completions', { Authorization: 'Bearer ' + key }, { model, ...b, ...(enough ? { tool_choice: 'none' } : {}) }, signal),
      read: j => { const m = j.choices?.[0]?.message || {}; return { raw: m, text: String(m.content || '').trim(), calls: (m.tool_calls || []).map(c => ({ id: c.id, name: c.function?.name, input: parse(c.function?.arguments) })), refused: !!m.refusal || j.choices?.[0]?.finish_reason === 'content_filter' }; },
      more(b, a, R) { b.messages.push({ role: 'assistant', content: a.raw.content ?? null, tool_calls: a.raw.tool_calls }, ...R.map(r => ({ role: 'tool', tool_call_id: r.id, content: r.error ? 'Error: ' + r.error : r.result }))); } } };
  // Several names are tried in turn, because names come and go; the one that answers is kept
  const NAMES = { canvas: ['gemini-3-flash-preview', 'gemini-2.5-flash-preview-09-2025', 'gemini-2.5-flash', 'gemini-3.6-flash', 'gemini-4-hydrogen', 'gemini-3.5-flash-lite'], Gemini: ['gemini-4-hydrogen', 'gemini-3.6-flash', 'gemini-3-flash-preview'], Claude: ['claude-sonnet-5-6', 'claude-haiku-5-5'], ChatGPT: ['gpt-6-luna'] };
  function connect(company, key, names) {
    const F = FORMS[company]; let good = '';
    async function send(body, signal, enough) {
      let busy = 0, refused = '', odd = '';
      for (const m of [...new Set([good, ...names].filter(Boolean))]) for (let k = 0; k < 2; k++) {
        const r = await F.send(body, m, key, signal, enough); if (r.status === 200 && r.j) { good = m; return r.j; }
        const said = `${r.status} ${r.j?.error?.message || ''}`.trim().slice(0, 200); if (r.status === 401 || r.status === 403) refused ||= said; else odd = said;
        if (r.status !== 429 && r.status < 500) break; busy = r.status; if (!k) await Promise.race([stopped(signal), new Promise(r => setTimeout(r, 1500))]);
      }
      if (busy) throw { code: busy === 429 ? 'rate_limited' : 'upstream_error', message: odd }; if (refused || /API key/i.test(odd)) throw { code: key ? 'bad_key' : 'nobody', message: refused || odd }; throw { code: 'upstream_error', message: odd };
    }
    async function run(turns, { tools = [], signal }, json) {
      const told = turns.length > 1 ? turns[0].content : '', body = F.begin(told, told ? turns.slice(1) : turns, tools, json);
      for (let k = 0; k < 10; k++) {
        const a = F.read(await send(body, signal, tools.length && k >= 8));
        if (a.calls.length && k < 8) { F.more(body, a, await Promise.all(a.calls.map(async c => { try { const t = tools.find(t => t.name === c.name); if (!t) throw new Error('there is no such tool'); const r = await t.execute(c.input); return { ...c, result: typeof r === 'string' ? r : JSON.stringify(r) }; } catch (e) { return { ...c, error: String(e?.message || e) }; } }))); continue; }
        if (a.text) return a.text; if (a.refused) throw { code: 'refused' }; if (!a.again) break;       // a tool call that came out garbled is asked for again
      }
      throw { code: 'empty_completion' };
    }
    return { name: company, model: () => good, send, ...(company === 'Claude' ? {} : { more: MORE }),
      async ask(turns, o) { if (!o.json) return run(turns, o, false); for (let k = 0; k < 2; k++) { const t = await run(turns, o, true); try { return JSON.parse(/[[{][^]*[\]}]/.exec(t)[0]); } catch { /* once more */ } } throw { code: 'invalid_json' }; },
      async save(filename, text) { const u = URL.createObjectURL(new Blob([text], { type: 'text/markdown' })), a = el('a', { href: u, download: filename }); document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 60000); } };
  }
  // What the first real answers of Gemini got wrong (29 December 2026), as extra rules for every AI that did not make the film
  const MORE = {
    ask: `

WATCH OUT FOR THESE: earlier answers got them wrong
- Whether an AI is awake, feels or has an inner life: nobody knows, and that holds for you, too. Say why asking you does not settle it. Never add a verdict such as "I do not have feelings".
- A try of the tiny mind belongs only under an answer about the tiny mind itself, or about swapping one idea for another. Not under answers about feelings, lies, teachers, voices, sums or Paris. Most answers end with their last sentence.
- Do not say anything about how real AIs work that the facts do not say. If they are silent, say that you do not know, or that it is general knowledge.
- If the student doubts the film or finds something weak in it, say first what is right about the objection.
- Give the reason, not only the claim, in 50 to 130 words. No fact numbers and no scene ids in your sentences.`,
    partner: `

WATCH OUT FOR THESE: earlier answers got them wrong
- The student says "maybe it is the recipe book": do not say that it works, and do not write it down. A recipe book was written by somebody and anyone can read it; nobody wrote what is inside an AI. Say that, and ask what in their world gets good by practice.
- Say why an idea fits an AI ("one bubble tells you nothing, like one number"), not "that works for the feature". The student does not think in the names of the notebook's places.
- Never ask the same question twice. If it was not answered, ask a smaller one, or offer two or three very short possibilities. After two tries go on to another place of the notebook.
- Write into the notebook what belongs to the film ("a bakery"), not what belongs to the student's own life.` };
  const canvas = /\.usercontent\.goog(:\d+)?$/.test(location.origin);      // a Canvas is a blob: page, so its address has no host name; the origin has
  let why = '';
  async function onCanvas() {                                     // one tiny question tells whether Gemini answers here; only a refusal counts as no
    if (!canvas) return null; const g = connect('Gemini', '', NAMES.canvas);
    try { await g.send(FORMS.Gemini.begin('', [{ role: 'user', content: 'Reply with exactly this and nothing else: {"ok":true}' }], [], false)); } catch (e) { if (e?.code === 'nobody') { why = e.message; return null; } } return g;
  }
  // The key stays in this browser: until the tab is closed, or for good if the reader wants that. It goes to that company only.
  const box = k => ({ get() { try { return JSON.parse((k ? localStorage : sessionStorage).getItem('look-key')); } catch { return null; } }, set(v) { try { const s = k ? localStorage : sessionStorage; if (v) s.setItem('look-key', JSON.stringify(v)); else s.removeItem('look-key'); } catch { /* nothing is kept */ } } }), tab = box(false), long = box(true);
  const onKey = async () => { if (canvas) return null; const k = tab.get() || long.get(); return k?.key && NAMES[k.company] ? connect(k.company, k.key, NAMES[k.company]) : null; };
  const setKey = (company, key, stay) => { key = key.replace(/[^\x21-\x7e]/g, ''); tab.set(null); long.set(null); if (!key || !NAMES[company]) { Guide.use(null); return; } (stay ? long : tab).set({ company, key }); Guide.use(connect(company, key, NAMES[company])); };
  Guide.homes.push(onCanvas, onKey);
  // Copying has to happen during the press itself; in a Canvas only this old way is allowed
  const copy = text => { let ok = false; const put = e => { e.clipboardData.setData('text/plain', text); e.preventDefault(); ok = true; }; document.addEventListener('copy', put); try { ok = document.execCommand('copy') && ok; } catch { ok = false; } document.removeEventListener('copy', put); return ok; };
  return { canvas, setKey, copy, why: () => why, kept: () => !!long.get(), company: () => (tab.get() || long.get())?.company || '', connect, NAMES };
})();
