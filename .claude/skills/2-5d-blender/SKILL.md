---
name: 2-5d-blender
description: Make 2.5D vertical animated Shorts (1080x1920) with flat 2D cartoon characters in painted 3D sets, made entirely in code with Blender, Python and FFmpeg on the user's computer, no AI video generator. Drives the open-source engine "Historias em codigo" by paullabs (github.com/paullabs/historias-em-codigo), installed from this repo's pinned submodule or a pinned download. Covers the mandatory intake questionnaire, fact-checked true story, word-timed voiceover, shot plan, code-built scenes, proof stills, cheap draft, resumable final render, sound, QA and transparent character PNGs. Use whenever someone asks for an animated Short, Reel or TikTok, a cartoon history story, 2D characters in a 3D world, stickman-style explainer, a character sheet, or a "2.5D animation" / "animacion 2.5D" / "corto animado" with Blender, even if they never mention Blender.
---

# 2.5D Shorts (stage-gated, intake first)

You build the film in stages and stop at every gate, because a full render takes hours and a mistake is cheap to fix in a still and expensive to fix in a final.

The drawing engine is **Historias em codigo by paullabs** (github.com/paullabs/historias-em-codigo), pinned to a known commit and installed from this repo's submodule `upstream/historias-em-codigo` (or from a pinned download when the submodule is missing). The English workflow is adapted from **2-5d-skill by Trey (@treyscalez)**. The engine is free to use, including in monetized and client videos. It may not be sold as a product, course, skill, plugin or template, and its license and credit stay with every copy. Tell the user this once, early.

Commands (use a Python 3.10+, e.g. `python3.12`; on Windows use `py -3.12` or the venv `.engine\venv\Scripts\python.exe` after setup):

- `S` = `python "<this skill's folder>/scripts/short.py"`
- `B` = `python "<this skill's folder>/scripts/brief.py"`

Run `S` with no arguments for the command list. After `S setup --install`, use the Python it prints for every later command. In this repo, projects live in `projects/<slug>`.

## Model team (optional)

The workflow is model-agnostic. If the agent can delegate, keep intake, creative direction, approvals and delivery in the main session, and delegate the scene code (`plano.py`, `mundo.py`, `cena2d.py`, `som/cena.py`) and its debugging to the strongest coding model, handing it the brief, `references/engine.md`, the example scenes and the exact word frames. Every proof and sheet must be inspected by a vision-capable model: open the images yourself or have a vision model list defects against `references/directing.md`. Never approve stills you have not looked at.

## 0. Intake (ask first, then stop)

Read `references/intake.md`. This is not optional: the film is only as specific as the answers.

- Ask in batches of at most 5 questions, multiple choice with a recommended default first. Ask only what the user's request does not already answer.
- Written answers, voice notes and existing briefs count; do not re-ask.
- Cover the ten critical topics: deliverable and platform, length target, language, audience and goal, story mode (given or find one), tone, voice owner, machine/OS, render window, approval mode. Fill the rest from the defaults in `intake.md` and say which defaults you used.
- Close with a 6 to 10 line summary of every answer and wait for a yes. Do not write the story, the voice script or any code before that yes.

`BRIEF.md` records the answers. Once `S new` has created the project folder (stage 2), run `B brief template PROJECT`, fill every field from the intake plus the derived production spec, and run `B brief check PROJECT`. A failing brief blocks stage 3.

## 1. Computer

Run `S check`. It lists what is missing: Python 3.10+, Blender 5+, FFmpeg, the engine, Python packages. Everything is free. Name each missing thing with its size and source, and ask before installing. Then `S setup --install` copies the engine from the pinned submodule (or downloads the ~18 MB zip from GitHub when the submodule is absent) and builds its own Python environment in `.engine/` (repo-local) or `~/.2-5d-skill/` (when the skill is installed outside the repo; override with `SHORTS_HOME`).

On Windows keep the project in a short ASCII path such as `C:\shorts\name`, and clone the repo near the root (e.g. `C:\2-5d-animaciones`). Long paths or accents/emoji make files fail to save, sometimes without an error; `short.py new` refuses those paths on Windows. Install Python 3.12, Blender 5+ and FFmpeg with winget (`Python.Python.3.12`, `BlenderFoundation.Blender`, `Gyan.FFmpeg`) or the official sites, reopen the terminal after installing, and run the scripts with `py -3.12`. If Git checked `.agents\skills` out as a text file (symlinks off), use `.claude\skills\2-5d-blender` directly.

## 2. Project and brief (stop)

- `S new projects/PROJECT` starts from the short commented example (`--from emus` or `--from otis` copies a complete story to study; use those to learn a technique, then write your own scenes and jokes).
- `B brief template projects/PROJECT`, fill it in, `B brief check projects/PROJECT`.
- Show the filled brief summary (platform, length, language, voice, tone, cast, machine, render plan, risks) and wait.

## 3. Story and fact check (stop)

Read `references/story-mold.md` and `references/style-spec.md`.

- If the user has no story, offer about 10 true ones that sound made up, one line and one source each, in the language of the brief.
- Write the chosen one within the brief's word budget (default 90 words or fewer, about 35 to 40 s, fast speech 200 to 230 wpm).
- Check every name, date, number and quote against a source **before** the voiceover exists, since a wrong number afterwards means recording again. Save the sources in `SOURCES.md` (project root). Say what the script leaves out if a viewer would object to it.
- Write the script to `roteiro.tsv`, one sentence per line, exactly as spoken. Show the script with words/time estimate and wait.

Already have a voiceover? Check its facts anyway and report problems before animating.

## 4. Voice and captions (stop)

- Voice owner from the brief. If the user records: give the exact locked script and the pacing rules (fast, no long pauses). If it comes from a service, use a voice they have the commercial rights to. You never synthesize a real person's voice.
- `S voice projects/PROJECT recording.mp3 --lang en` (or `es`, etc.) cleans the audio, finds the frame where each word starts, prints them (`word@815`) and prints `NQ`, the film length in frames. Put `NQ` in `plano.py`.
- The first run downloads a speech model of about 500 MB, so ask first.
- Captions are generated by `S voice` and stay locked to the style spec: 1 to 3 words, white with black outline, centered, baseline at y = 1376, swapped on the word. Show the caption timing summary and wait if the brief asked for a voice gate.

## 5. Shot plan (stop)

Read `references/directing.md`. Make a table: scene, frames, words, picture, the joke and its exact frame. One idea per scene, 2 to 5 seconds. Every action lands on its word's frame. Show the plan and wait.

## 6. Scenes and stills (stop)

Read `references/engine.md`, then the engine's own `referencias/PADRAO.md` and `PECAS.md` (Portuguese; `S check` prints the path; English digests in `references/style-spec.md` and `references/pieces.md`). Write in this order: `plano.py` camera, `mundo.py` sets, `cena2d.py` characters, `som/cena.py` sound.

`S proof projects/PROJECT A:20,60 B:150` renders chosen frames to `prova.jpg`. **Open the image and look at it.** Pick the frame where each joke lands, not the middle of the scene. Go through the checklist in `directing.md`, fix, repeat, then show the user.

## 7. Sound and draft (stop)

`S sound projects/PROJECT`, then `S draft projects/PROJECT`. The draft renders every 3rd frame, small, with sound. Then `S sheet projects/PROJECT --from draft` and look at the scene changes and at the last second of every scene. Stills miss things that drift into view later: a prop crossing a face, a crowd leaving before the sentence ends, an overtake that lands late.

List what you found, fix it, show the user the draft (path to the `-draft.mp4` and its contact sheet), and wait for a go.

## 8. Final

Time the first few frames and give the user an honest estimate. Before starting, ask them to plug in the computer, leave the lid open and turn off sleep. `S check` reports battery state and disk.

Run `S final projects/PROJECT` in the background (`--lanes 1` on a 16 GB Apple Silicon Mac, see Mac notes). It keeps every finished frame, so running the same command again continues after a crash, a restart or sleep. After changing one scene, use `S final projects/PROJECT --redo B`.

A line saying a scene is being redone means the engine is rechecking frames with pure black patches. Often it is a broken texture; sometimes it is only a shadow, which is accepted on the second pass.

## 9. QA and delivery (stop)

`S qa projects/PROJECT` checks size, length, black or frozen frames, one-frame flashes and loudness. Then look at `S sheet projects/PROJECT` yourself. Report what you checked and what you did not: you have not watched it in motion or judged the music by ear, so ask the user to watch it once with sound.

Deliver what the brief lists: the MP4, `SOURCES.md`, `BRIEF.md`, and the character PNG when asked:

`S character projects/PROJECT NAME --face susto --turn 45 --out major.png` saves one character as a large transparent PNG. Look at it before sending, because small drawing flaws show at this size. Character names come from the cast list in `references/pieces.md`.

## Machine notes

### macOS (Apple Silicon 16 GB, measured 2026-12-25)

- Run `short.py` with Python 3.10+ (Homebrew `python3.12`; the macOS system python3 is too old). Install Blender with `brew install --cask blender` (5.3.1 tested).
- After `setup --install`, use the venv python it prints for every command (`.engine/venv/bin/python` in this repo).
- Run `S final PROJECT --lanes 1` on a 16 GB Mac. The default 2 lanes crashed both Blender processes with a Metal "Insufficient Memory" error at final quality; one lane finished a 9 s film in 11 min 40 s.
- Measured on an M4 16 GB: `proof` of 6 frames 3 min 10 s (first scene includes set build, later frames about 5 s each), `sound` 10 s, `draft` of a 9 s film 2 min 35 s. A 40 s film of similar complexity: roughly 50 to 60 min of final render; dense sets cost more. Allow about 6 to 10 GB of disk per film while rendering.

### Windows notes

- Use `py -3.12` (or `.engine\venv\Scripts\python.exe` after `setup --install`). Reopen the terminal after any winget install.
- Renders use the CPU by default. `--gpu` is experimental and tries OptiX, CUDA, HIP and OneAPI in order; test it with `short.py proof PROJECT A:20 --gpu` before using it for a draft or final, otherwise stay on CPU.
- Time the first frames before promising a delivery time; Windows render speed depends on the CPU or GPU. Use `--lanes 1` if Blender reports memory errors.
- Keep paths short and ASCII. Blender is auto-detected under `C:\Program Files\Blender Foundation`; set the `BLENDER` environment variable if installed elsewhere.

## Ground rules

- Tell only true stories as true. Fact-check before the voiceover.
- Use other channels for pacing or style ideas only. Do not copy their scripts, characters, frames or audio.
- No real person's likeness, no real brands inside the cartoon.
- Never promise views or income.
- Keep `LICENSE` files in place and credit github.com/paullabs in deliverables or descriptions.
