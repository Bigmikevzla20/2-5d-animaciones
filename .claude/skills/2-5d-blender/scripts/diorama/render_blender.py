#!/usr/bin/env python3
"""Blender entry point for the diorama style (run by diorama.py, not directly).

  blender -b --factory-startup -P render_blender.py -- PROJECT SHOT OUT_DIR FRAMES ESC SAMPLES

Builds one shot from PROJECT/shots.py and renders the requested frames to
OUT_DIR/SHOT/q####.png. Existing frames are skipped, so it resumes after a crash.
FRAMES looks like "0-140" or "0-140:3" or "20,60,150".
"""
import os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))


def parse_frames(spec):
    out = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        step = 1
        if ":" in part:
            part, st = part.split(":", 1)
            step = int(st)
        if "-" in part:
            a, b = part.split("-", 1)
            out += list(range(int(a), int(b) + 1, step))
        else:
            out.append(int(part))
    return out


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    project, shot, out_dir, spec, esc, samples = (
        args[0], args[1], args[2], args[3], float(args[4]), int(args[5]))
    sys.path.insert(0, HERE)
    sys.path.insert(0, os.path.abspath(project))
    import diorama_lib as L
    import shots
    import bpy

    if shot not in getattr(shots, "SHOTS", {}):
        sys.exit("Unknown shot %s. Shots: %s" % (shot, ", ".join(getattr(shots, "SHOTS", {}))))
    L.reset()
    L.render_settings(res=esc, samples=samples)
    shots.SHOTS[shot]["build"]()
    sc = bpy.context.scene
    if sc.camera is None:
        sys.exit("Shot %s did not call key_camera(...); the scene has no camera." % shot)

    qs = parse_frames(spec)
    out = os.path.join(out_dir, shot)
    os.makedirs(out, exist_ok=True)
    done = skipped = 0
    t0 = time.time()
    for q in qs:
        fn = os.path.join(out, "q%04d.png" % q)
        if os.path.exists(fn) and os.path.getsize(fn) > 2000:
            skipped += 1
            continue
        sc.frame_set(q)
        sc.render.filepath = fn
        bpy.ops.render.render(write_still=True)
        done += 1
        if done % 10 == 0 or done == 1:
            print("DIORAMA %s q%d %.1fs" % (shot, q, time.time() - t0), flush=True)
    print("DIORAMA_DONE %s rendered=%d skipped=%d total=%d time=%.1fs"
          % (shot, done, skipped, len(qs), time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
