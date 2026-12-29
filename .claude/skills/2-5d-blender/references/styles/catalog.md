# Style catalog

Pick one style in the intake (stage 0) and write its id in `BRIEF.md` (`style:`). The voiceover timing, story work, shot plan, proof gate, draft gate, QA and delivery rules are shared; what changes is the look, the caption system, and the driver that builds the scenes.

| id | Name | Look | Best for | Driver | Status |
|---|---|---|---|---|---|
| `historias` | **Historias** | Flat 2D cartoon cast (white oval heads, plum-brown outlines) inside painted 3D sets from the engine. Camera never stops, word-timed captions at the bottom (white with black outline, 1-3 words), code music. | True, absurd stories; history, "weird but true", founder lessons told through a real story; 35-40 s. | `scripts/short.py` + engine `historias-em-codigo` | Production (default) |
| `diorama` | **Diorama** | Stylized low-poly / toy 3D dioramas and cutaways (terrain blocks, maps, floating water layers, beakers, toy fish). **No avatar, no 2D stickman characters.** Top caption in a dark pill with word highlight; infographic label pills in cyan/yellow with optional leader lines. | How-it-works and science explainers, geography, data concepts, "two waters" style facts, channel education pieces; 40-65 s. | `scripts/diorama.py` + Blender EEVEE (`scripts/diorama/`) | Experimental (new, measured on macOS) |

Quick pick:

- A **character-driven true story** with jokes -> `historias`.
- An **explainer without people**, driven by objects, maps, cutaways and infographic labels -> `diorama`.

Both styles share the same project convention (`projects/<slug>/`), the same locked voiceover timing (`som/tempo.json`, `som/voz.wav`), the same gates (intake -> computer -> project+brief -> story -> **voiceover lock** -> shot plan -> scenes/proof -> draft -> final -> QA) and the same source folders. The style only changes the scene code, the look rules and the caption/overlay layer.

## Style files

- `historias.md` — locked look in numbers for the original 2D-cast style (digest of the engine's `PADRAO.md`).
- `diorama.md` — locked look, palette, UI and scene-API rules for the 3D diorama explainer style.

## Adding a new style

1. Watch or study a reference carefully. Extract the **structure** (composition, palette, typography, motion, timing), never copy scripts, characters, frames or audio.
2. Create `references/styles/<id>.md` with: when to use, format and length, visual system, palette values, camera/motion rules, typography/UI, sound, what breaks the style, proof checklist, and how the scene code is written.
3. Add a `scripts/<id>.py` driver (copy `diorama.py` as the template for code-built styles, `short.py` for engine styles) and a starter under `templates/<id>/` (or `templates/` for the engine style).
4. Reuse the shared voice pipeline: `short.py voice PROJECT audio --lang xx` writes `som/tempo.json` (word start seconds per sentence), `som/voz.wav` and `som/legendas.tsv`. `diorama.py voice` wraps it and updates `plano.py NQ`.
5. Register the style in this catalog, add it to the intake question (`references/intake.md`), to `styles/diorama.md` if it adds a new caption system, and to the README.
6. Run a full test on a short voiced project (proof -> draft -> final -> QA) and record measured render times in the README and SKILL.md.
