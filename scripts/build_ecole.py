"""The French school page (/ecole/) is closed (December 2026): it now only sends visitors to /explorateur/.
The daily 'french-pages' GitHub Action still runs this script, so it rewrites the same redirect page every day
instead of rebuilding the school page. Run: python3 scripts/build_ecole.py [anything]"""
import pathlib

out = pathlib.Path(__file__).resolve().parent.parent / 'ecole' / 'index.html'
S = 'https://midnightsatellite.space'
out.parent.mkdir(exist_ok=True)
out.write_text(f'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>Space Explorer</title>
<link rel="canonical" href="{S}/explorateur/">
<meta http-equiv="refresh" content="0; url={S}/explorateur/">
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#070b1c;color:#e8ecff;font:17px/1.6 system-ui,sans-serif;text-align:center}}a{{color:#ffd27a}}</style>
</head><body><p><a href="{S}/explorateur/">Space Explorer – carte 3D de l'espace, gratuite</a></p></body></html>
''', encoding='utf-8')
print('ecole/index.html written: redirect to /explorateur/')
