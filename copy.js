// Close the phone menu once a link in it is picked.
{
  const menu = document.getElementById('menu');
  menu.addEventListener('click', e => e.target.closest('a') && menu.matches(':popover-open') && menu.hidePopover());
}

// Links to other sites open in a new tab. The rest of testpilot.ci is not
// another site.
for (const a of document.links) if (a.protocol.startsWith('http') && a.host !== location.host && !a.host.endsWith('.testpilot.ci')) a.target = '_blank';

// Copy buttons on code blocks.
{
  document.addEventListener('click', async e => {
    const b = e.target.closest('.copy');
    if (!b) return;
    b.dataset.label ??= b.textContent;
    try {
      await navigator.clipboard.writeText(b.dataset.copy ?? b.closest('.code').querySelector('pre').innerText.trimEnd());
      b.textContent = '✓';
    } catch {
      b.textContent = '✕';
    }
    setTimeout(() => (b.textContent = b.dataset.label), 1600);
  });
}

// A long list loses its fade at its end.
for (const list of document.querySelectorAll('.runs')) {
  list.addEventListener('scroll', () => list.classList.toggle('end', list.scrollTop + list.clientHeight > list.scrollHeight - 4));
}

// The language and version menus close when you press Escape or click elsewhere.
// A list loses its fade once its end is reached.
document.querySelectorAll('.pick').forEach(p => {
  const list = p.querySelector('nav');
  const fade = () => list.parentElement.classList.toggle('end', list.scrollTop + list.clientHeight > list.scrollHeight - 4);
  p.addEventListener('toggle', fade);
  list.addEventListener('scroll', fade);
  document.addEventListener('click', e => p.contains(e.target) || (p.open = false));
  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape' || !p.open) return;
    p.open = false;
    p.querySelector('summary').focus();
  });
});
