import bpy
import bmesh
import math
import os
import random
from mathutils import Vector, Matrix

# =========================================================
# DEVKRAPA CORRIDOR - COMPLETE CYCLES MASTERPLAN SCRIPT
# Verified Page 23 Plot Layout + Assumed Heights Marked
# =========================================================
OUTPUT_DIR = os.path.join(os.path.expanduser("~"), "Devkrapa_Corridor_3D")
os.makedirs(OUTPUT_DIR, exist_ok=True)
BLEND_PATH = os.path.join(OUTPUT_DIR, "devkrapa_corridor_eevee_fast.blend")

AUTO_RENDER_VIEWS = False   # Change to True to auto-render all 5 high-res Cycles PNGs
RENDER_SAMPLES = 64
RENDER_RES_X = 1920
RENDER_RES_Y = 1080

random.seed(42)

def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.particles, bpy.data.cameras, bpy.data.lights):
        for item in list(block):
            block.remove(item)

def get_col(name):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col

def link_obj(obj, col_name):
    col = get_col(col_name)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj

clear_scene()

def set_bsdf(bsdf, names, val):
    for n in names:
        if n in bsdf.inputs:
            bsdf.inputs[n].default_value = val
            return

def make_pbr(name, color, roughness=0.55, metallic=0.0, bump_scale=0.0, bump_str=0.0, ior=1.45, transmission=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["IOR"].default_value = ior
    set_bsdf(bsdf, ["Specular IOR Level", "Specular"], 0.35)
    if transmission > 0.0:
        set_bsdf(bsdf, ["Transmission Weight", "Transmission"], transmission)
    if bump_scale > 0.0:
        tc = n.new("ShaderNodeTexCoord")
        ns = n.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = bump_scale
        ns.inputs["Detail"].default_value = 6.0
        bmp = n.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        l.new(tc.outputs["Object"], ns.inputs["Vector"])
        l.new(ns.outputs["Fac"], bmp.inputs["Height"])
        l.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def make_brick_pbr(name, c1, c2, mortar=(0.76, 0.74, 0.70, 1.0), scale=3.6):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = c1
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.80
    tc = n.new("ShaderNodeTexCoord")
    brk = n.new("ShaderNodeTexBrick")
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = 0.025
    brk.inputs["Color1"].default_value = c1
    brk.inputs["Color2"].default_value = c2
    brk.inputs["Mortar"].default_value = mortar
    bmp = n.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.42
    l.new(tc.outputs["Object"], brk.inputs["Vector"])
    l.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    l.new(brk.outputs["Fac"], bmp.inputs["Height"])
    l.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def make_asphalt_pbr():
    mat = bpy.data.materials.new("PBR_Asphalt")
    mat.diffuse_color = (0.18, 0.185, 0.20, 1.0)
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.145, 0.155, 1.0)
    set_bsdf(bsdf, ["Specular IOR Level", "Specular"], 0.35)
    tc = n.new("ShaderNodeTexCoord")
    ns1 = n.new("ShaderNodeTexNoise"); ns1.inputs["Scale"].default_value = 0.14; ns1.inputs["Detail"].default_value = 5.0
    rmp = n.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.44; rmp.color_ramp.elements[0].color = (0.30, 0.30, 0.30, 1.0)
    rmp.color_ramp.elements[1].position = 0.65; rmp.color_ramp.elements[1].color = (0.84, 0.84, 0.84, 1.0)
    ns2 = n.new("ShaderNodeTexNoise"); ns2.inputs["Scale"].default_value = 26.0
    bmp = n.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.15
    l.new(tc.outputs["Object"], ns1.inputs["Vector"])
    l.new(ns1.outputs["Fac"], rmp.inputs["Fac"])
    l.new(rmp.outputs["Color"], bsdf.inputs["Roughness"])
    l.new(tc.outputs["Object"], ns2.inputs["Vector"])
    l.new(ns2.outputs["Fac"], bmp.inputs["Height"])
    l.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def make_wood_pbr():
    mat = bpy.data.materials.new("PBR_WoodDeck")
    mat.diffuse_color = (0.30, 0.15, 0.06, 1.0)
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n.get("Principled BSDF"); bsdf.inputs["Roughness"].default_value = 0.36
    tc = n.new("ShaderNodeTexCoord")
    wav = n.new("ShaderNodeTexWave"); wav.inputs["Scale"].default_value = 4.0; wav.inputs["Distortion"].default_value = 2.5
    rmp = n.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].color = (0.16, 0.075, 0.032, 1.0)
    rmp.color_ramp.elements[1].color = (0.36, 0.17, 0.075, 1.0)
    l.new(tc.outputs["Object"], wav.inputs["Vector"])
    l.new(wav.outputs["Fac"], rmp.inputs["Fac"])
    l.new(rmp.outputs["Color"], bsdf.inputs["Base Color"])
    return mat

def make_water_shader():
    mat = bpy.data.materials.new("Shader_Water")
    mat.diffuse_color = (0.25, 0.65, 0.90, 1.0)
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.78, 0.93, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.03
    bsdf.inputs["IOR"].default_value = 1.333
    set_bsdf(bsdf, ["Transmission Weight", "Transmission"], 0.95)
    tc = n.new("ShaderNodeTexCoord")
    wav = n.new("ShaderNodeTexWave"); wav.wave_type = 'RINGS'; wav.inputs["Scale"].default_value = 6.0; wav.inputs["Distortion"].default_value = 3.0
    ns = n.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 15.0
    add = n.new("ShaderNodeMath"); add.operation = 'ADD'
    bmp = n.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.25
    l.new(tc.outputs["Object"], wav.inputs["Vector"])
    l.new(tc.outputs["Object"], ns.inputs["Vector"])
    l.new(wav.outputs["Fac"], add.inputs[0])
    l.new(ns.outputs["Fac"], add.inputs[1])
    l.new(add.outputs["Value"], bmp.inputs["Height"])
    l.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def make_emissive(name, color, strength):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    set_bsdf(bsdf, ["Emission Color", "Emission"], (*color, 1.0))
    set_bsdf(bsdf, ["Emission Strength"], strength)
    return mat

mat_asphalt      = make_asphalt_pbr()
mat_stone        = make_brick_pbr("PBR_StoneCladding", (0.58, 0.54, 0.45, 1.0), (0.43, 0.39, 0.33, 1.0), (0.24, 0.21, 0.18, 1.0), 2.2)
mat_red_brick    = make_brick_pbr("PBR_ExposedRedBrick", (0.56, 0.22, 0.14, 1.0), (0.42, 0.15, 0.10, 1.0), (0.76, 0.74, 0.70, 1.0), 4.2)
mat_wood         = make_wood_pbr()
mat_water        = make_water_shader()
mat_outer_grass  = make_pbr("PBR_OuterGrass", (0.20, 0.28, 0.09), 0.94, 0.0, 10.0, 0.18)
mat_plot_grass   = make_pbr("PBR_PlotGrass",  (0.18, 0.30, 0.08), 0.92, 0.0, 14.0, 0.20)
mat_lawn         = make_pbr("PBR_Lawn",       (0.14, 0.27, 0.07), 0.90, 0.0, 20.0, 0.22)
mat_hedge        = make_pbr("PBR_Hedge",      (0.07, 0.17, 0.045), 0.95, 0.0, 24.0, 0.35)
mat_concrete     = make_pbr("PBR_Concrete",   (0.76, 0.75, 0.72), 0.72, 0.0, 12.0, 0.12)
mat_stucco_cream = make_pbr("PBR_StuccoCream",(0.86, 0.82, 0.74), 0.68, 0.0, 16.0, 0.08)
mat_stucco_grey  = make_pbr("PBR_StuccoGrey", (0.32, 0.34, 0.37), 0.70, 0.0, 16.0, 0.08)
mat_stucco_sage  = make_pbr("PBR_StuccoSage", (0.52, 0.58, 0.50), 0.72, 0.0, 16.0, 0.08)
mat_glass        = make_pbr("PBR_ArchGlass",  (0.40, 0.65, 0.82), 0.05, 0.0, 0.0, 0.0, ior=1.52, transmission=0.88)
mat_leaf_glass   = make_pbr("PBR_LeafGlass",  (0.08, 0.18, 0.42), 0.08, 0.1, 0.0, 0.0, ior=1.50, transmission=0.65)
mat_footpath     = make_pbr("PBR_Footpath",   (0.60, 0.57, 0.52), 0.80, 0.0, 10.0, 0.16)
mat_plaza_white  = make_pbr("PBR_PlazaWhite", (0.84, 0.83, 0.80), 0.50)
mat_plaza_grey   = make_pbr("PBR_PlazaGrey",  (0.66, 0.65, 0.63), 0.60)
mat_plot_line    = make_pbr("PBR_PlotLine",   (0.92, 0.93, 0.90), 0.75)
mat_lane_white   = make_pbr("PBR_LaneMark",   (0.95, 0.95, 0.93), 0.65)
mat_gate_tan     = make_pbr("PBR_GateTan",    (0.62, 0.54, 0.44), 0.36, 0.18)
mat_dark_metal   = make_pbr("PBR_DarkMetal",  (0.08, 0.09, 0.10), 0.28, 0.88)
mat_tower_body   = make_pbr("PBR_TowerBody",  (0.18, 0.19, 0.20), 0.72)
mat_tower_cap    = make_pbr("PBR_TowerCap",   (0.74, 0.42, 0.26), 0.50)
mat_temple_roof  = make_pbr("PBR_TempleRoof", (0.10, 0.14, 0.22), 0.35, 0.45)
mat_stp_tank     = make_pbr("PBR_STPTank",    (0.45, 0.48, 0.50), 0.55, 0.3)
mat_trunk        = make_pbr("PBR_Bark",       (0.22, 0.14, 0.08), 0.92)
mat_tree_leaf    = make_pbr("PBR_Foliage",    (0.11, 0.28, 0.06), 0.86)
mat_flower_red   = make_pbr("PBR_Gulmohar",   (0.80, 0.14, 0.12), 0.75)
mat_car_white    = make_pbr("PBR_CarWhite",   (0.90, 0.91, 0.92), 0.15, 0.35)
mat_car_silver   = make_pbr("PBR_CarSilver",  (0.55, 0.58, 0.62), 0.18, 0.75)
mat_car_navy     = make_pbr("PBR_CarNavy",    (0.08, 0.16, 0.34), 0.15, 0.55)
mat_label_dark   = make_pbr("PBR_LabelText",  (0.10, 0.10, 0.10), 0.80)
mat_warm_led     = make_emissive("Emit_WarmLED",  (1.0, 0.85, 0.52), 8.0)
mat_tower_glow   = make_emissive("Emit_TowerRing",(1.0, 0.82, 0.20), 10.0)
mat_window_glow  = make_emissive("Emit_Interior", (1.0, 0.88, 0.62), 2.5)

UNIT_BOX = bpy.data.meshes.new("Inst_UnitBox")
bm_u = bmesh.new(); bmesh.ops.create_cube(bm_u, size=1.0); bm_u.to_mesh(UNIT_BOX); bm_u.free()
UNIT_BOX.materials.append(None)

def spawn_box(name, loc, scale, mat, col_name, rot=(0, 0, 0), bevel=0.0):
    if bevel > 0.0:
        mesh = bpy.data.meshes.new(name + "_M")
        b = bmesh.new(); bmesh.ops.create_cube(b, size=1.0)
        bmesh.ops.scale(b, vec=Vector(scale), verts=b.verts)
        bmesh.ops.bevel(b, geom=b.edges[:], offset=bevel, segments=2, affect='EDGES')
        b.to_mesh(mesh); b.free()
        obj = bpy.data.objects.new(name, mesh)
        obj.location, obj.rotation_euler = loc, rot
        obj.data.materials.append(mat)
    else:
        obj = bpy.data.objects.new(name, UNIT_BOX)
        obj.location, obj.scale, obj.rotation_euler = loc, scale, rot
        obj.material_slots[0].link = 'OBJECT'
        obj.material_slots[0].material = mat
    return link_obj(obj, col_name)

def make_poly(name, pts_2d, z_base, height, mat, col_name):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    b = bmesh.new()
    verts = [b.verts.new((x, y, z_base)) for (x, y) in pts_2d]
    b.faces.new(verts); b.faces.ensure_lookup_table()
    ret = bmesh.ops.extrude_face_region(b, geom=[b.faces[0]])
    top = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(b, vec=Vector((0, 0, height)), verts=top)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(mesh); b.free()
    obj.data.materials.append(mat)
    return link_obj(obj, col_name)

def make_line(name, p1, p2, width, z, mat, col_name):
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    L = math.hypot(dx, dy)
    if L < 0.05: return None
    return spawn_box(name, ((p1[0]+p2[0])*0.5, (p1[1]+p2[1])*0.5, z), (L, width, 0.025), mat, col_name, rot=(0, 0, math.atan2(dy, dx)))

def add_plot_label(text, x, y, size=1.4):
    bpy.ops.object.text_add(location=(x, y, 0.12))
    t = bpy.context.active_object
    t.name = f"Label_{text}"; t.data.body = str(text); t.data.size = size
    t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'
    t.data.materials.append(mat_label_dark)
    return link_obj(t, "11_Plot_Labels")

DIAG_SLOPE = math.tan(math.radians(22.0))
FRONT_SLOPE = -0.075
def y_front(x):  return -3.0 + FRONT_SLOPE * x
def y_diag_c(x): return 88.0 + DIAG_SLOPE * x
def y_diag_s(x): return y_diag_c(x) - 10.2
def y_diag_n(x): return y_diag_c(x) + 10.2

# Terrain & Roads
spawn_box("Outer_Terrain", (0, 105, -0.06), (260, 320, 0.12), mat_outer_grass, "01_Terrain")
spawn_box("Front_30m_Road", (0, -18.0, 0.02), (240, 30.0, 0.04), mat_asphalt, "02_Roads", rot=(0, 0, math.atan(FRONT_SLOPE)))
spawn_box("Front_Divider", (0, -18.0, 0.07), (240, 1.4, 0.10), mat_lawn, "02_Roads", rot=(0, 0, math.atan(FRONT_SLOPE)))
for lx in range(-96, 98, 9):
    spawn_box(f"FDashA_{lx}", (lx, -10.5 + FRONT_SLOPE * lx, 0.046), (3.4, 0.20, 0.01), mat_lane_white, "02_Roads", rot=(0, 0, math.atan(FRONT_SLOPE)))
    spawn_box(f"FDashB_{lx}", (lx, -25.5 + FRONT_SLOPE * lx, 0.046), (3.4, 0.20, 0.01), mat_lane_white, "02_Roads", rot=(0, 0, math.atan(FRONT_SLOPE)))

for rx, tag in [(-21.5, "West9m"), (21.5, "East9m")]:
    spawn_box(f"Road_{tag}", (rx, 108, 0.03), (9.0, 224, 0.04), mat_asphalt, "02_Roads")
    spawn_box(f"Footpath_{tag}_L", (rx - 5.1, 108, 0.055), (1.2, 224, 0.07), mat_footpath, "02_Roads")
    spawn_box(f"Footpath_{tag}_R", (rx + 5.1, 108, 0.055), (1.2, 224, 0.07), mat_footpath, "02_Roads")

spawn_box("Road_7_5m_Cross", (0, 38.0, 0.035), (34, 7.5, 0.04), mat_asphalt, "02_Roads")
spawn_box("Road_West_Branch", (-46, 126, 0.032), (42, 7.5, 0.04), mat_asphalt, "02_Roads")
spawn_box("Road_Top_East_H", (39.5, 218, 0.035), (44, 7.5, 0.04), mat_asphalt, "02_Roads")
spawn_box("Road_Top_East_V", (58.0, 166, 0.035), (7.5, 112, 0.04), mat_asphalt, "02_Roads")
spawn_box("Road_Diagonal", (0, 88.0, 0.04), (240, 18.0, 0.04), mat_asphalt, "02_Roads", rot=(0, 0, math.radians(22.0)))

for mx, tag in [(-36.0, "W"), (36.0, "E")]:
    my = y_diag_c(mx)
    spawn_box(f"Median_Curb_{tag}", (mx, my, 0.09), (14.0, 4.6, 0.14), mat_footpath, "02_Roads", rot=(0, 0, math.radians(22.0)))
    spawn_box(f"Median_Grass_{tag}", (mx, my, 0.13), (12.4, 3.2, 0.12), mat_lawn, "02_Roads", rot=(0, 0, math.radians(22.0)))

# Boundary Wall & Twin Gates
for sx, w in [(-44, 32), (0, 26), (44, 32)]:
    sy = y_front(sx)
    spawn_box(f"FrontWall_Base_{sx}", (sx, sy, 0.75), (w, 0.5, 1.5), mat_stone, "03_Boundary_Gates")
    for i in range(int(-w/2)+1, int(w/2), 1):
        spawn_box(f"FrontLouver_{sx}_{i}", (sx + i, sy, 2.0), (0.09, 0.15, 2.2), mat_dark_metal, "03_Boundary_Gates")

def build_gate(prefix, xc, yc):
    for i, (dx, dy, ang) in enumerate([(-5.2, -2.4, -14), (5.2, -2.4, 14), (-5.2, 2.4, -14), (5.2, 2.4, 14)]):
        spawn_box(f"{prefix}_Leg_{i}", (xc + dx, yc + dy, 4.1), (1.0, 1.2, 8.6), mat_gate_tan, "03_Boundary_Gates", rot=(0, math.radians(ang), 0), bevel=0.05)
    spawn_box(f"{prefix}_BeamF", (xc, yc - 2.6, 8.2), (14.4, 0.85, 1.2), mat_gate_tan, "03_Boundary_Gates", bevel=0.05)
    spawn_box(f"{prefix}_BeamB", (xc, yc + 2.6, 8.2), (14.4, 0.85, 1.2), mat_gate_tan, "03_Boundary_Gates", bevel=0.05)
    spawn_box(f"{prefix}_BeamL", (xc - 6.8, yc, 8.2), (0.85, 5.8, 1.2), mat_gate_tan, "03_Boundary_Gates", bevel=0.05)
    spawn_box(f"{prefix}_BeamR", (xc + 6.8, yc, 8.2), (0.85, 5.8, 1.2), mat_gate_tan, "03_Boundary_Gates", bevel=0.05)
    for gx in range(-6, 7, 1):
        spawn_box(f"{prefix}_TrX_{gx}", (xc + gx, yc, 7.7), (0.08, 5.0, 0.12), mat_dark_metal, "03_Boundary_Gates")
    for gy in range(-2, 3, 1):
        spawn_box(f"{prefix}_TrY_{gy}", (xc, yc + gy, 7.7), (12.6, 0.08, 0.12), mat_dark_metal, "03_Boundary_Gates")
    for lx in [-4, 0, 4]:
        spawn_box(f"{prefix}_LED_{lx}", (xc + lx, yc, 7.6), (0.35, 0.35, 0.05), mat_warm_led, "03_Boundary_Gates")

build_gate("Gate_West", -21.5, y_front(-21.5))
build_gate("Gate_East",  21.5, y_front(21.5))

# 5 Distinct Architectural Villa Archetypes (Pure bmesh, Exposed Red Brick + Stucco + Wood)
def build_villa_template(name, wall_mat, accent_mat, style_idx=0):
    mesh = bpy.data.meshes.new(name)
    mats = [mat_concrete, wall_mat, accent_mat, mat_glass, mat_window_glow, mat_dark_metal, mat_red_brick, mat_wood]
    for m in mats:
        mesh.materials.append(m)
    b = bmesh.new()
    def add_part(loc, scale, mat_idx):
        mx = Matrix.Translation(loc) @ Matrix.Diagonal((*scale, 1.0))
        ret = bmesh.ops.create_cube(b, size=1.0, matrix=mx)
        vs = set(ret["verts"])
        for f in b.faces:
            if all(v in vs for v in f.verts):
                f.material_index = mat_idx

    add_part((0, 0, 0.25),      (1.00, 1.00, 0.50), 0)
    add_part((0, 0.05, 1.90),   (0.92, 0.82, 3.00), 6 if style_idx in (0, 2) else 1)
    add_part((0, -0.04, 4.90),  (0.96, 0.88, 3.00), 2)
    add_part((0, -0.06, 6.50),  (1.02, 0.94, 0.25), 0)
    add_part((0, -0.06, 6.90),  (0.98, 0.90, 0.65), 1)
    # Brick/Wood accent pier
    add_part((-0.38, -0.44, 3.4), (0.18, 0.14, 6.2), 6 if style_idx != 3 else 7)
    add_part((0, -0.37, 2.00),  (0.50, 0.06, 1.80), 3)
    add_part((0, -0.34, 2.00),  (0.46, 0.04, 1.70), 4)
    add_part((0, -0.49, 5.00),  (0.62, 0.06, 1.80), 3)
    add_part((0, -0.46, 5.00),  (0.58, 0.04, 1.70), 4)
    add_part((0, -0.52, 3.85),  (0.74, 0.05, 0.90), 5)

    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(mesh); b.free()
    return mesh

VILLA_MESHES = [
    build_villa_template("Villa_BrickCream", mat_stucco_cream, mat_concrete, 0),
    build_villa_template("Villa_Charcoal",   mat_concrete, mat_stucco_grey, 1),
    build_villa_template("Villa_RedBrick",   mat_red_brick, mat_stucco_cream, 2),
    build_villa_template("Villa_TimberSage", mat_stucco_cream, mat_stucco_sage, 3),
    build_villa_template("Villa_ModernStone",mat_stone, mat_stucco_grey, 4),
]

def populate_plot_strip(prefix, x_min, x_max, y0, y1, labels, facing_deg=0, build_houses=True):
    n = len(labels)
    if n == 0: return
    pts = [(x_min, y0), (x_max, y0), (x_max, y1), (x_min, y1)]
    make_poly(f"{prefix}_Base", pts, 0.01, 0.05, mat_plot_grass, "04_Plots")
    for i in range(4):
        make_line(f"{prefix}_Border_{i}", pts[i], pts[(i+1)%4], 0.14, 0.072, mat_plot_line, "04_Plots")
    step = (y1 - y0) / n
    w = abs(x_max - x_min)
    for i, lbl in enumerate(labels):
        ya = y0 + i * step; yc = ya + step * 0.5; xc = (x_min + x_max) * 0.5
        if i > 0:
            make_line(f"{prefix}_Cut_{i}", (x_min, ya), (x_max, ya), 0.12, 0.072, mat_plot_line, "04_Plots")
        add_plot_label(lbl, xc, yc, size=min(1.5, step * 0.35))
        if build_houses and step >= 3.2 and w >= 5.5:
            v_mesh = VILLA_MESHES[hash(str(lbl)) % len(VILLA_MESHES)]
            h_obj = bpy.data.objects.new(f"House_Plot_{lbl}", v_mesh)
            h_obj.location = (xc, yc, 0.06)
            h_obj.rotation_euler = (0, 0, math.radians(facing_deg))
            sx = (w - 2.2) if facing_deg in (0, 180) else (step - 1.6)
            sy = (step - 1.6) if facing_deg in (0, 180) else (w - 2.2)
            h_obj.scale = (max(3.0, sx * 0.80), max(3.0, sy * 0.80), random.uniform(0.92, 1.12))
            link_obj(h_obj, "05_Residential_Houses")

populate_plot_strip("BotCenter_L", -15.8, 0.0, 6.0, 34.0, [32, 33, 34, 35, 36, 37, 38], facing_deg=90)
populate_plot_strip("BotCenter_R",  0.0, 15.8, 6.0, 34.0, [27, 26, 25, 24, 23, 22, 21], facing_deg=-90)
populate_plot_strip("Front_Comm_C", -15.8, 15.8, -1.5, 6.0, ["SR31-30-29-SR28"], facing_deg=0, build_houses=True)
populate_plot_strip("Block2_East", 27.2, 44.6, 5.5, 92.0, list(range(3, 19)), facing_deg=90)
populate_plot_strip("Front_Comm_E", 27.2, 44.6, -4.5, 5.5, ["SR2-SR1"], facing_deg=0, build_houses=True)
populate_plot_strip("West_South", -44.2, -27.2, 5.5, 68.0, list(range(49, 39, -1)), facing_deg=-90)
populate_plot_strip("Front_Comm_W", -44.2, -27.2, -1.0, 5.5, ["SR51-SR50"], facing_deg=0, build_houses=True)
populate_plot_strip("West_Mid",   -40.2, -27.2, 92.0, 121.0, [52, 53, 54, 55], facing_deg=-90)
populate_plot_strip("West_North", -40.2, -27.2, 131.0, 212.0, list(range(56, 70)), facing_deg=-90)
populate_plot_strip("Block5_L", -15.8, 0.0, 102.0, 146.0, [84, 83, 82, 81, 80, 79, 78], facing_deg=90)
populate_plot_strip("Block5_R",  0.0, 15.8, 108.0, 146.0, [85, 86, 87, 88, 89, 90], facing_deg=-90)
populate_plot_strip("Block6_L", -15.8, 0.0, 174.0, 218.0, [77, 76, 75, 74, 73, 72, 71], facing_deg=90)
populate_plot_strip("Block6_R",  0.0, 15.8, 174.0, 218.0, [91, 92, 93, 94, 95, 96, 97], facing_deg=-90)
populate_plot_strip("Block6E_L", 27.2, 39.4, 122.0, 213.0, list(range(113, 98, -1)), facing_deg=90)
populate_plot_strip("Block6E_R", 39.4, 51.0, 128.0, 213.0, ["L1","L2","L3","L4","L5","L6","E1","E2","E3","E4","E5","E6","E7","E8","E9","E10"], facing_deg=-90)

# STP, Parks, Water Tower, Reduced-Footprint Fountain & Garden-1
spawn_box("STP_Pad", (-34.0, 218.0, 0.12), (13.0, 10.0, 0.24), mat_concrete, "06_Amenities")
for tx in [-37.0, -31.0]:
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=2.2, depth=2.6, location=(tx, 218.0, 1.4))
    tk = link_obj(bpy.context.active_object, "06_Amenities"); tk.name = f"STP_Tank_{tx}"; tk.data.materials.append(mat_stp_tank)
add_plot_label("S.T.P.", -34.0, 224.0, 1.8)

spawn_box("Park4_Lawn", (-34.0, 74.0, 0.08), (13.0, 9.0, 0.12), mat_lawn, "06_Amenities")
spawn_box("Park3_Lawn", (39.0, 114.0, 0.08), (18.0, 11.0, 0.12), mat_lawn, "06_Amenities", rot=(0, 0, math.radians(22.0)))
spawn_box("Park2_Lawn", (0, 160.0, 0.08), (30.5, 26.5, 0.12), mat_lawn, "06_Amenities")
spawn_box("WaterTower_Shaft", (8.0, 165.0, 6.5), (5.5, 5.5, 13.0), mat_tower_body, "06_Amenities", bevel=0.08)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=3.8, depth=3.2, location=(8.0, 165.0, 14.5))
wt = link_obj(bpy.context.active_object, "06_Amenities"); wt.name = "WaterTower_Tank"; wt.data.materials.append(mat_plaza_white)
bpy.ops.mesh.primitive_torus_add(major_radius=4.1, minor_radius=0.22, location=(8.0, 165.0, 15.8))
wg = link_obj(bpy.context.active_object, "06_Amenities"); wg.name = "WaterTower_LED"; wg.data.materials.append(mat_tower_glow)
bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=5.0, depth=1.6, location=(8.0, 165.0, 16.8))
wc = link_obj(bpy.context.active_object, "06_Amenities"); wc.name = "WaterTower_Cap"; wc.data.materials.append(mat_tower_cap)

# Reduced-footprint Elegant Lotus Roundabout & Fountain
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=9.2, depth=0.07, location=(0, 88.0, 0.06))
rb = link_obj(bpy.context.active_object, "06_Amenities"); rb.name = "Lotus_Base"; rb.data.materials.append(mat_plaza_white)
bpy.ops.mesh.primitive_torus_add(major_radius=8.9, minor_radius=0.22, location=(0, 88.0, 0.11))
rr = link_obj(bpy.context.active_object, "06_Amenities"); rr.name = "Lotus_Ring"; rr.data.materials.append(mat_dark_metal)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=2.7, depth=0.60, location=(0, 88.0, 0.34))
fb = link_obj(bpy.context.active_object, "06_Amenities"); fb.name = "Fountain_Basin"; fb.data.materials.append(mat_plaza_white)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=2.45, depth=0.08, location=(0, 88.0, 0.58))
fw = link_obj(bpy.context.active_object, "06_Amenities"); fw.name = "Fountain_Water"; fw.data.materials.append(mat_water)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1.5, location=(0, 88.0, 1.9))
fd = link_obj(bpy.context.active_object, "06_Amenities"); fd.name = "Fountain_Jet"; fd.scale = (0.8, 0.8, 1.35); fd.data.materials.append(mat_water)

# Garden-1
g1_pts = [(-15.5, 42.2), (15.5, 42.2), (15.5, y_diag_s(15.5) - 0.8), (-15.5, y_diag_s(-15.5) - 0.8)]
make_poly("Garden1_Base", g1_pts, 0.02, 0.10, mat_plaza_white, "06_Amenities")
g1_lawn = make_poly("Garden1_Lawn", [(-13.5, 56.0), (13.5, 62.0), (13.5, 70.0), (-13.5, 70.0)], 0.06, 0.10, mat_lawn, "06_Amenities")
spawn_box("Temple_Plinth", (8.0, 74.0, 0.30), (4.6, 4.6, 0.45), mat_plaza_white, "06_Amenities")
for cx in [-1.7, 1.7]:
    for cy in [-1.7, 1.7]:
        spawn_box(f"Temple_Col_{cx}_{cy}", (8.0+cx, 74.0+cy, 1.9), (0.3, 0.3, 2.8), mat_dark_metal, "06_Amenities")
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=3.5, depth=2.0, location=(8.0, 74.0, 4.1), rotation=(0, 0, math.radians(45)))
tr = link_obj(bpy.context.active_object, "06_Amenities"); tr.name = "Temple_Roof"; tr.data.materials.append(mat_temple_roof)

for i in range(8):
    t = i / 7.0
    lx = -12.5 + t * 25.0
    ly = 51.0 + t * 12.0 + math.sin(t * math.pi * 1.3) * 1.6
    rz = math.radians(24 + math.cos(t * math.pi) * 12)
    spawn_box(f"G1_Wall_{i}", (lx, ly - 0.5, 1.5), (3.0, 0.55, 3.0), mat_stone, "06_Amenities", rot=(0, 0, rz))
    spawn_box(f"G1_Pole_{i}", (lx, ly + 0.6, 2.0), (0.22, 0.22, 4.0), mat_dark_metal, "06_Amenities")
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=2.6, depth=0.06, location=(lx, ly, 4.05))
    lf = link_obj(bpy.context.active_object, "06_Amenities"); lf.name = f"G1_Leaf_{i}"; lf.scale = (1.3, 0.62, 1.0); lf.rotation_euler = (0, 0, rz); lf.data.materials.append(mat_leaf_glass)

for dx, dy in [(-8, 46), (0, 48), (8, 47), (-4, 52), (5, 53)]:
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=2.4, depth=0.45, location=(dx, dy, 0.34))
    dk = link_obj(bpy.context.active_object, "06_Amenities"); dk.name = f"G1_Deck_{dx}_{dy}"; dk.data.materials.append(mat_wood)

# Streetlights strictly on road edges
for ly in range(8, 214, 18):
    if abs(ly - y_diag_c(-21.5)) > 14:
        for sx, sd in [(-26.5, 1), (-16.5, -1)]:
            spawn_box(f"SL_P_{sx}_{ly}", (sx, ly, 2.75), (0.18, 0.18, 5.5), mat_dark_metal, "07_StreetLights")
            spawn_box(f"SL_A_{sx}_{ly}", (sx + sd*0.55, ly, 5.48), (1.1, 0.2, 0.1), mat_dark_metal, "07_StreetLights")
            spawn_box(f"SL_L_{sx}_{ly}", (sx + sd*0.65, ly, 5.40), (0.85, 0.15, 0.05), mat_warm_led, "07_StreetLights")
    if abs(ly - y_diag_c(21.5)) > 14:
        for sx, sd in [(16.5, 1), (26.5, -1)]:
            spawn_box(f"SL_P_{sx}_{ly}", (sx, ly, 2.75), (0.18, 0.18, 5.5), mat_dark_metal, "07_StreetLights")
            spawn_box(f"SL_A_{sx}_{ly}", (sx + sd*0.55, ly, 5.48), (1.1, 0.2, 0.1), mat_dark_metal, "07_StreetLights")
            spawn_box(f"SL_L_{sx}_{ly}", (sx + sd*0.65, ly, 5.40), (0.85, 0.15, 0.05), mat_warm_led, "07_StreetLights")

# Instanced Trees & Vehicles
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.22, depth=2.8, location=(0, 0, -50))
TRUNK_M = bpy.context.active_object.data; TRUNK_M.materials.append(mat_trunk); bpy.data.objects.remove(bpy.context.active_object)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.6, location=(0, 0, -50))
LEAF_G = bpy.context.active_object.data; LEAF_G.materials.append(mat_tree_leaf); bpy.data.objects.remove(bpy.context.active_object)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.3, location=(0, 0, -50))
LEAF_R = bpy.context.active_object.data; LEAF_R.materials.append(mat_flower_red); bpy.data.objects.remove(bpy.context.active_object)

def spawn_tree(x, y, s=1.0, red=False):
    t = bpy.data.objects.new(f"Tree_T_{x}_{y}", TRUNK_M)
    t.location = (x, y, 1.4*s); t.scale = (s, s, s); link_obj(t, "08_Trees")
    for i, (ox, oy, oz, sc) in enumerate([(0,0,3.8,1.0), (0.9,0.5,3.2,0.75), (-0.8,0.4,3.3,0.75)]):
        f = bpy.data.objects.new(f"Tree_F_{x}_{y}_{i}", LEAF_R if (red and i==1) else LEAF_G)
        f.location = (x+ox*s, y+oy*s, oz*s); f.scale = (s*sc, s*sc, s*sc); link_obj(f, "08_Trees")

for ty in range(10, 215, 14):
    spawn_tree(-48.0, ty, 1.25, red=(ty % 28 == 10))
    spawn_tree(64.0,  ty, 1.25, red=(ty % 28 == 24))

def spawn_car(name, x, y, rot_deg, mat_body):
    rad = math.radians(rot_deg)
    spawn_box(f"{name}_Body", (x, y, 0.55), (1.85, 4.3, 0.75), mat_body, "09_Vehicles", rot=(0, 0, rad), bevel=0.08)
    spawn_box(f"{name}_Cabin", (x, y, 1.12), (1.55, 2.2, 0.55), mat_glass, "09_Vehicles", rot=(0, 0, rad), bevel=0.06)

spawn_car("Car_1", -21.5, 18.0, 0, mat_car_white)
spawn_car("Car_2",  21.5, 42.0, 180, mat_car_silver)
spawn_car("Car_3", -12.0, -14.0, 90, mat_car_navy)

# Cycles + Nishita Sky + AgX + Compositor Bloom
scene = bpy.context.scene
engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in engines else 'BLENDER_EEVEE'
scene.cycles.device = 'CPU'
scene.cycles.samples = RENDER_SAMPLES
scene.cycles.use_denoising = True
scene.render.resolution_x = RENDER_RES_X
scene.render.resolution_y = RENDER_RES_Y

world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
scene.world = world; world.use_nodes = True
wn, wl = world.node_tree.nodes, world.node_tree.links; wn.clear()
sky = wn.new("ShaderNodeTexSky"); sky.sky_type = 'NISHITA'
bg = wn.new("ShaderNodeBackground")
out = wn.new("ShaderNodeOutputWorld")
wl.new(sky.outputs["Color"], bg.inputs["Color"])
wl.new(bg.outputs["Background"], out.inputs["Surface"])

def set_lighting(mode="DAYLIGHT"):
    if mode == "EVENING":
        sky.sun_elevation = math.radians(7.0); sky.sun_rotation = math.radians(225.0); bg.inputs["Strength"].default_value = 0.25
    else:
        sky.sun_elevation = math.radians(38.0); sky.sun_rotation = math.radians(150.0); bg.inputs["Strength"].default_value = 0.85

set_lighting("DAYLIGHT")

try:
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    scene.view_settings.view_transform = 'Filmic'

cameras = {}
for cname, loc, rot, lens in [
    ("Cam_Aerial_Masterplan", (78, -58, 95),    (math.radians(52), 0, math.radians(38)), 28),
    ("Cam_TopDown",           (4, 102, 310),    (0, 0, 0),                               35),
    ("Cam_Entrance",          (-2, -46, 8.0),   (math.radians(82), 0, math.radians(-2)), 26),
    ("Cam_Street_Level",      (-21.5, 22, 2.2), (math.radians(88), 0, math.radians(-4)), 28),
    ("Cam_Evening",           (-32, 46, 12.0),  (math.radians(74), 0, math.radians(-38)), 28),
]:
    bpy.ops.object.camera_add(location=loc, rotation=rot)
    c = link_obj(bpy.context.active_object, "10_Cameras")
    c.name = cname; c.data.lens = lens; c.data.clip_end = 1000.0
    cameras[cname] = c

scene.camera = cameras["Cam_Aerial_Masterplan"]
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        for space in area.spaces:
            if space.type == 'VIEW_3D':
                space.clip_end = 2000.0

bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
print(f"SUCCESS! Saved: {BLEND_PATH}")

if AUTO_RENDER_VIEWS:
    for cam_name, mode, fn in [
        ("Cam_Aerial_Masterplan", "DAYLIGHT", "01_aerial_masterplan.png"),
        ("Cam_TopDown", "DAYLIGHT", "02_top_down.png"),
        ("Cam_Entrance", "DAYLIGHT", "03_entrance.png"),
        ("Cam_Street_Level", "DAYLIGHT", "04_street_level.png"),
        ("Cam_Evening", "EVENING", "05_evening_view.png"),
    ]:
        set_lighting(mode); scene.camera = cameras[cam_name]
        scene.render.filepath = os.path.join(OUTPUT_DIR, fn)
        bpy.ops.render.render(write_still=True)
