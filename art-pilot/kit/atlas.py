"""Build the witness atlas: one HTML page of every place x region scene, plus its images, ready for the plans server.

    python art-pilot/kit/atlas.py <out-dir>

art-pilot/atlas.json assigns each place's three witnesses to three regions, one role per region. A city only offers
the places its region has a scene for, minus the places its country already excludes (src/lib/atlas-places.ts).
Each scene's status comes from the files in scenes/<scene>/: storyboard-<region>.png and its line art
storyboard-lines-<region>.png, painting-<region>-new.png (a candidate), painting-<region>.png (promoted).
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

HEX = '9792119c'
PAGE = f'atlas-{HEX}.html'
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parent / 'src'
e = html.escape


def slug(enum):
    return enum.lower().replace('_', '-')


def game_data():
    """The game's witnesses per place, and each city's excluded places, read from the source."""
    game = (SRC / 'lib/game.ts').read_text()
    roles = {slug(p): {w.strip().removeprefix('Witness.').replace('_', ' ').capitalize() for w in ws.split(',') if w.strip()}
             for p, ws in re.findall(r'case Place\.(\w+):\s*possibleWitnesses = \[([^\]]+)\]', game)}
    places = (SRC / 'lib/atlas-places.ts').read_text()
    block = places[places.index('EXCLUDED_PLACES_BY_ATLAS_KEY'):]
    excluded = {k: {slug(p) for p in re.findall(r'Place\.(\w+)', v)} for k, v in re.findall(r'(\w+): \[([^\]]*)\]', block)}
    city_excluded = {}
    for f in (SRC / 'i18n/en/atlases').glob('*.ts'):
        t = f.read_text(encoding='utf-8')
        key, city = re.search(r'export const (\w+)', t)[1], re.search(r"city: '([^']+)'", t)[1]
        city_excluded[city] = excluded[key]
    return roles, city_excluded


def check(atlas, themes, roles, city_excluded):
    """The assignment uses every game role once, gives each region six places, and leaves every city three to draw."""
    assert atlas['places'].keys() == roles.keys(), 'places differ from the game'
    for place, cells in atlas['places'].items():
        assert set(cells.values()) == roles[place], f'{place}: roles differ from the game'
        assert set(cells) <= set(atlas['regions']), f'{place}: unknown region'
    offered = {}
    for region in atlas['regions']:
        own = {p for p, cells in atlas['places'].items() if region in cells}
        assert len(own) == 6, f'{region} has {len(own)} places'
        for city in themes[region]:
            offered[city] = len(own - city_excluded[city])
            assert offered[city] >= 3, f'{city} offers only {offered[city]} places'
    assert offered.keys() == city_excluded.keys(), 'cities differ between themes.json and the game'
    return offered


SCREENS = {'se': 'iPhone SE', 'i18': 'iPhone 18', 'xl': 'Desktop 1080p'}
LOOK = {'camera': '<span class="badge" style="background:#1d2c3d;color:#8cc4ff">At viewer</span>',
        'aside': '<span class="badge" style="background:#2e2340;color:#c9a4ff">Away</span>',
        'down': '<span class="badge" style="background:#1d3530;color:#8ce0c9">Down</span>'}
STATUS = {'todo': ('Not started', '#262626', '#a4a4a4'), 'storyboard': ('Storyboard', '#3d321a', '#ffcf5a'),
          'candidate': ('Candidate', '#3d321a', '#ffcf5a'), 'painted': ('Painted', '#1f3d26', '#7fe08a')}


def badge(status):
    label, bg, fg = STATUS[status]
    return f'<span class="badge" style="background:{bg};color:{fg}">{label}</span>'


def main(out):
    out = Path(out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    atlas = json.loads((ROOT / 'atlas.json').read_text())
    themes = json.loads((ROOT / 'kit/themes.json').read_text())
    offered = check(atlas, themes, *game_data())
    regions = atlas['regions']

    def image(src, name, alt, href=None):
        n = f'atlas-{name}-{HEX}.webp'
        Image.open(src).convert('RGB').save(out / n, quality=85)
        # the file name never changes, so the source's mtime busts browser caches when the image does
        n += f'?v={int(Path(src).stat().st_mtime)}'
        link = f'href="{href}"' if href else f'href="{n}" target="_blank" rel="noopener noreferrer"'
        return f'<a {link}><img src="{n}" alt="{e(alt)}" loading="lazy"></a>'

    counts = dict.fromkeys(STATUS, 0)
    rows, framed, beats = [], [], []
    for place, cells in atlas['places'].items():
        scene = ROOT / 'scenes' / atlas['scenes'].get(place, place)
        tds = []
        for region in regions:
            if region not in cells:
                tds.append('<td class="empty"></td>')
                continue
            board = scene / f'storyboard-{region}.png'
            final = scene / f'painting-{region}.png'
            new = scene / f'painting-{region}-new.png'
            status = 'painted' if final.exists() else 'candidate' if new.exists() else 'storyboard' if board.exists() else 'todo'
            counts[status] += 1
            # Acting beats sit side by side so a repeated pose or gaze shows before the next storyboard
            theme = scene / f'theme-{region}.txt'
            acting = re.search(r'Acting: (.+)', theme.read_text(encoding='utf-8')) if theme.exists() else None
            if acting:
                beat = json.loads((scene / 'scene.json').read_text())['paintings'].get(region, {})
                beats.append((cells[region], regions[region], beat.get('look', '?'), beat.get('pose', '?'), beat.get('camera', '?'), acting[1]))
            lines = scene / f'storyboard-lines-{region}.png'
            shown = {'storyboard': board, 'lines': lines, 'painting': final if final.exists() else new}
            # A storyboard or painting with shots (kit/shoot.mjs) opens framed in the game's HUD at the top of the page
            fids = {}
            for k, suffix in (('storyboard', '-board'), ('painting', '')):
                shots = [scene / 'shots' / f'{region}{suffix}-{s}.png' for s in SCREENS]
                if not shown[k].exists() or not all(p.exists() for p in shots):
                    continue
                fids[k] = f'f-{place}-{region}{suffix}'
                framed.append(f'<div class="framed" id="{fids[k]}"><h3>{e(cells[region])}, {e(regions[region])}: {k}</h3><div class="screens">'
                              + ''.join(f'<figure class="{s}">{image(p, f"{place}-{region}{suffix}-{s}", label)}<figcaption>{label}</figcaption></figure>'
                                        for p, (s, label) in zip(shots, SCREENS.items()))
                              + '</div></div>')
            pics = ''.join(image(p, f'{place}-{region}-{k}', k, f'#{fids[k]}' if k in fids else None)
                           for k, p in shown.items() if p.exists())
            tds.append(f'<td><div class="role">{e(cells[region])}</div>{badge(status)}{pics}</td>')
        rows.append(f'<tr><th>{e(place.replace("-", " ").capitalize())}</th>{"".join(tds)}</tr>')

    looks = {look: sum(b[2] == look for b in beats) for look in ('camera', 'aside', 'down')}
    cameras = {c: sum(b[4] == c for b in beats) for c in ('right', 'left', 'frontal', 'corner')}
    beat_rows = ''.join(f'<tr><th>{e(role)}<small>{e(region)}</small></th><td>{LOOK.get(look, e(look))}</td><td>{e(pose)}</td>'
                        f'<td>{e(camera)}</td><td>{e(text)}</td></tr>' for role, region, look, pose, camera, text in beats)
    total = sum(counts.values())
    bar = ''.join(f'<span style="flex:{counts[s]};background:{STATUS[s][2]}"></span>' for s in ('painted', 'candidate', 'storyboard'))
    tally = ''.join(f'<li>{badge(s)} {counts[s]}</li>' for s in ('painted', 'candidate', 'storyboard', 'todo'))
    head = ''.join(f'<th>{e(name)}<small>{len(themes[r])} cities</small></th>' for r, name in regions.items())
    legend = ''.join(
        f'<tr><th>{e(name)}</th><td>{", ".join(e(c) + (f" <small>{offered[c]}</small>" if offered[c] < 6 else "") for c in themes[r])}</td></tr>'
        for r, name in regions.items())

    page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Witness atlas</title>
<style>
@font-face {{ font-family: Inter; src: url(fonts/InterVariable.woff2) format("woff2"); font-weight: 100 900; font-display: swap; }}
body {{ font-family: Inter, sans-serif; background: #000; color: #fff; margin: 0; padding: 20px 16px 48px; line-height: 1.45; }}
main {{ max-width: 1400px; margin: 0 auto; }}
h1 {{ font-size: 24px; margin: 0 0 8px; }}
h2 {{ font-size: 18px; margin: 0 0 12px; }}
section {{ border-top: 1px solid #333; padding: 24px 0; }}
p {{ color: #bbb; max-width: 70ch; margin: 0 0 14px; }}
small {{ color: #888; font-size: 12px; }}
.badge {{ display: inline-block; font-size: 11px; font-weight: 600; padding: 2px 7px; border-radius: 4px; }}
.tally {{ display: flex; flex-wrap: wrap; gap: 16px; list-style: none; padding: 0; margin: 12px 0; }}
.bar {{ display: flex; height: 10px; background: #262626; border-radius: 5px; overflow: hidden; max-width: 600px; }}
.scroll {{ overflow-x: auto; }}
table {{ border-collapse: collapse; }}
th, td {{ border: 1px solid #262626; padding: 8px; text-align: left; vertical-align: top; }}
thead th {{ background: #111; min-width: 150px; }}
thead th small {{ display: block; font-weight: 400; }}
tbody th {{ background: #111; position: sticky; left: 0; white-space: nowrap; }}
.grid td {{ width: 170px; background: #0c0c0c; }}
.grid td.empty {{ background: #000; }}
.role {{ font-weight: 600; margin-bottom: 4px; }}
.grid img {{ display: block; width: 170px; margin-top: 6px; border-radius: 3px; }}
.legend td {{ color: #ccc; }}
.beats th small {{ display: block; font-weight: 400; }}
.beats td {{ color: #ccc; font-size: 14px; }}
.framed {{ display: none; }}
.framed:target {{ display: block; }}
.framed h3 {{ font-size: 15px; margin: 0 0 10px; }}
.screens {{ display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-start; }}
.screens figure {{ margin: 0; }}
.screens img {{ display: block; border: 1px solid #333; border-radius: 6px; }}
.screens .se, .screens .i18 {{ flex: 0 1 190px; min-width: 0; }}
.screens .se img, .screens .i18 img {{ width: 100%; }}
.screens .xl img {{ width: min(640px, 100%); }}
.screens .xl {{ flex: 1 1 400px; max-width: 640px; }}
figcaption {{ color: #888; font-size: 12px; margin-top: 4px; }}
</style></head>
<body><main>
<h1>Witness atlas</h1>
<p>Every witness scene in the game: 12 places across 6 regions, one scene per witness role. Each city draws its 3 scenes from its own region's places.</p>
<div class="bar">{bar}</div>
<ul class="tally">{tally}<li><small>of {total} scenes</small></li></ul>

<section id="hud"><h2>In the HUD</h2>
<p>Tap a storyboard or painting in the grid to see it framed on each screen.</p>
{"".join(framed)}
</section>

<section><h2>Places and regions</h2>
<p>Empty cells are room for later variations.</p>
<div class="scroll"><table class="grid"><thead><tr><th></th>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>
</section>

<section><h2>Acting beats</h2>
<p>{looks['camera']} look at the viewer, {looks['aside']} look away, {looks['down']} look down. Cameras: {", ".join(f"{n} {c}" for c, n in cameras.items())}. Each new scene takes a gaze, pose and camera the others lack.</p>
<div class="scroll"><table class="beats"><thead><tr><th>Witness</th><th>Gaze</th><th>Pose</th><th>Camera</th><th>Acting</th></tr></thead><tbody>{beat_rows}</tbody></table></div>
</section>

<section><h2>Cities by region</h2>
<p>A small number after a city is how many of its region's 6 places it offers, where its country excludes some (no harbor, no riverfront, no airport).</p>
<div class="scroll"><table class="legend"><tbody>{legend}</tbody></table></div>
</section>

<section><h2>Rest of the push</h2>
<table><tbody>
<tr><th>City backdrops</th><td>30, one per city</td><td>{badge("todo")}</td></tr>
<tr><th>Menu screens</th><td>3: splash, headquarters, game over</td><td>{badge("todo")}</td></tr>
</tbody></table>
</section>
</main></body></html>
'''
    (out / PAGE).write_text(page, encoding='utf-8')
    print(out / PAGE, len(list(out.iterdir())) - 1, 'images')


if __name__ == '__main__':
    main(sys.argv[1])
