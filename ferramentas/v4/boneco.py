# Personagens lisos (linguagem do Rick Clips, desenho próprio): cabeça círculo branco, contorno preto fino,
# corpo cápsula de cor chapada, braços e pernas em traço preto. Desenho vetorial com skia (antisserrilhado).
# Unidades: d = diâmetro da cabeça em pixels de tela. Proporções medidas no original (APRENDIZADOS.md).
import math, numpy as np, skia

W, H = 1080, 1920
TINTA = skia.Color(22, 20, 24)
PELE = skia.Color(252, 249, 242)
# padrão aprovado (assets/estilo, B*n.png): membros grossos de tinta marrom-escura, mãos em bola, brilho fosco
TINTA_MEMBRO = skia.Color(30, 20, 18); BRILHO_MEMBRO = skia.Color(95, 74, 68, 110); ESP_MEMBRO = 0.085
PELE_ON = __import__('os').environ.get('PELE', '1') != '0'     # PELE=0 volta ao boneco liso da v4
import pele

def cor(h, a=255):
    h = h.lstrip('#'); return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def tinta(w, c=TINTA, cap=skia.Paint.kRound_Cap):
    return skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, Color=c, StrokeCap=cap, StrokeJoin=skia.Paint.kRound_Join)

def cheio(c):
    return skia.Paint(AntiAlias=True, Style=skia.Paint.kFill_Style, Color=c)

# ------------------------------------------------------------------ personagens (desenho próprio)
ELENCO = {
    'heroi':   dict(cabelo='#1c1b22', faixa='#d23a2b', coque=True, roupa='#e8902f', listra='#c96f1c', faixa_cintura='#6b3b1c',
                    larg=0.78, quadril=1.32, perna=1.40),
    'capitao': dict(cabelo='#1c1b22', chapeu=True, roupa='#2d4f9c', listra='#25427f', faixa_cintura='#e2b437', bigode=True,
                    larg=0.88, quadril=1.45, perna=1.35, gola='#f1e6c8'),
    's_vermelho': dict(cabelo='#1c1b22', gorro='#8a5a2b', roupa='#c63b2f', listra='#9c2b22', faixa_cintura='#efe6cf', larg=0.80, quadril=1.30, perna=1.30),
    's_verde':    dict(cabelo='#1c1b22', coque=True, roupa='#5f9a48', listra='#4c7f39', faixa_cintura='#efe6cf', larg=0.80, quadril=1.30, perna=1.25),
    's_creme':    dict(cabelo='#1c1b22', faixa='#d23a2b', roupa='#efe3c6', listra='#d9caa6', faixa_cintura='#7a4a25', larg=0.80, quadril=1.30, perna=1.25),
}

def rot(v, a):
    c, s = math.cos(a), math.sin(a); return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)

class Boneco:
    """Pose em pixels de tela: cab (centro da cabeça), d, ang (inclinação do corpo, graus), maos, pes (pontos de tela),
    vista ('frente', 'costas'), yaw (-1..1, para onde o rosto vira), expr (dicionário), sentado (pernas dobradas)."""
    def __init__(s, nome): s.nome = nome; s.p = ELENCO[nome]

    def pontos(s, cab, d, ang=0.0):
        p = s.p; a = math.radians(ang)
        base = lambda v: (cab[0] + rot(v, a)[0] * d, cab[1] + rot(v, a)[1] * d)
        L = p['larg']
        return dict(ombros=[base((-L * 0.42, 0.62)), base((L * 0.42, 0.62))],
                    quadris=[base((-0.13, p['quadril'] - 0.04)), base((0.13, p['quadril'] - 0.04))],
                    quadril=base((0, p['quadril'])), base=base)

    # ---------------------------------------------------------- corpo
    def corpo(s, c, cab, d, ang):
        p = s.p; a = math.radians(ang); L = p['larg'] * d; top = 0.1 * d; bot = p['quadril'] * d
        c.save(); c.translate(*cab); c.rotate(ang)
        r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-L / 2, top, L / 2, bot), L / 2, L / 2)
        c.drawRRect(r, cheio(cor(p['roupa'])))
        c.save(); c.clipRRect(r, doAntiAlias=True)
        lp = tinta(d * 0.022, cor(p['listra']), skia.Paint.kButt_Cap)
        for i in range(-6, 7): c.drawLine(i * d * 0.085, top, i * d * 0.085, bot, lp)       # listras verticais
        if p.get('gola'): c.drawPath(_v(0, top + 0.12 * d, 0.16 * d, 0.36 * d), cheio(cor(p['gola'])))
        fy = bot - 0.42 * d
        c.drawRect(skia.Rect.MakeLTRB(-L, fy, L, fy + 0.12 * d), cheio(cor(p['faixa_cintura'])))
        c.drawLine(-L, fy, L, fy, tinta(d * 0.018)); c.drawLine(-L, fy + 0.12 * d, L, fy + 0.12 * d, tinta(d * 0.018))
        c.restore()
        c.drawRRect(r, tinta(d * 0.042))
        c.restore()

    # ---------------------------------------------------------- cabeça
    def cabeca(s, c, cab, d, vista='frente', yaw=0.3, inclina=0.0):
        p = s.p; R = d / 2
        c.save(); c.translate(*cab); c.rotate(inclina)
        circ = skia.Path(); circ.addCircle(0, 0, R)
        c.drawPath(circ, cheio(PELE))
        c.save(); c.clipPath(circ, doAntiAlias=True)
        cab_p = cheio(cor(p['cabelo']))
        if vista == 'costas':      # vista de trás/de cima: o cabelo cobre quase toda a cabeça
            hl = skia.Path(); hl.moveTo(-R * 1.2, R * 0.38); hl.quadTo(0, R * 0.62, R * 1.2, R * 0.30); hl.lineTo(R * 1.2, -R * 1.3); hl.lineTo(-R * 1.2, -R * 1.3); hl.close()
            c.drawPath(hl, cab_p)
            for i in range(-6, 7): c.drawLine(i * R * 0.16, -R, i * R * 0.19, R * 0.4, tinta(d * 0.008, cor('#34333d')))
            if p.get('faixa'): c.drawLine(-R, -R * 0.05, R, -R * 0.15, tinta(d * 0.09, cor(p['faixa']), skia.Paint.kButt_Cap))
        else:                      # frente 3/4: o lado oposto ao rosto mostra mais cabelo
            lado = -1 if yaw >= 0 else 1
            hl = skia.Path(); hl.moveTo(lado * R * 1.2, -R * 0.15); hl.quadTo(lado * R * 0.55, -R * 0.55, 0, -R * 0.66)
            hl.quadTo(-lado * R * 0.6, -R * 0.7, -lado * R * 1.2, -R * 0.6); hl.lineTo(-lado * R * 1.2, -R * 1.3); hl.lineTo(lado * R * 1.2, -R * 1.3); hl.close()
            c.drawPath(hl, cab_p)
            for i in range(-6, 7): c.drawLine(i * R * 0.2, -R * 1.1, i * R * 0.22 + lado * R * 0.25, -R * 0.62, tinta(d * 0.008, cor('#34333d')))
            if p.get('faixa'):
                f = skia.Path(); f.moveTo(lado * R * 1.1, -R * 0.3); f.quadTo(0, -R * 0.95, -lado * R * 1.1, -R * 0.72)
                c.drawPath(f, tinta(d * 0.085, cor(p['faixa']), skia.Paint.kButt_Cap))
        c.restore()
        c.drawPath(circ, tinta(d * 0.042))
        # enfeites por cima do contorno
        if p.get('coque'):
            c.drawOval(skia.Rect.MakeXYWH(-R * 0.28, -R * 1.32, R * 0.56, R * 0.42), cheio(cor(p['cabelo'])))
            c.drawOval(skia.Rect.MakeXYWH(-R * 0.28, -R * 1.32, R * 0.56, R * 0.42), tinta(d * 0.03))
            c.drawLine(-R * 0.45, -R * 1.14, R * 0.45, -R * 1.2, tinta(d * 0.035, cor('#d9a93a')))
        if p.get('faixa') and vista != 'costas':
            lado = -1 if yaw >= 0 else 1                     # pontas do nó atrás da cabeça
            for k in (0, 1):
                t = skia.Path(); t.moveTo(lado * R * 0.95, -R * 0.4); t.quadTo(lado * R * 1.35, -R * (0.1 - 0.35 * k), lado * R * 1.5, R * (0.05 + 0.25 * k))
                c.drawPath(t, tinta(d * 0.06, cor(p['faixa'])));
        if p.get('gorro'):
            g = skia.Path(); g.moveTo(-R * 0.98, -R * 0.5); g.quadTo(-R * 0.85, -R * 1.2, 0, -R * 1.15); g.quadTo(R * 0.9, -R * 1.15, R * 0.98, -R * 0.55); g.close()
            c.drawPath(g, cheio(cor(p['gorro']))); c.drawPath(g, tinta(d * 0.035))
        if p.get('chapeu'):
            aba = skia.Rect.MakeLTRB(-R * 1.65, -R * 0.95, R * 1.65, -R * 0.55)
            c.drawOval(aba, cheio(cor('#1f2c4f'))); c.drawOval(aba, tinta(d * 0.03))
            c.drawLine(-R * 1.6, -R * 0.75, R * 1.6, -R * 0.75, tinta(d * 0.012, cor('#d9a93a')))
            cp = skia.Path(); cp.moveTo(-R * 0.8, -R * 0.8); cp.quadTo(-R * 0.75, -R * 1.35, 0, -R * 1.38); cp.quadTo(R * 0.75, -R * 1.35, R * 0.8, -R * 0.8); cp.close()
            c.drawPath(cp, cheio(cor('#26365f'))); c.drawPath(cp, tinta(d * 0.03))
            c.drawCircle(0, -R * 1.45, R * 0.14, cheio(cor('#e2b437'))); c.drawCircle(0, -R * 1.45, R * 0.14, tinta(d * 0.02))
            pl = skia.Path(); pl.moveTo(R * 0.05, -R * 1.55); pl.cubicTo(R * 0.3, -R * 2.3, R * 0.9, -R * 2.2, R * 0.85, -R * 1.6)
            c.drawPath(pl, tinta(d * 0.09, cor('#f4f1ea'))); c.drawPath(pl, tinta(d * 0.015))
        c.restore()

    # ---------------------------------------------------------- membros
    def membro(s, c, a, b, d, comp, lado, pe=None, mao=True):
        a = np.array(a, float); b = np.array(b, float); v = b - a; dist = np.linalg.norm(v) + 1e-6
        n = np.array([-v[1], v[0]]) / dist; dobra = math.sqrt(max((comp * d) ** 2 - dist ** 2, 0)) / 2 * lado
        m = (a + b) / 2 + n * dobra
        pth = skia.Path(); pth.moveTo(*a); pth.quadTo(*m, *b)
        c.drawPath(pth, tinta(d * ESP_MEMBRO, TINTA_MEMBRO))
        c.drawPath(pth, tinta(d * ESP_MEMBRO * 0.28, BRILHO_MEMBRO))      # brilho fosco ao longo do membro, como no padrão
        if mao:
            c.drawCircle(*b, d * 0.07, cheio(TINTA_MEMBRO))
            c.drawCircle(b[0] - d * 0.018, b[1] - d * 0.02, d * 0.025, cheio(BRILHO_MEMBRO))
        if pe is not None:
            c.drawLine(*b, b[0] + pe * d * 0.15, b[1] + d * 0.01, tinta(d * ESP_MEMBRO * 1.1, TINTA_MEMBRO))

    # ---------------------------------------------------------- desenho completo
    def desenha(s, c, cab, d, ang=0.0, maos=None, pes=None, vista='frente', yaw=0.3, expr=None, f=0,
                braco_atras=(False, False), lados_braco=(1, -1), lados_perna=(1, -1), inclina_cab=None, bomba=None):
        P = s.pontos(cab, d, ang)
        if pes is not None:
            for i in range(2): s.membro(c, P['quadris'][i], pes[i], d, s.p['perna'], lados_perna[i], pe=(-1 if yaw < 0 else 1), mao=False)
        if maos is not None:
            for i in range(2):
                if braco_atras[i]: s.membro(c, P['ombros'][i], maos[i], d, 1.0, lados_braco[i])
        inc = inclina_cab if inclina_cab is not None else ang * 0.35
        esp = yaw < 0                                   # a imagem tem o cabelo/nó à esquerda: espelha quando olha para a esquerda
        if not (PELE_ON and pele.desenha_corpo(c, s.nome, vista, cab, d, ang, s.p['larg'], s.p['quadril'], esp)):
            s.corpo(c, cab, d, ang)
        if not (PELE_ON and pele.desenha_cabeca(c, s.nome, vista, cab, d, inc, esp)):
            s.cabeca(c, cab, d, vista, yaw, inc)
        if vista != 'costas' and expr is not None:
            from rosto import rosto
            rosto(c, cab, d, inclina_cab if inclina_cab is not None else ang * 0.35, yaw, expr, s.p, f)
        if bomba is not None: desenha_bomba(c, *bomba)
        if maos is not None:
            for i in range(2):
                if not braco_atras[i]: s.membro(c, P['ombros'][i], maos[i], d, 1.0, lados_braco[i])
        return P

def _v(x, y, w, h):
    p = skia.Path(); p.moveTo(x - w, y - h * 0.1); p.lineTo(x, y + h * 0.5); p.lineTo(x + w, y - h * 0.1); p.close(); return p

def desenha_bomba(c, centro, dd, giro=0.0, pavio=True):
    """Bomba redonda preta brilhante (como a do original), com pavio curto."""
    x, y = centro; r = dd / 2
    sh = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((x - r * 0.35, y - r * 0.4), r * 1.3,
                    [cor('#4a4a55'), cor('#141418'), cor('#050506')], [0.0, 0.55, 1.0]))
    c.drawCircle(x, y, r, sh); c.drawCircle(x, y, r, tinta(max(1.5, dd * 0.03)))
    c.drawOval(skia.Rect.MakeXYWH(x - r * 0.55, y - r * 0.62, r * 0.42, r * 0.26), cheio(skia.Color(255, 255, 255, 150)))
    if pavio:
        a = math.radians(giro - 50); px, py = x + math.cos(a) * r, y + math.sin(a) * r
        c.drawCircle(px, py, r * 0.2, cheio(cor('#2a2a30'))); c.drawCircle(px, py, r * 0.2, tinta(dd * 0.025))
        q = skia.Path(); q.moveTo(px, py); q.quadTo(px + math.cos(a) * r * 0.5, py + math.sin(a) * r * 0.5 - r * 0.1, px + math.cos(a) * r * 0.55 + r * 0.15, py + math.sin(a) * r * 0.6)
        c.drawPath(q, tinta(dd * 0.04, cor('#b08a55')))

# ------------------------------------------------------------------ camada para compor
class Camada:
    def __init__(s, w=W, h=H):
        s.sup = skia.Surface(w, h); s.c = s.sup.getCanvas(); s.c.clear(skia.ColorTRANSPARENT)
    def rgba(s):
        """numpy RGBA (não pré-multiplicado) da camada."""
        img = s.sup.makeImageSnapshot()
        return img.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)

def compor(fundo_bgr_f32, camada, tom=(1, 1, 1), alfa=1.0):
    a = camada.rgba().astype(np.float32); al = a[..., 3:4] / 255 * alfa
    rgb = a[..., [2, 1, 0]] * np.array(tom, np.float32)
    fundo_bgr_f32 *= (1 - al); fundo_bgr_f32 += rgb * al
    return fundo_bgr_f32
