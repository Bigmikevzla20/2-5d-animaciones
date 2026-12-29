# Changelog

What changed in the public repo, ready to reuse in update emails.

## v1.1 — styles, voiceover-first, richer animation, Windows

**Two animation styles, one shared pipeline**
- `historias` — the original style: flat 2D cartoon cast in painted 3D sets (engine Historias em codigo by paullabs). Best for true-story shorts, 35-40 s.
- `diorama` — new style: stylized low-poly 3D dioramas, cutaways, maps and physical analogies, infographic cyan/yellow labels, top pill captions with word-by-word highlight. **No avatar or 2D characters.** Best for how-it-works and science explainers, 40-65 s.
- Style catalog with a procedure to add more styles: `.claude/skills/2-5d-blender/references/styles/catalog.md`.

**Voiceover first, with ElevenLabs option**
- Hard rule: the voiceover exists and is approved before any scene code; every camera move, label and caption is timed to its word frames. The scripts refuse to render proof, draft or final without a locked voiceover.
- Voiceover options: ready recording, record from the locked script, ElevenLabs AI voice (`scripts/elevenlabs.py`: `voices`, `say`, `models`, key from env or `~/.hermes/.env`), or local clone.
- Swap `diorama.py` / `short.py voice` lock word timings (`som/tempo.json`, `som/voz.wav`, `NQ`).

**Richer motion toolkit and a richness bar**
- New helpers in `diorama_lib.py`: `orbit_camera`, `orbit_obj`, `bob`, `pulse`, `spin`, `bubbles`, `arrow`, `river_path`, translucent liquids in `stacked_layers`, plus the earlier geometry set (`terrain_block`, `water_slab`, `stacked_layers`, `tree`, `fish`, `add_*`).
- `references/styles/diorama.md` gains a richness bar: real camera move per shot, primary action timed to the word, secondary motion (bob, bubbles, orbiting fish), layered depth, analogy cuts, no static holds over ~3 s.
- `shots.py` runs inside Blender, so any model can go beyond the helpers with `bpy` for custom geometry, materials and animation. The helpers are a floor, not a ceiling.

**Model-agnostic**
- The repo works with any model that has file/shell tools and vision: Claude (Claude Code or API), GPT, Gemini, DeepSeek, GLM, Kimi, Qwen, local models. No vendor lock-in.
- Tested: `deepseek-v4.1-flash` as director, `glm-5.3` for scene code, `claude-haiku-5-5` on a 23 s diorama explainer ("Why does ice float on water?": 694 frames, 1080x1920, 23.13 s, QA PASS, -14.3 LUFS).
- Guidance: route scene code to the strongest coding model available or run a second pass against the proof sheet; keep direction and approvals in the main session.

**Windows support**
- PowerShell quickstart and winget install ids (`Python.Python.3.12`, `BlenderFoundation.Blender`, `Gyan.FFmpeg`), `py -3.12` and venv `Scripts\python.exe` paths, OS-specific `check` hints.
- Path guards: `new` refuses project paths over ~110 characters or with non-ASCII characters on Windows (long-path and OpenCV/Blender issues).
- Unicode-safe image read/write for sheets, character PNG and QA; ASCII-copy fallback for video reading; Windows notes for `--gpu` (opt-in on Windows/Linux), `--lanes 1`, Blender auto-detection and the `.agents\skills` symlink.
- Diorama style renders with Blender EEVEE (fast); proof frame first to confirm EEVEE headless on a new machine.

**Intake, brief and gates**
- Mandatory intake now includes style and voiceover source; `BRIEF.md` validator requires 14 critical fields (`style` and `voiceover` added).
- Gates: intake summary, brief, story + facts, voiceover listen + timing lock, shot plan, proof stills, draft, final, QA.

## v1.0 — first public repo

- Agent skill `2-5d-blender` driving Historias em codigo (pinned submodule commit `684de45` + pinned download fallback).
- Mandatory intake and `BRIEF.md` (`brief.py template` / `check`).
- Driver `short.py`: check, setup, new, voice, proof, sound, draft, final, sheet, qa, character.
- English digests of the Portuguese engine docs, Mac notes and measured render times.
- Public license: free to use, change and share with credit to github.com/paullabs; not for sale as a product, course, skill, plugin or template.
