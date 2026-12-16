// Light, until someone picks dark. The one in use has the tick in its list.
// testpilot.ci and cloud.testpilot.ci keep the choice in one cookie, so it
// goes along from one to the other.
const root = document.documentElement;
const home = location.hostname.endsWith('testpilot.ci') ? '; domain=testpilot.ci; secure' : '';
const keep = to => { document.cookie = `theme=${to}; max-age=31536000; path=/; samesite=lax${home}`; };
const mode = to => {
  root.dataset.theme = to;
  document.querySelectorAll('[data-mode]').forEach(b => b.toggleAttribute('aria-current', b.dataset.mode === to));
};
let theme = (document.cookie.match(/(?:^|; )theme=(light|dark)/) || [])[1];
// Someone who picked dark before there was a cookie keeps it.
if (!theme && localStorage.theme === 'dark') keep(theme = 'dark');
root.dataset.theme = theme || 'light';
document.addEventListener('DOMContentLoaded', () => mode(root.dataset.theme));
document.addEventListener('click', e => {
  const b = e.target.closest('[data-mode]');
  if (!b) return;
  keep(b.dataset.mode);
  mode(b.dataset.mode);
  b.closest('details').open = false;
});
