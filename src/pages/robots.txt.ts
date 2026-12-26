export const GET = ({ site }: any) => new Response(`User-agent: *\nAllow: /\nDisallow: /admin/\n${site ? `Sitemap: ${new URL('/sitemap.xml', site)}\n` : ''}`);
