// Light, until someone picks dark. The one in use has the tick in its list.
const root = document.documentElement;
const mode = to => {
  root.dataset.theme = localStorage.theme = to;
  document.querySelectorAll('[data-mode]').forEach(b => b.toggleAttribute('aria-current', b.dataset.mode === to));
};
root.dataset.theme = localStorage.theme || 'light';
document.addEventListener('DOMContentLoaded', () => mode(root.dataset.theme));
document.addEventListener('click', e => {
  const b = e.target.closest('[data-mode]');
  if (!b) return;
  mode(b.dataset.mode);
  b.closest('details').open = false;
});
