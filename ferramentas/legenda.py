"""Legenda estilo Rick Clips: texto branco com contorno preto, linha de base perto de y=1376 (72% da altura)."""
import cv2, numpy as np, subprocess
Y0,Y1=1270,1430
def capmask(im):
    band=im[Y0:Y1]; hsv=cv2.cvtColor(band,cv2.COLOR_BGR2HSV)
    white=((hsv[...,2]>215)&(hsv[...,1]<50)).astype(np.uint8)
    black=(hsv[...,2]<70).astype(np.uint8)
    near=cv2.dilate(black,np.ones((7,7),np.uint8))
    m=(white&near)*255
    n,lab,st,cen=cv2.connectedComponentsWithStats(m)
    comps=[(k,*st[k],cen[k]) for k in range(1,n) if 14<=st[k][3]<=66 and st[k][4]>=30 and st[k][2]<=90]
    keep=np.zeros_like(m)
    if not comps: return keep
    # linha de base: y do fundo dos componentes perto do centro horizontal
    best=None
    for c in comps:
        k,x,y,w,h,a,(cx,cy)=c
        if not 300<cx<780: continue
        row=[d for d in comps if abs((d[2]+d[4])-(y+h))<=8]
        score=sum(d[5] for d in row)
        if best is None or score>best[0]: best=(score,row)
    if best is None: return keep
    row=sorted(best[1],key=lambda d:d[1])
    # encadear a partir do componente mais perto do centro, lacunas < 45 px
    xs=[(d[1],d[1]+d[3]) for d in row]
    ci=min(range(len(row)),key=lambda i:abs(row[i][6][0]-540))
    L=R=ci
    while L>0 and xs[L][0]-xs[L-1][1]<45: L-=1
    while R<len(row)-1 and xs[R+1][0]-xs[R][1]<45: R+=1
    for d in row[L:R+1]: keep[lab==d[0]]=255
    return keep
def ocr(im):
    m=capmask(im); ys,xs=np.nonzero(m)
    if len(xs)<150: return '',None
    x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    crop=255-m[max(0,y0-8):y1+8,max(0,x0-8):x1+8]
    crop=cv2.copyMakeBorder(crop,20,20,20,20,cv2.BORDER_CONSTANT,value=255)
    cv2.imwrite('/tmp/claude-0/s/194477316692/scratchpad/ocr.png',crop)
    t=subprocess.run(['tesseract','/tmp/claude-0/s/194477316692/scratchpad/ocr.png','-','--psm','7'],capture_output=True,text=True).stdout.strip()
    return t,(int(x0),int(y0+Y0),int(x1),int(y1+Y0))
def caixa_legenda(im):
    m = capmask(im); ys, xs = np.nonzero(m)
    if len(xs) < 150: return None
    return [int(xs.min()), int(ys.min() + Y0), int(xs.max()), int(ys.max() + Y0)]
