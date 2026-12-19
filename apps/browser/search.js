'use strict';
const engines = new Map([
  ['DuckDuckGo','https://duckduckgo.com/'],
  ['Google','https://www.google.com/search'],
  ['Brave','https://search.brave.com/search'],
  ['Bing','https://www.bing.com/search']
]);
function destination(input, provider) {
  const text = input.trim();
  if (!text || /[\u0000-\u001f]/.test(text)) throw Error('Enter a search or web address.');
  const explicit = /^https?:\/\//i.test(text);
  const domain = /^(?:localhost|(?:[\p{L}\p{M}\d-]+\.)+[\p{L}\p{M}\d-]+)(?::\d+)?(?:[/?#]\S*)?$/u.test(text);
  if (explicit || domain) {
    const url = new URL(explicit ? text : 'https://' + text);
    if (url.username || url.password || /\s/.test(text)) throw Error('Use a web address without credentials or spaces.');
    return url.href;
  }
  if (/^(?:javascript|data|file|about|blob|ftp|chrome|resource):/i.test(text) || /^[a-z]+:\/\//i.test(text)) throw Error('Only HTTP and HTTPS links are supported.');
  const target = new URL(engines.get(provider));
  target.searchParams.set('q',text);
  return target.href;
}
if (typeof document === 'undefined') module.exports = destination;
else {
  const engine = document.querySelector('#engine');
  try {
    const saved = localStorage.getItem('provider');
    if (engines.has(saved)) engine.value = saved;
  } catch {}
  engine.onchange = () => { try { localStorage.setItem('provider',engine.value); } catch {} };
  document.querySelector('form').onsubmit = event => {
    event.preventDefault();
    try { location.assign(destination(document.querySelector('#q').value,engine.value)); }
    catch (error) { document.querySelector('#message').textContent = error.message; }
  };
}
