import fs from 'node:fs'; import reg from '../data/images.json';
export type Photo = (typeof reg.images)[number] & { small: string };
/** The photo for a place on the site, for example "practice:tadasana", or undefined if it is not available. */
export const photo = (use: string): Photo | undefined => { const p = reg.images.find((i) => i.use === use); return p && fs.existsSync(`public${p.file}`) ? { ...p, small: p.file.replace('-1400', '-700') } : undefined; };
export const shown = () => reg.images.filter((i) => fs.existsSync(`public${i.file}`));
