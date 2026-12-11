# Troca a narração: monta timing.json novo (STT por frase) e remapeia todos os tempos do plano e do rig de ações
# pelas palavras (o mesmo roteiro, palavra i velha -> palavra i nova).
# Uso: python3 retemporizar.py voz_dir plano_velho.json plano_novo.json timing_novo.json rig_acoes_velho.json rig_acoes_novo.json
import json, sys, subprocess, numpy as np
VD, PV, PN, TN, RV, RN = sys.argv[1:7]
P = json.load(open(PV)); TV = json.load(open(P["timing"]))
t, parts, words = 0.15, [], []
for i in range(1, 7):
    w = f"c0{i}.wav"; dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{VD}/{w}"], capture_output=True, text=True).stdout)
    parts.append([w, round(t, 3)])
    for x in json.load(open(f"{VD}/c0{i}.stt.json"))["words"]:
        if x.get("type") == "word": words.append({"w": x["text"], "s": round(t + x["start"], 3), "e": round(t + x["end"], 3)})
    t += dur
dur = round(t + 0.35, 2)
json.dump({"dur": dur, "parts": parts, "words": words}, open(TN, "w"), ensure_ascii=False, indent=0)
assert len(words) == len(TV["words"]), (len(words), len(TV["words"]))
xo = [0.0] + [w["s"] for w in TV["words"]] + [TV["dur"]]; xn = [0.0] + [w["s"] for w in words] + [dur]
f = lambda v: round(float(np.interp(v, xo, xn)), 3)
for s in P["shots"]:
    s["t0"], s["t1"] = f(s["t0"]), f(s["t1"])
    for fx in s.get("fx", []): fx["t"] = f(fx["t"])
    if "troca" in s: s["troca"][0] = f(s["troca"][0])
P["shots"][-1]["t1"] = dur
for so in P.get("sons", []): so["t"] = f(so["t"])
for a in P.get("ambientes", []): a["t0"], a["t1"] = f(a["t0"]), f(a["t1"])
tr = P.get("trilha")
if tr: tr["automacao"] = [[f(a), b] for a, b in tr["automacao"]]
P["timing"] = TN; P["voz_dir"] = VD
R = json.load(open(RV))
for k, lst in R.get("_acoes", {}).items():
    for ac in lst: ac["t0"] = f(ac["t0"])
json.dump(R, open(RN, "w"), ensure_ascii=False, indent=1); P["rig_acoes"] = RN
json.dump(P, open(PN, "w"), ensure_ascii=False, indent=1)
print("dur", dur, "palavras", len(words), "ppm", round(len(words) / (words[-1]["e"] - words[0]["s"]) * 60))
