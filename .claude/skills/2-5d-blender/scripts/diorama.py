#!/usr/bin/env python3
"""diorama.py: 3D diorama explainer style (no avatars) for 2.5D Animaciones.

  new PROJECT                      create project folder from the starter scene
  voice PROJECT FILE [--lang en]   lock the voiceover: word frames + NQ (delegates to short.py voice)
  proof PROJECT [A:20,60 B:150]    stills on one sheet (3D + 2D overlay) -> prova.jpg
  draft PROJECT                    every 3rd frame at 50% + overlay + voice -> PROJECT-draft.mp4
  final PROJECT [--redo A,B]       1080x1920, resumable -> PROJECT.mp4
  sheet PROJECT [--from draft|final] [A:70 ...]   contact sheet
  qa PROJECT                       size, length, black/frozen frames, loudness

The voiceover is the timing master: proof/draft/final refuse to run until
som/tempo.json and som/voz.wav exist (run: diorama.py voice PROJECT FILE --lang xx).
Rendering uses Blender (EEVEE) through scripts/diorama/render_blender.py; the 2D
layer (pill captions, labels, watermark) is composited with Pillow by overlay.py.
"""
import argparse, bisect, glob, json, os, re, shutil, subprocess as sp, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
DIO = os.path.join(HERE, "diorama")
sys.path.insert(0, DIO)
import overlay  # noqa: E402

REPO = None
_p = HERE
for _ in range(6):
    _p = os.path.dirname(_p)
    if os.path.exists(os.path.join(_p, ".2-5d-repo")):
        REPO = _p
        break
LOW = getattr(sp, "BELOW_NORMAL_PRIORITY_CLASS", 0) if os.name == "nt" else 0
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
say = lambda *a: print(*a, flush=True)


def blender():
    c = [os.environ.get("BLENDER"), shutil.which("blender"),
         "/Applications/Blender.app/Contents/MacOS/Blender", "/snap/bin/blender"]
    found = glob.glob("C:/Program Files/Blender Foundation/*/blender.exe")
    found.sort(key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(os.path.dirname(p)))], reverse=True)
    return next((x for x in c[:3] + found + c[3:] if x and os.path.exists(x)), None)


def project_dir(p):
    p = os.path.abspath(p)
    if not os.path.exists(os.path.join(p, "shots.py")):
        sys.exit(f"No shots.py in {p}. Create one with: diorama.py new {p}")
    return p


def voice_ready(p):
    return (os.path.exists(os.path.join(p, "som", "tempo.json"))
            and os.path.exists(os.path.join(p, "som", "voz.wav")))


def need_voice(p):
    if not voice_ready(p):
        sys.exit("Voiceover first: this project has no locked voiceover yet.\n"
                 "  Run: diorama.py voice %s <audio file> --lang <code>" % p)


def load_shots(p):
    mod = overlay.load_shots(p)
    shots = getattr(mod, "SHOTS", None)
    if not shots:
        sys.exit("shots.py must define SHOTS = {'A': dict(q=(a, b), build=fn), ...}")
    nq = getattr(mod, "NQ", 0)
    if not nq:
        try:
            import plano
            nq = plano.NQ
        except Exception:
            nq = max(int(v["q"][1]) for v in shots.values()) + 1
    return mod, shots, nq


def parse_items(items, shots, nq):
    """items like ['A:20,60', 'B:150']; empty -> start/middle/end of each shot."""
    out = {}
    if items:
        for it in items:
            if ":" not in it:
                sys.exit("Frame item format: SHOT:frame,frame (e.g. A:20,60 B:150)")
            s, fr = it.split(":", 1)
            if s not in shots:
                sys.exit(f"No shot {s}. Shots: {', '.join(shots)}")
            out.setdefault(s, [])
            out[s] += [int(x) for x in fr.split(",") if x.strip() != ""]
    else:
        for s, v in shots.items():
            a, b = v["q"]
            span = b - a
            out[s] = sorted(set([a + min(10, span // 4), (a + b) // 2, max(a, b - min(10, span // 4))]))
    return {s: sorted(set(v)) for s, v in out.items()}


def run_blender(p, shot, out_dir, spec, esc, samples):
    bl = blender()
    if not bl:
        sys.exit("Blender not found. Run: short.py check")
    cmd = [bl, "-b", "--factory-startup", "-P", os.path.join(DIO, "render_blender.py"), "--",
           p, shot, out_dir, spec, str(esc), str(samples)]
    t0 = time.time()
    proc = sp.Popen(cmd, stdout=sp.PIPE, stderr=sp.STDOUT, text=True, encoding="utf-8",
                    errors="replace", creationflags=LOW)
    tail, done = [], False
    for line in proc.stdout:
        line = line.rstrip("\n")
        if line.startswith("DIORAMA"):
            say("  " + line)
            if line.startswith("DIORAMA_DONE"):
                done = True
        else:
            tail.append(line)
            if len(tail) > 60:
                tail.pop(0)
    rc = proc.wait()
    if rc != 0 or not done:
        sys.exit("Blender failed on shot %s:\n%s" % (shot, "\n".join(tail)[-2500:]))
    return time.time() - t0


def composite(p, source, items, mod):
    tempo = overlay.load_timing(p)
    if not tempo:
        sys.exit("Missing som/tempo.json. Voiceover first: diorama.py voice ...")
    chunks = overlay.build_chunks(tempo)
    labels = getattr(mod, "LABELS", [])
    wm = getattr(mod, "WATERMARK", "")
    for shot, frames in items.items():
        for q in frames:
            src = os.path.join(p, "_" + source, shot, "q%04d.png" % q)
            dst = os.path.join(p, "_" + source, "comp", shot, "q%04d.jpg" % q)
            if not os.path.exists(src):
                sys.exit("Missing rendered frame: " + src)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            overlay.composite_image(src, dst, q, chunks, labels, wm)


def sheet_from(comp_dir_items, out_path, cols=6, tile_w=270):
    ok = overlay.sheet(comp_dir_items, out_path, cols=cols, tile_w=tile_w)
    if not ok:
        sys.exit("No finished frames to show yet.")
    say("sheet:", out_path)


def cmd_new(a):
    d = os.path.abspath(a.project)
    if os.path.exists(d):
        sys.exit(f"{d} already exists. Choose another name.")
    if os.name == "nt":
        if len(d) > 110:
            sys.exit("That path is too long for Windows. Use something like C:\\shorts\\name")
        if not d.isascii():
            sys.exit("That path has non-ASCII characters. Use an ASCII path like C:\\shorts\\name")
    src = os.path.join(SKILL, "templates", "diorama")
    shutil.copytree(src, d)
    say("created:", d)
    say("next: edit roteiro.tsv, then diorama.py voice %s <audio> --lang en" % a.project)


def cmd_voice(a):
    p = project_dir(a.project)
    audio = os.path.abspath(a.items[0]) if a.items else None
    if not audio or not os.path.exists(audio):
        sys.exit("Pass the voiceover audio file: diorama.py voice PROJECT FILE --lang en")
    cmd = [sys.executable, os.path.join(HERE, "short.py"), "voice", p, audio, "--lang", a.lang]
    r = sp.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (r.stdout or "") + (r.stderr or "")
    say(out.rstrip())
    if r.returncode != 0:
        sys.exit("short.py voice failed.")
    m = re.search(r"NQ=(\d+)", out)
    if m:
        nq = int(m.group(1))
        pf = os.path.join(p, "plano.py")
        t = open(pf, encoding="utf-8").read()
        t2 = re.sub(r"(?m)^NQ\s*=.*$", f"NQ = {nq}", t)
        open(pf, "w", encoding="utf-8").write(t2)
        say(f"plano.py NQ = {nq} ({nq / 30:.1f} s)")
    say("voice locked. Next: shot plan, then shots.py + diorama.py proof %s" % a.project)


def cmd_proof(a):
    p = project_dir(a.project)
    need_voice(p)
    mod, shots, nq = load_shots(p)
    items = parse_items(a.items, shots, nq)
    out = os.path.join(p, "_prova")
    for shot, frames in items.items():
        spec = ",".join(str(q) for q in frames)
        run_blender(p, shot, out, spec, 0.5, 20)
    composite(p, "prova", items, mod)
    tiles = [(f"{shot} {q}", os.path.join(out, "comp", shot, "q%04d.jpg" % q))
             for shot, frames in items.items() for q in frames]
    sheet_from(tiles, os.path.join(p, "prova.jpg"), cols=3, tile_w=360)
    say("Open prova.jpg and check it against references/styles/diorama.md before continuing.")


def _render_all(p, source, mod, shots, nq, esc, samples, step, redo):
    out = os.path.join(p, "_" + source)
    for c in redo:
        if c not in shots:
            sys.exit(f"No shot {c}. Shots: {', '.join(shots)}")
        for d in (os.path.join(out, c), os.path.join(out, "comp", c)):
            shutil.rmtree(d, ignore_errors=True)
    total_t = time.time()
    rendered = {}
    for shot, v in shots.items():
        a, b = v["q"]
        if step > 1:
            frames = sorted(set([a] + [q for q in range(a, b + 1) if q % step == 0]))
            spec = ",".join(str(q) for q in frames)
        else:
            frames = list(range(a, b + 1))
            spec = f"{a}-{b}"
        say(f"shot {shot}: frames {a}-{b} ({(b - a + 1) / 30:.1f} s), quality {'draft' if step > 1 else 'final'}")
        run_blender(p, shot, out, spec, esc, samples)
        rendered[shot] = frames
    items = {s: fr for s, fr in rendered.items()}
    say("compositing 2D overlay...")
    composite(p, source, items, mod)
    return rendered


def assemble(p, source, nq, rendered, step):
    name = os.path.basename(p)
    out_mp4 = os.path.join(p, name + ("-draft" if source == "draft" else "") + ".mp4")
    audio = os.path.join(p, "som", "mix.wav")
    if not os.path.exists(audio):
        voz = os.path.join(p, "som", "voz.wav")
        if not os.path.exists(voz):
            sys.exit("No voiceover audio (som/voz.wav). Voiceover first.")
        audio = os.path.join(p, "som", "voz_norm.wav")
        af = "loudnorm=I=-14:TP=-1.5:LRA=11"
        r = sp.run(["ffmpeg", "-hide_banner", "-nostats", "-i", voz, "-af", af + ":print_format=json",
                    "-f", "null", "-"], capture_output=True, text=True)
        m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr or "", re.S)
        if m:
            try:
                d = json.loads(m.group(0))
                af = ("loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:"
                      "measured_thresh=%s:offset=%s:linear=true" %
                      (d.get("input_i"), d.get("input_tp"), d.get("input_lra"),
                       d.get("input_thresh"), d.get("target_offset")))
            except Exception:
                pass
        r = sp.run(["ffmpeg", "-y", "-loglevel", "error", "-i", voz,
                    "-af", af, "-ar", "48000", "-ac", "2", audio],
                   capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit("Could not normalise the voice:\n" + (r.stderr or "")[-800:])
    # global frame -> shot
    frame_shot = {}
    for shot, v in rendered.items():
        for q in v:
            frame_shot[q] = shot
    # nearest rendered frame per global q
    first = None
    comp = os.path.join(p, "_" + source, "comp")
    draft = source == "draft"
    w, h = (540, 960) if draft else (1080, 1920)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{w}x{h}", "-r", "30", "-i", "-", "-i", audio,
           "-af", "apad",
           "-c:v", "libx264", "-preset", "medium", "-crf", "23" if draft else "18",
           "-pix_fmt", "yuv420p", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
           "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "256k", "-shortest",
           "-movflags", "+faststart", out_mp4]
    proc = sp.Popen(cmd, stdin=sp.PIPE)
    try:
        import numpy as np
        from PIL import Image
        shots_sorted = list(rendered.keys())
        ranges = [(shots_sorted[i], rendered[shots_sorted[i]][0], rendered[shots_sorted[i]][-1])
                  for i in range(len(shots_sorted))]
        try:
            for q in range(nq):
                shot = None
                for s, a, b in ranges:
                    if a <= q <= b:
                        shot = s
                        break
                if shot is None:
                    shot = ranges[-1][0] if q > ranges[-1][2] else ranges[0][0]
                lst = rendered[shot]
                i = bisect.bisect_right(lst, q) - 1
                if i < 0:
                    i = 0
                rq = lst[i]
                fn = os.path.join(comp, shot, "q%04d.jpg" % rq)
                im = Image.open(fn).convert("RGB")
                if im.size != (w, h):
                    im = im.resize((w, h), Image.Resampling.LANCZOS)
                proc.stdin.write(np.asarray(im, dtype=np.uint8).tobytes())
        except BrokenPipeError:
            pass
    finally:
        try:
            proc.stdin.close()
        except Exception:
            pass
    rc = proc.wait()
    if rc != 0:
        sys.exit("ffmpeg failed while writing " + out_mp4)
    say("film:", out_mp4, f"({os.path.getsize(out_mp4) / 1e6:.1f} MB)")


def cmd_draft(a):
    p = project_dir(a.project)
    need_voice(p)
    mod, shots, nq = load_shots(p)
    rendered = _render_all(p, "draft", mod, shots, nq, 0.5, 16, 3, [])
    assemble(p, "draft", nq, rendered, 3)
    say("Next: diorama.py sheet %s --from draft" % a.project)


def cmd_final(a):
    p = project_dir(a.project)
    need_voice(p)
    mod, shots, nq = load_shots(p)
    redo = [x for x in (a.redo or "").split(",") if x]
    rendered = _render_all(p, "final", mod, shots, nq, 1.0, 32, 1, redo)
    assemble(p, "final", nq, rendered, 1)


def cmd_sheet(a):
    p = project_dir(a.project)
    mod, shots, nq = load_shots(p)
    source = a.source or "final"
    items = parse_items(a.items, shots, nq)
    tiles = [(f"{shot} {q}", os.path.join(p, "_" + source, "comp", shot, "q%04d.jpg" % q))
             for shot, frames in items.items() for q in frames]
    sheet_from(tiles, os.path.join(p, f"sheet-{source}.jpg"), cols=6, tile_w=270)


def cmd_qa(a):
    import cv2, numpy as np
    p = project_dir(a.project)
    mod, shots, nq = load_shots(p)
    f = os.path.join(p, os.path.basename(p) + ".mp4")
    if not os.path.exists(f):
        sys.exit("No finished film yet: " + f)
    J = json.loads(sp.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", f],
                          capture_output=True, text=True, encoding="utf-8").stdout)["streams"]
    v = next(s for s in J if s["codec_type"] == "video")
    c = cv2.VideoCapture(f)
    tmp = None
    if not c.isOpened():
        tmp = os.path.join(__import__("tempfile").gettempdir(), f"diorama-qa-{os.getpid()}.mp4")
        shutil.copyfile(f, tmp)
        c = cv2.VideoCapture(tmp)
    if not c.isOpened():
        sys.exit("Could not open the film with OpenCV: " + f)
    F = []
    while True:
        ok, im = c.read()
        if not ok:
            break
        F.append(cv2.resize(im, (54, 96), interpolation=cv2.INTER_AREA).astype(np.float32))
    c.release()
    if tmp and os.path.exists(tmp):
        os.remove(tmp)
    bad = []
    n = len(F)
    d = lambda i, j: float(np.abs(F[i] - F[j]).mean())
    say(f"size {v['width']}x{v['height']}, {n} frames, {n / 30:.2f} s (expected {nq} frames)")
    if (v["width"], v["height"]) != (1080, 1920):
        bad.append("wrong size")
    if n != nq:
        bad.append(f"expected {nq} frames")
    black = [i for i in range(n) if F[i].mean() < 8]
    still = [i for i in range(1, n) if d(i, i - 1) == 0]
    spikes = [i for i in range(1, n - 1) if (m := min(d(i, i - 1), d(i, i + 1))) > 3 and m > 1.6 * d(i - 1, i + 1)]
    if black:
        bad.append(f"black frames {black[:10]}")
    if still:
        bad.append(f"frozen frames {still[:10]}")
    if spikes:
        say("one-frame jumps to look at (normal on cuts):", spikes[:12])
    if any(s["codec_type"] == "audio" for s in J):
        e = sp.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "ebur128=peak=true",
                    "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr.split("Summary:")[-1]
        I, P = (float((re.search(k, e) or [0, "nan"])[1]) for k in (r"I:\s+(-?[\d.]+)", r"Peak:\s+(-?[\d.]+)"))
        say(f"loudness {I} LUFS, peak {P} dB")
        if not -16 <= I <= -12.5:
            bad.append("loudness is far from -14 LUFS")
        if P > -.5:
            bad.append("peak too high")
    else:
        bad.append("no sound")
    say("PASS" if not bad else "LOOK AT: " + "; ".join(bad))
    return 1 if bad else 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices="new voice proof draft final sheet qa".split())
    p.add_argument("project", nargs="?")
    p.add_argument("items", nargs="*")
    p.add_argument("--lang", default="en")
    p.add_argument("--from", dest="source")
    p.add_argument("--redo")
    a = p.parse_args()
    if len(sys.argv) == 1:
        p.print_help()
        return 0
    if not a.project:
        p.error("which project folder?")
    return {
        "new": cmd_new, "voice": cmd_voice, "proof": cmd_proof, "draft": cmd_draft,
        "final": cmd_final, "sheet": cmd_sheet, "qa": cmd_qa,
    }[a.cmd](a) or 0


if __name__ == "__main__":
    sys.exit(main())
