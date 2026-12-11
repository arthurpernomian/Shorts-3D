# Gera ou edita imagem com a API de imagens da OpenAI. Uso: gerar_img.py saida.png "prompt" [ref1.png ref2.png ...]
import sys, json, base64, subprocess, os
out, prompt, refs = sys.argv[1], sys.argv[2], sys.argv[3:]
model = os.environ.get("IMG_MODEL", "gpt-image-1")
if refs:
    cmd = ["curl","-s","https://api.openai.com/v1/images/edits","-H","Authorization: Bearer x",
           "-F",f"model={model}","--form-string",f"prompt={prompt}","-F","size=1024x1536","-F","quality=high"]
    for r in refs: cmd += ["-F", f"image[]=@{r}"]
else:
    cmd = ["curl","-s","https://api.openai.com/v1/images/generations","-H","Authorization: Bearer x","-H","Content-Type: application/json",
           "-d", json.dumps({"model":model,"prompt":prompt,"size":"1024x1536","quality":"high"})]
r = json.loads(subprocess.run(cmd, capture_output=True, text=True).stdout)
if "data" not in r: print("ERRO", out, json.dumps(r)[:400]); sys.exit(1)
open(out,"wb").write(base64.b64decode(r["data"][0]["b64_json"])); print("ok", out)
