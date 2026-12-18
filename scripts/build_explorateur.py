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
LEARN_FR = {"/space/learn/why-do-we-have-seasons.html": "/space/learn/fr/pourquoi-les-saisons.html", "/space/learn/why-does-the-moon-change-shape.html": "/space/learn/fr/pourquoi-la-lune-change-de-forme.html", "/space/learn/how-do-stars-die.html": "/space/learn/fr/comment-meurent-les-etoiles.html", "/space/learn/how-do-black-holes-work.html": "/space/learn/fr/comment-marche-un-trou-noir.html", "/space/learn/what-is-inside-the-planets.html": "/space/learn/fr/qu-y-a-t-il-dans-les-planetes.html", "/space/learn/are-there-volcanoes-on-other-planets.html": "/space/learn/fr/y-a-t-il-des-volcans-sur-d-autres-planetes.html", "/space/learn/are-there-earthquakes-on-mars-and-the-moon.html": "/space/learn/fr/y-a-t-il-des-seismes-sur-mars-et-la-lune.html", "/space/learn/how-many-moons-are-there.html": "/space/learn/fr/combien-de-lunes.html", "/space/learn/how-does-a-solar-eclipse-work.html": "/space/learn/fr/comment-marche-une-eclipse-de-soleil.html", "/space/learn/what-is-a-comet.html": "/space/learn/fr/qu-est-ce-qu-une-comete.html", "/space/learn/what-are-saturns-rings-made-of.html": "/space/learn/fr/de-quoi-sont-faits-les-anneaux-de-saturne.html", "/space/learn/what-is-a-light-year.html": "/space/learn/fr/qu-est-ce-qu-une-annee-lumiere.html", "/space/learn/how-do-we-find-planets-around-other-stars.html": "/space/learn/fr/comment-trouve-t-on-des-exoplanetes.html", "/space/learn/why-doesnt-the-space-station-fall.html": "/space/learn/fr/pourquoi-la-station-spatiale-ne-tombe-pas.html"}
for _en, _fr in LEARN_FR.items(): s = s.replace(f'{S}{_en}"', f'{S}{_fr}"')
s = s.replace(f'{S}/space/learn/"', f'{S}/space/learn/fr/"').replace(f'{S}/space/sky.html"', f'{S}/space/sky.html?lang=fr"').replace(f'{S}/space/parents.html"', f'{S}/space/parents.html?lang=fr"')
s = s.replace('href="/about/"', 'href="/about/?lang=fr"').replace('href="/play/"', 'href="/play/?lang=fr"')
s = s.replace(f'{S}/space/terms.html"', f'{S}/space/terms.html?lang=fr"').replace(f'{S}/space/privacy.html"', f'{S}/space/privacy.html?lang=fr"')
s = s.replace('https://www.youtube.com/@MidnightSatellite?sub_confirmation=1', 'https://www.youtube.com/@MidnightSatelliteFR?sub_confirmation=1')
s = s.replace('https://www.youtube.com/@MidnightSatellite/shorts', 'https://www.youtube.com/@MidnightSatelliteFR/shorts')

# 4. Files that stay in the English page's folder (Shorts list, tour video)
s = s.replace("fetch('shorts.json", "fetch('/explorer/shorts-fr.json")      # French Shorts from @MidnightSatelliteFR
s = re.sub(r"""(["'])galaxy-tour-""", r"\1/explorer/galaxy-tour-", s)

out.parent.mkdir(exist_ok=True)
out.write_text(s, encoding='utf-8')
print(f'explorateur/index.html written, {len(s)} bytes; {len(missing)} dictionary texts not found')
for m in missing: print('   not found:', m[:90])
