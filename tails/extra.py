"""Custom props for "Tails Can't Lie": the old stone bridge splits into two halves that fall into the canal,
cracks on its south face (small / big / huge), rising flood water, a bakery stall, hand props, Juno's extra-fluffy tail."""
import math
import bpy
from mathutils import Vector
from kit import *
import world

CRACK_X = -3.4   # where the bridge breaks


def build_extra(W, K, G, PROPS, grp, grp_tree):
    M = W["M"]
    ink = mat(C(25, 20, 18), 0.95)

    # ---- bridge halves: re-parent the main stone bridge pieces to two hinge empties (west pier / east pier)
    root = bpy.data.objects["bridge_main"]
    hl = empty("brk_L", None, (-5.5, 0, 0.3), "world")
    hr = empty("brk_R", None, (5.5, 0, 0.3), "world")
    bpy.context.view_layer.update()
    for ch in list(root.children):
        if "_pier" in ch.name:
            continue
        mw = ch.matrix_world.copy()
        piv = hl if mw.translation.x < CRACK_X else hr
        ch.parent = piv
        ch.matrix_world = mw
    PROPS["brk_L"] = hl
    PROPS["brk_R"] = hr

    # ---- cracks on the south face (y = -1.5) and across the deck at CRACK_X
    def crack(gname, pts, y=-1.53, w=0.05):
        rt = empty(gname, None, (0, 0, 0), "world")
        for i in range(len(pts) - 1):
            a = Vector((pts[i][0], y, pts[i][1])); b = Vector((pts[i + 1][0], y, pts[i + 1][1]))
            d = b - a
            o = box(f"{gname}_{i}", (d.length + 0.03, 0.03, w), (0, 0, 0), ink, rt, 0, loc=tuple((a + b) / 2))
            o.rotation_euler = (0, -math.atan2(d.z, d.x), 0)
        grp_tree(gname, rt)
        return rt
    crack("crack_s", [(-3.55, 0.42), (-3.4, 0.55), (-3.52, 0.68), (-3.38, 0.8), (-3.45, 0.92)])
    crack("crack_b", [(-3.6, 0.38), (-3.35, 0.55), (-3.55, 0.72), (-3.25, 0.9), (-3.5, 1.08), (-3.2, 1.28), (-3.4, 1.5)], w=0.08)
    crack("crack_b2", [(-3.35, 0.55), (-3.8, 0.62), (-4.1, 0.5)], w=0.05)
    crack("crack_x", [(-3.5, 1.08), (-2.9, 1.2), (-2.5, 1.0), (-2.1, 1.15)], w=0.07)
    crack("crack_x2", [(-3.55, 0.72), (-4.0, 0.95), (-4.5, 0.85), (-4.8, 1.1)], w=0.07)
    deck = empty("crack_deck", None, (0, 0, 0), "world")
    zt = world.deck_z(CRACK_X) + 0.03
    pts = [(CRACK_X + 0.12 * math.sin(i * 2.1), -1.3 + i * 0.26) for i in range(11)]
    for i in range(len(pts) - 1):
        a = Vector((pts[i][0], pts[i][1], zt)); b = Vector((pts[i + 1][0], pts[i + 1][1], zt))
        d = b - a
        o = box(f"crack_deck_{i}", (0.09, d.length + 0.03, 0.02), (0, 0, 0), ink, deck, 0, loc=tuple((a + b) / 2))
        o.rotation_euler = (0, 0, -math.atan2(d.x, d.y))
    grp_tree("crack_deck", deck)

    # ---- flood water (movable; parked until a shot raises it)
    fl = box("flood", (9.0, 120, 0.06), (0, 0, 0), M["water"], None, 0.0)
    fl.location = PARK
    PROPS["flood"] = fl

    # ---- bakery stall on the east street (counter faces the street, baker behind it at x = 8.35)
    st = world.prop_stall("bakery", (7.55, -22.0, 0), -90, M, col=(240, 150, 170))
    for i in range(3):
        cyl(f"bk_cake{i}", 0.22, 0.2, (0, 0, 0), mat(C(250, 225, 235), 0.5), st, 20, loc=(-0.7 + 0.7 * i, -0.15, 1.1))
        cyl(f"bk_icing{i}", 0.225, 0.05, (0, 0, 0), mat(C(240, 110, 150), 0.4), st, 20, loc=(-0.7 + 0.7 * i, -0.15, 1.22))
    grp_tree("bakery", st)

    # ---- hand props (named <char>_... so the check counts them as part of that character)
    def cake(owner):
        c = empty(f"{owner}_cake", K[owner].arms["R"], (0, -0.12, -0.6), "chars")
        cyl(f"{owner}_ck_plate", 0.2, 0.02, (0, 0, 0), mat(C(250, 250, 250), 0.3), c, 20, "chars")
        cyl(f"{owner}_ck_cake", 0.14, 0.12, (0, 0, 0.07), mat(C(250, 225, 235), 0.5), c, 20, "chars")
        cyl(f"{owner}_ck_ice", 0.145, 0.04, (0, 0, 0.14), mat(C(240, 110, 150), 0.4), c, 20, "chars")
        return c
    grp_tree("gran_cake", cake("gran"))
    keys = empty("hero_keys", K["hero"].arms["R"], (0, -0.05, -0.62), "chars")
    gold = mat(C(235, 190, 70), 0.3, 0.9)
    cyl("hero_key_ring", 0.07, 0.015, (0, 0, 0), gold, keys, 16, "chars").rotation_euler = (math.radians(90), 0, 0)
    for i, a in enumerate((-0.35, 0.35)):
        k = box(f"hero_key{i}", (0.03, 0.015, 0.18), (0, 0, -0.09), gold, keys, 0.005, "chars", loc=(0.03 * (1 if i else -1), 0, -0.06))
        k.rotation_euler = (0, a, 0)
    grp_tree("pip_keys", keys)

    # ---- Juno has the fluffiest tail in town
    if K["juno"].tail is not None:
        K["juno"].tail.scale = (1.9, 1.9, 1.9)
