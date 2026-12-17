"""Mostra em que qualidades o TikTok está servindo um vídeo público, sem abrir nem tocar o vídeo.
Uso: python qualidade_tiktok.py LINK [LINK...]        --espera: repete a cada 30 min, por até 12 h, até aparecer 720p ou 1080p"""
import sys, re, json, subprocess, time
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36'
def ver(link):
    s = subprocess.run(['curl', '-sL', '-m', '30', '-A', UA, link], capture_output=True).stdout.decode('utf-8', 'replace'); m = re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', s, re.S)
    try: i = json.loads(m.group(1))['__DEFAULT_SCOPE__']['webapp.video-detail']['itemInfo']['itemStruct']
    except Exception: print(link, 'sem dados'); return 0
    g = [(b['GearName'], round(b['Bitrate'] / 1000)) for b in i['video'].get('bitrateInfo', [])]; print(time.strftime('%d/%m %H:%M'), i['author']['uniqueId'], i['stats']['playCount'], 'visualizações |', ', '.join(f'{a} ({b} kb/s)' for a, b in g), flush=True)
    return max([int(x) for a, _ in g for x in re.findall(r'(540|720|1080)', a)] or [0])
links = [a for a in sys.argv[1:] if a.startswith('http')]; r = [ver(l) for l in links]
if '--espera' in sys.argv:
    for _ in range(24):
        if max(r) >= 720: break
        time.sleep(1800); r = [ver(l) for l in links]
