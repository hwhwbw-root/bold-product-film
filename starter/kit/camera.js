export const WIDE = { x: 960, y: 540, z: 1, r: 0 };
export const mixCam = (a, b, k) => (k <= 0 ? a : k >= 1 ? b : { x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k, z: a.z * Math.pow(b.z / a.z, k), r: a.r + (b.r - a.r) * k });
export const frame = (wx, wy, sx, sy, z, r = 0) => {
  const a = (r * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a), dx = (sx - 960) / z, dy = (sy - 540) / z;
  return { x: wx - (c * dx + s * dy), y: wy - (-s * dx + c * dy), z, r };
};
export function rig(node) {
  node.style.transformOrigin = "0 0";
  return {
    set(cam, shakeY = 0) {
      const still = cam.x === 960 && cam.y === 540 && cam.z === 1 && cam.r === 0 && !shakeY;
      node.style.transform = still ? "" : `translate(960px,${540 + shakeY}px) rotate(${cam.r}deg) scale(${cam.z}) translate(${-cam.x}px,${-cam.y}px)`;
    },
  };
}
export const toScreen = (cam, wx, wy) => {
  const a = (cam.r * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a), dx = wx - cam.x, dy = wy - cam.y;
  return [960 + cam.z * (c * dx - s * dy), 540 + cam.z * (s * dx + c * dy)];
};
