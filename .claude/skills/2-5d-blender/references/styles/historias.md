# Historias style: locked look in numbers

Style id: `historias` (the original engine style: 2D cartoon cast in painted 3D sets). See `catalog.md` for the other styles and how to add one.

English digest of the engine's `referencias/PADRAO.md`. When in doubt, the engine file is the source of truth. The style is locked and measured: your work is the story, the places, the gestures and the camera. Do not change the engine, the outline, the captions or the light unless the user explicitly asks.

Vertical video, 1080 x 1920, 30 frames per second. Measures in "heads" use `U`, the head size in meters (about 0.62).

## Character

| Item | Standard |
|---|---|
| Head | white oval, wider than tall (about 1.27 : 1), 16 to 18 % of screen height in a medium shot |
| Skin | white, but picks up the scene's light color. Cool shadow only on the edge |
| Outline | plum-brown, never pure black. Thick on the shadow side, thin on the light side (2 to 7 % of head width) |
| Face | eye, eyebrow and mouth are separate pieces. Dry swap with a short bounce |
| Body | capsule in a vivid color with a soft gradient. One identifying piece: hat, sash, belt |
| Arm and leg | thin stroke, with real elbows and knees. Glove hand, small foot |
| Shadow | soft contact blotch at the feet, plus the shadow cast by the sun. Without it, the character floats |

**Protagonist color:** every story gives its hero a color that does not exist in the background (Otis: red. Emu War major: blue).

## World

- Three layers in every shot: a detailed object near the lens, the action in the middle, landscape far away.
- Something alive in every scene: plant in the wind, windmill, dust, flag, people moving.
- Worn materials: scratched wood, cracked earth, stone with relief. The engine applies this already.
- Distance whitens (`ar` in `plano.py`). The background never fights the character.
- The light comes from one side and tells the hour: day at the start, sunset on the defeat.

## Camera

- It moves the whole time, never at constant speed: slow out, fast middle, long brake.
- One move per idea, and it **arrives on the important word**. Start 6 to 20 frames before it.
- Vary the angle: high, low, from behind, around. Two front-on scenes in a row look flat.
- Lens between 1000 (open) and 1500 (tight). Near the character: 1.5 to 3 m. Wide shot: 6 to 12 m.
- `fo` is focus distance. The best effect is focus leaving the foreground object and finding the character.
- `treme` is shake/impact: use on falls, shots, doors. Strength 0.01 to 0.07.
- Scene change with an object crossing the lens, in the direction the camera was already moving.

## Expression and gesture

- One expression change every 1 or 2 s, on the word that changes the meaning.
- The gesture winds up first (pulls back about 6 frames), happens fast, settles.
- Listeners react too. A frozen crowd kills the scene.
- Automatic blink. Eyes move 4 to 6 frames before the head.

## Caption

- One to three words at a time, white, black outline, center of screen, baseline at y = 1376 (above the Shorts and Reels buttons).
- Swap on the start of the word. Articles and prepositions stick to the next word. The `voice` command does this already.

## Sound

- Voice in front: the `sound` command mixes the film at -14 LUFS and ducks music under speech.
- Effect lands on the frame of the visible action. No visible action, no effect.
- Music changes with the story: light for mockery, tense at the turn, full at the proof. One second of silence before the biggest moment is worth more than an effect.

## What breaks the style

Static camera. Constant-speed motion. Black outline of equal weight all around. 3D character. Empty background. Scene with nothing near the lens. Colored caption or caption at the bottom. Explaining before showing.
