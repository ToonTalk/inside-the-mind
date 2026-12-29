// The page "Look inside" lives in look-inside/ and is served from there on GitHub Pages. This makes its two other homes:
//   node tools/look-inside/build.mjs
//   out/look-inside/         the files of the artifact on claude.ai: the same page without models.js, because there Claude answers through claude.ai itself
//   look-inside/canvas.html  everything in one file, for Gemini Canvas; the short page tools/look-inside/canvas-short.html fetches it from the site
import { cpSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs'; import { dirname, join } from 'node:path'; import { fileURLToPath } from 'node:url'; import vm from 'node:vm';
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..'), APP = join(ROOT, 'look-inside'), OUT = join(ROOT, 'out', 'look-inside'), SITE = 'https://toontalk.github.io/inside-the-mind/look-inside/';
const read = f => readFileSync(f, 'utf8').replaceAll('\r\n', '\n'), once = (s, a, b) => { if (s.split(a).length !== 2) throw new Error(`${s.split(a).length - 1} times instead of once: ${a}`); return s.replace(a, () => b); };
const page = read(join(APP, 'index.html')), short = read(join(ROOT, 'tools/look-inside/canvas-short.html')).trim();

rmSync(OUT, { recursive: true, force: true }); mkdirSync(join(OUT, 'js'), { recursive: true }); for (const f of ['data', 'img', 'style.css']) cpSync(join(APP, f), join(OUT, f), { recursive: true });
for (const f of readdirSync(join(APP, 'js'))) if (f !== 'models.js') cpSync(join(APP, 'js', f), join(OUT, 'js', f)); writeFileSync(join(OUT, 'index.html'), once(page, '<script src="js/models.js"></script>\n', ''));

let one = once(page, '<link rel="stylesheet" href="style.css">', `<style>\n${read(join(APP, 'style.css'))}</style>`);
one = once(one, '<meta charset="utf-8">\n', `<meta charset="utf-8">\n<base href="${SITE}">\n<script>console.error = console.warn.bind(console); // Canvas covers the page with a red box for every console.error, handled or not</script>\n`);
const scripts = [...one.matchAll(/<script src="(js\/\w+\.js)"><\/script>/g)]; for (const [tag, f] of scripts) { let s = read(join(APP, f)); if (f === 'js/main.js') s = s.replace(/^const HOMES = .*$/m, "const HOMES = {};                                                // a Canvas copy must not hold its own link"); if (/<\/script/i.test(s)) throw new Error(f + ' would end its own script'); new vm.Script(s, { filename: f }); one = once(one, tag, `<script>\n${s}</script>`); }
one = once(one, '</footer>\n', `</footer>\n<script type="application/json" id="short">${JSON.stringify(short).replaceAll('<', '\\u003c')}</script>\n`);
if (scripts.length !== 8) throw new Error('scripts: ' + scripts.length); if (/gemini\.google\.com\/share|share\.gemini/.test(one)) throw new Error('a Canvas copy must not hold a share link'); if (short.length > 19000 || /^\s*(\* |#|\d+\. )/m.test(short)) throw new Error('the short page would not survive a message box');
writeFileSync(join(APP, 'canvas.html'), one); console.log(`out/look-inside: ${readdirSync(OUT, { recursive: true }).length} files; canvas.html: ${one.length} characters; to paste: ${short.length}`);
