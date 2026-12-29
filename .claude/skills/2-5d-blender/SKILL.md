---
name: 2-5d-blender
description: Make vertical 2.5D animated Shorts (1080x1920) in code with Blender, Python and FFmpeg on the user's computer, no AI video generator. Two styles: "historias" (flat 2D cartoon cast in painted 3D sets, driven by the open-source Historias em codigo engine by paullabs) and "diorama" (stylized low-poly 3D diorama explainers with cutaways, maps and infographic labels, no avatar). Mandatory intake questionnaire, voiceover-first workflow (ready recording, ElevenLabs TTS or local clone), true-story fact check, shot plan, proof stills, draft, resumable final render, QA and delivery. Use whenever someone asks for an animated Short, Reel or TikTok, a cartoon history story, 2D characters in a 3D world, a stickman-style explainer, a 3D diorama/explainer without characters, a character sheet, or a "2.5D animation" / "animacion 2.5D" / "corto animado" with Blender, even if they never mention Blender.
---

# 2.5D Shorts (stage-gated, intake first, voiceover first)

You build the film in stages and stop at every gate, because a full render takes hours and a mistake is cheap to fix in a still and expensive to fix in a final.

There are two animation styles (see `references/styles/catalog.md`); the intake picks one, and everything after the voice lock follows that style's spec:

- **`historias`** — flat 2D cartoon cast in painted 3D sets. The drawing engine is **Historias em codigo by paullabs** (github.com/paullabs/historias-em-codigo), pinned to a known commit and installed from this repo's submodule `upstream/historias-em-codigo` (or a pinned download). English workflow adapted from **2-5d-skill by Trey (@treyscalez)**.
- **`diorama`** — stylized low-poly 3D dioramas, cutaways and infographic labels, **no avatar and no 2D characters**. Built in code with Blender EEVEE through `scripts/diorama.py` and `scripts/diorama/` (see `references/styles/diorama.md`).

The engine is free to use, including in monetized and client videos. It may not be sold as a product, course, skill, plugin or template, and its license and credit stay with every copy. Tell the user this once, early.

Commands (use a Python 3.10+, e.g. `python3.12`; on Windows use `py -3.12` or the venv `.engine\venv\Scripts\python.exe` after setup):

- `S` = `python "<this skill's folder>/scripts/short.py"` (historias driver + check/setup + voice)
- `B` = `python "<this skill's folder>/scripts/brief.py"` (BRIEF.md template and check)
- `D` = `python "<this skill's folder>/scripts/diorama.py"` (diorama style driver)
- `E` = `python "<this skill's folder>/scripts/elevenlabs.py"` (optional ElevenLabs voiceover)

Run `S` or `D` with no arguments for the command list. After `S setup --install`, use the Python it prints for every later command. In this repo, projects live in `projects/<slug>`.

## Model team (optional)

The workflow is model-agnostic: any model with file/shell tools and vision can run it; the repo does not depend on one vendor or API. If the agent can delegate, keep intake, creative direction, approvals and delivery in the main session, and delegate the scene code (`plano.py`, `mundo.py`, `cena2d.py`, `som/cena.py` for historias; `shots.py` for diorama) and its debugging to the strongest coding model available, handing it the brief, the style reference, `references/engine.md` for historias, `references/styles/diorama.md` and the starter `shots.py` for diorama, and the exact word frames. Richer shots are only more Python and Blender code, so a stronger coding model or a second iteration round buys more motion and cleaner geometry; never blame the pipeline for a simple film, read the richness bar in `diorama.md` and push for more. Every proof and sheet must be inspected by a vision-capable model: open the images yourself or have a vision model list defects against `references/directing.md` (historias) or the proof checklist in `references/styles/diorama.md`. Never approve stills you have not looked at.

## 0. Intake (ask first, then stop)

Read `references/intake.md`. This is not optional: the film is only as specific as the answers.

- Ask in batches of at most 5 questions, multiple choice with a recommended default first. Ask only what the user's request does not already answer.
- Written answers, voice notes, reference videos and existing briefs count; do not re-ask.
- Cover the critical topics: **style** (`historias` or `diorama`), deliverable and platform, length target, language, audience and goal, story mode (given or find one), tone, **voiceover source** (ready file / record / ElevenLabs / local clone), machine/OS, render window, approval mode. Fill the rest from the defaults in `intake.md` and say which defaults you used.
- Close with a 6 to 10 line summary of every answer and wait for a yes. Do not write the story, the voice script or any code before that yes.

`BRIEF.md` records the answers. Once the project folder exists (stage 2), run `B brief template PROJECT`, fill every field from the intake plus the derived production spec, and run `B brief check PROJECT`. A failing brief blocks stage 3.

## 1. Computer

Run `S check`. It lists what is missing: Python 3.10+, Blender 5+, FFmpeg, the engine, Python packages. Everything is free. Name each missing thing with its size and source, and ask before installing. Then `S setup --install` copies the engine from the pinned submodule (or downloads the ~18 MB zip from GitHub when the submodule is absent) and builds its own Python environment in `.engine/` (repo-local) or `~/.2-5d-skill/` (when the skill is installed outside the repo; override with `SHORTS_HOME`). Both styles use this same environment and Blender.

Optional: ElevenLabs needs an API key in `ELEVENLABS_API_KEY` (or `~/.hermes/.env`). Check with `E status` / `E models` only when the brief says ElevenLabs; never paste the key into files or chat.

On Windows keep the project in a short ASCII path such as `C:\shorts\name`, and clone the repo near the root (e.g. `C:\2-5d-animaciones`). Long paths or accents/emoji make files fail to save, sometimes without an error; `S new` and `D new` refuse those paths on Windows. Install Python 3.12, Blender 5+ and FFmpeg with winget (`Python.Python.3.12`, `BlenderFoundation.Blender`, `Gyan.FFmpeg`) or the official sites, reopen the terminal after installing, and run the scripts with `py -3.12`. If Git checked `.agents\skills` out as a text file (symlinks off), use `.claude\skills\2-5d-blender` directly.

## 2. Project and brief (stop)

- `historias`: `S new projects/PROJECT` starts from the short commented example (`--from emus` or `--from otis` copies a complete story to study; use those to learn a technique, then write your own scenes and jokes).
- `diorama`: `D new projects/PROJECT` starts from the worked starter (`roteiro.tsv`, `plano.py`, `shots.py`: lake cutaway + beaker analogy).
- `B brief template projects/PROJECT`, fill it in, `B brief check projects/PROJECT`.
- Show the filled brief summary (style, platform, length, language, voiceover source, tone, look, machine, render plan, risks) and wait.

## 3. Story and fact check (stop)

Read `references/story-mold.md` and the chosen style's reference: `references/styles/historias.md` or `references/styles/diorama.md`.

- If the user has no story or topic, offer about 10 true ones that sound made up (historias) or 3 topic angles for the explainer (diorama), one line and one source each, in the language of the brief.
- Write the chosen one within the brief's word budget: `historias` 90 words or fewer, about 35 to 40 s, fast speech 200 to 230 wpm; `diorama` about 110 to 165 words, 40 to 65 s, clear 140 to 170 wpm.
- Check every name, date, number and quote against a source **before** the voiceover exists, since a wrong number afterwards means recording again. Save the sources in `SOURCES.md` (project root). Say what the script leaves out if a viewer would object to it.
- Write the script to `roteiro.tsv`, one sentence per line, exactly as spoken. Show the script with words/time estimate and wait.

Already have a voiceover? Check its facts anyway and report problems before animating.

## 4. Voiceover lock (stop) — voiceover first

**Hard rule: the voiceover must exist, be listened to and be approved before the shot plan or any scene code is written.** Everything downstream is timed to its word frames; never animate to guessed timings or placeholder audio. If the user records their own voice, stop after the script is locked and wait for the file.

1. **Get the audio file** by the method in the brief:
   - **Ready recording**: confirm the spoken words match `roteiro.tsv`; if they differ, update `roteiro.tsv` to what is actually said.
   - **User records**: give the exact locked script and pacing (one sentence per line, no long pauses); wait for the file.
   - **ElevenLabs** (professional AI voice): `E voices` to pick an id or name; `E say projects/PROJECT --voice "<id or name>" --model eleven_multilingual_v2 --lang en --speed 1.0` (speed 1.05-1.15 for a fast pace; `eleven_v3`/`eleven_v4` for more expression). It reads `roteiro.tsv` and saves `som/vo.mp3`. The voice must be one the user owns or has commercial rights to; never clone a real person without permission. Have the user listen and approve before continuing.
   - **Local clone**: use the separate `local-voiceover` skill; same rule, file first.
2. **Lock the timing** (first run downloads a ~500 MB speech model, so ask first):
   - `historias`: `S voice projects/PROJECT recording.mp3 --lang en` (or `D voice` also works; it wraps `S voice` and sets `NQ`).
   - `diorama`: `D voice projects/PROJECT som/vo.mp3 --lang en`; it sets `NQ` in `plano.py` and builds `som/tempo.json`.
   The command cleans the audio, finds the frame where each word starts (`word@815`), prints `NQ` (film length in frames) and regenerates captions/timings. `S voice` puts `NQ` in `plano.py` for historias; `D voice` writes it automatically.
3. **Captions** are style-locked and generated from the timing, not hand-made:
   - `historias`: 1 to 3 words, white with black outline, centered, baseline y = 1376, swapped on the word (`som/legendas.tsv`).
   - `diorama`: top dark pill (~13.5% height, up to 5 words / 34 chars, active word bright) built by `overlay.py` from `som/tempo.json`; cyan/yellow labels come from `LABELS` in `shots.py`.
4. Show the word-timing table and the audio summary; wait for the user's listen/approval gate. Do not write `plano.py` camera keys, `mundo.py`, `cena2d.py`, `som/cena.py` or `shots.py` sets before this yes.

## 5. Shot plan (stop)

Read `references/directing.md` (and the diorama checklist in `references/styles/diorama.md`). Make a table: scene/shot, frames, words, picture, the idea/joke and the exact frame it lands on. One idea per scene, 2 to 5 seconds. Every action lands on its word's frame from the locked voiceover. Show the plan and wait.

## 6. Scenes and stills (stop)

Pick the branch for the brief's style:

### historias

Read `references/engine.md`, then the engine's own `referencias/PADRAO.md` and `PECAS.md` (Portuguese; `S check` prints the path; English digests in `references/styles/historias.md` and `references/pieces.md`). Write in this order: `plano.py` camera, `mundo.py` sets, `cena2d.py` characters, `som/cena.py` sound.

`S proof projects/PROJECT A:20,60 B:150` renders chosen frames to `prova.jpg`. **Open the image and look at it.** Pick the frame where each joke lands, not the middle of the scene. Go through the checklist in `directing.md`, fix, repeat, then show the user.

### diorama

Read `references/styles/diorama.md` (including its richness bar) and the starter `templates/diorama/shots.py`. Edit `projects/PROJECT/shots.py`: build each shot's 3D diorama with `diorama_lib` (`terrain_block`, `stacked_layers` with optional translucent liquids, `water_slab`, `tree`, `fish`, `bubbles`, `arrow`, `add_*`, `orbit_camera`, `key_camera`, `bob`, `pulse`, `spin`, `orbit_obj`, `animate`, `visible`, `pop_in`) and set `LABELS` / `WATERMARK` with `wf()` / `sent_q0()` frames from the locked voiceover. Every shot gets a real camera move (push, pull-back, crane or orbit), one primary action on the key words, at least one ambient mover (bob, bubbles, orbiting fish, spin), analogy cuts where the concept is invisible, and no static hold longer than about 3 seconds. `shots.py` runs inside Blender, so custom geometry or animation with `bpy` is allowed when the helpers are not enough; add to `diorama_lib.py` only if the helper is reusable. No avatars, no 2D characters, no static camera.

`D proof projects/PROJECT A:20,60 B:100,170` renders chosen frames with overlay to `prova.jpg`. **Open the image and look at it.** Go through the proof checklist in `references/styles/diorama.md` (readable without sound, full diorama in frame, pill caption legible, labels safe and not covering the object, clean geometry, angle changed, camera lands on the word), fix, repeat, then show the user.

## 7. Sound and draft (stop)

- `historias`: `S sound projects/PROJECT`, then `S draft projects/PROJECT` (every 3rd frame, small, with sound). Then `S sheet projects/PROJECT --from draft`.
- `diorama`: `D draft projects/PROJECT` (every 3rd frame at 50%, overlay, voice at -14 LUFS -> `PROJECT-draft.mp4`). Then `D sheet projects/PROJECT --from draft`.

Look at the scene changes and at the last second of every scene. Stills miss things that drift into view later: a prop crossing a face, a crowd leaving before the sentence ends, an overtake that lands late, a label fading over another. List what you found, fix it, show the user the draft (path to the `-draft.mp4` and its contact sheet), and wait for a go.

## 8. Final

Time the first few frames and give the user an honest estimate. Before starting, ask them to plug in the computer, leave the lid open and turn off sleep. `S check` reports battery state and disk.

- `historias`: run `S final projects/PROJECT` in the background (`--lanes 1` on a 16 GB Apple Silicon Mac, see Machine notes). It keeps every finished frame, so running the same command again continues after a crash, a restart or sleep. After changing one scene, use `S final projects/PROJECT --redo B`. A line saying a scene is being redone means the engine is rechecking frames with pure black patches; often it is a broken texture, sometimes only a shadow accepted on the second pass.
- `diorama`: run `D final projects/PROJECT` (Blender EEVEE, 1080x1920, 32 samples; keeps finished PNG/JPG frames so it resumes; `--redo B` redoes one shot's frames and overlay). Use `--lanes` only on `S`; diorama renders one shot at a time in a single Blender process.

## 9. QA and delivery (stop)

- `historias`: `S qa projects/PROJECT`.
- `diorama`: `D qa projects/PROJECT`.

Both check size, length, black or frozen frames, one-frame flashes and loudness. Then look at the final sheet yourself (`S sheet projects/PROJECT` or `D sheet projects/PROJECT --from final`). Report what you checked and what you did not: you have not watched it in motion or judged the music by ear, so ask the user to watch it once with sound.

Deliver what the brief lists: the MP4, `SOURCES.md`, `BRIEF.md`, and the character PNG when asked (historias only):

`S character projects/PROJECT NAME --face susto --turn 45 --out major.png` saves one character as a large transparent PNG. Look at it before sending, because small drawing flaws show at this size. Character names come from the cast list in `references/pieces.md`.

## Machine notes

### macOS (Apple Silicon 16 GB, measured 2026-12-25 / 2026-12-29)

- Run the scripts with Python 3.10+ (Homebrew `python3.12`; the macOS system python3 is too old). Install Blender with `brew install --cask blender` (5.3.1 tested).
- After `setup --install`, use the venv python it prints for every command (`.engine/venv/bin/python` in this repo).
- `historias`: on a 16 GB Mac run `S final PROJECT --lanes 1`. The default 2 lanes crashed both Blender processes with a Metal "Insufficient Memory" error at final quality; one lane finished a 9 s film in 11 min 40 s. Measured: `proof` of 6 frames 3 min 10 s, `sound` 10 s, `draft` of a 9 s film 2 min 35 s. A 40 s film of similar complexity: roughly 50 to 60 min of final render; allow 6 to 10 GB of disk per film while rendering.
- `diorama` (EEVEE, much faster): on an M4 16 GB, proof frames ~0.4-0.6 s each after a ~1 s Blender start; `draft` of a 6.4 s two-shot demo in ~20 s; `final` 193 frames at 1080x1920, 32 samples in about 2 min 20 s of render plus overlay/encode (3 min wall); QA PASS at -14 LUFS. Disk for the demo: under 200 MB; budget about 2-4 GB for a 60 s film.

### Windows notes

- Use `py -3.12` (or `.engine\venv\Scripts\python.exe` after `setup --install`). Reopen the terminal after any winget install.
- `historias`: renders use the CPU by default; `--gpu` is experimental and tries OptiX, CUDA, HIP and OneAPI in order. Test with `short.py proof PROJECT A:20 --gpu` first, otherwise stay on CPU; use `--lanes 1` if Blender runs out of memory.
- `diorama`: renders with Blender EEVEE. If the windowless render fails on a headless machine with no GPU driver, update the graphics driver or set `BLENDER` to a Blender install that opens EEVEE; run one `D proof` frame first to confirm EEVEE works before a draft.
- Time the first frames before promising a delivery time; Windows render speed depends on the CPU or GPU.
- Keep paths short and ASCII. Blender is auto-detected under `C:\Program Files\Blender Foundation`; set the `BLENDER` environment variable if installed elsewhere.

## Ground rules

- Tell only true stories as true. Fact-check before the voiceover.
- Voiceover first: never build scenes to placeholder audio or guessed timings.
- ElevenLabs or any TTS/clone: only voices the user owns or has commercial rights to; never clone a real person without permission; keep the API key out of the repo.
- Use other channels and reference clips for pacing or style ideas only. Do not copy their scripts, characters, frames or audio.
- No real person's likeness, no real brands inside the cartoon or diorama.
- Never promise views or income.
- Keep `LICENSE` files in place and credit github.com/paullabs in deliverables or descriptions.
