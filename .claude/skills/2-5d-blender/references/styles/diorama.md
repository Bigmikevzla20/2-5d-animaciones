# Diorama style: 3D motion-graphics explainer

Style id: `diorama`. No avatar, no 2D cartoon characters: clean stylized 3D dioramas, cutaways and infographic labels that explain one idea while the voiceover talks. Vertical 1080x1920, 30 fps.

Reference studied (structure only, never copy its scripts, frames or audio): the "El Lago de Maracaibo" explainer (65 s, @tomastrujillo56 / @eldecaracascity, Dec 2026): low-poly 3D basin and maps, water cutaway, beaker/coffee analogies, top pill captions with word highlight, cyan/yellow labels. It is a look-and-motion reference, not a content source.

## When to use

- How-it-works and science explainers, geography, environment, finance/market mechanics, data concepts, "X has two Y" facts, channel education pieces.
- 40 to 65 s typical (default 45-55 s). Word budget: about 110 to 165 words at 140 to 170 wpm, TTS or recorded; slower and clearer than the `historias` style because each visual needs time to read.
- True, checkable claims only. Fact-check names, dates and numbers before the voiceover is locked (`SOURCES.md`).

## Visual system (locked defaults unless the brief overrides)

- **Medium:** stylized low-poly / toy 3D in Blender (EEVEE). Smooth toy-like forms, subtle bevels, no photographic textures, no grit.
- **Building blocks:** a cutaway **terrain block** (top grid + solid soil skirt), **round lake/water layers**, a **floating layer disc** above its basin, **stacked glass** (beaker / coffee glass) for analogies, **toy fish/bubbles/trees**, simple pedestal plinths, flat hex labels.
- **Composition:** one hero object centered inside the middle 60% of the frame with headroom for the top caption and a clear bottom safe area for labels (keep everything important above y = 1700 of 1920). Vary camera angle between shots (isometric high angle, cross-section, low front, orbit).
- **Palette (defaults in `scripts/diorama/diorama_lib.py`):**
  - sky `SKY` (0.40, 0.68, 0.93) at strength 0.65
  - fresh/shallow water `WATER_TOP` (0.00, 0.60, 0.84) -> hex `#0099D6`
  - deep/salt water `WATER_DEEP` (0.01, 0.14, 0.42) -> hex `#03246B`
  - sand `SAND` (0.82, 0.68, 0.40), grass `GRASS` (0.15, 0.50, 0.14), rock `ROCK` (0.46, 0.42, 0.36), soil/plinth `BASE` (0.80, 0.64, 0.38)
  - UI cyan `#5CE1E6`, UI yellow `#FFC857`, UI pill background `(15, 18, 24)` at 65-78% alpha
- **Light:** one warm sun (`energy 2.4`, soft 3-5 degree angle, upper-left front) + one large cool area fill (`energy 60`) + flat sky world. Bright, clean daylight. Soft contact shadows, no grain, no heavy motion blur.
- **Lighting changes with the story** (like `historias`): day start, dusk or deeper contrast on the turn. One light direction per film unless a shot changes time of day on purpose.
- **Camera:** never static. Slow ease (set two keys and let Bezier ease), push-in, orbit, crane down to a cutaway, zoom-out reveal to a bigger map. One move per idea and it **arrives on the important word** (start 6-20 frames earlier). Vary the angle between shots. Lens 45-60 mm equivalent in this system (camera keys take Blender `lens`: 45-58 works for the starter set).
- **Analogies:** when the concept is invisible (density, layers, flow, percentages), cut on the key word to a physical object that shows it: beaker, coffee glass, stacked blocks, balance, funnel. Match the two shots' composition so the jump reads instantly.

## Typography and UI (2D overlay, `scripts/diorama/overlay.py`)

- **Narration caption (top):** one short phrase of up to 5 words / 34 characters at a time, rounded dark pill centered at ~13.5% of frame height. Words are off-white and dimmed; the word being spoken turns bright white. Built automatically from `som/tempo.json` (`palavras` + `falas`) - do not hand-time captions.
- **Labels / callouts:** dark rounded pills near the object; primary word(s) in **cyan** (`#5CE1E6`, fresh/positive/active) or **yellow** (`#FFC857`, warning/deep/secondary), optional smaller `sub` text in the same colour, optional leader line + dot (`line_to`) pointing at the layer/object. Keep label centres at y <= 1680 (above the Reels/Shorts UI) and at least 60 px from the side edges.
- **Watermark:** optional handle small at the bottom centre (`WATERMARK` in `shots.py`), low alpha.
- Never bottom captions with the `historias` outline style inside a `diorama` film, never emojis, never karaoke per-word pills, never a paragraph caption.

## Motion timing

- The locked voiceover is the timing master: `som/tempo.json` gives word start seconds per sentence. Use `wf(sentence, word, default)` and `sent_q0(i, default)` in `shots.py` for label starts and object keyframes so every move lands on its word.
- Cut shots 2 frames before the first word of the new idea. Keep something moving to the last word (bubbles, camera, water shimmer, a prop rising).
- Objects can pop in (short scale up), rise/fall, spin, or be revealed by the camera; keep one action per idea.

## Sound

- Voice forward; light music bed ducked under speech; soft SFX only on visible actions. In this style the driver mixes the voice at -14 LUFS (two-pass loudnorm) and pads it to the full film length. If the project has a `som/mix.wav` (from the engine sound stage) the driver uses it instead.
- Optional music: later versions can add a code-generated bed; until then keep voice + optional licensed track added in the edit.

## Implementation in this repo

Project files (created by `diorama.py new PROJECT`):

- `roteiro.tsv` — final script, one sentence per line, exactly as spoken.
- `plano.py` — `NQ` set automatically by `diorama.py voice`.
- `shots.py` — storyboard + sets + labels:
  - `SHOTS = {'A': dict(q=(a, b), build=fn), 'B': ...}` (global frame ranges).
  - Each `build()` runs inside Blender: call `D.daylight()`, build with `diorama_lib`, then `D.key_camera([(frame, (x,y,z), (tx,ty,tz), lens), ...])`.
  - `LABELS = [dict(text=..., sub=..., color='cyan'|'yellow', q0=..., q1=..., xy=(x,y), line_to=(x,y), size=...), ...]` in 1080x1920 design pixels.
  - `WATERMARK = "@handle"` or `""`.
  - Read word times with `wf(sentence, word, default)` / `sent_q0(sentence, default)` (they never throw before the voiceover exists).
- `som/` — `tempo.json`, `voz.wav`, `legendas.tsv` from `diorama.py voice` (which calls `short.py voice`).

Commands:

```bash
D="python3.12 .claude/skills/2-5d-blender/scripts/diorama.py"
$D new projects/my-story                   # starter project (lake + beaker demo)
$D voice projects/my-story som/vo.mp3 --lang en   # lock voiceover timing, sets NQ
$D proof projects/my-story A:20,60 B:100,170      # stills -> prova.jpg
$D draft projects/my-story                 # every 3rd frame at 50% -> PROJECT-draft.mp4
$D final projects/my-story                 # 1080x1920 -> PROJECT.mp4; --redo B
$D sheet projects/my-story --from final    # contact sheet
$D qa projects/my-story                    # size, frames, black/frozen, loudness
```

`diorama.py proof/draft/final` refuse to run until `som/tempo.json` and `som/voz.wav` exist (voiceover first).

`scripts/diorama/diorama_lib.py` (inside Blender; importable in plain Python for constants):

- `reset()`, `render_settings(res=1.0, samples=24)`
- `daylight(sky_color=SKY, sky_strength=0.65, sun_energy=2.4, sun_rot=(52, 8, -38), fill=60)`; pieces `sky()`, `sunlight()`, `area_fill()`
- `material(name, color, roughness=0.6, metallic=0.0, alpha=1.0, emission=0.0)`
- `terrain_material(name, stops, zmin, zmax)` — height-banded colour ramp: stops `[(0..1, colour), ...]`
- `terrain_block(name, w, d, res, height, z_bottom=-1.15, mat=..., base_mat=...)` — closed cutaway block with soil skirt
- `add_box(name, size, loc, mat, bevel, rot)`, `add_cyl(name, radius, depth, loc, mat, verts, bevel, rot)`, `add_sphere(...)`, `add_ico(...)`, `add_cone(...)`
- `stacked_layers(name, radius, height, layers=[(colour, frac), ...], loc)` — glass beaker/coffee analogy with rim, bottom and liquids
- `water_slab(...)`, `tree(name, loc, scale)`, `fish(name, loc, scale, color, facing)`, `empty(name, loc)`
- `key_camera([(frame, pos, target, lens), ...])`
- `animate(obj, 'location'|'scale'|..., [(frame, value), ...])`, `visible(obj, q0, q1=None)`, `pop_in(obj, q, dur=8)`

`scripts/diorama/render_blender.py` renders one shot's frames headless and skips existing files (resume); `overlay.py` composites captions, labels and watermark and builds contact sheets with Pillow (Windows-safe unicode paths).

## Proof checklist (open `prova.jpg` and answer)

1. Does each still read with the sound off at phone size: what is the object, which layer is which, what does the label point at?
2. Is the diorama inside the frame with breathing room (no clipped corners or edges)?
3. Is the top caption pill inside the safe top area, single line, legible, active word bright?
4. Are labels fully inside the safe area (centre y <= 1680, >= 60 px from sides), not covering the hero object, and not overlapping each other during fades?
5. Are hands/feet/geometry clean (no floating sheets, no stray particles above rims, no z-fighting)?
6. Is the camera angle different from the previous shot, and does the move land on the word?
7. Is the palette the style's (bright cyan fresh water, deep cobalt, green land, beige soil/plinth, clean sky) with one sun direction?

## What breaks the style

Avatars, 2D stickman characters, talking heads, cartoon eyes on buildings; static camera; constant-speed motion; cluttered dark UI; bottom white-outline captions; paragraph captions; emojis; gritty realistic textures or AI-photo backgrounds; more than one idea per shot; labels that cover the object they name.
