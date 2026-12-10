// Google Analytics, for visitors who allow it. Nothing loads until then.
{
  const box = document.getElementById('consent');
  const load = () => {
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { dataLayer.push(arguments); };
    gtag('js', new Date());
    dataLayer.push({ 'gtm.start': Date.now(), event: 'gtm.js' });
    const s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtm.js?id=GTM-M8SDJ94H';
    document.head.append(s);
  };

  // A browser that sends Global Privacy Control has already said no.
  const before = localStorage.getItem('analytics');
  if (before === 'yes') load();
  else if (before !== 'no') box.hidden = !!navigator.globalPrivacyControl;

  box.addEventListener('click', e => {
    const choice = e.target.dataset.choice;
    if (!choice) return;
    box.hidden = true;
    localStorage.setItem('analytics', choice);
    if (choice === 'yes' && !window.gtag) load();
    if (choice === 'no' && window.gtag) {
      for (const [name] of document.cookie.split('; ').map(c => c.split('=')))
        if (name.startsWith('_ga')) document.cookie = `${name}=; max-age=0; path=/; domain=.${location.hostname}`;
      location.reload();
    }
  });
  document.querySelectorAll('[data-consent]').forEach(b => b.addEventListener('click', () => (box.hidden = false)));
}
