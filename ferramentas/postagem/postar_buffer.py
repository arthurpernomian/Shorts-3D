"""Agenda um vídeo no TikTok e no YouTube pelo Buffer. Só usa a biblioteca padrão do Python.

Na raiz do projeto:
  python ferramentas/postagem/postar_buffer.py PACOTE.json               confere o pacote e mostra o código de aprovação (não usa a internet)
  python ferramentas/postagem/postar_buffer.py --canais                  lista os canais conectados no Buffer
  python ferramentas/postagem/postar_buffer.py PACOTE.json --rascunho    envia como rascunho: não publica, só aparece no Buffer
  python ferramentas/postagem/postar_buffer.py PACOTE.json --confirmar   agenda de verdade
  python ferramentas/postagem/postar_buffer.py PACOTE.json --situacao    mostra se foi publicado, e o link

Trava: --confirmar só funciona se "aprovado" no pacote for igual ao código mostrado na conferência. O código muda se mudar o
vídeo, o texto, o canal ou o horário. Ele só entra no pacote depois do "aprovado" do dono para aquele vídeo.
A chave fica cifrada em %USERPROFILE%\\.shorts3d\\buffer.txt (ver GUIA_BUFFER.md) ou em BUFFER_API_KEY. Nunca é impressa.
Documentação: developers.buffer.com, lida em 17/12/2026.
"""
import argparse, base64, datetime as dt, hashlib, json, os, subprocess, sys, urllib.error, urllib.request

API, ENVIO = 'https://api.buffer.com', 'https://uploads.buffer.com/uploads'
BRASILIA = dt.timezone(dt.timedelta(hours=-3))      # sem horário de verão; o Python do Windows não traz a lista de fusos
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIMITE = 100_000_000                                # um envio só leva até 100 MB

class Erro(Exception): pass

def chave():
    if os.environ.get('BUFFER_API_KEY'): return os.environ['BUFFER_API_KEY'].strip()
    arq = os.path.join(os.path.expanduser('~'), '.shorts3d', 'buffer.txt')
    if not os.path.exists(arq): raise Erro('A chave do Buffer ainda não foi guardada. Veja ferramentas/postagem/GUIA_BUFFER.md.')
    ps = "$s = Get-Content -Raw -LiteralPath $env:ARQ_CHAVE | ForEach-Object { $_.Trim() } | ConvertTo-SecureString; (New-Object Net.NetworkCredential('', $s)).Password"
    r = subprocess.run(['powershell', '-NoProfile', '-Command', ps], capture_output=True, text=True, env={**os.environ, 'ARQ_CHAVE': arq})
    if r.returncode or not r.stdout.strip(): raise Erro('Não consegui abrir a chave guardada. Guarde de novo, com o mesmo usuário do Windows.')
    return r.stdout.strip()

def pedir(url, corpo, cab):
    """Manda um pedido e devolve a resposta em JSON. Nunca repete sozinho: repetir pode postar duas vezes."""
    req = urllib.request.Request(url, data=corpo, method='POST', headers={'Authorization': 'Bearer ' + chave(), 'User-Agent': 'postagem/1.0', **cab})
    try:
        with urllib.request.urlopen(req, timeout=600) as r: return json.loads(r.read())
    except urllib.error.HTTPError as e: raise Erro(f'O Buffer respondeu {e.code}: {e.read().decode("utf-8", "replace")[:400]}')
    except urllib.error.URLError as e: raise Erro(f'Sem resposta do Buffer: {e.reason}')

def gql(q, **v):
    r = pedir(API, json.dumps(dict(query=q, variables=v)).encode(), {'Content-Type': 'application/json'})
    if r.get('errors'): raise Erro('O Buffer recusou: ' + '; '.join(e['message'] for e in r['errors']))
    return r['data']

def canais():
    L = []
    for o in gql('query { account { organizations { id name } } }')['account']['organizations']:
        for c in gql('query C($o: OrganizationId!) { channels(input: {organizationId: $o}) { id name displayName service type isDisconnected isLocked isQueuePaused } }', o=o['id'])['channels']: L.append({**c, 'org': o['id']})
    return L

def utf16(s): return len(s.encode('utf-16-le')) // 2

def conferir(p, agora=None):
    """Devolve (lista de problemas, código de aprovação)."""
    ruins = []; agora = agora or dt.datetime.now(BRASILIA); video = os.path.join(RAIZ, p['video']); redes = p['redes']
    if not redes or set(redes) - {'tiktok', 'youtube'}: ruins.append('"redes" só aceita tiktok e youtube')
    if not os.path.exists(video): return ruins + [f'vídeo não encontrado: {p["video"]}'], None
    if os.path.getsize(video) > LIMITE: ruins.append('vídeo com mais de 100 MB')
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height:format=duration', '-of', 'json', video], capture_output=True, text=True); info = json.loads(r.stdout or '{}'); st = info.get('streams', [])
    v = next((s for s in st if s['codec_type'] == 'video'), None); dur = float(info.get('format', {}).get('duration', 0))
    if not v or (v['width'], v['height']) != (1080, 1920): ruins.append('o vídeo não é 1080x1920')
    if not any(s['codec_type'] == 'audio' for s in st): ruins.append('o vídeo está sem som')
    for rede, d in redes.items():
        if not d.get('canal'): ruins.append(f'{rede}: falta o nome do canal')
        if not d.get('texto', '').strip(): ruins.append(f'{rede}: falta o texto')
        try: q = hora(d)
        except (KeyError, TypeError, ValueError): ruins.append(f'{rede}: falta o horário (AAAA-MM-DD HH:MM, de Brasília)'); continue
        if q < agora + dt.timedelta(minutes=15): ruins.append(f'{rede}: o horário já passou ou está a menos de 15 minutos')
    if 'tiktok' in redes:
        d = redes['tiktok']
        if utf16(d.get('texto', '')) > 2200: ruins.append('tiktok: texto com mais de 2.200 caracteres')
        if not 0 <= d.get('capa_ms', 0) < dur * 1000: ruins.append('tiktok: a capa está fora do vídeo')
    if 'youtube' in redes:
        d = redes['youtube']; t = d.get('titulo', '')
        if not 0 < len(t) <= 100: ruins.append('youtube: o título precisa ter de 1 a 100 caracteres')
        if set('<>') & set(t + d.get('texto', '')): ruins.append('youtube: não pode ter < nem >')
        if len(d.get('texto', '').encode()) > 5000: ruins.append('youtube: descrição grande demais')
    h = hashlib.sha256()
    with open(video, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    h.update(json.dumps(redes, sort_keys=True, ensure_ascii=False).encode()); return ruins, h.hexdigest()[:10]

def hora(d): return dt.datetime.strptime(d['publicar_em'], '%Y-%m-%d %H:%M').replace(tzinfo=BRASILIA)

def subir(video, org):
    b64 = lambda s: base64.b64encode(s.encode()).decode(); dados = open(video, 'rb').read()
    a = pedir(ENVIO, dados, {'Tus-Resumable': '1.0.0', 'Content-Type': 'application/offset+octet-stream', 'Upload-Metadata': f'filename {b64(os.path.basename(video))},organizationId {b64(org)}', 'Upload-Length': str(len(dados))})
    if a.get('status') != 'ready': raise Erro(f'o vídeo chegou, mas não ficou pronto: {a.get("status")}')
    return a['id']

def entrada(rede, d, canal, video, rascunho):
    meta = {}; vid = {'id': video}
    if rede == 'tiktok': meta = {'isAiGenerated': bool(d.get('selo_ia'))}; vid['metadata'] = {'thumbnailOffset': int(d.get('capa_ms', 0))}
    else: meta = {'title': d['titulo'], 'categoryId': str(d.get('categoria', 1)), 'type': 'short', 'privacy': 'public', 'madeForKids': bool(d.get('para_criancas')), 'isAiGenerated': bool(d.get('selo_ia'))}
    return {'channelId': canal, 'text': d['texto'], 'schedulingType': 'automatic', 'mode': 'customScheduled', 'dueAt': hora(d).astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z'),
            'saveToDraft': rascunho, 'assets': [{'video': vid}], 'metadata': {rede: meta}}

CRIA = 'mutation P($i: CreatePostInput!) { createPost(input: $i) { __typename ... on PostActionSuccess { post { id status dueAt } } ... on MutationError { message } } }'

def postar(p, codigo, reg, salvar, rascunho):
    """Agenda (ou cria rascunho) em cada rede. O registro é salvo antes e depois de cada envio, para nunca postar duas vezes."""
    todos = canais(); modo = 'rascunho' if rascunho else 'agendado'; alvo = {}
    for rede, d in p['redes'].items():      # confere todas as redes antes de enviar qualquer coisa
        c = [x for x in todos if x['service'].lower() == rede and d['canal'].lstrip('@').lower() in ((x['name'] or '').lstrip('@').lower(), (x['displayName'] or '').lower())]
        if len(c) != 1: raise Erro(f'{rede}: achei {len(c)} canais com o nome "{d["canal"]}". Rode --canais para ver os nomes.')
        if c[0]['isDisconnected'] or c[0]['isLocked'] or c[0]['isQueuePaused']: raise Erro(f'{rede}: o canal está desconectado, bloqueado ou com a fila pausada no Buffer.')
        alvo[rede] = c[0]
    for rede, c in alvo.items():
        velho = reg.get(f'{modo}:{rede}')
        if velho: print(f'{rede}: já foi enviado antes ({velho.get("post") or "sem confirmação: olhe no Buffer"}). Nada foi refeito.'); continue
        ch = f'video:{c["org"]}:{codigo}'
        if ch not in reg: print('enviando o vídeo...'); reg[ch] = subir(os.path.join(RAIZ, p['video']), c['org']); salvar()
        reg[f'{modo}:{rede}'] = {'codigo': codigo, 'post': None}; salvar()
        r = gql(CRIA, i=entrada(rede, p['redes'][rede], c['id'], reg[ch], rascunho))['createPost']
        if 'post' not in r: del reg[f'{modo}:{rede}']; salvar(); raise Erro(f'{rede}: {r.get("message", r["__typename"])}')
        reg[f'{modo}:{rede}'] = {'codigo': codigo, 'post': r['post']['id'], 'para': p['redes'][rede]['publicar_em']}; salvar(); print(f'{rede}: {modo} em {c["name"]} para {p["redes"][rede]["publicar_em"]} ({r["post"]["status"]})')

def main():
    sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8'); a = argparse.ArgumentParser(); a.add_argument('pacote', nargs='?'); g = a.add_mutually_exclusive_group()
    for x in ('canais', 'rascunho', 'confirmar', 'situacao'): g.add_argument('--' + x, action='store_true')
    a = a.parse_args()
    if a.canais:
        for c in canais(): print(f'{c["service"]:10} {c["type"]:10} {c["name"]}' + ('  DESCONECTADO' if c['isDisconnected'] else ''))
        return
    if not a.pacote: raise Erro('Diga qual é o pacote.')
    p = json.load(open(a.pacote, encoding='utf-8')); arq = a.pacote[:-5] + '.registro.json'; reg = json.load(open(arq, encoding='utf-8')) if os.path.exists(arq) else {}
    def salvar():
        with open(arq, 'w', encoding='utf-8') as f: json.dump(reg, f, ensure_ascii=False, indent=1)
    if a.situacao:
        for k, v in reg.items():
            if isinstance(v, dict) and v.get('post'): x = gql('query S($i: PostId!) { post(input: {id: $i}) { status dueAt sentAt externalLink error { message } } }', i=v['post'])['post']; print(k, x['status'], x['externalLink'] or '', (x['error'] or {}).get('message', ''))
        return
    ruins, codigo = conferir(p)
    for rede, d in p['redes'].items(): print(f'\n[{rede}] canal: {d.get("canal")} · horário: {d.get("publicar_em")}\n' + (f'título: {d["titulo"]}\n' if d.get('titulo') else '') + d.get('texto', ''))
    print('\ncódigo de aprovação:', codigo)
    if ruins: raise Erro('Falta arrumar:\n- ' + '\n- '.join(ruins))
    if a.confirmar and p.get('aprovado') != codigo: raise Erro('Este pacote não está aprovado pelo dono (ou mudou depois da aprovação). Nada foi enviado.')
    if a.confirmar or a.rascunho: postar(p, codigo, reg, salvar, a.rascunho)
    else: print('Pacote certo. Nada foi enviado.')

if __name__ == '__main__':
    try: main()
    except Erro as e: sys.exit(f'PAROU: {e}')
