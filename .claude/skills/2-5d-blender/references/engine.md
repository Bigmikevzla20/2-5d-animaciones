# Engine cheat sheet

Code and docs inside the engine are in Portuguese. This covers what you touch in a story. For everything else read `referencias/PECAS.md` in the engine folder and the finished stories in `modelos/`.

Where the engine lives:

- Repo mode (skill inside this repo): `.engine/engine/` at the repo root, installed from the pinned submodule `upstream/historias-em-codigo` or from a pinned download. `.engine/venv/` holds the Python packages.
- Installed elsewhere: `~/.2-5d-skill/engine/` (override with `SHORTS_HOME`).
- `S check` prints the exact engine path.

Units: meters. x = right, y = away from the camera, z = up. 30 frames per second.

## `plano.py`: camera

- `NQ`: film length in frames (printed by `S voice`).
- `E(frame, (camera x,y,z), (look-at x,y,z), lens)`: a camera key.
- `CLIPES = dict(A=dict(q=(first, last), fo=[(frame, focus distance)], cam=[E(...), ...], treme=[(frame, strength, frames)]))`. `treme` is camera shake.
- Scenes overlap by about 16 frames. `EMENDAS = [('A','B', frame, (1,0), 'tronco')]` hides the change behind an object passing the lens.
  Objects: tronco, tronco2 (trees), trigo (wheat), caixotes (crates), sacos (sacks), barris (barrels), coluna, cortina (curtain), trelica, poste, viga, tijolo.
- `SOL` is the light direction and `TONS` the color grade. Either can be overridden per scene.

## `cena2d.py`: characters

One function per scene with the scene's name: `def A(Q, q): ...`. Build actors once in a function marked `@uma`, then draw with `pinta(Q, q, [actors])`.

`Ator(name, [(frame,(x,y))], {frame: dict(...)}, [(frame,'face')], first, last, U=.60, olhar=[(frame,(x,y,z))])`

Pose keys: `E`, `D` = left and right hand (x, y from the neck, y down; arms at rest are (-.47,.98) and (.47,.98)). `r` = turn in degrees (0 front, 90 side, 180 back). `fr` lean forward, `inc` lean sideways, `cab` tilt head, `ag` crouch, `pula` jump.

Faces: neutro, calmo, feliz (happy), sorri (smile), orgulho (proud), esperto (smug), bravo (cross), furia (furious), grita (shout), susto (shock), medo (scared), triste (sad), cansado (tired), duvida (doubt), foco (focused), uau (wow), confuso, fala (talking), ordem (giving orders).

Cast includes: major, sold, sold2 (soldiers), fazend (farmer), guarda, juiz (judge), mec (mechanic). Make a variation with `EL['new'] = D(EL['major'], chapeu='quepe')`.

Helpers: `letra` lettering, `exclama` exclamation mark, `poeira` dust, `confete`, `relogio` clock, `moeda` coin, `parede` to draw flat on a wall or sign, `Emu` for the bird.

## Outputs

`som/legendas.tsv` captions (first frame, end frame, text), `som/tempo.json` word times, `som/mix.wav` final sound.

## Errors

| You see | Usually |
|---|---|
| Outlines vanish or `S` is not callable | a scene function overwrote a drawing helper; rename the scene |
| A frame number is a tuple or string TypeError in sound | note helpers want a number, not a note name |
| A huge blurred figure | someone is standing in the camera's path |
| Files missing with no error on Windows | path too long or non-ASCII (accents/emoji can break OpenCV and Blender); use `C:\shorts\name` |
| `Blender not found` on Windows | installed outside `C:\Program Files\Blender Foundation`; set the `BLENDER` environment variable to `blender.exe` |
