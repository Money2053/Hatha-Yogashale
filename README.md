# Hatha Yogashale

Website of Hatha Yogashale, an online yoga school based in Sweden. Static site built with [Astro](https://astro.build), made to be hosted on Cloudflare.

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

**Meetings:** `/meet/` and `/meet/room/` use WebRTC directly between the participants (up to 8, `MEET_MAX`). `worker/meet.js` introduces them and enforces the waiting room, host controls and the one-hour limit for hosts without a subscription. Subscriptions are set in the student list at `/api/accounts` (needs `ADMIN_KEY`). Effects (MediaPipe) and noise cancelling (RNNoise) are copied to `public/meet/vendor/` by `scripts/copy-meet.mjs`. For strict firewalls add the secrets `TURN_KEY_ID` and `TURN_KEY_API_TOKEN` (Cloudflare dashboard, Realtime, TURN). Larger groups would need a media server (Cloudflare Realtime SFU).

**Aṣṭāṅga Primary Series:** `scripts/ashtanga/content.py` writes the 44 pages (`ast-*.md`), their pictures step by step and the two led sessions. The postures are in `scripts/figures/ashtanga.py`. Every hand follows one standard (closed fingers, `closed_dir` in `person.py`).

**Yoga Nidrā:** the scripts are in `scripts/nidra/script.py`. `record.py` speaks every line once, `plan.py` fits the silences to the exact length, and `build.mjs` joins everything into complete recordings during the build. No text or recording by another teacher is used.

**Pictures:** people are rendered with Blender from the free MakeHuman body (CC0). The scripts are in `scripts/figures/` and are not part of the build. The results are in `public/fig/`, and `src/data/figures.json` holds the joints for overlays (`src/lib/figure.js`). Technique pictures and the hero in `src/lib/art.js`, diagrams in `src/components/Diagram.astro`, and movement steps, mistakes and muscle areas in `src/data/asana-visuals.json`. Approved stock photos are listed in `src/data/images.json` with creator, source and licence. The build downloads them (`scripts/fetch-photos.mjs`), makes two WebP sizes and stores them on the site; if one is unavailable, the drawing is shown. Your own photos go in `public/assets/yoga/` or `public/media/`, and each needs a licence record in `src/data/images.json`.

## Voice guidance

Recorded voices are in `public/voice/<voice>/`, one MP3 per line, named by a code made from the words (`src/scripts/lines.js`). `src/data/voices.json` lists them. They were generated with Kokoro (Apache 2.0). A line without a recording, for example after a text was edited, is spoken by the visitor's device. `npm run voices` shows which lines lack a recording. To add a person's own voice, put the MP3s and an `index.json` in a new folder and add it to `voices.json`. Scripts live in each practice under `guide`. `{r}` and `{l}` become right and left and swap on the second side. Code: `src/scripts/voice.js`, `coach.js`, `player.js`.

## Going live

1. In Cloudflare, create a Worker from this repository. Build command: `npm run build`. Deploy command: `npx wrangler deploy`.
2. Fill in `src/data/settings.json`: `siteUrl`, `contactEmail`, business details, instructor.
3. `siteUrl` switches on canonical links, the RSS link and the sitemap.

## Translations

English is at the root. Swedish (`/sv/`) and Kannada (`/kn/`) are reserved in `astro.config.mjs`. To add one: translate `src/i18n/en.json`, add content in `src/content/<type>/<locale>/`, and add localised routes that pass the locale to `catalogue()`. Kannada also needs a Kannada font.

## Later phases

Payments and paid courses.

## Classical texts
The complete texts are in `src/data/verses/`: Yoga Sūtras (195 sutras plus the extra one some editions have, as 3.21a), Haṭha Pradīpikā (392 verses) and Bhagavad Gītā (700). Pages: `src/pages/knowledge/[subject]/chapter-[n].astro`. Search index: `/verses.json`.

Fields: `id`, `dev` and `iast` (lines), `tr` (older published translation), `mean` (additional explanation), `words`, `sp` (speaker), `head`, `note`, `risk` (safety note), `with` (translated together with another verse). Every build checks the Devanāgarī against the IAST letter by letter and stops on a mismatch.

Sources:
- Gītā: Bhagavad Gita verse data from readgita.com (https://readgita.com), CC BY 4.0. The credit must stay on the Credits page. Annie Besant’s 1922 translation is in the public domain.
- Yoga Sūtras: Charles Johnston, 1912, public domain (Project Gutenberg 2526). The additional explanations are ours.
- Haṭha Pradīpikā: Pancham Sinh, 1914, public domain. The translation is left out for 3.33–3.36 (injury risk) and 3.83–3.103 (sexual practices).
- The Sanskrit of the last two follows GRETIL e-texts. GRETIL’s own files carry a non-commercial licence, so do not republish those files. The Sanskrit wording itself is ancient and free.
- ISKCON’s “Bhagavad-gītā As It Is” and other modern translations are under copyright. Do not copy them here without written permission.

**Never change a verse silently.** The Sanskrit and the translations stay as the sources give them. Possible slips are stored in `slip` as [language, reading, proposal], shown beside the verse and listed at `/knowledge/text-sources/`. Change a verse only after a check against a printed edition, and record which one. A corrected place keeps its earlier reading in `fix` as [earlier reading, correction]; 46 places in the Haṭha Pradīpikā were corrected on 30 December 2026 after the Nirṇaya-sāgara edition of 1882. Our own words belong only in `mean`, shown as “Additional explanation”.

## Student accounts and Yogi (the server)
`worker/` runs on Cloudflare Workers and answers `/api/*` only. Everything else is static files.
- **Accounts:** `worker/accounts.js`, stored in a SQLite Durable Object in the EU. The sign-up questions are in `worker/options.js` (used by the form and the server). Injuries are health data: optional, and kept only with separate consent.
- **Forgotten password:** a recovery code is shown once at sign-up. It works without email.
- **Secrets** (Cloudflare > Workers & Pages > hatha-yogashale > Settings > Variables and Secrets): `ADMIN_KEY` opens the student list at `/api/accounts`. `BREVO_API_KEY` and `MAIL_FROM` switch on confirmation and password emails. `MAIL_REPLY_TO` is optional.
- **Yogi:** `worker/search.js` finds passages without AI in `/yogi/knowledge.json` (built from the verses, lessons and `src/data/yogi/library.json`). `worker/yogi.js` sends them to Workers AI to write an answer. Questions are not stored. Limits are in `LIMITS`.
- **The library:** public-domain translations only. Left out: passages on self-injury and sexual practices, and Śiva Saṁhitā 4.53–75. Do not add modern translations that are under copyright.

## Learning, assessments and certificates
- **Record:** `src/scripts/store.js` keeps everything in the browser (localStorage). With an account, `src/scripts/sync.js` keeps a copy in the account. `open` holds the time a lesson, practice or quiz was last opened, `done` what is completed or passed, `cert` the certificates issued.
- **Dashboard:** `/my-learning/` (`src/scripts/me.js`) uses only that record. It never estimates.
- **Assessments:** quizzes have `kind`: `quiz`, `chapter`, `module` or `final`. 80 percent is needed to pass (`passMark`). Answer order is shuffled.
- **Courses:** `final` names the final assessment. A certificate opens only when the student is enrolled, every part is completed and every assessment passed (`standing` in `src/scripts/course.js`).
- **Certificate:** it states that identity and practice are not checked and that it is not a qualification. Anyone can edit their own browser data, so do not treat it as proof. Verified certificates need accounts.
- **Chapter guides:** `src/data/guides.json`. **Commentary quotations:** `verse.commentary` in a lesson. Quote exactly and keep the summary separate.

## Classes, bookings and payments
- `/book/` is the calendar for students, `/book/manage/` is for the teacher. The first visit there asks for `ADMIN_KEY` once.
- The server part is `worker/book.js`. It uses the same database as the student accounts.
- `STRIPE_SECRET_KEY` (secret in Cloudflare) switches online payment on. A key that starts with `sk_test_` tries everything without real money. No webhook is needed.
- Refund until 24 hours before a class (`CANCEL_HOURS`), withdrawal from a subscription within 14 days (`WITHDRAW_DAYS`).

## Who may open what (admin)

- `/manage/` is the admin page: approve or block people, give subscriptions and personal access, set a level for every group and page, and decide who may join video calls.
- The admin is the account whose email is in the Cloudflare variable `ADMIN_EMAIL` (several: separated by commas). Sign up on the site first, then add the variable. Do not write the address in this repository. An account opened with `ADMIN_KEY` on `/book/manage/` is an admin too.
- Nothing is locked until the admin has chosen how to begin on `/manage/`. From then on, new accounts wait for approval.
- `worker/control.js` holds the rules (tables `rules` and `grants`, column `users.status`) and the gate that stands before every page, the Yoga Nidrā recordings, the text search, the sitemap and Yogi's sources. Changes take up to five seconds.
- `src/pages/manage/items.json.ts` lists every page at build time, so new lessons appear on the admin page by themselves.
- Pictures in `/fig/` and the short voice clips in `/voice/` are not behind the lock. Lesson texts are also readable in this repository while it is public.

## Sūrya Namaskāra

- `/practice/surya-namaskara/` is one page with its own player (`src/scripts/surya/player.js`) and a live 3D figure (`body.js`, WebGL2). Texts, mantras and paces are in `src/data/surya.json`, the spoken lines in `src/data/surya-lines.json`.
- `public/surya/body.bin` holds the body and 154 positions, from the first to the twelfth posture. The postures are written in `scripts/figures/surya.py`; `scripts/surya/` holds the export, the recorder and the still pictures. These scripts need Blender's Python module, MakeHuman (CC0) and the Kokoro voice model.
- To use another voice, replace the files in `public/surya/voice/male` or `female` and keep the names. A mantra may last up to 5.9 seconds.

## Haṭha Yoga Pradīpikā section
- `/practice/hatha-pradipika/` lists 30 practices (`src/content/practices/en/hp-*.md`) and three guided sessions. The complete course is `/courses/hatha-yoga-pradipika/`: 29 lessons (`lessons/en/hyp-*.md`), five tests and a final exam. The short course `hatha-pradipika-study` is separate and unchanged.
- These files are written by `python3 scripts/hatha/practices.py` and `python3 scripts/hatha/course.py`. Edit the scripts, or edit the pages in the CMS and then stop using the scripts: running a script overwrites its pages.
- The yogi is drawn live (`src/scripts/hatha/body.js`, WebGL2) and moved by `viewer.js`, always from the front, the side and the back. `public/hatha/body.bin` holds the body and 38 key positions; the positions are written in `scripts/figures/hatha.py`. The voice guidance tells him what to do with the browser events `hys:step` and `hys:stop`.
- The yogi has no beard, no shirt and no trousers, only shorts. Hand gesture: thumb and index finger make a ring, the other three fingers are long and together, the hand rests on the knee.
- The skin (`public/hatha/skin.webp`) is mixed from two photographic MakeHuman skins (CC0, from the npm package `ara3d-data`). `scripts/hatha/uv.py` joins the skin map to the body. The Sun Salutation uses the same body, skin and light (`src/scripts/surya/body.js` is a thin layer over `src/scripts/hatha/body.js`).
- `python3 scripts/hatha/pictures.py` takes the still pictures in `public/fig/hatha/`.
- No practice in this section holds the breath. Dhauti, basti, thread neti, khecarī, vajrolī, mūrcchā, plāvinī, mahābandha, mahāvedha and śakticālana are explained and not taught.
- The explanations are our own words. The Bihar School edition was used for study only. Never copy text or pictures from it.

