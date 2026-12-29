// Puts the free programs for background effects (MediaPipe, Apache 2.0) and noise cancelling (RNNoise, MIT) on our own site.
import fs from 'node:fs';
const out = 'public/meet/vendor/', m = 'node_modules/@mediapipe/selfie_segmentation/', n = 'node_modules/@sapphi-red/web-noise-suppressor/'; fs.mkdirSync(out, { recursive: true });
for (const f of fs.readdirSync(m)) if (/^selfie_segmentation/.test(f)) fs.copyFileSync(m + f, out + f);
fs.copyFileSync(n + 'dist/rnnoise/workletProcessor.js', out + 'rnnoise.js'); fs.copyFileSync(n + 'dist/noiseGate/workletProcessor.js', out + 'gate.js');
for (const f of ['rnnoise.wasm', 'rnnoise_simd.wasm']) fs.copyFileSync(n + 'dist/' + f, out + f); fs.copyFileSync(n + 'LICENSE', out + 'LICENSE-noise.txt');
