# Intake question bank

Stage 0 exists so the film matches what the user actually wants before hours of work. Ask only what the request does not already answer, batch at most 5 questions per message, put a recommended default first, and accept "you decide" as choosing the default (state it in the summary).

Record every answer in `BRIEF.md`. Do not start stage 3 (story) until `brief.py check` passes.

## How to ask

1. Read the user's prompt and any attached brief/voice notes/files. Mark what is already answered.
2. Ask the **critical topics** (marked **CRITICAL** below, including **style** and **voiceover**) first in 2 or 3 batched messages. Skip answered ones.
3. Fill the remaining topics from their context; only ask the optional ones when the answer would visibly change the film (e.g. a client brand or a must-say line).
4. Write a 6 to 10 line summary: every answer plus the defaults you used. Wait for a yes.
5. After the project folder exists (`short.py new` or `diorama.py new`), fill `BRIEF.md` and derive section 7 (word budget, scene count, cast/sets, camera arc, voice plan, render plan, risks).

A question is good when its answer changes something in code, casting, timing or delivery. Do not ask trivia.

## 0. Animation style

- **CRITICAL — Style:** which look should the film use? Read `references/styles/catalog.md`. Offer the two current options with one line each, recommendation first based on the request:
  - `historias` — **Historias**: 2D flat cartoon cast in painted 3D sets, jokes timed to the voice, bottom white-outline captions. Best for true, absurd stories and history shorts (35-40 s, 90 words or fewer). Default when the user wants characters, a story or jokes.
  - `diorama` — **Diorama**: stylized low-poly 3D dioramas, cutaways, maps and infographic labels; no avatar and no 2D characters; top pill captions with word highlight. Best for how-it-works, science, geography and data explainers (40-65 s). Default when the user wants to explain a concept or sends a no-avatar 3D explainer reference.
- If the user sends a reference video, confirm the style id it maps to; study structure only, never copy its script, frames or audio.
- Record the chosen id in `BRIEF.md` (`style:`). If the user describes a new look that fits neither, say so, propose adding a style (`catalog.md` has the procedure) and ask whether to build it before producing the film.

## A. Deliverable and goal

- **CRITICAL — Platform:** where will it be published? TikTok, Instagram Reels, YouTube Shorts, or client broadcast. All are vertical; the engine is fixed at 1080x1920, 30 fps. If the user wants horizontal or square, say now that it needs engine changes, not a flag.
- **CRITICAL — Length:** 35 to 40 s (default, max 90 words) or 20 to 25 s (shorter, about 55 words)? Exact duration if they have one. This sets `NQ` and the word budget.
- **CRITICAL — Language:** voice and burned-in captions language (default English). One language per cut; a second language is a second voice pass, not a toggle.
- **CRITICAL — Audience and goal:** who watches (country, age, niche) and what should they feel or do? Drives story choice, slang level and ending. No promises of views or income.
- **Purpose:** organic reach, client deliverable, paid ad, explainer, channel opener.
- **Deliverables:** default MP4 1080x1920 + transparent character PNG + BRIEF.md + SOURCES.md + final script. Anything else (thumbnail, captions file, square cover)?
- **Deadline:** date or "no hard date". A 40 s film needs about an hour of final render plus iteration; say so if the deadline is same-day.

## B. Story

- **CRITICAL — Story mode:** does the user have the story/topic, or should you find one? If find: give the niche and ask if there is a local angle (e.g. Alberta real estate, local history). If they give a topic, confirm it is a true story, not an opinion piece.
- **CRITICAL — Tone:** default deadpan absurd told as true ("the crazy person who was right" or "the absurd that went wrong"). Other options: dramatic, educational, feel-good. This changes music, expressions and pacing.
- **Setting and era:** if known (e.g. 1854 Paris, 1932 Australia, present-day Edmonton). Default: chosen from the real story.
- **Facts to include:** names, dates, numbers, exact lines the user wants spoken. Words in a foreign language? Note pronunciation.
- **Must avoid:** politics, religion, gore, violence with blood, a competitor, a client name, anything sensitive for the brand. The story mold has no subscribe ask; confirm that is fine.
- **Ending/CTA:** default is a surprise last line that ends the film, no CTA inside the cartoon. A handle or CTA belongs in the post caption, not baked in, unless explicitly requested.
- **Fact standard:** every name, date and number confirmed in at least two sources, saved in `SOURCES.md` before voiceover. Confirm the user expects true-story rigor. If the user supplies a "true" story, verify it anyway and report problems before animating.

## C. Voiceover and captions

**Rule that overrides everything else in this section: the voiceover is the timing master and must exist before the video is made.** The script is written and approved first; then the voiceover is delivered or generated and locked (`short.py voice` / `diorama.py voice` -> `som/tempo.json` + `som/voz.wav`); only then does the shot plan or any scene code start. Never animate to guessed timings or placeholder audio. If the user will record their own voice, stop after the script is locked and wait for the file.

- **CRITICAL — Voiceover source:** how will the voiceover exist? Options (ask which one, recommend ElevenLabs or a ready recording when speed matters):
  1. **Ready recording** — user already has an audio file (mp3/wav/m4a); ask for the path and confirm the exact words match `roteiro.tsv`.
  2. **User records from the script** — give the locked script and pacing; wait until the file arrives before any scene work.
  3. **ElevenLabs AI voice** — professional TTS through `scripts/elevenlabs.py`. Ask for the voice (id or name from `elevenlabs.py voices`; premade, generated, cloned or professional voices), model (default `eleven_multilingual_v2`; `eleven_v3`/`eleven_v4` for more expression), language code, and speed (`--speed 1.0` normal; `1.05-1.15` for the fast explainer pace). The voice must be one the user owns or has commercial rights to; never clone a real person without permission. API key: `ELEVENLABS_API_KEY` (or `~/.hermes/.env`). Generate, let the user listen and approve, then lock timing.
  4. **Local voice clone** — the separate `local-voiceover` skill (Qwen3-TTS / Chatterbox on Apple MLX) when ElevenLabs credits are not wanted; same rule: file first, then lock timing.
- **CRITICAL — Voice and pacing:** who speaks (or voice id), accent and energy. Fast for `historias` (200-230 wpm, 35-40 s); clear educational for `diorama` (140-170 wpm, 40-65 s). One sentence per line in `roteiro.tsv`, exactly as spoken.
- **Listening gate:** the user listens to the generated/recorded voiceover and approves it (pronunciation, pace, energy) **before** the shot plan is written. No scene code before this yes.
- **Pronunciation:** how to say names, places and numbers (e.g. "Otis", "nineteen thirty-two", "twenty thousand"). Add to the script notes.
- **Captions:** follow the chosen style automatically and are not a free design field:
  - `historias`: 1 to 3 words, white with black outline, centered, baseline y = 1376, swapped on the word (`short.py voice` generates `som/legendas.tsv`).
  - `diorama`: top rounded pill at ~13.5% height, up to 5 words / 34 chars, active word bright (`overlay.py` builds them from `som/tempo.json`), plus cyan/yellow labels.
  Any request for a different caption look should be flagged as breaking the style; the user decides.
- **Music and SFX:** default engine code music for `historias`; for `diorama` the driver mixes voice only at -14 LUFS unless a licensed track is supplied. Music changes with the story; one second of silence before the biggest beat. Any user-supplied music needs commercial rights.
- **Timing lock:** after `voice`, the agent reads the printed word frames (`word@815`) and `NQ`, puts `NQ` in `plano.py` (both drivers do it), and shows the word-timing table as the gate before the shot plan.

## D. Look and cast

- **Protagonist:** default invented name and personality, one identifying piece (hat, sash, belt) and a body color that does not exist in the background. Ask if the user has a mascot or color preference; note no real person's likeness and no real brand marks.
- **Supporting cast:** who else appears and how many? Use the engine cast (see `references/pieces.md`) and variations (`EL['new'] = D(EL['major'], ...)`). Crowds via `turma`.
- **Palette and mood:** default warm dusty sepia with a time-of-day arc (day at the start, sunset on the defeat). Alternatives: cold night, desert noon, rainy grey. One light direction for the whole film.
- **Reference videos:** links for pacing, typography or editing energy only. Never copy their scripts, characters, frames or audio; state this when asking.
- **Branding:** any handle, watermark, intro/outro or client brand needed? The engine has no real-logo support; a client brand mark would need a designed-in counterpart — warn that it changes the premise and requires approval. Default: no brand inside the film; handle in the post caption. A transparent character PNG is available for thumbnails.
- **On-screen text:** years, prices and counts should be visible on objects (sign, crate, chalkboard) so the story reads with sound off. Ask which numbers must appear as text; note the language and spelling.

## E. Machine and operations

- **CRITICAL — Machine:** OS, chip and RAM (e.g. macOS M4 16 GB, Windows RTX 4060, Ubuntu). This decides `--lanes` (1 on a 16 GB Apple Silicon Mac) and the time estimate.
- **Tools installed:** Blender 5+, FFmpeg, Python 3.10+? Do not assume; run `S check`.
- **Install permission:** is it OK to install free tools (Blender about 1 GB, FFmpeg, Python packages), copy/download the engine (about 18 MB from GitHub) and download the speech model (about 500 MB, first `voice` run)? Ask explicitly before installing anything.
- **Disk:** free space; allow about 10 GB per 40 s film while rendering. Cleanup of `_prova`, `_draft`, `_final` after approval needs a yes.
- **CRITICAL — Render window:** can the final run overnight / unattended? Estimate honestly: 40 s of similar complexity about 50 to 60 min on an M4 16 GB with `--lanes 1`; dense sets (wheat, crowds) cost more. Ask for power plugged, lid open, sleep off.
- **GPU:** `--gpu` is experimental on Windows/Linux; default CPU/Metal behavior. Ask before trying it.

## F. Approvals and delivery

- **CRITICAL — Approvals:** default stop at every gate: intake summary, brief, story + facts, voice timing, shot plan, proof stills, draft, before final, QA. Ask if the user wants fewer gates (e.g. skip voice gate). Never skip intake, story or proof stills.
- **Approver:** the user, a client, or both? Who gives the final go, and how feedback arrives (chat, notes with timestamps, diagram).
- **CRITICAL — Delivery:** where the files go (project folder default; cloud folder or client portal if asked). Final filename default: `PROJECT.mp4`; draft: `PROJECT-draft.mp4`.
- **Credit line:** the engine is free to use including client videos; when appropriate include a credit to github.com/paullabs in the description or delivery note. Confirm if the client deliverable should carry it.

## Specificity checklist (before leaving stage 0)

Translate the answers into a production spec and check each line has a concrete value, not "TBD":

- Style id (`historias` or `diorama`).
- Word budget and target frame count (`NQ`).
- Scene count estimate (one idea per 2 to 5 s; name scenes/shots A, B, C...).
- Cast (historias: engine names/variations and protagonist color) or sets and hero objects (diorama: terrain, cutaways, analogies, labels).
- Sets list with the three layers (near object, action, far background) and the alive element per scene.
- Light direction, time-of-day arc and palette.
- Camera arc: one move per idea, angle variety, scene-change objects (historias) or cut/analogy transitions (diorama).
- Voiceover plan: source (ready file / record / ElevenLabs voice id+model+speed / local clone), language, pacing, who approves the listen.
- Captions: style-locked (historias bottom outline; diorama top pill + labels).
- Music arc and any supplied audio with rights.
- Render plan: machine, lanes/quality, estimated minutes, disk, window.
- Delivery list and approver.
- Risks: anything that could break style, facts, timing or deadline.

If any line is still "TBD" and it changes the film, ask. If the user says "just decide", pick the default, write it down and list it in the summary.

## Fast path (user says "you decide everything")

Use these defaults and state them for confirmation in one message: `historias` style (or `diorama` if the ask is an explainer without characters), vertical Short/Reel/TikTok, 35 to 40 s (historias) or 45 to 55 s (diorama), English, deadpan absurd true story (historias) or clear explainer (diorama), surprise last line or one clean takeaway, no CTA or brand inside the film, style captions and music, invented protagonist with a contrast color or a clean diorama palette, warm sepia light (historias) or bright day sky (diorama), overnight render, stop at story / voice lock / shot plan / stills / draft. Voiceover is still mandatory before any scene work: offer ElevenLabs with the user's approved voice or ask for a recording, and wait for the listen gate.
