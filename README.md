# Hatha Yogashale

Website of a school that teaches haṭha yoga in person. Static site built with [Astro](https://astro.build), made to be hosted on Cloudflare.

```sh
npm install
npm run dev      # work locally
npm run build    # checks the Sanskrit, then builds into dist/
```

## Where things are

| What | Where |
| --- | --- |
| Lessons, practices, sessions, courses, quizzes | `src/content/<type>/en/` |
| School details, events, pathways, glossary, chapters | `src/data/` |
| Page templates | `src/pages/`, `src/components/`, `src/layouts/` |
| Design | `src/styles/global.css` |
| Interface text | `src/i18n/en.json` |
| Content editor | `/admin/` (configured in `public/admin/config.yml`) |

Content and presentation are separate: a new content file gets its page, cards, search entry and sitemap line from the templates.

- `draft: true` keeps an item off the site. The build stops if a published item links to a missing or draft one.
- `scripts/check-sanskrit.mjs` compares Devanagari with IAST letter by letter. It finds typing errors, not wrong readings. Proofread against a printed edition.

## Pictures

Illustrations are drawn in code: postures from joint positions in `src/data/poses.json` (`src/lib/figure.js`), technique pictures and the hero in `src/lib/art.js`, diagrams in `src/components/Diagram.astro`, and movement steps, mistakes and muscle areas in `src/data/asana-visuals.json`. Approved stock photos are listed in `src/data/images.json` with creator, source and licence. The build downloads them (`scripts/fetch-photos.mjs`), makes two WebP sizes and stores them on the site; if one is unavailable, the drawing is shown. Your own photos go in `public/assets/yoga/` or `public/media/`, and each needs a licence record in `src/data/images.json`.

## Voice guidance

Recorded voices are in `public/voice/<voice>/`, one MP3 per line, named by a code made from the words (`src/scripts/lines.js`). `src/data/voices.json` lists them. They were generated with Kokoro (Apache 2.0). A line without a recording, for example after a text was edited, is spoken by the visitor's device. `npm run voices` shows which lines lack a recording. To add a person's own voice, put the MP3s and an `index.json` in a new folder and add it to `voices.json`. Scripts live in each practice under `guide`. `{r}` and `{l}` become right and left and swap on the second side. Code: `src/scripts/voice.js`, `coach.js`, `player.js`.

## Going live

1. In Cloudflare, create a Worker from this repository. Build command: `npm run build`. Deploy command: `npx wrangler deploy`.
2. Fill in `src/data/settings.json`: `siteUrl`, `contactEmail`, business details, instructor.
3. `siteUrl` switches on canonical links, the RSS link and the sitemap.

## Translations

English is at the root. Swedish (`/sv/`) and Kannada (`/kn/`) are reserved in `astro.config.mjs`. To add one: translate `src/i18n/en.json`, add content in `src/content/<type>/<locale>/`, and add localised routes that pass the locale to `catalogue()`. Kannada also needs a Kannada font.

## Later phases

Student accounts replace `src/scripts/store.js`, the one place that reads and writes progress. Payments come after that.
