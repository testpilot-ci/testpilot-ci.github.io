// Close the phone menu once a link in it is picked.
{
  const menu = document.getElementById('menu');
  menu.addEventListener('click', e => e.target.closest('a') && menu.matches(':popover-open') && menu.hidePopover());
}

// The top bar knows how far down the page you are, and banks with your speed.
// It clears away over the sky at the end.
{
  const root = document.documentElement;
  const calm = matchMedia('(prefers-reduced-motion:reduce)');
  const sky = document.getElementById('day');
  let at = scrollY, speed = 0, moving = false;
  const fly = () => {
    const next = at + (scrollY - at) * .16;
    speed = speed * .8 + (next - at) * .2;
    at = next;
    moving = Math.abs(scrollY - at) > .3 || Math.abs(speed) > .05;
    const bank = moving && !calm.matches ? Math.max(-.9, Math.min(.9, speed * -.03)) : 0;
    root.style.setProperty('--bank', bank + 'deg');
    if (moving) requestAnimationFrame(fly);
  };
  const scrolled = () => {
    const day = sky?.getBoundingClientRect().top < 61;
    document.body.classList.toggle('day', day);
    document.body.classList.toggle('gone', scrollY > 12 && !day);
    root.style.setProperty('--far', scrollY / Math.max(1, root.scrollHeight - innerHeight));
    if (!moving) requestAnimationFrame(fly);
    moving = true;
  };
  addEventListener('scroll', scrolled, {passive: true});
  scrolled();
}

// Links to other sites open in a new tab.
for (const a of document.links) if (a.protocol.startsWith('http') && a.host !== location.host) a.target = '_blank';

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
