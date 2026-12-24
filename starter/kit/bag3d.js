import * as THREE from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const LOOKS = {
  matte: { body: "#1b1a19", label: "#34322f", ink: "#ece6da", text: "COFFEE" },
};

function paint(look, front) {
  const c = document.createElement("canvas");
  c.width = 1024; c.height = 1600;
  const x = c.getContext("2d");
  x.fillStyle = look.body; x.fillRect(0, 0, 1024, 1600);
  x.fillStyle = "rgba(255,255,255,.05)"; x.fillRect(0, 0, 1024, 118);
  x.strokeStyle = "rgba(255,255,255,.16)"; x.lineWidth = 4; x.setLineDash([22, 14]);
  x.beginPath(); x.moveTo(0, 122); x.lineTo(1024, 122); x.stroke(); x.setLineDash([]);
  if (front) {
    x.fillStyle = "rgba(0,0,0,.55)"; x.beginPath(); x.arc(512, 270, 34, 0, 7); x.fill();
    x.strokeStyle = "rgba(255,255,255,.14)"; x.lineWidth = 5; x.beginPath(); x.arc(512, 270, 46, 0, 7); x.stroke();
    x.fillStyle = look.label; x.fillRect(172, 560, 680, 560);
    x.fillStyle = look.ink; x.textAlign = "center";
    x.font = "800 148px Bricolage"; x.letterSpacing = "-4px"; x.fillText(look.text, 512, 880);
    x.fillRect(452, 960, 120, 7);
    x.font = "600 40px Hanken"; x.letterSpacing = "8px"; x.fillText("250 G", 516, 1050);
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}

function side(sign) {
  const nx = 60, ny = 90, g = new THREE.PlaneGeometry(1, 1, nx, ny), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const u = p.getX(i) + 0.5, v = p.getY(i) + 0.5;
    const half = 0.66 - 0.1 * v + 0.02 * Math.sin(v * Math.PI);
    const a = Math.abs(u * 2 - 1);
    const across = Math.pow(Math.max(0, 1 - Math.pow(a, 2.6)), 0.62);
    const top = Math.min(1, Math.max(0, (0.93 - v) / 0.42));
    const up = Math.sin((top * Math.PI) / 2) * (0.86 + 0.14 * (1 - v));
    const crease = 0.012 * Math.sin(u * 9 + v * 21) * up + 0.01 * Math.sin(u * 23 - v * 13) * up;
    const z = sign * (0.34 * up + crease) * across;
    p.setXYZ(i, (u * 2 - 1) * half * sign, (v - 0.5) * 2.1, z);
  }
  g.computeVertexNormals();
  return g;
}

export async function createBag({ canvas, look = "matte", size = 1100 } = {}) {
  await Promise.all([document.fonts.load("800 148px Bricolage"), document.fonts.load("600 40px Hanken")]);
  canvas.width = canvas.height = size;
  const r = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true });
  r.setSize(size, size, false);
  r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.15;
  const scene = new THREE.Scene();
  scene.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.62;
  const key = new THREE.DirectionalLight("#fff1e2", 2.6); key.position.set(-3, 3.2, 4); scene.add(key);
  const rim = new THREE.DirectionalLight("#ffb08a", 2.2); rim.position.set(4, 1, -2.5); scene.add(rim);
  const cam = new THREE.PerspectiveCamera(24, 1, 0.1, 50); cam.position.set(0, 0, 6.2);
  const bag = new THREE.Group();
  for (const s of [1, -1]) bag.add(new THREE.Mesh(side(s), new THREE.MeshPhysicalMaterial({ map: paint(LOOKS[look], s > 0), roughness: 0.6, metalness: 0.06, clearcoat: 0.1, clearcoatRoughness: 0.5 })));
  scene.add(bag);
  return {
    render({ rx = 0, ry = 0, rz = 0, squash = 0 } = {}) {
      bag.rotation.set(rx, ry, rz);
      bag.scale.set(1 + squash * 0.6, 1 - squash, 1 + squash * 0.6);
      bag.position.y = -1.05 * squash;
      r.render(scene, cam);
    },
  };
}
