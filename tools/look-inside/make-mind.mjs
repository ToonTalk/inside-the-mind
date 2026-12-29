// The first tiny mind that the page shows, trained by the page's own code:  node tools/look-inside/make-mind.mjs   ->  look-inside/data/mind.json
import { createRequire } from 'node:module'; import { writeFileSync } from 'node:fs';
const Mind = createRequire(import.meta.url)('../../look-inside/js/mind.js'), net = Mind.make(31); while (net.step < 400) Mind.practice(net);
writeFileSync(new URL('../../look-inside/data/mind.json', import.meta.url), JSON.stringify(Mind.pack(net)));
const T = Mind.FACTS.filter(f => f.told), S = Mind.FACTS.filter(f => !f.told), back = Mind.unpack(JSON.parse(JSON.stringify(Mind.pack(net)))); console.log(`${Mind.COUNT} numbers; told ${Mind.score(back, T)} of ${T.length}, never told ${Mind.score(back, S)} of ${S.length}`);
