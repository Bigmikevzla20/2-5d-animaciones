# 2.5D Animaciones

Make vertical 2.5D animated Shorts (1080 x 1920, 30 fps) entirely in code with Blender, Python and FFmpeg. Two styles, both timed word by word to a locked voiceover:

- **Historias** (`historias`): flat 2D cartoon characters inside painted 3D sets, camera moves, expressions and jokes timed to the voiceover, bottom captions, code-generated music and sound effects, transparent character PNG. No AI video generator, no credits per video.
- **Diorama** (`diorama`): stylized low-poly 3D dioramas, cutaways, maps and physical analogies with infographic labels; **no avatar and no 2D characters**; top caption pill with word highlight. Built directly in Blender (EEVEE) from code.

This repo packages the full workflow as one agent skill, plus the scripts and docs needed to go from an idea to a finished MP4. The `historias` style runs on the open-source engine **Historias em código** by [LABS / paullabs](https://github.com/paullabs/historias-em-codigo), with the workflow adapted from **2-5d-skill** by [@treyscalez](https://x.com/treyscalez); the engine is not re-licensed here. See [License and credits](#license-and-credits). Latest changes (styles, voiceover-first + ElevenLabs, richer animation toolkit, Windows support, model-agnostic): [CHANGELOG.md](CHANGELOG.md).

## Styles

| id | Name | Look | Best for | Driver |
|---|---|---|---|---|
| `historias` | **Historias** | 2D cartoon cast in painted 3D sets, word-timed bottom captions, code music | True, absurd stories; history and "weird but true" shorts; 35-40 s | `scripts/short.py` (engine) |
| `diorama` | **Diorama** | Stylized low-poly 3D dioramas, cutaways, maps, infographic labels, top pill captions; no characters | How-it-works, science, geography, data explainers; 40-65 s | `scripts/diorama.py` (Blender EEVEE) |

The catalog is in `.claude/skills/2-5d-blender/references/styles/catalog.md`, with the locked look for each style next to it (`historias.md`, `diorama.md`). New styles can be added following the catalog procedure.

## What a voiced film looks like

A script you can draw, locked to a voiceover: one idea per 2 to 5 s shot, a camera that never stops and lands on the important word, captions generated from the word timings, and a QA pass (size, frames, frozen/black frames, loudness at -14 LUFS). Styles differ in look and captions; gates, timing and delivery are shared.

## The skill asks first, and the voiceover comes first

The skill opens with a mandatory **intake** (stage 0): it asks in small batches only what your request does not already answer, using the question bank in `.claude/skills/2-5d-blender/references/intake.md` — **style** (`historias` or `diorama`), platform, length, language, audience, story mode (given or find one), tone, **voiceover source** (ready recording / you record / ElevenLabs / local clone), machine, render window and approval mode, plus optional look, cast, branding and delivery details.

Answers go into `projects/<name>/BRIEF.md` and the agent derives a concrete production spec (word budget, scene count, cast/sets, camera arc, voiceover plan, render plan, risks). `brief.py check` blocks the story stage until the critical fields are filled.

**Voiceover first:** the locked voiceover is the timing master. After the script is approved, the voiceover must exist (generated or recorded), the user listens and approves it, and `short.py voice` / `diorama.py voice` produces `som/tempo.json` + `som/voz.wav` + `NQ`. Only then does the shot plan or any scene code start — never animate to guessed timings or placeholder audio. Every stage stops and shows you the result: brief, story and facts, voiceover lock, shot plan, proof stills, draft, final render, QA.

## Voiceover options

1. **Ready recording** — you already have the audio (mp3/wav/m4a); the agent aligns it to the script.
2. **You record from the locked script** — the agent stops and waits for the file; pacing is written in the script notes.
3. **ElevenLabs AI voice** — optional integration in `scripts/elevenlabs.py`:
   - key from `ELEVENLABS_API_KEY` (or `~/.hermes/.env`); never committed;
   - `elevenlabs.py voices [--lang en] [--search NAME]` lists voices with full ids (premade, generated, cloned, professional);
   - `elevenlabs.py say projects/my-story --voice "<id or name>" --model eleven_multilingual_v2 --lang en --speed 1.05` reads `roteiro.tsv` and writes `som/vo.mp3`;
   - use only voices you own or have commercial rights to; never clone a real person without permission;
   - listen gate: you approve the voiceover before any scene code.
4. **Local clone** — the separate `local-voiceover` skill (Qwen3-TTS / Chatterbox on Apple MLX), same rule: file first, then lock timing.

## Which model drives it

The skill is model-agnostic: any agent with shell/file tools, a large context window and vision can run it. What the job actually demands:

- **Direction and project management** (stages 0-5, 8-10): tool use, long context, discipline to follow the stage gates, natural-language writing for the brief and script.
- **Scene code** (stages 6-7): strong Python generation and debugging against the engine's compact DSL (`plano.py`, `mundo.py`, `cena2d.py`, `som/cena.py` for historias) or the Blender diorama helpers (`shots.py` + `diorama_lib` for diorama), with spatial and frame-timing reasoning. Blender is driven headless; no Blender UI knowledge is needed. The diorama helpers are a floor, not a ceiling: `shots.py` can import `bpy` and build any geometry, materials and animation, so scene richness depends on the model's coding skill and the iteration budget, not on the pipeline.
- **Vision** (stages 6-7, 9): the agent must open `prova.jpg`, `sheet-draft.jpg`, `sheet-final.jpg` and the character PNG and judge composition, legibility and defects. A text-only model cannot close the loop.

On OpenCode Go a practical split: `deepseek-v4.1-flash` as the main director (vision, 1M context, cheap), `glm-5.3` via the `code` route for scene files and debugging, `gemini-4-argon` or `qwen3.8-flash` for visual checks. If one model does everything, it must be vision-capable; `deepseek-v4.1-flash` runs the whole pipeline solo. Claude (Claude Code or any Claude model), GPT, Gemini, Kimi, Qwen, DeepSeek, GLM or a local model all work the same way when they have file/shell tools and vision. Tested here: `deepseek-v4.1-flash` (director), `glm-5.3` (code), `claude-haiku-5-5` (a 2-shot diorama first pass; usable but needed a fix round, and it produced simpler motion than the richer template). For reference-level richness give `shots.py` to the strongest coding model you have, or run a second pass against the proof sheet.

## Requirements

- **Python 3.10+** (3.12 recommended; on macOS Homebrew `python3.12`, since the system python3 is too old)
- **Blender 5+** (free, [blender.org/download](https://www.blender.org/download/))
- **FFmpeg**
- About **10 GB of disk per film** while rendering, and an hour of unattended compute for a 40 s final on a 16 GB Apple Silicon Mac

| Tool | macOS | Windows (PowerShell) | Linux |
|---|---|---|---|
| Python 3.12 | `brew install python@3.12` | `winget install -e --id Python.Python.3.12` | `sudo apt install python3.12 python3.12-venv` |
| Blender 5+ | `brew install --cask blender` | `winget install -e --id BlenderFoundation.Blender` | [blender.org/download](https://www.blender.org/download/) |
| FFmpeg | `brew install ffmpeg` | `winget install -e --id Gyan.FFmpeg` | `sudo apt install ffmpeg` |

All free. After a `winget` install, close and reopen the terminal so PATH picks it up. Setup asks before installing anything (`--install` downloads Python packages and, on the first `voice`, a ~500 MB speech model).

## Quickstart

### macOS / Linux

```bash
git clone --recursive https://github.com/Bigmikevzla20/2-5d-animaciones.git
cd 2-5d-animaciones

# check what is installed, then install the engine and its Python environment
python3.12 .claude/skills/2-5d-blender/scripts/short.py check
python3.12 .claude/skills/2-5d-blender/scripts/short.py setup --install
```

### Windows (PowerShell)

```powershell
git clone --recursive https://github.com/Bigmikevzla20/2-5d-animaciones.git C:\2-5d-animaciones
cd C:\2-5d-animaciones

py -3.12 .claude\skills\2-5d-blender\scripts\short.py check
py -3.12 .claude\skills\2-5d-blender\scripts\short.py setup --install
```

Then use the venv Python it prints (`.engine\venv\Scripts\python.exe`) for every later command, for example:

```powershell
.\.engine\venv\Scripts\python.exe .claude\skills\2-5d-blender\scripts\short.py new projects\my-story
.\.engine\venv\Scripts\python.exe .claude\skills\2-5d-blender\scripts\short.py voice projects\my-story recording.m4a --lang en
```

If you cloned without `--recursive`, either run `git submodule update --init --recursive` or skip it: `setup` falls back to downloading the engine from the upstream repo at the pinned commit.

Then open the repo folder in an agent that reads skills, and ask for a video:

- **Claude Code**: the project skill in `.claude/skills/2-5d-blender/SKILL.md` loads automatically when you open this folder.
- **Hermes Agent**: trust the repo once (`hermes skills trust /path/to/2-5d-animaciones`); the skill is available through the `.agents/skills` symlink.
- Any other agent: point it at `.claude/skills/2-5d-blender/SKILL.md` and its `references/`.

Example prompts:

> Make a 2.5D animated short about the 1835 Toledo War over a strip of farmland (historias style). Voice: own recording later. Stop at each stage.

> Make a diorama-style explainer explaining why the sky is blue. ElevenLabs voice, stop at each stage.

The agent runs stage 0 (intake) first. You can also drive the scripts yourself:

```bash
S="python3.12 .claude/skills/2-5d-blender/scripts/short.py"      # historias driver
B="python3.12 .claude/skills/2-5d-blender/scripts/brief.py"
D="python3.12 .claude/skills/2-5d-blender/scripts/diorama.py"    # diorama driver
E="python3.12 .claude/skills/2-5d-blender/scripts/elevenlabs.py" # optional TTS

# historias
$S new projects/my-story
$B template projects/my-story && $B check projects/my-story
#  voiceover first (ready file) or: $E say projects/my-story --voice "<id>" --lang en
$S voice projects/my-story recording.m4a --lang en   # word timings + NQ (also works with som/vo.mp3)
$S proof projects/my-story A:20,60 B:150             # a few stills -> prova.jpg
$S sound projects/my-story && $S draft projects/my-story
$S final projects/my-story                           # resumable; --redo B redoes scene B
$S qa projects/my-story
$S character projects/my-story major --face susto --turn 45 --out major.png

# diorama
$D new projects/my-story                             # starter: roteiro.tsv, plano.py, shots.py
$D voice projects/my-story som/vo.mp3 --lang en      # locks timing, sets NQ
$D proof projects/my-story A:20,60 B:100,170         # stills with caption + labels -> prova.jpg
$D draft projects/my-story                           # 50% every 3rd frame -> my-story-draft.mp4
$D final projects/my-story                           # 1080x1920 -> my-story.mp4 (--redo B)
$D qa projects/my-story
```

Run `$S` with no arguments for the full command list. On Windows PowerShell run the same commands literally with `py -3.12 .claude\skills\2-5d-blender\scripts\short.py ...` (or the venv Python) and backslash paths; skip the `S=` shell variables.

### Windows notes

- **Short ASCII paths.** Clone the repo to something like `C:\2-5d-animaciones` and keep projects in `C:\shorts\<name>` or inside the repo's `projects\` folder. Windows' long-path limit makes files fail to save, sometimes without an error, and OpenCV/Blender can fail with accented characters or emoji in the path. `short.py new` refuses project paths over about 110 characters or with non-ASCII characters on Windows. OneDrive/Desktop paths are usually too long.
- **Python command.** Use the launcher `py -3.12`, or the venv Python printed by `setup --install` (`.engine\venv\Scripts\python.exe`). Plain `python` works only if Python was added to PATH.
- **Blender location.** Found automatically under `C:\Program Files\Blender Foundation\...\blender.exe`; if it lives elsewhere, set the `BLENDER` environment variable to the full `blender.exe` path.
- **GPU is opt-in.** On Windows/Linux the engine renders on the CPU by default. `--gpu` is experimental: it tries OptiX, CUDA, HIP and OneAPI in order (test it with `short.py proof projects\my-story A:20 --gpu` before trusting it for a final). Without a supported GPU, final renders are slower than on Apple Silicon; if Blender reports memory errors, use `--lanes 1`.
- **Symlink note.** `.agents\skills` is a Git symlink. If Windows Git checked it out as a plain text file (symlinks off without Developer Mode), use `.claude\skills\2-5d-blender` directly, or enable Developer Mode and re-clone.
- The wrapper handles Windows-specific details: `winget` hints in `check`, `Scripts\python.exe` venv path, battery warning, Windows-safe image read/write for sheets, character PNG and QA, and the path guards. Rendering has not been benchmarked on a Windows machine in this repo (measurements below are macOS); run `proof` first to time your own machine.

## Workflow at a glance

| Stage | What happens | Command(s) | Gate |
|---|---|---|---|
| 0. Intake | Ask the question bank (style, voiceover source included), summarize | `brief.py template` / `check` | **Stop**: user confirms summary |
| 1. Computer | Check tools, install engine + Python env with permission | `short.py check`, `setup --install` | — |
| 2. Project + brief | Create project folder, fill and validate the brief | `short.py new` / `diorama.py new`, `brief.py` | **Stop**: brief summary |
| 3. Story + facts | Story/topic within word budget, two sources, `SOURCES.md`, `roteiro.tsv` | — | **Stop**: script approval |
| 4. Voiceover lock | Generate (ElevenLabs) or receive audio; user listens; clean audio, word-start frames, `NQ` | `elevenlabs.py say`, `short.py voice` / `diorama.py voice` | **Stop**: listen + timing approved |
| 5. Shot plan | Scene/frame/word/picture/idea table timed to the locked voice | — | **Stop**: plan approval |
| 6. Scenes + stills | historias: `plano.py`, `mundo.py`, `cena2d.py`, `som/cena.py`. diorama: `shots.py` with `diorama_lib`. Inspect `prova.jpg` | `short.py proof` / `diorama.py proof` | **Stop**: stills approved |
| 7. Sound + draft | historias mix / diorama voice mix, low-res full draft, contact sheet | `short.py sound draft` / `diorama.py draft`, `sheet --from draft` | **Stop**: draft approved |
| 8. Final | Resumable 1080x1920 render | `short.py final` / `diorama.py final` | — |
| 9. QA + delivery | Automated QA, contact sheet, MP4 + PNG + docs | `short.py qa` / `diorama.py qa`, `character` (historias) | **Stop**: user watches with sound |

## Repo layout

```
.claude/skills/2-5d-blender/
  SKILL.md                 the agent skill (stages, gates, rules, styles)
  references/
    intake.md              the question bank + specificity checklist
    styles/
      catalog.md           style registry + how to add a style
      historias.md         Historias look in numbers (digest of PADRAO.md)
      diorama.md           Diorama look, palette, overlay UI, scene API
    story-mold.md          7-beat story structure (digest of ROTEIRO.md)
    pieces.md              ready cast, sets, effects, sound (digest of PECAS.md)
    directing.md           timing and still-checklist lessons
    engine.md              engine cheat sheet: camera, actors, outputs, errors
  scripts/
    short.py               historias driver: check/setup/new/voice/proof/sound/
                           draft/final/sheet/qa/character
    brief.py               BRIEF.md template and validator
    diorama.py             diorama driver: new/voice/proof/draft/final/sheet/qa
    diorama/               diorama_lib.py (bpy helpers), render_blender.py,
                           overlay.py (Pillow captions, labels, sheets)
    elevenlabs.py          optional ElevenLabs voices/say/status
  templates/
    brief.md               the intake brief template
    diorama/               starter project: roteiro.tsv, plano.py, shots.py
CHANGELOG.md               released updates, ready to reuse in announcements
.agents/skills -> ../.claude/skills     symlink for Hermes and other agents
upstream/historias-em-codigo/            git submodule pinned to the engine commit
projects/                                your films (gitignored)
.engine/                                 installed engine + Python venv (gitignored)
```

## Connection to the original repo

The engine lives in the git submodule `upstream/historias-em-codigo`, pinned to commit `684de45f493fdefe72446da9e629aa25aa410715` of [paullabs/historias-em-codigo](https://github.com/paullabs/historias-em-codigo). `short.py` knows that commit:

- `setup` copies `upstream/historias-em-codigo/skills/historias-em-codigo` into `.engine/engine` (the submodule itself stays pristine), or
- if the submodule is not initialized, downloads the same commit zip from GitHub into `.engine/engine`,
- then applies the small compatibility patches (English voice language flag, Windows/Linux GPU fallback, faster-whisper sample input) and builds `.engine/venv`.

To move to a newer engine commit: update the submodule, bump `COMMIT` in `short.py`, and re-test `setup`, `proof` and `final`.

Docs inside the engine (`referencias/PADRAO.md`, `PECAS.md`, `ROTEIRO.md`, `modelos/`) are in Portuguese; the English digests in `references/` cover what you touch day to day.

## Known limits

- Vertical 1080x1920 at 30 fps only out of the box; horizontal would mean changing the pipeline.
- **Historias** (measured on an M4, 16 GB, 2026-12-25):
  - On a 16 GB Apple Silicon Mac use `short.py final PROJECT --lanes 1`. The default 2 lanes crashed both Blender processes with Metal "Insufficient Memory"; one lane finished a 9 s film in 11 min 40 s. A 40 s film of similar complexity is roughly 50 to 60 min; dense sets cost more.
  - `proof` of 6 frames took 3 min 10 s (first scene includes set build; warm frames ~5 s). `draft` of a 9 s film took 2 min 35 s. `sound` took 10 s.
- **Diorama** (measured on an M4, 16 GB, 2026-12-29):
  - EEVEE is fast: proof frames ~0.4-0.6 s each after ~1 s Blender startup; draft of a 6.4 s two-shot demo in ~20 s; final 193 frames at 1080x1920, 32 samples in ~2 min 20 s of render plus overlay/encode (3 min wall). QA PASS at -14 LUFS.
  - One Blender process renders one shot at a time; no multi-lane flag. For a 60 s film allow 4-8 GB of disk for frames.
  - The diorama style is new: the library covers terrain blocks, water layers, beakers, trees, fish, boxes/cylinders/spheres and camera/object animation; complex sets (maps, crowds, custom rigs) are plain Python on top of `diorama_lib` or new helpers in it.
- On Windows the historias engine uses the CPU unless `--gpu` works with your card, so time a `proof` before estimating a final. Use `--lanes 1` if Blender runs out of memory. The diorama style uses EEVEE; run one `D proof` frame first to confirm EEVEE renders headless on that machine.
- One film at a time per machine is the safe promise.
- No real person's likeness and no real brands inside the cartoon or diorama. The story or explainer must be true and fact-checked.

## License and credits

- **Engine**: [Historias em código](https://github.com/paullabs/historias-em-codigo) by LABS (github.com/paullabs). Free to use for videos, including monetized and client videos; share and modify for free with credit; may not be sold as a product, course, skill, plugin or template; keep its LICENSE.
- **Workflow**: adapted from [2-5d-skill](https://2-5d-skill.pages.dev) by Trey (@treyscalez), under the same terms.
- **Diorama style**: built for this repo with Blender EEVEE; its look was studied from public explainer clips (structure and motion only, no assets, scripts or audio copied).
- **This repo**: same terms — free to use, change and share with credit to github.com/paullabs (and to @treyscalez / github.com/Bigmikevzla20 when you reuse this repo). Not for sale as a product, course, skill, plugin or template. See [LICENSE](LICENSE).

Provided as is, no warranty. You are responsible for the stories, voices and images you use.
