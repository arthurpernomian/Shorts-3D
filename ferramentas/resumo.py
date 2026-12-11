import json,sys,numpy as np
for n in sys.argv[1:]:
    d=json.load(open(n+'.json')); F=d['frames']; fps=d['fps']
    hd=np.array([f.get('hd',0) for f in F]); spd=np.array([f.get('spd',0) for f in F]); pix=np.array([f.get('pix',0) for f in F])
    # eventos de troca de plano: corte seco OU chicote (pico de velocidade > 3x mediana)
    ev=[k for k in range(1,len(F)) if (hd[k]>0.25 and hd[k]>3*np.median(hd[max(0,k-6):k+7])) ]
    ev2=[]; 
    for k in ev:
        if not ev2 or k-ev2[-1]>4: ev2.append(k)
    whip=[k for k in range(1,len(F)) if spd[k]>max(2500,5*np.median(spd))]
    w2=[]
    for k in whip:
        if not w2 or k-w2[-1]>6: w2.append(k)
    s=json.load(open(n+'.stt.json')); words=[w for w in s['words'] if w['type']=='word']
    dur=len(F)/fps; speech=words[-1]['end']-words[0]['start']
    allev=sorted(set(ev2)|set(w2)); seg=np.diff([0]+allev+[len(F)])/fps
    print(f"\n## {n}: {dur:.1f}s fps={fps:.2f} palavras={len(words)} ({len(words)/speech*60:.0f} ppm) fala {words[0]['start']:.2f}-{words[-1]['end']:.2f}s")
    print(f" cortes/trocas hist={len(ev2)} chicotes={len(w2)} planos={len(seg)} duracao media plano={seg.mean():.2f}s mediana={np.median(seg):.2f}")
    print(f" velocidade camera px/s: mediana={np.median(spd):.0f} p90={np.percentile(spd,90):.0f}  quadros parados(spd<30)={np.mean(spd<30)*100:.0f}%")
    print(f" brilho medio={np.mean([f['bri'] for f in F]):.0f} sat={np.mean([f['sat'] for f in F]):.0f}")
    print(" chicotes em s:", [round(k/fps,2) for k in w2][:30])
    print(" cortes em s:", [round(k/fps,2) for k in ev2][:40])
