# Gera uma frase por vez (com previous_text/next_text) e confere com STT.
import json, sys, subprocess, urllib.request
voz, frases_arq, saida = sys.argv[1], sys.argv[2], sys.argv[3]
fr = [l.strip() for l in open(frases_arq, encoding='utf-8') if l.strip()]
for i, t in enumerate(fr):
    body = {"text": t, "model_id": "eleven_v4", "language_code": "pt",
            "previous_text": " ".join(fr[:i])[-400:], "next_text": " ".join(fr[i+1:])[:400]}
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voz}?output_format=mp3_44100_128",
        data=json.dumps(body).encode(), headers={"xi-api-key": "x", "Content-Type": "application/json"})
    open(f"{saida}/f{i+1:02d}.mp3", "wb").write(urllib.request.urlopen(req).read())
    print("ok", i+1, t)
