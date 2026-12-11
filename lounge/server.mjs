// 談話室の試作を PC の中だけで配るための小さなサーバー。
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const PORT = 8788;
const FILES = { '/': 'index.html', '/index.html': 'index.html', '/cast.js': 'cast.js', '/lounge.js': 'lounge.js' };

http.createServer((req, res) => {
  const file = FILES[new URL(req.url, 'http://x').pathname];
  if (!file) { res.writeHead(404); return res.end(); }
  const type = file.endsWith('.js') ? 'text/javascript' : 'text/html';
  res.writeHead(200, { 'content-type': `${type}; charset=utf-8`, 'cache-control': 'no-store' });
  res.end(fs.readFileSync(path.join(ROOT, file)));
}).listen(PORT, '127.0.0.1', () => console.log(`談話室: http://localhost:${PORT}`));
