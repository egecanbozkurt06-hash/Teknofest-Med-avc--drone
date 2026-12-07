"""Teknofest 7-inch Avci Drone V8: Gercek Olculu Detayli 3D & Guc/CG Senkron Modeli.

AVCI_IHA_On_Tasarim_ve_Sistem_Ozeti.md (Onumuzdeki Tasarim Revizyonu) ile %100 senkronizedir.
Blender 2.8x - 4.x surumlerinin tamaminda calisacak sekilde optimize edilmistir.
Olcek: 1 Blender birimi = 1 metre. Referans (0,0,0) = 4 motor geometrik merkezi, kol duzlemi Z = 0.

Surum V8 Yenilikleri (V7'ye Gore):
- Gercek 295 mm capraz HSKRC Mark4 7" sasi: 4 adet capraz 5 mm 3K karbon kol, 22 mm kirmizi eloksalli
  standoff'lar, on kamera yan plakalari ve 4 kose inis takozu (AUW = 1.680 g, CG_y = -0.57 mm).
- 4x Emax ECO II 2807 1300KV fircasiz motor (gorunur bakir sargilar, 19x19 mm M3 civata, 3-faz kablo)
  ve gercek 3-kanatli bukumlu HQProp 7040 CW/CCW pervaneler (R = 88.9 mm).
- SpeedyBee F405 V4 60A Stack + 2x FPV UBEC 5V 3A (2-6S) cift izole regulator + filtre kapasitoru.
- Raspberry Pi 5 (4GB, gercek 56x85 mm) + Aktif Aluminyum Sogutucu (7 kanatcik + fan) + 40-pin GPIO.
- Hafif TTL LoRa: EBYTE E220-900T30D (9.1 g, 24x43 mm) + 4 ince UART kablo + 868MHz SMA anten.
- 2.4 GHz RF/Wi-Fi Alt Sistemi: ESP32-WROOM-32U + U.FL/IPEX koaksiyel hat + harici 6dBi 2.4GHz anten.
- Optik & Mesafe Sensorleri: Pi Kamera 3 (CSI serit kablo) + TOF400C (VL53L1X 400 cm) lazer sensoru.
- 6S (22.2V) 5200mAh 40C LiPo Batarya (gercek 168x50x40 mm, Y = -27 mm alt montaj, balans ucu, XT60).
- 15 derece asagi egimli (-15 deg pitch) Kevlar ag firlatma podu + SG90 servo + 4 kose agirlikli ag.
- Pervane supurme zarfina (%100 carpisma-siz) uyarlanmis fasetli Stealth Canopy + NACA menfezleri.
"""

import math

import bpy
from mathutils import Vector


# Sahne ayarlari tek yerde tutulur; boyutlar metre cinsindendir.
FRAME_RANGE = (1, 240)
RENDER_RESOLUTION = (1600, 1120)
RENDER_SCALE_PERCENT = 85
RENDER_FPS = 24
RENDER_PATH = "//teknofest_avci_drone_v8.png"
SHOW_STUDIO_FLOOR = True


# -----------------------------------------------------------------------------
# Surum uyumluluk yardimcilari
# -----------------------------------------------------------------------------

def _try_set(owner, attr, value):
    """Blender surumune gore degisebilen bir ozelligi guvenle ayarlar."""
    try:
        setattr(owner, attr, value)
        return True
    except (AttributeError, TypeError, ValueError):
        return False


def set_emission(mat, color, strength):
    """Principled BSDF emisyon girislerini farkli Blender surumlerinde ayarlar."""
    if not (mat and mat.use_nodes):
        return
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if not bsdf:
        return
    color_socket = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
    strength_socket = bsdf.inputs.get("Emission Strength")
    if color_socket is not None:
        color_socket.default_value = (color[0], color[1], color[2], 1.0)
    if strength_socket is not None:
        strength_socket.default_value = strength


def linearize_interpolation(id_block):
    anim_data = getattr(id_block, "animation_data", None)
    if not anim_data or not anim_data.action:
        return
    action = anim_data.action

    def _linear(fcurves):
        for fc in fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'

    try:
        if len(action.fcurves):
            _linear(action.fcurves)
            return
    except (AttributeError, RuntimeError, TypeError):
        pass
    try:
        slot = getattr(anim_data, "action_slot", None)
        for layer in action.layers:
            for strip in layer.strips:
                bag = strip.channelbag(slot) if slot is not None else None
                if bag is not None:
                    _linear(bag.fcurves)
    except (AttributeError, RuntimeError, TypeError):
        pass


# -----------------------------------------------------------------------------
# Sahne kurulumu
# -----------------------------------------------------------------------------

def clear_scene():
    """Mevcut sahne nesnelerini ve yeniden olusturulacak veri bloklarini siler."""
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    datablocks = (
        bpy.data.meshes,
        bpy.data.curves,
        bpy.data.materials,
        bpy.data.cameras,
        bpy.data.lights,
        bpy.data.actions,
    )
    for collection in datablocks:
        for datablock in list(collection):
            collection.remove(datablock)


def configure_scene(scene):
    """Render, zaman cizelgesi, renk yonetimi ve dunya ayarlarini uygular."""
    if hasattr(scene.timeline_markers, "clear"):
        scene.timeline_markers.clear()

    scene.frame_start, scene.frame_end = FRAME_RANGE
    scene.render.fps = RENDER_FPS
    scene.render.resolution_x, scene.render.resolution_y = RENDER_RESOLUTION
    scene.render.resolution_percentage = RENDER_SCALE_PERCENT
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.filepath = RENDER_PATH
    scene.render.film_transparent = False

    for engine in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
        if _try_set(scene.render, "engine", engine):
            break

    for view_transform in ('AgX', 'Filmic', 'Standard'):
        if _try_set(scene.view_settings, "view_transform", view_transform):
            break

    shading = getattr(getattr(scene, "display", None), "shading", None)
    if shading is not None:
        _try_set(shading, "color_type", 'MATERIAL')
        _try_set(shading, "light", 'STUDIO')
        _try_set(shading, "show_cavity", True)

    if scene.world is None:
        scene.world = bpy.data.worlds.new("Drone Studio World")
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get("Background")
    if background is not None:
        background.inputs["Color"].default_value = (0.075, 0.095, 0.135, 1.0)
        background.inputs["Strength"].default_value = 0.72


clear_scene()
SCENE = bpy.context.scene
configure_scene(SCENE)

ANIMATED_PARTS = []
BASE_LOCATIONS = {}
PROPELLERS = []
NET_OBJECTS = set()


# -----------------------------------------------------------------------------
# Materyaller
# -----------------------------------------------------------------------------

def make_material(name, color, metallic=0.0, roughness=0.45):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (color[0], color[1], color[2], 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def make_emissive(name, color, strength):
    mat = make_material(name, color, 0.0, 0.25)
    set_emission(mat, color, strength)
    return mat


def blink_emission(mat, phase):
    if not (mat and mat.use_nodes):
        return
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    socket = bsdf.inputs.get("Emission Strength") if bsdf else None
    if socket is None:
        return
    for frame in range(SCENE.frame_start, SCENE.frame_end + 1, 12):
        socket.default_value = 6.5 if ((frame // 12) + phase) % 2 == 0 else 0.15
        socket.keyframe_insert("default_value", frame=frame)


# Yapisal & Kaporta Materyalleri
CANOPY_MAT = make_material("Stealth Canopy | matte graphite PETG", (0.060, 0.070, 0.088), 0.30, 0.30)
RADOME_MAT = make_material("Radar Radome | dielectric polymer", (0.14, 0.15, 0.18), 0.10, 0.38)
CARBON = make_material("3K Carbon Fiber | weave black", (0.035, 0.042, 0.055), 0.28, 0.30)
CARBON_EDGE = make_material("Carbon | chamfered edge", (0.075, 0.090, 0.115), 0.35, 0.28)
STANDOFF_RED = make_material("Standoff | anodized crimson alu", (0.72, 0.06, 0.08), 0.85, 0.22)

# Elektronik Kart & RF Materyalleri
PCB_SPEEDYBEE = make_material("SpeedyBee PCB | matte black", (0.045, 0.045, 0.055), 0.12, 0.35)
PCB_PI5 = make_material("Raspberry Pi 5 PCB | forest green", (0.025, 0.24, 0.11), 0.08, 0.38)
PCB_TOF = make_material("TOF400C PCB | deep navy", (0.02, 0.09, 0.28), 0.10, 0.35)
PCB_ESP32 = make_material("ESP32-32U PCB | charcoal black", (0.03, 0.035, 0.045), 0.12, 0.35)
ALU_HEATSINK = make_material("Pi 5 Active Cooler | silver alu", (0.68, 0.72, 0.77), 0.88, 0.20)
SHIELD_TIN = make_material("RF EMI Shield | brushed nickel", (0.62, 0.64, 0.68), 0.90, 0.24)
LORA_CASE = make_material("E220 LoRa | matte black PCB/shield", (0.04, 0.04, 0.05), 0.40, 0.30)
GOLD_SMA = make_material("SMA / GPIO | gold brass", (0.88, 0.70, 0.18), 0.92, 0.18)
ANTENNA_RUBBER = make_material("LoRa Antenna | tactical matte", (0.02, 0.02, 0.02), 0.05, 0.50)
COPPER_ANT = make_material("2.4GHz 6dBi Ant | copper RF dipole", (0.85, 0.42, 0.16), 0.92, 0.20)
HEATSHRINK_BLUE = make_material("UBEC Heatshrink | royal blue", (0.04, 0.22, 0.65), 0.08, 0.42)
CSI_RIBBON = make_material("Pi Camera CSI | cream flex ribbon", (0.86, 0.80, 0.66), 0.05, 0.45)

# Motor, Pervane & Batarya Materyalleri
MOTOR_DARK = make_material("EMAX 2807 Bell | dark titanium", (0.09, 0.105, 0.125), 0.78, 0.24)
MOTOR_SILVER = make_material("Hardware | brushed steel", (0.55, 0.60, 0.65), 0.88, 0.18)
COPPER_WINDING = make_material("Stator Coil | enameled copper", (0.78, 0.34, 0.10), 0.90, 0.25)
PROP_MAT = make_material("HQProp 7040 | smoked polycarbonate", (0.09, 0.12, 0.15), 0.28, 0.30)
LIPO_WRAP = make_material("6S 5200mAh LiPo | tactical yellow/gold", (0.88, 0.68, 0.04), 0.12, 0.32)
XT60_YELLOW = make_material("XT60 Plug | nylon yellow", (0.92, 0.66, 0.02), 0.05, 0.38)
SERVO_SG90 = make_material("SG90 Servo | translucent blue", (0.02, 0.25, 0.82), 0.15, 0.28)
STEEL = make_material("Spring | carbon steel", (0.50, 0.58, 0.64), 0.90, 0.20)
KEVLAR = make_material("Kevlar Net | tactical gold", (0.95, 0.55, 0.06), 0.12, 0.30)
KEVLAR_DARK = make_material("Net Bundle | amber", (0.55, 0.22, 0.025), 0.08, 0.43)
LENS_BLUE = make_material("Pi Camera 3 | coated PDAF lens", (0.02, 0.34, 0.96), 0.55, 0.12)
TOF_OPTIC = make_material("TOF400C | optical filter black", (0.02, 0.02, 0.025), 0.15, 0.08)
WHITE = make_material("Silkscreen | crisp white", (0.90, 0.93, 0.96), 0.10, 0.35)

# Kablo & LED Materyalleri
RED_WIRE = make_material("Wire | silicone red", (0.85, 0.05, 0.05), 0.05, 0.45)
BLACK_WIRE = make_material("Wire | silicone black", (0.02, 0.02, 0.02), 0.05, 0.45)
GREEN_WIRE = make_material("UART TX | silicone green", (0.05, 0.65, 0.18), 0.05, 0.45)
BLUE_WIRE = make_material("UART RX | silicone blue", (0.08, 0.35, 0.85), 0.05, 0.45)
YELLOW_WIRE = make_material("Signal | silicone yellow", (0.90, 0.72, 0.04), 0.05, 0.45)

FLOOR_MAT = make_material("Studio Floor | deep navy", (0.022, 0.034, 0.052), 0.16, 0.42)
PAD_MAT = make_material("Studio Pad | soft silver", (0.38, 0.43, 0.50), 0.20, 0.48)
LED_RED = make_emissive("Status LED | red", (0.95, 0.02, 0.02), 6.0)
LED_GREEN = make_emissive("Status LED | green", (0.02, 0.95, 0.20), 6.0)
LED_BLUE = make_emissive("LoRa Link LED | blue", (0.02, 0.42, 0.98), 7.0)
LED_CYAN = make_emissive("ESP32 Scan LED | cyan", (0.02, 0.88, 0.95), 6.5)
FLASH_MAT = make_emissive("Muzzle Flash | gold", (1.0, 0.62, 0.08), 9.0)


# -----------------------------------------------------------------------------
# Modelleme Yardimcilari
# -----------------------------------------------------------------------------

def register_part(obj, explode=(0.0, 0.0, 0.0)):
    ANIMATED_PARTS.append((obj, Vector(explode)))
    BASE_LOCATIONS[obj] = Vector(obj.location)
    return obj


def finish_mesh(obj, name, material, smooth=False, bevel=0.0, explode=(0.0, 0.0, 0.0)):
    obj.name = name
    if material:
        obj.data.materials.append(material)
    if smooth and hasattr(obj.data, "polygons"):
        for polygon in obj.data.polygons:
            polygon.use_smooth = True
    if bevel > 0.0:
        mod = obj.modifiers.new("Bevel", 'BEVEL')
        mod.width = bevel
        mod.segments = 2
    return register_part(obj, explode)


def add_cube(name, location, dimensions, material, bevel=0.0, explode=(0.0, 0.0, 0.0), rotation=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.dimensions = dimensions
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish_mesh(obj, name, material, bevel=bevel, explode=explode)


def add_cylinder(name, location, radius, depth, material, rotation=(0.0, 0.0, 0.0), vertices=24,
                 smooth=True, bevel=0.0, explode=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth,
                                        location=location, rotation=rotation)
    obj = bpy.context.object
    return finish_mesh(obj, name, material, smooth=smooth, bevel=bevel, explode=explode)


def add_torus(name, location, major_radius, minor_radius, material,
              rotation=(0.0, 0.0, 0.0), explode=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_torus_add(major_segments=32, minor_segments=10,
                                     major_radius=major_radius, minor_radius=minor_radius,
                                     location=location, rotation=rotation)
    return finish_mesh(bpy.context.object, name, material, smooth=True, explode=explode)


def add_uv_sphere(name, location, radius, material, explode=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=radius, location=location)
    return finish_mesh(bpy.context.object, name, material, smooth=True, explode=explode)


def add_text(name, body, location, size, material, rotation=(0.0, 0.0, 0.0), explode=(0.0, 0.0, 0.0)):
    bpy.ops.object.text_add(location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.data.body = body
    obj.data.size = size
    obj.data.extrude = 0.00018
    obj.data.align_x = 'CENTER'
    obj.data.align_y = 'CENTER'
    obj.data.materials.append(material)
    return register_part(obj, explode)


def add_curve_lines(name, lines, bevel_depth, material, explode=(0.0, 0.0, 0.0),
                    cyclic_lines=None, location=(0.0, 0.0, 0.0), rotation=(0.0, 0.0, 0.0)):
    curve = bpy.data.curves.new(name + " | curve", 'CURVE')
    curve.dimensions = '3D'
    curve.resolution_u = 4
    curve.bevel_depth = bevel_depth
    curve.bevel_resolution = 2
    cyclic_lines = cyclic_lines or set()
    for line_index, line in enumerate(lines):
        if len(line) < 2:
            continue
        spline = curve.splines.new('POLY')
        spline.points.add(len(line) - 1)
        for point, co in zip(spline.points, line):
            point.co = (co[0], co[1], co[2], 1.0)
        spline.use_cyclic_u = line_index in cyclic_lines
    obj = bpy.data.objects.new(name, curve)
    SCENE.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = rotation
    if material:
        obj.data.materials.append(material)
    return register_part(obj, explode)


def add_3blade_propeller(name, location, rotation_z, cw_direction, material, explode):
    """HQProp 7040 (7 inc = 177.8 mm cap, R = 88.9 mm) gercek 3-kanatli bukumlu pervane."""
    vertices = []
    faces = []
    pitch_sign = 1.0 if cw_direction else -1.0

    # Kanat profil istasyonlari: (yaricap_m, genislik_m, bukum_radyan)
    stations = [
        (0.009, 0.0055, 0.30 * pitch_sign),
        (0.028, 0.0082, 0.24 * pitch_sign),
        (0.056, 0.0074, 0.16 * pitch_sign),
        (0.078, 0.0052, 0.11 * pitch_sign),
        (0.0889, 0.0024, 0.08 * pitch_sign),
    ]
    thickness = 0.0010

    for blade_idx in range(3):
        theta = blade_idx * (2.0 * math.pi / 3.0)
        cos_t, sin_t = math.cos(theta), math.sin(theta)
        base_v = len(vertices)
        ring_len = 4  # her istasyonda 4 kose (ust-on, ust-arka, alt-arka, alt-on)

        for r, chord, twist in stations:
            half_c = chord * 0.5
            cos_w, sin_w = math.cos(twist), math.sin(twist)
            # Lokal kanat kesiti (y=chord, z=kalinlik), sonra twist ve theta dondurmesi
            local_corners = [
                ( half_c,  thickness * 0.5),
                (-half_c,  thickness * 0.4),
                (-half_c, -thickness * 0.4),
                ( half_c, -thickness * 0.5),
            ]
            for lc, lz in local_corners:
                # Pitch twist
                c_rot = lc * cos_w - lz * sin_w
                z_rot = lc * sin_w + lz * cos_w
                # Kanat ekseni X boyunca r, Y boyunca c_rot -> theta ile dondur
                vx = r * cos_t - c_rot * sin_t
                vy = r * sin_t + c_rot * cos_t
                vertices.append((vx, vy, z_rot))

        n_st = len(stations)
        for s in range(n_st - 1):
            a = base_v + s * ring_len
            b = base_v + (s + 1) * ring_len
            for k in range(ring_len):
                kn = (k + 1) % ring_len
                faces.append((a + k, b + k, b + kn, a + kn))
        # Kok ve uc kapaklari
        faces.append((base_v, base_v + 1, base_v + 2, base_v + 3))
        tip = base_v + (n_st - 1) * ring_len
        faces.append((tip + 3, tip + 2, tip + 1, tip))

    mesh = bpy.data.meshes.new(name + " | mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    SCENE.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler[2] = rotation_z
    # Merkez gobek ekle
    add_cylinder(name + " | hub", (location[0], location[1], location[2]),
                 0.0085, 0.0055, material, vertices=20, explode=explode)
    return finish_mesh(obj, name, material, smooth=True, bevel=0.0003, explode=explode)


def rotate_point_x(pt, pitch_rad, origin):
    """Bir noktayi origin etrafinda X ekseninde pitch_rad dondurur."""
    oy, oz = origin[1], origin[2]
    dy = pt[1] - oy
    dz = pt[2] - oz
    c, s = math.cos(pitch_rad), math.sin(pitch_rad)
    return (pt[0], oy + dy * c - dz * s, oz + dy * s + dz * c)


def key_transform(obj, frame, location=None, scale=None, rotation_z=None):
    if location is not None:
        obj.location = location
        obj.keyframe_insert(data_path="location", frame=frame)
    if scale is not None:
        obj.scale = scale
        obj.keyframe_insert(data_path="scale", frame=frame)
    if rotation_z is not None:
        obj.rotation_euler[2] = rotation_z
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)


# -----------------------------------------------------------------------------
# 1. HSKRC Mark4 7 Inc (295 mm Capraz) 3K Karbon Fiber Govde Sasisi
# -----------------------------------------------------------------------------

MOTOR_POSITIONS = [
    (-0.0965,  0.1115),  # 1: Sol On (CW)
    ( 0.0965,  0.1115),  # 2: Sag On (CCW)
    (-0.0965, -0.1115),  # 3: Sol Arka (CCW)
    ( 0.0965, -0.1115),  # 4: Sag Arka (CW)
]

# Gercek Capraz 5mm Karbon Kollar ve Aerodinamik Kol Kaplamalari
for index, (mx, my) in enumerate(MOTOR_POSITIONS, start=1):
    sx = 1.0 if mx > 0 else -1.0
    sy = 1.0 if my > 0 else -1.0
    x0, y0 = sx * 0.020, sy * 0.030
    dx, dy = mx - x0, my - y0
    arm_len = math.hypot(dx, dy)
    cx, cy = (x0 + mx) * 0.5, (y0 + my) * 0.5
    arm_ang = math.atan2(dy, dx)
    arm_explode = (sx * 0.024, sy * 0.024, -0.010)

    add_cube("Mark4 7\" | carbon arm %02d (5mm)" % index, (cx, cy, 0.000),
             (arm_len, 0.017, 0.005), CARBON, 0.001, arm_explode, rotation=(0.0, 0.0, arm_ang))

    # Aerodinamik kol kaplamasi (Arm Fairing)
    fx, fy = x0 + dx * 0.48, y0 + dy * 0.48
    add_cube("Mark4 7\" | arm fairing %02d" % index, (fx, fy, 0.0055),
             (arm_len * 0.55, 0.020, 0.006), CANOPY_MAT, 0.001, (sx * 0.024, sy * 0.024, 0.028),
             rotation=(0.0, 0.0, arm_ang))

# Merkez Alt & Ust Plakalar (2.5mm)
add_cube("Mark4 7\" | bottom plate 2.5mm", (0.0, 0.0, -0.00375), (0.098, 0.195, 0.0025),
         CARBON_EDGE, 0.001, (0.0, 0.0, -0.018))
add_cube("Mark4 7\" | top plate 2.5mm", (0.0, 0.0, 0.02075), (0.072, 0.180, 0.0025),
         CARBON, 0.001, (0.0, 0.0, 0.022))

# 6 Adet Kirmizi Eloksalli 22mm M3 Standoff Yukselticiler (Alt ve Ust Plaka Arasi)
for sx_pos, sy_pos in ((-0.024, 0.074), (0.024, 0.074),
                       (-0.028, 0.000), (0.028, 0.000),
                       (-0.024, -0.074), (0.024, -0.074)):
    add_cylinder("Mark4 7\" | M3 standoff 22mm", (sx_pos, sy_pos, 0.0085), 0.0028, 0.022,
                 STANDOFF_RED, vertices=16, explode=(0.0, 0.0, 0.012))

# On Kamera Koruma Yan Plakalari (Standoff kafesi icinde)
for side, cx in (("left", -0.015), ("right", 0.015)):
    add_cube("Mark4 7\" | cam plate " + side, (cx, 0.088, 0.009), (0.0025, 0.028, 0.022),
             CARBON_EDGE, 0.0005, (0.0, 0.026, 0.010))

# Motor Montaj Tablalari, 19x19 mm M3 Titanyum Civatalar ve Inis Takozlari
for index, (mx, my) in enumerate(MOTOR_POSITIONS, start=1):
    sx = 1.0 if mx > 0 else -1.0
    sy = 1.0 if my > 0 else -1.0
    pad_off = (sx * 0.026, sy * 0.026, 0.0)
    add_cylinder("Motor pad %02d | carbon mount" % index, (mx, my, 0.000), 0.019, 0.0055,
                 CARBON_EDGE, vertices=24, bevel=0.0008, explode=pad_off)
    # 3D baski kose inis ayagi (arm alti darbe koruyucu)
    add_cylinder("Landing skid %02d | TPU foot" % index, (mx, my, -0.008), 0.012, 0.012,
                 CANOPY_MAT, vertices=16, bevel=0.001, explode=(sx * 0.026, sy * 0.026, -0.016))
    # 19x19 mm motor delik duzeni
    for bx in (-0.0095, 0.0095):
        for by in (-0.0095, 0.0095):
            add_cylinder("Motor %02d | M3 titanium bolt" % index, (mx + bx, my + by, 0.0032),
                         0.0016, 0.0022, MOTOR_SILVER, vertices=10, smooth=False, explode=pad_off)


# -----------------------------------------------------------------------------
# 2. 4x Emax ECO II 2807 1300KV Motorlar & 3-Kanatli HQProp 7040 Pervaneler
# -----------------------------------------------------------------------------

for index, (mx, my) in enumerate(MOTOR_POSITIONS, start=1):
    sx = 1.0 if mx > 0 else -1.0
    sy = 1.0 if my > 0 else -1.0
    m_off = (sx * 0.028, sy * 0.028, 0.012)
    # 2807 Taban + Acik Bakir Stator Sargilari + Titanyum Can Rotor + M5 Mil
    add_cylinder("Emax 2807 %02d | aluminum base" % index, (mx, my, 0.0055), 0.0165, 0.005,
                 MOTOR_SILVER, vertices=32, bevel=0.0005, explode=m_off)
    add_cylinder("Emax 2807 %02d | copper stator coils" % index, (mx, my, 0.0115), 0.0145, 0.007,
                 COPPER_WINDING, vertices=28, explode=m_off)
    add_cylinder("Emax 2807 %02d | dark titanium bell" % index, (mx, my, 0.0165), 0.0172, 0.010,
                 MOTOR_DARK, vertices=32, bevel=0.001, explode=m_off)
    add_cylinder("Emax 2807 %02d | M5 prop shaft" % index, (mx, my, 0.0245), 0.0028, 0.010,
                 MOTOR_SILVER, vertices=16, explode=m_off)
    add_cylinder("Emax 2807 %02d | locknut" % index, (mx, my, 0.0295), 0.0050, 0.0035,
                 STANDOFF_RED, vertices=6, smooth=False, explode=m_off)

    # Motor -> ESC 3-faz 18AWG silikon kablolari (kol uzerinden merkeze)
    u_x, u_y = (sx * 0.022 - mx), (sy * 0.032 - my)
    u_len = math.hypot(u_x, u_y)
    perp_x, perp_y = -u_y / u_len, u_x / u_len
    for w_i, (lat, w_mat) in enumerate(((-0.0035, BLACK_WIRE), (0.0, RED_WIRE), (0.0035, YELLOW_WIRE))):
        pts = [
            (mx + perp_x * lat, my + perp_y * lat, 0.004),
            (mx * 0.55 + perp_x * lat, my * 0.55 + perp_y * lat, 0.004),
            (sx * 0.022 + perp_x * lat * 0.6, sy * 0.032 + perp_y * lat * 0.6, 0.0045),
        ]
        add_curve_lines("Motor %02d | 18AWG wire %d" % (index, w_i), [pts], 0.0010, w_mat, m_off)

    # Gercek 3-kanatli HQProp 7040 CW/CCW Pervane (Z = +26 mm)
    is_cw = index in (1, 4)
    prop = add_3blade_propeller("HQProp 7040 %02d" % index, (mx, my, 0.026),
                                (index % 2) * 0.35, is_cw, PROP_MAT,
                                (sx * 0.028, sy * 0.028, 0.032))
    PROPELLERS.append((prop, 1.0 if is_cw else -1.0))


# -----------------------------------------------------------------------------
# 3. SpeedyBee F405 V4 60A Stack + 2x FPV UBEC 5V 3A Izole Regulatorler
# -----------------------------------------------------------------------------
ESC_UP = (0.0, 0.0, 0.008)
FC_UP = (0.0, 0.0, 0.018)
UBEC_OFF = (0.0, -0.016, 0.010)

# Alt Kat: SpeedyBee 60A 4in1 ESC (Z = +4 mm)
add_cube("SpeedyBee 60A ESC | PCB", (0.0, 0.0, 0.004), (0.044, 0.042, 0.0024), PCB_SPEEDYBEE, 0.0006, ESC_UP)
for mx in (-0.014, 0.014):
    for my in (-0.012, -0.004, 0.004, 0.012):
        add_cube("SpeedyBee ESC | MOSFET", (mx, my, 0.006), (0.0055, 0.0045, 0.0016), MOTOR_DARK, 0.0002, ESC_UP)
# Low-ESR Panasonic 1000uF Filtre Kapasitoru
add_cylinder("SpeedyBee ESC | 1000uF filter cap", (0.012, -0.026, 0.005), 0.0055, 0.016,
             MOTOR_DARK, rotation=(math.pi / 2.0, 0.0, 0.0), vertices=20, explode=ESC_UP)
# 12AWG Guc Kablolari (ESC -> Batarya XT60)
add_curve_lines("ESC | 12AWG red VBAT lead",
                [[(-0.010, -0.020, 0.004), (-0.014, -0.055, -0.002), (-0.012, -0.088, -0.016)]],
                0.0022, RED_WIRE, ESC_UP)
add_curve_lines("ESC | 12AWG black GND lead",
                [[(-0.002, -0.020, 0.004), (-0.006, -0.055, -0.002), (-0.004, -0.088, -0.016)]],
                0.0022, BLACK_WIRE, ESC_UP)

# Ust Kat: SpeedyBee F405 V4 FC (Z = +13 mm)
add_cube("SpeedyBee F405 V4 | PCB", (0.0, 0.0, 0.013), (0.0416, 0.0394, 0.0022), PCB_SPEEDYBEE, 0.0006, FC_UP)
add_cube("SpeedyBee F405 V4 | STM32F405 MCU", (0.003, 0.000, 0.015), (0.012, 0.012, 0.0018), MOTOR_DARK, 0.0003, FC_UP)
add_cube("SpeedyBee F405 V4 | BMI270 IMU", (-0.008, 0.006, 0.015), (0.004, 0.004, 0.0012), MOTOR_SILVER, 0.0002, FC_UP)
add_cube("SpeedyBee F405 V4 | USB-C port", (0.020, 0.000, 0.015), (0.008, 0.007, 0.0034), MOTOR_SILVER, 0.0004, FC_UP)
add_cube("SpeedyBee F405 V4 | BLE 5.0 chip", (-0.010, -0.010, 0.015), (0.007, 0.005, 0.0014), SHIELD_TIN, 0.0002, FC_UP)
add_text("SpeedyBee F405 V4 | silkscreen", "SPEEDYBEE F405 V4", (0.0, 0.013, 0.0145), 0.0028, WHITE, explode=FC_UP)
add_uv_sphere("SpeedyBee FC | status LED", (0.014, 0.014, 0.015), 0.0014, LED_GREEN, FC_UP)

for gx in (-0.01525, 0.01525):
    for gy in (-0.01525, 0.01525):
        add_cylinder("Stack | silicone grommet", (gx, gy, 0.0085), 0.0028, 0.013, RED_WIRE, vertices=12, explode=FC_UP)

# 2x FPV UBEC 5V 3A (2-6S) Cift Izole Regulatorler (Z = +7 mm, Y = -34 mm)
for u_idx, (ux, label) in enumerate(((-0.012, "UBEC-1 Pi5"), (0.012, "UBEC-2 RF/LoRa")), start=1):
    add_cube("FPV UBEC 5V 3A | %s" % label, (ux, -0.034, 0.007), (0.016, 0.026, 0.008),
             HEATSHRINK_BLUE, 0.0012, UBEC_OFF)
    add_cylinder("FPV UBEC | inductor %d" % u_idx, (ux, -0.032, 0.0115), 0.0045, 0.003,
                 MOTOR_DARK, vertices=16, explode=UBEC_OFF)
    add_text("FPV UBEC | label %d" % u_idx, "5V 3A", (ux, -0.038, 0.0115), 0.0024, WHITE, explode=UBEC_OFF)


# -----------------------------------------------------------------------------
# 4. Raspberry Pi 5 (4GB) + Resmi Aktif Sogutucu (Gercek 56x85 mm)
# -----------------------------------------------------------------------------
PI5_UP = (0.0, 0.0, 0.048)

# 4x Pirinc M2.5 Standoff (Ust Plakadan Pi 5'e)
for px in (-0.0245, 0.0245):
    for py in (-0.031, 0.027):
        add_cylinder("Pi 5 | brass standoff", (px, py, 0.0235), 0.0020, 0.004, GOLD_SMA, vertices=12, explode=PI5_UP)

# Pi 5 Yesil PCB (56 x 85 x 2.0 mm @ Z = 26.5 mm)
add_cube("Raspberry Pi 5 | 4GB PCB", (0.0, -0.002, 0.0265), (0.056, 0.085, 0.0022), PCB_PI5, 0.0006, PI5_UP)
add_text("Raspberry Pi 5 | silkscreen", "RASPBERRY PI 5 (4GB)", (0.0, 0.030, 0.0280), 0.0032, WHITE, explode=PI5_UP)

# BCM2712 SoC, RP1 I/O & 4GB RAM
add_cube("Pi 5 | BCM2712 SoC", (-0.002, 0.002, 0.0285), (0.017, 0.017, 0.002), MOTOR_SILVER, 0.0003, PI5_UP)
add_cube("Pi 5 | RP1 I/O Controller", (0.008, -0.018, 0.0285), (0.011, 0.011, 0.0016), MOTOR_DARK, 0.0002, PI5_UP)

# 40-Pin GPIO Altin Header (Sag kenar boyunca)
add_cube("Pi 5 | 40-pin GPIO base", (0.023, -0.002, 0.0295), (0.005, 0.051, 0.003), MOTOR_DARK, 0.0002, PI5_UP)
add_cube("Pi 5 | 40-pin gold pins", (0.023, -0.002, 0.0335), (0.0035, 0.049, 0.0055), GOLD_SMA, 0.0001, PI5_UP)

# USB 3.0, USB 2.0 ve Gigabit Ethernet Portlari (Arka kenarda Y = -36 mm)
add_cube("Pi 5 | Gigabit Ethernet", (-0.017, -0.036, 0.0345), (0.016, 0.020, 0.0135), MOTOR_SILVER, 0.0004, PI5_UP)
add_cube("Pi 5 | Dual USB 3.0", (0.001, -0.036, 0.0345), (0.014, 0.017, 0.0145), MOTOR_SILVER, 0.0004, PI5_UP)
add_cube("Pi 5 | Dual USB 2.0", (0.017, -0.036, 0.0345), (0.014, 0.017, 0.0145), MOTOR_SILVER, 0.0004, PI5_UP)

# Resmi Aktif Aluminyum Sogutucu (7 Kanatcik + Blower Fan)
add_cube("Pi 5 Active Cooler | base heatsink", (-0.004, 0.004, 0.0345), (0.038, 0.048, 0.008), ALU_HEATSINK, 0.0006, PI5_UP)
for fin_i in range(7):
    fx = -0.019 + fin_i * 0.005
    add_cube("Pi 5 Cooler | fin %d" % fin_i, (fx, 0.006, 0.0405), (0.0016, 0.044, 0.005), ALU_HEATSINK, 0.0002, PI5_UP)
add_cylinder("Pi 5 Cooler | blower fan shroud", (-0.004, -0.002, 0.0415), 0.012, 0.005, MOTOR_DARK, vertices=24, explode=PI5_UP)
add_uv_sphere("Pi 5 | ACT status LED", (-0.022, 0.034, 0.0285), 0.0014, LED_RED, PI5_UP)


# -----------------------------------------------------------------------------
# 5. Hafif TTL LoRa: EBYTE E220-900T30D (9.1 g) + 868 MHz 2dBi SMA Anten
# -----------------------------------------------------------------------------
LORA_UP = (0.0, -0.015, 0.072)

# Hafif 3D baski tasiyici yuva + E220-900T30D Modulu (24 x 43 x 8 mm @ Z = +48 mm)
add_cube("E220 LoRa | lightweight mount", (0.0, -0.064, 0.0435), (0.027, 0.046, 0.003), CARBON, 0.0005, LORA_UP)
add_cube("E220-900T30D | carrier PCB", (0.0, -0.064, 0.0465), (0.024, 0.043, 0.002), PCB_SPEEDYBEE, 0.0004, LORA_UP)
add_cube("E220-900T30D | RF EMI shield", (0.0, -0.061, 0.0505), (0.021, 0.031, 0.006), SHIELD_TIN, 0.0006, LORA_UP)
add_text("E220-900T30D | silkscreen", "E220-900T30D", (0.0, -0.061, 0.0540), 0.0026, MOTOR_DARK, explode=LORA_UP)
add_uv_sphere("E220 LoRa | TX/RX blue LED", (-0.008, -0.044, 0.049), 0.0014, LED_BLUE, LORA_UP)

# 7-Pin TTL UART Header ve Pi 5 GPIO'ya giden 4 Ince Kablo (VCC, GND, TX, RX)
add_cube("E220 LoRa | 7-pin TTL header", (0.0, -0.043, 0.048), (0.018, 0.003, 0.005), GOLD_SMA, 0.0001, LORA_UP)
for w_off, w_mat in ((-0.005, RED_WIRE), (-0.002, BLACK_WIRE), (0.001, GREEN_WIRE), (0.004, BLUE_WIRE)):
    add_curve_lines("E220 LoRa | TTL UART wire",
                    [[(w_off, -0.042, 0.048), (0.012 + w_off * 0.5, -0.032, 0.044), (0.023, -0.015 + w_off, 0.036)]],
                    0.00065, w_mat, LORA_UP)

# Pirinc SMA Konnektor & 868MHz 2dBi SMA Erkek Anten (Arka ust 12 derece egim)
add_cylinder("E220 LoRa | brass SMA connector", (0.0, -0.088, 0.048), 0.0034, 0.009, GOLD_SMA,
             rotation=(math.pi / 2.0, 0.0, 0.0), vertices=16, explode=LORA_UP)
add_cylinder("868MHz SMA | antenna base", (0.0, -0.095, 0.052), 0.0042, 0.014, ANTENNA_RUBBER,
             rotation=(0.22, 0.0, 0.0), vertices=16, explode=LORA_UP)
add_cylinder("868MHz SMA | 5cm 2dBi whip", (0.0, -0.103, 0.081), 0.0030, 0.052, ANTENNA_RUBBER,
             rotation=(0.22, 0.0, 0.0), vertices=16, explode=LORA_UP)
add_uv_sphere("868MHz SMA | antenna tip", (0.0, -0.109, 0.107), 0.0034, ANTENNA_RUBBER, LORA_UP)


# -----------------------------------------------------------------------------
# 6. 2.4 GHz RF/Wi-Fi Hedef Tespit Alt Sistemi: ESP32-WROOM-32U + 6dBi IPEX Anten
# -----------------------------------------------------------------------------
ESP_UP = (0.0, 0.015, 0.068)

add_cube("ESP32-32U | PCB (28x52mm)", (0.0, 0.052, 0.044), (0.028, 0.052, 0.0020), PCB_ESP32, 0.0005, ESP_UP)
add_cube("ESP32-32U | RF metal shield", (0.0, 0.060, 0.0475), (0.018, 0.019, 0.0045), SHIELD_TIN, 0.0004, ESP_UP)
add_text("ESP32-32U | silkscreen", "ESP32-32U", (0.0, 0.060, 0.0502), 0.0024, MOTOR_DARK, explode=ESP_UP)
add_cube("ESP32-32U | CP2102 USB-UART", (0.0, 0.040, 0.0462), (0.006, 0.006, 0.0014), MOTOR_DARK, 0.0002, ESP_UP)
add_cube("ESP32-32U | Micro-USB port", (0.0, 0.028, 0.0465), (0.008, 0.006, 0.0030), MOTOR_SILVER, 0.0003, ESP_UP)
add_uv_sphere("ESP32-32U | RF scan cyan LED", (-0.009, 0.032, 0.0465), 0.0014, LED_CYAN, ESP_UP)

# Harici U.FL/IPEX Konnektor + Koaksiyel Kablo + 6dBi 2.4GHz Harici Anten
add_cylinder("ESP32-32U | U.FL brass jack", (0.006, 0.073, 0.0465), 0.0016, 0.002, GOLD_SMA, vertices=12, explode=ESP_UP)
add_curve_lines("2.4GHz 6dBi | IPEX coax pigtail",
                [[(0.006, 0.073, 0.0465), (0.018, 0.076, 0.048), (0.030, 0.068, 0.046)]],
                0.0007, BLACK_WIRE, ESP_UP)
add_cube("2.4GHz 6dBi | external antenna", (0.032, 0.064, 0.046), (0.0022, 0.028, 0.006),
         COPPER_ANT, 0.0003, ESP_UP)


# -----------------------------------------------------------------------------
# 7. Optik Algilama (Pi Kamera 3) & Mesafe Sensoru (TOF400C VL53L1X 400 cm)
# -----------------------------------------------------------------------------
CAMERA_OFF = (0.0, 0.030, 0.010)
TOF_OFF = (0.0, 0.032, 0.032)

# Pi Kamera 3: On standoff kafesi icinde, pervane duzleminin altinda (Z = +10 mm)
add_cube("Pi Camera 3 | PCB (25x24mm)", (0.0, 0.088, 0.010), (0.025, 0.0025, 0.024), PCB_PI5, 0.0004, CAMERA_OFF)
add_cylinder("Pi Camera 3 | lens housing", (0.0, 0.093, 0.010), 0.0065, 0.009, MOTOR_DARK,
             rotation=(-math.pi / 2.0, 0.0, 0.0), vertices=32, bevel=0.0004, explode=CAMERA_OFF)
add_cylinder("Pi Camera 3 | blue PDAF glass", (0.0, 0.098, 0.010), 0.0046, 0.0015, LENS_BLUE,
             rotation=(-math.pi / 2.0, 0.0, 0.0), vertices=32, explode=CAMERA_OFF)
# CSI Esnek Serit Kablo (Kamera -> Pi 5 CSI portu)
add_curve_lines("Pi Camera 3 | CSI flex ribbon",
                [[(0.0, 0.086, 0.006), (0.0, 0.064, 0.014), (0.0, 0.038, 0.026)]],
                0.0018, CSI_RIBBON, CAMERA_OFF)

# TOF400C (VL53L1X 4m) Lazer Sensoru: Burun ust braketi (Z = +34 mm, pervane ustu)
add_cube("TOF400C | VL53L1X PCB", (0.0, 0.092, 0.034), (0.018, 0.003, 0.014), PCB_TOF, 0.0004, TOF_OFF)
for tofx in (-0.0035, 0.0035):
    add_cylinder("TOF400C | 940nm VCSEL aperture", (tofx, 0.094, 0.034), 0.0020, 0.0022, TOF_OPTIC,
                 rotation=(-math.pi / 2.0, 0.0, 0.0), vertices=16, explode=TOF_OFF)
add_text("TOF400C | silkscreen", "TOF400C", (0.0, 0.094, 0.039), 0.0020, WHITE, explode=TOF_OFF)


# -----------------------------------------------------------------------------
# 8. 6S (22.2V) 5200mAh 40C LiPo Batarya Paketi (Gercek 168x50x40 mm, Y = -27 mm)
# -----------------------------------------------------------------------------
BATTERY_DOWN = (0.0, 0.0, -0.046)

add_cube("6S 5200mAh LiPo | battery pack", (0.0, -0.027, -0.026), (0.050, 0.168, 0.040),
         LIPO_WRAP, 0.0025, BATTERY_DOWN)
add_text("6S 5200mAh LiPo | label", "6S 22.2V 5200mAh 40C", (0.0, -0.027, -0.0468),
         0.0052, MOTOR_DARK, rotation=(math.pi, 0.0, 0.0), explode=BATTERY_DOWN)

# Cift Guclendirilmis Velcro Batarya Kayisi
for strap_y in (-0.072, 0.018):
    add_cube("LiPo Strap | Kevlar velcro", (0.0, strap_y, -0.025), (0.054, 0.018, 0.044),
             MOTOR_DARK, 0.0008, BATTERY_DOWN)

# 7-Pin JST-XH Balans Soketi + XT60 Yuksek Akim Soketi
add_cube("LiPo | JST-XH 6S balance plug", (0.026, -0.092, -0.016), (0.006, 0.016, 0.006), WHITE, 0.0004, BATTERY_DOWN)
add_cube("LiPo | XT60 yellow connector", (-0.008, -0.098, -0.016), (0.016, 0.016, 0.009), XT60_YELLOW, 0.0008, BATTERY_DOWN)
add_curve_lines("LiPo | 12AWG red lead", [[(-0.012, -0.106, -0.016), (-0.012, -0.115, -0.020), (-0.012, -0.088, -0.016)]],
                0.0022, RED_WIRE, BATTERY_DOWN)
add_curve_lines("LiPo | 12AWG black lead", [[(-0.004, -0.106, -0.016), (-0.004, -0.115, -0.020), (-0.004, -0.088, -0.016)]],
                0.0022, BLACK_WIRE, BATTERY_DOWN)


# -----------------------------------------------------------------------------
# 9. -15 Derece Asagi Egimli Kevlar Ag Firlatma Podu + SG90 Servo + Yay
# -----------------------------------------------------------------------------
LAUNCHER_ORIGIN = (0.0, 0.104, -0.024)
LAUNCHER_PITCH = math.radians(-15.0)  # +Y'den -Z'ye 15 derece asagi egim
BARREL_ROT = (-math.pi / 2.0 + LAUNCHER_PITCH, 0.0, 0.0)
LAUNCHER_OFFSET = (0.0, 0.028, -0.026)

# Pod Tasiyici Ust Pylon & Yan Braketler (Alt Plaka Z=-5mm ile Pod Z=-24mm arasi)
add_cube("Net pod | under-nose pylon", (0.0, 0.084, -0.010), (0.032, 0.044, 0.010), CARBON, 0.001, LAUNCHER_OFFSET)
for side, bx in (("left", -0.015), ("right", 0.015)):
    add_cube("Net pod | " + side + " gusset", (bx, 0.092, -0.018), (0.005, 0.040, 0.016),
             CARBON_EDGE, 0.0008, LAUNCHER_OFFSET)

# Firlatma Namlusu & Kovan (-15 derece egimli)
breech_pos = rotate_point_x((0.0, 0.068, -0.024), LAUNCHER_PITCH, LAUNCHER_ORIGIN)
muzzle_pos = rotate_point_x((0.0, 0.146, -0.024), LAUNCHER_PITCH, LAUNCHER_ORIGIN)
rim_pos = rotate_point_x((0.0, 0.151, -0.024), LAUNCHER_PITCH, LAUNCHER_ORIGIN)
bundle_pos = rotate_point_x((0.0, 0.136, -0.024), LAUNCHER_PITCH, LAUNCHER_ORIGIN)
spring_pos = rotate_point_x((0.0, 0.080, -0.024), LAUNCHER_PITCH, LAUNCHER_ORIGIN)
flash_pos = rotate_point_x((0.0, 0.154, -0.024), LAUNCHER_PITCH, LAUNCHER_ORIGIN)

add_cylinder("Net pod | spring breech cap", breech_pos, 0.0175, 0.016, MOTOR_DARK,
             rotation=BARREL_ROT, vertices=32, bevel=0.0008, explode=LAUNCHER_OFFSET)
add_cylinder("Net pod | carbon launch barrel", LAUNCHER_ORIGIN, 0.0165, 0.076, CARBON_EDGE,
             rotation=BARREL_ROT, vertices=32, bevel=0.0007, explode=LAUNCHER_OFFSET)
add_cylinder("Net pod | reinforced muzzle", muzzle_pos, 0.0195, 0.010, MOTOR_SILVER,
             rotation=BARREL_ROT, vertices=32, bevel=0.0005, explode=LAUNCHER_OFFSET)
add_torus("Net pod | muzzle lip", rim_pos, 0.0155, 0.0022, CARBON,
          rotation=BARREL_ROT, explode=LAUNCHER_OFFSET)

# TowerPro SG90 Mavi Mini Servo & Mekanik Tetik Pimi
SERVO_POS = rotate_point_x((0.026, 0.114, -0.028), LAUNCHER_PITCH, LAUNCHER_ORIGIN)
add_cube("TowerPro SG90 | blue case", SERVO_POS, (0.012, 0.023, 0.026),
         SERVO_SG90, 0.001, LAUNCHER_OFFSET, rotation=(LAUNCHER_PITCH, 0.0, 0.0))
gear_pos = rotate_point_x((0.020, 0.114, -0.014), LAUNCHER_PITCH, LAUNCHER_ORIGIN)
add_cylinder("TowerPro SG90 | brass gear", gear_pos, 0.0026, 0.005, GOLD_SMA,
             rotation=(LAUNCHER_PITCH, 0.0, 0.0), vertices=16, explode=LAUNCHER_OFFSET)
horn_pos = rotate_point_x((0.016, 0.114, -0.013), LAUNCHER_PITCH, LAUNCHER_ORIGIN)
add_cube("TowerPro SG90 | white horn", horn_pos, (0.0025, 0.016, 0.0028),
         WHITE, 0.0003, LAUNCHER_OFFSET, rotation=(LAUNCHER_PITCH, 0.0, 0.0))

# Eksenel Karbon Celik Firlatma Yayi
spring_points = []
for sample in range(181):
    t = sample / 180.0
    ang = 2.0 * math.pi * 9.0 * t
    spring_points.append((0.0072 * math.cos(ang), 0.0072 * math.sin(ang), 0.044 * t))
spring = add_curve_lines("Net pod | axial steel spring", [spring_points], 0.0011, STEEL,
                         LAUNCHER_OFFSET, location=spring_pos, rotation=BARREL_ROT)

NET_HOME = rim_pos
bundle = add_cube("Kevlar net | folded cartridge", bundle_pos,
                  (0.018, 0.015, 0.015), KEVLAR_DARK, 0.002, LAUNCHER_OFFSET, rotation=(LAUNCHER_PITCH, 0.0, 0.0))

# Acilan Ag (Studyo olcekli gorsel temsil; gercek 2.5x2.5m 1mm ince ag ~55g) + Guclendirilmis Kenar
net_half = 0.110
net_divs = 8
net_lines = []
for idx in range(net_divs + 1):
    coord = -net_half + (2.0 * net_half * idx / net_divs)
    net_lines.append([(coord, -net_half, 0.0), (coord, net_half, 0.0)])
    net_lines.append([(-net_half, coord, 0.0), (net_half, coord, 0.0)])
net_grid = add_curve_lines("Kevlar net | woven mesh", net_lines, 0.00085, KEVLAR,
                           LAUNCHER_OFFSET, location=NET_HOME, rotation=BARREL_ROT)
net_border_lines = [[(-net_half, -net_half, 0.0), (net_half, -net_half, 0.0),
                     (net_half, net_half, 0.0), (-net_half, net_half, 0.0)]]
net_border = add_curve_lines("Kevlar net | reinforced border", net_border_lines, 0.0017, KEVLAR,
                             LAUNCHER_OFFSET, {0}, location=NET_HOME, rotation=BARREL_ROT)
NET_OBJECTS.add(net_grid)
NET_OBJECTS.add(net_border)

# Kilit Tetik Pimi & Kovan Acilma Mikro Limit Anahtari (Endstop)
CATCH_HOME = rotate_point_x((0.0, 0.150, -0.040), LAUNCHER_PITCH, LAUNCHER_ORIGIN)
CATCH_DROP = (CATCH_HOME[0], CATCH_HOME[1], CATCH_HOME[2] - 0.020)
retainer = add_cube("Net pod | release catch", CATCH_HOME,
                    (0.014, 0.003, 0.004), MOTOR_SILVER, 0.0004, LAUNCHER_OFFSET, rotation=(LAUNCHER_PITCH, 0.0, 0.0))
endstop_pos = rotate_point_x((0.011, 0.146, -0.039), LAUNCHER_PITCH, LAUNCHER_ORIGIN)
add_cube("Net pod | micro limit switch", endstop_pos,
         (0.006, 0.006, 0.004), PCB_SPEEDYBEE, 0.0003, LAUNCHER_OFFSET, rotation=(LAUNCHER_PITCH, 0.0, 0.0))


# -----------------------------------------------------------------------------
# 10. Aerodinamik Stealth Kompozit Govde Kabugu (Canopy) + NACA + BE-220 GNSS
# -----------------------------------------------------------------------------
CANOPY_EXPLODE = (0.0, 0.0, 0.110)

def build_stealth_canopy():
    """Pervane supurme koridoruna ve ESP32-32U ustune (%100 carpisma-siz) oturan Stealth kaporta."""
    verts = []
    faces = []

    # On omuz ESP32-32U ustunu (+5.4 mm temiz aciklikla) orter; on/arka etek Z=0.032 (pervane ustu)
    profile = [
        (0.000,  0.098, 0.052),  # 0: Burun radom ust tepe
        (0.016,  0.092, 0.046),  # 1: Burun omuz
        (0.018,  0.086, 0.032),  # 2: Burun yan etek (pervane ustunde)
        (0.000,  0.090, 0.032),  # 3: Burun alt merkez (TOF400C pencere ustu)
        (0.000,  0.054, 0.076),  # 4: On sirt kret (ESP32 ustu +5.4mm aciklik)
        (0.027,  0.050, 0.065),  # 5: On omuz kirilma
        (0.032,  0.032, 0.032),  # 6: On yan etek
        (0.000, -0.008, 0.080),  # 7: Merkez sirt zirve (Pi 5 sogutucu ustu)
        (0.034, -0.008, 0.062),  # 8: Merkez omuz
        (0.038, -0.008, 0.022),  # 9: Merkez yanak (ust plakaya iner, pervane disi)
        (0.000, -0.074, 0.070),  # 10: Arka sirt tepe (E220 LoRa ustu)
        (0.020, -0.072, 0.056),  # 11: Arka omuz
        (0.022, -0.072, 0.032),  # 12: Arka yan etek (pervane ustunde)
        (0.000, -0.096, 0.046),  # 13: Kuyruk ucu (SMA cikisi)
        (0.012, -0.092, 0.034),  # 14: Kuyruk alt kenar
    ]

    n_pts = len(profile)
    for x, y, z in profile:
        verts.append((x, y, z))
    for x, y, z in profile:
        verts.append((-x, y, z))

    half_faces = [
        (0, 1, 2, 3),
        (0, 4, 5, 1),
        (1, 5, 6, 2),
        (4, 7, 8, 5),
        (5, 8, 9, 6),
        (7, 10, 11, 8),
        (8, 11, 12, 9),
        (10, 13, 14, 11),
        (11, 14, 12),
    ]

    for f in half_faces:
        faces.append(f)
        if len(f) == 4:
            faces.append((f[0] + n_pts, f[3] + n_pts, f[2] + n_pts, f[1] + n_pts))
        else:
            faces.append((f[0] + n_pts, f[2] + n_pts, f[1] + n_pts))

    mesh = bpy.data.meshes.new("Avci_Canopy_V8_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("Avci Drone | Stealth Canopy V8", mesh)
    SCENE.collection.objects.link(obj)
    return finish_mesh(obj, "Avci Drone | Stealth Canopy V8", CANOPY_MAT, smooth=False, bevel=0.0008, explode=CANOPY_EXPLODE)


build_stealth_canopy()

# Dielektrik Radar Burun Radomu (Kamera/TOF penceresinin ustunu taclandirir)
add_cube("Radar Radome | dielectric nose crown", (0.0, 0.092, 0.046), (0.022, 0.018, 0.012),
         RADOME_MAT, 0.002, CANOPY_EXPLODE)

# Dorsal Stealth Sirt Kanatcigi
add_cube("Canopy | dorsal stealth spine", (0.0, -0.035, 0.082), (0.004, 0.078, 0.016),
         CARBON_EDGE, 0.0008, CANOPY_EXPLODE)

# Cift Tarafli NACA Tipi Sogutma Kanallari (Pi 5 Aktif Sogutucu hizasinda)
for side, nx in (("left", -0.035), ("right", 0.035)):
    add_cube("Canopy | " + side + " NACA duct", (nx, -0.006, 0.044), (0.006, 0.032, 0.011),
             MOTOR_DARK, 0.0005, CANOPY_EXPLODE)

# Beitian BE-220 M10 GNSS GPS Modulu (Arka Kanopi Sirti Uzerinde Acik Gorus @ Z=+84 mm)
GPS_UP = (0.0, 0.0, 0.128)
add_cylinder("BE-220 GPS | dorsal mast", (0.0, -0.034, 0.0785), 0.005, 0.007, CARBON_EDGE, vertices=16, explode=GPS_UP)
add_cube("BE-220 M10 GPS | housing (22x20x6mm)", (0.0, -0.034, 0.084), (0.020, 0.022, 0.006),
         LORA_CASE, 0.0008, GPS_UP)
add_cube("BE-220 M10 GPS | ceramic patch antenna", (0.0, -0.034, 0.0875), (0.014, 0.014, 0.002),
         CSI_RIBBON, 0.0003, GPS_UP)
add_text("BE-220 GPS | silkscreen", "M10 GNSS", (0.0, -0.034, 0.0890), 0.0022, MOTOR_DARK, explode=GPS_UP)


# -----------------------------------------------------------------------------
# Zemin, Aydinlatma ve Kamera
# -----------------------------------------------------------------------------

if SHOW_STUDIO_FLOOR:
    bpy.ops.mesh.primitive_plane_add(size=200.0, location=(0.0, 0.0, -0.34))
    floor_obj = bpy.context.object
    floor_obj.name = "Studio floor"
    floor_obj.data.materials.append(FLOOR_MAT)
    for pad_name, pad_loc, pad_radius in (
            ("Studio pad | drone home ring", (0.0, 0.0, -0.339), 0.165),
            ("Studio pad | net target ring", (0.0, 0.365, -0.339), 0.120)):
        bpy.ops.mesh.primitive_torus_add(major_segments=48, minor_segments=10,
                                         major_radius=pad_radius, minor_radius=0.0035,
                                         location=pad_loc)
        pad = bpy.context.object
        pad.name = pad_name
        pad.data.materials.append(PAD_MAT)


def point_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()


bpy.ops.object.camera_add(location=(0.68, 0.60, 0.38))
camera = bpy.context.object
camera.name = "Studio camera | three-quarter view"
point_at(camera, (0.0, 0.06, -0.035))
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 0.94
camera.data.lens = 52
SCENE.camera = camera


def add_area_light(name, location, energy, color, size, target):
    light_data = bpy.data.lights.new(name, 'AREA')
    light_data.energy = energy
    light_data.color = color
    light_data.shape = 'DISK'
    light_data.size = size
    light_obj = bpy.data.objects.new(name, light_data)
    SCENE.collection.objects.link(light_obj)
    light_obj.location = location
    point_at(light_obj, target)
    return light_obj


add_area_light("Key | softbox", (0.45, -0.10, 0.62), 10, (0.82, 0.88, 1.0), 0.44, (0.0, 0.04, 0.0))
add_area_light("Fill | warm softbox", (-0.55, 0.25, 0.38), 5.5, (1.0, 0.65, 0.38), 0.38, (0.0, 0.0, 0.0))
add_area_light("Rim | cool strip", (0.0, 0.68, 0.50), 13, (0.26, 0.55, 1.0), 0.34, (0.0, 0.04, 0.0))


# -----------------------------------------------------------------------------
# Animasyon: Monte -> Patlatilmis Montaj -> -15 Deg Ag Firlatma -> Kalkis
# -----------------------------------------------------------------------------

for obj, offset in ANIMATED_PARTS:
    base = BASE_LOCATIONS[obj]
    exploded = base + offset
    key_transform(obj, 1, location=base)
    key_transform(obj, 24, location=base)
    key_transform(obj, 52, location=exploded)
    key_transform(obj, 72, location=exploded)
    key_transform(obj, 100, location=base)
    key_transform(obj, 126, location=base)

# Pervaneler (CW/CCW ters donuslu)
TWO_PI = 2.0 * math.pi
for prop, spin_sign in PROPELLERS:
    r0 = prop.rotation_euler[2]
    for frame, extra_turns in ((1, 0.0), (24, 0.0), (52, 0.0), (72, 0.0), (100, 0.0),
                               (112, 0.5), (126, 4.0), (190, 24.0), (240, 36.0)):
        key_transform(prop, frame, rotation_z=r0 + spin_sign * extra_turns * TWO_PI)

# -15 Derece Asagi Egimli Ag Firlatma Yorungesi
dir_y = math.cos(LAUNCHER_PITCH)
dir_z = math.sin(LAUNCHER_PITCH)
for frame, travel, net_scale in (
    (1,   0.000, (0.055, 0.055, 0.055)),
    (126, 0.000, (0.055, 0.055, 0.055)),
    (128, 0.000, (0.055, 0.055, 0.055)),
    (130, 0.045, (0.24,  0.24,  0.24)),
    (133, 0.110, (0.60,  0.60,  0.60)),
    (136, 0.180, (1.00,  1.00,  1.00)),
    (160, 0.210, (1.00,  1.00,  1.00)),
    (190, 0.220, (1.00,  1.00,  1.00)),
    (240, 0.220, (1.00,  1.00,  1.00)),
):
    if frame <= 136:
        loc = (0.0, NET_HOME[1] + travel * dir_y, NET_HOME[2] + travel * dir_z)
    elif frame == 160:
        loc = (0.0, 0.345, -0.175)
    else:
        loc = (0.0, 0.365, -0.228)
    key_transform(net_grid, frame, location=loc, scale=net_scale)
    key_transform(net_border, frame, location=loc, scale=net_scale)

bundle_base_scale = bundle.scale.copy()
for frame, factor in ((1, 1.0), (126, 1.0), (128, 1.0), (130, 0.78), (133, 0.28), (136, 0.001), (240, 0.001)):
    key_transform(bundle, frame, scale=tuple(c * factor for c in bundle_base_scale))

for frame, factor in ((1, 1.0), (126, 1.0), (128, 1.28), (130, 1.32), (133, 1.14), (136, 1.0), (240, 1.0)):
    key_transform(spring, frame, scale=(1.0, 1.0, factor))

for frame, loc in ((1, CATCH_HOME), (126, CATCH_HOME), (128, CATCH_DROP), (240, CATCH_DROP)):
    key_transform(retainer, frame, location=loc)

# Namlu Parlamasi
bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.011, location=flash_pos)
muzzle_flash = bpy.context.object
muzzle_flash.name = "Net pod | muzzle flash"
muzzle_flash.data.materials.append(FLASH_MAT)
for frame, flash_scale in ((1, 0.001), (126, 0.001), (128, 1.0), (131, 0.5), (135, 0.001), (240, 0.001)):
    key_transform(muzzle_flash, frame, scale=(flash_scale, flash_scale, flash_scale))

blink_emission(LED_GREEN, 1)
blink_emission(LED_RED, 0)
blink_emission(LED_BLUE, 1)
blink_emission(LED_CYAN, 0)

# Kalkis
LIFT = Vector((0.0, 0.0, 0.30))
for obj, _offset in ANIMATED_PARTS:
    if obj in NET_OBJECTS:
        continue
    base = BASE_LOCATIONS[obj]
    key_transform(obj, 141, location=base)
    key_transform(obj, 190, location=base + LIFT)
    key_transform(obj, 240, location=base + LIFT)

camera.data.keyframe_insert(data_path="ortho_scale", frame=1)
camera.data.keyframe_insert(data_path="ortho_scale", frame=126)
camera.data.ortho_scale = 0.78
camera.data.keyframe_insert(data_path="ortho_scale", frame=141)
camera.data.keyframe_insert(data_path="ortho_scale", frame=240)

for animated in [obj for obj, _o in ANIMATED_PARTS] + [muzzle_flash, camera.data]:
    linearize_interpolation(animated)

for frame, label in ((1, "ASSEMBLED"), (52, "EXPLODED VIEW"), (100, "REASSEMBLED"),
                     (128, "POD RELEASE (-15 DEG)"), (133, "NET EJECT"), (136, "NET OPEN"),
                     (141, "LIFT-OFF"), (240, "HOLD")):
    SCENE.timeline_markers.new(label, frame=frame)

SCENE.frame_set(1)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            region_3d = area.spaces.active.region_3d
            region_3d.view_perspective = 'PERSP'
            region_3d.view_location = (0.0, 0.06, -0.035)
            region_3d.view_distance = 0.74
            region_3d.view_rotation = camera.rotation_euler.to_quaternion()
            region_3d.view_perspective = 'CAMERA'

MODEL_SUMMARY = (
    "TEKNOFEST AVCI DRONE V8 MODELI HAZIRLANDI! (AUW: 1680 g | CG_y: -0.57 mm)",
    'HSKRC Mark4 7" (295 mm) gercek capraz 5 mm kollar, standoff ve inis ayaklari',
    "4x Emax ECO II 2807 1300KV motor + HQProp 7040 pervaneler",
    "SpeedyBee F405 V4 60A stack + 2x FPV UBEC 5V 3A + 1000uF kapasitor",
    "Raspberry Pi 5 (56x85 mm) + aktif sogutucu + 40-pin GPIO",
    "EBYTE E220 LoRa + UART kablolari + 868MHz SMA anten",
    "ESP32-WROOM-32U + harici 2.4GHz anten",
    "Pi Kamera 3 + TOF400C (VL53L1X) mesafe sensoru",
    "6S 5200mAh LiPo + XT60 ve balans soketi",
    "Stealth canopy, NACA menfezleri ve animasyonlu net podu",
)


def print_model_summary(lines=MODEL_SUMMARY):
    """Olusturulan sahnenin temel bilesenlerini konsola yazar."""
    separator = "=" * 68
    print(separator)
    print(lines[0])
    for line in lines[1:]:
        print(" - " + line)
    print(separator)


print_model_summary()
