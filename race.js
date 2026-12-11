// Two bars race, with clocks that run, and it ends when the first one is
// done. They race once, when you first see them.
{
  const race = document.querySelector('.race');
  const clocks = [...race.querySelectorAll('.lane b')];
  const done = clocks.map(e => e.textContent);
  const show = t => {
    const s = Math.floor(t * 177);
    race.style.setProperty('--t', t);
    for (const e of clocks) e.textContent = Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0');
  };
  const go = () => {
    let start;
    const step = now => {
      const t = Math.min((now - (start ??= now)) / 2000, 1);
      // They start fast and land gently, both alike, so neither gains by it.
      show(1 - (1 - t) ** 1.7);
      if (t < 1) return requestAnimationFrame(step);
      clocks.forEach((e, i) => (e.textContent = done[i]));
      race.classList.add('won');
    };
    requestAnimationFrame(step);
  };
  if (!matchMedia('(prefers-reduced-motion:reduce)').matches) {
    race.classList.remove('won');
    show(0);
    new IntersectionObserver((e, watch) => {
      if (!e[0].isIntersecting) return;
      watch.disconnect();
      setTimeout(go, 300); // when the bars have faded in
    }, {threshold: .6}).observe(race);
  }
}
