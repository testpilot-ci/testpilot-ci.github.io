// Light, until someone picks dark.
const root = document.documentElement;
root.dataset.theme = localStorage.theme || 'light';
document.addEventListener('change', e => {
  if (e.target.matches('.mode')) root.dataset.theme = localStorage.theme = e.target.value;
});
document.addEventListener('DOMContentLoaded', () => document.querySelector('.mode').value = root.dataset.theme);
