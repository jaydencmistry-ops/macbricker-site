// The language menu, on every page. The language is part of the address (/de/, or ?lang=de on the terms and privacy
// pages, which are in English only), so nothing is stored in the browser.
(() => {
  const menu = document.querySelector('details.lang');
  if (menu) {
    document.addEventListener('click', e => { if (!menu.contains(e.target)) menu.open = false; });
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && menu.open) { menu.open = false; menu.querySelector('summary').focus(); }
    });
    menu.addEventListener('focusout', e => { if (e.relatedTarget && !menu.contains(e.relatedTarget)) menu.open = false; });
    // Stay at the same part of the page.
    menu.addEventListener('click', e => { const a = e.target.closest('a'); if (a) a.hash = location.hash; });
  }

  // englishOnly: on the terms and privacy pages. back: their link to the site. app: on the translated home pages until
  // the Mac app has these languages (3.21).
  const WORDS = {
    'de': { tag: 'de', englishOnly: 'Diese Seite gibt es vorerst nur auf Englisch.', back: 'Zurück zur Website', app: 'Die App selbst gibt es vorerst nur auf Englisch.' },
    'es': { tag: 'es', englishOnly: 'Por ahora, esta página solo está disponible en inglés.', back: 'Volver al sitio', app: 'Por ahora, la app solo está en inglés.' },
    'fr': { tag: 'fr', englishOnly: 'Pour l’instant, cette page n’est disponible qu’en anglais.', back: 'Retour au site', app: 'Pour l’instant, l’app n’est disponible qu’en anglais.' },
    'it': { tag: 'it', englishOnly: 'Per ora questa pagina è disponibile solo in inglese.', back: 'Torna al sito', app: 'Per ora l’app è disponibile solo in inglese.' },
    'pl': { tag: 'pl', englishOnly: 'Na razie ta strona jest dostępna tylko po angielsku.', back: 'Wróć do strony', app: 'Na razie sama aplikacja jest dostępna tylko po angielsku.' },
    'pt-br': { tag: 'pt-BR', englishOnly: 'Por enquanto, esta página está disponível apenas em inglês.', back: 'Voltar ao site', app: 'Por enquanto, o app está disponível apenas em inglês.' },
    'zh': { tag: 'zh-Hans', englishOnly: '本页面目前仅提供英文版。', back: '返回网站', app: '应用本身目前仅有英文版。' }
  };

  // Terms and privacy, opened from a translated page.
  const doc = document.querySelector('main.doc');
  if (doc) {
    const code = new URLSearchParams(location.search).get('lang');
    if (!Object.hasOwn(WORDS, code || '')) return;
    const words = WORDS[code];
    const note = document.createElement('p');
    note.className = 'english-only'; note.lang = words.tag; note.textContent = words.englishOnly;
    doc.prepend(note);
    document.querySelectorAll('a[href="./"]').forEach(a => { a.href = '/' + code + '/'; });
    document.querySelectorAll('a[href^="privacy.html"], a[href^="terms.html"]').forEach(a => { if (!a.closest('.lang')) a.search = '?lang=' + code; });
    const back = document.querySelector('.back');
    back.lang = words.tag; back.textContent = '← ' + words.back;
    menu.querySelectorAll('a').forEach(a => {
      const here = new URL(a.href).searchParams.get('lang') === code;
      if (here) { a.setAttribute('aria-current', 'true'); menu.querySelector('.code').textContent = code === 'zh' ? '中文' : code.slice(0, 2).toUpperCase(); }
      else a.removeAttribute('aria-current');
    });
    return;
  }

  // Translated pages: if a newer version is out than when they were built, point at it.
  const folder = location.pathname.split('/')[1];
  if (!Object.hasOwn(WORDS, folder)) return;
  const newer = (a, b) => { // part by part, as the apps compare them: 3.21 is newer than 3.3
    const x = a.split('.').map(Number), y = b.split('.').map(Number);
    for (let i = 0; i < Math.max(x.length, y.length); i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) > (y[i] || 0);
    return false;
  };
  const update = (file, latest) => {
    const link = document.querySelector('a[href*="/downloads/' + file + '-"]');
    const old = link && (link.getAttribute('href').match(/-(\d+(?:\.\d+)+)/) || [])[1];
    if (!old || !/^\d+(\.\d+)+$/.test(latest.version) || !newer(latest.version, old)) return;
    document.querySelectorAll('a[href*="/downloads/' + file + '-' + old + '"]').forEach(a => {
      a.setAttribute('href', a.getAttribute('href').replace(file + '-' + old, file + '-' + latest.version));
    });
    const version = new RegExp('(^|[^\\d.£$])' + old.replace(/\./g, '\\.') + '(?!\\d|\\.\\d)', 'g');
    const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, n => /^(SCRIPT|STYLE)$/.test(n.parentNode.nodeName) ? 2 : 1);
    while (walk.nextNode()) {
      const n = walk.currentNode;
      if (n.data.includes(old)) n.data = n.data.replace(version, '$1' + latest.version);
      if (latest.sha256 && /^\s*[0-9a-f]{64}\s*$/.test(n.data)) n.data = latest.sha256;
    }
    document.querySelectorAll('input[name="version"]').forEach(i => { if (i.defaultValue === old) i.defaultValue = latest.version; });
  };
  fetch('/version.json', { cache: 'no-cache' }).then(r => r.json()).then(v => {
    update('MacBricker', v);
    update('PCBricker', v.windows);
    const fine = document.querySelector('.hero .fine');
    if (fine && document.getElementById('install') && document.getElementById('reviews') && newer('3.21', v.version)) {
      const p = document.createElement('p');
      p.className = 'fine'; p.textContent = WORDS[folder].app;
      fine.after(p);
    }
  }).catch(() => {}); // offline, or no version file: the page's own links still work
})();
