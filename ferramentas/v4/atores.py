# Personagens dos planos 4–6 desenhados nas trilhas e nos esqueletos medidos frame a frame no original
# (desmontagens/dados/samurai_trilhas.json e samurai_esqueleto.json), com as expressões levantadas nas folhas de rostos.
import json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from boneco import Boneco, Camada, compor, desenha_bomba

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TRI = json.load(open(f'{RAIZ}/desmontagens/dados/samurai_trilhas.json'))
ESQ = json.load(open(f'{RAIZ}/desmontagens/dados/samurai_esqueleto.json'))['atores']
STT = json.load(open(f'{RAIZ}/desmontagens/dados/samurai.stt.json'))
PALAVRAS = [(round(w['start'] * 30), round(w['end'] * 30)) for w in STT['words'] if w.get('type') == 'word']

def falando(f):
    """Abertura da boca na fala (0..1): abre e fecha dentro de cada palavra, fechada entre palavras."""
    for a, b in PALAVRAS:
        if a <= f <= b: return 0.35 + 0.65 * abs(math.sin((f - a) * 1.25))
    return 0.0

def ponto(ator, nome, f):
    v = ESQ[ator].get(nome, {}).get(str(f)); return tuple(v) if v else None

def trilha(ator, f):
    v = TRI[ator].get(str(f)); return tuple(v) if v else None

# ---------------------------------------------------------------- expressões (folhas rostos5/rostos6)
def expr(ator, f):
    """(expressão, yaw, vista)"""
    if ator == 'heroi_muralha':
        return dict(olhos='tedio', boca='o' if f % 40 < 30 else 'linha', olhar=(0.25, 0)), 0.3, 'frente'
    if ator == 'heroi_tenda':
        if f <= 299: return dict(olhos='feliz', boca='sorriso'), 0.35, 'frente'
        if f <= 345 or 347 <= f <= 350: return dict(olhos='tedio', boca='smirk'), 0.35, 'frente'
        if f == 346 or 369 <= f <= 371: return dict(olhos='fechado', boca='linha'), 0.3, 'frente'
        return dict(olhos='normal', boca='o'), 0.3, 'frente'
    if ator == 'capitao_tenda':
        if f <= 314: return dict(olhos='tedio', boca='linha'), -0.35, 'frente'
        if f <= 323: return dict(olhos='aperto', boca='o', tremor=True), -0.3, 'frente'
        if f <= 338: return dict(olhos='susto', boca='aberta', suor=True, tremor=True), -0.3, 'frente'
        if 345 <= f <= 347: return dict(olhos='tedio', boca='dentes', suor=True), -0.3, 'frente'
        return dict(olhos='susto', boca='dentes', suor=True), -0.3, 'frente'
    if ator == 'heroi_final':
        if f <= 404 or 445 <= f <= 457: return None, 0.0, 'costas'
        if 427 <= f <= 437: return dict(olhos='alivio', boca='linha', suor=True), 0.3, 'frente'
        return dict(olhos='normal', boca='o', suor=True, sob='preocupado'), 0.3, 'frente'
    if ator == 'capitao_final':
        ab = falando(f)
        if f <= 375: return dict(olhos='susto', boca='dentes', suor=True), -0.2, 'frente'
        if f <= 378: return dict(olhos='pisca', boca='dentes', suor=True), -0.2, 'frente'
        if f <= 417: return dict(olhos='tedio', boca='fala' if ab > 0 else 'linha', abre=ab, sob='bravo'), -0.2, 'frente'
        if f <= 437: return dict(olhos='susto', boca='aberta' if ab > 0 else 'o'), -0.2, 'frente'
        return dict(olhos='bravo', boca='fala' if ab > 0 else 'linha', abre=ab, raiva=True), -0.25, 'frente'
    return dict(olhos='normal', boca='linha'), 0.0, 'frente'

PERSONA = {'heroi_muralha': 'heroi', 'heroi_tenda': 'heroi', 'heroi_final': 'heroi', 'capitao_tenda': 'capitao', 'capitao_final': 'capitao'}

def desenha_ator(c, ator, f, com_bomba=False):
    t = trilha(ator, f)
    if t is None: return
    x, y, d = t
    q = ponto(ator, 'q', f); ang = math.degrees(math.atan2(-(q[0] - x), q[1] - y)) if q else 0.0
    mE, mD = ponto(ator, 'mE', f), ponto(ator, 'mD', f)
    if mE is None: mE = (x - d * 0.55, y + d * 1.45)
    if mD is None: mD = (x + d * 0.55, y + d * 1.45)
    pE, pD = ponto(ator, 'pE', f), ponto(ator, 'pD', f)
    pes = [pE, pD] if pE and pD else [(x - d * 0.25, y + d * 2.9), (x + d * 0.25, y + d * 2.9)]
    ex, yaw, vista = expr(ator, f)
    Boneco(PERSONA[ator]).desenha(c, (x, y), d, ang, [mE, mD], pes, vista, yaw, ex, f, lados_braco=(1, -1), lados_perna=(1, -1))
    b = ponto(ator, 'b', f)
    if com_bomba and b: desenha_bomba(c, b, d * 0.42)

def desenha(fr, atores_bomba, f, tom=(0.97, 0.96, 1.0)):
    """atores_bomba: lista (ator, desenha_a_bomba) do fundo para a frente."""
    cm = Camada(); c = cm.c
    for ator, bomba in atores_bomba: desenha_ator(c, ator, f, bomba)
    compor(fr, cm, tom=tom)
