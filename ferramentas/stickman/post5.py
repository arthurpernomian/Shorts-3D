"""Acabamento da abertura dos manequins: desfoque radial nos golpes fortes, vinheta, letreiros do vídeo 2 (barras e fala) e o som do vídeo 2 no mesmo trecho.
Uso: PYTHON_DO_BLENDER post5.py PASTA_PNG SAIDA.mp4   (frames 66 a 161; usa _trab/stickman/letras4_133.3333 e entrega/stickman/09_motivacao_constancia_2K_com_musica.mp4)"""
import sys, os, subprocess
import numpy as np
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); pasta, saida = sys.argv[1:3]; A0, A1 = 66, 161
LET = f'{RAIZ}/_trab/stickman/letras4_133.3333'; VID2 = f'{RAIZ}/entrega/stickman/09_motivacao_constancia_2K_com_musica.mp4'
FORTES = {76: .22, 114: .12, 125: .12, 134: .22}
W, H = (int(x) for x in subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f'{pasta}/{A0:05d}.png'], capture_output=True, text=True).stdout.split(','))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); U, Y = (xx - W / 2) / (W / 2), (yy - H / 2) / (W / 2); VIN = (1 - .30 * np.clip((U ** 2 + (Y * .5625) ** 2 - .55) / 1.2, 0, 1))[..., None]
def ler(c, n): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', c, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgba' if n == 4 else 'rgb24', '-'], capture_output=True).stdout, np.uint8).reshape(H, W, n).astype(np.float32) / 255
def radial(im, k, n=9):
    r = np.zeros_like(im)
    for i in range(n): z = 1 - k * i / n; r += im[(H / 2 + (np.arange(H) - H / 2) * z).astype(int)][:, (W / 2 + (np.arange(W) - W / 2) * z).astype(int)]
    return r / n
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-ss', f'{A0 / 30:.4f}', '-t', f'{(A1 - A0 + 1) / 30:.4f}', '-i', VID2,
                      '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', saida], stdin=subprocess.PIPE)
for f in range(A0, A1 + 1):
    im = ler(f'{pasta}/{f:05d}.png', 3)
    for k, v in FORTES.items():
        if k <= f < k + 3: im = radial(im, v * (1 - (f - k) / 3))
    im = im * VIN; c = f'{LET}/{f:05d}.png'
    if os.path.exists(c): l = ler(c, 4); im = im * (1 - l[..., 3:]) + l[..., :3] * l[..., 3:]
    p.stdin.write((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print('OK', saida)
