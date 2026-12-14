// Serves dist/ under a sub-folder (as itch.io does) and checks the build opens offline:
// every request must stay on this server and the cover must appear.
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname, join, normalize } from 'node:path';
import { chromium } from '@playwright/test';

const root = join(process.cwd(), 'dist');
const prefix = '/html/12345/';
const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.ttf': 'font/ttf', '.ogg': 'audio/ogg', '.txt': 'text/plain' };

const server = createServer(async (req, res) => {
  const url = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  if (!url.startsWith(prefix)) { res.writeHead(404).end(); return; }
  const file = normalize(join(root, url.slice(prefix.length) || 'index.html'));
  try {
    res.writeHead(200, { 'content-type': types[extname(file)] ?? 'application/octet-stream' }).end(await readFile(file));
  } catch { res.writeHead(404).end(); }
});
await new Promise(r => server.listen(5190, r));

const browser = await chromium.launch();
const page = await browser.newPage();
const outside = [], failed = [];
page.on('request', r => { if (!r.url().startsWith('http://localhost:5190/')) outside.push(r.url()); });
page.on('response', r => { if (r.status() >= 400 && !r.url().endsWith('.ogg')) failed.push(`${r.status()} ${r.url()}`); });
await page.goto(`http://localhost:5190${prefix}index.html`);
await page.getByRole('button', { name: 'Començar' }).waitFor();
const fontOk = await page.evaluate(async () => { await document.fonts.ready; return document.fonts.check('16px "Pixelify Sans"'); });
await browser.close();
server.close();

const problems = [...outside.map(u => `external request: ${u}`), ...failed.map(f => `failed: ${f}`), ...(fontOk ? [] : ['font not loaded'])];
if (problems.length) { console.error(problems.join('\n')); process.exit(1); }
console.log('static build OK under', prefix);
