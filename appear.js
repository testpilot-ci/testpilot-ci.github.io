// What is below the first screen comes out of the dark as you reach it, one
// thing after another. The backgrounds stay where they are.
if (!matchMedia('(prefers-reduced-motion:reduce)').matches) {
  const things = [...document.querySelectorAll('.band .wrap > :not(.split, .loop, .grid3), :is(.split, .loop, .grid3) > *')];
  const watch = new IntersectionObserver(seen => {
    let n = 0;
    for (const {isIntersecting, target} of seen) if (isIntersecting) {
      watch.unobserve(target);
      target.style.transitionDelay = n++ * 80 + 'ms';
      target.classList.remove('dark');
      // Its own transitions come back once it is here.
      setTimeout(() => {
        target.classList.remove('appear');
        target.style.transitionDelay = '';
      }, 1000 + n * 80);
    }
  }, {rootMargin: '0px 0px -10% 0px'});
  for (const thing of things) if (thing.getBoundingClientRect().top > innerHeight) {
    thing.classList.add('appear', 'dark');
    watch.observe(thing);
  }
}
