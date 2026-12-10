// Close the phone menu once a link in it is picked.
{
  const menu = document.getElementById('menu');
  menu.addEventListener('click', e => e.target.closest('a') && menu.matches(':popover-open') && menu.hidePopover());
}

// Copy buttons on code blocks.
{
  document.addEventListener('click', async e => {
    const b = e.target.closest('.copy');
    if (!b) return;
    b.dataset.label ??= b.textContent;
    try {
      await navigator.clipboard.writeText(b.closest('.code').querySelector('pre').innerText);
      b.textContent = '✓';
    } catch {
      b.textContent = '✕';
    }
    setTimeout(() => (b.textContent = b.dataset.label), 1600);
  });
}
