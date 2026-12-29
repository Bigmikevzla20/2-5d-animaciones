# Intake question bank

Stage 0 exists so the film matches what the user actually wants before hours of work. Ask only what the request does not already answer, batch at most 5 questions per message, put a recommended default first, and accept "you decide" as choosing the default (state it in the summary).

Record every answer in `BRIEF.md`. Do not start stage 3 (story) until `brief.py check` passes.

## How to ask

1. Read the user's prompt and any attached brief/voice notes/files. Mark what is already answered.
2. Ask the **ten critical topics** first (marked **CRITICAL** below) in 2 or 3 batched messages. Skip answered ones.
3. Fill the remaining topics from their context; only ask the optional ones when the answer would visibly change the film (e.g. a client brand or a must-say line).
4. Write a 6 to 10 line summary: every answer plus the defaults you used. Wait for a yes.
5. After `short.py new`, fill `BRIEF.md` and derive section 7 (word budget, scene count, cast, sets, camera arc, voice plan, render plan, risks).

A question is good when its answer changes something in code, casting, timing or delivery. Do not ask trivia.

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

## C. Voice and captions

- **CRITICAL — Voice owner:** who speaks? The user, the client, a licensed voice clone / TTS service, or a placeholder for the draft? Only voices the user has commercial rights to. Never clone a real person without documented permission.
- **Recording plan:** existing audio file (path) or record after script lock? Script lock comes first; changing words after recording means re-running `voice` and re-timing every key.
- **Pacing:** default fast, 200 to 230 words per minute, short sentences, no long pauses, one sentence per line. Confirm the speaker can deliver that energy; if not, shorten the script instead of slowing the style.
- **Pronunciation:** how to say names, places and numbers (e.g. "Otis", "Nineteen thirty-two", "twenty thousand"). This goes into the script notes.
- **Captions:** default locked by the style spec (1 to 3 words, white with black outline, centered, baseline y = 1376, swapped on the word start, same language as the voice). Any request for colored captions, bottom placement, emojis or a different font should be flagged as breaking the style; the user decides.
- **Music and SFX:** default engine code music (mood changes with the story, one second of silence before the biggest beat, mix at -14 LUFS with music ducking under speech) and engine SFX on visible actions. Any music provided by the user must come with commercial rights; ask for the file.
- **Voice gate:** should the agent stop after `voice` before writing the shot plan? Default yes when a human records, optional when the user says "go straight".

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

- Word budget and target frame count (`NQ`).
- Scene count estimate (one idea per 2 to 5 s; name scenes A, B, C...).
- Cast list with engine names/variations and protagonist color.
- Sets list with the three layers (near object, action, far background) and the alive element per scene.
- Light direction, time-of-day arc and palette.
- Camera arc: one move per idea, angle variety, scene-change objects.
- Voice plan: who records, file, language flag, pacing.
- Captions: language and locked style (or the approved exception).
- Music arc and any supplied audio with rights.
- Render plan: machine, lanes, estimated minutes, disk, window.
- Delivery list and approver.
- Risks: anything that could break style, facts, timing or deadline.

If any line is still "TBD" and it changes the film, ask. If the user says "just decide", pick the default, write it down and list it in the summary.

## Fast path (user says "you decide everything")

Use these defaults and state them for confirmation in one message: vertical Short/Reel/TikTok, 35 to 40 s, English, deadpan absurd true story, surprise last line, no CTA or brand inside the film, engine captions and music, invented protagonist with a contrast color, warm sepia light, Daniel's machine profile, overnight render, stop at story / shot plan / stills / draft. Voice still needs a real recording or an agreed licensed voice before timing.
