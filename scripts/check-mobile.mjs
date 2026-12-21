// Phone-width check: opens every section of every lesson at 360x740 and fails if
// the page scrolls horizontally or throws. Run `npm run build` first.
//
//   npm run check:mobile                 # all lessons
//   npm run check:mobile -- a2-          # only lesson ids starting with "a2-" (A1 ids have no prefix)
//   npm run check:mobile -- --shots out  # also save full-page screenshots to ./out
import { spawn } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, readdirSync } from "node:fs";
import { chromium } from "@playwright/test";

const args = process.argv.slice(2);
const shotsAt = args.includes("--shots") ? args[args.indexOf("--shots") + 1] : null;
const filter = args.find((a, i) => !a.startsWith("--") && args[i - 1] !== "--shots") ?? "";
const PORT = 4173;
const base = `http://localhost:${PORT}/`;

if (!existsSync("dist/index.html")) {
  console.error("dist/ not found: run `npm run build` first.");
  process.exit(2);
}
if (shotsAt) mkdirSync(shotsAt, { recursive: true });

// Run vite directly (not via npx) so that killing this child really stops the server.
const server = spawn(process.execPath, ["node_modules/vite/bin/vite.js", "preview", "--port", String(PORT), "--strictPort"], { stdio: "ignore" });
const stop = () => server.kill();
process.on("exit", stop);

for (let i = 0; ; i++) {
  try {
    if ((await fetch(base)).ok) break;
  } catch {
    /* server not up yet */
  }
  if (i > 60) {
    console.error("vite preview did not start");
    stop();
    process.exit(2);
  }
  await new Promise((r) => setTimeout(r, 250));
}

const exe = process.env.CHROMIUM_PATH || (existsSync("/opt/pw-browsers/chromium") ? "/opt/pw-browsers/chromium" : undefined);
const browser = await chromium.launch(exe ? { executablePath: exe } : {});
const page = await browser.newPage({ viewport: { width: 360, height: 740 } });
const errors = [];
page.on("pageerror", (e) => errors.push(String(e)));

let sections = 0;
const wide = [];
for (const f of readdirSync("content/lessons").filter((f) => f.endsWith(".json")).sort()) {
  const lesson = JSON.parse(readFileSync(`content/lessons/${f}`, "utf8"));
  if (!lesson.id.startsWith(filter)) continue;
  for (const s of lesson.sections) {
    await page.goto(`${base}#/lecon/${lesson.id}/${s.id}`);
    await page.waitForSelector(".section");
    const [scroll, inner] = await page.evaluate(() => [document.documentElement.scrollWidth, innerWidth]);
    sections++;
    if (scroll > inner) wide.push(`${lesson.id}/${s.id} (${scroll}px)`);
    if (shotsAt) await page.screenshot({ path: `${shotsAt}/${lesson.id}-${s.id}.png`, fullPage: true });
  }
}
await browser.close();
stop();

console.log(`sections checked: ${sections}, horizontal overflow: ${wide.length}, page errors: ${errors.length}`);
for (const w of wide) console.log("  overflow:", w);
for (const e of errors.slice(0, 5)) console.log("  error:", e);
process.exit(wide.length || errors.length || !sections ? 1 : 0);
