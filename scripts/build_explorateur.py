"""Builds explorateur/index.html, the French landing page, from the English one (Midnightsatellite/explorer, index.html).
1. Texts with a data-fr="..." translation (Updates, Shorts, kids section) are written in French.
2. Every other text is translated with scripts/explorateur-fr.json (English → French). A text missing from it stays in
   English and is listed when the script runs: add it to the JSON.
Run: python3 scripts/build_explorateur.py path/to/explorer/index.html   (the 'french-pages' GitHub Action runs it daily)."""
import re, sys, json, html, pathlib

here = pathlib.Path(__file__).resolve().parent
src = pathlib.Path(sys.argv[1]).read_text(encoding='utf-8')
T = json.loads((here / 'explorateur-fr.json').read_text(encoding='utf-8'))
out = here.parent / 'explorateur' / 'index.html'
S = 'https://midnightsatellite.space'

def typo(t):  # French spacing: thin non-breaking space before ? ! ; and a non-breaking one before : and inside « »
    for a, b in ((' ?', ' ?'), (' !', ' !'), (' ;', ' ;'), (' :', ' :'), ('« ', '« '), (' »', ' »')):
        t = t.replace(a, b)
    return t

def must(old, new, s, n=1):
    if s.count(old) != n:
        sys.exit(f'build_explorateur: expected {n}x {old[:70]!r}, found {s.count(old)}; the landing page changed, update this script')
    return s.replace(old, new)

# 1. data-fr texts
pat = re.compile(r'<(\w+)\b([^>]*?)\sdata-fr="([^"]*)"([^>]*)>([^<]*)</\1>')
s = pat.sub(lambda m: m.group(0) if '${' in m.group(0) else
            f'<{m.group(1)}{m.group(2)} data-fr="{m.group(3)}"{m.group(4)}>{m.group(3)}</{m.group(1)}>', src)

# 2. dictionary: text between tags, attribute values, and strings inside the page's scripts
missing = []
for en, fr in sorted(T.items(), key=lambda kv: -len(kv[0])):
    if en == fr:
        continue
    fr = typo(fr); hits = 0
    for e in {en, html.escape(en, quote=False)}:
        esc = re.escape(e)
        s, k = re.subn(r'(>\s*)' + esc + r'(\s*<)', lambda m: m.group(1) + fr + m.group(2), s); hits += k
        s, k = re.subn(r'((?:title|alt|aria-label|content)=")' + esc + '"', lambda m: m.group(1) + fr.replace('"', '&quot;') + '"', s); hits += k
    for q, e in (("'", en.replace("'", "\\'")), ('"', en.replace('"', '\\"')), ('`', en)):
        lit = q + e + q
        if lit in s:
            frq = fr.replace('\\', '\\\\').replace(q, '\\' + q) if q != '`' else fr
            hits += s.count(lit); s = s.replace(lit, q + frq + q)
    if not hits:
        missing.append(en)

# 3. French page settings
s = must('<html lang="en">', '<html lang="fr" data-page="fr">', s)
s = must(f'<link rel="canonical" href="{S}/explorer/">', f'<link rel="canonical" href="{S}/explorateur/">', s)
s = must(f'<meta property="og:url" content="{S}/explorer/">', f'<meta property="og:url" content="{S}/explorateur/">\n<meta property="og:locale" content="fr_FR">', s)
s = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="Space Explorer : volez jusqu\'à Saturne en 3D">', s, count=1)
s = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="Un explorateur du Système solaire en 3D, gratuit dans votre navigateur, avec des quêtes spatiales pour les enfants. Par Midnight Satellite.">', s, count=1)
s = must('''href="/explorateur/" hreflang="fr" lang="fr" title="Version française"''', '''href="/explorer/?lang=en" hreflang="en" lang="en" title="English version"''', s)
s = must('''this.hreflang)}catch(e){}">FR</a>''', '''this.hreflang)}catch(e){}">EN</a>''', s)
s = must('''href="/explorateur/" hreflang="fr" lang="fr" onclick="try{localStorage.setItem('ss_lang',this.hreflang)}catch(e){}">🇫🇷 Version française</a>''',
         '''href="/explorer/?lang=en" hreflang="en" lang="en" onclick="try{localStorage.setItem('ss_lang',this.hreflang)}catch(e){}">🇬🇧 English version</a>''', s)
s = s.replace("new URLSearchParams(location.search).get('lang')", "'fr'")          # the page's own scripts: always French here
s = s.replace(f'href="{S}/space/"', f'href="{S}/space/?lang=fr"').replace(f'{S}/space/?', f'{S}/space/?lang=fr&').replace('?lang=fr&lang=fr', '?lang=fr')
s = s.replace("S + '?", "S + '?lang=fr&")                                               # links built by the page's script
s = s.replace(f'{S}/school/', f'{S}/ecole/').replace(f'{S}/space/planets/"', f'{S}/space/planets/fr/"')
s = s.replace(f'{S}/space/terms.html"', f'{S}/space/terms.html?lang=fr"').replace(f'{S}/space/privacy.html"', f'{S}/space/privacy.html?lang=fr"')
s = s.replace('https://www.youtube.com/@MidnightSatellite?sub_confirmation=1', 'https://www.youtube.com/@MidnightSatelliteFR?sub_confirmation=1')

# 4. Files that stay in the English page's folder (Shorts list, tour video)
s = s.replace("fetch('shorts.json", "fetch('/explorer/shorts-fr.json")      # French Shorts from @MidnightSatelliteFR
s = re.sub(r"""(["'])galaxy-tour-""", r"\1/explorer/galaxy-tour-", s)

out.parent.mkdir(exist_ok=True)
out.write_text(s, encoding='utf-8')
print(f'explorateur/index.html written, {len(s)} bytes; {len(missing)} dictionary texts not found')
for m in missing: print('   not found:', m[:90])
