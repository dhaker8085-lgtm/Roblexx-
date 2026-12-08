"""Custom props for "My Cloud Only Rains": a little mood cloud above every character's head (Pip's always rains),
Kiko's golden cloud (+ a grey version), the giant joined storm cloud, bakery + fire, Kiko's garden, party table, towel."""
import math
import bpy
from kit import *
import world

WHITE = (250, 252, 255)


def _cloud(name, parent, col, loc=(0, 0, 1.02), size=1.0, emit=None, collection="chars"):
    rt = empty(name, parent, loc, collection)
    m = mat(C(*col), 0.9, emit=emit)
    for i, (x, y, z, r) in enumerate(((0, 0, 0.04, 0.2), (-0.2, 0, -0.02, 0.15), (0.21, 0, -0.01, 0.16),
                                       (-0.08, 0.06, 0.12, 0.14), (0.1, -0.05, 0.1, 0.15), (0.32, 0.02, -0.06, 0.1))):
        sphere(f"{name}_p{i}", r * size, (0, 0, 0), m, rt, sub=2, collection=collection, loc=(x * size, y * size, z * size))
    return rt


def _rain(name, parent, n=9, w=0.62, top=-0.12, fall=0.55, collection="chars"):
    """Falling drops under a cloud: each drop loops top -> top-fall (keyframes + cycles modifier)."""
    m = mat(C(120, 175, 245), 0.2, emit=(0.5, 0.75, 1.0, 0.6))
    for i in range(n):
        x = -w / 2 + w * (i + 0.5) / n + 0.03 * math.sin(i * 7)
        d = box(f"{name}_d{i}", (0.018, 0.018, 0.09), (0, 0, 0), m, parent, 0, collection, loc=(x, 0.04 * math.cos(i * 5), top))
        off = (i * 5) % 12
        for f, z in ((1 - off, top), (13 - off, top - fall)):
            d.location.z = z; d.keyframe_insert("location", index=2, frame=f)
        fc = d.animation_data.action.fcurves[0]
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
        fc.modifiers.new("CYCLES")


def build_extra(W, K, G, PROPS, grp, grp_tree):
    M = W["M"]
    # ---- a cloud for everybody (named <char>_cloud so it counts as part of that character)
    special = {"hero": (150, 160, 175), "kiko": (255, 225, 120), "teacher": (110, 115, 130), "mia": (255, 185, 215)}
    for n, k in K.items():
        col = special.get(n, WHITE)
        emit = (1.0, 0.85, 0.35, 1.6) if n == "kiko" else None
        c = _cloud(f"{n}_cloud", k.neck, col, emit=emit)
        PROPS[f"{n}_cloud"] = c
    _rain("hero_rain", K["hero"].neck.children[-1] if False else bpy.data.objects["hero_cloud"])
    # Kiko's golden sun + her grey cloud (hidden until she joins Pip)
    sun = sphere("kiko_sun", 0.11, (0, 0, 0), mat(C(255, 200, 60), 0.3, emit=(1.0, 0.75, 0.2, 6)), bpy.data.objects["kiko_cloud"],
                 sub=2, collection="chars", loc=(0.26, -0.05, 0.16))
    g = _cloud("kiko_gcloud", K["kiko"].neck, (150, 160, 175)); g.scale = (0.001,) * 3; PROPS["kiko_gcloud"] = g
    _rain("kiko_grain", g, n=7)
    # teacher thunder bolt, grandpa rainbow
    bolt = box("teacher_bolt", (0.05, 0.03, 0.26), (0, 0, 0), mat(C(255, 230, 60), 0.3, emit=(1, 0.9, 0.3, 5)),
               bpy.data.objects["teacher_cloud"], 0, "chars", loc=(0.05, 0, -0.24)); bolt.rotation_euler = (0, 0.4, 0)
    rb = empty("grandpa_rainbow", bpy.data.objects["grandpa_cloud"], (0, 0, 0.05), "chars")
    for i, col in enumerate(((240, 80, 80), (250, 170, 60), (250, 230, 80), (90, 200, 100), (80, 150, 240))):
        r = 0.36 - i * 0.035
        for j in range(9):
            a = math.pi * j / 8
            box(f"grandpa_rb{i}_{j}", (0.045, 0.03, 0.05), (0, 0, 0), mat(C(*col), 0.5, emit=(*[x / 255 for x in col], 1.2)), rb, 0,
                "chars", loc=(r * math.cos(a), 0.02, 0.1 + r * math.sin(a) * 0.8))

    # ---- giant joined storm cloud (parked; a shot moves it over the fire)
    big = empty("bigcloud", None, (0, 0, 0), "world")
    m = mat(C(120, 128, 145), 0.95)
    for i in range(14):
        a = i * 2.4
        sphere(f"bigcloud_p{i}", 1.6 + 0.7 * math.sin(i * 1.7), (0, 0, 0), m, big, sub=2, collection="world",
               loc=(3.2 * math.cos(a) * (i % 3 + 1) / 2, 2.4 * math.sin(a) * (i % 3 + 1) / 2, 0.5 * math.sin(i)))
    big.location = PARK; PROPS["bigcloud"] = big

    # ---- bakery on the east street + fire on it and the next roofs
    st = world.prop_stall("bakery", (7.55, -22.0, 0), -90, M, col=(240, 150, 170))
    for i in range(3):
        cyl(f"bk_bread{i}", 0.2, 0.16, (0, 0, 0), mat(C(215, 150, 80), 0.6), st, 16, loc=(-0.7 + 0.7 * i, -0.15, 1.08))
    grp_tree("bakery", st)
    fire = empty("fire_all", None, (0, 0, 0), "world")
    for i, (x, y, z, s) in enumerate(((8.0, -22.0, 1.2, 1.1), (9.6, -19.0, 4.4, 1.4), (9.6, -25.5, 4.6, 1.2),
                                      (9.8, -15.5, 4.2, 1.0), (7.2, -23.4, 0.4, 0.8))):
        f = world.fx_fire(f"fire{i}", (x, y, z), s); f.parent = fire
        for ch in f.children:
            if ch.type == "MESH":
                b = next(n for n in ch.active_material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                b.inputs["Emission Strength"].default_value = 1.2   # keep the flames orange (not blown out to white)
    grp_tree("fire", fire)
    smoke = empty("smoke", None, (0, 0, 0), "world")
    sm = mat(C(70, 70, 75), 1.0)
    for i in range(10):
        sphere(f"smoke_{i}", 0.9 + 0.4 * (i % 3), (0, 0, 0), sm, smoke, sub=2,
               loc=(9.0 + 0.8 * math.sin(i), -22 + 3.0 * math.cos(i * 1.3), 6.5 + i * 0.7))
    grp_tree("smoke", smoke)
    burnt = empty("burnt", None, (0, 0, 0), "world")
    for i, (x, y) in enumerate(((8.0, -22.0), (8.6, -19.0), (8.6, -25.0))):
        sphere(f"steam_{i}", 0.7, (0, 0, 0), mat(C(235, 238, 242), 0.9), burnt, sub=2, loc=(x, y, 2.5 + i * 0.4))
    grp_tree("steam", burnt)

    # ---- clear the garden corner: move the street tree + lamp that stand there
    for nm in ("tr1_10", "lmp1_6"):
        if nm in bpy.data.objects: bpy.data.objects[nm].location.z = -60.0

    # ---- Kiko's garden behind the bakery (dry and tall versions)
    for ver, h, droop, head in (("garden_dry", 0.35, 0.9, (150, 110, 70)), ("garden_tall", 1.75, 0.0, None)):
        gd = empty(ver, None, (6.4, -17.5, 0), "world")
        box(f"{ver}_bed", (1.6, 2.6, 0.18), (0, 0, 0.09), M["dirt"], gd, 0.02)
        for i in range(12):
            x, y = -0.55 + 0.37 * (i % 4), -1.0 + 0.66 * (i // 4)
            stem = cyl(f"{ver}_s{i}", 0.025, h, (0, 0, h / 2), mat(C(70, 150, 60), 0.7), gd, 8, loc=(x, y, 0.18))
            stem.rotation_euler = (droop * (0.3 + 0.1 * (i % 3)), 0, 0)
            col = head or [(250, 90, 120), (255, 200, 60), (200, 120, 240), (255, 140, 60)][i % 4]
            hz = 0.18 + h * math.cos(droop * 0.4)
            sphere(f"{ver}_h{i}", 0.12 if not head else 0.07, (0, 0, 0), mat(C(*col), 0.6), gd, sub=2,
                   loc=(x, y - h * math.sin(droop * 0.4), hz))
        grp_tree(ver, gd)

    # ---- sunny cloud party table, towel by Pip's door
    t = world.prop_table("party", (-6.9, -12.0, 0), M); grp_tree("party", t)
    tw = empty("mom_towel", K["mom"].arms["R"], (0, -0.12, -0.62), "chars")
    box("mom_towel_cloth", (0.32, 0.05, 0.42), (0, 0, -0.18), mat(C(120, 190, 240), 0.9), tw, 0.02, "chars")
    grp_tree("towel", tw)
