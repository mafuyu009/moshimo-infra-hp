#!/usr/bin/env python3
"""ものがたり2本（トースト・氷）の絵を Blender の Cycles で描く。顔・腕・文字は描かない（toast.py / ice.py が手描き線で載せる）。
  python shoot.py OUT SHOT[:a-b] [--size 1.0] [--spp 30] [--thr .06] [--step 1] [--keep] [--full]
SHOT は下の SHOTS。OUT/SHOT/00000.exr と、線を重ねるための位置の表 OUT/SHOT.json を書く。単位は 10cm。
材質と形の道具は ../desk/stage.py のものを使う。
"""
import json, math, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "desk")); sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Matrix, Vector
import stage as S
from stage import mat, wood, box, lathe, tube, grid, empty, link, text
import shapes as sh

W, H = 1080, 1920
rad = math.radians


# ---------------------------------------------------------------- 材質
def picture(name, A, m, scale, rough=None):
    """並べて使う模様（A は光の量のまま、縦×横×3）を、物の座標の xy に貼る"""
    h, w = A.shape[:2]; im = bpy.data.images.new(name, w, h, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(np.dstack([A, np.ones((h, w))]).astype(np.float32).ravel()); T = m.node_tree; N, L = T.nodes, T.links
    tc, mp, tx = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeMapping"), N.new("ShaderNodeTexImage"); mp.inputs["Scale"].default_value = (1 / scale,) * 3; tx.image = im; L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], tx.inputs[0]); L.new(tx.outputs[0], N["Principled BSDF"].inputs["Base Color"]); return m


def gingham(n=64, col=(.045, .13, .30)):
    a = (np.arange(n) // (n // 2)); k = (a[:, None] + a[None]) / 2; c = np.array(col); w = np.array([.80, .79, .75]); return w + (c - w) * k[..., None] ** .8


def tiles(n=256):
    """市松の床。目地つき"""
    a = np.arange(n) // (n // 2); k = (a[:, None] + a[None]) % 2; u = np.minimum(np.arange(n) % (n // 2), (n // 2 - 1) - np.arange(n) % (n // 2)); g = np.minimum(u[:, None], u[None]) < 1.5; r = np.random.default_rng(2).normal(0, 1, (n, n)); from scipy.ndimage import gaussian_filter as gf; q = gf(r, 9, mode="wrap") * 9
    A = np.where(k[..., None] == 0, np.array([.62, .57, .47]), np.array([.060, .150, .185])) * (1 + .10 * q[..., None]); A[g] = (.16, .15, .13); return np.clip(A, 0, 1)


def attr_ramp(m, name, stops, noise=0., scale=5.):
    """点ごとの値（name）で色を変える。noise で縁をぼそぼそにする"""
    T = m.node_tree; N, L = T.nodes, T.links; a = N.new("ShaderNodeAttribute"); a.attribute_name = name; r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for q, (p, c) in zip(e, stops): q.position = p; q.color = (*c, 1)
    if noise: tc = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 8; n.inputs["Roughness"].default_value = .68; L.new(tc.outputs["Object"], n.inputs["Vector"]); x = N.new("ShaderNodeMath"); x.operation = "MULTIPLY_ADD"; x.inputs[1].default_value = noise; L.new(n.outputs[0], x.inputs[0]); y = N.new("ShaderNodeMath"); y.operation = "SUBTRACT"; y.inputs[1].default_value = noise * .5; L.new(a.outputs["Fac"], x.inputs[2]); L.new(x.outputs[0], y.inputs[0]); L.new(y.outputs[0], r.inputs[0])
    else: L.new(a.outputs["Fac"], r.inputs[0])
    L.new(r.outputs[0], N["Principled BSDF"].inputs["Base Color"]); return m


def crumb(m, k=.9):
    """パンの細かい穴"""
    T = m.node_tree; N, L = T.nodes, T.links; tc = N.new("ShaderNodeTexCoord"); a = N.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = 34; a.inputs["Detail"].default_value = 7; a.inputs["Roughness"].default_value = .7; v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 26; L.new(tc.outputs["Object"], a.inputs["Vector"]); L.new(tc.outputs["Object"], v.inputs["Vector"])
    x = N.new("ShaderNodeMath"); x.operation = "MULTIPLY_ADD"; x.inputs[1].default_value = .5; L.new(v.outputs[0], x.inputs[0]); L.new(a.outputs[0], x.inputs[2]); b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = k; b.inputs["Distance"].default_value = .022; L.new(x.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], N["Principled BSDF"].inputs["Normal"]); return m


def butter_mat(name="melt"):
    """溶けたバター。厚みの層（AOV）も書き、線画の側で顔をうっすら透かす"""
    m = mat(name, (.80, .50, .10), .10, coat=.6, sss=.3); T = m.node_tree; N, L = T.nodes, T.links; attr_ramp(m, "thick", [(0, (.66, .33, .055)), (.8, (.88, .62, .17))]); a = N.new("ShaderNodeAttribute"); a.attribute_name = "thick"; v = N.new("ShaderNodeOutputAOV"); v.aov_name = "liq"; x = N.new("ShaderNodeMath"); x.operation = "MULTIPLY_ADD"; x.inputs[1].default_value = .6; x.inputs[2].default_value = .35; L.new(a.outputs["Fac"], x.inputs[0]); L.new(x.outputs[0], v.inputs["Value"]); return m


def clear(name, ior, tint=(1, 1, 1), rough=0., frost=0., shade=.93):
    """透ける物。影と拡散光は素通しにする（ざらつきの元になる集光は計算しない）。frost: 中の白い曇り"""
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; N, L = T.nodes, T.links; N.remove(N["Principled BSDF"]); g = N.new("ShaderNodeBsdfGlass"); g.inputs["IOR"].default_value = ior; g.inputs["Roughness"].default_value = rough; g.inputs["Color"].default_value = (*tint, 1); last = g
    if frost:
        d = N.new("ShaderNodeSubsurfaceScattering"); d.inputs["Color"].default_value = (.66, .88, 1.0, 1); d.inputs["Scale"].default_value = .10; tc = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 5.5; n.inputs["Detail"].default_value = 6; n.inputs["Distortion"].default_value = 1.2; L.new(tc.outputs["Object"], n.inputs["Vector"]); r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .30; r.inputs["From Max"].default_value = .72; r.inputs["To Min"].default_value = frost * .55; r.inputs["To Max"].default_value = min(1, frost * 1.6); L.new(n.outputs[0], r.inputs["Value"]); x = N.new("ShaderNodeMixShader"); L.new(r.outputs[0], x.inputs[0]); L.new(g.outputs[0], x.inputs[1]); L.new(d.outputs[0], x.inputs[2]); last = x
    lp = N.new("ShaderNodeLightPath"); mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; L.new(lp.outputs["Is Shadow Ray"], mx.inputs[0]); L.new(lp.outputs["Is Diffuse Ray"], mx.inputs[1]); t = N.new("ShaderNodeBsdfTransparent"); t.inputs[0].default_value = (shade,) * 3 + (1,); y = N.new("ShaderNodeMixShader"); L.new(mx.outputs[0], y.inputs[0]); L.new(last.outputs[0], y.inputs[1]); L.new(t.outputs[0], y.inputs[2]); L.new(y.outputs[0], N["Material Output"].inputs[0]); return m


def cloud(name):
    """氷の芯の白い曇り。縁へいくほど透ける"""
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; N, L = T.nodes, T.links; N.remove(N["Principled BSDF"]); d = N.new("ShaderNodeBsdfTranslucent"); d.inputs[0].default_value = (.86, .95, 1., 1); e = N.new("ShaderNodeBsdfDiffuse"); e.inputs[0].default_value = (.86, .95, 1., 1); q = N.new("ShaderNodeMixShader"); q.inputs[0].default_value = .5; L.new(d.outputs[0], q.inputs[1]); L.new(e.outputs[0], q.inputs[2]); w = N.new("ShaderNodeLayerWeight"); w.inputs[0].default_value = .5; tc = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 11; n.inputs["Detail"].default_value = 8; n.inputs["Distortion"].default_value = .6; L.new(tc.outputs["Object"], n.inputs["Vector"]); a = N.new("ShaderNodeMath"); a.operation = "SUBTRACT"; a.inputs[0].default_value = 1.; L.new(w.outputs["Facing"], a.inputs[1]); b = N.new("ShaderNodeMath"); b.operation = "POWER"; b.inputs[1].default_value = 1.6; L.new(a.outputs[0], b.inputs[0]); r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .32; r.inputs["From Max"].default_value = .66; L.new(n.outputs[0], r.inputs["Value"]); c = N.new("ShaderNodeMath"); c.operation = "MULTIPLY"; L.new(b.outputs[0], c.inputs[0]); L.new(r.outputs[0], c.inputs[1]); t = N.new("ShaderNodeBsdfTransparent"); y = N.new("ShaderNodeMixShader"); L.new(c.outputs[0], y.inputs[0]); L.new(t.outputs[0], y.inputs[1]); L.new(q.outputs[0], y.inputs[2]); L.new(y.outputs[0], N["Material Output"].inputs[0]); return m


def glow(name, col, e):
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; N, L = T.nodes, T.links; N.remove(N["Principled BSDF"]); q = N.new("ShaderNodeEmission"); q.inputs[0].default_value = (*col, 1); q.inputs[1].default_value = e; L.new(q.outputs[0], N["Material Output"].inputs[0]); return m


def outward(o):
    """面の向きを外へそろえる（透ける物では向きが屈折を決める）"""
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); o.data.shade_smooth(); return o


def put(o, P, h=None):
    me = o.data; me.vertices.foreach_set("co", P.astype(np.float32).ravel())
    if h is not None: me.attributes["thick"].data.foreach_set("value", h.astype(np.float32).ravel())
    me.update()
def liquid(name, P, h, m, par=None, wrap=False): o = grid(name, P, m, par, wrap); o.data.attributes.new("thick", "FLOAT", "POINT"); put(o, P, h); return o


def area(name, loc, aim, sx, sy, e, col):
    q = bpy.data.lights.new(name, "AREA"); q.shape = "RECTANGLE"; q.size, q.size_y, q.energy, q.color = sx, sy, e, col; o = link(bpy.data.objects.new(name, q)); o.location = loc; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y"); return o
def sun(name, d, e, col, ang): q = bpy.data.lights.new(name, "SUN"); q.energy, q.color, q.angle = e, col, rad(ang); o = link(bpy.data.objects.new(name, q)); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector(d).to_track_quat("-Z", "Y"); return o
def world(k, rot=200, tint=None):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; T = w.node_tree; N, L = T.nodes, T.links; bg = N["Background"]; bg.inputs[1].default_value = k
    if tint: bg.inputs[0].default_value = (*tint, 1); return
    im = N.new("ShaderNodeTexEnvironment"); im.image = bpy.data.images.load(os.path.join(bpy.utils.system_resource("DATAFILES"), "studiolights", "world", "interior.exr")); mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, rad(rot)); tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], im.inputs[0]); L.new(im.outputs[0], bg.inputs[0])


# ================================================================ 1本目: 朝の台所
class Kitchen:
    def __init__(s):
        s.toast = crumb(attr_ramp(mat("toast", (.6, .3, .1), .78), "crust", [(0, (.70, .37, .115)), (.36, (.53, .235, .060)), (.68, (.31, .110, .026)), (1, (.17, .058, .015))], .85, 4.2)); s.butter = mat("butter", (.90, .66, .20), .32, coat=.3, sss=.45); s.melt = butter_mat()
        s.wall = mat("kwall", (.032, .100, .175), .8, bump=.15, scale=9, var=.08); s.table = wood("ktable", (.30, .135, .055), (.13, .050, .020), .34, .3); s.plate = mat("kplate", (.82, .82, .80), .14, coat=.6); s.mat = picture("gg", gingham(), mat("kmat", (.5, .5, .5), .85, bump=.25, scale=120), .34); s.floor = picture("tl", tiles(), mat("kfloor", (.5, .5, .5), .24, coat=.35), 3.4)
        s.jam = mat("jam", (.42, .012, .016), .10, coat=1., sss=.15); s.label = mat("label", (.84, .81, .72), .75, bump=.1, scale=60); s.lid = picture("gl", gingham(64, (.52, .035, .03)), mat("lid", (.5, .5, .5), .85, bump=.3, scale=90), .17); s.steel = mat("ksteel", (.62, .62, .62), .20, 1.); s.white = mat("kwhite", (.70, .69, .64), .5, bump=.1); s.oak = wood("koak", (.50, .28, .12), (.28, .13, .05)); s.milk = mat("milk", (.86, .85, .80), .2, coat=.6); s.green = mat("kgreen", (.09, .20, .05), .8, bump=.5, var=.3); s.pot = mat("kpot", (.55, .22, .10), .8, bump=.3)


def toast(K, name="toast", M=None, par=None):
    e = empty(name) if M is None else empty(name); 
    if M is not None: e.matrix_world = M
    P, c = sh.slice_(); o = grid(name + "_b", P, K.toast, e, True); a = o.data.attributes.new("crust", "FLOAT", "POINT"); a.data.foreach_set("value", c.astype(np.float32).ravel()); return e
def pat(K, m=0., par=None, at=None):
    """四角いバター。m で溶けていく"""
    e = empty("butter"); 
    if par: e.parent = par
    e.location = at or (sh.BX, -sh.TH / 2, sh.BZ); o = grid("pat", sh.pat(m), K.butter, e, True); return e, o


def jam(K, loc, yaw=0.):
    e = empty("jam", loc, yaw); R = sh.JR; lathe("jamb", [(1e-3, 0), (R - .05, 0), (R - .01, .03), (R, .08), (R, .80), (R - .03, .88), (R - .08, .93), (R - .08, .98), (1e-3, .98)], K.jam, e)
    a = np.linspace(-1.02, 1.02, 40)[:, None]; z = np.linspace(.16, .74, 12)[None]; r = R + .006; grid("lab", np.stack([r * np.sin(a) + 0 * z, -r * np.cos(a) + 0 * z, z + 0 * a], -1), K.label, e)
    th = np.linspace(0, 2 * np.pi, 181)[:-1, None]; s = np.linspace(0, 1, 30)[None]; top = 1.05; rr = np.where(s < .55, s / .55 * (R - .04), (R - .04) + .03 * np.sin((s - .55) / .45 * np.pi * .5) + .075 * ((s - .55) / .45) ** 2 * (1 + .55 * np.sin(th * 17 + 1.3 * np.sin(th * 3)))); zz = np.where(s < .55, top + .015 * np.cos(s / .55 * 1.5), top - .30 * ((s - .55) / .45)) + .012 * np.sin(th * 17) * np.clip((s - .6) / .4, 0, 1); grid("cloth", np.stack([rr * np.cos(th), rr * np.sin(th), zz], -1), K.lid, e, True); a = np.linspace(0, 2 * np.pi, 80); tube("band", np.stack([(R - .015) * np.cos(a), (R - .015) * np.sin(a), 0 * a + .925], 1), .016, K.white, e, 8); return e


def plate(K, loc, R=1.05): o = lathe("plate", [(1e-3, .03), (.55, .03), (.60, .0), (.66, .0), (.70, .035), (R - .05, .11), (R, .135), (R - .01, .150), (R - .08, .135), (.70, .070), (.64, .060), (1e-3, .055)], K.plate); o.location = loc; return o


def daylight(k=1.):
    world(.26); sun("sun1", (.62, .58, -.55), 4.4 * k, (1., .83, .60), 1.6); area("sky", (-8, -7, 9), (0, 0, 3), 6, 7, 300, (.68, .85, 1.)); area("rim", (7, 5, 9), (0, 0, 3), 4, 6, 420, (1., .80, .56))


def shelf(K, z=0., y=8.6, wall=True):
    """奥の棚。ぼけて色だけ見える"""
    if wall: box("wall", (0, y + .6, 14), (60, .2, 60), K.wall, None, 0)                                           # 同じ所に2枚重ねると黒くなる
    box("shelf", (0, y, z), (9, 1.1, .16), K.oak, None, .02); r = np.random.default_rng(5); C = [K.white, mat("c1", (.60, .17, .05), .4), mat("c2", (.62, .42, .10), .4), mat("c3", (.10, .30, .28), .4), K.pot]
    for i, x in enumerate(np.linspace(-3.6, 3.6, 9)): h, w = r.uniform(.6, 1.35), r.uniform(.26, .42); o = lathe(f"jr{i}", [(1e-3, 0), (w, 0), (w, h * .8), (w * .7, h), (1e-3, h)], C[i % 5]); o.location = (x + r.uniform(-.1, .1), y, z + .08)


def bath(K):
    """真上に近い所から見た朝食。トーストの湯船でバターが溶ける"""
    box("tabletop", (0, 2, -.2), (30, 22, .4), K.table, None, .03); box("placemat", (-.05, .02, .006), (3.5, 2.55, .012), K.mat, None, .004, .05); plate(K, (0, 0, .012)); T = toast(K, "toast", Matrix.Translation((0, .02, .075 + sh.TH / 2 + .03)) @ Matrix.Rotation(rad(-5), 4, "Z") @ Matrix.Rotation(rad(-90), 4, "X")); e, o = pat(K, 0, T); jam(K, (.98, 1.72, .012), -10)
    kn = box("blade", (-1.28, .1, .05), (.13, 1.25, .018), K.steel, None, .008, .06); box("kh", (-1.225, -.95, .06), (.12, .85, .05), K.oak, None, .02, .06); daylight(); return dict(eye=(.0, -4.2, 5.6), aim=(.0, .36, .10), lens=72, f=2.2, foc=(0, 0, .2), X=(o, liquid("melt", *sh.melt(0), K.melt, T)))
def bath_step(X, i): o, q = X; m = i / (SHOTS["bath"]["n"] - 1); put(o, sh.pat(m)); put(q, *sh.melt(m))


TZ = 7.5                                                             # テーブルの高さ 75cm
def table(K, h=TZ, w=9., d=5., leg=.34):
    box("ttop", (0, d / 2, h - .16), (w, d, .32), K.table, None, .04); box("apron", (0, .35, h - .62), (w - .9, .12, .62), K.table, None, .02); [box(f"leg{x}{y}", (x * (w / 2 - .42), y, (h - .3) / 2), (leg, leg, h - .3), K.table, None, .03) for x in (-1, 1) for y in (.38, d - .4)]
def room(K, h=TZ): box("floor", (0, 2, -.2), (70, 40, .4), K.floor, None, 0); shelf(K, h + 2.2)


def edge(K):
    """テーブルのふち。トーストが少しずつ押し出されて、傾く"""
    room(K); table(K); T = toast(K); e, o = pat(K, .55, T); q = liquid("melt", *sh.melt(.55), K.melt, T); jam(K, (.93, 1.78, TZ), 6); daylight(); return dict(eye=(.25, -5.4, TZ + 4.1), aim=(.12, .12, TZ + .10), lens=70, f=2.0, foc=(0, 0, TZ + .2), X=T)
EDGE = [(.86, 0), (.70, 0), (.64, 0), (.46, 0), (.40, 0), (.20, 0), (.10, 3), (.06, 9), (.02, 18), (-.03, 31), (-.08, 47), (-.14, 64)]
def edge_step(T, i):
    y, a = EDGE[i]; z = TZ + sh.TH / 2 + .012
    if a: c, s = math.cos(rad(a)), math.sin(rad(a)); y, z = y * c - .05 * s, z - max(0, -y + .10) * s * 1.2 - .25 * s * s
    T.matrix_world = Matrix.Translation((0, y, z)) @ Matrix.Rotation(rad(-4), 4, "Z") @ Matrix.Rotation(rad(-90 + a), 4, "X")


def fall(K):
    """落ちている最中。カメラは一緒に落ちる"""
    room(K); table(K); T = toast(K); e, o = pat(K, .25, None, (0, 0, 0)); q = liquid("melt", *sh.melt(.62), K.melt, T); r = np.random.default_rng(4); D = []
    for i in range(9): b = lathe(f"dr{i}", [(max(1e-3, .5 * math.sin(a)), -.5 * math.cos(a)) for a in np.linspace(0, math.pi, 12)], K.melt, None, 16); D.append((b, r.uniform(.05, .85), r.uniform(.42, .72), r.uniform(.035, .085), r.uniform(0, 6)))
    daylight(); return dict(eye=(.35, -8.2, 4.35), aim=(.02, -1.0, 3.82), lens=74, f=1.8, foc=(0, -1.15, 3.5), X=(T, e, D))
def fall_step(X, i):
    T, e, D = X; n = SHOTS["fall"]["n"]; u = i / (n - 1); a = 58 + 62 * u; w = math.sin(i * .9); T.matrix_world = Matrix.Translation((-.03 + .02 * w, -1.1, 3.42 - .10 * u)) @ Matrix.Rotation(rad(5 * math.sin(i * .5)), 4, "Y") @ Matrix.Rotation(rad(-6 + 5 * u), 4, "Z") @ Matrix.Rotation(rad(-90 + a), 4, "X")
    e.matrix_world = Matrix.Translation((.55 + .03 * w, -1.45, 4.10 + .02 * u)) @ Matrix.Rotation(rad(16 + 5 * w), 4, "Y") @ Matrix.Rotation(rad(-14 + 20 * u), 4, "X")
    for b, x, z, r, p in D: b.location = (x, -1.2 + .3 * math.sin(p), 3.6 + z + .16 * u + .02 * math.sin(i + p)); b.scale = (r, r, r * (1.2 + .3 * math.sin(i * .8 + p)))


def splat(K):
    """床。バターの面が下"""
    room(K); table(K, TZ, 9.); T = toast(K, "toast", Matrix.Translation((0, -2.6, sh.TH / 2 + .02)) @ Matrix.Rotation(rad(7), 4, "Z") @ Matrix.Rotation(rad(90), 4, "X")); q = liquid("melt", *sh.splash(1.), K.melt, None, True); q.location = (0, -2.6, 0); q.rotation_euler[2] = rad(7); r = np.random.default_rng(9)
    for i in range(16): a, d, s = r.uniform(0, 6.28), r.uniform(.85, 1.35), r.uniform(.02, .065); b = lathe(f"sp{i}", [(max(1e-3, math.sin(t)), .42 * math.cos(t)) for t in np.linspace(0, math.pi / 2 + .2, 10)][::-1], K.melt, None, 20); b.location = (d * math.cos(a), -2.6 + d * math.sin(a), .0); b.scale = (s * 1.2, s, s)
    daylight(); return dict(eye=(.0, -8.9, 2.75), aim=(.0, -2.4, .60), lens=72, f=1.8, foc=(0, -3.0, .1), X=q)


def pile(K):
    """62対38。13枚と8枚"""
    box("tabletop", (0, 2, -.2), (30, 11, .4), K.table, None, .03); shelf(K, 6.4, 8.); daylight(); r = np.random.default_rng(12); L = []
    for s, n in ((-1, 13), (1, 8)):
        o = lathe(f"pl{s}", [(1e-3, .02), (.5, .02), (.55, 0), (.60, 0), (.82, .06), (.84, .07), (.80, .075), (.58, .035), (1e-3, .035)], K.plate); o.location = (s * .82, 0, 0)
        for k in range(n): f = -90 if s > 0 else 90; e = toast(K, f"t{s}_{k}", Matrix.Translation((s * .82 + r.uniform(-.035, .035), r.uniform(-.03, .03), .055 + sh.TH * (k + .5) * 1.02)) @ Matrix.Rotation(rad(r.uniform(-7, 7)), 4, "Z") @ Matrix.Rotation(rad(f), 4, "X")); L.append((s, k, e, e.matrix_world.copy()))
    return dict(eye=(0, -10.6, 3.0), aim=(0, 0, 1.62), lens=65, f=2.4, foc=(0, -.6, 1.), X=L)
def pile_step(L, i):
    for s, k, e, M in L: on = k < (i + 1 if s < 0 else round((i + 1) * 8 / 13)); [setattr(c, "hide_render", not on) for c in e.children]


def tall(K):
    """高さ3mのテーブル。縦に長い1枚を、上から下へ見ていく。いすは普通の大きさ"""
    room(K, 24.); table(K, 30., 7.4, 5., .42); shelf(K, 12., wall=False); x, y = 1.75, -1.7; e = empty("chair", (x, y, 0), -14); K2 = mat("chairw", (.62, .10, .035), .45, coat=.2)
    box("seat", (0, 0, 4.4), (2.0, 1.9, .20), K2, e, .05); [box(f"cl{a}{b}", (a * .85, b * .8, 2.15), (.17, .17, 4.3), K2, e, .03) for a in (-1, 1) for b in (-1, 1)]; [box(f"cp{a}", (a * .85, .84, 6.1), (.17, .15, 3.4), K2, e, .03) for a in (-1, 1)]; box("cb", (0, .80, 6.95), (1.86, .14, 1.45), K2, e, .05)
    jam(K, (.95, .55, 30.), 8); world(.30); sun("sun1", (.62, .58, -.55), 4.0, (1., .83, .60), 1.6); [area(f"sky{z}", (-9, -9, z), (0, 0, z - 2), 6, 8, 420, (.68, .85, 1.)) for z in (5, 16, 28)]; return dict(eye=(0, -30, TALL / 2 - .55), aim=(0, 0, TALL / 2 - .55), ortho=TALL, X=None)
TALL, TALLPX = 33.6, 5040                                             # 描く高さ（10cm）と画素。1単位=150画素


def spin(K):
    """回るトーストだけ（背景は透明）。5度ずつ"""
    T = toast(K); q = liquid("melt", *sh.melt(.62), K.melt, T); pat(K, .8, T); world(.34); sun("sun1", (.62, .58, -.55), 4.4, (1., .83, .60), 1.6); area("sky", (-8, -7, 5), (0, 0, 0), 6, 7, 300, (.68, .85, 1.)); area("rim", (7, 5, 5), (0, 0, 0), 4, 6, 420, (1., .80, .56)); return dict(eye=(0, -20, 0), aim=(0, 0, 0), ortho=1.6, X=T)
def spin_step(T, i): T.matrix_world = Matrix.Rotation(rad(-90 + i * 10), 4, "X")


# ================================================================ 2本目: 夜の部屋のグラス
class Night:
    def __init__(s):
        s.table = wood("ntable", (.050, .115, .205), (.026, .066, .130), .30, .45); s.wall = mat("nwall", (.030, .036, .105), .85, bump=.2, scale=8, var=.10); s.glass = clear("glass", 1.48, (.97, .99, .985)); s.water = clear("water", 1.333, (.95, .985, 1.)); s.ice = clear("ice", 1.31, (.97, .99, 1.), .015, .16); s.core = cloud("core"); s.env = mat("env", (.92, .67, .44), .8, bump=.2, scale=40, var=.04); s.wax = mat("wax", (.42, .018, .015), .28, coat=.5, sss=.2); s.brass = mat("nbrass", (.70, .42, .14), .28, 1.); s.dark = mat("ndark", (.02, .02, .024), .5); s.shade = glow("shade", (1., .58, .24), 5.5); s.green = mat("ngreen", (.05, .11, .05), .8, bump=.5, var=.3)


def tumbler(K, loc=(0, 0, 0)):
    e = empty("glass", loc); R, r, h = sh.GR, sh.GI, sh.GH; n = 200
    out = [(1e-3, 0), (R - .06, 0), (R - .02, .012), (R, .05)] + [(R, z) for z in np.linspace(.09, h - .012, 14)]; t = (R - r) / 2; rim = [(r + t + t * math.cos(a), h - .012 + .014 * math.sin(a)) for a in np.linspace(.3, math.pi - .3, 6)]; inn = [(r, z) for z in np.linspace(h - .012, .22, 14)] + [(r - .02, .17), (r - .08, .145), (1e-3, .14)]; outward(lathe("glassb", out + rim + inn, K.glass, e, n))
    d = .0015; top = sh.GH - .004; crown = [(x, top + .010 * (1 - (x / r) ** 6)) for x in np.linspace(r + d, 1e-3, 14)]; outward(lathe("waterb", [(1e-3, .14 - d), (r - .08, .145 - d), (r - .02 + d, .17 - d), (r + d, .22)] + [(r + d, z) for z in np.linspace(.26, top - .01, 14)] + crown, K.water, e, n)); return e


def night():
    world(.05, tint=(.10, .16, .36)); area("lamp", (3.0, 2.4, 3.4), (0, 0, .7), 1.6, 1.6, 210, (1., .60, .28)); area("moon", (-5.5, -3.0, 5.0), (0, 0, .6), 2.2, 3.6, 230, (.42, .72, 1.)); area("back", (-1.6, 5.2, 3.2), (0, 0, .8), 3.4, 2.4, 170, (.62, .82, 1.)); area("front", (1.2, -7, 3.2), (0, 0, .8), 3, 3, 130, (1., .82, .62))


def nroom(K, up=0.):
    box("ntop", (0, 2, -.2), (26, 13, .4), K.table, None, .05); box("nwallb", (0, 9.5, 6), (40, .2, 24), K.wall, None, 0); lathe("lshade", [(.55, 2.35), (.95, 1.35)], K.shade).location = (2.35, 6.0, .5); tube("lpole", [(2.35, 6.0, 0), (2.35, 6.0, 1.9)], .05, K.brass, None, 10)
    r = np.random.default_rng(11); C = [(1., .55, .22), (1., .72, .40), (.45, .62, 1.)]
    for i in range(13): x, z = r.uniform(-4.2, 3.2), r.uniform(2.2, 5.4); z = z if not up else up + (z - 2.2) * .45; lathe(f"bk{i}", [(max(1e-3, .055 * math.sin(a)), -.055 * math.cos(a)) for a in np.linspace(0, math.pi, 8)], glow(f"bk{i}", C[i % 3], 16), None, 12).location = (x, 9.2, z)           # 遠くの小さな灯り
    S.books(S_(K), (-2.3, 3.4, 0), [(1.9, 1.4, .30, (.05, .09, .16)), (1.8, 1.3, .24, (.30, .06, .03)), (1.7, 1.25, .30, (.10, .16, .13))], 14)
class S_:
    def __init__(s, K): s.paper = mat("npaper", (.55, .50, .40), .8)


def cube(K, x=0.):
    """氷。いつも体積の約8%だけ、水の上に出る"""
    e = empty("ice", (x, 0, sh.ice_z(0))); o = outward(grid("iceb", sh.cube(0), K.ice, e, True)); q = [outward(grid(f"core{k}", sh.cube(0, sh.IR * f, 90, 60, 5.), K.core, e, True)) for k, f in enumerate((.74, .56, .36))]; return e, o, q
def glass1(K): nroom(K); tumbler(K); X = cube(K); night(); return dict(eye=(.0, -7.4, 2.15), aim=(0, 0, .98), lens=88, f=2.4, foc=(0, -.40, .8), X=X)
CLOSE = 8                                                            # 説明の寄りで使う、とけぐあい
def close(K): C = glass1(K); glass_step(C["X"], CLOSE); return {**C, "eye": (.0, -7.4, 1.80), "aim": (0, 0, 1.10), "lens": 158, "f": 4., "foc": (0, -.30, 1.1)}
def glass_step(X, i):
    e, o, q = X; r = sh.melt_r(i); on = r > 0; [setattr(c, "hide_render", not on) for c in e.children]
    if on: e.location[2] = sh.ice_z(i); put2(o, sh.cube(i)); [put2(c, sh.cube(i, r * f, 90, 60, 5.)) for c, f in zip(q, (.74, .56, .36))]
def put2(o, P):
    """outward() で点をまとめたので、近い点の並びを作り直さずに済むよう、メッシュごと差しかえる"""
    m = o.data.materials[0]; n = grid("tmp", P, m, None, True); outward(n); old = o.data; o.data = n.data; bpy.data.objects.remove(n); bpy.data.meshes.remove(old)


def letter(K, loc, yaw=0., tilt=14.):
    """封筒。立てかけてある"""
    e = empty("letter", loc, yaw, tilt); w, h = sh.LW, sh.LH; box("envb", (0, .03, h / 2), (w, .035, h), K.env, e, .012); fl = grid("flap", np.array([[(-w / 2 + .02, .008, h - .02), (0, .004, h - .02), (w / 2 - .02, .008, h - .02)], [(-w / 2 + .02, .010, h - .03), (0, .004, h * .56), (w / 2 - .02, .010, h - .03)]], float), K.env, e); fl.modifiers.new("t", "SOLIDIFY").thickness = .012; o = lathe("seal", [(1e-3, .03), (.07, .028), (.10, .018), (.108, 0)], K.wax, e, 40); o.location = (0, -.004, h * .60); o.rotation_euler[0] = rad(90); return e
def room2(K): nroom(K, 3.75); tumbler(K, (.62, 0, 0)); X = cube(K, .62); e = X[0]; letter(K, (-.50, .22, .01), 8, 13); box("lbook", (-.54, .74, .32), (1.4, .30, .64), mat("lb", (.10, .035, .05), .6, bump=.2), None, .02, rad(9)); night(); return dict(eye=(.05, -9.6, 2.35), aim=(.05, 0, 1.12), lens=72, f=2.4, foc=(.2, -.3, .7), X=e)
def room_step(e, i): [setattr(c, "hide_render", i > 0) for c in e.children]


SHOTS = dict(
    bath=dict(kit=Kitchen, build=bath, step=bath_step, n=26, border=(.10, .27, .92, .80)), edge=dict(kit=Kitchen, build=edge, step=edge_step, n=len(EDGE), border=(.05, .25, .95, .95)), fall=dict(kit=Kitchen, build=fall, step=fall_step, n=20, border=(.10, .22, .95, .86)), splat=dict(kit=Kitchen, build=splat, step=None, n=1), pile=dict(kit=Kitchen, build=pile, step=pile_step, n=13, border=(0., .27, 1., .80)),
    room1=dict(kit=Kitchen, build=lambda K: strobe(K), step=None, n=1), tall=dict(kit=Kitchen, build=tall, step=None, n=1, res=(1080, TALLPX)), spin=dict(kit=Kitchen, build=spin, step=spin_step, n=36, res=(480, 480), alpha=True),
    glass=dict(kit=Night, build=glass1, step=glass_step, n=sh.MELT, border=(.16, .28, .84, .80), clear=True), close=dict(kit=Night, build=close, step=None, n=1, clear=True), night=dict(kit=Night, build=room2, step=room_step, n=2, clear=True))
def strobe(K): room(K); table(K, TZ, 6.2, 5.); jam(K, (1.35, .62, TZ), 6); daylight(); return dict(eye=(.0, -21, 5.3), aim=(0, 0, 4.25), lens=70, f=2.6, foc=(0, -.4, 4), X=None)


def main():
    a = sys.argv[1:]; opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d; out = a[0]; nm, _, rg = a[1].partition(":"); Q = SHOTS[nm]; res = Q.get("res", (W, H))
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; c.samples = opt("--spp", 30); c.use_adaptive_sampling = True; c.adaptive_threshold = opt("--thr", .06); c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; tr = Q.get("clear"); c.max_bounces = 14 if tr else 6; c.diffuse_bounces = 3; c.glossy_bounces = 4; c.transmission_bounces = 12 if tr else 2; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6; s.render.use_persistent_data = True
    if "--threads" in a: s.render.threads_mode = "FIXED"; s.render.threads = opt("--threads", 4)
    k = opt("--size", 1.0); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = *res, int(round(k * 100)); f = s.render.image_settings; f.media_type = "MULTI_LAYER_IMAGE"; f.file_format = "OPEN_EXR_MULTILAYER"; f.color_depth = "16"; f.exr_codec = "DWAA"; s.render.film_transparent = bool(Q.get("alpha")); v = s.view_layers[0].aovs.add(); v.name = "liq"; v.type = "VALUE"
    C = Q["build"](Q["kit"]()); X = C["X"]; cd = bpy.data.cameras.new("c"); cam = link(bpy.data.objects.new("c", cd)); s.camera = cam; q = (Vector(C["aim"]) - Vector(C["eye"])).to_track_quat("-Z", "Y"); cam.matrix_world = Matrix.Translation(C["eye"]) @ q.to_matrix().to_4x4(); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36; cd.clip_end = 200
    if "ortho" in C: cd.type = "ORTHO"; cd.ortho_scale = C["ortho"]
    else: cd.lens = C["lens"]; cd.dof.use_dof = True; cd.dof.aperture_fstop = C["f"] * .1; cd.dof.focus_distance = -(cam.matrix_world.inverted() @ Vector(C["foc"])).z
    J = {"view": np.array(cam.matrix_world.inverted()).tolist(), "res": res, "border": Q.get("border"), **({"ortho": res[1] / C["ortho"]} if "ortho" in C else {"f": cd.lens / 36 * res[1]}), "frames": {}}; os.makedirs(f"{out}/{nm}", exist_ok=True); step = Q["step"] or (lambda X, i: None); n = Q["n"]
    for i in range(n): step(X, i); bpy.context.view_layer.update(); J["frames"][i] = {o.name: [[round(float(x), 5) for x in r] for r in o.matrix_world] for o in bpy.data.objects if o.type == "EMPTY"}                 # 物の置き場所は、全コマぶん先に書く
    json.dump(J, open(f"{out}/{nm}.json", "w"))
    if "--table" in a: return
    fr = range(n)
    if rg: p, _, q = rg.partition("-"); fr = range(int(p), int(q or p) + 1, opt("--step", 1))
    for i in fr:
        p = f"{out}/{nm}/{i:05d}.exr"
        if "--keep" in a and os.path.exists(p): continue
        if Q.get("border") and "--full" not in a and i: x0, y0, x1, y1 = Q["border"]; s.render.use_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = x0, x1, 1 - y1, 1 - y0
        else: s.render.use_border = False
        T = time.time(); step(X, i); s.render.filepath = h = f"{out}/{nm}/.{i:05d}.exr"; bpy.ops.render.render(write_still=True); os.replace(h, p); print("FRAME", nm, i, round(time.time() - T, 1), "s", flush=True)


if __name__ == "__main__": main()
