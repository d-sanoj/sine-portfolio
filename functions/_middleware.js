// Cloudflare Pages Function: a visitor who asks to save data gets the plain page at the main address.
//
// Phones get the sine page like everyone else: its finished letters are vector paths the browser keeps sharp, and the canvas
// only draws what is moving, so it is light enough for them. A browser that sends "Save-Data: on" (data saver or lite mode) is
// sent the plain page (boring/index.html) instead, under the same address, so a shared link to sanoj.dev works for everyone.
// Every other request, and every other address (data, scripts, fonts, /boring/, /blog/), is passed on untouched. It only runs
// for "/" (see _routes.json, which dist/ gets from scripts/lib/dist.js), so it stays far below the free plan's limit.
export async function onRequest({ request, env, next }) {
  if (request.method !== 'GET' && request.method !== 'HEAD') return next();
  const lite = (request.headers.get('Save-Data') || '').toLowerCase() === 'on';
  const res = lite ? await env.ASSETS.fetch(new URL('/boring/', request.url)) : await next();
  const out = new Response(res.body, res);
  out.headers.set('Vary', 'Save-Data'); // the answer depends on that header, so caches must keep the two apart
  return out;
}
