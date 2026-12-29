// Text from an AI is never markup: this turns a little Markdown into elements, and [[...]] marks into scene cards, tries of the tiny mind and program links.
const $ = (s, r = document) => r.querySelector(s);
const el = (tag, props = {}, ...kids) => { const e = document.createElement(tag); for (const [k, v] of Object.entries(props)) if (k === 'class') e.className = v; else if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else if (k in e && k !== 'list') e[k] = v; else e.setAttribute(k, v); e.append(...kids.flat().filter(x => x !== null && x !== undefined && x !== false)); return e; };
const clock = t => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;
const keep = { get(k, d) { try { return JSON.parse(localStorage.getItem('look-' + k)) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem('look-' + k, JSON.stringify(v)); return true; } catch { return false; } } };
const Words = (() => {
  function inline(text) {
    const out = [], re = /(`[^`\n]+`)|\*\*(.+?)\*\*|(?<![*\w])\*([^*\n]+?)\*(?![*\w])|\[([^\]\n]+)\]\((https:\/\/[^\s)]+|#(?:ask|mind|film))\)|(https:\/\/[^\s<>()"]+[^\s<>()".,;:!?])/g; let i = 0, m;
    while ((m = re.exec(text))) {
      if (m.index > i) out.push(text.slice(i, m.index)); i = re.lastIndex;
      if (m[1]) out.push(el('code', {}, m[1].slice(1, -1))); else if (m[2]) out.push(el('strong', {}, ...inline(m[2]))); else if (m[3]) out.push(el('em', {}, ...inline(m[3])));
      else if (m[5]?.startsWith('#')) out.push(el('a', { href: m[5], onclick: e => { e.preventDefault(); Main.go(e.currentTarget.getAttribute('href').slice(1)); } }, m[4])); else out.push(el('a', { href: m[5] || m[6], target: '_blank', rel: 'noopener' }, m[4] || m[6]));
    }
    if (i < text.length) out.push(text.slice(i)); return out;
  }
  function blocks(text) {
    const out = [], L = text.split('\n'); let i = 0; const li = /^\s*(?:[-*•]|(\d+)[.)])\s+/;
    while (i < L.length) {
      const l = L[i];
      if (/^```/.test(l)) { const c = []; i++; while (i < L.length && !/^```/.test(L[i])) c.push(L[i++]); i++; out.push(el('pre', { tabIndex: 0 }, el('code', {}, c.join('\n')))); continue; }
      if (!l.trim() || /^\s*([-*_])\1{2,}\s*$/.test(l)) { i++; continue; }
      if (/^#{1,6}\s/.test(l)) { out.push(el('h3', {}, ...inline(l.replace(/^#+\s+/, '')))); i++; continue; }
      if (/^\s*\|.*\|\s*$/.test(l)) { const R = []; while (i < L.length && /^\s*\|.*\|\s*$/.test(L[i])) { if (!/^[\s|:-]+$/.test(L[i])) R.push(L[i].trim().slice(1, -1).split('|')); i++; } out.push(el('table', {}, ...R.map((r, j) => el('tr', {}, ...r.map(c => el(j ? 'td' : 'th', {}, ...inline(c.trim()))))))); continue; }
      if (li.test(l)) { const num = li.exec(l)[1], items = []; while (i < L.length && (li.test(L[i]) || (/^\s+\S/.test(L[i]) && items.length))) { if (li.test(L[i])) items.push(L[i].replace(li, '')); else items[items.length - 1] += ' ' + L[i].trim(); i++; } const list = el(num ? 'ol' : 'ul', {}, ...items.map(t => el('li', {}, ...inline(t)))); if (num) list.start = +num; out.push(list); continue; }
      const p = []; while (i < L.length && L[i].trim() && !/^```|^#{1,6}\s/.test(L[i]) && !li.test(L[i]) && !/^\s*\|.*\|\s*$/.test(L[i])) p.push(L[i++]);
      const e = el('p'); p.forEach((t, j) => { if (j) e.append(el('br')); e.append(...inline(t.replace(/^>\s?/, ''))); }); out.push(e);
    }
    return out;
  }
  // Some AIs write the numbers of facts and scenes into their sentences, as in [F2, F4] or [mind-04]: the first becomes a link to the source, once for each source, the second a link to that moment of the film
  function tidy(text) {
    const seen = new Set([...text.matchAll(/\]\((https:[^)\s]+)\)/g)].map(m => m[1]));
    return text.replace(/(?<!\[)[ \t]*[[(]\s*(F\d+(?:\s*(?:,|and)\s*F\d+)*)\s*[\])](?!\()/g, (_, L) => { const U = [...new Set(L.match(/F\d+/g).map(f => marks.fact(f)).filter(u => u && !seen.has(u)))]; U.forEach(u => seen.add(u)); return U.map(u => ` ([source](${u}))`).join(''); })
      .replace(/(?<!\[)[ \t]*[[(](mind-\d+)[\])](?![\](])/g, (_, id) => { const m = marks.moment(id); return m ? ` ([${m[0]}](${m[1]}))` : ''; }).replace(/\]\(\/?#(ask|mind|film)\)/g, '](#$1)');
  }
  const marks = { fact: () => null, moment: () => null, scene: () => null, tiny: () => null, program: () => null };         // filled in by films.js, lab.js and guide.js
  function show(box, text) {
    const parts = tidy(text.replace(/\[\[[^\]]*$/, '')).split(/\[\[([^\]\n]+)\]\]/), kids = []; let run = '';
    const flush = () => { kids.push(...blocks(run)); run = ''; };
    parts.forEach((p, i) => {
      if (i % 2 === 0) { run += p; return; }
      const m = /^(?:tiny mind:?\s+(.+)|program\s+(\S+)|(?:scene\s+)?(mind-\d+))$/i.exec(p.trim()), made = !m ? null : m[1] ? marks.tiny(m[1]) : m[2] ? marks.program(m[2]) : marks.scene(m[3].toLowerCase());
      if (made && made.tagName === 'A') { run += `\u0000${kids.length}\u0000`; kids.push(made); } else if (made) { flush(); kids.push(made); }
    });
    flush();
    for (const k of kids) { const w = document.createTreeWalker(k, NodeFilter.SHOW_TEXT), T = []; while (w.nextNode()) if (w.currentNode.data.includes('\u0000')) T.push(w.currentNode); for (const t of T) t.replaceWith(...t.data.split(/\u0000(\d+)\u0000/).map((q, i) => i % 2 ? kids[+q] : q)); }
    box.replaceChildren(...kids.filter(k => !(k.tagName === 'A' && k.parentNode)));
  }
  return { show, marks };
})();
