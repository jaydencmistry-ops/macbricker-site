// The apps run on a Mac or a PC, so on a phone or tablet a download goes nowhere useful.
// There, download buttons marked data-send share the page's link instead (AirDrop, Messages, email...).
// Without JavaScript they stay ordinary downloads.
(() => {
  const ua = navigator.userAgent;
  // iPads say they're a Mac, but no Mac has a touchscreen.
  const handheld = /iPhone|iPad|iPod|Android/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  if (!handheld) return;
  document.querySelectorAll('.send-note').forEach(n => { n.hidden = false; });
  document.querySelectorAll('a[data-send]').forEach(a => {
    const url = a.dataset.url, label = a.dataset.send;
    a.href = url;
    a.removeAttribute('download');
    a.textContent = label;
    a.setAttribute('role', 'button');
    a.setAttribute('aria-live', 'polite');
    let timer;
    const say = text => {
      a.textContent = text;
      clearTimeout(timer);
      timer = setTimeout(() => { a.textContent = label; }, 2500);
    };
    a.addEventListener('click', async e => {
      e.preventDefault();
      if (navigator.share) {
        try { return await navigator.share({ url }); }
        catch (err) { if (err.name === 'AbortError') return; } // they closed the share sheet
      }
      try { await navigator.clipboard.writeText(url); say('Link copied'); }
      catch { location.href = 'mailto:?body=' + encodeURIComponent(url); }
    });
  });
})();
