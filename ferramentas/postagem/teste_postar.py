"""Testes sem internet: python ferramentas/postagem/teste_postar.py"""
import copy, datetime as dt, json, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import postar_buffer as B
BASE = json.load(open(os.path.join(B.RAIZ, 'producoes/stickman_raiva/postagens/video1.json'), encoding='utf-8'))
AGORA = dt.datetime(2026, 12, 17, 12, 0, tzinfo=B.BRASILIA)
def pacote():
    p = copy.deepcopy(BASE); p['redes'].update(p.pop('para_depois', {}))
    for d in p['redes'].values(): d.update(canal='@Stick', publicar_em='2026-12-18 18:00')
    return p
class T(unittest.TestCase):
    def setUp(s):
        s.envios = []; s.falha = None; s.lista = [dict(id=r, name='stick', displayName='Stick', service=r, type='account', isDisconnected=False, isLocked=False, isQueuePaused=False) for r in ('tiktok', 'youtube')]
        def pedir(url, corpo, cab):
            if url == B.ENVIO: s.envios.append('video'); s.cab = cab; return dict(id='v1', status='ready')
            j = json.loads(corpo)
            if 'account' in j['query']: return dict(data=dict(account=dict(organizations=[dict(id='o', name='o')])))
            if 'channels' in j['query']: return dict(data=dict(channels=s.lista))
            s.envios.append(j['variables']['i'])
            if s.falha == 'rede': raise B.Erro('sem resposta')
            if s.falha: return dict(data=dict(createPost=dict(__typename='InvalidInputError', message=s.falha)))
            return dict(data=dict(createPost=dict(__typename='PostActionSuccess', post=dict(id='p', status='scheduled', dueAt=''))))
        s.velho, B.pedir = B.pedir, pedir
    def tearDown(s): B.pedir = s.velho
    def test_pacote_certo(s): s.assertEqual(B.conferir(pacote(), AGORA)[0], [])
    def test_problemas(s):
        p = pacote(); p['redes']['tiktok'].update(texto='a' * 2201, publicar_em='2026-12-17 12:05'); p['redes']['youtube'].update(titulo='<x>', canal=''); s.assertEqual(len(B.conferir(p, AGORA)[0]), 4)
    def test_codigo_muda(s):
        p = pacote(); a = B.conferir(p, AGORA)[1]; p['redes']['tiktok']['publicar_em'] = '2026-12-18 19:00'; s.assertNotEqual(a, B.conferir(p, AGORA)[1])
    def test_envio_unico(s):
        reg = {}; B.postar(pacote(), 'c', reg, lambda: 0, False); s.assertEqual(s.envios[0], 'video'); s.assertEqual(len(s.envios), 3); s.assertEqual(s.envios[1]['dueAt'], '2026-12-18T21:00:00.000Z'); s.assertFalse(s.envios[1]['saveToDraft'])
        B.postar(pacote(), 'c', reg, lambda: 0, False); s.assertEqual(len(s.envios), 3)
        B.postar(pacote(), 'outro', reg, lambda: 0, False); s.assertEqual(len(s.envios), 3)
    def test_sem_resposta_nao_repete(s):
        reg = {}; s.falha = 'rede'
        with s.assertRaises(B.Erro): B.postar(pacote(), 'c', reg, lambda: 0, False)
        s.falha = None; n = len(s.envios); B.postar(pacote(), 'c', reg, lambda: 0, False); s.assertEqual([x['channelId'] for x in s.envios[n:]], ['youtube'])
    def test_recusa_pode_tentar_de_novo(s):
        reg = {}; s.falha = 'limite'
        with s.assertRaises(B.Erro): B.postar(pacote(), 'c', reg, lambda: 0, False)
        s.assertNotIn('agendado:tiktok', reg)
    def test_canal_errado_nao_envia_nada(s):
        s.lista[1]['name'] = s.lista[1]['displayName'] = 'outro'
        with s.assertRaises(B.Erro): B.postar(pacote(), 'c', {}, lambda: 0, False)
        s.assertEqual(s.envios, [])
unittest.main()
