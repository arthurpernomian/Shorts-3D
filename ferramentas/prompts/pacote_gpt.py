"""Gera o pacote para o ChatGPT a partir de um arquivo de prompts .md.
Para cada bloco '### ID: título' com 'Anexe:' e um bloco ``` ... ```:
  - ID_titulo.txt  (só o prompt, texto puro, para anexar ou colar no ChatGPT)
  - as imagens de referência citadas, copiadas soltas (jpg)
  - GUIA.pdf com a ordem, cada prompt e as miniaturas das referências a anexar.
Uso: python3 ferramentas/prompts/pacote_gpt.py PROMPTS.md PASTA_REFS SAIDA
"""
import re, sys, os, shutil, unicodedata
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, Preformatted, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm

md, refs, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
txt = open(md, encoding='utf-8').read()
blocos = re.split(r'\n### ', txt)
st = getSampleStyleSheet()
pre = ParagraphStyle('pre', fontName='Courier', fontSize=7.5, leading=9.5)
story = [Paragraph('Pacote de prompts para o ChatGPT', st['Title']),
         Paragraph('Para cada item: abra o arquivo .txt (ou copie o texto abaixo), anexe as imagens indicadas e envie. '
                   'As imagens de referência estão soltas na mesma pasta (R_*.jpg).', st['Normal']), Spacer(1, 10)]
def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^A-Za-z0-9]+', '_', s).strip('_')[:60]
n = 0
for b in blocos[1:]:
    titulo = b.split('\n', 1)[0].strip()
    m = re.search(r'```\n(.*?)\n```', b, re.S)
    if not m: continue
    prompt = m.group(1).strip()
    anexe = re.search(r'Anexe:\s*(.*)', b)
    anexe = anexe.group(1).strip() if anexe else ''
    nota = b[m.end():].split('\n---')[0].strip()
    n += 1
    nome = f'{n:02d}_{slug(titulo)}.txt'
    open(os.path.join(out, nome), 'w', encoding='utf-8').write(prompt + '\n')
    imgs = re.findall(r'(R_\d+\.jpg)', anexe)
    for im in imgs: shutil.copy(os.path.join(refs, im), out)
    story += [Paragraph(f'{n}. {titulo}', st['Heading2']),
              Paragraph(f'<b>Arquivo:</b> {nome}', st['Normal']),
              Paragraph(f'<b>Anexe:</b> {anexe.replace("`", "")}', st['Normal'])]
    if imgs:
        story.append(Table([[Image(os.path.join(refs, im), width=3*cm, height=5.33*cm) for im in imgs]], hAlign='LEFT'))
    story += [Spacer(1, 4), Preformatted(prompt, pre, maxLineLength=110)]
    if nota: story.append(Paragraph(nota.replace('`', '').replace('**', ''), st['Italic']))
    story.append(PageBreak())
SimpleDocTemplate(os.path.join(out, '00_GUIA.pdf'), pagesize=A4, leftMargin=1.5*cm, rightMargin=1.5*cm,
                  topMargin=1.5*cm, bottomMargin=1.5*cm).build(story)
print(n, 'prompts')
