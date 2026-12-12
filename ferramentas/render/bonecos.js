// Bonecos 2D próprios do canal, desenhados em canvas: cabeça branca grande com contorno preto,
// corpo em cor chapada e membros de traço preto. Nenhum personagem de terceiros é copiado.
export const CW = 512, CH = 1024;      // canvas do boneco: 512 px por metro (1 m x 2 m)
export const PX_M = 512;
export const HEAD_R = 128;             // raio da cabeça em px de canvas (diâmetro 0,5 m)

export const VISUAIS = {
  heroi:   { roupa: '#e9a43c', listra: '#c27d1c', faixa: '#6b3b1c', cabelo: '#2a1b12', fita: '#c8322b', chapeu: 'coque', cabeca: [256, 200] },
  capitao: { roupa: '#2f5d8c', listra: '#244a71', faixa: '#d9a43a', cabelo: '#1a1a1a', chapeu: 'aba', bigode: true, cabeca: [256, 262] },
  acamp1:  { roupa: '#b23a3a', listra: '#8e2a2a', faixa: '#e2c27a', cabelo: '#222', chapeu: 'gorro', cabeca: [256, 200] },
  acamp2:  { roupa: '#3f8f6a', listra: '#2f6f52', faixa: '#e0e0e0', cabelo: '#222', chapeu: 'coque', cabeca: [256, 200] },
  acamp3:  { roupa: '#e6e0cf', listra: '#c9c1a8', faixa: '#7b4a2a', cabelo: '#222', chapeu: 'faixa', cabeca: [256, 200] },
  acamp4:  { roupa: '#7a4fa0', listra: '#5e3c7c', faixa: '#e8b64a', cabelo: '#222', chapeu: 'gorro', cabeca: [256, 200] },
};

function linha(c, pts, w = 11) {
  c.beginPath(); c.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]);
  c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round'; c.strokeStyle = '#111'; c.stroke();
}

// mãos: devolve as posições (px de canvas) para o chamador prender a bomba
export function desenhar(c, v, e) {
  c.clearRect(0, 0, CW, CH);
  const [hx, hy0] = v.cabeca;
  const lean = e.inclina || 0;            // 0..1: curva o tronco para frente (cabeça desce)
  const hy = hy0 + lean * 70;
  const hxx = hx + lean * 30 * (e.ladoInclina || 1);
  const topo = hy + HEAD_R - 14, base = topo + 360;
  const ombroY = topo + 40;
  const maos = {};
  // pernas
  const pe = e.pernas || 'pe';
  let pernas;
  if (pe === 'anda') {
    const s = Math.sin(e.fase || 0) * 60;
    pernas = [[[230, base], [230 + s * 0.5, base + 150], [230 + s, 1000]], [[285, base], [285 - s * 0.5, base + 150], [285 - s, 1000]]];
  } else if (pe === 'sentado') {
    pernas = [[[230, base], [175, base + 20], [175, base + 190]], [[285, base], [230, base + 20], [230, base + 190]]];
  } else if (pe === 'curvado') {
    pernas = [[[235, base], [205, base + 160], [225, 1000]], [[290, base], [330, base + 150], [310, 1000]]];
  } else {
    pernas = [[[232, base], [226, 1000]], [[284, base], [292, 1000]]];
  }
  for (const p of pernas) { linha(c, p, 12); const f = p[p.length - 1]; c.beginPath(); c.ellipse(f[0] + 8, f[1], 20, 9, 0, 0, 7); c.fillStyle = '#111'; c.fill(); }
  // corpo (túnica com listras finas)
  const bx = 256 + lean * 18;
  c.save(); c.translate(bx, (topo + base) / 2); c.rotate(lean * 0.35 * (e.ladoInclina || 1));
  const bw = v.largo || 108, bh = (base - topo) / 2;
  c.beginPath(); c.ellipse(0, 0, bw, bh, 0, 0, 7); c.fillStyle = v.roupa; c.fill();
  c.save(); c.clip(); c.strokeStyle = v.listra; c.lineWidth = 4;
  for (let x = -bw; x < bw; x += 14) { c.beginPath(); c.moveTo(x, -bh); c.lineTo(x + 6, bh); c.stroke(); }
  c.fillStyle = v.faixa; c.fillRect(-bw, bh * 0.15, bw * 2, 26);
  c.restore();
  c.lineWidth = 9; c.strokeStyle = '#111'; c.beginPath(); c.ellipse(0, 0, bw, bh, 0, 0, 7); c.stroke();
  c.restore();
  // braços
  const br = e.bracos || 'baixo';
  const oE = [bx - 92, ombroY + 30], oD = [bx + 92, ombroY + 30];
  let mE, mD;
  if (br === 'segura') { mE = [bx - 40, ombroY + 150]; mD = [bx + 40, ombroY + 150]; linha(c, [oE, [bx - 120, ombroY + 120], mE]); linha(c, [oD, [bx + 120, ombroY + 120], mD]); maos.centro = [bx, ombroY + 140]; }
  else if (br === 'ergue') { mD = [bx + 150, ombroY - 150]; linha(c, [oE, [bx - 135, ombroY + 150]]); linha(c, [oD, [bx + 150, ombroY - 30], mD]); maos.d = mD; }
  else if (br === 'estende') { mD = [bx + 230, ombroY + 70]; linha(c, [oE, [bx - 130, ombroY + 160]]); linha(c, [oD, [bx + 160, ombroY + 60], mD]); maos.d = mD; }
  else if (br === 'estendeE') { mE = [bx - 230, ombroY + 70]; linha(c, [oD, [bx + 130, ombroY + 160]]); linha(c, [oE, [bx - 160, ombroY + 60], mE]); maos.e = mE; }
  else if (br === 'rola') { mE = [bx - 175, ombroY + 175]; linha(c, [oE, [bx - 140, ombroY + 90], mE]); linha(c, [oD, [bx + 170, ombroY + 70]]); maos.e = mE; }
  else if (br === 'solta') { mE = [bx - 120, ombroY + 300]; linha(c, [oE, [bx - 130, ombroY + 160], mE]); linha(c, [oD, [bx + 160, ombroY + 110]]); maos.e = mE; }
  else if (br === 'braveja') { mD = [bx + 200, ombroY - 60]; linha(c, [oE, [bx - 130, ombroY + 160]]); linha(c, [oD, [bx + 170, ombroY + 20], mD]); maos.d = mD; }
  else { linha(c, [oE, [bx - 125, ombroY + 170]]); linha(c, [oD, [bx + 125, ombroY + 170]]); }
  // cabeça
  c.save(); c.translate(hxx, hy);
  c.beginPath(); c.arc(0, 0, HEAD_R, 0, 7); c.fillStyle = '#fbfaf6'; c.fill();
  if (e.costas) cabeloCostas(c, v); else { rosto(c, e); cabelo(c, v); }
  c.beginPath(); c.arc(0, 0, HEAD_R, 0, 7); c.lineWidth = 10; c.strokeStyle = '#111'; c.stroke();
  if (!e.costas) chapeuFrente(c, v); else chapeuCostas(c, v);
  c.restore();
  return maos;
}

function cabelo(c, v) {
  if (v.chapeu === 'coque' || v.chapeu === 'faixa') {
    c.beginPath(); c.arc(0, 0, HEAD_R, Math.PI * 1.08, Math.PI * 1.92); c.closePath(); c.fillStyle = v.cabelo; c.fill();
    if (v.fita) { c.fillStyle = v.fita; c.fillRect(-HEAD_R * 0.9, -HEAD_R * 0.42, HEAD_R * 1.8, 16); }
  }
}
function cabeloCostas(c, v) {
  c.save(); c.beginPath(); c.arc(0, 0, HEAD_R, 0, 7); c.clip();
  c.fillStyle = v.cabelo; c.fillRect(-HEAD_R, -HEAD_R, HEAD_R * 2, HEAD_R * 1.55);
  c.strokeStyle = 'rgba(255,255,255,0.18)'; c.lineWidth = 4;
  for (let k = -5; k <= 5; k++) { c.beginPath(); c.moveTo(k * 22, -HEAD_R); c.quadraticCurveTo(k * 30, 0, k * 26, HEAD_R * 0.55); c.stroke(); }
  if (v.fita) { c.fillStyle = v.fita; c.fillRect(-HEAD_R, -HEAD_R * 0.42, HEAD_R * 2, 16); }
  c.restore();
}
function chapeuFrente(c, v) {
  if (v.chapeu === 'coque') { c.beginPath(); c.ellipse(0, -HEAD_R - 18, 26, 24, 0, 0, 7); c.fillStyle = v.cabelo; c.fill(); c.lineWidth = 6; c.strokeStyle = '#111'; c.stroke(); c.fillStyle = '#d9a43a'; c.fillRect(-20, -HEAD_R - 4, 40, 9); }
  if (v.chapeu === 'aba') {
    c.beginPath(); c.ellipse(0, -HEAD_R * 0.62, HEAD_R * 1.55, 26, 0, 0, 7); c.fillStyle = '#1c2a44'; c.fill(); c.lineWidth = 7; c.strokeStyle = '#111'; c.stroke();
    c.beginPath(); c.ellipse(0, -HEAD_R * 0.82, HEAD_R * 0.75, HEAD_R * 0.42, 0, Math.PI, 0); c.fillStyle = '#d9a43a'; c.fill(); c.stroke();
    c.beginPath(); c.moveTo(10, -HEAD_R * 1.2); c.quadraticCurveTo(40, -HEAD_R * 1.9, 85, -HEAD_R * 1.75); c.lineWidth = 16; c.strokeStyle = '#f4f1e8'; c.stroke();
  }
  if (v.chapeu === 'gorro') { c.beginPath(); c.arc(0, -HEAD_R * 0.3, HEAD_R * 1.0, Math.PI * 1.1, Math.PI * 1.9); c.closePath(); c.fillStyle = '#5a3b22'; c.fill(); c.lineWidth = 7; c.strokeStyle = '#111'; c.stroke(); }
  if (v.chapeu === 'faixa') { c.fillStyle = '#d23c32'; c.fillRect(-HEAD_R * 0.95, -HEAD_R * 0.5, HEAD_R * 1.9, 20); }
}
function chapeuCostas(c, v) { if (v.chapeu === 'coque') chapeuFrente(c, { ...v, cabelo: v.cabelo }); else chapeuFrente(c, v); }

export function rosto(c, e) {
  const f = e.rosto || 'neutro', m = e.boca || 0;
  c.fillStyle = '#111'; c.strokeStyle = '#111'; c.lineCap = 'round';
  const L = (x1, y1, x2, y2, w = 8) => { c.lineWidth = w; c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); c.stroke(); };
  const dot = (x, y, r = 9) => { c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); };
  const olho = (x, y, r = 9) => e.pisca ? L(x - 15, y, x + 15, y, 7) : dot(x, y, r);
  const olhoGrande = (x, y) => { c.beginPath(); c.arc(x, y, 22, 0, 7); c.fillStyle = '#fff'; c.fill(); c.lineWidth = 5; c.stroke(); c.fillStyle = '#111'; dot(x, y, 7); };
  const boca = (abre, dentes) => {
    if (abre < 0.1) { L(-22, 58, 22, 54, 7); return; }
    c.beginPath(); c.ellipse(0, 58, 30, 8 + abre * 24, 0, 0, 7); c.fillStyle = '#5b1414'; c.fill(); c.lineWidth = 6; c.strokeStyle = '#111'; c.stroke();
    if (dentes) { c.fillStyle = '#fff'; c.fillRect(-22, 58 - (8 + abre * 24) + 4, 44, 8); }
    c.fillStyle = '#111';
  };
  if (f === 'decidido') { L(-72, -42, -22, -24); L(22, -24, 72, -42); olho(-44, 2); olho(44, 2); if (m > 0.1) boca(m); else { c.lineWidth = 7; c.beginPath(); c.moveTo(-18, 60); c.quadraticCurveTo(6, 52, 26, 46); c.stroke(); } }
  else if (f === 'convencido') { L(-70, -30, -22, -26); L(22, -26, 70, -30); L(-62, -4, -26, -4, 7); L(26, -4, 62, -4, 7); olho(-44, 6, 7); olho(44, 6, 7); c.lineWidth = 7; c.beginPath(); c.moveTo(-20, 56); c.quadraticCurveTo(4, 66, 26, 52); c.stroke(); }
  else if (f === 'feliz') { c.lineWidth = 8; c.beginPath(); c.arc(-44, 6, 16, Math.PI * 1.1, Math.PI * 1.9); c.stroke(); c.beginPath(); c.arc(44, 6, 16, Math.PI * 1.1, Math.PI * 1.9); c.stroke(); c.beginPath(); c.arc(0, 44, 30, 0.1, Math.PI - 0.1); c.closePath(); c.fillStyle = '#5b1414'; c.fill(); c.stroke(); c.fillStyle = '#e46a6a'; c.globalAlpha = 0.35; dot(-78, 34, 16); dot(78, 34, 16); c.globalAlpha = 1; c.fillStyle = '#111'; }
  else if (f === 'preocupado') { L(-70, -26, -24, -44); L(24, -44, 70, -26); olho(-44, 4); olho(44, 4); boca(Math.max(m, 0.25)); }
  else if (f === 'susto') { L(-70, -56, -24, -62, 7); L(24, -62, 70, -56, 7); if (e.pisca) { olho(-44, 0); olho(44, 0); } else { olhoGrande(-44, 0); olhoGrande(44, 0); } boca(Math.max(m, 0.7)); }
  else if (f === 'bravo') { L(-74, -56, -16, -22, 10); L(16, -22, 74, -56, 10); olho(-44, 6); olho(44, 6); boca(m, true); }
  else if (f === 'careta') { L(-70, -40, -22, -30); L(22, -30, 70, -40); L(-62, 2, -26, 2, 7); L(26, 2, 62, 2, 7); c.fillStyle = '#fff'; c.fillRect(-32, 46, 64, 22); c.lineWidth = 5; c.strokeRect(-32, 46, 64, 22); L(-32, 57, 32, 57, 3); c.fillStyle = '#111'; e.suor = true; }
  else if (f === 'examina') { L(-70, -30, -22, -34); L(22, -46, 70, -40); L(-60, 2, -28, 2, 7); e.pisca ? olho(44, 0) : olhoGrande(44, 0); boca(0.15); }
  else { olho(-44, 2); olho(44, 2); boca(m); }
  if (e.bigode || (e.visual && e.visual.bigode)) { c.lineWidth = 9; c.beginPath(); c.moveTo(-40, 40); c.quadraticCurveTo(0, 26, 40, 40); c.stroke(); }
  if (e.suor) { c.beginPath(); c.moveTo(92, -74); c.quadraticCurveTo(110, -40, 92, -34); c.quadraticCurveTo(74, -40, 92, -74); c.fillStyle = '#8ec9ff'; c.fill(); c.lineWidth = 4; c.stroke(); c.fillStyle = '#111'; }
}
