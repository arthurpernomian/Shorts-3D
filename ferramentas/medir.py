# Medição frame a frame: todos os frames na taxa nativa.
import cv2, numpy as np, json, sys
src, out = sys.argv[1], sys.argv[2]
cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS)
prev_h = prev_g = None; rows = []; i = 0
while True:
    ok, f = cap.read()
    if not ok: break
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    h = cv2.calcHist([hsv],[0,1,2],None,[16,8,8],[0,180,0,256,0,256]); cv2.normalize(h,h)
    g = cv2.cvtColor(cv2.resize(f,(270,480)), cv2.COLOR_BGR2GRAY)  # fluxo em 1/4 (velocidade reescalada para px da resolução cheia)
    r = {"f":i,"t":round(i/fps,4),"bri":float(hsv[...,2].mean()),"sat":float(hsv[...,1].mean()),
         "rgb":[float(x) for x in f.reshape(-1,3).mean(0)[::-1]]}
    if prev_h is not None:
        r["hd"] = float(cv2.compareHist(prev_h,h,cv2.HISTCMP_BHATTACHARYYA))
        fl = cv2.calcOpticalFlowFarneback(prev_g,g,None,0.5,3,15,3,5,1.2,0)
        dx, dy = fl[...,0]*4, fl[...,1]*4
        yy, xx = np.mgrid[0:480,0:270]; rx, ry = xx-135, yy-240; n = np.sqrt(rx**2+ry**2)+1e-6
        r["dx"]=float(dx.mean()*fps); r["dy"]=float(dy.mean()*fps)
        r["spd"]=float(np.sqrt(dx**2+dy**2).mean()*fps); r["rad"]=float(((dx*rx+dy*ry)/n).mean()*fps)
        r["pix"]=float(np.abs(g.astype(int)-prev_g.astype(int)).mean())
    rows.append(r); prev_h, prev_g = h, g; i += 1
# cortes: salto de histograma isolado
hd = np.array([r.get("hd",0) for r in rows])
cuts = [r["f"] for k,r in enumerate(rows) if k>0 and hd[k]>0.35 and hd[k]>3*np.median(hd[max(0,k-5):k+6])]
json.dump({"fps":fps,"n":len(rows),"cuts":cuts,"frames":rows}, open(out,"w"))
print(src, "frames", len(rows), "cortes", len(cuts))
