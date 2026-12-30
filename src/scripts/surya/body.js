// The yogi of the Sun Salutation: the same body, skin and light as in the Hatha Yoga Pradipika section (../hatha/body.js).
//   const y = await yogi(canvas); y.draw(place, {yaw, pitch, mirror}); place: 0 to 11, whole numbers are the twelve positions
// public/surya/body.bin holds 154 positions, 14 for each step. The postures are written in scripts/figures/surya.py.
import { yogi as body } from '../hatha/body.js';
export const START = { yaw: 0.42, pitch: 0.10 };
const STEP = 14;
export async function yogi(cv, url = '/surya/body.bin', skin = '/hatha/skin.webp') {
  const Y = await body(cv, url, skin), F = Y.keys.length; Object.assign(Y.look, { bot: '#263F34', bg: '#E1E9DF', mat: '#B9C9BC' });
  return { flexes: Y.flexes, low: Y.low, draw(p, { yaw = START.yaw, pitch = START.pitch, mirror = false, zoom = 1, breath = 0, aim = [-.14, 0, .94] } = {}) {
    const f = ((p * STEP) % F + F) % F, k = Math.floor(f), s = Math.abs(Math.sin(yaw)), c = Math.abs(Math.cos(yaw));
    return Y.draw({ a: 's' + k, b: 's' + (k + 1) % F, t: f - k, yaw: yaw - Math.PI / 2, pitch, mirror, breath, half: 1.06 / zoom, wide: (.93 * c + .42 * s + .06) / zoom, aim: [aim[1], -aim[0], aim[2]], mat: [.44, .98] });
  } };
}
