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

## Classical texts
The complete texts are in `src/data/verses/`: Yoga Sūtras (195 sutras plus the extra one some editions have, as 3.21a), Haṭha Pradīpikā (392 verses) and Bhagavad Gītā (700). Pages: `src/pages/knowledge/[subject]/chapter-[n].astro`. Search index: `/verses.json`.

Fields: `id`, `dev` and `iast` (lines), `tr` (older published translation), `mean` (plain meaning), `words`, `sp` (speaker), `head`, `note`, `risk` (safety note), `with` (translated together with another verse). Every build checks the Devanāgarī against the IAST letter by letter and stops on a mismatch.

Sources:
- Gītā: Bhagavad Gita verse data from readgita.com (https://readgita.com), CC BY 4.0. The credit must stay on the Credits page. Annie Besant’s 1922 translation is in the public domain.
- Yoga Sūtras: Charles Johnston, 1912, public domain (Project Gutenberg 2526). The plain meanings are our own working version.
- Haṭha Pradīpikā: Pancham Sinh, 1914, public domain. 2.22, 2.42, 3.43, 3.48 and 4.33 are our own working version. The translation is left out for 3.33–3.36 (injury risk) and 3.83–3.103 (sexual practices).
- The Sanskrit of the last two was compared with GRETIL e-texts. GRETIL’s own files carry a non-commercial licence, so do not republish those files. The Sanskrit wording itself is ancient and free.
- ISKCON’s “Bhagavad-gītā As It Is” and other modern translations are under copyright. Do not copy them here without written permission.

Slips in the electronic copy of the Haṭha Pradīpikā that we corrected. A Sanskrit reader should confirm them against a printed edition:
- 1.13: niḥśesa → niḥśeṣa
- 1.16: jñānāś ca → jñānāc ca
- 1.26: sambadya → sambadhya
- 1.26: bhaved kūrma → bhavet kūrma
- 1.28: śrīmatysa → śrīmatsya
- 1.44: tathaikāsminn → tathaikasminn
- 1.48: utthāpy → utthāpya
- 1.65: navanītasiddhā → navanītasitā
- 1.67: yuvo → yuvā
- 2.1: dṛdhe → dṛḍhe
- 2.4: malākalāsu → malākulāsu
- 2.12: bhaved sveda kampo → bhavet svedaḥ kampo
- 2.17: vividhāḥ rogāḥ → vividhā rogāḥ
- 2.28: dhāntvadriyā → dhātvindriyā
- 2.39: antakabhyāt → antakabhayāt
- 2.43: vicitra kumbhakā → vicitrakumbhakā
- 2.47: āpānam → apānam
- 2.69: mūrcchākhyeyaṃ → mūrcchanākhyeyaṃ
- 3.4: brahmarandhraḥ → brahmarandhraṃ
- 3.20: niṣpīḍyaṃ → niṣpīḍya
- 3.27: sanāḍayec → saṃtāḍayec
- 3.51: ūrdvhāsyo → ūrdhvāsyo
- 3.56: tava bandho → tatra bandho
- 3.69: brahmanāḍyaṃ taraṃ → brahmanāḍyantaraṃ
- 3.79: viparītākhā → viparītākhyā
- 3.88: binduṃ jayati → binduṃ mṛtyuṃ jayati
- 3.106: tad vāraṃ → tad dvāraṃ
- 4.10: kubhair → kumbhair
- 4.17: suṣumnā → suṣumṇā
- 4.45: sūrcyā → sūryā
- 4.61: naivolabhyate → naivopalabhyate
- 4.67: antāstham → antaḥstham
- 4.97: vismṛtaya → vismṛtya
- 4.101: paramāteti → paramātmeti
- 4.106: dundhubhi → dundubhi
- 4.114: vidur → bindur
