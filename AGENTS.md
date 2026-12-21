# AGENTS.md — working on *En français*

A guide for any AI agent (or human) who has to **access, extend or maintain** this
project. It complements [`CLAUDE.md`](CLAUDE.md), which holds the short, binding
rules for adding lessons; this file holds the map, the workflows, the checks, the
traps we already fell into, and — importantly — the **taste and preferences** of
the person this app is for. Read §1–§3 first, then jump to the workflow you need.

---

## 1. What this project is

*En français* is a **PWA** (installable on Android and desktop, works offline) that
a single adult learner uses to revise French for the **TEF**. The learner follows
the Hachette textbooks *Inspire 1* (level A1) and *Inspire 2* (level A2). The app
turns each textbook lesson into short sections with:

- a reference **table** and an English **gotchas note**,
- **phrases** that can be played aloud with a natural neural voice,
- **self-checking fill-in exercises**,
- an optional oral or written **task** with a model answer,

plus progress tracking, a "weak spots" list, a targeted quiz/listening mode and
(on request) generated **revision sheets**.

| Fact | Value |
|---|---|
| Live site | `https://n-t-sh.github.io/en-francais/` |
| Repo | `N-T-SH/en-francais` (public) |
| Textbooks (private) | repo `N-T-SH/notes` (contains both scanned PDFs; never copy them here) |
| Stack | Vite 8 · React 19 · TypeScript 7 · zod 4 · vitest 5 · vite-plugin-pwa (Workbox) |
| Hosting | GitHub Pages, built by `.github/workflows/deploy.yml` on every push to `main` |
| Content | plain JSON in `content/` (no CMS, no backend, no database) |
| User data | `localStorage` on each device; export/import JSON in *Réglages* |

There is **no server**. Everything is static. If you are tempted to add a backend,
re-read the learner's brief in §8 first: they explicitly deferred API-key features.

---

## 2. Quick start

```sh
npm ci                # install (node 22 in CI)
npm run dev           # http://localhost:5173
npm run validate      # schema + lint of every JSON in content/
npm test              # vitest (content structure, answer checking, audio, store…)
npm run build         # validate → tsc --noEmit → vite build   (this is what CI runs)
npm run preview       # serve dist/ (default port 4173) — use for browser checks
```

`npm run build` is the single command that proves a change is shippable. CI
(`.github/workflows/ci.yml`) runs `npm test` + `npm run build` on every branch
except `main`; the deploy workflow runs them on `main` and then renders audio.

---

## 3. Access, environment and tooling

### 3.1 Git and branches

- `main` is the default branch and **the only branch that deploys**. Pages is
  configured with *Source: GitHub Actions*, and the `github-pages` environment
  must allow `main` (this was broken once; see §9).
- Sessions are often assigned a working branch (e.g. `claude/…`). The workflow the
  owner has accepted throughout this project: develop on the assigned branch, then
  also push the same commit to `main` (`git push origin HEAD:main`) once checks
  pass, because that is what publishes. **If your instructions say otherwise, or
  you are unsure, ask.** Never force-push `main`.
- Do not open pull requests unless asked. The project has never used them.
- Commit messages: imperative, specific (*"Inspire 2 Unité 6 (Leçons 21–24)"*), one
  logical unit per commit (typically one textbook unit of lessons).
- If `main` has moved (another session pushed), `git fetch` and merge it before
  pushing; do not discard other sessions' lessons. Renumber yours if numbers clash.

### 3.2 GitHub access

Depending on the session, GitHub is reached through `gh api <REST endpoint>` (the
built-in GitHub MCP server has been retired in some environments; GraphQL-based
`gh pr/issue/run` commands fail). Public read endpoints on `api.github.com` also
work with plain `curl` through the sandbox proxy. Check what you actually have
(`command -v gh`) rather than assuming. If you have no GitHub access, say so; do
not hunt for workarounds.

### 3.3 The textbooks (private repo)

The PDFs live in the learner's **private** repo `N-T-SH/notes`
(`inspire 1, livre de l'élève 1 …pdf`, `Inspire 2 - Livre de l'élève (compressed).pdf`).
Attach it with the platform's `add_repo` tool, then clone it **once** somewhere
outside this repo (`/home/user/notes`), with a long timeout (the PDFs are ~40 MB).
Rules:

- Never commit the PDFs, page images, extracted text or any of the book's
  documents/exercises into this public repo.
- The PDFs are **scanned images with no text layer** (`pdftotext` returns nothing,
  OCR tools are not installed). You must *look at rendered pages*.
- Render pages with PyMuPDF (`pip install pymupdf`; in one environment only
  `python3.13` had it) or `pdftoppm -r 110 -f N -l N`. 1.4–1.6× zoom is readable.
  Contact sheets (many pages at 0.4×) are a cheap way to find unit boundaries.
- **Page numbers**: the PDF index is not the printed page. In *Inspire 2*, printed page N
  is at 0-based index N+1 (printed 14 = index 15). The Sommaire is at 0-based indices
  10–13. Find a lesson there, then confirm by viewing the page.
- Run any script that parses an untrusted file with `python3 -I`.

### 3.4 Sandbox limits worth knowing

| Thing | Status |
|---|---|
| `api.github.com`, npm, PyPI | reachable |
| `*.github.io` (the live site) | **not** reachable — verify via the Actions API/logs, not by fetching the site |
| Edge/Google/Azure TTS | not reachable — **audio can only be generated in CI** |
| Chromium for screenshots | preinstalled at `/opt/pw-browsers/chromium` (don't run `playwright install`) |
| Free disk | finite; delete `dist/`, caches, scratch renders if it runs out |

---

## 4. Repository map

```
AGENTS.md  CLAUDE.md  README.md
content/
  lessons/        one JSON per lesson (A1: NN-<id>.json, A2: a2-NN-<id>.json, bonus 99-…)
  revisions/      generated revision sheets (YYYY-MM-DD-<id>.json) — none yet
docs/ai.md        how to generate lessons with any LLM provider
scripts/
  validate-content.ts   schema + lint of all content (run by `npm run validate`)
  build-audio.ts        pre-renders every phrases[].fr with a neural voice (CI only)
  generate.ts           CLI around src/ai (lesson/revision generation)
src/
  content/schema.ts     ★ zod schemas + lintDoc + phone-number guard (the spec)
  content/index.ts      loads JSON via import.meta.glob, levels, unit groups, sectionIndex
  content/answers.ts    answer normalisation/checking (accent tolerant)
  state/store.ts        external store (localStorage), SECTION_MOVES migration
  audio/speech.ts       manifest + neural clip playback with device-voice fallback
  ui/blocks.tsx         renderers for each block type (NoteText handles "- " bullets)
  ui/router.ts          hash router (#/lecon/<id>/<section>, #/reviser…, #/reglages)
  views/                Home (level tabs, units), LessonView, Revise, SheetView, Settings
  ai/                   provider-agnostic LlmProvider (Anthropic + OpenAI-compatible)
  styles.css            the whole "cahier" theme, light + dark
tests/                  vitest: content structure, answers, audio, store migration, ai
vite.config.ts          PWA manifest + Workbox caching (audio CacheFirst, manifest NetworkFirst)
.github/workflows/      ci.yml (branches/PRs) · deploy.yml (main → build → audio → Pages)
```

Routes are hash-based so GitHub Pages needs no rewrites:
`#/` · `#/lecon/<lessonId>/<sectionId>` · `#/reviser` · `#/reviser/quiz|ecoute` ·
`#/reviser/fiche/<id>` · `#/reglages`.

Persistent keys: `en-francais:v1` (progress, weak spots, results, settings) and
`en-francais:level` (last selected level tab).

---

## 5. Content model (summary — `src/content/schema.ts` is the source of truth)

**Lesson** = `id, order, number, unit, unitTitle, kicker, title, summary, level, sections[]`.
**Section** = `id, title, minutes, lede, blocks[]`. **Blocks** (discriminated by `type`):

| type | Purpose | Key fields |
|---|---|---|
| `table` | reference (verbs, rules, contrasts) | `headers`, `rows` (cell count must equal headers), `note` |
| `note` | prose; `- ` lines become bullets | `tone` = `warning` (gotchas) / `tip` / `info`, `title`, `text` |
| `phrases` | audio chips | `items[].fr` (spoken), `label`, `en`, `icon` |
| `exercise` | self-checking fill-in | `items[].prompt` with `___`, `answers[]`, `choices`, `hint` |
| `task` | open speaking/writing | `mode` oral/written, `prompt`, `model` |

### 5.1 Hard rules (enforced by `npm run validate` or by tests)

- One entry in `answers` **per `___`** in the prompt. Alternatives in one entry: `"a | b"`.
- Table rows have exactly as many cells as `headers`.
- Section ids are unique within a lesson; lesson ids unique across the whole library;
  ids are lowercase kebab-case without accents.
- No digit sequence that looks like a phone number unless it is in the fictional
  ranges `01 99 00 xx xx` / `06 39 98 xx xx` (`+33 6 39 98…`).
- A2 lessons: id starts with `a2-`, `unit = ceil(number / 4)`, `order = 100 + number`.
- `level` ∈ `A1 | A2 | B1 | B2` (the schema enum); lesson numbers restart at 1 per book.

### 5.2 Rules the validator does **not** enforce (check them yourself)

- **`choices` must contain the answer.** If an item has `choices`, every answer
  alternative should appear in it (case-insensitive). A wrong one makes the exercise
  unanswerable. A 10-line script over `content/lessons/*.json` catches this; run it.
- **`phrases[].fr` is read by TTS**: write numbers, years, prices and phone numbers
  **in words**, and put the digits in `label` (`fr: "Il est midi et demi", label: "12 h 30"`).
  No digits in `fr`.
- **Gender/number agreement and fixed elisions** in answers (`d'`, `l'`, `qu'`).
  Accepted spellings are normalised (case, punctuation, `’`→`'`); missing accents
  give an "accents" verdict that counts as correct, so don't rely on accents to
  distinguish two answers.
- Blank prompts: a prompt with **no** `___` shows a single answer field.

### 5.3 Library layout and numbering

| Level | Book | Files | Lessons | Units |
|---|---|---|---|---|
| A1 | *Inspire 1* | `NN-<id>.json` (ids unprefixed) | 1–31 + bonus 99 (*L'heure*) | 8 |
| A2 | *Inspire 2* | `a2-NN-<id>.json` | 1–32 | 8 |
| B1/B2 | *Inspire 3/4* | `b1-…`, `b2-…` (not added) | — | — |

Full unit tables are in `CLAUDE.md`. Section keys used by progress tracking are
`lessonId/sectionId`; the UI shows `A2·3.2` (level·lesson.section). **Never rename a
lesson or section id casually**: saved progress is keyed on it. If you must move a
section, add the old→new key to `SECTION_MOVES` in `src/state/store.ts` (there is a
test that every target exists).

---

## 6. Workflows

### 6.1 Add lessons from a textbook (the most common job)

1. Locate the lesson pages (Sommaire → page contact sheets → individual pages at 1.5×).
   Each lesson spans 2 pages (*Comprendre / Agir / Grammaire / Vocabulaire / Phonétique /
   Culture(s)*); "Techniques pour…" lessons also span 2 pages and contain a
   *médiation* task.
2. For each lesson note: title, *savoir-faire*, grammar tables, vocabulary lists,
   phonetics, task wording. **Do not copy documents, article text, dialogues or
   exercise sentences.**
3. Write **your own** examples, dialogues, phrases and exercises on the same topics
   (§8.2). Make the target grammar/vocabulary identical to the book's.
4. Build the JSON with a small throw-away generator script (kept **outside** the
   repo, e.g. in the session scratchpad). A compact Python helper is enough:

   ```python
   import json
   def P(fr, label=None, en=None, icon=None):            # a phrase
       return {k: v for k, v in dict(fr=fr, label=label, en=en, icon=icon).items() if v}
   def note(tone, title, lines):                          # bullets: "- " per line
       return dict(type="note", tone=tone, title=title, text="\n".join("- " + l for l in lines))
   def I(prompt, a, hint=None, choices=None):             # an exercise item
       d = dict(prompt=prompt, answers=a if isinstance(a, list) else [a])
       if hint: d["hint"] = hint
       if choices: d["choices"] = choices
       return d
   # …table(), ph(), ex(), task(), sec() similarly; then:
   json.dump(lesson, open("content/lessons/a2-05-….json", "w"), ensure_ascii=False, indent=2)
   ```
   Use `ensure_ascii=False` (accents/« ») and `indent=2` so diffs stay reviewable.
5. `npm run validate` → fix errors → run the `choices` check (§5.2).
6. **Correction pass** (do not skip): reread every gotcha and every example sentence
   for accuracy, naturalness and gender/agreement. See §8.3 — in this project,
   first drafts reliably contained a few wrong or sloppy claims and a few examples
   too close to the book.
7. `npm test`, `npm run build`, phone-width sweep (§7), commit, push, verify deploy (§7).
8. Update `CLAUDE.md`/this file only if structure or conventions changed.

Keep going lesson by lesson; a commit per **unit** is a good granularity, and the
push after each unit means a crash loses little.

### 6.2 Add material the learner shares (notes, slides, photos, class handouts)

Same as above, with two differences: **keep the class's own examples and names**
(fix typos and agreement mistakes), and **scrub phone numbers** (digits *and* spelled
out in words) — replace with fictional ones. Put the lesson in the right level; if
it is not a textbook lesson, number it like the bonus lesson (`99`, no `unit`).

### 6.3 Revision sheets

The *Réviser* tab lets the learner copy a request listing weak sections
(`lessonId/sectionId`, optional scores). Produce
`content/revisions/<YYYY-MM-DD>-<id>.json` (schema `Revision`): `covers` = those
keys; for each topic start with a short `note` (rule + typical mistakes), then
**new** phrases and **new** exercises (never copied from the lesson). Under
20 minutes in total. Same privacy rules. The sheet shows on the home screen and under
`#/reviser/fiche/<id>`.

### 6.4 Add a new level (B1/B2)

1. Add files with the `b1-`/`b2-` prefix (ids must be unique across levels),
   `level: "B1"`, `order = 200 + number` (B2: 300), `unit = ceil(number/4)` if the
   book follows the same 3+1 pattern (check the Sommaire first!).
2. `LEVELS` and `LEVEL_INFO` already contain B1/B2 (`src/content/schema.ts`,
   `src/content/index.ts`); the home tab appears automatically when a level has lessons.
3. `UNITS` titles live in the generator script, not the app — copy them from the Sommaire.
4. **Update `tests/content.test.ts`**: it currently asserts A1/A2 structure
   (id prefix, `unit = ceil(n/4)`, per-level number uniqueness). Extend it, don't loosen it.
5. Update `CLAUDE.md` (tables) and the AI prompt in `src/ai/index.ts`
   (it names the levels), and README's first line.

### 6.5 Change the UI

- All styling is in `src/styles.css` (CSS variables for the palette, a dark-mode block).
  Match the existing tokens; do not introduce a CSS framework.
- Components are plain function components + `useSyncExternalStore` for state.
- Any new persistent state goes through `src/state/store.ts` (with defaults so older
  saved data still loads: see `merge`) and gets a test.
- Always check at **360 px wide** and in dark mode (§7).

### 6.6 Audio

- Source of truth: every `phrases[].fr` in `content/`. `build-audio.ts` renders each
  unique string once, names the file by a hash of engine+voice+text, writes
  `dist/audio/manifest.json` and the MP3s. Unchanged phrases come from the cache, so
  **editing a phrase re-synthesises only that phrase** (and orphans the old clip).
- Engine/voice: repo variables `TTS_ENGINE` (`edge` default: `fr-FR-DeniseNeural`, −5 % rate),
  `TTS_VOICE`; Google/Azure need secrets (`GOOGLE_TTS_API_KEY`, `AZURE_SPEECH_KEY`, region var).
  The Edge endpoint is unofficial and may break; the build stops early after 5 failures
  with nothing generated, and the app falls back to the device voice.
- The app prefers the neural clip and silently falls back to browser speech, so a missing
  clip is never fatal — but it is a quality regression the learner will hear.

### 6.7 Generate content with another LLM

`docs/ai.md` documents `npm run generate` with Anthropic or any OpenAI-compatible
endpoint (DeepSeek, Mistral, Gemini, OpenRouter, Ollama…). The owner wants this to
stay **provider-agnostic and optional**; do not couple the app to one vendor.

---

## 7. Verification checklist (run before every push)

1. `npm run validate` — all lessons ✓.
2. The `choices` ⊇ `answers` check (§5.2) and "no digits in `phrases[].fr`".
3. `npm test` and `npm run build` (includes `tsc`).
4. **Phone-width sweep.** The learner reads on a phone. After building, serve it and
   open every new section at 360×740, asserting
   `document.documentElement.scrollWidth <= innerWidth` and no page errors
   (Playwright with `executablePath: "/opt/pw-browsers/chromium"`; start `npm run preview`
   in the background and **kill only that process afterwards**, by PID — `pkill -f`
   patterns have killed the whole shell before). Look at one or two full-page
   screenshots by eye for cramped tables.
5. Push, then **verify the deploy**: poll
   `GET https://api.github.com/repos/N-T-SH/en-francais/actions/runs?head_sha=<sha>` until
   the *Deploy* run is `completed`, then read the `build` job log and find the line
   `Audio: N/N phrases (X new, Y failed) — edge / fr-FR-DeniseNeural`. `Y` should be 0 and
   `N/N` equal. The log is huge (it lists every file) — fetch it to a file and `grep`
   instead of printing it. If you could not read the line, say so in your report rather
   than claiming audio is complete.
6. You cannot open the live site from the sandbox; the learner reloads once or twice
   to pick up a new service-worker version.

---

## 8. Taste and preferences (read this before writing anything)

These were stated by the owner or established by repeated feedback. Treat them as
requirements, not suggestions.

### 8.1 The learner and the voice of the content

- Adult, motivated, **English-speaking**, working toward the **TEF**; wants the app to be
  a *better version of a good textbook*, not a toy.
- **French for the material; English for explanations.** Examples, vocabulary, exercises
  and task instructions are French. **Grammar rules, contrasts and gotchas are written
  in English** (explicitly requested and repeated). Keep them short, with French examples
  inside the English sentences. Use `en` for vocabulary glosses.
- Tone: clear, concrete, a little dry. No gamification language, no emojis in prose
  (emoji are only used as vocabulary icons), no exclamation-mark enthusiasm in notes.

### 8.2 Originality and copyright

- The repo is public and the books are copyrighted. **Same topic, same grammar, same
  vocabulary range — your own sentences.** Rewrite any example that reads like the book's
  document (we did this repeatedly: wedding article, back-pain poster, garden flyer,
  travel blog, restaurant review…). Never reproduce literary or press texts (e.g. the
  Carême poem or the Le Clézio extract: write an original poem/passage instead).
- Fictional people and places are fine and preferred (*Camille, Hugo, Lisbonne, Lyon…*).
- **Privacy:** classmates' and teachers' real phone numbers never enter the repo,
  not even spelled out in words. A real number was once pushed by mistake; the
  history was rewritten and a lint guard added. Don't repeat it.

### 8.3 Quality bar for explanations ("gotchas")

Every grammar or pronunciation section gets a `note` (tone `warning` for traps, `tip`/`info`
for patterns), placed **after the reference table and before the listening block**,
written as bullets. Cover, as relevant:

1. the regular rule; 2. the common **exceptions**; 3. what **English speakers get wrong**
(false friends, word order, missing articles, "have been" vs *j'ai été*…);
4. **how it sounds** (silent letters, liaison, homophones such as `-ais/-ait/-aient`);
5. a one-line contrast with the neighbouring structure (*il y a / depuis / pendant*,
*qui / que / où*, *plus-que-parfait vs passé composé*).

Hard requirements for accuracy:

- **Only state what you are sure of.** If you cannot verify a claim (a pronunciation, a
  rare exception, a register judgement), leave it out. Do not "fill" bullets.
- Don't invent mnemonics or linguistic terminology. Don't copy a class note without checking it.
- No hedging inside the note ("Actually… it depends…"); resolve it or drop it. First drafts
  of this project contained self-corrections left in the text — that is a defect.
- After writing, **re-read each bullet as a French teacher would** and fix wrong examples,
  wrong gender, unnatural phrasing, and sentences whose English gloss contradicts the French.
- Tell the learner in your report which notes you are least sure of so they can spot-check
  (phonetics and tense contrasts have been the weakest areas).

### 8.4 Exercises, phrases, tasks

- **Sections:** 2–6 per lesson, 3–12 minutes each, in the book's order. Typical order:
  table → gotchas note → phrases → exercise(s) → task.
- **Phrases** are whole, natural sentences or lexical items worth hearing; 6–14 per block.
  Short form (digits, abbreviations) in `label`, spoken form in `fr`.
- **Icons** (`phrases[].icon`): small emoji for **concrete** vocabulary only (objects,
  food, places, sports, clothes, transport, nature). None for abstract words, numbers,
  sentences or questions. **No flags** (Windows doesn't draw them), nothing newer than
  Unicode 13, never 🗼 for the Eiffel Tower (it's the Tokyo Tower). The learner can hide icons.
- **Exercises** must be unambiguous and checkable: one right answer per blank (or declare
  alternatives with `|`), the hint in `hint` or in brackets, a verb in brackets when the
  task is conjugation. Use `choices` for closed sets (articles, pronouns, qui/que/où,
  avoir/être…); put the **answer inside `choices`**. Avoid trick items. Vary: gap-fill,
  choose-the-pronoun, transform, conjugate.
- Don't put long cells into narrow table columns. At 360 px a three-column table with
  sentences in every cell gets cramped; collapse to two columns or shorten the text.
- **Tasks**: one oral or written task per lesson at most, tied to the book's *Agir*,
  with a short, natural, B-level-appropriate **model answer** the learner can listen to.
- Keep the class's/book's **structure and intent**; the learner needs to recognise the
  lesson they sat in class.

### 8.5 UI and design taste

- A calm "**cahier**" look: warm paper background, navy ink, red accent, gold for numbers,
  serif headings (Newsreader) and Public Sans for text; full **dark mode**; cards with
  soft borders. No gradients-for-the-sake-of-it, no loud colours, no animation beyond
  small transitions.
- **Phone first.** Single column, thumb-sized targets, bottom tab bar (Leçons · Réviser ·
  Réglages), no horizontal scroll ever. Desktop is a centred column, not a dashboard.
- Information hierarchy on Home: level tabs (A1 | A2) → stats → "Reprendre/Commencer" →
  units (with n/m progress) → lessons. Don't add clutter; ask before adding a new screen.
- French UI labels (*Reprendre, Point faible, Terminé, Vérifier…*). Keep microcopy short.
- It must work **offline** and degrade gracefully (no neural clip → device voice;
  storage blocked → app still renders).

### 8.6 Process and communication taste

- **Be thorough, then be honest.** When asked to "do the rest of the book", do all of it,
  unit by unit, with a correction pass and verification — and report exactly what was and
  was not verified (e.g. "I did not read the audio count line"). Never claim a deploy,
  audio count or test you didn't observe.
- Prefer **action over questions** for conventional choices (numbering, file naming,
  ids); ask only when the choice is the owner's to make (e.g. destructive operations,
  public exposure of something sensitive, changing the learning content's scope).
- The owner writes tersely and expects you to infer the obvious ("add the rest of the
  book" means every lesson, with the established conventions). Re-use the conventions
  in this repo rather than proposing new ones.
- Final reports: lead with the outcome, then a short table or list of what changed, then
  caveats and what to spot-check. No victory laps, no restating the whole conversation.
- **Don't build API-key-dependent features** for now (the owner adds material through a
  Claude session). Keep any LLM integration optional and provider-agnostic.
- Pronouns: use "they" for the owner and other people unless told otherwise.

---

## 9. Traps we already fell into (and the fix)

| Trap | What happened | Do this |
|---|---|---|
| `edge-tts` args | `--rate -5%` was parsed as an option → every clip failed | pass `--rate=-5%`, `--voice=…`, `--text=…`, `--write-media=…` |
| Stale audio manifest | new phrases played with the device voice after deploy | manifest is `NetworkFirst`; `speech.ts` refetches it once on a miss |
| Pages deploy rejected | default branch was a `claude/…` branch, environment rules blocked `main` | default branch = `main`, `github-pages` environment allows `main` |
| Wrong site opened | user-site repo `N-T-SH.github.io` had a dead custom domain, redirecting project pages | remove the custom domain there (the owner was told how; verify if the URL redirects) |
| Real phone numbers pushed | copied from class notes | scrub on ingest; lint guard rejects non-fictional ranges; check spelled-out numbers by hand |
| Push to `main` rejected | another session had pushed lessons with clashing numbers | fetch, merge, renumber, push normally |
| Table overflow at 360 px | 3-column tables with long cells; long first columns | max 2 content-heavy columns; `first-nowrap` only for short first columns |
| Blank/answer mismatch | multiple `___` with one answer | validator catches it; one answer per blank |
| `choices` without the answer | exercise impossible to solve | run the §5.2 check |
| Numbering clash | bonus lesson numbered 24 collided with book lesson 24 | bonus lessons use `99` |
| Shell killed | `pkill -f "vite preview"` matched the calling shell | stop background processes by PID |
| Giant job log | printing a CI log flooded the context | save to file, `grep -o "Audio: [^\\\\]*"` |
| Over-trust in memory | gotchas with wrong or contradictory claims in first drafts | correction pass (§8.3) |

---

## 10. Known gaps and open items (as of the last update)

- **B1/B2 (*Inspire 3/4*) are not in the library.** The structure is ready (§6.4); the
  books are not in the notes repo.
- The A2 deploy published ~1,319 audio clips; the exact `Audio: N/N … failed` line for
  the last deploy was **not** read. Re-check on the next deploy.
- `npm run validate` doesn't check `choices ⊇ answers` or digits in `phrases[].fr`. Adding
  those two lints to `lintDoc` (with tests) is a worthwhile maintenance task.
- No revision sheets exist yet (`content/revisions/` is empty); the first one will be
  the first real test of that flow.
- Gotchas and example sentences were written from model knowledge, not reviewed by a
  French teacher. Treat phonetics, tense-contrast and register notes as "reviewed once, by
  the author".
- The feature branch `claude/android-revision-app-tts-py2e28` mirrors `main`; it can be
  deleted once the owner no longer needs it.
- No end-to-end browser test suite is committed; verification is the sweep in §7.

---

## 11. Don'ts

- Don't commit the PDFs, page renders, extracted book text, scratch scripts, or `.audio-cache/`.
- Don't paste book documents or exercises into lessons; don't reproduce copyrighted texts.
- Don't rename lesson/section ids, or change `level`/`number`, without a `SECTION_MOVES`
  entry and a plan for saved progress.
- Don't add digits to spoken phrases, real phone numbers, flags, or post-Unicode-13 emoji.
- Don't add dependencies, a backend, analytics, or accounts without being asked.
- Don't weaken `tests/content.test.ts` to make a lesson pass; fix the lesson.
- Don't force-push `main`, rewrite shared history, or open PRs unprompted.
- Don't claim something is deployed, recorded or verified unless you saw it.
