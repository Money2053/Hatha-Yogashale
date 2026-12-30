// The yogi of the Sun Salutation. The body, skin and light are in ../yogi/body.js.
//   const y = await yogi(canvas); y.draw(place, {yaw, pitch, mirror}); place: 0 to 11, whole numbers are the twelve positions
// public/surya/yogi.bin holds 154 positions, 14 for each step. They are made by scripts/yogi/.
import { yogi as body } from '../yogi/body.js';
export const START = { yaw: 0.42, pitch: 0.10 };
const STEP = 14;
export async function yogi(cv, url = '/surya/yogi.bin', skin = '/yogi/skin.webp') {
  const Y = await body(cv, url, skin);
  return { low: Y.low, still: () => Y.cam.still, draw(p, { yaw = START.yaw, pitch = START.pitch, mirror = false, zoom = 0, breath = 0, aim = [-.14, 0, .94] } = {}) {
    if (!zoom) return Y.draw({ frame: p * STEP, yaw: yaw - Math.PI / 2, pitch, mirror, breath, fit: true, mat: [.44, .98] }); // the camera follows the body
    const s = Math.abs(Math.sin(yaw)), c = Math.abs(Math.cos(yaw));
    return Y.draw({ frame: p * STEP, yaw: yaw - Math.PI / 2, pitch, mirror, breath, half: 1.06 / zoom, wide: (.93 * c + .42 * s + .06) / zoom, aim: [aim[1], -aim[0], aim[2]], mat: [.44, .98] });
  } };
}
