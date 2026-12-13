"""Builds ecole/index.html, the French school page, from the English school page (Midnightsatellite/school, index.html).
Every text with a data-fr="..." translation is written in French straight into the page, so Google reads it in French.
Run: python3 scripts/build_ecole.py path/to/school/index.html   (the 'ecole' GitHub Action does this every day)."""
import re, sys, pathlib

src = pathlib.Path(sys.argv[1]).read_text(encoding='utf-8')
out = pathlib.Path(__file__).resolve().parent.parent / 'ecole' / 'index.html'
S = 'https://midnightsatellite.space'

def sub1(old, new, s, count=1):
    if s.count(old) != count:
        sys.exit(f'build_ecole: expected {count}x {old[:60]!r}, found {s.count(old)}: the school page changed, update this script')
    return s.replace(old, new)

# 1. French text into every translated element (texts made by the page's own script are switched when it starts)
pat = re.compile(r'<(\w+)\b([^>]*?)\sdata-fr="([^"]*)"([^>]*)>([^<]*)</\1>')
n = 0
def fr(m):
    global n
    if '${' in m.group(0):
        return m.group(0)
    n += 1
    return f'<{m.group(1)}{m.group(2)} data-fr="{m.group(3)}"{m.group(4)}>{m.group(3)}</{m.group(1)}>'
s = pat.sub(fr, src)
if n < 100:
    sys.exit(f'build_ecole: only {n} French texts found')

# 2. French page settings
s = sub1('<html lang="en">', '<html lang="fr" data-page="fr">', s)
s = re.sub(r'<title>[^<]*</title>', "<title>Space Explorer pour l'école : le Système solaire en 3D en classe</title>", s, count=1)
s = re.sub(r'<meta name="description" content="[^"]*">',
           '<meta name="description" content="Enseignez le Système solaire en une séance. Un explorateur spatial en 3D pour le tableau interactif, '
           'avec des séquences prêtes à l\'emploi, des comptes classe et des quiz Passeport des planètes. En français et en anglais.">', s, count=1)
s = sub1(f'<link rel="canonical" href="{S}/school/">', f'<link rel="canonical" href="{S}/ecole/">', s)
s = sub1('aria-label="Language"', 'aria-label="Langue"', s)
s = s.replace('<button id="l-en" aria-pressed="true">', '<button id="l-en" aria-pressed="false">').replace(
              '<button id="l-fr" aria-pressed="false">', '<button id="l-fr" aria-pressed="true">')
s = s.replace(f'value="{S}/school/#thanks"', f'value="{S}/ecole/#thanks"')

# 3. Files that stay in the school folder (guide, privacy page, PDF, pictures)
s = re.sub(r'(href|src)="(?!https?:|mailto:|#|/|data:)([^"]+)"', lambda m: f'{m.group(1)}="/school/{m.group(2)}"', s)

# 4. The 3D app opens in French from this page
s = s.replace(f'href="{S}/space/"', f'href="{S}/space/?lang=fr"').replace(f'href="{S}/space/?ref=', f'href="{S}/space/?lang=fr&ref=')

out.parent.mkdir(exist_ok=True)
out.write_text(s, encoding='utf-8')
print(f'ecole/index.html: {n} texts in French, {len(s)} bytes')
