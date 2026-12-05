// anti-slop — static documentation page on Workers Assets.
// Wraps every response for security headers and gates the draft-only status
// page from DRAFT_MODE. No injected banner, no client-side JS.
import { STATUS_HTML, NOT_FOUND_HTML, TECHNICAL_HTML } from './fragments.js';

const SECURITY = {
  'x-content-type-options': 'nosniff',
  'referrer-policy': 'strict-origin-when-cross-origin',
  'x-frame-options': 'DENY',
  'permissions-policy': 'camera=(), microphone=(), geolocation=()',
  'strict-transport-security': 'max-age=31536000; includeSubDomains',
  'content-security-policy':
    "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'none'; " +
    "font-src 'self'; connect-src 'none'; object-src 'none'; base-uri 'self'; " +
    "frame-ancestors 'none'; form-action 'none'",
};

function headersFrom(extra) {
  const h = new Headers(extra || {});
  for (const [k, v] of Object.entries(SECURITY)) h.set(k, v);
  return h;
}

function reply(body, status, extra) {
  return new Response(body, { status, headers: headersFrom(extra) });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = env.SITE_ORIGIN || url.origin;
    const draft = env.DRAFT_MODE === 'true' || env.DRAFT_MODE === true;

    if (url.pathname === '/_health') {
      return reply(JSON.stringify({ status: 'ok', service: 'anti-slop', draft_mode: draft }),
        200, { 'content-type': 'application/json; charset=utf-8' });
    }

    const isStatus = ['/status', '/status/', '/status.html'].includes(url.pathname);
    if (isStatus) {
      if (!draft) return reply(NOT_FOUND_HTML, 404, { 'content-type': 'text/html; charset=utf-8' });
      return reply(STATUS_HTML.replaceAll('__SITE_ORIGIN__', origin), 200,
        { 'content-type': 'text/html; charset=utf-8' });
    }

    const isTechnical = ['/technical', '/technical/', '/technical.html'].includes(url.pathname);
    if (isTechnical) {
      return reply(TECHNICAL_HTML.replaceAll('__SITE_ORIGIN__', origin), 200,
        { 'content-type': 'text/html; charset=utf-8' });
    }

    const upstream = await env.ASSETS.fetch(request);
    const headers = headersFrom(upstream.headers);

    if (request.method === 'HEAD' || [204, 205, 304].includes(upstream.status)) {
      return new Response(null, { status: upstream.status, headers });
    }
    if (upstream.status === 404) {
      return reply(NOT_FOUND_HTML, 404, { 'content-type': 'text/html; charset=utf-8' });
    }

    const ct = (headers.get('content-type') || '').toLowerCase();
    if (ct.startsWith('text/') || ct.startsWith('application/xml') || ct.startsWith('application/json')) {
      let body = await upstream.text();
      body = body.replaceAll('__SITE_ORIGIN__', origin);
      return new Response(body, { status: upstream.status, headers });
    }
    return new Response(upstream.body, { status: upstream.status, headers });
  },
};
