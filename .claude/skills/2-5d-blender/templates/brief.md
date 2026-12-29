# BRIEF — {{PROJECT}}

> Written by the intake (stage 0), before the story. Replace every `_pending_`.
> `python scripts/brief.py check projects/{{PROJECT}}` must pass before stage 3 (story).
> Created {{DATE}}.

## 1. Deliverable

- style: _pending_ (historias | diorama; default historias for true-story shorts, diorama for how-it-works explainers without characters)
- platform: _pending_ (default: TikTok / Reels / Shorts; vertical 1080x1920, 30 fps is fixed by the engine)
- length: _pending_ (default: 35-40 s, 90 words or fewer; short option 20-25 s, about 55 words)
- language: _pending_ (default: English; voice and burned-in captions use the same language)
- audience: _pending_ (who watches, country, niche; what they should feel or do)
- purpose: _pending_ (organic reach / client deliverable / paid ad / explainer / channel opener)
- deliverables: _pending_ (default: MP4 1080x1920 + transparent character PNG + BRIEF.md + SOURCES.md + final script)
- deadline: _pending_ (date or "no hard date")

## 2. Story

- story_source: _pending_ (given by user / find one; if find: niche and 3 angles to offer)
- story_idea: _pending_ (the story or topic in one or two lines, or "to find")
- tone: _pending_ (default: deadpan absurd, told as true)
- facts_to_include: _pending_ (names, dates, numbers, exact lines; or "none")
- must_avoid: _pending_ (topics, politics, religion, gore, competitors, client names; or "none")
- setting_era: _pending_ (default: taken from the real story; e.g. 1854 Paris, 1932 Australia)
- cta_or_handle: _pending_ (default: none inside the film; handle only in the post caption)

## 3. Voiceover and captions

The voiceover is the timing master: it must exist and be approved before the shot plan or any scene code.
- voiceover: _pending_ (how it is produced: ready file / record from locked script / ElevenLabs voice + model + speed / local clone)
- voice: _pending_ (who speaks, or the ElevenLabs voice id/name; accent and energy)
- voiceover_file: _pending_ (path to the locked audio, e.g. som/vo.mp3 or recording.m4a; wait for the listen gate)
- recording: _pending_ (200-230 wpm for historias; 140-170 wpm clear explainer pace for diorama; one sentence per line)
- pronunciation: _pending_ (how to say names and numbers; or "none")
- captions: _pending_ (style-locked: historias = 1-3 words white outline at y=1376; diorama = top dark pill with word highlight + cyan/yellow labels)
- music: _pending_ (default: engine code music for historias; diorama = voice at -14 LUFS unless a licensed track is supplied)
- provided_audio: _pending_ (music or SFX supplied by the user, with commercial rights; or "none")

## 4. Look and cast

- protagonist: _pending_ (name, personality, identifying piece, color not present in the background)
- supporting_cast: _pending_ (who and how many; engine cast in references/pieces.md)
- palette_mood: _pending_ (default: warm dusty sepia; day at the start, sunset on the defeat)
- references: _pending_ (links for pacing or style only, never copied; or "none")
- real_people_brands: _pending_ (default: no real likeness, no real logos; say if a client brand is wanted)
- on_screen_text: _pending_ (years, prices, counts to put on signs or objects; default: every number visible)

## 5. Machine and render

- machine: _pending_ (OS, chip, RAM — e.g. macOS M4 16 GB; Windows and Linux supported)
- tools: _pending_ (Blender 5+ / FFmpeg / Python 3.10+; which are already installed)
- install_ok: _pending_ (may the agent install free tools, the 18 MB engine and the 500 MB speech model? yes/no)
- disk_free: _pending_ (GB free; allow about 10 GB during a 40 s final)
- render_window: _pending_ (default: overnight; 40 s is about 50-60 min on an M4 16 GB with --lanes 1)
- renders_ok: _pending_ (final runs unattended with power plugged and sleep off? yes/no)

## 6. Approvals and delivery

- approvals: _pending_ (default: stop at every stage — intake, brief, story, voice, shot plan, stills, draft, final, QA)
- approver: _pending_ (user / client / both; how feedback arrives)
- delivery: _pending_ (where the MP4 and PNG go; default: project folder, PROJECT.mp4)

## 7. Production spec (derived by the agent from the answers)

- word_budget: _pending_ (historias: 90 words or fewer for 35-40 s; diorama: about 110-165 words for 40-65 s)
- scene_count: _pending_ (about one scene per 2-5 s; named A, B, C...)
- cast: _pending_ (historias: engine cast names/variations; diorama: hero objects, cutaways, analogies, labels)
- sets: _pending_ (three layers per scene: near object, action, far background; alive element)
- camera_arc: _pending_ (one move per idea, angle variety, one light direction for the film)
- voice_plan: _pending_ (file, language flag, target frames NQ)
- render_plan: _pending_ (lanes, estimated minutes, disk)
- risks: _pending_ (anything that could break style, timing or deadline)
