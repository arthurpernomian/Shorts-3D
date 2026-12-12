# Esqueleto frame a frame do original (samurai, frames 0–468): mãos, quadril, pés e bomba de cada personagem.
# Pontos marcados à mão em frames-chave (grade em coordenadas de tela 1080x1920) e acompanhados por fluxo óptico
# (Lucas-Kanade) em todos os frames entre eles: ida a partir da marcação anterior, volta a partir da seguinte,
# misturadas pela distância no tempo. Se o fluxo se perde, usa a reta entre as marcações.
# mE = mão do lado esquerdo da tela, mD = mão do lado direito; pE/pD = pés; q = quadril (base do corpo); b = bomba.
import cv2, numpy as np, json, os
SRC = '_trab/frames/rick_samurai_thunder'
SAIDA = 'desmontagens/dados/samurai_esqueleto.json'
N = None
MARCAS = {
 'heroi_p1': (0, 24, {
   0: dict(mE=(290, 1065), mD=(770, 1030), q=(490, 1170), pE=(300, 1430), pD=(580, 1450), b=(250, 1070)),
   6: dict(mE=(175, 885), mD=(750, 1010), q=(430, 1160), pE=(350, 1420), pD=(460, 1440), b=(140, 860)),
   12: dict(mE=(190, 1160), mD=(710, 1040), q=(340, 1190), pE=(300, 1490), pD=(360, 1420), b=(140, 1170)),
   15: dict(mE=(350, 1325), mD=(712, 1112), q=(400, 1237), pE=(237, 1512), pD=(375, 1450), b=(312, 1362)),
   18: dict(mE=(600, 1395), mD=(690, 1215), q=(420, 1310), pE=(207, 1462), pD=(470, 1462), b=(620, 1437)),
   21: dict(mE=(677, 1387), mD=(665, 1175), q=(365, 1300), pE=(177, 1425), pD=(465, 1462), b=(1028, 1470)),
   24: dict(mE=(610, 1137), mD=(572, 1250), q=(360, 1300), pE=(172, 1425), pD=(485, 1475)),
 }),
 'heroi_muralha': (199, 265, {
   199: dict(mD=(428, 1457), q=(314, 1486), b=(471, 1486)),
   205: dict(mD=(477, 1171), q=(348, 1171), pE=(380, 1614), pD=(410, 1600), b=(548, 1128)),
   212: dict(mD=(511, 1043), q=(354, 1000), pE=(397, 1443), pD=(440, 1428), b=(554, 971)),
   225: dict(mD=(517, 986), q=(374, 957), pE=(405, 1425), pD=(445, 1415), b=(574, 928)),
   238: dict(mD=(500, 1014), q=(400, 986), pE=(428, 1414), pD=(471, 1400), b=(543, 986)),
   242: dict(mD=(560, 820), q=(405, 980), b=(620, 786)),
   247: dict(mD=(668, 728), q=(411, 971), pE=(428, 1414), pD=(474, 1408), b=(683, 628)),
   260: dict(mD=(674, 714), q=(411, 971), pE=(428, 1405), pD=(470, 1400), b=(689, 628)),
 }),
 'heroi_tenda': (266, 372, {
   274: dict(mD=(643, 829), q=(457, 1157), pE=(457, 1486), pD=(543, 1500), b=(629, 757)),
   286: dict(mD=(363, 1086), q=(263, 1257), pE=(249, 1529), pD=(334, 1514), b=(420, 1071)),
   300: dict(mD=(397, 1171), q=(283, 1257), pE=(269, 1500), pD=(311, 1514), b=(440, 1171)),
   306: dict(mD=(417, 1171), q=(289, 1271), pE=(260, 1500), pD=(317, 1514)),
   312: dict(mD=(329, 1114), q=(286, 1271), pE=(243, 1557), pD=(286, 1543)),
   320: dict(mD=(363, 1186), q=(263, 1286), pE=(234, 1529), pD=(277, 1543)),
   335: dict(mD=(369, 1186), q=(269, 1271), pE=(240, 1529), pD=(283, 1543)),
   350: dict(mD=(360, 1186), q=(260, 1271), pE=(231, 1514), pD=(289, 1529)),
   355: dict(mD=(367, 1183), q=(267, 1267), pE=(217, 1567), pD=(267, 1567)),
   359: dict(mD=(403, 1183)), 364: dict(mD=(340, 1150)), 368: dict(mD=(293, 1150)),
   372: dict(mE=(330, 1217), mD=(413, 1183), q=(247, 1283), pE=(230, 1567), pD=(280, 1567), b=(380, 1200)),
 }),
 'capitao_tenda': (276, 372, {
   286: dict(mE=(720, 1029), q=(891, 1200), pE=(791, 1543), pD=(934, 1600)),
   300: dict(mD=(869, 1029), q=(754, 1257), pE=(697, 1557), pD=(783, 1600)),
   306: dict(mE=(631, 1100), q=(760, 1257)),
   312: dict(mE=(557, 1114), mD=(686, 1100), q=(743, 1214), pE=(729, 1557), pD=(829, 1571), b=(614, 1043)),
   320: dict(mE=(606, 1143), mD=(691, 1129), q=(749, 1271), pE=(691, 1543), pD=(806, 1586), b=(649, 1100)),
   335: dict(mE=(597, 1143), mD=(697, 1143), q=(754, 1257), pE=(697, 1557), pD=(797, 1586), b=(640, 1114)),
   350: dict(mE=(631, 1157), mD=(760, 1129), q=(746, 1257), pE=(703, 1557), pD=(774, 1586), b=(603, 1143)),
   355: dict(mE=(600, 1167), mD=(683, 1067), q=(733, 1233), pE=(717, 1567), pD=(800, 1583), b=(650, 1050)),
   359: dict(mE=(620, 1100), mD=(720, 1167), b=(587, 1050)),
   364: dict(mE=(607, 1067), mD=(673, 1133), b=(507, 1050)),
   368: dict(mE=(543, 1100), b=(393, 1100)),
   372: dict(mE=(547, 1100), q=(713, 1250), pE=(697, 1583), pD=(780, 1600)),
 }),
 'heroi_final': (373, 468, {
   376: dict(q=(400, 1400), pE=(300, 1717), pD=(467, 1767), b=(533, 1183)),
   392: dict(q=(387, 1433)),
   406: dict(mD=(357, 1217), q=(240, 1367), pE=(223, 1633), pD=(273, 1667), b=(390, 1200)),
   420: dict(mD=(327, 1067), q=(210, 1267), b=(377, 1050)),
   436: dict(q=(230, 1217), pE=(263, 1467), pD=(300, 1480), b=(447, 1117)),
   444: dict(q=(317, 1217), pE=(317, 1483), pD=(367, 1500), b=(467, 1167)),
   450: dict(q=(320, 1217), pE=(320, 1467), pD=(403, 1467)),
   456: dict(q=(323, 1150), pE=(290, 1317), pD=(357, 1300), b=(490, 1083)),
   462: dict(q=(293, 1117), pE=(310, 1300), pD=(377, 1283), b=(427, 1000)),
   468: dict(q=(297, 1033), pE=(297, 1217), pD=(330, 1200), b=(380, 983)),
 }),
 'capitao_final': (373, 468, {
   376: dict(q=(767, 1200), pE=(717, 1500), pD=(833, 1500)),
   392: dict(q=(770, 1200), pE=(703, 1467), pD=(837, 1467)),
   406: dict(mD=(857, 983), q=(640, 1200), pE=(590, 1450), pD=(723, 1467)),
   420: dict(q=(643, 1183), pE=(593, 1433), pD=(727, 1450)),
   436: dict(mE=(597, 617), mD=(963, 733), q=(713, 1167), pE=(663, 1433), pD=(780, 1450)),
   444: dict(mE=(500, 833), mD=(883, 1033), q=(717, 1183), pE=(683, 1433), pD=(800, 1433)),
   450: dict(mE=(503, 833)),
   456: dict(mE=(507, 833), mD=(857, 1017)),
   462: dict(mE=(510, 833), mD=(860, 1017)),
   468: dict(mE=(513, 833), mD=(863, 1000)),
 }),
}
PONTOS = ['mE', 'mD', 'q', 'pE', 'pD', 'b']
_cinza = {}
def cinza(f):
    if f not in _cinza: _cinza[f] = cv2.cvtColor(cv2.imread(f'{SRC}/{f:05d}.jpg'), cv2.COLOR_BGR2GRAY)
    return _cinza[f]
LK = dict(winSize=(41, 41), maxLevel=3, criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 30, 0.01))

def seguir(p, a, b):
    """Acompanha o ponto p do frame a até o frame b (a<b ida, a>b volta). Devolve {frame: (x,y) ou None}."""
    out = {a: p}; passo = 1 if b > a else -1; cur = np.array([[p]], np.float32)
    for f in range(a + passo, b + passo, passo):
        nxt, st, err = cv2.calcOpticalFlowPyrLK(cinza(f - passo), cinza(f), cur, None, **LK)
        if st is None or not st[0][0] or err[0][0] > 25: break
        cur = nxt; out[f] = tuple(map(float, nxt[0][0]))
    return out

def medir():
    res = {}
    for ator, (ini, fim, marcas) in MARCAS.items():
        res[ator] = {}
        for pt in PONTOS:
            ks = sorted(f for f, d in marcas.items() if d.get(pt) is not None)
            serie = {}
            for a, b in zip(ks, ks[1:]):
                pa, pb = marcas[a][pt], marcas[b][pt]
                ida, volta = seguir(pa, a, b), seguir(pb, b, a)
                for f in range(a, b + 1):
                    w = (f - a) / (b - a); lin = (pa[0] + (pb[0] - pa[0]) * w, pa[1] + (pb[1] - pa[1]) * w)
                    i, v = ida.get(f), volta.get(f)
                    # o fluxo dá a forma do movimento; a soma dos erros some nas marcações
                    if i is not None and v is not None:
                        x = (i[0] * (1 - w) + v[0] * w, i[1] * (1 - w) + v[1] * w)
                    else: x = i or v or lin
                    if np.hypot(x[0] - lin[0], x[1] - lin[1]) > 90: x = lin
                    serie[f] = [round(x[0], 1), round(x[1], 1)]
            if len(ks) == 1: serie[ks[0]] = list(marcas[ks[0]][pt])
            if ks:   # perto do início/fim do plano (até 15 frames) o ponto fica parado na marcação mais próxima
                for f in range(max(ini, ks[0] - 15), ks[0]): serie[f] = serie[ks[0]]
                for f in range(ks[-1] + 1, min(fim, ks[-1] + 15) + 1): serie[f] = serie[ks[-1]]
            res[ator][pt] = {str(f): serie[f] for f in sorted(serie)}
    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    json.dump({'nota': 'pontos em pixels de tela do original (1080x1920), por frame', 'atores': res}, open(SAIDA, 'w'))
    return res

if __name__ == '__main__':
    r = medir()
    for a, d in r.items(): print(a, {p: len(v) for p, v in d.items()})
