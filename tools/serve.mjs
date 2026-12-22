// serve.mjs <folder> <port>: a plain file server that answers byte ranges, as GitHub Pages does, so a video can be moved through
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const root = path.resolve(process.argv[2]), port = +process.argv[3], T = { '.html': 'text/html; charset=utf-8', '.mp4': 'video/mp4', '.vtt': 'text/vtt; charset=utf-8', '.jpg': 'image/jpeg' };
http.createServer((q, a) => {
  let f = path.join(root, decodeURIComponent(new URL(q.url, 'http://x').pathname)); if (!f.startsWith(root)) { a.writeHead(403).end(); return; }
  if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html');
  if (!fs.existsSync(f)) { a.writeHead(404).end('not found'); return; }
  const size = fs.statSync(f).size, h = { 'content-type': T[path.extname(f)] || 'application/octet-stream', 'accept-ranges': 'bytes', 'cache-control': 'no-store' }, m = /bytes=(\d+)-(\d*)/.exec(q.headers.range || '');
  if (m) { const s = +m[1], e = m[2] ? Math.min(+m[2], size - 1) : size - 1; a.writeHead(206, { ...h, 'content-range': `bytes ${s}-${e}/${size}`, 'content-length': e - s + 1 }); fs.createReadStream(f, { start: s, end: e }).pipe(a); }
  else { a.writeHead(200, { ...h, 'content-length': size }); fs.createReadStream(f).pipe(a); }
}).listen(port, '127.0.0.1', () => console.log('serving ' + root + ' on ' + port));
