// Recriação dos frames 0-468 de "Why Samurai Feared The Flying Thunder" (Rick Clips) com cenário e bonecos próprios.
// Copia do original, frame a frame: cortes, fusão, curvas de câmera medidas, posição e tamanho das cabeças,
// tempo das legendas e das falas. Não copia personagens, marcas nem cenário.
import * as THREE from 'three';
import { desenhar, VISUAIS, CW, CH } from './bonecos.js';

const W = 1080, H = 1920;
const D = window.DADOS;               // M (medidas por frame), T (trilhas), LEG (legendas), FALA (palavras do capitão)
const M = D.M;
const fpx = fov => (H / 2) / Math.tan(THREE.MathUtils.degToRad(fov / 2));

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H); renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
const out = document.createElement('canvas'); out.width = W; out.height = H;
const octx = out.getContext('2d');

// ---------- texturas procedurais ----------
function tex(w, h, fn, rep) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); }
  return t;
}
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const R = (a, b) => a + (b - a) * rnd();
const ruido = (base, var_, n = 9000) => (g, w, h) => {
  g.fillStyle = base; g.fillRect(0, 0, w, h);
  for (let i = 0; i < n; i++) { const v = R(-var_, var_); g.fillStyle = `rgba(${v > 0 ? 255 : 0},${v > 0 ? 255 : 0},${v > 0 ? 255 : 0},${Math.abs(v)})`; g.fillRect(R(0, w), R(0, h), R(1, 4), R(1, 4)); }
};
const brilho = (cor) => tex(128, 128, (g) => { const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, cor); r.addColorStop(0.25, cor.replace('1)', '0.55)')); r.addColorStop(1, cor.replace('1)', '0)')); g.fillStyle = r; g.fillRect(0, 0, 128, 128); });
const TX = {};
TX.ceu = tex(16, 512, (g, w, h) => { const l = g.createLinearGradient(0, 0, 0, h); l.addColorStop(0, '#0c1230'); l.addColorStop(0.42, '#1f2c58'); l.addColorStop(0.5, '#4a5a8c'); l.addColorStop(0.52, '#2a3050'); l.addColorStop(1, '#14141c'); g.fillStyle = l; g.fillRect(0, 0, w, h); });
TX.nuvem = tex(512, 256, (g) => { for (let i = 0; i < 40; i++) { const x = R(60, 450), y = R(80, 180), r = R(30, 90); const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(190,200,230,0.35)'); gr.addColorStop(1, 'rgba(190,200,230,0)'); g.fillStyle = gr; g.fillRect(0, 0, 512, 256); } });
TX.lua = tex(256, 256, (g) => { const r = g.createRadialGradient(128, 128, 0, 128, 128, 128); r.addColorStop(0, 'rgba(255,255,250,1)'); r.addColorStop(0.36, 'rgba(250,250,240,1)'); r.addColorStop(0.42, 'rgba(220,230,255,0.45)'); r.addColorStop(1, 'rgba(160,180,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 256, 256); g.fillStyle = 'rgba(200,200,190,0.35)'; [[110, 105, 14], [150, 140, 10], [120, 150, 8]].forEach(([x, y, r]) => { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }); });
TX.fogo = brilho('rgba(255,150,60,1)');
TX.luzQuente = brilho('rgba(255,200,110,1)');
TX.chama = tex(128, 256, (g) => { for (let i = 0; i < 3; i++) { const gr = g.createRadialGradient(64, 190 - i * 30, 4, 64, 170 - i * 20, 70 - i * 15); gr.addColorStop(0, ['rgba(255,250,200,1)', 'rgba(255,200,80,0.9)', 'rgba(255,120,30,0.7)'][i]); gr.addColorStop(1, 'rgba(255,80,0,0)'); g.fillStyle = gr; g.beginPath(); g.ellipse(64, 180 - i * 25, 40 - i * 8, 75 - i * 10, 0, 0, 7); g.fill(); } });
TX.terra = tex(512, 512, ruido('#76684f', 0.08), [60, 60]);
TX.terraPerto = tex(512, 512, ruido('#6a5646', 0.1, 14000), [8, 8]);
TX.grama = tex(64, 128, (g) => { for (let i = 0; i < 26; i++) { g.strokeStyle = `rgba(${R(70, 120)},${R(95, 140)},${R(70, 100)},1)`; g.lineWidth = R(2, 4); g.beginPath(); const x = R(8, 56); g.moveTo(x, 128); g.quadraticCurveTo(x + R(-12, 12), 60, x + R(-20, 20), R(5, 40)); g.stroke(); } });
TX.pedra = tex(256, 256, (g) => { ruido('#8a7d6c', 0.1, 4000)(g, 256, 256); g.strokeStyle = 'rgba(40,30,25,0.55)'; g.lineWidth = 3; for (let y = 0; y < 256; y += 42) { g.beginPath(); g.moveTo(0, y); g.lineTo(256, y); g.stroke(); for (let x = (y / 42) % 2 ? 0 : 40; x < 256; x += 80) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 42); g.stroke(); } } }, [1, 1]);
TX.janelas = tex(128, 64, (g) => { g.fillStyle = '#3b2a1e'; g.fillRect(0, 0, 128, 64); g.fillStyle = '#ffd27a'; for (let x = 12; x < 120; x += 28) g.fillRect(x, 26, 14, 18); });
TX.tecido = tex(256, 256, (g) => { g.fillStyle = '#c9b9b8'; g.fillRect(0, 0, 256, 256); for (let x = 0; x < 256; x += 64) { g.fillStyle = 'rgba(120,90,120,0.18)'; g.fillRect(x, 0, 32, 256); } g.strokeStyle = '#c99a3a'; g.lineWidth = 4; g.beginPath(); g.moveTo(0, 6); g.lineTo(256, 6); g.stroke(); }, [6, 1]);
TX.teto = tex(256, 256, (g) => { g.fillStyle = '#d8c9c4'; g.fillRect(0, 0, 256, 256); g.strokeStyle = '#c4973c'; g.lineWidth = 5; for (let x = 0; x < 256; x += 64) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 256); g.stroke(); } }, [4, 1]);
TX.tapete = tex(1024, 1024, (g) => {
  g.fillStyle = '#1f2c55'; g.fillRect(0, 0, 1024, 1024); g.fillStyle = '#a3152a'; g.fillRect(90, 90, 844, 844);
  g.strokeStyle = '#d8a83c'; g.lineWidth = 10; g.strokeRect(70, 70, 884, 884); g.strokeRect(110, 110, 804, 804);
  g.fillStyle = '#1f2c55'; g.beginPath(); for (let k = 0; k < 16; k++) { const a = k / 16 * Math.PI * 2, r = k % 2 ? 230 : 300; g.lineTo(512 + Math.cos(a) * r, 512 + Math.sin(a) * r); } g.closePath(); g.fill(); g.stroke();
  g.fillStyle = '#d8a83c'; g.beginPath(); g.arc(512, 512, 60, 0, 7); g.fill(); g.fillStyle = '#a3152a'; g.beginPath(); g.arc(512, 512, 34, 0, 7); g.fill();
  g.fillStyle = '#d8a83c'; for (let i = 0; i < 60; i++) { g.beginPath(); g.arc(R(130, 894), R(130, 894), 5, 0, 7); g.fill(); }
});
TX.vista = tex(512, 256, (g) => { const l = g.createLinearGradient(0, 0, 0, 256); l.addColorStop(0, '#6f93c8'); l.addColorStop(1, '#c9d6e6'); g.fillStyle = l; g.fillRect(0, 0, 512, 256); g.fillStyle = '#4c5f82'; g.beginPath(); g.moveTo(0, 200); for (let x = 0; x <= 512; x += 32) g.lineTo(x, R(120, 190)); g.lineTo(512, 256); g.lineTo(0, 256); g.fill(); g.fillStyle = '#8a6a44'; g.fillRect(0, 200, 512, 56); });
TX.emblema = tex(256, 512, (g) => { g.fillStyle = '#151515'; g.fillRect(0, 0, 256, 512); g.strokeStyle = '#eee'; g.lineWidth = 10; g.beginPath(); g.arc(128, 150, 60, 0, 7); g.stroke(); g.fillStyle = '#eee'; [[128, 120], [102, 166], [154, 166]].forEach(([x, y]) => { g.beginPath(); g.arc(x, y, 13, 0, 7); g.fill(); }); });

const mat = (o) => new THREE.MeshStandardMaterial({ roughness: 0.9, ...o });
const basico = (o) => new THREE.MeshBasicMaterial(o);

function ceu(cena) {
  const s = new THREE.Mesh(new THREE.SphereGeometry(1500, 32, 16), basico({ map: TX.ceu, side: THREE.BackSide, fog: false }));
  cena.add(s); cena.userData.ceu = s;
  for (let i = 0; i < 14; i++) {
    const n = new THREE.Mesh(new THREE.PlaneGeometry(R(400, 700), R(120, 220)), basico({ map: TX.nuvem, transparent: true, depthWrite: false, fog: false, opacity: 0.9 }));
    const a = R(-1.2, 1.2), el = R(0.12, 0.5); n.position.set(Math.sin(a) * 1100, Math.sin(el) * 1100, -Math.cos(a) * 1100); n.lookAt(0, 0, 0); s.add(n);
  }
}
function lua(cena, pos, tam) {
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: TX.lua, fog: false, depthWrite: false })); sp.position.copy(pos); sp.scale.set(tam * 2.6, tam * 2.6, 1); cena.add(sp); return sp;
}
function fogueira(cena, x, y, z, forte = 1) {
  const g = new THREE.Group(); g.position.set(x, y, z);
  for (let k = 0; k < 8; k++) { const p = new THREE.Mesh(new THREE.DodecahedronGeometry(0.13), mat({ color: 0x55504a })); p.position.set(Math.cos(k / 8 * 6.28) * 0.55, 0.06, Math.sin(k / 8 * 6.28) * 0.55); g.add(p); }
  const ch = new THREE.Sprite(new THREE.SpriteMaterial({ map: TX.chama, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); ch.scale.set(0.9, 1.6, 1); ch.position.y = 0.6; g.add(ch);
  const gl = new THREE.Sprite(new THREE.SpriteMaterial({ map: TX.fogo, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0.55 })); gl.scale.set(5, 5, 1); gl.position.y = 0.5; g.add(gl);
  const l = new THREE.PointLight(0xff8a3a, 9 * forte, 14, 1.6); l.position.y = 0.9; g.add(l);
  g.userData.anima = (f) => { const s = 1 + 0.12 * Math.sin(f * 1.7) + 0.08 * Math.sin(f * 3.1); ch.scale.set(0.9 * s, 1.6 * (2 - s), 1); l.intensity = 9 * forte * (0.85 + 0.15 * Math.sin(f * 2.3)); };
  cena.add(g); (cena.userData.animados ||= []).push(g); return g;
}

// ---------- atores (boneco em canvas sobre um plano que encara a câmera) ----------
class Ator {
  constructor(cena, visual, escala = 1) {
    this.v = VISUAIS[visual]; this.esc = escala; this.headD = 0.5 * escala;
    this.cv = document.createElement('canvas'); this.cv.width = CW; this.cv.height = CH; this.g = this.cv.getContext('2d');
    this.tx = new THREE.CanvasTexture(this.cv); this.tx.colorSpace = THREE.SRGBColorSpace;
    const geo = new THREE.PlaneGeometry(1, 2); geo.translate(0, -(512 - this.v.cabeca[1]) / 512, 0);
    this.mesh = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: this.tx, transparent: true, alphaTest: 0.05, side: THREE.DoubleSide }));
    this.mesh.scale.setScalar(escala);
    this.sombra = new THREE.Mesh(new THREE.CircleGeometry(0.42, 24), basico({ color: 0x000000, transparent: true, opacity: 0.35, depthWrite: false }));
    this.sombra.rotation.x = -Math.PI / 2; this.sombra.scale.set(1, 0.55, 1);
    cena.add(this.mesh); cena.add(this.sombra); this.chao = 0; this.tinta = 0xffffff;
  }
  pose(e, cam) {
    this.maos = desenhar(this.g, this.v, { bigode: this.v.bigode, ...e }); this.tx.needsUpdate = true;
    this.mesh.rotation.set(0, Math.atan2(cam.position.x - this.mesh.position.x, cam.position.z - this.mesh.position.z), 0);
    this.sombra.position.set(this.mesh.position.x, this.chao + 0.012, this.mesh.position.z);
    this.mesh.material.color.setHex(this.tinta);
  }
  noCanvas(px, py) {   // ponto do canvas -> mundo
    const lx = (px - 256) / 512 * this.esc, ly = (this.v.cabeca[1] - py) / 512 * this.esc;
    const v = new THREE.Vector3(lx, ly, 0.02).applyEuler(this.mesh.rotation); return v.add(this.mesh.position);
  }
  alturaCabeca() { return (1000 - this.v.cabeca[1]) / 512 * this.esc; }
}
function cabecaNoMundo(cam, fp, cx, cy, dpx, headD) {
  const prof = headD * fp / dpx;
  const v = new THREE.Vector3((cx / W) * 2 - 1, -(cy / H) * 2 + 1, 0.5).unproject(cam).sub(cam.position).normalize();
  const fwd = new THREE.Vector3(0, 0, -1).applyQuaternion(cam.quaternion);
  return cam.position.clone().add(v.multiplyScalar(prof / v.dot(fwd)));
}
function bomba() {
  const g = new THREE.Group();
  const b = new THREE.Mesh(new THREE.SphereGeometry(0.17, 32, 20), new THREE.MeshStandardMaterial({ color: 0x141414, roughness: 0.22, metalness: 0.55 })); g.add(b);
  const p = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 8), mat({ color: 0xc46a2a })); p.position.set(0.12, 0.06, 0.1); b.add(p);
  const pav = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.12), mat({ color: 0x8a6a3a })); pav.position.y = 0.2; b.add(pav);
  g.userData.b = b; return g;
}

// ---------- câmera: integração das medidas frame a frame ----------
function integrar(base, a, b, fov) {
  const fp = fpx(fov), st = {}; let { x, y, z, yaw, pitch, roll, dist } = base;
  for (let f = a; f <= b; f++) {
    if (f > a) {
      const m = M[f] || {};
      yaw += (m.dx || 0) / fp; pitch += (m.dy || 0) / fp; roll += THREE.MathUtils.degToRad(m.rot || 0);
      const s = m.esc || 1, d = dist * (1 - 1 / s); dist -= d;
      const fw = new THREE.Vector3(0, 0, -1).applyEuler(new THREE.Euler(pitch, yaw, roll, 'YXZ'));
      x += fw.x * d; y += fw.y * d; z += fw.z * d;
    }
    st[f] = { x, y, z, yaw, pitch, roll, fov };
  }
  return st;
}
function aplicar(cam, s) { cam.fov = s.fov; cam.position.set(s.x, s.y, s.z); cam.rotation.set(s.pitch, s.yaw, s.roll, 'YXZ'); cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); }
const camera = new THREE.PerspectiveCamera(50, W / H, 0.05, 4000);
// ajusta a altura da câmera para que o boneco de referência pise no chão
function nivelar(st, trilha, fref, headD, alturaCabeca, chao, fov) {
  aplicar(camera, st[fref]); const t = trilha[fref];
  const h = cabecaNoMundo(camera, fpx(fov), t[0], t[1], t[2], headD);
  const dy = chao + alturaCabeca - h.y; for (const k in st) st[k].y += dy;
}

// ================= CENA 1: morro (frames 0-24) =================
const C1 = new THREE.Scene(); C1.fog = new THREE.FogExp2(0x2a3456, 0.02); ceu(C1);
C1.add(new THREE.HemisphereLight(0x7d90c8, 0x3b2c22, 1.4));
const lua1 = new THREE.DirectionalLight(0xb0c0ff, 0.8); lua1.position.set(-5, 8, -10); C1.add(lua1);
{ const ch = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), mat({ map: TX.terraPerto })); ch.rotation.x = -Math.PI / 2; C1.add(ch);
  const morro = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), mat({ color: 0x3e4a44 })); morro.scale.set(16, 7, 14); morro.position.set(-16, -1.5, -13); C1.add(morro);
  const morro2 = morro.clone(); morro2.scale.set(30, 9, 20); morro2.position.set(25, -3, -45); C1.add(morro2);
  const poste = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.05, 3.2), mat({ color: 0x1a1410 })); poste.position.set(-1.45, 1.6, 1.4); C1.add(poste);
  const lant = new THREE.Mesh(new THREE.SphereGeometry(0.2, 16, 12), basico({ color: 0xffc860 })); lant.scale.set(1, 1.3, 1); lant.position.set(-1.2, 2.75, 1.4); C1.add(lant);
  const ll = new THREE.PointLight(0xffb850, 4, 8, 1.5); ll.position.copy(lant.position); C1.add(ll);
  const gl = new THREE.Sprite(new THREE.SpriteMaterial({ map: TX.luzQuente, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0.6 })); gl.scale.set(1.6, 1.6, 1); gl.position.copy(lant.position); C1.add(gl);
  gramado(C1, -12, 12, -14, -1.2, 900, 0.5);
}
function gramado(cena, x0, x1, z0, z1, n, alt) {
  const geo = new THREE.PlaneGeometry(0.6, alt); geo.translate(0, alt / 2, 0);
  const m = new THREE.MeshStandardMaterial({ map: TX.grama, transparent: true, alphaTest: 0.3, side: THREE.DoubleSide, roughness: 1 });
  const im = new THREE.InstancedMesh(geo, m, n * 2); const o = new THREE.Object3D(); let k = 0;
  for (let i = 0; i < n; i++) { const x = R(x0, x1), z = R(z0, z1), s = R(0.7, 1.5); for (let j = 0; j < 2; j++) { o.position.set(x, 0, z); o.rotation.set(0, j * 1.57 + R(0, 1), 0); o.scale.set(s, s, s); o.updateMatrix(); im.setMatrixAt(k++, o.matrix); } }
  cena.add(im);
}
const heroi1 = new Ator(C1, 'heroi'); heroi1.tinta = 0xc9d0e8;
const bomba1 = bomba(); C1.add(bomba1);

// ================= CENA 2: planície, acampamento e muralha (frames 25-265) =================
const C2 = new THREE.Scene(); C2.fog = new THREE.FogExp2(0x3a4670, 0.0035); ceu(C2);
C2.add(new THREE.HemisphereLight(0x8a9ed8, 0x4a3c30, 2.3));
const luaLuz = new THREE.DirectionalLight(0xa8b8ff, 0.9); C2.add(luaLuz);
const MURO_Z = 245, MURO_H = 6;
{
  const ch = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000), mat({ map: TX.terra })); ch.rotation.x = -Math.PI / 2; C2.add(ch);
  const perto = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), mat({ map: TX.terraPerto })); perto.rotation.x = -Math.PI / 2; perto.position.set(0, 0.01, 12); C2.add(perto);
  // campos em retalhos
  const cores = [0x6f8a5a, 0x7d9364, 0x5f7a50, 0x9a9a6a, 0x6a8460];
  for (let z = 40; z < 236; z += 16) for (let x = -160; x < 160; x += 20) { if (Math.abs(x + 10) < 12) continue; const p = new THREE.Mesh(new THREE.PlaneGeometry(R(15, 19), R(11, 15)), mat({ color: cores[Math.floor(R(0, 5))] })); p.rotation.x = -Math.PI / 2; p.position.set(x + 10, 0.03, z + 8); C2.add(p); }
  const estrada = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 260), mat({ color: 0x5e5246 })); estrada.rotation.x = -Math.PI / 2; estrada.position.set(0, 0.05, 120); C2.add(estrada);
  // morros (o do frame 144-147 passa na frente da lente)
  [[-2, -26, 46, 30], [-55, -31, 80, 38], [48, -30, 105, 42], [-90, -30, -60, 45], [80, -35, -90, 50], [-30, -45, -200, 70], [120, -40, 30, 55]].forEach(([x, y, z, r]) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 40, 20), mat({ color: 0x55704f })); m.position.set(x, y, z); C2.add(m); });
  for (let i = 0; i < 9; i++) { const m = new THREE.Mesh(new THREE.ConeGeometry(R(120, 220), R(70, 140), 6), mat({ color: 0x2c3654 })); m.position.set(R(-900, 900), 0, R(-1300, -900)); C2.add(m); }
  // árvores
  const tronco = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.15, 0.2, 2.2), mat({ color: 0x6a5038 }), 900);
  const copa = new THREE.InstancedMesh(new THREE.SphereGeometry(1.4, 10, 8), mat({ color: 0x5c8a4c }), 900); const o = new THREE.Object3D();
  for (let i = 0; i < 900; i++) { const x = i % 2 ? R(-45, 45) : R(-170, 170), z = R(40, 240); if (Math.abs(x) < 4) { i--; continue; } const s = R(0.8, 1.6); o.position.set(x, 1.1 * s, z); o.scale.setScalar(s); o.rotation.set(0, 0, 0); o.updateMatrix(); tronco.setMatrixAt(i, o.matrix); o.position.y = 2.6 * s; o.scale.set(s, s * 0.8, s); o.updateMatrix(); copa.setMatrixAt(i, o.matrix); }
  C2.add(tronco, copa);
  // vila perto da muralha
  for (let i = 0; i < 70; i++) {
    const x = R(-60, 60), z = i < 30 ? R(175, 236) : R(60, 175); if (Math.abs(x) < 5) continue;
    const casa = new THREE.Group(); const w = R(5, 8), d = R(4, 6);
    const c = new THREE.Mesh(new THREE.BoxGeometry(w, 2.6, d), [mat({ map: TX.janelas }), mat({ map: TX.janelas }), mat({ color: 0x3b2a1e }), mat({ color: 0x3b2a1e }), mat({ map: TX.janelas, emissive: 0x332200 }), mat({ map: TX.janelas })]); c.position.y = 1.3; casa.add(c);
    const t = new THREE.Mesh(new THREE.ConeGeometry(Math.max(w, d) * 0.78, 2.4, 4), mat({ color: rnd() > 0.5 ? 0xa8894c : 0x2e3a52 })); t.position.y = 3.8; t.rotation.y = Math.PI / 4; t.scale.set(1, 1, d / w); casa.add(t);
    casa.position.set(x, 0, z); C2.add(casa);
    const gl = new THREE.Sprite(new THREE.SpriteMaterial({ map: TX.luzQuente, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0.5 })); gl.scale.set(6, 4, 1); gl.position.set(x, 1.4, z - d / 2 - 0.4); C2.add(gl);
  }
  // muralha da cidade
  const muro = new THREE.Mesh(new THREE.BoxGeometry(400, MURO_H, 5), mat({ map: TX.pedra, color: 0xb7a08a })); muro.position.set(0, MURO_H / 2, MURO_Z + 1.4); C2.add(muro);
  for (let x = -40; x <= 40; x += 2.4) { const am = new THREE.Mesh(new THREE.BoxGeometry(1.6, 1.15, 0.7), mat({ map: TX.pedra, color: 0xc9a77e })); am.position.set(x + 1.2, MURO_H + 0.57, MURO_Z - 0.75); C2.add(am); }
  const parap = new THREE.Mesh(new THREE.BoxGeometry(80, 0.55, 0.75), mat({ map: TX.pedra, color: 0xc9a77e })); parap.position.set(0, MURO_H + 0.27, MURO_Z - 0.75); C2.add(parap);
  const chaoMuro = new THREE.Mesh(new THREE.PlaneGeometry(80, 4), mat({ map: TX.pedra, color: 0x9d8f80 })); chaoMuro.rotation.x = -Math.PI / 2; chaoMuro.position.set(0, MURO_H + 0.01, MURO_Z + 1.6); C2.add(chaoMuro);
  // acampamento inimigo: fogueira central, banco, tendas, bandeiras
  fogueira(C2, 0.9, 0, 0, 1.2);
  const banco = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.45, 0.6), mat({ color: 0x6b4a2c })); banco.position.set(-0.6, 0.22, -1.6); C2.add(banco);
  for (let i = 0; i < 9; i++) { const a = i / 9 * 6.28 + 0.3, r = R(7, 14); const tn = new THREE.Mesh(new THREE.ConeGeometry(2.4, 3.2, 4), mat({ color: rnd() > 0.5 ? 0xb9ab8e : 0x8f8a7a })); tn.position.set(Math.cos(a) * r, 1.6, -Math.abs(Math.sin(a)) * r - 3); tn.rotation.y = Math.PI / 4; C2.add(tn); }
  for (let i = 0; i < 12; i++) { const x = R(-16, 16), z = R(-22, -3); const pl = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 7), mat({ color: 0x222 })); pl.position.set(x, 3.5, z); C2.add(pl); const fl = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 2.2), basico({ map: TX.emblema, side: THREE.DoubleSide })); fl.position.set(x + 0.6, 5.6, z); C2.add(fl); }
  for (let i = 0; i < 10; i++) { const cx = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.6, 0.6), mat({ color: 0x8a6a3a })); cx.position.set(R(-6, 6), 0.3, R(-8, -2.5)); C2.add(cx); }
  // as outras fogueiras do exército (10.000 samurais)
  const tnd = new THREE.InstancedMesh(new THREE.ConeGeometry(1.6, 2.2, 4), mat({ color: 0xa79d86 }), 900);
  const pontos = []; const o2 = new THREE.Object3D(); let k = 0;
  for (let i = 0; i < 900; i++) { const x = R(-170, 170), z = R(-260, 32); if (Math.hypot(x, z) < 16) continue; o2.position.set(x, 1.1, z); o2.rotation.y = Math.PI / 4; o2.updateMatrix(); tnd.setMatrixAt(k++, o2.matrix); if (i % 3 === 0) pontos.push(x + 2, 0.6, z + 1.5); }
  tnd.count = k; C2.add(tnd);
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.Float32BufferAttribute(pontos, 3));
  C2.add(new THREE.Points(pg, new THREE.PointsMaterial({ map: TX.fogo, size: 3.2, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, color: 0xffa050 })));
  gramado(C2, 2.5, 10, 3, 30, 700, 0.35); gramado(C2, -10, -2.5, 3, 30, 700, 0.35);
}
// soldados ao redor da fogueira (lugares fixos no mundo)
const camp = [['acamp1', -2.4, 0, -1.2, 'pe'], ['acamp2', -1.5, 0.12, -1.75, 'sentado'], ['acamp3', -0.6, 0.12, -1.75, 'sentado'], ['acamp4', 0.3, 0.12, -1.75, 'sentado']].map(([v, x, y, z, p]) => { const a = new Ator(C2, v, 0.95); a.mesh.position.set(x, y + 1.5 * 0.95, z); a.p = p; a.tinta = 0xffd9b0; return a; });
for (const x of [-6, 5]) { const tl = new THREE.PointLight(0xffb060, 14, 18, 1.4); tl.position.set(x, MURO_H + 2.2, MURO_Z + 2.5); C2.add(tl); }
{ const fill = new THREE.PointLight(0x9fb0e0, 10, 25, 1.2); fill.position.set(1, MURO_H + 3, MURO_Z + 6); C2.add(fill); }
const heroiMuro = new Ator(C2, 'heroi'); heroiMuro.chao = MURO_H; heroiMuro.tinta = 0xd2d8f0;
heroiMuro.mesh.position.set(0, MURO_H + heroiMuro.alturaCabeca(), MURO_Z + 1.2);
const bomba2 = bomba(); C2.add(bomba2);

// câmera final da muralha: cabeça do herói em (436, 577) com 310 px, como no frame 218 do original
const FP50 = fpx(50);
const HM = heroiMuro.mesh.position.clone();
const dirC = new THREE.Vector3((436 - 540) / FP50, -(577 - 960) / FP50, -1);
const profM = 0.5 * FP50 / 310;
const CAM_MURO = { x: HM.x - dirC.x * profM, y: HM.y - dirC.y * profM, z: HM.z + profM, yaw: 0, pitch: 0, roll: 0, fov: 50 };
const dirLua = new THREE.Vector3((660 - 540) / FP50, -(630 - 960) / FP50, -1).normalize();
const posLua = new THREE.Vector3(CAM_MURO.x, CAM_MURO.y, CAM_MURO.z).add(dirLua.clone().multiplyScalar(1200));
lua(C2, posLua, 1200 * 190 / FP50 / 2 / 0.72);
luaLuz.position.copy(dirLua.clone().multiplyScalar(100)); luaLuz.target.position.set(0, 0, 0); C2.add(luaLuz.target);

// ================= CENA 3: tenda do capitão (frames 266-468) =================
const C3 = new THREE.Scene(); C3.background = new THREE.Color(0x2a1d1a);
C3.add(new THREE.HemisphereLight(0xffe0c4, 0x5a2a24, 1.35));
{
  const piso = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), mat({ color: 0x6e4a2e })); piso.rotation.x = -Math.PI / 2; C3.add(piso);
  const tp = new THREE.Mesh(new THREE.PlaneGeometry(7, 9), mat({ map: TX.tapete })); tp.rotation.x = -Math.PI / 2; tp.position.set(0, 0.01, -0.5); C3.add(tp);
  const parede = (w, x, z, ry) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, 3.2), mat({ map: TX.tecido, side: THREE.DoubleSide })); p.position.set(x, 1.6, z); p.rotation.y = ry; C3.add(p); };
  parede(14, 0, 6, Math.PI); parede(14, -7, 0, Math.PI / 2); parede(14, 7, 0, -Math.PI / 2);
  // parede do fundo com abertura para a paisagem
  parede(4.5, -4.75, -7, 0); parede(4.5, 4.75, -7, 0);
  const alto = new THREE.Mesh(new THREE.PlaneGeometry(5, 1.0), mat({ map: TX.tecido })); alto.position.set(0, 2.7, -7); C3.add(alto);
  const vista = new THREE.Mesh(new THREE.PlaneGeometry(9, 4.5), basico({ map: TX.vista })); vista.position.set(0, 1.6, -9); C3.add(vista);
  const placa = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.6, 0.1), mat({ color: 0xd9c59a })); placa.position.set(0, 2.75, -6.9); C3.add(placa);
  const emb = new THREE.Mesh(new THREE.CircleGeometry(0.2, 24), mat({ color: 0x222 })); emb.position.set(0, 2.75, -6.84); C3.add(emb);
  const teto = new THREE.Mesh(new THREE.ConeGeometry(10, 3.6, 4, 1, true), mat({ map: TX.teto, side: THREE.DoubleSide })); teto.position.y = 3.2 + 1.8; teto.rotation.y = Math.PI / 4; C3.add(teto);
  // móveis e objetos
  const caixa = (w, h, d, x, z, c) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat({ color: c })); m.position.set(x, h / 2, z); C3.add(m); };
  caixa(1.2, 0.7, 0.6, -5.5, -5.8, 0x8c2d1e); caixa(1.0, 0.5, 0.6, -4.2, -6.2, 0x6a3a22); caixa(1.4, 0.8, 0.6, 5.2, -6.0, 0x8c2d1e); caixa(0.8, 1.4, 0.5, 6.3, -3.5, 0x9b2a24);
  caixa(1.2, 0.55, 0.7, 2.3, -5.9, 0x5a3a24);
  const elmo = new THREE.Mesh(new THREE.SphereGeometry(0.28, 16, 12), mat({ color: 0xa8261f })); elmo.position.set(6.3, 1.65, -3.5); C3.add(elmo);
  for (const [x, z] of [[-6.2, -2], [5.6, 2.5], [-6, 3.5]]) { const v = new THREE.Mesh(new THREE.ConeGeometry(0.5, 1.4, 8), mat({ color: 0x2f7a3e })); v.position.set(x, 0.9, z); C3.add(v); const vs = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.22, 0.45), mat({ color: 0x7a4a2a })); vs.position.set(x, 0.22, z); C3.add(vs); }
  const biombo = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 2.2), mat({ color: 0x2f6a3a, side: THREE.DoubleSide })); biombo.position.set(4.4, 1.1, -4.4); biombo.rotation.y = -0.5; C3.add(biombo);
  for (const [x, y, z] of [[-6.8, 2.2, -4], [6.8, 2.2, -4], [-6.8, 2.2, 2], [6.8, 2.2, 2], [-3, 2.4, -6.9], [3, 2.4, -6.9]]) { const lt = new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 10), basico({ color: 0xffe0a0 })); lt.position.set(x, y, z); C3.add(lt); const g = new THREE.Sprite(new THREE.SpriteMaterial({ map: TX.luzQuente, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0.6 })); g.scale.set(1.4, 1.4, 1); g.position.set(x, y, z); C3.add(g); const l = new THREE.PointLight(0xffc27a, 2.2, 6, 1.5); l.position.set(x * 0.9, y, z * 0.95); C3.add(l); }
  const brs = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.25, 0.35, 16), mat({ color: 0x3a2a1a, metalness: 0.4 })); brs.position.set(-3.4, 0.6, -3.4); C3.add(brs);
  const pe = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.45), mat({ color: 0x3a2a1a })); pe.position.set(-3.4, 0.22, -3.4); C3.add(pe);
  fogueira(C3, -3.4, 0.7, -3.4, 0.6).scale.setScalar(0.55);
}
const heroiT = new Ator(C3, 'heroi'); heroiT.tinta = 0xfff0e0;
const capitao = new Ator(C3, 'capitao', 1.12); capitao.tinta = 0xfff0e0;
const bomba3 = bomba(); C3.add(bomba3);

// ---------- trilhas de câmera ----------
const CAMS = {}; window.CAMS = CAMS;
Object.assign(CAMS, integrar({ x: 0, y: 1.3, z: 3.9, yaw: 0, pitch: 0, roll: 0, dist: 3.9 }, 0, 24, 50));
nivelar(CAMS, D.T.heroi_p1, 0, 0.5, heroi1.alturaCabeca(), 0, 50);
const s2 = integrar({ x: 0.3, y: 0.7, z: 15, yaw: 0.02, pitch: -0.03, roll: 0, dist: 15 }, 25, 119, 50); Object.assign(CAMS, s2);
// 120-218: sobe sobre o acampamento, recua sobre os campos, passa pelo morro e pousa atrás do herói na muralha
{
  const c0 = s2[119]; const fw0 = new THREE.Vector3(0, 0, -1).applyEuler(new THREE.Euler(c0.pitch, c0.yaw, 0, 'YXZ'));
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const P = [V(c0.x, c0.y, c0.z), V(0.2, 3, 12), V(0, 15, 26), V(0, 22, 45), V(0.5, 26, 72), V(1.5, 22, 130), V(1, 15, 195), V(0.5, 12, 236),
    V(CAM_MURO.x - 0.2, CAM_MURO.y + 2.2, CAM_MURO.z + 0.6), V(CAM_MURO.x, CAM_MURO.y, CAM_MURO.z)];
  const alvoFinal = V(CAM_MURO.x, CAM_MURO.y, CAM_MURO.z - 10);
  const A = [V(c0.x, c0.y, c0.z).add(fw0.multiplyScalar(10)), V(0, 1, -2), V(0, 0, -14), V(0, 0, -40), V(0, 0, -20), V(0, 0, 50), V(0, 0, 130), V(0, 4, 180),
    V(CAM_MURO.x, CAM_MURO.y - 1.5, MURO_Z - 10), alvoFinal];
  const cp = new THREE.CatmullRomCurve3(P, false, 'centripetal'), ca = new THREE.CatmullRomCurve3(A, false, 'centripetal');
  let acum = [0]; for (let f = 121; f <= 218; f++) acum.push(acum[acum.length - 1] + Math.max(M[f].spd || 0, 15));
  const tot = acum[acum.length - 1];
  for (let f = 120; f <= 265; f++) {
    if (f >= 218) { CAMS[f] = { ...CAM_MURO }; continue; }
    const u = Math.pow(acum[f - 120] / tot, 0.62); const p = cp.getPointAt(u), a = ca.getPointAt(u);
    camera.position.copy(p); camera.lookAt(a); const e = new THREE.Euler().setFromQuaternion(camera.quaternion, 'YXZ');
    CAMS[f] = { x: p.x, y: p.y, z: p.z, yaw: e.y, pitch: e.x, roll: 0, fov: 50 };
  }
}
const s6 = integrar({ x: 0.2, y: 1.4, z: 3.6, yaw: 0, pitch: -0.06, roll: 0, dist: 3.0 }, 266, 372, 60);
nivelar(s6, D.T.heroi_tenda, 300, 0.5, heroiT.alturaCabeca(), 0, 60); Object.assign(CAMS, s6);
const s7 = integrar({ x: 1.6, y: 1.4, z: 3.0, yaw: 0.42, pitch: -0.08, roll: 0, dist: 2.6 }, 373, 468, 60);
nivelar(s7, D.T.capitao_final, 400, 0.56, capitao.alturaCabeca(), 0, 60); Object.assign(CAMS, s7);

// ---------- linha do tempo das ações (frames do original) ----------
const ease = t => t < 0 ? 0 : t > 1 ? 1 : t * t * (3 - 2 * t);
const lerp = (a, b, t) => a + (b - a) * t;
const falaEm = f => D.FALA.some(([a, b]) => f >= a && f <= b);
const boca = (f, fala) => fala ? 0.3 + 0.6 * Math.abs(Math.sin(f * 1.25)) : 0;
function posicionar(ator, cam, fov, trilha, f) { const t = trilha[f]; ator.mesh.position.copy(cabecaNoMundo(cam, fpx(fov), t[0], t[1], t[2], ator.headD)); }
function naMao(ator, chave) { const m = ator.maos[chave] || ator.maos.d || ator.maos.e || ator.maos.centro; return ator.noCanvas(m[0], m[1] + 40); }

function cena1(f) {
  aplicar(camera, CAMS[f]); posicionar(heroi1, camera, 50, D.T.heroi_p1, f);
  const br = f < 14 ? 'rola' : 'solta';
  heroi1.pose({ rosto: 'decidido', bracos: br, inclina: lerp(0.1, 0.55, ease(f / 24)), pernas: 'curvado' }, camera);
  if (f < 14) bomba1.position.copy(naMao(heroi1, 'e'));
  else { const t = (f - 14) / 10; const m0 = heroi1.noCanvas(70, 640); bomba1.position.set(m0.x + t * 1.6, 0.17, m0.z + t * 0.5); }
  bomba1.userData.b.rotation.z = -f * 0.35;
  return C1;
}
function cena2(f) {
  aplicar(camera, CAMS[f]);
  // a bomba rola do pé da câmera até a fogueira (25-104) e para
  const t = ease((f - 25) / 79);
  bomba2.position.set(lerp(0.35, 1.9, t), 0.17, lerp(13.6, 0.9, Math.pow(t, 0.8)));
  bomba2.userData.b.rotation.x = -lerp(0, 120, t);
  bomba2.visible = f < 200;
  camp.forEach((a, i) => { const reage = f > 96 && i === 0; a.pose({ rosto: reage ? 'susto' : (i === 2 ? 'feliz' : 'neutro'), pernas: a.p, bracos: 'baixo' }, camera); });
  // herói na muralha: segura a bomba e a ergue até cobrir a lua (238-247)
  const sobe = ease((f - 238) / 9);
  heroiMuro.pose({ rosto: 'convencido', bracos: f < 238 ? 'baixo' : 'ergue' }, camera);
  if (f >= 196) {
    if (f < 238) { bombaMuro.visible = true; bombaMuro.position.copy(heroiMuro.noCanvas(392, 640)); }
    else { const mao = heroiMuro.noCanvas(392, 640); const alvo = new THREE.Vector3(CAM_MURO.x, CAM_MURO.y, CAM_MURO.z).add(dirLua.clone().multiplyScalar(2.2)); bombaMuro.position.lerpVectors(mao, alvo, sobe); }
  } else bombaMuro.visible = false;
  return C2;
}
const bombaMuro = bomba(); C2.add(bombaMuro);
function cena3(f) {
  aplicar(camera, CAMS[f]);
  if (f <= 372) {
    posicionar(heroiT, camera, 60, D.T.heroi_tenda, f); heroiT.mesh.visible = true;
    capitao.mesh.visible = f >= 276; if (f >= 276) posicionar(capitao, camera, 60, D.T.capitao_tenda, Math.max(f, 276));
    let eh = { rosto: 'feliz', bracos: 'segura' }, ec = { rosto: 'convencido', bracos: 'baixo' }, dono = 'h';
    if (f >= 298 && f < 313) eh = { rosto: 'neutro', bracos: 'estende' };
    if (f >= 313) { eh = { rosto: 'neutro', bracos: 'baixo' }; dono = 'c'; ec = { rosto: f < 330 ? 'examina' : 'convencido', bracos: 'segura', inclina: f < 330 ? 0.35 : 0.1 }; }
    if (f >= 357) { ec = { rosto: 'neutro', bracos: 'estendeE' }; eh = { rosto: f >= 368 ? 'susto' : 'preocupado', bracos: 'segura', suor: true }; dono = 'voo'; }
    heroiT.pose(eh, camera); if (f >= 276) capitao.pose(ec, camera);
    if (dono === 'h') bomba3.position.copy(naMao(heroiT, f >= 298 ? 'd' : 'centro'));
    else if (dono === 'c') bomba3.position.copy(naMao(capitao, 'centro'));
    else { const t = (f - 357) / 15; const a = naMao(capitao, 'e'), b = naMao(heroiT, 'centro'); bomba3.position.lerpVectors(a, b, t); bomba3.position.y += Math.sin(Math.PI * t) * 0.6; }
    bomba3.visible = true;
  } else {
    posicionar(heroiT, camera, 60, D.T.heroi_final, f); posicionar(capitao, camera, 60, D.T.capitao_final, f); capitao.mesh.visible = true;
    const costas = f < 405 || (f >= 444 && f < 456);
    const fala = falaEm(f);
    let rc = f < 382 ? 'careta' : f < 417 ? 'bravo' : f < 440 ? 'susto' : 'bravo';
    capitao.pose({ rosto: rc, boca: boca(f, fala), bracos: f >= 440 ? 'braveja' : 'baixo', suor: f < 382 }, camera);
    heroiT.pose({ costas, rosto: 'preocupado', suor: !costas, bracos: 'segura', pernas: f >= 456 ? 'anda' : 'pe', fase: f * 0.5 }, camera);
    bomba3.visible = !costas; if (!costas) bomba3.position.copy(naMao(heroiT, 'centro'));
  }
  return C3;
}

// ---------- legenda: uma palavra (ou duas) por vez, branca com contorno preto, linha de base em y=1376 ----------
function legenda(f) {
  const l = D.LEG.find(([a, b]) => f >= a && f <= b); if (!l) return;
  octx.font = '900 76px Nunito'; octx.textAlign = 'center'; octx.textBaseline = 'alphabetic';
  octx.lineJoin = 'round'; octx.lineWidth = 12; octx.strokeStyle = '#000'; octx.strokeText(l[2], 540, 1376);
  octx.fillStyle = '#fff'; octx.fillText(l[2], 540, 1376);
}

function render(cena) { renderer.toneMappingExposure = cena === C2 ? 1.3 : 1.05; (cena.userData.animados || []).forEach(g => g.userData.anima(window.__f)); renderer.render(cena, camera); }
window.frame = (f) => {
  window.__f = f;
  octx.globalAlpha = 1;
  if (f <= 24) { render(cena1(f)); octx.drawImage(renderer.domElement, 0, 0); }
  else if (f <= 264) { render(cena2(f)); octx.drawImage(renderer.domElement, 0, 0); }
  else if (f <= 272) {   // fusão de 8 frames (265-272), como no original
    render(cena2(Math.min(f, 265))); octx.drawImage(renderer.domElement, 0, 0);
    render(cena3(Math.max(f, 266))); octx.globalAlpha = (f - 264) / 8; octx.drawImage(renderer.domElement, 0, 0); octx.globalAlpha = 1;
  } else { render(cena3(f)); octx.drawImage(renderer.domElement, 0, 0); }
  legenda(f);
  return out.toDataURL('image/jpeg', 0.93);
};
document.fonts.load('900 76px Nunito').then(() => { window.pronto = true; });
