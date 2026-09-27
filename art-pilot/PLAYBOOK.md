# Witness scenes

Each place (market, museum, ...) gets pixel-art paintings with a witness painted in, one per **theme**: a region of
the world whose cities share it (`kit/themes.json`). `atlas.json` says which place gets which witness in which
region: 12 places across 6 regions, each of the 36 witness roles painted once. `kit/atlas.py` builds the atlas page
from it: every scene's storyboard, painting, shots in the game's HUD, and acting beats side by side.

The painting fills the window's height at natural size, centred on the witness. `kit/frame.py` holds the size, the
safe box and the phone strips; `scenes/foreign-ministry/` is the worked example of every file a scene needs.

Winston QAs every picture. Each generation is one image, and runs only within a count he has agreed. Publish to the
atlas (html-plan skill), not to chat.

## Making a scene

1. **Storyboard.** Write `scenes/<place>/layout.py` with parts from `kit/blender_kit.py`, following the storyboard
   rules below, and record the witness's `role`, `pose`, `look` and `camera` in `scene.json`. Render with
   `python art-pilot/kit/storyboard.py <place> <theme>`: a clean shaded render and its line art. Then frame it in the
   game's HUD with `node art-pilot/kit/shoot.mjs <place> <theme> board` and open the three shots. Done when every
   storyboard rule holds in both renders and, on all three screens, the witness sits centred on the dashed line the
   jig draws, inside the clear band between the top bar and the subtitle (`kit/frame.py`).
2. **Approval.** Publish the storyboard to the atlas. Done when Winston approves it. Most misses trace back here:
   crude shapes, weak angle cues, hard objects cut by the frame edge, flat light. Fix the storyboard, not the prompt.
3. **Generate** one image. Write `prompt-generate.txt` and `theme-<theme>.txt` from the foreign ministry's, following the
   prompt rules below, then run `python art-pilot/kit/imagegen.py <place> generate <theme>` (writes
   `painting-<theme>-new.png`, snapped onto the 2 x 2 pixel grid by `kit/snap.py`). A timeout returns nothing and
   costs nothing; run it again.
4. **Check.** `python art-pilot/kit/checks.py <place> <theme>`; its sharpness mark is tuned on the busy market, so
   plain scenes (the hotel 0.277, the sport club 0.26) sit just under it. Set `seat` in `scene.json` to the
   witness's x in the painting, run `node art-pilot/kit/shoot.mjs <place> <theme>`, rebuild the atlas and publish.
5. **Promote** `painting-<theme>-new.png` to `painting-<theme>.png` once Winston accepts it. A miss is a new
   storyboard or prompt and a fresh roll: edits wash the whole picture out.

## Storyboard rules

- Camera: level, and varied across scenes. Each scene takes one of `right` (turned 35 degrees, things run
  diagonally away to the right), `left` (the mirror), `frontal` (yaw 0, walls parallel to the picture, symmetric) or
  `corner` (an inside or outside corner, two walls running away) and records it as `camera` in `scene.json`. Pick
  the one the atlas's acting-beats table shows least used. Height can vary too (a low camera looking slightly up).
- Light: the witness is a little better lit than the surroundings, never spotlit. The model lights the witness
  whatever the storyboard says, so stand them where the light really falls (a sun shaft, a lamp's pool): a witness
  left in shade paints lit anyway and the picture stops making sense. Interiors have their own small,
  well-proportioned lamps switched on; sun through a window is secondary. Every scene, inside and out, has warm
  afternoon sun from the upper left with real shadows: overcast paintings looked flat. Weather is the game's job:
  in rain or snow it dims and cools the picture and lays the weather over it.
- Framing, decided per scene with the jig: a witness at a counter, desk or table may be cut there; a standing witness
  may be seen whole or cut at the knees by the subtitle. Either way their middle sits on the jig's dashed line.
- Compose from the story, in this order: who the witness is and what they were doing when the detective walked in;
  the room laid out the way it is really used (a desk faces the door, visitor chairs face the desk); the camera as
  the visitor standing where they would stand; then the jig. Every object is there because the place would have
  it there, never to fill a gap: props dropped on the floor or set in front of the witness read as nonsense. When
  the jig fails, move the camera or the witness, not the furniture. `scenes/foreign-ministry/` is the worked
  example.
- **Scene first, witness second.** Build the place empty and render it with no witness: it must make sense to
  someone who works there (pictures on one hanging line, nothing hung over a display case, a room that is lived in
  rather than bare). Only then put the witness where they would naturally be in it, and turn the camera to centre
  them. An object placed or moved because of where the witness stands, above their head or to fill the space beside
  them, is the failure.
- A mannequin looks the same from the front and the back: when the witness faces away, give it a cue (hair on the
  back of the head) and turn the head three-quarters, never full face.
- Witness: `mannequin()` at `CAM.ahead(5.0)`, head to hands inside the safe box, hands low (around y 600) so the
  phone subtitles sit just under them. Its pose and gaze come from the theme's **acting beat** in `scene.json`
  (`pose`: lean, arms-crossed; `look`: aside, camera); `storyboard.py <place> <theme>` renders one per theme.
- The place is generic: backed by a wall, with no sky, street view or landmark in frame, present day.
- Nothing written anywhere, so a painting can later be shown mirrored.
- The subtitle band (below y 587) stays low and plain: pavement, the foot of the table. Big things close to the
  camera there tempt the model into depth-of-field blur.
- Every roof or canopy stands on all its legs, one at each corner, planted on the ground. What it shelters (a table,
  a counter) fits fully inside its footprint, so every leg stands clear of it, never in front of its middle.
  Neighbouring stalls stand side by side on their own legs. Front legs stand clear of the safe box and of every
  **phone strip** edge (`checks.py` prints the strips).
- Nothing straddles a phone strip edge: each prop is fully inside a strip or fully outside it.
- Dressing varies in size, colour and spacing, with gaps, in uneven, asymmetric clusters. A small prop the story
  needs (a card reader, a ticket) gets its own bare patch (`clear()`).
- Seed `rnd` once in `start()`. Things added later draw from their own `random.Random`, so the rest stays put.

## Prompt rules

`scenes/foreign-ministry/prompt-generate.txt` is the worked example; reuse its wording.

- References: `kit/style-reference.png` (the museum office, an original painting), then `storyboard-<theme>.png`
  and `storyboard-lines-<theme>.png`, and nothing else. Style comes from an original: a painting made from another
  painting comes out smoother each time. The storyboard is the only layout guide, so an earlier painting never goes
  in: the model copies its layout. A picture of a person copies too: a close-up of the Tokyo merchant brought his
  wall, his framing and his size into every theme, and the same man cut out on a plain card shrank every witness. The
  witness's look is set in words instead. The style image still leaks its furniture (the hotel gained its rug,
  framed paintings and banker's lamp), so name what the scene has and nothing more.
- Grit comes from texture words: weathered, faded, worn, dusty. Keep them, identical across themes; stripping them
  flattened every theme.
- Name the light as the storyboard has it (lamps on and falling on the witness; or bright overcast outdoors).
- Name the camera turn ("tables run diagonally away to the right").
- Everything equally sharp, near and far; the foreground sits back by being darker, since pixel art has no depth of field.
- The mannequin marks the witness's place, size and pose; the witness is drawn as a real person instead of it.
- The witness is a new, ordinary person from the theme's region: age, build, plain everyday clothes, plain looks.
  No smile, eyes clearly drawn. Name the region, never a city. Mix women and men across themes and places.
- Each theme file ends with the witness's acting beat, matching its pose in the storyboard, and the beats vary
  across themes and places: wary glance aside, cagey stare at the viewer, tired, irritated, nervous, distracted by
  a task. Some look at the viewer, some away. A prop gives the hands a job: a glass of tea, a phone, a cigarette.
  Before writing a beat, read the atlas's acting-beats table (`kit/atlas.py`) and pick a gaze and pose the other
  witnesses lack.
- Present day, generic within the region, no readable text.
- Dressing in uneven clusters; one of each small prop.
- Structures spelled out: how many legs, where each stands relative to the table, "no other poles". The model adds
  and misplaces supports unless the count and footing are stated.
- Each theme file pins the materials and colours (canopy colour and pattern, table covering, containers, vehicle),
  so a reroll stays the same place, and names the theme's version of any story prop (payment: a card reader, a
  phone for mobile money, a printed code stand).

## Edits

- Reference `painting-{theme}.png` alone. Open with "Keep everything else exactly as it is", then list only the changes,
  placing things relative to the witness ("one head-width left of his head").
- Geometry (a table's perspective, a wall's slope): draw the correct edges as coloured lines on a copy of the
  painting and pass it as a second image, naming each line and asking for the lines themselves to stay undrawn.
- Edits are for trying out details, never for a shipping painting: each one washes the whole picture out. `checks.py`
  fails a painting that has gone soft.
- `kit/imagegen.py` sends every request with references as an edit; all scenes so far were made that way.

Character swaps and parallax come later, on top of this.
