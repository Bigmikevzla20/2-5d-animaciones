#!/usr/bin/env python3
"""elevenlabs.py: optional ElevenLabs voiceover generation for 2.5D Animaciones.

  status                         plan and character usage (if the key allows it)
  models                         list available TTS models
  voices [--lang en] [--search NAME]
                                 list voices with full ids (premade, cloned, generated)
  say PROJECT [--voice ID|NAME] [--model eleven_multilingual_v2] [--lang en]
      [--speed 1.0] [--stability 0.5] [--similarity 0.75] [--style 0.0]
      [--text "one off line"] [--out FILE]
                                 generate the voiceover from PROJECT/roteiro.tsv
                                 (or --text) and save to PROJECT/som/vo.mp3

The API key is read from the ELEVENLABS_API_KEY environment variable, or from
~/.hermes/.env (ELEVENLABS_API_KEY=...). Never commit a key to the repo.

You need a voice you own or have commercial rights to use. Do not clone a real
person's voice without their permission. After `say`, lock the timing with:
  short.py voice PROJECT som/vo.mp3 --lang xx     (historias style)
  diorama.py voice PROJECT som/vo.mp3 --lang xx   (diorama style)
"""
import argparse, json, os, subprocess as sp, sys, urllib.error, urllib.parse, urllib.request

API = "https://api.elevenlabs.io/v1"
DEFAULT_MODEL = "eleven_multilingual_v2"


def _key():
    k = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if k:
        return k
    for p in (os.path.expanduser("~/.hermes/.env"), os.path.expanduser("~/.env")):
        if os.path.exists(p):
            for line in open(p, encoding="utf-8", errors="replace"):
                m = line.strip()
                if m.startswith("ELEVENLABS_API_KEY="):
                    k = m.split("=", 1)[1].strip().strip('"').strip("'")
                    if k:
                        return k
    sys.exit("ELEVENLABS_API_KEY is not set. Export it (or put it in ~/.hermes/.env).\n"
             "  macOS/Linux: export ELEVENLABS_API_KEY=sk_...   Windows: setx ELEVENLABS_API_KEY sk_...")


def api(method, path, payload=None, raw=False, ok_json=True):
    url = API + path
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"xi-api-key": _key(), "Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            body = r.read()
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", "replace")
        try:
            j = json.loads(msg)
            detail = j.get("detail", j)
            if isinstance(detail, dict):
                detail = detail.get("message") or detail.get("status") or str(detail)
            msg = f"{e.code}: {detail}"
        except Exception:
            msg = f"{e.code}: {msg[:400]}"
        raise RuntimeError(msg)
    if raw:
        return body
    return json.loads(body.decode("utf-8")) if body else {}


def _voices():
    d = api("GET", "/voices")
    return d.get("voices", [])


def cmd_status(a):
    try:
        d = api("GET", "/user/subscription")
    except Exception as e:
        sys.exit("status needs the user_read permission on the API key (voices, models and say still work).\n" + str(e))
    keys = ("tier", "status", "character_count", "character_limit",
            "next_character_count_reset_unix", "voice_limit",
            "can_use_instant_voice_cloning", "can_use_professional_voice_cloning")
    if not any(k in d for k in keys):
        print(json.dumps(d, indent=2)[:1200])
        return
    for k in keys:
        if k in d:
            print(f"{k}: {d[k]}")


def cmd_models(a):
    for m in api("GET", "/models"):
        mid = m.get("model_id", "")
        mark = "  <- default" if mid == DEFAULT_MODEL else ""
        print(f"{mid:28s} {m.get('name', '')}  ({m.get('description', '')[:70]}){mark}")


def cmd_voices(a):
    vs = _voices()
    q = (a.search or "").lower()
    rows = []
    for v in vs:
        lang = (v.get("labels") or {}).get("language", "") or ""
        if a.lang and lang and lang != a.lang:
            continue
        if q and q not in (v.get("name", "") + " " + v.get("voice_id", "")).lower():
            continue
        rows.append((v.get("voice_id", ""), v.get("name", ""), v.get("category", ""), lang))
    rows.sort(key=lambda r: (r[2], r[1]))
    print(f"{'voice_id':24s} {'category':12s} {'lang':4s} name")
    for vid, name, cat, lang in rows:
        print(f"{vid:24s} {cat:12s} {lang:4s} {name}")


def _resolve_voice(spec):
    vs = _voices()
    for v in vs:
        if v.get("voice_id") == spec:
            return v
    q = spec.lower()
    hits = [v for v in vs if q in v.get("name", "").lower()]
    if len(hits) == 1:
        return hits[0]
    if len(hits) > 1:
        names = "; ".join(f"{v['name']} ({v['voice_id']})" for v in hits)
        sys.exit(f"Several voices match {spec!r}: {names}. Pass the full voice_id.")
    sys.exit(f"No voice matches {spec!r}. Run: elevenlabs.py voices")


def cmd_say(a):
    proj = os.path.abspath(a.project) if a.project else None
    text = a.text
    if not text:
        if not proj:
            sys.exit("Pass a PROJECT (with roteiro.tsv) or --text \"...\".")
        rt = os.path.join(proj, "roteiro.tsv")
        if not os.path.exists(rt):
            sys.exit("Missing " + rt)
        lines = []
        for line in open(rt, encoding="utf-8"):
            line = line.rstrip("\n").strip()
            if not line:
                continue
            cols = line.split("\t")
            lines.append(cols[-1].strip() if len(cols) > 1 else line)
        text = " ".join(lines)
    if not text.strip():
        sys.exit("The script is empty.")
    voice = a.voice or os.environ.get("ELEVENLABS_VOICE") or ""
    if not voice:
        sys.exit("Pick a voice: elevenlabs.py say PROJECT --voice <id or name>  (list with: elevenlabs.py voices)")
    v = _resolve_voice(voice)
    voice_id = v["voice_id"]
    payload = {
        "text": text,
        "model_id": a.model,
        "voice_settings": {
            "stability": a.stability,
            "similarity_boost": a.similarity,
            "style": a.style,
            "use_speaker_boost": True,
            "speed": a.speed,
        },
    }
    if a.lang and not a.model.startswith(("eleven_v3", "eleven_v4")):
        payload["language_code"] = a.lang
    qs = urllib.parse.urlencode({"output_format": "mp3_44100_128"})
    try:
        audio = api("POST", f"/text-to-speech/{voice_id}?{qs}", payload, raw=True)
    except RuntimeError as e:
        if "language_code" in str(e) and "language_code" in payload:
            del payload["language_code"]
            audio = api("POST", f"/text-to-speech/{voice_id}?{qs}", payload, raw=True)
        elif "language_code" in str(e) and "language_code" in payload:
            sys.exit("ElevenLabs rejected the request: " + str(e))
        else:
            sys.exit("ElevenLabs rejected the request: " + str(e))
    if a.out:
        out = os.path.abspath(a.out)
    elif proj:
        out = os.path.join(proj, "som", "vo.mp3")
    else:
        out = os.path.abspath("voiceover.mp3")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "wb") as f:
        f.write(audio)
    dur = ""
    try:
        r = sp.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out],
                   capture_output=True, text=True)
        if r.returncode == 0:
            dur = " (%.2f s)" % float(r.stdout.strip())
    except Exception:
        pass
    print(f"voiceover: {out} ({len(audio) / 1024:.0f} KB{dur})")
    print(f"voice: {v.get('name')} [{voice_id}]  model: {a.model}  speed: {a.speed}  lang: {a.lang or 'auto'}")
    print(f"words: {len(text.split())}  chars: {len(text)}")
    print("Next: lock the timing with `short.py voice` (historias) or `diorama.py voice` (diorama), "
          "then listen and approve before animating.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    sub.add_parser("models")
    pv = sub.add_parser("voices")
    pv.add_argument("--lang", default="")
    pv.add_argument("--search", default="")
    ps = sub.add_parser("say")
    ps.add_argument("project", nargs="?")
    ps.add_argument("--voice", default="")
    ps.add_argument("--model", default=DEFAULT_MODEL)
    ps.add_argument("--lang", default="")
    ps.add_argument("--speed", type=float, default=1.0)
    ps.add_argument("--stability", type=float, default=0.5)
    ps.add_argument("--similarity", type=float, default=0.75)
    ps.add_argument("--style", type=float, default=0.0)
    ps.add_argument("--text", default="")
    ps.add_argument("--out", default="")
    a = p.parse_args()
    {"status": cmd_status, "models": cmd_models, "voices": cmd_voices, "say": cmd_say}[a.cmd](a)


if __name__ == "__main__":
    main()
