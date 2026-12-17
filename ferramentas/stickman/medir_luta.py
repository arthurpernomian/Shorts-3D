"""Mede o movimento de um vídeo de luta, em todos os frames, só com ffmpeg e numpy.
Uso: PYTHON_DO_BLENDER medir_luta.py VIDEO SAIDA.json [recorte ffmpeg w:h:x:y]
Por frame: câmera (dx, dy em % da largura, zoom em %, giro em graus), ação (movimento que sobra depois de tirar a câmera, em % da largura),
troca (diferença média para o frame anterior), brilho, saturação, corte e parado (desenho repetido)."""
import numpy as np, subprocess, sys, json
W, H, J = 320, 180, 64
src, out = sys.argv[1:3]; crop = f'crop={sys.argv[3]},' if len(sys.argv) > 3 else ''
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'{crop}scale={W}:{H}:flags=area', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
xs = np.arange(0, W - J + 1, 32); ys = np.array([0, 29, 58, 87, 116]); cx = np.array([x + J / 2 - W / 2 for y in ys for x in xs]); cy = np.array([y + J / 2 - H / 2 for y in ys for x in xs])
jan = np.outer(np.hanning(J), np.hanning(J)); blocos = lambda g: np.stack([g[y:y + J, x:x + J] for y in ys for x in xs])
def prep(g): b = blocos(g); b = (b - b.mean((1, 2), keepdims=True)); return np.fft.rfft2(b * jan), b.std((1, 2))
def par(v, k):   # pico com fração de pixel
    a, b, c = v; d = a - 2 * b + c; return k + (.5 * (a - c) / d if abs(d) > 1e-9 else 0)
L = []; A = None; i = 0
while True:
    r = p.stdout.read(W * H * 3)
    if len(r) < W * H * 3: break
    c = np.frombuffer(r, np.uint8).reshape(H, W, 3).astype(np.float32); g = c @ np.array([.299, .587, .114], np.float32); F, s = prep(g); h = np.histogram(g, 32, (0, 255))[0] / g.size
    d = dict(f=i, brilho=float(g.mean()), sat=float((c.max(2) - c.min(2)).mean()), dx=0., dy=0., zoom=0., giro=0., acao=0., troca=0., corte=False)
    if A is not None:
        g0, F0, s0, h0 = A; d['troca'] = float(np.abs(g - g0).mean()); dh = float(np.abs(h - h0).sum())
        R = F * np.conj(F0); q = np.fft.irfft2(R / (np.abs(R) + 1e-3 * np.abs(R).max((1, 2), keepdims=True) + 1e-6), s=(J, J)); k = q.reshape(len(q), -1).argmax(1); py, px = k // J, k % J; pico = q.reshape(len(q), -1).max(1)
        v = np.array([(par([q[n, py[n], (px[n] + e) % J] for e in (-1, 0, 1)], px[n]), par([q[n, (py[n] + e) % J, px[n]] for e in (-1, 0, 1)], py[n])) for n in range(len(q))]); v = np.where(v > J / 2, v - J, v)
        ok = (s > 4) & (s0 > 4) & (pico > .05); conf = float(ok.mean())
        d['corte'] = bool((d['troca'] > 22 and dh > .55 and np.median(pico) < .16))
        if ok.sum() >= 6 and not d['corte']:
            # semelhança (deslocamento, zoom, giro) com descarte dos blocos que seguem o personagem
            X, Y, V = cx[ok], cy[ok], v[ok]; u = np.ones(len(X), bool)
            for _ in range(5):
                M = np.r_[np.c_[np.ones(u.sum()), 0 * X[u], X[u], -Y[u]], np.c_[0 * X[u], np.ones(u.sum()), Y[u], X[u]]]; t = np.linalg.lstsq(M, np.r_[V[u, 0], V[u, 1]], rcond=None)[0]
                e = np.hypot(V[:, 0] - t[0] - t[2] * X + t[3] * Y, V[:, 1] - t[1] - t[2] * Y - t[3] * X); lim = max(.6, 1.6 * np.median(e)); u = e < lim
                if u.sum() < 5: u = e <= np.sort(e)[4]
            d.update(dx=float(t[0] / W * 100), dy=float(t[1] / W * 100), zoom=float(t[2] * 100), giro=float(np.degrees(t[3])), acao=float(np.sort(e)[-max(3, len(e) // 5):].mean() / W * 100), conf=conf)
        d['parado'] = bool(d['troca'] < .9)
    L.append(d); A = (g, F, s, h); i += 1
json.dump(L, open(out, 'w')); n = len(L); print(src, n, 'frames | cortes', sum(x['corte'] for x in L), '| parados', round(100 * sum(x.get('parado', False) for x in L) / n), '%')
