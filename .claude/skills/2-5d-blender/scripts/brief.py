#!/usr/bin/env python3
"""brief.py: create and check the intake BRIEF.md of a 2.5D project.

  template PROJECT [--force]   write PROJECT/BRIEF.md from the intake template
  check PROJECT                verify the critical answers were filled (exit 1 if not)
  list                         print the critical fields

Run it after "short.py new PROJECT" has created the project folder.
"""
import argparse, datetime, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "templates", "brief.md")

CRITICAL = [
    ("style", "historias or diorama (references/styles/catalog.md)"),
    ("platform", "where it runs (TikTok / Reels / Shorts / client)"),
    ("length", "target duration and word budget"),
    ("language", "language of voice and captions"),
    ("audience", "who watches and what they should feel"),
    ("story_source", "given by user or find one"),
    ("tone", "tone of the story"),
    ("voiceover", "how the voiceover is produced and locked before any scene code"),
    ("voice", "who speaks / ElevenLabs voice id"),
    ("machine", "OS, chip and RAM"),
    ("approvals", "where the agent must stop"),
    ("delivery", "where the files go"),
    ("word_budget", "derived: max words"),
    ("scene_count", "derived: number of scenes"),
]


def fields(path):
    found = {}
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^\s*-\s*([a-z_]+):\s*(.*)$", line)
        if m:
            found[m.group(1)] = m.group(2).strip()
    return found


def filled(value):
    v = (value or "").strip()
    return bool(v) and not v.startswith("_pending_")


def template(a):
    proj = os.path.abspath(a.project)
    if not os.path.isdir(proj):
        sys.exit(f"No project folder {proj}. Create it first: short.py new {a.project}")
    out = os.path.join(proj, "BRIEF.md")
    if os.path.exists(out) and not a.force:
        sys.exit(f"{out} already exists. Use --force to replace it.")
    text = open(TEMPLATE, encoding="utf-8").read()
    text = text.replace("{{PROJECT}}", os.path.basename(proj)).replace(
        "{{DATE}}", datetime.date.today().isoformat())
    open(out, "w", encoding="utf-8").write(text)
    print("brief:", out)
    print("fill every _pending_ field (stage 0 answers + derived production spec), then run: brief.py check", a.project)


def check(a):
    path = os.path.join(os.path.abspath(a.project), "BRIEF.md")
    if not os.path.exists(path):
        sys.exit(f"No BRIEF.md in {a.project}. Run: brief.py template {a.project}")
    f = fields(path)
    missing = [(k, why) for k, why in CRITICAL if not filled(f.get(k))]
    pending = sorted(k for k, v in f.items() if not filled(v) and k not in dict(CRITICAL))
    print(f"brief: {path}")
    print(f"critical fields: {len(CRITICAL) - len(missing)}/{len(CRITICAL)} filled")
    if pending:
        print("optional fields still pending (fill when they matter):", ", ".join(pending))
    if missing:
        print("\nMISSING — the brief must pass before the story is written:")
        for k, why in missing:
            print(f"  - {k}: {why}")
        return 1
    print("\nBRIEF OK — stage 0 complete. You may move to the story.")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["template", "check", "list"])
    p.add_argument("project", nargs="?")
    p.add_argument("--force", action="store_true")
    a = p.parse_args()
    if a.cmd == "list":
        for k, why in CRITICAL:
            print(f"{k:14s} {why}")
        return 0
    if not a.project:
        p.error("which project folder?")
    return template(a) if a.cmd == "template" else check(a)


if __name__ == "__main__":
    sys.exit(main())
