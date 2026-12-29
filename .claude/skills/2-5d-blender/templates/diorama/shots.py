# shots.py — storyboard for this project (style: diorama, 30 fps).
#
# This starter file is a worked example: two shots that show a lake with two
# water layers (A) and the beaker/coffee analogue (B). Replace the sets and the
# text with your story; keep the structure.
#
# How it runs:
#   - inside Blender (render_blender.py) each shot's build() builds a fresh 3D
#     scene with diorama_lib and keys the camera; frames come from SHOTS[shot]['q']
#   - in plain Python (overlay.py) this module supplies LABELS, WATERMARK and NQ
#   - timing comes from the LOCKED voiceover: som/tempo.json from
#     `diorama.py voice PROJECT audio --lang xx`. Never animate to guessed times.
import json, math, os, sys

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import plano
import diorama_lib as D

FPS = 30
NQ = getattr(plano, "NQ", 0) or 90          # set by: diorama.py voice ...
TIMING = {}
_tp = os.path.join(H, "som", "tempo.json")
if os.path.exists(_tp):
    TIMING = json.load(open(_tp, encoding="utf-8"))


def wf(sentence=0, word=0, default=0):
    """Frame where a word starts, from the locked voiceover (or default)."""
    try:
        return int(round(TIMING["palavras"][sentence][word][1] * FPS))
    except Exception:
        return default


def sent_q0(i, default=0):
    """First frame of sentence i, from the locked voiceover (or default)."""
    try:
        return int(round(TIMING["falas"][i][0] * FPS))
    except Exception:
        return default


# Shot change at sentence 2 when the voiceover exists, else at the middle.
CUT = (sent_q0(1, max(20, NQ // 2)) - 2) if len(TIMING.get("falas", [])) > 1 else max(20, NQ // 2)
CUT = max(15, min(CUT, NQ - 15))

WATERMARK = ""     # e.g. "@yourhandle" (bottom centre) or ""

# 2D labels drawn after the 3D render. Coordinates are 1080x1920 design pixels.
# keys: text, sub (optional small text), color (cyan|yellow|white|#hex),
#       q0, q1 (frames, inclusive start, exclusive end), xy=(x, y) centre,
#       line_to=(x, y) optional leader line and dot, size optional.
# Frame helpers for labels and animation: use sentence starts from the locked voiceover.
S2 = sent_q0(1, CUT + 4)
S3 = sent_q0(2, CUT + 62) if len(TIMING.get("falas", [])) > 2 else CUT + 62

LABELS = [
    dict(text="two layers", sub="one lake", color="cyan", q0=4, q1=max(10, CUT - 4),
         xy=(540, 1600), line_to=(540, 885)),
    dict(text="fresh water", sub="floats", color="cyan", q0=S2 + 2, q1=max(S2 + 20, S3 - 8),
         xy=(540, 1560), line_to=(540, 690)),
    dict(text="salt water", sub="sinks", color="yellow", q0=S3 + 2, q1=max(S3 + 20, NQ - 2),
         xy=(540, 1630), line_to=(540, 885)),
]


# ---------------------------------------------------------------- shot A
def build_a():
    # A cutaway basin diorama: hills around a lake, two water layers, a floating
    # fresh-water slab above the basin, trees, and a slow push-in camera.
    D.daylight()
    tmat = D.terrain_material("terrain_mat", [
        (0.04, (0.07, 0.27, 0.42)),    # lake bed
        (0.24, D.SAND),                # shore
        (0.38, D.GRASS),               # grass
        (0.92, D.GRASS),               # grass hills
        (1.00, D.ROCK),                # rocky peaks only
    ], zmin=-0.62, zmax=1.2)

    def h(x, y):
        r = math.hypot(x * 0.95, y * 1.15)
        rim = max(0.0, min(1.0, (r - 1.05) / 1.5))
        bump = (math.sin(x * 1.9 + 0.4) + math.cos(y * 1.4 - 0.3)
                + math.sin((x + y) * 2.3)) * 0.08 * rim
        lake = max(0.0, 1.0 - (r / 1.12) ** 2)
        return (rim ** 1.3) * 0.78 + bump - 0.62 * lake

    D.terrain_block("terrain", w=6.8, d=6.8, res=120, height=h, z_bottom=-1.15,
                    mat=tmat, base_mat=D.material("base_mat", D.BASE, 0.85))
    # deep (salt) layer and top (fresh) layer inside the basin (round, like the pond)
    D.add_cyl("lake_deep", radius=1.42, depth=0.26, loc=(0, 0, -0.30),
              mat=D.material("deep_w", D.WATER_DEEP, roughness=0.2, emission=0.02), verts=48, bevel=0.08)
    D.add_cyl("lake_top", radius=1.42, depth=0.12, loc=(0, 0, -0.08),
              mat=D.material("top_w", D.WATER_TOP, roughness=0.18, emission=0.04), verts=48, bevel=0.05)
    # the fresh-water volume hovering above the basin (cutaway diagram), same footprint
    slab = D.add_cyl("slab", radius=1.18, depth=0.30, loc=(0, 0, 1.42),
                     mat=D.material("slab_w", D.WATER_TOP, roughness=0.16, emission=0.06),
                     verts=48, bevel=0.12)
    D.bob(slab, amp=0.09, period=52, q0=0, q1=CUT - 1)   # gentle float (alive layer)
    # trees on the rim
    for i in range(18):
        ang = (i * 37.1) % 6.283
        rr = 2.05 + ((i * 53) % 100) / 100.0 * 0.85
        x, y = math.cos(ang) * rr, math.sin(ang) * rr
        D.tree("tree%d" % i, (x, y, h(x, y)), scale=0.85 + (i % 3) * 0.10)
    # slow orbit around the diorama (continuous camera move, rich parallax)
    D.orbit_camera(0, CUT - 1, center=(0, 0, 0), radius=14.8, angle0=30, angle1=38,
                   height0=9.0, height1=8.1, target=(0, 0, 0.5),
                   lens0=50, lens1=52, steps=4)


# ---------------------------------------------------------------- shot B
def build_b():
    # Beaker analogy: salt water at the bottom, fresh water on top, bubbles rising.
    D.daylight()
    D.add_box("pedestal", (3.0, 3.0, 0.5), (0, 0, 0.05),
              D.material("pedestal_mat", D.BASE, 0.85), bevel=0.12)
    D.stacked_layers("beaker", radius=0.92, height=2.0,
                     layers=[(D.WATER_DEEP, 0.5), (D.WATER_TOP, 0.5)], loc=(0, 0, 1.30))
    white = D.material("glass_tick", (0.95, 0.98, 1.0), roughness=0.3, emission=0.1)
    for i, zt in enumerate((0.75, 1.10, 1.45)):
        D.add_box("tick%d" % i, (0.12, 0.02, 0.035), (0, -0.93, zt), mat=white, bevel=0.0)
    bub = D.bubbles("bub", origin=(0, 0, 1.40), n=8, radius=0.045, spread=0.32, rise=0.30,
                    q0=CUT, q1=NQ - 1)
    D.orbit_camera(CUT, NQ - 1, center=(0, 0, 0), radius=7.6, angle0=42, angle1=34,
                   height0=3.05, height1=2.75, target=(0, 0, 0.2),
                   lens0=48, lens1=50, steps=4)


SHOTS = {
    "A": dict(q=(0, CUT - 1), build=build_a),
    "B": dict(q=(CUT, NQ - 1), build=build_b),
}
