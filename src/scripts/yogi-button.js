// The "Ask Yogi" button on every page except the account page, where it would cover the form. The chat itself is loaded only when someone opens it.
import { ICON } from './yogi-icon.js';
if (!document.getElementById('yogi') && !document.getElementById('acc')) {
  const b = Object.assign(document.createElement('button'), { className: 'askyogi', type: 'button', innerHTML: ICON + '<span>Ask Yogi</span>' }); b.setAttribute('aria-expanded', 'false'); b.setAttribute('aria-haspopup', 'dialog');
  let p; b.addEventListener('click', async () => { p ??= import('./yogi.js').then((m) => m.panel(b)); (await p).open(); }); document.body.append(b);
}
