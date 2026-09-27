// Screenshots of a scene's painting in the game frame, on the three screens every scene is checked on.
//   node art-pilot/kit/shoot.mjs market east-asia
//   node art-pilot/kit/shoot.mjs market east-asia board   # the storyboard instead: check framing before generating
// The top bar shows the theme's first city (kit/themes.json) that has the place.
// Reads scenes/<name>/painting-<theme>[-new].png, the witness's role from atlas.json, and scene.json ({ paintings: { <theme>: { seat } } }, seat being the
// witness's x in the painting, 884 when unset), writes scenes/<name>/shots/<theme>[-board]-{se,i18,xl}.png. Phones
// are shot at their real pixel density so the pixel font renders true.
import { existsSync, readdirSync, readFileSync, mkdirSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const kit = dirname(fileURLToPath(import.meta.url));
const [name, theme, board] = process.argv.slice(2);
const scene = resolve(kit, '../scenes', name);
const { paintings } = JSON.parse(readFileSync(`${scene}/scene.json`, 'utf8'));
const { seat = 884 } = paintings[theme];
// a candidate that has not been promoted yet is shot in preference, as checks.py checks it
const file = board ? `storyboard-${theme}.png`
  : existsSync(`${scene}/painting-${theme}-new.png`) ? `painting-${theme}-new.png` : `painting-${theme}.png`;
const png = readFileSync(`${scene}/${file}`);
const iw = png.readUInt32BE(16), ih = png.readUInt32BE(20);
// the theme's first city whose country has this place: no harbor in Mexico City (src/lib/atlas-places.ts)
const src = resolve(kit, '../../src');
const atlas = JSON.parse(readFileSync(resolve(kit, '../atlas.json'), 'utf8'));
const key = Object.keys(atlas.scenes).find((p) => atlas.scenes[p] === name) ?? name;
const role = atlas.places[key]?.[theme] ?? '';
const place = key.toUpperCase().replace(/-/g, '_');
const places = readFileSync(`${src}/lib/atlas-places.ts`, 'utf8');
const excluded = Object.fromEntries([...places.slice(places.indexOf('EXCLUDED_PLACES_BY_ATLAS_KEY')).matchAll(/(\w+): \[([^\]]*)\]/g)]
  .map(([, key, list]) => [key, list]));
const barred = new Set(readdirSync(`${src}/i18n/en/atlases`).map((f) => readFileSync(`${src}/i18n/en/atlases/${f}`, 'utf8'))
  .filter((t) => excluded[t.match(/export const (\w+)/)[1]]?.includes(`Place.${place}`))
  .map((t) => t.match(/city: '([^']+)'/)[1]));
const cities = (JSON.parse(readFileSync(`${kit}/themes.json`, 'utf8'))[theme] ?? [name.split('/').pop()]).filter((c) => !barred.has(c));
// A city painting (art-pilot/cities, no witness) is shot on the arrival postcard: centred, with the longest of the
// city's descriptions, since the game picks one at random and the tallest notepad covers the most
const { city } = JSON.parse(readFileSync(`${scene}/scene.json`, 'utf8'));
const atlasTs = city && readdirSync(`${src}/i18n/en/atlases`).map((f) => readFileSync(`${src}/i18n/en/atlases/${f}`, 'utf8'))
  .find((t) => t.includes(`city: '${city}'`));
const blurb = atlasTs && [...atlasTs.slice(atlasTs.indexOf('descriptions'), atlasTs.indexOf('sights')).matchAll(/\d+: '((?:[^'\\]|\\.)*)'/g)]
  .map((m) => m[1].replace(/\\'/g, "'")).sort((a, b) => b.length - a.length)[0];
const url = city ? `file://${kit}/preview/wireframe.html?s=postcard&skin=drawn&src=../../scenes/${name}/${file}`
  + `&city=${encodeURIComponent(city)}&blurb=${encodeURIComponent(blurb ?? '')}`
  : `file://${kit}/preview/wireframe.html?s=shop&skin=drawn&src=../../scenes/${name}/${file}`
  + `&iw=${iw}&ih=${ih}&seat=${seat}&role=${encodeURIComponent(role)}&fs=20&dfs=20&rs=12`
  + `&city=${encodeURIComponent(cities[0])}`;

mkdirSync(`${scene}/shots`, { recursive: true });
// Use whichever headless shell is installed, newest first, rather than the exact build this Playwright pins
const win = process.platform === 'win32';
const cache = win ? `${process.env.LOCALAPPDATA}/ms-playwright` : `${homedir()}/Library/Caches/ms-playwright`;
const exe = win ? 'chrome-win/headless_shell.exe' : 'chrome-headless-shell-mac-arm64/chrome-headless-shell';
const shell = (existsSync(cache) ? readdirSync(cache) : []).filter((d) => d.startsWith('chromium_headless_shell-')).sort().reverse()
  .map((d) => `${cache}/${d}/${exe}`).find(existsSync);
const b = await chromium.launch({ executablePath: shell, args: ['--allow-file-access-from-files'] });
for (const [screen, [w, h, dpr]] of Object.entries({ se: [375, 667, 2], i18: [402, 874, 3], xl: [1920, 1080, 1] })) {
  const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: dpr });
  p.on('pageerror', (e) => console.log(screen, e.message));
  await p.goto(url);
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(150);
  // On a storyboard, mark the clear band the witness must be centred in: from the top bar's foot to the
  // subtitle's head, read from the live HUD, with its middle line
  if (board) {
    const band = await p.evaluate(() => {
      const top = document.querySelector('.top').getBoundingClientRect().bottom;
      const sub = (document.querySelector('.sub') ?? document.querySelector('.panel')).getBoundingClientRect().top;
      // the preview zooms the page 2x on desktop; measured rects are in screen pixels, styles in zoomed ones
      const z = parseFloat(document.documentElement.style.zoom) || 1;
      for (const [y, dash] of [[top, 'solid'], [(top + sub) / 2, 'dashed'], [sub, 'solid']]) {
        const l = document.createElement('div');
        l.style.cssText = `position:fixed;left:0;right:0;top:${y / z}px;border-top:2px ${dash} #ff2bd6;z-index:99`;
        document.body.append(l);
      }
      // The seat's column, dashed, and on desktop the edges of what an iPhone SE and a modern iPhone see round it:
      // the painting fills the window's height, so a phone's strip is the window height times the phone's aspect.
      // ponytail: assumes the painting is centred on the seat, not pinned to an edge (a seat within ~790 px of one)
      const cx = innerWidth / 2, wide = innerWidth > innerHeight;
      const cols = [[cx, 'dashed'], ...(wide ? [375 / 667, 402 / 874].flatMap((a) => [cx - innerHeight * a / 2, cx + innerHeight * a / 2]) : [])
        .map((x) => [x, 'solid'])];
      for (const [x, dash] of cols) {
        const l = document.createElement('div');
        l.style.cssText = `position:fixed;top:0;bottom:0;left:${x / z}px;border-left:2px ${dash} #ff2bd6;z-index:99`;
        document.body.append(l);
      }
      return [top, sub].map((v) => Math.round(v * 890 / innerHeight));
    });
    console.log(screen, 'clear band in painting px:', band.join('-'), 'middle', Math.round((band[0] + band[1]) / 2));
  }
  await p.screenshot({ path: `${scene}/shots/${theme}${board ? '-board' : ''}-${screen}.png` });
  await p.close();
}
await b.close();
console.log(`${scene}/shots`);
