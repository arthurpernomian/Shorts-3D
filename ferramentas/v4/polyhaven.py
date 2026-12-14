# Baixa modelos CC0 do Poly Haven (gratuito, sem chave) em glTF 1k para _trab/ph/<nome>/.
# Uso: python3 ferramentas/v4/polyhaven.py barrel_03 stone_fire_pit ...
import json, os, sys, urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEST = f'{RAIZ}/_trab/ph'
UA = {'User-Agent': 'shorts3d-baixador/1.0'}

def _get(url): return urllib.request.urlopen(urllib.request.Request(url, headers=UA))
def _salva(url, dest):
    with _get(url) as r, open(dest, 'wb') as o: o.write(r.read())

def baixa(nome, res='1k'):
    pasta = f'{DEST}/{nome}'
    if os.path.exists(f'{pasta}/{nome}.gltf'): return f'{pasta}/{nome}.gltf'
    info = json.load(_get(f'https://api.polyhaven.com/files/{nome}'))
    g = info['gltf'].get(res) or info['gltf'][sorted(info['gltf'])[0]]
    g = g['gltf']; os.makedirs(pasta, exist_ok=True)
    for rel, d in g.get('include', {}).items():
        os.makedirs(os.path.dirname(f'{pasta}/{rel}') or pasta, exist_ok=True)
        _salva(d['url'], f'{pasta}/{rel}')
    _salva(g['url'], f'{pasta}/{nome}.gltf')
    return f'{pasta}/{nome}.gltf'

if __name__ == '__main__':
    for n in sys.argv[1:]:
        try: print(n, baixa(n))
        except Exception as e: print(n, 'ERRO', e)

def textura(nome, res='2k'):
    """Baixa uma textura PBR do Poly Haven (cor, normal GL, aspereza) em _trab/ph/tex/<nome>/; devolve os caminhos."""
    pasta = f'{DEST}/tex/{nome}'; os.makedirs(pasta, exist_ok=True)
    out = {}
    info = None
    for chave, mapa in (('cor', 'Diffuse'), ('normal', 'nor_gl'), ('aspereza', 'Rough')):
        arq = f'{pasta}/{nome}_{mapa}_{res}.jpg'
        if not os.path.exists(arq):
            info = info or json.load(_get(f'https://api.polyhaven.com/files/{nome}'))
            _salva(info[mapa][res]['jpg']['url'], arq)
        out[chave] = arq
    return out
