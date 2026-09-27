"""Render a scene's storyboard for a theme: Blender builds scenes/<name>/layout.py and renders it.

    python3 art-pilot/kit/storyboard.py market africa

The layout reads the theme (THEME in its environment) to pose the witness. Writes scenes/<name>/storyboard-<theme>.png
(the shaded render) and scenes/<name>/storyboard-lines-<theme>.png (the same view as line art): what the image model
sees, so nothing is drawn over them. Check the safe box, phone strips and subtitle band against frame.py yourself.
Runs Blender in the background with factory settings, so an open Blender window is never touched.
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main(name, theme):
    scene = ROOT / 'scenes' / name
    run = subprocess.run(['blender', '--background', '--factory-startup', '--python', str(scene / 'layout.py')],
                         capture_output=True, text=True, env={**os.environ, 'THEME': theme})
    if run.returncode or 'Traceback' in run.stdout + run.stderr:
        sys.exit(run.stdout[-2000:] + run.stderr[-2000:])
    os.replace(scene / f'render-{theme}.png', scene / f'storyboard-{theme}.png')
    os.replace(scene / f'render-{theme}-lines.png', scene / f'storyboard-lines-{theme}.png')
    print(scene / f'storyboard-{theme}.png')
    print(scene / f'storyboard-lines-{theme}.png')


if __name__ == '__main__':
    main(*sys.argv[1:3])
