// The email address on the page copies itself instead of opening the mail app, so a visitor can paste it anywhere.
// A screen reader hears "Copied" from a polite live region, and the hint under the link turns into "copied" (see HintController,
// which listens for the 'sine:copied' event sent here).

// the live region exists from the start, so its first message is announced
const status = document.createElement('div');
status.id = 'sine-status';
status.setAttribute('role', 'status');
status.setAttribute('aria-live', 'polite');
status.style.cssText = 'position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0;';
document.body.appendChild(status);

export const isCopyLink = (href) => /^mailto:/i.test(href || '');

// the address a mailto: link names (without any ?subject=...)
export const addressOf = (href) => decodeURIComponent(href.replace(/^mailto:/i, '').split('?')[0]);

async function copyText(text) {
  try {
    if (navigator.clipboard && window.isSecureContext) { await navigator.clipboard.writeText(text); return true; }
  } catch (e) { /* fall through to the older way */ }
  // the older way: select the text in a hidden field and copy it
  const field = document.createElement('textarea');
  field.value = text;
  field.setAttribute('readonly', '');
  field.style.cssText = 'position:fixed;top:0;left:0;opacity:0;pointer-events:none;';
  document.body.appendChild(field);
  field.select();
  let ok = false;
  try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
  field.remove();
  return ok;
}

// copy the address of a mailto: link; if the browser lets nothing be copied, the mail app opens as before
export async function copyLink(href) {
  const address = addressOf(href);
  if (!(await copyText(address))) { window.location.href = href; return false; }
  status.textContent = '';
  setTimeout(() => { status.textContent = 'Copied ' + address; }, 30); // a change of text, so it is announced again on a second copy
  window.dispatchEvent(new CustomEvent('sine:copied', { detail: { href } }));
  return true;
}
