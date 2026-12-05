// Build-time assertions for the deployable directory. Run after sync.py.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const SITE = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const PUB = path.join(SITE, 'public');
const html = fs.readFileSync(path.join(PUB, 'index.html'), 'utf8');
const css = fs.readFileSync(path.join(PUB, 'styles.css'), 'utf8');
const errs = [];
const need = (c, m) => { if (!c) errs.push(m); };

need(html.includes('<title>'), 'missing <title>');
need(!html.includes('__DRAFT_BANNER__'), 'legacy truth-strip token still present');
need(!html.includes('truth-strip'), 'truth-strip class still present');
need(html.includes('__SITE_ORIGIN__'), 'origin token missing');
need((html.match(/data-pending="/g) || []).length === 3, 'expected exactly 3 data-pending placeholders');
for (const id of ['overview', 'install', 'example', 'reference', 'run', 'limits', 'status', 'sources']) {
  need(html.includes(`id="${id}"`), `missing section #${id}`);
}
need(!/<script\b/i.test(html), 'client-side script tag present');
need(!/\bstyle\s*=\s*["']/i.test(html), 'inline style attribute present (CSP violation)');
need(!/<(?:script|link|img|iframe|source)\b[^>]*\b(?:src|href)\s*=\s*["']https?:/i.test(html),
     'external runtime subresource');
need(!/url\(\s*["']?https?:/i.test(css), 'external CSS url()');
need(!/@import/i.test(css), 'CSS @import');

// The technical detail page is served from a generated Worker fragment.
const srcDir = path.join(SITE, 'src');
const tech = fs.readFileSync(path.join(srcDir, 'technical.html'), 'utf8');
need(tech.includes('In plain words'), 'technical page has no plain-words summary');
need(tech.indexOf('In plain words') < tech.indexOf('<h2'),
     'technical page must lead with the meaning');
need(tech.includes('__SITE_ORIGIN__/technical'), 'technical page canonical missing');
need((tech.match(/<pre\b/g) || []).length >= 2, 'technical page needs code blocks');
need(!/<script\b/i.test(tech), 'script tag on technical page');
need(!/\bstyle\s*=\s*["']/i.test(tech), 'inline style on technical page (CSP violation)');
need(!/<(?:script|link|img|iframe|source)\b[^>]*\b(?:src|href)\s*=\s*["']https?:/i.test(tech),
     'external runtime subresource on technical page');

// Only deployable files in public/. No source, no manifests, no node_modules.
const forbiddenExt = ['.js', '.mjs', '.py', '.json', '.jsonc', '.md', '.toml'];
for (const f of fs.readdirSync(PUB, { recursive: true })) {
  const p = path.join(PUB, f);
  if (!fs.statSync(p).isFile()) continue;
  const rel = String(f);
  need(!forbiddenExt.some((e) => rel.endsWith(e)), `non-deployable file in public/: ${rel}`);
  need(!rel.includes('node_modules'), 'node_modules leaked into public/');
}

// Every referenced local asset exists.
const refs = new Set();
for (const m of html.matchAll(/(?:src|href)\s*=\s*["'](\/[^"'#]+)/gi)) refs.add(m[1]);
for (const m of css.matchAll(/url\(\s*["']?(\/[^)"']+)/gi)) refs.add(m[1]);
const workerRoutes = new Set(['/status', '/_health', '/technical', '/technical/', '/technical.html']);
for (const r of refs) {
  need(workerRoutes.has(r) || fs.existsSync(path.join(PUB, r)), `missing local asset: ${r}`);
}

if (errs.length) {
  console.error('CHECK FAILED:\n - ' + errs.join('\n - '));
  process.exit(1);
}
console.log(JSON.stringify({ ok: true, public_files: fs.readdirSync(PUB, { recursive: true })
  .filter((f) => fs.statSync(path.join(PUB, f)).isFile()).length,
  local_assets: [...refs].sort(), placeholders: 3 }, null, 2));
