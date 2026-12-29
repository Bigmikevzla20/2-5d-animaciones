"""diorama_lib.py: code-built 3D diorama helpers (2.5D Animaciones, style "diorama").

Used inside Blender (bpy) by shots.py / render_blender.py and imported safely
outside Blender (overlay.py) for the palette constants. Coordinates are meters;
x = right, y = away from camera, z = up. 30 fps. Design space is 1080x1920.

Style: clean low-poly / toy 3D diorama, saturated tropical palette, soft daylight,
no 2D avatars or stickman characters.
"""
import math, os

try:  # Blender only
    import bpy, bmesh
    from mathutils import Vector, Matrix
except Exception:  # importing from overlay.py in plain Python
    bpy = None
    bmesh = None
    Vector = None
    Matrix = None

FPS = 30
W, H = 1080, 1920

# Palette (override per shot if the brief asks for another mood)
SKY = (0.40, 0.68, 0.93)
WATER_TOP = (0.00, 0.60, 0.84)
WATER_DEEP = (0.01, 0.14, 0.42)
SAND = (0.82, 0.68, 0.40)
GRASS = (0.15, 0.50, 0.14)
ROCK = (0.46, 0.42, 0.36)
BASE = (0.80, 0.64, 0.38)
TRUNK = (0.30, 0.18, 0.09)
LEAF = (0.12, 0.48, 0.15)
SUN_COLOR = (1.0, 0.96, 0.88)

# 2D overlay colours (hex strings used by overlay.py)
CYAN = "#5CE1E6"
YELLOW = "#FFC857"

_MATS = {}


def _rgb(c):
    """Accepts (r,g,b) in 0..1 or '#RRGGBB'."""
    if isinstance(c, str):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return tuple(float(x) for x in c)


def _sc():
    return bpy.context.scene


def _link(o):
    _sc().collection.objects.link(o)
    return o


def reset():
    """Empty scene, fresh material cache. Call first in every shot build."""
    _MATS.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = _sc()
    sc.render.fps = FPS
    sc.render.fps_base = 1.0
    return sc


def render_settings(res=1.0, samples=24):
    """EEVEE, vertical 1080x1920 times res, 30 fps, Standard colour management."""
    sc = _sc()
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = int(round(W * res))
    sc.render.resolution_y = int(round(H * res))
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.render.fps_base = 1.0
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.compression = 20
    try:
        sc.eevee.taa_render_samples = int(samples)
        sc.eevee.use_shadows = True
        sc.eevee.use_raytracing = False
    except Exception:
        pass
    try:
        sc.view_settings.view_transform = 'Standard'
        sc.view_settings.look = 'None'
        sc.view_settings.exposure = 0.0
        sc.view_settings.gamma = 1.0
    except Exception:
        pass
    return sc


def sky(color=SKY, strength=0.65):
    """Flat sky background (world colour)."""
    sc = _sc()
    w = bpy.data.worlds.new("Sky")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        c = _rgb(color)
        bg.inputs[0].default_value = (*c, 1.0)
        bg.inputs[1].default_value = strength
    sc.world = w
    return w


def sunlight(energy=2.4, rot=(52, 8, -38), angle=3.0, color=SUN_COLOR):
    """One warm key sun. `rot` is Euler degrees (tilt X, roll Y, yaw Z)."""
    d = bpy.data.lights.new("Sun", 'SUN')
    d.energy = energy
    d.angle = math.radians(angle)
    d.color = _rgb(color)
    o = bpy.data.objects.new("Sun", d)
    _link(o)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    return o


def area_fill(energy=60.0, loc=(-3, -6, 4), size=6.0, color=(0.75, 0.88, 1.0), target=(0, 0, 0.5)):
    """Soft cool fill light aimed at the set (keeps shadows readable)."""
    d = bpy.data.lights.new("Fill", 'AREA')
    d.energy = energy
    d.size = size
    d.color = _rgb(color)
    o = bpy.data.objects.new("Fill", d)
    _link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def daylight(sky_color=SKY, sky_strength=0.65, sun_energy=2.4, sun_rot=(52, 8, -38),
             fill=60.0, sun_color=SUN_COLOR):
    """Standard diorama lighting: blue sky + warm sun + soft cool fill."""
    sky(sky_color, sky_strength)
    sunlight(sun_energy, sun_rot, color=sun_color)
    if fill:
        area_fill(fill)


def material(name, color, roughness=0.6, metallic=0.0, alpha=1.0, emission=0.0,
             emission_color=None):
    """Principled material, cached by its parameters so repeated props share it."""
    key = (name, tuple(_rgb(color)), roughness, metallic, alpha, emission,
           tuple(_rgb(emission_color or color)))
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    c = _rgb(color)
    b.inputs["Base Color"].default_value = (*c, 1.0)
    b.inputs["Roughness"].default_value = roughness
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Alpha"].default_value = alpha
    if emission > 0:
        ec = _rgb(emission_color or color)
        b.inputs["Emission Color"].default_value = (*ec, 1.0)
        b.inputs["Emission Strength"].default_value = emission
    if alpha < 1.0:
        try:
            m.surface_render_method = 'DITHERED'
            m.use_transparent_shadow = True
        except Exception:
            pass
    _MATS[key] = m
    return m


def terrain_material(name, stops, zmin=-0.6, zmax=1.2, roughness=0.9):
    """Height-banded material: stops = [(pos 0..1, colour), ...] bottom to top.

    Uses object-space Z through a ColorRamp, so the sand/grass/rock bands follow
    the terrain contours smoothly instead of the mesh grid.
    """
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    tc = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    mr = nodes.new("ShaderNodeMapRange")
    mr.inputs[1].default_value = zmin
    mr.inputs[2].default_value = zmax
    ramp = nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = 'EASE'
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = (*_rgb(stops[0][1]), 1.0)
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = (*_rgb(stops[-1][1]), 1.0)
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = (*_rgb(col), 1.0)
    links.new(tc.outputs["Object"], sep.inputs[0])
    links.new(sep.outputs["Z"], mr.inputs[0])
    links.new(mr.outputs[0], ramp.inputs[0])
    links.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    return m


def _mesh_scale(o, size):
    if Matrix is not None:
        o.data.transform(Matrix.Diagonal((size[0], size[1], size[2], 1.0)))


def add_box(name, size=(1, 1, 1), loc=(0, 0, 0), mat=None, bevel=0.06, rot=(0, 0, 0), smooth=True):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.object
    o.name = name
    _mesh_scale(o, size)
    if rot != (0, 0, 0):
        o.rotation_euler = tuple(math.radians(a) for a in rot)
    if bevel and bevel > 0:
        mod = o.modifiers.new("bevel", 'BEVEL')
        mod.width = bevel
        mod.segments = 3
        for p in o.data.polygons:
            p.use_smooth = smooth
    if mat:
        o.data.materials.append(mat)
    return o


def add_cyl(name, radius=1.0, depth=1.0, loc=(0, 0, 0), mat=None, verts=32, bevel=0.0,
            rot=(0, 0, 0), smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc, vertices=verts)
    o = bpy.context.object
    o.name = name
    if rot != (0, 0, 0):
        o.rotation_euler = tuple(math.radians(a) for a in rot)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    if bevel and bevel > 0:
        mod = o.modifiers.new("bevel", 'BEVEL')
        mod.width = bevel
        mod.segments = 2
    if mat:
        o.data.materials.append(mat)
    return o


def add_sphere(name, radius=1.0, loc=(0, 0, 0), mat=None, segments=24, rings=16, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=radius, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    for p in o.data.polygons:
        p.use_smooth = True
    if mat:
        o.data.materials.append(mat)
    return o


def add_ico(name, radius=1.0, loc=(0, 0, 0), mat=None, subdiv=2, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=radius, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    for p in o.data.polygons:
        p.use_smooth = True
    if mat:
        o.data.materials.append(mat)
    return o


def add_cone(name, radius=1.0, depth=1.0, loc=(0, 0, 0), mat=None, verts=24, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(radius1=radius, radius2=0.0, depth=depth, location=loc, vertices=verts)
    o = bpy.context.object
    o.name = name
    if rot != (0, 0, 0):
        o.rotation_euler = tuple(math.radians(a) for a in rot)
    for p in o.data.polygons:
        p.use_smooth = True
    if mat:
        o.data.materials.append(mat)
    return o


def terrain(name, w=6.8, d=6.8, res=120, height=None, mat=None, loc=(0, 0, 0), smooth=True):
    """Grid mesh displaced by height(x, y). `res` = segments per side."""
    mesh = bpy.data.meshes.new(name + "_mesh")
    obj = bpy.data.objects.new(name, mesh)
    _link(obj)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=res, y_segments=res, size=0.5)
    for v in bm.verts:
        x, y = v.co.x * w, v.co.y * d
        v.co = (x, y, height(x, y) if height else 0.0)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = smooth
    if mat:
        mesh.materials.append(mat)
    obj.location = loc
    return obj


def terrain_block(name, w=6.8, d=6.8, res=120, height=None, z_bottom=-1.15, mat=None,
                  base_mat=None, loc=(0, 0, 0)):
    """Closed cutaway block: terrain top grid + solid skirt walls down to z_bottom.

    Gives the diorama a clean soil cross-section edge instead of a floating sheet.
    mat = top surface material (height bands), base_mat = skirt/soil colour.
    """
    xs = [-w / 2.0 + w * i / res for i in range(res + 1)]
    ys = [-d / 2.0 + d * j / res for j in range(res + 1)]
    bm = bmesh.new()
    top = [[bm.verts.new((x, y, height(x, y) if height else 0.0)) for x in xs] for y in ys]
    for j in range(res):
        for i in range(res):
            f = bm.faces.new((top[j][i], top[j][i + 1], top[j + 1][i + 1], top[j + 1][i]))
            f.material_index = 0
            f.smooth = True
    loop = ([(i, 0) for i in range(res)] + [(res, j) for j in range(res)]
            + [(i, res) for i in range(res, 0, -1)] + [(0, j) for j in range(res, 0, -1)])
    bot = {}
    for (i, j) in loop:
        bot[(i, j)] = bm.verts.new((xs[i], ys[j], z_bottom))
    for k in range(len(loop)):
        ai, aj = loop[k]
        bi, bj = loop[(k + 1) % len(loop)]
        f = bm.faces.new((top[aj][ai], top[bj][bi], bot[(bi, bj)], bot[(ai, aj)]))
        f.material_index = 1
        f.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(mesh)
    bm.free()
    if mat:
        mesh.materials.append(mat)
    if base_mat:
        mesh.materials.append(base_mat)
    obj = bpy.data.objects.new(name, mesh)
    _link(obj)
    obj.location = loc
    return obj


def water_slab(name, size=(2.5, 2.5, 0.3), loc=(0, 0, 1.5), color=WATER_TOP, alpha=0.96,
               bevel=0.16, emission=0.03):
    """Glossy rounded water volume (floating layer, lake surface, river block)."""
    m = material(name + "_mat", color, roughness=0.16, alpha=alpha, emission=emission)
    return add_box(name, size=size, loc=loc, mat=m, bevel=bevel)


def stacked_layers(name, radius=0.8, height=2.0, layers=None, loc=(0, 0, 0), glass=True):
    """Cylinder with stacked coloured liquids (beaker / coffee-glass analogy).

    layers = [(color, fraction[, alpha]), ...] from bottom to top. Alpha < 1
    makes a translucent liquid so submerged objects read through it.
    Returns the layer objects.
    """
    if layers is None:
        layers = [(WATER_DEEP, 0.5), (WATER_TOP, 0.5)]
    objs = []
    inner_h = height * 0.92
    z = loc[2] - height / 2.0 + 0.03
    for i, entry in enumerate(layers):
        if len(entry) == 3:
            col, frac, alpha = entry
        else:
            col, frac = entry
            alpha = 1.0
        h = inner_h * frac
        m = material(f"{name}_l{i}", col, roughness=0.2, emission=0.02, alpha=alpha)
        objs.append(add_cyl(f"{name}_l{i}", radius=radius * 0.93, depth=h * 0.97,
                            loc=(loc[0], loc[1], z + h / 2.0), mat=m, verts=40, bevel=0.02))
        z += h
    if glass:
        gm = material(name + "_glass", (0.88, 0.96, 1.0), roughness=0.05, alpha=0.24)
        try:
            gm.surface_render_method = 'BLENDED'
        except Exception:
            pass
        # open glass wall: thin cylinder shell without caps, plus a solid rim ring and a bottom disc
        bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=height, location=loc, vertices=48,
                                            end_fill_type='NOTHING')
        g = bpy.context.object
        g.name = name + "_glass"
        for p in g.data.polygons:
            p.use_smooth = True
        g.data.materials.append(gm)
        objs.append(g)
        rim = material(name + "_rim", (0.92, 0.98, 1.0), roughness=0.15)
        bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=0.035,
                                         major_segments=48, minor_segments=12,
                                         location=(loc[0], loc[1], loc[2] + height / 2.0))
        r = bpy.context.object
        r.name = name + "_rim"
        for p in r.data.polygons:
            p.use_smooth = True
        r.data.materials.append(rim)
        objs.append(r)
        bottom = add_cyl(name + "_bottom", radius=radius, depth=0.06,
                         loc=(loc[0], loc[1], loc[2] - height / 2.0 + 0.03), mat=gm, verts=48)
        objs.append(bottom)
    return objs


def tree(name, loc=(0, 0, 0), scale=1.0, leaf=LEAF, trunk=TRUNK):
    """Low-poly tree: cylinder trunk + ico crown."""
    x, y, z = loc
    tm = material("trunk_mat", trunk, roughness=0.9)
    lm = material("leaf_mat", leaf, roughness=0.75)
    add_cyl(name + "_t", radius=0.055 * scale, depth=0.34 * scale,
            loc=(x, y, z + 0.17 * scale), mat=tm, verts=8)
    return add_ico(name + "_c", radius=0.27 * scale, loc=(x, y, z + 0.52 * scale),
                   mat=lm, subdiv=2, scale=(1, 1, 1.18))


def fish(name, loc=(0, 0, 0), scale=1.0, color=(0.95, 0.52, 0.16), facing=1):
    """Stylised toy fish. Returns a root Empty to move/rotate the whole fish."""
    root = bpy.data.objects.new(name, None)
    _link(root)
    root.location = loc
    root.rotation_euler = (0, 0, 0 if facing >= 0 else math.pi)
    body_m = material(name + "_body", color, roughness=0.55)
    tail_m = material(name + "_tail", tuple(c * 0.85 for c in _rgb(color)), roughness=0.55)
    white = material("fish_white", (1, 1, 1), roughness=0.6)
    black = material("fish_black", (0.02, 0.02, 0.02), roughness=0.5)
    b = add_sphere(name + "_b", radius=0.5 * scale, loc=(0, 0, 0), mat=body_m,
                   segments=20, rings=12, scale=(1.5, 0.55, 0.85))
    b.parent = root
    t = add_cone(name + "_t", radius=0.24 * scale, depth=0.38 * scale,
                 loc=(-0.82 * scale, 0, 0), mat=tail_m, rot=(0, -90, 0), verts=16)
    t.parent = root
    for side in (-1, 1):
        e = add_sphere(name + "_e" + ("L" if side < 0 else "R"), radius=0.075 * scale,
                       loc=(0.46 * scale, side * 0.20 * scale, 0.09 * scale), mat=white,
                       segments=12, rings=8)
        e.parent = root
        p = add_sphere(name + "_p" + ("L" if side < 0 else "R"), radius=0.04 * scale,
                       loc=(0.52 * scale, side * 0.24 * scale, 0.10 * scale), mat=black,
                       segments=10, rings=6)
        p.parent = root
    return root


def empty(name, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    _link(o)
    o.location = loc
    return o


def key_camera(keys, name="Cam"):
    """Camera keys: [(frame, (x,y,z), (tx,ty,tz), lens), ...].

    Creates the camera and sets the scene camera. Uses quaternion rotation with
    continuity between keys so pans never flip.
    """
    cam = bpy.data.objects.get(name)
    if cam is None:
        cd = bpy.data.cameras.new(name)
        cd.sensor_fit = 'HORIZONTAL'
        cd.sensor_width = 36.0
        cd.clip_start = 0.05
        cd.clip_end = 500.0
        cam = bpy.data.objects.new(name, cd)
        _link(cam)
    cam.rotation_mode = 'QUATERNION'
    _sc().camera = cam
    ant = None
    for key in keys:
        q, pos, target, lens = key[:4]
        p = Vector(pos)
        d = Vector(target) - p
        qt = d.to_track_quat('-Z', 'Y')
        if ant is not None and ant.dot(qt) < 0:
            qt = -qt
        ant = qt.copy()
        cam.location = p
        cam.rotation_quaternion = qt
        cam.data.lens = float(lens)
        cam.keyframe_insert('location', frame=q)
        cam.keyframe_insert('rotation_quaternion', frame=q)
        cam.data.keyframe_insert('lens', frame=q)
    return cam


def animate(obj, path, keys):
    """Keyframe any property: keys = [(frame, value), ...]."""
    for q, val in keys:
        setattr(obj, path, val)
        obj.keyframe_insert(path, frame=q)
    return obj


def visible(obj, q0, q1=None):
    """Show an object (or list) from frame q0 to q1 (hidden before/after)."""
    objs = obj if isinstance(obj, (list, tuple)) else [obj]
    for o in objs:
        if q0 is not None and q0 > 0:
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=0)
        if q0 is not None:
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=q0)
        if q1 is not None:
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=q1)
    return obj


def pop_in(obj, q, dur=8):
    """Scale a prop up from nothing starting at frame q (short toy pop)."""
    objs = obj if isinstance(obj, (list, tuple)) else [obj]
    for o in objs:
        base = tuple(o.scale)
        o.scale = (0.001, 0.001, 0.001)
        o.keyframe_insert("scale", frame=max(0, q - 1))
        o.scale = base
        o.keyframe_insert("scale", frame=q + dur)
    return obj


def bob(obj, amp=0.08, period=60, q0=0, q1=120, phase=0.0, step=None):
    """Gentle vertical sine bob between q0 and q1 (floating layers, boats, buoys)."""
    x0, y0, z0 = tuple(obj.location)
    step = step or max(4, int(period // 8))
    keys = []
    q = q0
    while True:
        qq = min(q, q1)
        z = z0 + amp * math.sin(2 * math.pi * (qq - q0) / float(period) + phase)
        keys.append((qq, (x0, y0, z)))
        if q >= q1:
            break
        q += step
    animate(obj, "location", keys)
    return obj


def pulse(obj, scale=1.06, q0=0, q1=30):
    """One smooth scale-up and back between q0 and q1 (emphasis on a word)."""
    objs = obj if isinstance(obj, (list, tuple)) else [obj]
    for o in objs:
        base = tuple(o.scale)
        big = tuple(c * scale for c in base)
        animate(o, "scale", [(q0, base), (int((q0 + q1) / 2), big), (q1, base)])
    return obj


def spin(obj, axis="Z", turns=1.0, q0=0, q1=60):
    """Continuous rotation of an object around Z or Y between q0 and q1."""
    objs = obj if isinstance(obj, (list, tuple)) else [obj]
    i = "XYZ".index(axis.upper())
    for o in objs:
        base = [float(a) for a in o.rotation_euler]
        end = list(base)
        end[i] = base[i] + 2 * math.pi * turns
        animate(o, "rotation_euler", [(q0, tuple(base)), (q1, tuple(end))])
    return obj


def orbit_obj(obj, center=(0, 0, 0), radius=1.0, angle0=0.0, angle1=180.0, q0=0, q1=60,
              z=None, steps=6, face=True):
    """Move an object along a horizontal arc around `center` (fish, boat, particles)."""
    objs = obj if isinstance(obj, (list, tuple)) else [obj]
    cx, cy, cz = center
    for o in objs:
        zz = cz + (o.location.z - cz if z is None else z)
        keys, rots = [], []
        for i in range(steps + 1):
            t = i / float(steps)
            a = math.radians(angle0 + (angle1 - angle0) * t)
            q = int(round(q0 + (q1 - q0) * t))
            keys.append((q, (cx + radius * math.cos(a), cy + radius * math.sin(a), zz)))
            rots.append((q, (o.rotation_euler.x, o.rotation_euler.y, a + math.pi / 2.0)))
        animate(o, "location", keys)
        if face:
            animate(o, "rotation_euler", rots)
    return obj


def orbit_camera(q0, q1, center=(0, 0, 0), radius=12.0, angle0=30.0, angle1=50.0,
                 height0=8.0, height1=None, target=(0, 0, 0.5), lens0=50.0, lens1=None,
                 steps=4):
    """Smooth camera arc around `center`. Angles in degrees; 0 = straight in front (-Y),
    positive swings toward +X. Easy way to get a rich, continuous camera move."""
    if height1 is None:
        height1 = height0
    if lens1 is None:
        lens1 = lens0
    keys = []
    for i in range(steps + 1):
        t = i / float(steps)
        a = math.radians(angle0 + (angle1 - angle0) * t)
        x = center[0] + radius * math.sin(a)
        y = center[1] - radius * math.cos(a)
        z = height0 + (height1 - height0) * t
        keys.append((int(round(q0 + (q1 - q0) * t)), (x, y, z), target,
                     lens0 + (lens1 - lens0) * t))
    return key_camera(keys)


def bubbles(name, origin=(0, 0, 0), n=8, radius=0.045, spread=0.45, rise=1.1,
            q0=0, q1=120, color=(0.92, 0.98, 1.0), emission=0.15):
    """A cluster of small toy bubbles rising from origin between q0 and q1."""
    m = material(name + "_mat", color, roughness=0.25, emission=emission)
    out = []
    for i in range(n):
        ang = i * 2.399963
        r = spread * (((i * 37) % 10) + 1) / 11.0
        x = origin[0] + math.cos(ang) * r
        y = origin[1] + math.sin(ang) * r
        z = origin[2] + 0.05 + 0.12 * ((i * 7) % 5)
        rr = radius * (0.7 + 0.6 * (((i * 13) % 10) / 10.0))
        b = add_sphere("%s_%d" % (name, i), radius=rr, loc=(x, y, z), mat=m,
                       segments=12, rings=8)
        delay = (i % 4) * max(1, (q1 - q0) // 14)
        animate(b, "location", [(min(q1, q0 + delay), (x, y, z - 0.12)),
                                (q1, (x + 0.04 * math.cos(ang), y + 0.04 * math.sin(ang), z + rise))])
        out.append(b)
    return out


def arrow(name, start=(0, 0, 0), end=(1, 0, 0), color=(0.95, 0.77, 0.25),
          thickness=0.06, head=0.28, emission=0.35):
    """3D arrow from start to end (flow, force, direction). Returns [shaft, head]."""
    m = material(name + "_mat", color, roughness=0.35, emission=emission)
    s, e = Vector(start), Vector(end)
    d = e - s
    L = float(d.length)
    if L < 1e-6:
        return []
    u = d / L
    rot = tuple(math.degrees(a) for a in d.to_track_quat('Z', 'Y').to_euler())
    shaft_len = max(0.01, L - head)
    shaft = add_cyl(name + "_shaft", radius=thickness, depth=shaft_len,
                    loc=tuple(s + u * (shaft_len / 2.0)), mat=m, verts=16, rot=rot)
    tip = add_cone(name + "_head", radius=thickness * 2.4, depth=head,
                   loc=tuple(s + u * (L - head / 2.0)), mat=m, verts=20, rot=rot)
    return [shaft, tip]


def river_path(name, points, width=0.35, color=WATER_TOP, emission=0.04):
    """Tiny helper: spheres along a polyline (droplets, trail markers, flow dots)."""
    m = material(name + "_mat", color, roughness=0.2, emission=emission)
    out = []
    for i, pt in enumerate(points):
        out.append(add_sphere("%s_%d" % (name, i), radius=width, loc=tuple(pt), mat=m,
                              segments=14, rings=10))
    return out
