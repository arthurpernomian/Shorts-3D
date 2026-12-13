# Expressões, no vocabulário medido no original frame a frame (APRENDIZADOS.md, "biblioteca de expressões"):
# olhos: normal, ponto, tedio, feliz, susto, fechado, aperto (> <), alivio (∪ ∪), bravo
# sobrancelhas: tedio, bravo (V), preocupado, None
# boca: nada, linha, smirk, o, aberta, sorriso, dentes (grade), grito, fala (abre 0..1)
# extras: suor (gota azul), tremor (traços em volta da cabeça), raiva (veia vermelha em "#"), blush
import math, skia
from boneco import tinta, cheio, cor, TINTA

LINGUA = cor('#c8434f'); BOCA = cor('#3a1418'); DENTE = cor('#fbf8f2')

def rosto(c, cab, d, inclina, yaw, e, perfil=None, f=0):
    R = d / 2; yaw = max(-0.6, min(0.6, yaw)); e = dict(e)
    c.save(); c.translate(*cab); c.rotate(inclina)
    ox = yaw * d * 0.42                       # o rosto inteiro desliza para o lado em que olha
    lw = d * 0.03
    # blush suave nas bochechas (o original tem uma mancha rosada)
    if e.get('blush', True):
        bl = skia.Paint(AntiAlias=True, Color=cor('#e9a0a0', 70), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, d * 0.03))
        c.drawOval(skia.Rect.MakeXYWH(ox - d * 0.33, d * 0.04, d * 0.13, d * 0.07), bl)
    c.save(); c.translate(ox, 0); c.scale(1.32, 1.32); c.translate(-ox, 0)   # traços grandes como no original
    olhos = e.get('olhos', 'normal'); ol = e.get('olhar', (0, 0))
    sep = d * 0.15 * (1 - abs(yaw) * 0.35)
    for lado in (-1, 1):
        x = ox + lado * sep + (d * 0.02 * yaw if lado * yaw > 0 else 0); y = -d * 0.02
        esc = 1 - 0.25 * max(0, -lado * yaw)  # o olho do lado de lá fica menor
        if olhos == 'normal' or olhos == 'bravo':
            c.drawOval(skia.Rect.MakeXYWH(x - d * 0.03 * esc, y - d * 0.045, d * 0.06 * esc, d * 0.09), cheio(TINTA))
        elif olhos == 'ponto':
            c.drawCircle(x, y, d * 0.032 * esc, cheio(TINTA))
        elif olhos == 'tedio':
            p = skia.Path(); w = d * 0.05 * esc
            p.moveTo(x - w, y - d * 0.005); p.lineTo(x + w, y - d * 0.005); p.quadTo(x + w, y + d * 0.05, x, y + d * 0.05); p.quadTo(x - w, y + d * 0.05, x - w, y - d * 0.005)
            c.drawPath(p, cheio(TINTA)); c.drawLine(x - w * 1.25, y - d * 0.01, x + w * 1.25, y - d * 0.012, tinta(lw * 1.1))
        elif olhos == 'feliz':
            p = skia.Path(); p.moveTo(x - d * 0.05, y + d * 0.015); p.quadTo(x, y - d * 0.06, x + d * 0.05, y + d * 0.015); c.drawPath(p, tinta(lw * 1.1))
        elif olhos == 'alivio':
            p = skia.Path(); p.moveTo(x - d * 0.05, y - d * 0.01); p.quadTo(x, y + d * 0.045, x + d * 0.05, y - d * 0.01); c.drawPath(p, tinta(lw))
        elif olhos == 'susto':
            r = d * 0.075 * esc
            c.drawCircle(x, y, r, cheio(cor('#ffffff'))); c.drawCircle(x, y, r, tinta(lw * 0.8))
            c.drawCircle(x + ol[0] * r * 0.4, y + ol[1] * r * 0.4, d * 0.02, cheio(TINTA))
        elif olhos in ('fechado', 'pisca'):
            c.drawLine(x - d * 0.05, y, x + d * 0.05, y, tinta(lw))
        elif olhos == 'aperto':     # > <
            k = -lado; p = skia.Path(); p.moveTo(x - k * d * 0.045, y - d * 0.04); p.lineTo(x + k * d * 0.04, y); p.lineTo(x - k * d * 0.045, y + d * 0.04)
            c.drawPath(p, tinta(lw))
        # sobrancelhas
        sob = e.get('sob', {'tedio': 'tedio', 'bravo': 'bravo', 'normal': 'normal'}.get(olhos))
        if sob:
            ang = {'tedio': 6, 'bravo': 28, 'normal': 0, 'preocupado': -22, 'alta': -4}.get(sob, 0) if not isinstance(sob, (int, float)) else sob
            yb = y - d * (0.115 if sob != 'alta' else 0.16); a = math.radians(ang)
            dx, h = math.cos(a) * d * 0.065, math.sin(a) * d * 0.065   # ang > 0: ponta de dentro desce (V)
            c.drawLine(x - lado * dx, yb + h, x + lado * dx, yb - h, tinta(d * 0.04))
    # boca
    boca = e.get('boca', 'linha'); bx = ox * 1.1 + d * 0.02 * yaw; by = d * 0.2; abre = e.get('abre', 0.5)
    if boca == 'linha':
        c.drawLine(bx - d * 0.035, by, bx + d * 0.035, by, tinta(lw))
    elif boca == 'smirk':
        p = skia.Path(); p.moveTo(bx - d * 0.04, by + d * 0.005); p.quadTo(bx + d * 0.01, by + d * 0.02, bx + d * 0.05, by - d * 0.02); c.drawPath(p, tinta(lw))
    elif boca == 'o':
        r = skia.Rect.MakeXYWH(bx - d * 0.025, by - d * 0.02, d * 0.05, d * 0.045)
        c.drawOval(r, cheio(BOCA)); c.drawOval(skia.Rect.MakeXYWH(bx - d * 0.015, by + d * 0.0, d * 0.03, d * 0.02), cheio(LINGUA)); c.drawOval(r, tinta(lw * 0.7))
    elif boca in ('aberta', 'fala', 'grito', 'sorriso'):
        w = d * {'aberta': 0.06, 'fala': 0.055, 'grito': 0.06, 'sorriso': 0.11}[boca]
        h = d * ({'aberta': 0.07, 'grito': 0.14, 'sorriso': 0.06}.get(boca, 0.02 + 0.06 * abre))
        p = skia.Path()
        if boca == 'grito': p.addOval(skia.Rect.MakeXYWH(bx - w, by - h * 0.35, 2 * w, h))
        else: p.moveTo(bx - w, by - h * 0.2); p.lineTo(bx + w, by - h * 0.2); p.quadTo(bx + w, by + h, bx, by + h); p.quadTo(bx - w, by + h, bx - w, by - h * 0.2)
        c.drawPath(p, cheio(BOCA))
        c.save(); c.clipPath(p, doAntiAlias=True)
        c.drawOval(skia.Rect.MakeXYWH(bx - w * 0.6, by + h * 0.35, w * 1.2, h), cheio(LINGUA))
        if boca in ('sorriso', 'fala', 'aberta'): c.drawRect(skia.Rect.MakeLTRB(bx - w, by - h, bx + w, by - h * 0.2 + h * 0.28), cheio(DENTE))
        c.restore(); c.drawPath(p, tinta(lw * 0.75))
    elif boca == 'dentes':      # dentes cerrados em grade
        w = d * 0.08 * (1 + 0.3 * abre); h = d * 0.055
        r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx - w, by - h / 2, bx + w, by + h / 2), h * 0.45, h * 0.45)
        c.drawRRect(r, cheio(DENTE))
        c.save(); c.clipRRect(r, doAntiAlias=True)
        for i in range(-2, 3): c.drawLine(bx + i * w / 3, by - h, bx + i * w / 3, by + h, tinta(lw * 0.35))
        c.drawLine(bx - w, by, bx + w, by, tinta(lw * 0.35)); c.restore()
        c.drawRRect(r, tinta(lw * 0.75))
    if perfil and perfil.get('bigode'):
        for lado in (-1, 1):
            p = skia.Path(); p.moveTo(bx, by - d * 0.06); p.quadTo(bx + lado * d * 0.06, by - d * 0.07, bx + lado * d * 0.1, by - d * 0.035)
            c.drawPath(p, tinta(d * 0.028))
    c.restore()
    # extras
    if e.get('suor'):
        sx, sy = (R * 0.8 if yaw >= 0 else -R * 0.8), -R * 0.2; s = d * 0.11
        g = skia.Path(); g.moveTo(sx, sy - s); g.cubicTo(sx + s * 0.9, sy, sx + s * 0.6, sy + s * 0.9, sx, sy + s * 0.9); g.cubicTo(sx - s * 0.6, sy + s * 0.9, sx - s * 0.9, sy, sx, sy - s)
        c.drawPath(g, cheio(cor('#9fd3f2'))); c.drawPath(g, tinta(d * 0.018, cor('#2a5d86')))
        c.drawOval(skia.Rect.MakeXYWH(sx - s * 0.25, sy + s * 0.1, s * 0.18, s * 0.35), cheio(cor('#ffffff', 200)))
    if e.get('tremor'):
        j = (f % 4) * 0.02
        for a in (200, 225, 320, 345, 160):
            r1, r2 = R * (1.15 + j), R * (1.32 + j); t = math.radians(a)
            c.drawLine(math.cos(t) * r1, math.sin(t) * r1, math.cos(t) * r2, math.sin(t) * r2, tinta(d * 0.022))
    if e.get('raiva'):            # veia de raiva: quatro lóbulos vermelhos cheios com contorno, pulsando
        vx, vy = (R * 0.62 if yaw >= 0 else -R * 0.62), -R * 0.22; s = d * 0.16 * (1 + 0.1 * math.sin(f * 1.3))   # têmpora do lado para onde olha, abaixo da aba (medido no 437–466)
        for k in range(4):
            a = math.radians(45 + 90 * k); cx, cy = vx + math.cos(a) * s * 0.62, vy + math.sin(a) * s * 0.62
            p = skia.Path(); p.moveTo(vx + math.cos(a + 0.9) * s * 0.25, vy + math.sin(a + 0.9) * s * 0.25)
            p.quadTo(cx + math.cos(a + 1.3) * s * 0.75, cy + math.sin(a + 1.3) * s * 0.75, cx + math.cos(a) * s * 0.35, cy + math.sin(a) * s * 0.35)
            p.quadTo(cx + math.cos(a - 1.3) * s * 0.75, cy + math.sin(a - 1.3) * s * 0.75, vx + math.cos(a - 0.9) * s * 0.25, vy + math.sin(a - 0.9) * s * 0.25)
            p.close(); c.drawPath(p, cheio(cor('#e0262c'))); c.drawPath(p, tinta(d * 0.022))
            c.drawCircle(cx - s * 0.08, cy - s * 0.1, s * 0.07, cheio(cor('#ff9a9a')))
    c.restore()
