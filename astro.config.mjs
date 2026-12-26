import { defineConfig } from 'astro/config';
import fs from 'node:fs';
const s = JSON.parse(fs.readFileSync('./src/data/settings.json', 'utf8'));
export default defineConfig({
  site: process.env.SITE_URL || s.siteUrl || undefined,
  trailingSlash: 'always',
  // English lives at the root. Swedish will be /sv/ and Kannada /kn/.
  i18n: { defaultLocale: 'en', locales: ['en', 'sv', 'kn'], routing: { prefixDefaultLocale: false } },
});
