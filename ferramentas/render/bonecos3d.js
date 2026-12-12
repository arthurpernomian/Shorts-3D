// Bonecos 3D próprios: cabeça esférica branca com contorno, corpo em ovo com túnica listrada,
// membros pretos articulados (cinemática inversa de dois ossos) e chapéus/cabelos em malha.
// O rosto é o mesmo desenho dos bonecos 2D, aplicado numa casca esférica na frente da cabeça.
// Poses são alvos de mão e pé; a troca entre poses é interpolada (nada salta de um frame para o outro).
import * as THREE from 'three';
import { VISUAIS, rosto } from './bonecos.js';

const R_CAB = 0.25, Y_CAB = 1.56, Y_QUADRIL = 0.66;
const OMBRO = [0.175, 1.20, 0.0], BRACO = 0.255, ANTEB = 0.255;
const QUADRIL = [0.065, 0.70, 0.0], COXA = 0.36, CANELA = 0.34;
const R_MEMBRO = 0.021;

const matPreto = new THREE.MeshStandardMaterial({ color: 0x151515, roughness: 0.45, metalness: 0.0 });
const matContorno = new THREE.MeshBasicMaterial({ color: 0x0c0c0c, side: THREE.BackSide });
const geoEsfera = new THREE.SphereGeometry(1, 48, 32);
const geoCil = new THREE.CylinderGeometry(1, 1, 1, 12, 1, false);
const geoJunta = new THREE.SphereGeometry(1, 12, 8);

function contorno(mesh, esp, raios) {
  const o = new THREE.Mesh(mesh.geometry, matContorno);
  o.scale.set(1 + esp / raios[0], 1 + esp / raios[1], 1 + esp / raios[2]);
  o.castShadow = false; mesh.add(o); return o;
}
function sombra(m) { m.castShadow = true; m.receiveShadow = true; return m; }

function texturaTunica(v) {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d');
  g.fillStyle = v.roupa; g.fillRect(0, 0, 1024, 512);
  // tecido: leve variação de tom
  for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(${Math.random() < 0.5 ? '0,0,0' : '255,255,255'},0.035)`; g.fillRect(Math.random() * 1024, Math.random() * 512, 3, 10); }
  g.strokeStyle = v.listra; g.lineWidth = 7;
  for (let x = 0; x < 1024; x += 32) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x + 6, 512); g.stroke(); }
  g.fillStyle = v.faixa; g.fillRect(0, 268, 1024, 26);
  g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(0, 292, 1024, 4);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}

function membro(pai) {
  const osso1 = sombra(new THREE.Mesh(geoCil, matPreto)), osso2 = sombra(new THREE.Mesh(geoCil, matPreto));
  const j1 = sombra(new THREE.Mesh(geoJunta, matPreto)), j2 = sombra(new THREE.Mesh(geoJunta, matPreto));
  [j1, j2].forEach(j => j.scale.setScalar(R_MEMBRO)); pai.add(osso1, osso2, j1, j2);
  return { osso1, osso2, j1, j2 };
}
const _y = new THREE.Vector3(0, 1, 0), _d = new THREE.Vector3();
function osso(m, a, b) { _d.subVectors(b, a); const L = _d.length(); m.position.addVectors(a, b).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(_y, _d.normalize()); m.scale.set(R_MEMBRO, L, R_MEMBRO); }
// cinemática inversa de dois ossos: devolve a junta do meio
function ik(S, T, a, b, polo) {
  const n = new THREE.Vector3().subVectors(T, S); let d = n.length(); n.divideScalar(d || 1);
  d = Math.min(d, (a + b) * 0.999); const x = (a * a - b * b + d * d) / (2 * d), h = Math.sqrt(Math.max(a * a - x * x, 0));
  const p = polo.clone().sub(n.clone().multiplyScalar(polo.dot(n))).normalize();
  return { meio: S.clone().add(n.clone().multiplyScalar(x)).add(p.multiplyScalar(h)), fim: S.clone().add(n.multiplyScalar(d)) };
}

// ----- poses (alvos em metros, no espaço do boneco: pés em y=0, frente em +z) -----
const B = (e, d) => ({ maoE: e, maoD: d });
export const BRACOS = {
  baixo:    B([-0.25, 0.78, 0.05], [0.25, 0.78, 0.05]),
  segura:   B([-0.08, 0.98, 0.27], [0.08, 0.98, 0.27]),
  ergue:    B([-0.25, 0.78, 0.05], [0.30, 1.66, 0.10]),
  estende:  B([-0.25, 0.80, 0.05], [0.22, 1.12, 0.46]),
  estendeE: B([-0.22, 1.12, 0.46], [0.25, 0.80, 0.05]),
  rola:     B([-0.24, 0.62, -0.30], [0.30, 1.05, 0.18]),
  solta:    B([-0.12, 0.70, 0.48], [0.30, 1.02, -0.12]),
  braveja:  B([-0.25, 0.80, 0.05], [0.26, 1.52, 0.22]),
  cintura:  B([-0.20, 0.95, 0.10], [0.20, 0.95, 0.10]),
  aponta:   B([-0.25, 0.80, 0.05], [0.12, 1.30, 0.50]),
  alto:     B([-0.34, 1.52, 0.16], [0.34, 1.52, 0.16]),
};
const P = (e, d, raiz = 0, polo = 1) => ({ peE: e, peD: d, raiz, poloPerna: polo });
export const PERNAS = {
  pe:      P([-0.07, 0.0, 0.03], [0.07, 0.0, 0.03]),
  sentado: P([-0.11, 0.0, 0.40], [0.11, 0.0, 0.40], -0.27),
  curvado: P([-0.13, 0.0, 0.10], [0.13, 0.0, -0.05], -0.09),
  anda:    P([-0.07, 0.0, 0.03], [0.07, 0.0, 0.03]),
};
const NUM = ['inclina', 'cabecaYaw', 'cabecaPitch', 'raiz', 'giro'];
function poseCompleta(k) {
  const br = BRACOS[k.bracos || 'baixo'], pe = PERNAS[k.pernas || 'pe'];
  return { maoE: k.maoE || br.maoE, maoD: k.maoD || br.maoD, peE: pe.peE, peD: pe.peD, raiz: pe.raiz, inclina: k.inclina || 0, cabecaYaw: k.cabecaYaw || 0, cabecaPitch: k.cabecaPitch || 0, giro: k.giro || 0 };
}
const ease = t => t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t);
function mistura(a, b, t) {
  const o = {}; for (const k in b) o[k] = Array.isArray(b[k]) ? b[k].map((v, i) => a[k][i] + (v - a[k][i]) * t) : a[k] + (b[k] - a[k]) * t; return o;
}
// linha do tempo: [{f, bracos, pernas, inclina, ..., dur}] — a pose de cada chave é atingida em `dur` frames
export function poseNoFrame(chaves, f) {
  let atual = poseCompleta(chaves[0]);
  for (let i = 1; i < chaves.length; i++) {
    const k = chaves[i]; if (k.f > f) break;
    const prox = chaves[i + 1], fim = prox && prox.f <= f ? prox.f : f;
    atual = mistura(atual, poseCompleta(k), ease((fim - k.f) / (k.dur || 6)));
  }
  return atual;
}
// estado discreto (rosto, costas, etc.) da última chave
export function estadoNoFrame(chaves, f) { let e = chaves[0]; for (const k of chaves) if (k.f <= f) e = k; return e; }

export class Boneco3D {
  constructor(visual, escala = 1) {
    const v = this.v = VISUAIS[visual]; this.esc = escala;
    this.raiz = new THREE.Group(); this.raiz.scale.setScalar(escala);
    this.corpoG = new THREE.Group(); this.corpoG.position.y = Y_QUADRIL; this.raiz.add(this.corpoG);
    // corpo em ovo
    const corpo = sombra(new THREE.Mesh(geoEsfera, new THREE.MeshStandardMaterial({ map: texturaTunica(v), roughness: 0.78 })));
    this.raioCorpo = [0.21, 0.35, 0.175]; corpo.scale.set(...this.raioCorpo); corpo.position.y = 0.99 - Y_QUADRIL; contorno(corpo, 0.011, this.raioCorpo);
    this.corpo = corpo; this.corpoG.add(corpo);
    // cabeça
    this.cabG = new THREE.Group(); this.cabG.position.y = Y_CAB - Y_QUADRIL; this.corpoG.add(this.cabG);
    const cab = sombra(new THREE.Mesh(geoEsfera, new THREE.MeshStandardMaterial({ color: 0xfbfaf4, roughness: 0.55 })));
    cab.scale.setScalar(R_CAB); contorno(cab, 0.011, [R_CAB, R_CAB, R_CAB]); this.cabG.add(cab);
    // rosto: casca esférica com o desenho
    this.cvRosto = document.createElement('canvas'); this.cvRosto.width = this.cvRosto.height = 512; this.gR = this.cvRosto.getContext('2d');
    this.txRosto = new THREE.CanvasTexture(this.cvRosto); this.txRosto.colorSpace = THREE.SRGBColorSpace; this.txRosto.anisotropy = 4;
    const ang = Math.PI * 0.7;
    const casca = new THREE.Mesh(new THREE.SphereGeometry(R_CAB * 1.004, 48, 32, Math.PI / 2 - ang / 2, ang, Math.PI / 2 - ang / 2, ang),
      new THREE.MeshStandardMaterial({ map: this.txRosto, transparent: true, roughness: 0.55, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }));
    this.cabG.add(casca); this.casca = casca;
    this.chapeu(v);
    // membros
    this.bE = membro(this.corpoG); this.bD = membro(this.corpoG);
    this.mE = sombra(new THREE.Mesh(geoJunta, matPreto)); this.mD = sombra(new THREE.Mesh(geoJunta, matPreto));
    [this.mE, this.mD].forEach(m => { m.scale.setScalar(0.038); this.corpoG.add(m); });
    this.pE = membro(this.raiz); this.pD = membro(this.raiz);
    this.fE = sombra(new THREE.Mesh(geoJunta, matPreto)); this.fD = sombra(new THREE.Mesh(geoJunta, matPreto));
    [this.fE, this.fD].forEach(m => { m.scale.set(0.062, 0.036, 0.1); this.raiz.add(m); });
    this.ultimoRosto = '';
  }
  chapeu(v) {
    const mat = c => new THREE.MeshStandardMaterial({ color: c, roughness: 0.6 });
    const add = (m, raios) => { sombra(m); if (raios) contorno(m, 0.009, raios); this.cabG.add(m); return m; };
    const capa = (c, th, r = R_CAB * 1.03) => { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 20, 0, Math.PI * 2, 0, th), mat(c)); m.scale.setScalar(r); return add(m, [r, r, r]); };
    if (v.chapeu === 'coque' || v.chapeu === 'faixa') {
      capa(v.cabelo, THREE.MathUtils.degToRad(74));
      const nuca = new THREE.Mesh(new THREE.SphereGeometry(R_CAB * 1.03, 40, 16, Math.PI, Math.PI, THREE.MathUtils.degToRad(60), THREE.MathUtils.degToRad(66)), mat(v.cabelo)); add(nuca);
      const cor = v.fita || (v.chapeu === 'faixa' ? '#d23c32' : null);
      if (cor) { const y = 0.085, r = Math.sqrt((R_CAB * 1.03) ** 2 - y * y) + 0.006; const f = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 1.02, 0.04, 48, 1, true), new THREE.MeshStandardMaterial({ color: cor, roughness: 0.6, side: THREE.DoubleSide })); f.position.y = y; add(f); }
      if (v.chapeu === 'coque') {
        const k = new THREE.Mesh(geoEsfera, mat(v.cabelo)); k.scale.set(0.062, 0.058, 0.062); k.position.set(0, R_CAB + 0.045, -0.02); add(k, [0.062, 0.058, 0.062]);
        const a = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.055, 0.022, 24), mat('#d9a43a')); a.position.set(0, R_CAB + 0.002, -0.02); add(a);
      }
    } else if (v.chapeu === 'aba') {
      capa(v.cabelo, THREE.MathUtils.degToRad(70));
      const aba = new THREE.Mesh(new THREE.CylinderGeometry(0.39, 0.39, 0.024, 64), mat('#1c2a44')); aba.position.y = 0.15; add(aba, [0.39, 0.012, 0.39]);
      const domo = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 12, 0, Math.PI * 2, 0, Math.PI / 2), mat('#d9a43a')); domo.scale.set(0.19, 0.12, 0.19); domo.position.y = 0.16; add(domo, [0.19, 0.12, 0.19]);
      const curva = new THREE.CatmullRomCurve3([new THREE.Vector3(0.01, 0.27, 0), new THREE.Vector3(0.05, 0.40, -0.02), new THREE.Vector3(0.13, 0.47, -0.04), new THREE.Vector3(0.22, 0.45, -0.05)]);
      const pluma = new THREE.Mesh(new THREE.TubeGeometry(curva, 24, 0.022, 10), mat('#f4f1e8')); add(pluma);
    } else if (v.chapeu === 'gorro') {
      const g = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 16, 0, Math.PI * 2, 0, THREE.MathUtils.degToRad(80)), mat('#5a3b22')); g.scale.setScalar(R_CAB * 1.06); g.position.y = 0.02; add(g, [0.265, 0.265, 0.265]);
    }
  }
  // e: {rosto, boca, suor, pisca, costas} ; p: pose numérica (poseNoFrame); extra: {respira, fala, sacode, fase}
  atualizar(p, e, f, extra = {}) {
    // rosto (redesenha só quando muda)
    const chave = [e.rosto, (e.boca || 0).toFixed(2), e.suor, e.pisca].join('|');
    if (chave !== this.ultimoRosto) {
      const g = this.gR; g.clearRect(0, 0, 512, 512); g.save(); g.translate(256, 256); g.scale(1.817, 1.817);
      rosto(g, { bigode: this.v.bigode, ...e }); g.restore(); this.txRosto.needsUpdate = true; this.ultimoRosto = chave;
    }
    const resp = Math.sin(f * 0.13 + (this.fase0 ||= Math.random() * 6)) * 0.012;
    this.corpo.scale.set(this.raioCorpo[0] * (1 - resp * 0.4), this.raioCorpo[1] * (1 + resp), this.raioCorpo[2]);
    this.raiz.userData.raizY = p.raiz;
    this.corpoG.position.y = Y_QUADRIL + p.raiz + resp * 0.15;
    this.corpoG.rotation.set(p.inclina, p.giro, 0);
    const fala = extra.fala ? Math.sin(f * 0.95) * 0.05 : 0;
    this.cabG.rotation.set(p.cabecaPitch + fala, p.cabecaYaw, 0, 'YXZ');
    // braços (no espaço do corpo, que tem origem no quadril)
    const oy = OMBRO[1] - Y_QUADRIL;
    for (const [lado, s, m, alvo] of [['E', -1, this.bE, p.maoE], ['D', 1, this.bD, p.maoD]]) {
      const S = new THREE.Vector3(s * OMBRO[0], oy, 0);
      const T = new THREE.Vector3(alvo[0], alvo[1] - Y_QUADRIL, alvo[2]);
      if (extra.sacode && lado === 'D') T.y += Math.sin(f * 1.7) * 0.05;
      const r = ik(S, T, BRACO, ANTEB, new THREE.Vector3(s * 0.6, -0.3, -0.7));
      osso(m.osso1, S, r.meio); osso(m.osso2, r.meio, r.fim); m.j1.position.copy(S); m.j2.position.copy(r.meio);
      (lado === 'E' ? this.mE : this.mD).position.copy(r.fim);
    }
    // pernas (no espaço da raiz)
    for (const [s, m, alvo, pe] of [[-1, this.pE, p.peE, this.fE], [1, this.pD, p.peD, this.fD]]) {
      const S = new THREE.Vector3(s * QUADRIL[0], QUADRIL[1] + p.raiz, 0);
      const T = new THREE.Vector3(...alvo);
      if (extra.anda) { const ph = f * 0.42 + (s > 0 ? Math.PI : 0); T.z += Math.sin(ph) * 0.16; T.y += Math.max(0, Math.cos(ph)) * 0.07; }
      const r = ik(S, T, COXA, CANELA, new THREE.Vector3(0, 0.2, 1));
      osso(m.osso1, S, r.meio); osso(m.osso2, r.meio, r.fim); m.j1.position.copy(S); m.j2.position.copy(r.meio);
      pe.position.set(r.fim.x + s * 0.008, r.fim.y + 0.03, r.fim.z + 0.045);
    }
  }
  // gira para encarar um ponto (só no eixo vertical) com desvio opcional
  encarar(ponto, desvio = 0) { const r = this.raiz.position; this.raiz.rotation.y = Math.atan2(ponto.x - r.x, ponto.z - r.z) + desvio; }
  centroCabeca() { this.raiz.updateMatrixWorld(true); return this.cabG.getWorldPosition(new THREE.Vector3()); }
  // move a raiz para que o centro da cabeça caia no ponto pedido (trilha medida no original)
  cabecaEm(alvo) { const c = this.centroCabeca(); this.raiz.position.add(alvo.clone().sub(c)); this.raiz.updateMatrixWorld(true); }
  mao(l) { this.raiz.updateMatrixWorld(true); const m = l === 'E' ? this.mE : l === 'D' ? this.mD : null; if (m) return m.getWorldPosition(new THREE.Vector3()); return this.mE.getWorldPosition(new THREE.Vector3()).add(this.mD.getWorldPosition(new THREE.Vector3())).multiplyScalar(0.5); }
  alturaCabeca() { return Y_CAB * this.esc; }
  get diametroCabeca() { return 2 * R_CAB * this.esc; }
}
