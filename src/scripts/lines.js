// Shared by the website and the recording script, so that both find the same file for the same words.
export const swap = (t, second) => t.replace(/\{([lr])\}/g, (_, s) => ((s === 'r') !== !!second ? 'right' : 'left'));
export function key(text) { let a = 0x811c9dc5, b = 0x1234567; for (const c of text.trim()) { const n = c.codePointAt(0); a = Math.imul(a ^ n, 0x01000193) >>> 0; b = Math.imul(b ^ n, 0x5bd1e995) >>> 0; } return a.toString(36) + b.toString(36); }
