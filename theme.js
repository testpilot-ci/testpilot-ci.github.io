// Light, until someone picks dark.
document.addEventListener('click', e => {
  if (!e.target.closest('.theme')) return;
  const root = document.documentElement;
  root.dataset.theme = localStorage.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
});
document.documentElement.dataset.theme = localStorage.theme || 'light';
