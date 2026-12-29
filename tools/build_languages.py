#!/usr/bin/env python3
"""Builds the translated pages (de/, es/, ...) from index.html and windows.html.

Edit the English pages, then run:  python3 tools/build_languages.py
It stops and lists any English text that has no translation yet in i18n/strings.json.

- i18n/strings.json holds every phrase as {"en": ..., "de": ..., ...}. Links and bold are <0>...</0>, <1>...</1>.
- {mac} and {win} stand for the version numbers in version.json, so a new release needs no new translations.
  Translated pages also read version.json when they open (lang.js), so their downloads never go out of date.
- i18n/prices.json holds the monthly prices, {standard} and {multi} in the phrases. To change them everywhere on the site:
  python3 tools/build_languages.py --prices 3.50 4.20   (then change the date in terms.html, and Stripe and the checkout text)
- sitemap.xml is written too, so new pages belong in PAGES or LEGAL.
- privacy.html and terms.html stay in English. ?lang=de on them adds a translated line saying so (lang.js).
"""
import html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://macbricker.co.uk/'
# folder: (lang tag, short code in the menu, own name)
LANGS = {
    '': ('en', 'EN', 'English'), 'de': ('de', 'DE', 'Deutsch'), 'es': ('es', 'ES', 'Español'),
    'fr': ('fr', 'FR', 'Français'), 'it': ('it', 'IT', 'Italiano'), 'pl': ('pl', 'PL', 'Polski'),
    'pt-br': ('pt-BR', 'PT', 'Português (Brasil)'), 'zh': ('zh-Hans', '中文', '简体中文'),
}
PAGES = ['index.html', 'windows.html']
LEGAL = ['privacy.html', 'terms.html']
INLINE = {'a', 'b', 'br', 'code', 'i', 'span'}
ATTRS = {'alt', 'aria-label', 'placeholder', 'data-send'}
METAS = {'description', 'og:title', 'og:description', 'og:image:alt', 'twitter:title', 'twitter:description', 'twitter:image:alt'}
TOKEN = re.compile(r'(<!--.*?-->|<(script|style|svg)\b.*?</\2>|<[^>]+>)', re.S)

release = json.loads((ROOT / 'version.json').read_text())
MAC, WIN = release['version'], release['windows']['version']
PRICES = json.loads((ROOT / 'i18n/prices.json').read_text())


def set_prices(standard, multi):
    """Swap both prices on the English pages and in prices.json. The build then does the other languages."""
    new = {'standard': '£' + standard, 'multi': '£' + multi}
    if not all(re.fullmatch(r'£\d+\.\d\d', v) for v in new.values()):
        sys.exit('Prices look like 3.50 4.20')
    swap = {PRICES[k]: new[k] for k in PRICES}
    for page in ['index.html', 'terms.html']:
        path = ROOT / page
        path.write_text(re.sub(r'£\d+\.\d\d', lambda m: swap.get(m[0], m[0]), path.read_text()))
    PRICES.update(new)
    (ROOT / 'i18n/prices.json').write_text(json.dumps(PRICES, ensure_ascii=False, indent=1) + '\n')


def to_key(text):
    """English text as it is stored in strings.json: one line, plain characters, versions as placeholders."""
    text = re.sub(r'\s+', ' ', html.unescape(text)).strip()
    for version, name in ((WIN, '{win}'), (MAC, '{mac}')):
        text = re.sub(r'(?<![\d.£$])' + re.escape(version) + r'(?![\d]|\.\d)', name, text)
    for name, price in PRICES.items():
        text = re.sub(re.escape(price) + r'(?!\d)', '{' + name + '}', text)
    return text


def from_key(text):
    for name, value in {'mac': MAC, 'win': WIN, **PRICES}.items():
        text = text.replace('{' + name + '}', value)
    return text


def escape(text):
    return text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def translate_run(run, look):
    """Translate one run of text and inline tags, e.g. ['Read the ', '<a ...>', 'policy', '</a>', '.']."""
    lead, trail = [], []
    is_tag = lambda t: t.startswith('<')
    # Peel whitespace, and tags that wrap the whole run.
    while run:
        if not is_tag(run[0]) and not run[0].strip():
            lead.append(run.pop(0))
        elif not is_tag(run[-1]) and not run[-1].strip():
            trail.insert(0, run.pop())
        elif is_tag(run[0]) and not run[0].startswith(('</', '<br')) and closes(run) == len(run) - 1:
            lead.append(run.pop(0)); trail.insert(0, run.pop())
        elif is_tag(run[0]) and (run[0].startswith('</') or closes(run) is None and not run[0].startswith('<br')):
            lead.append(run.pop(0))
        elif is_tag(run[-1]) and (not run[-1].startswith(('</', '<br')) or
                                  run[-1].startswith('</') and balance(run) < 0):
            trail.insert(0, run.pop())
        else:
            break
    if not run:
        return lead + trail
    first, last = run[0], run[-1]
    if not is_tag(first):
        lead.append(first[:len(first) - len(first.lstrip())])
    if not is_tag(last):
        trail.insert(0, last[len(last.rstrip()):])
    tags, stack, text = {}, [], ''
    for t in run:
        if not is_tag(t):
            text += html.unescape(t)
        elif t.startswith('</'):
            n = stack.pop(); tags[f'</{n}>'] = t; text += f'</{n}>'
        else:
            n = len([k for k in tags if not k.startswith('</')]); tags[f'<{n}>'] = t; text += f'<{n}>'
            if not t.startswith('<br'):
                stack.append(n)
    if not re.search(r'[A-Za-z]', re.sub(r'<[^>]*>', '', text)):
        return lead + run + trail
    done = look(to_key(text))
    parts = re.split(r'(</?\d+>)', done)
    if sorted(p for p in parts if p in tags) != sorted(tags):
        sys.exit(f'Tags do not match the English in: {done}')
    return lead + [tags[p] if p in tags else escape(p) for p in parts] + trail


def balance(run):
    return sum(-1 if t.startswith('</') else 1 for t in run if t.startswith('<') and not t.startswith('<br'))


def closes(run):
    """Index of the tag that closes run[0]."""
    depth = 0
    for i, t in enumerate(run):
        if t.startswith('</'):
            depth -= 1
        elif t.startswith('<') and not t.startswith('<br'):
            depth += 1
        if depth == 0:
            return i
    return None


def translate_tag(tag, look):
    def attr(m):
        return f'{m[1]}="{escape(look(to_key(m[2]))).replace(chr(34), "&quot;")}"' if re.search('[A-Za-z]', m[2]) else m[0]
    if tag.startswith('<meta'):
        name = re.search(r'(?:name|property)="([^"]*)"', tag)
        return re.sub(r'(content)="([^"]*)"', attr, tag) if name and name[1] in METAS else tag
    return re.sub(r'(?<=\s)(%s)="([^"]*)"' % '|'.join(ATTRS), attr, tag)


def translate(page, look):
    out, run = [], []
    body = page.index('<html')
    for t in TOKEN.split(page[body:])[0::1]:
        if t is None or t in ('script', 'style', 'svg'):
            continue
        name = re.match(r'</?([a-z0-9]+)', t)
        if t.startswith('<') and not (name and name[1] in INLINE):
            out += translate_run(run, look); run = []
            out.append(t if t.startswith(('<!--', '<script', '<style', '<svg')) else translate_tag(t, look))
        else:
            run.append(translate_tag(t, look) if t.startswith('<') else t)
    return page[:body] + ''.join(out + translate_run(run, look))


def address(folder, page):
    return SITE + (folder + '/' if folder else '') + ('' if page == 'index.html' else page)


def head(folder, page):
    links = [f'<link rel="canonical" href="{address(folder, page)}">']
    if page in LEGAL:
        return links[0]
    links += [f'<link rel="alternate" hreflang="{tag}" href="{address(f, page)}">' for f, (tag, _, _) in LANGS.items()]
    return '\n'.join(links + [f'<link rel="alternate" hreflang="x-default" href="{address("", page)}">'])


def sitemap():
    """Every public page, with its other languages. robots.txt points search engines here."""
    urls = []
    for page in PAGES:
        others = ''.join(f'\n    <xhtml:link rel="alternate" hreflang="{tag}" href="{address(f, page)}"/>'
                         for f, tag in [(f, v[0]) for f, v in LANGS.items()] + [('', 'x-default')])
        urls += [f'  <url>\n    <loc>{address(folder, page)}</loc>{others}\n  </url>' for folder in LANGS]
    urls += [f'  <url>\n    <loc>{address("", page)}</loc>\n  </url>' for page in LEGAL]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!-- Built by tools/build_languages.py -->\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + '\n'.join(urls) + '\n</urlset>\n')


def menu(folder, page):
    code, own = LANGS[folder][1:]
    items = []
    for f, (tag, _, name) in LANGS.items():
        if page in LEGAL:
            href = page + (f'?lang={f}' if f else '')
        else:
            href = address(f, page).replace(SITE, '/')
        here = ' aria-current="true"' if f == folder else ''
        items.append(f'<li><a href="{href}" lang="{tag}" hreflang="{tag if page not in LEGAL else "en"}"{here}>{name}</a></li>')
    globe = ('<svg viewBox="0 0 16 16" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.2" aria-hidden="true">'
             '<circle cx="8" cy="8" r="6.4"/><ellipse cx="8" cy="8" rx="2.8" ry="6.4"/><path d="M1.6 8h12.8"/></svg>')
    return (f'<details class="lang"><summary aria-label="Language: {own}">{globe}<span class="code">{code}</span></summary>\n'
            f'<ul>{"".join(items)}</ul></details>')


def fill(page_text, marker, content):
    new, n = re.subn(rf'(<!-- languages: {marker} -->\n).*?([ ]*<!-- /languages -->)', lambda m: m[1] + content + '\n' + m[2], page_text, flags=re.S)
    if n != 1:
        sys.exit(f'Expected one "languages: {marker}" marker')
    return new


def main():
    listing = '--list' in sys.argv
    if '--prices' in sys.argv:
        at = sys.argv.index('--prices')
        set_prices(*sys.argv[at + 1:at + 3])
    table = {} if listing else {row['en']: row for row in json.loads((ROOT / 'i18n/strings.json').read_text())}
    scripts = {} if listing else json.loads((ROOT / 'i18n/scripts.json').read_text())
    missing, seen = [], []
    built = {}
    for page in PAGES:
        source = fill((ROOT / page).read_text(), 'menu', '')  # an earlier build's menu isn't text to translate
        for folder, (tag, _, _) in LANGS.items():
            if not folder:
                continue

            def look(key):
                if key not in seen:
                    seen.append(key)
                text = table.get(key, {}).get(folder)
                if text is None and (folder, key) not in missing:
                    missing.append((folder, key))
                return from_key(text if text is not None else key)

            text = translate(source, look)
            text = fill(fill(text, 'head', head(folder, page)), 'menu', menu(folder, page))
            text = text.replace('<html lang="en">', f'<html lang="{tag}">')
            # The script phrases: same keys as the English, or it stops.
            m = re.search(r'(<script id="strings">.*?const T = )(\{.*?\})(;\n</script>)', text, re.S)
            english = json.loads(m[2])
            words = {k: scripts.get(folder, {}).get(k) for k in english}
            for k, v in words.items():
                if v is None or isinstance(v, dict) and {a: set(b) for a, b in v.items()} != {a: set(b) for a, b in english[k].items()}:
                    missing.append((folder, 'scripts.json: ' + k))
            text = text[:m.start()] + m[1] + json.dumps(words, ensure_ascii=False) + m[3] + text[m.end():]
            # Addresses: shared files from the top of the site, legal pages with the language, links to share in the language.
            text = re.sub(r'((?:href|src|srcset|poster)="|, )(img/|downloads/|send-link|lang\.)', r'\1/\2', text)
            text = re.sub(r"(')(img/)", r'\1/\2', text)
            text = re.sub(r'href="(privacy|terms)\.html"', rf'href="/\1.html?lang={folder}"', text)
            text = re.sub(r'(data-url|property="og:url" content)="' + re.escape(SITE), rf'\1="{SITE}{folder}/', text)
            built[f'{folder}/{page}'] = text.replace('<!DOCTYPE html>', f'<!DOCTYPE html>\n<!-- Built from /{page} by tools/build_languages.py. Edit that and i18n/, not this. -->', 1)
    if listing:
        print(json.dumps(seen, ensure_ascii=False, indent=0)); return
    if missing:
        print('Not translated yet, nothing was changed:')
        for folder, key in missing:
            print(f'  {folder}: {key}')
        sys.exit(1)
    unused = [k for k in table if k not in seen]
    if unused:
        print('No longer used (safe to delete from i18n/strings.json):', *unused, sep='\n  ')
    for page in PAGES + LEGAL:
        text = (ROOT / page).read_text()
        text = fill(text, 'head', head('', page))
        built[page] = fill(text, 'menu', menu('', page))
    built['sitemap.xml'] = sitemap()
    for name, text in built.items():
        path = ROOT / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(text)
    print(f'Built {len(built) - 1} pages and sitemap.xml, MacBricker {MAC}, PCBricker {WIN}.')


main()
