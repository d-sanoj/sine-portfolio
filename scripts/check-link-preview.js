// Checks the link preview: both home pages carry the Open Graph tags, and the
// preview image they point at is really in the built site at the right size.
// This is the check that would have caught the empty WhatsApp card: the tags
// were live, but og:image pointed at a file that was not deployed yet, so the
// card showed the title and description with no image.
//   node scripts/check-link-preview.js [dist-dir]
import fs from 'node:fs';
import path from 'node:path';

let failed = 0;
const ok = (name) => console.log('ok  ' + name);
const bad = (name, err) => { failed++; console.error('FAIL  ' + name + '\n' + (err && err.stack || err)); };

const dist = process.argv[2] || 'dist';
const IMAGE_URL = 'https://sanoj.dev/assets/og-home.jpg';
const IMAGE_PATH = 'assets/og-home.jpg';
const MAX_BYTES = 300 * 1024;

// The exact title and description the preview must show. The word "portfolio"
// is banned from both by the site owner, so the check enforces that too.
const EXPECTED = {
  title: 'Sanoj \u2022 AI Engineer',
  description: 'Personal website and blog \u2014 drawn entirely in sine waves.',
};

const PAGES = [
  { file: 'index.html', url: 'https://sanoj.dev/' },
  { file: path.join('boring', 'index.html'), url: 'https://sanoj.dev/boring/' },
];

function tag(html, name) {
  const m = html.match(new RegExp(`<meta\\s+(?:property="${name}"|name="${name}")\\s+content="([^"]*)"`, 'i'))
    || html.match(new RegExp(`<meta\\s+content="([^"]*)"\\s+(?:property="${name}"|name="${name}")`, 'i'));
  return m ? m[1] : null;
}

function checkPage(page) {
  const file = path.join(dist, page.file);
  let html;
  try {
    html = fs.readFileSync(file, 'utf8');
  } catch (e) {
    bad(page.file + ' exists', e);
    return;
  }
  ok(page.file + ' exists');
  const expect = (name, value) => {
    const got = tag(html, name);
    if (got === null) throw new Error(`missing <meta> ${name}`);
    if (value !== undefined && got !== value) throw new Error(`${name} is ${JSON.stringify(got)}, expected ${JSON.stringify(value)}`);
    if (got.trim() === '') throw new Error(`${name} is empty`);
  };
  const checks = [
    ['theme-color', '#181818'],
    ['og:title', EXPECTED.title],
    ['og:description', EXPECTED.description],
    ['og:type', 'website'],
    ['og:url', page.url],
    ['og:image', IMAGE_URL],
    ['og:image:width', '1200'],
    ['og:image:height', '630'],
    ['og:image:alt', undefined],
    ['og:site_name', 'Sanoj'],
    ['twitter:card', 'summary_large_image'],
  ];
  for (const [name, value] of checks) {
    try {
      expect(name, value);
      ok(`${page.file} ${name}`);
    } catch (e) { bad(`${page.file} ${name}`, e); }
  }
  for (const name of ['og:title', 'og:description']) {
    try {
      const got = tag(html, name);
      if (got && /portfolio/i.test(got)) throw new Error(`${name} must not contain "portfolio": ${JSON.stringify(got)}`);
      ok(`${page.file} ${name} has no "portfolio"`);
    } catch (e) { bad(`${page.file} ${name} has no "portfolio"`, e); }
  }
}

// JPEG dimensions from the SOF marker: 0xFFD8, then segments until SOF0/SOF2,
// which holds precision (1 byte), height (2) and width (2).
function jpegSize(buf) {
  if (buf[0] !== 0xff || buf[1] !== 0xd8) throw new Error('not a JPEG (bad magic bytes)');
  let i = 2;
  while (i < buf.length - 1) {
    if (buf[i] !== 0xff) throw new Error('bad JPEG marker at offset ' + i);
    const marker = buf[i + 1];
    if (marker === 0xd8 || marker === 0x01 || (marker >= 0xd0 && marker <= 0xd7)) { i += 2; continue; }
    const len = buf.readUInt16BE(i + 2);
    if (marker === 0xc0 || marker === 0xc2) {
      return { height: buf.readUInt16BE(i + 5), width: buf.readUInt16BE(i + 7) };
    }
    i += 2 + len;
  }
  throw new Error('no SOF marker found');
}

try {
  const file = path.join(dist, IMAGE_PATH);
  const buf = fs.readFileSync(file);
  if (buf.length > MAX_BYTES) throw new Error(`${IMAGE_PATH} is ${buf.length} bytes, over the 300 KB WhatsApp limit`);
  const size = jpegSize(buf);
  if (size.width !== 1200 || size.height !== 630) throw new Error(`${IMAGE_PATH} is ${size.width}x${size.height}, expected 1200x630`);
  ok(`${IMAGE_PATH} is a ${size.width}x${size.height} JPEG, ${buf.length} bytes`);
} catch (e) { bad(IMAGE_PATH, e); }

for (const page of PAGES) checkPage(page);

process.exit(failed ? 1 : 0);
