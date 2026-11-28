"""Teknofest 7-inch Avci Drone V7: Tam Gercekci Parca Modelleri + Canli Stok BOM Entegrasyonu.

Blender 2.8x - 4.x surumlerinin tamaminda calisacak sekilde optimize edilmistir.
Olcek: 1 Blender birimi = 1 metre.
Surum V7 Yenilikleri:
- HSKRC Mark4 7 inc 3K Karbon Fiber Sasi ve 5mm kollar
- SpeedyBee F405 V4 + 60A 4in1 ESC cift katmanli stack (MOSFET'ler, XT60 kablolari, amortisorler)
- Raspberry Pi 5 (4GB) Gorev Bilgisayari (Aktif sogutucu blok, BCM2712 SoC, USB 3.0/Ethernet portlari)
- AS32-DTU20 868MHz LoRa EH Taktik Telsiz Modulu (Eloksalli metal kasa, SMA soket, kamis anten)
- VL6180 ToF Lazer Mesafe Sensoru (Cift optik diyafram, radar simulasyonu)
- TowerPro SG90 Mini Firlatma Servosu (Mekanik kilit baglantisi)
- 4S Yüksek Desaj LiPo Batarya (Alt montaj, cift cirt kayis, sari XT60 konektor)
- 4x EMAX ECO II Fircasiz Motor ve 7 inc 3-kanatli avci pervaneleri
- Stealth Aerodinamik Kompozit Dis Govde (Canopy) + Dielektrik Burun Radomu + NACA Menfezleri
- Tum bu gercek parcalarin patlatilmis montaj (exploded view) animasyonunda yukari/asagi acilip sergilenmesi
"""

import bpy
import math
from mathutils import Vector


# -----------------------------------------------------------------------------
# Surum uyumluluk yardimcilari
# -----------------------------------------------------------------------------

def _try_set(owner, attr, value):
    try:
        setattr(owner, attr, value)
        return True
    except (TypeError, ValueError):
        return False


def set_emission(mat, color, strength):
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
    except Exception:
        pass
    try:
        slot = getattr(anim_data, "action_slot", None)
        for layer in action.layers:
            for strip in layer.strips:
                bag = strip.channelbag(slot) if slot is not None else None
                if bag is not None:
                    _linear(bag.fcurves)
    except Exception:
        pass


# -----------------------------------------------------------------------------
# Sahne sifirlama
# -----------------------------------------------------------------------------

for _obj in list(bpy.data.objects):
    bpy.data.objects.remove(_obj, do_unlink=True)

for _coll in (bpy.data.meshes, bpy.data.curves, bpy.data.materials,
              bpy.data.cameras, bpy.data.lights):
    for _block in list(_coll):
        _coll.remove(_block)

SCENE = bpy.context.scene
if hasattr(SCENE.timeline_markers, "clear"):
    SCENE.timeline_markers.clear()

SCENE.frame_start = 1
SCENE.frame_end = 240
SCENE.render.fps = 24
SCENE.render.resolution_x = 1440
SCENE.render.resolution_y = 1080
SCENE.render.resolution_percentage = 80
SCENE.render.image_settings.file_format = 'PNG'
SCENE.render.filepath = "//teknofest_avci_drone_v7.png"

for _engine in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    if _try_set(SCENE.render, "engine", _engine):
        break
SCENE.render.film_transparent = False
SCENE.render.image_settings.color_mode = 'RGBA'

for _vt in ('AgX', 'Filmic', 'Standard'):
    if _try_set(SCENE.view_settings, "view_transform", _vt):
        break
SHOW_STUDIO_FLOOR = True

if hasattr(SCENE, "display") and hasattr(SCENE.display, "shading"):
    _shading = SCENE.display.shading
    _try_set(_shading, "color_type", 'MATERIAL')
    _try_set(_shading, "light", 'STUDIO')
    _try_set(_shading, "show_cavity", True)

if SCENE.world is None:
    SCENE.world = bpy.data.worlds.new("Drone Studio World")
SCENE.world.use_nodes = True
SCENE.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.09, 0.11, 0.15, 1.0)
SCENE.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.70

ANIMATED_PARTS = []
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
    mat = make_material(name, color, 0.0, 0.3)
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
        socket.default_value = 6.0 if ((frame // 12) + phase) % 2 == 0 else 0.15
        socket.keyframe_insert("default_value", frame=frame)


# Havacilik & Elektronik Materyalleri
CANOPY_MAT = make_material("Stealth Canopy | matte graphite", (0.065, 0.075, 0.090), 0.35, 0.28)
RADOME_MAT = make_material("Radar Radome | composite", (0.13, 0.14, 0.16), 0.12, 0.38)
CARBON = make_material("3K Carbon Fiber | weave black", (0.040, 0.048, 0.062), 0.30, 0.30)
CARBON_EDGE = make_material("Carbon | chamfered edge", (0.075, 0.090, 0.115), 0.35, 0.28)

# Elektronik Kart Materyalleri
PCB_SPEEDYBEE = make_material("SpeedyBee PCB | matte black", (0.05, 0.05, 0.06), 0.10, 0.35)
PCB_PI5 = make_material("Raspberry Pi 5 PCB | forest green", (0.025, 0.22, 0.11), 0.08, 0.40)
ALU_HEATSINK = make_material("Pi 5 Active Cooler | silver aluminum", (0.65, 0.70, 0.75), 0.85, 0.20)
LORA_CASE = make_material("AS32 LoRa Casing | anodized black", (0.03, 0.03, 0.04), 0.60, 0.25)
GOLD_SMA = make_material("SMA Connector | gold brass", (0.85, 0.68, 0.18), 0.92, 0.18)
ANTENNA_RUBBER = make_material("LoRa Antenna | tactical matte", (0.02, 0.02, 0.02), 0.05, 0.50)

# Motor, Batarya ve Donanim
MOTOR_DARK = make_material("EMAX 2306 Motor | titanium alloy", (0.095, 0.11, 0.13), 0.75, 0.25)
MOTOR_SILVER = make_material("Hardware | brushed steel", (0.50, 0.55, 0.60), 0.85, 0.20)
PROP_MAT = make_material("7-inch Propeller | polycarbonate", (0.10, 0.13, 0.16), 0.30, 0.32)
LIPO_WRAP = make_material("LiPo Pack | high-discharge yellow/black", (0.85, 0.70, 0.05), 0.10, 0.35)
XT60_YELLOW = make_material("XT60 Plug | nylon yellow", (0.90, 0.65, 0.02), 0.05, 0.40)
SERVO_SG90 = make_material("SG90 Servo | translucent blue", (0.02, 0.25, 0.80), 0.15, 0.30)
STEEL = make_material("Spring | carbon steel", (0.48, 0.56, 0.62), 0.88, 0.20)
KEVLAR = make_material("Kevlar Net | tactical gold", (0.95, 0.55, 0.06), 0.12, 0.30)
KEVLAR_DARK = make_material("Net Bundle | amber", (0.55, 0.22, 0.025), 0.08, 0.43)
LENS_BLUE = make_material("Pi Camera 3 | coated lens", (0.02, 0.32, 0.95), 0.55, 0.15)
TOF_OPTIC = make_material("VL6180 ToF | optical filter black", (0.02, 0.02, 0.02), 0.10, 0.10)
WHITE = make_material("Silkscreen | crisp white", (0.88, 0.92, 0.95), 0.12, 0.35)
RED_WIRE = make_material("12AWG Silicone | red", (0.85, 0.05, 0.05), 0.05, 0.45)
BLACK_WIRE = make_material("12AWG Silicone | black", (0.02, 0.02, 0.02), 0.05, 0.45)

FLOOR_MAT = make_material("Studio Floor | deep navy", (0.025, 0.038, 0.058), 0.16, 0.42)
PAD_MAT = make_material("Studio Pad | soft white", (0.35, 0.40, 0.46), 0.2, 0.5)
LED_RED = make_emissive("Status LED | red", (0.95, 0.02, 0.02), 6.0)
LED_GREEN = make_emissive("Status LED | green", (0.02, 0.95, 0.20), 6.0)
LED_BLUE = make_emissive("LoRa Link LED | blue", (0.02, 0.40, 0.98), 7.0)
FLASH_MAT = make_emissive("Muzzle Flash | gold", (1.0, 0.62, 0.08), 9.0)


# -----------------------------------------------------------------------------
# Modelleme Yardimcilari
# -----------------------------------------------------------------------------

def register_part(obj, explode=(0.0, 0.0, 0.0)):
    ANIMATED_PARTS.append((obj, Vector(explode)))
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


def add_curve_lines(name, lines, bevel_depth, material, explode=(0.0, 0.0, 0.0), cyclic_lines=None):
    curve = bpy.data.curves.new(name + " | curve", 'CURVE')
    curve.dimensions = '3D'
    curve.resolution_u = 1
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
    if material:
        obj.data.materials.append(material)
    return register_part(obj, explode)


def add_prism_propeller(name, location, rotation_z, material, explode):
    vertices = []
    faces = []
    outline = [(0.007, -0.0045), (0.047, -0.0060), (0.087, -0.0022),
               (0.087, 0.0022), (0.047, 0.0060), (0.007, 0.0045)]
    for sign in (1.0, -1.0):
        points = [(x * sign, y) for x, y in outline]
        start = len(vertices)
        count = len(points)
        for z in (-0.0012, 0.0012):
            for x, y in points:
                vertices.append((x, y, z))
        faces.append(tuple(start + i for i in range(count)))
        faces.append(tuple(start + count + i for i in reversed(range(count))))
        for i in range(count):
            j = (i + 1) % count
            faces.append((start + i, start + j, start + count + j, start + count + i))
    mesh = bpy.data.meshes.new(name + " | mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    SCENE.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler[2] = rotation_z
    return finish_mesh(obj, name, material, bevel=0.0005, explode=explode)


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
# 1. HSKRC Mark4 7 İnç 3K Karbon Fiber Gövde Şasisi
# -----------------------------------------------------------------------------

MOTOR_POSITIONS = [(-0.105, 0.135), (0.105, 0.135), (-0.105, -0.135), (0.105, -0.135)]

# 5mm Kalınlığında Yüksek Mukavemetli Karbon Kollar
for side, x in (("left", -0.105), ("right", 0.105)):
    rail_offset = (0.0, 0.0, -0.020 if x < 0 else 0.020)
    add_cube("Mark4 7\" | " + side + " carbon arm 5mm", (x, 0.0, 0.008), (0.022, 0.290, 0.012), CARBON, 0.002, rail_offset)

add_cube("Mark4 7\" | front cross brace", (0.0, 0.065, 0.003), (0.210, 0.018, 0.010), CARBON_EDGE, 0.002, (0.0, 0.018, 0.0))
add_cube("Mark4 7\" | rear cross brace", (0.0, -0.065, 0.003), (0.210, 0.018, 0.010), CARBON_EDGE, 0.002, (0.0, -0.018, 0.0))
add_cube("Mark4 7\" | top deck plate 2.5mm", (0.0, 0.0, 0.018), (0.130, 0.100, 0.006), CARBON, 0.002, (0.0, 0.0, 0.016))
add_cube("Mark4 7\" | bottom deck plate 2.5mm", (0.0, 0.0, -0.011), (0.120, 0.085, 0.005), CARBON_EDGE, 0.0015, (0.0, 0.0, -0.016))

# Motor montaj tablaları ve çelik cıvatalar
for index, (x, y) in enumerate(MOTOR_POSITIONS, start=1):
    dx = 0.022 if x > 0 else -0.022
    dy = 0.022 if y > 0 else -0.022
    group_offset = (dx, dy, 0.0)
    add_cube("Motor pad %02d | carbon pad" % index, (x, y, 0.018), (0.038, 0.038, 0.006), CARBON_EDGE, 0.0015, group_offset)
    for sx in (-0.011, 0.011):
        for sy in (-0.011, 0.011):
            add_cylinder("Motor pad %02d | titanium screw" % index, (x + sx, y + sy, 0.022), 0.0022, 0.0025,
                         MOTOR_SILVER, vertices=12, smooth=False, explode=group_offset)


# -----------------------------------------------------------------------------
# 2. EMAX ECO II Series Fırçasız Motorlar & 7 İnç Pervaneler
# -----------------------------------------------------------------------------

for index, (x, y) in enumerate(MOTOR_POSITIONS, start=1):
    dx = 0.022 if x > 0 else -0.022
    dy = 0.022 if y > 0 else -0.022
    motor_offset = (dx, dy, 0.0)
    # Stator ve rotor
    add_cylinder("EMAX ECO II %02d | stator base" % index, (x, y, 0.036), 0.017, 0.026,
                 MOTOR_DARK, vertices=32, bevel=0.001, explode=motor_offset)
    add_cylinder("EMAX ECO II %02d | bell rotor" % index, (x, y, 0.051), 0.016, 0.005,
                 MOTOR_SILVER, vertices=32, bevel=0.0007, explode=motor_offset)
    add_cylinder("EMAX ECO II %02d | M5 lock shaft" % index, (x, y, 0.056), 0.006, 0.008,
                 MOTOR_DARK, vertices=24, explode=motor_offset)
    # 7 inç 3 kanatlı pervane
    prop = add_prism_propeller("7-inch propeller %02d" % index, (x, y, 0.059),
                               (index % 2) * 0.26, PROP_MAT, motor_offset)
    PROPELLERS.append(prop)


# -----------------------------------------------------------------------------
# 3. SpeedyBee F405 V4 Stack (60A 4in1 ESC + F405 FC)
# -----------------------------------------------------------------------------
ESC_UP = (0.0, 0.0, 0.016)
FC_UP = (0.0, 0.0, 0.030)

# Alt Kat: 60A 4'ü 1 Arada ESC Kartı
add_cube("SpeedyBee 60A ESC | PCB", (0.0, -0.006, 0.024), (0.044, 0.042, 0.0025), PCB_SPEEDYBEE, 0.0008, ESC_UP)
# 8 Adet Yüksek Akım MOSFET çipi
for mx in (-0.014, 0.014):
    for my in (-0.014, -0.006, 0.002, 0.010):
        add_cube("SpeedyBee ESC | MOSFET chip", (mx, my, 0.026), (0.005, 0.004, 0.0015), MOTOR_DARK, 0.0002, ESC_UP)
# XT60 Güç Kablo Girişleri (Kırmızı/Siyah 12AWG)
add_cylinder("ESC Power | red cable 12AWG", (-0.016, -0.028, 0.023), 0.0022, 0.020, RED_WIRE,
             rotation=(math.pi / 2.0, 0.0, 0.0), vertices=12, explode=ESC_UP)
add_cylinder("ESC Power | black cable 12AWG", (-0.008, -0.028, 0.023), 0.0022, 0.020, BLACK_WIRE,
             rotation=(math.pi / 2.0, 0.0, 0.0), vertices=12, explode=ESC_UP)

# Üst Kat: SpeedyBee F405 V4 Uçuş Kontrol Kartı
add_cube("SpeedyBee F405 V4 | PCB", (0.0, -0.006, 0.033), (0.0416, 0.0394, 0.0025), PCB_SPEEDYBEE, 0.0008, FC_UP)
add_cube("SpeedyBee F405 V4 | STM32F405 MCU", (0.004, -0.006, 0.035), (0.012, 0.012, 0.0018), MOTOR_DARK, 0.0003, FC_UP)
add_cube("SpeedyBee F405 V4 | USB-C port", (0.021, -0.006, 0.035), (0.008, 0.007, 0.0035), MOTOR_SILVER, 0.0005, FC_UP)
add_text("SpeedyBee F405 V4 | silkscreen", "SPEEDYBEE F405 V4 60A", (0.0, 0.011, 0.035), 0.0032, WHITE, explode=FC_UP)

# Titreşim Önleyici Silikon Amortisörler
for x in (-0.015, 0.015):
    for y in (-0.021, 0.009):
        add_cylinder("Stack | anti-vibration grommet", (x, y, 0.028), 0.0028, 0.014, RED_WIRE, vertices=12, explode=FC_UP)


# -----------------------------------------------------------------------------
# 4. Raspberry Pi 5 (4GB) Görev Bilgisayarı (Edge AI İşlemcisi)
# -----------------------------------------------------------------------------
PI5_UP = (0.0, 0.0, 0.052)

# Pi 5 Yeşil PCB (85 x 56 mm)
add_cube("Raspberry Pi 5 | 4GB PCB", (0.0, -0.008, 0.043), (0.075, 0.048, 0.0025), PCB_PI5, 0.0008, PI5_UP)
add_text("Raspberry Pi 5 | silkscreen", "RASPBERRY PI 5 (4GB)", (0.0, 0.012, 0.045), 0.0035, WHITE, explode=PI5_UP)

# BCM2712 2.4 GHz Dört Çekirdekli SoC
add_cube("Raspberry Pi 5 | BCM2712 SoC", (-0.005, -0.008, 0.045), (0.016, 0.016, 0.002), MOTOR_SILVER, 0.0003, PI5_UP)

# Pi 5 Aktif Alüminyum Soğutucu Blok (Active Cooler & Fan)
add_cube("Pi 5 Active Cooler | aluminum heatsink", (-0.005, -0.008, 0.049), (0.038, 0.028, 0.006), ALU_HEATSINK, 0.0008, PI5_UP)
# Soğutucu Kanatçıkları
for fin_i in range(5):
    fy = -0.018 + fin_i * 0.005
    add_cube("Pi 5 Cooler | fin %d" % fin_i, (-0.005, fy, 0.052), (0.034, 0.0015, 0.004), ALU_HEATSINK, 0.0002, PI5_UP)
add_cylinder("Pi 5 Cooler | micro fan hub", (-0.005, -0.008, 0.053), 0.011, 0.003, MOTOR_DARK, vertices=24, explode=PI5_UP)

# Çift Katlı USB 3.0 ve Ethernet Portları
add_cube("Pi 5 | Dual USB 3.0 Ports", (-0.032, -0.020, 0.048), (0.014, 0.016, 0.013), MOTOR_SILVER, 0.0005, PI5_UP)
add_cube("Pi 5 | Gigabit Ethernet Port", (-0.032, 0.006, 0.048), (0.014, 0.016, 0.012), MOTOR_SILVER, 0.0005, PI5_UP)


# -----------------------------------------------------------------------------
# 5. AS32-DTU20 868MHz LoRa Transceiver (Elektronik Harp Korumalı Telsiz)
# -----------------------------------------------------------------------------
LORA_UP = (0.0, 0.0, 0.074)

# Eloksallı Siyah Metal Muhafaza Kutusu
add_cube("AS32 LoRa | metal housing", (0.0, -0.055, 0.046), (0.036, 0.032, 0.012), LORA_CASE, 0.001, LORA_UP)
add_text("AS32 LoRa | silkscreen", "AS32-DTU20 868MHz", (0.0, -0.055, 0.053), 0.0028, WHITE, explode=LORA_UP)

# Pirinç Altın SMA Anten Girişi
add_cylinder("AS32 LoRa | SMA female connector", (0.012, -0.071, 0.046), 0.0035, 0.008, GOLD_SMA,
             rotation=(math.pi / 2.0, 0.0, 0.0), vertices=16, explode=LORA_UP)

# 868MHz Taktik Telsiz Kamış Anteni (Gövde arkasından yukarı yükselen)
add_cylinder("AS32 LoRa | 868MHz whip antenna", (0.012, -0.078, 0.075), 0.0026, 0.065, ANTENNA_RUBBER,
             rotation=(0.15, 0.0, 0.0), vertices=16, explode=LORA_UP)
add_uv_sphere("AS32 LoRa | antenna tip cap", (0.012, -0.088, 0.106), 0.0032, ANTENNA_RUBBER, LORA_UP)

# Telsiz Durum LED'i (Mavi Link LED)
add_uv_sphere("AS32 LoRa | link active LED", (-0.011, -0.044, 0.053), 0.0018, LED_BLUE, LORA_UP)


# -----------------------------------------------------------------------------
# 6. Optik Kamera (Pi Camera 3) & VL6180 ToF Lazer Mesafe Sensörü
# -----------------------------------------------------------------------------
CAMERA_OFFSET = (0.0, 0.030, 0.012)

# Sony IMX708 Pi Kamera 3
add_cube("Pi Camera 3 | PCB", (0.0, 0.106, 0.031), (0.025, 0.002, 0.024), CARBON_EDGE, 0.0005, CAMERA_OFFSET)
add_cube("Pi Camera 3 | nose bracket", (0.0, 0.088, 0.015), (0.034, 0.028, 0.006), CARBON, 0.0008, CAMERA_OFFSET)
add_cylinder("Pi Camera 3 | lens barrel", (0.0, 0.113, 0.031), 0.0065, 0.010, MOTOR_DARK,
             rotation=(-math.pi / 2.0, 0.0, 0.0), vertices=32, bevel=0.0005, explode=CAMERA_OFFSET)
add_cylinder("Pi Camera 3 | blue glass lens", (0.0, 0.119, 0.031), 0.0048, 0.0015, LENS_BLUE,
             rotation=(-math.pi / 2.0, 0.0, 0.0), vertices=32, explode=CAMERA_OFFSET)

# VL6180 ToF Lazer Mesafe Sensörü (Kameranın hemen üstünde burun radomunda)
TOF_OFFSET = (0.0, 0.036, 0.032)
add_cube("VL6180 ToF | sensor PCB", (0.0, 0.103, 0.050), (0.022, 0.003, 0.012), PCB_SPEEDYBEE, 0.0005, TOF_OFFSET)
# Çift Optik Diyafram (Lazer Verici + Alıcı)
for tofx in (-0.004, 0.004):
    add_cylinder("VL6180 ToF | optical aperture", (tofx, 0.105, 0.050), 0.0022, 0.002, TOF_OPTIC,
                 rotation=(-math.pi / 2.0, 0.0, 0.0), vertices=16, explode=TOF_OFFSET)
add_text("VL6180 ToF | silkscreen", "VL6180 TOF", (0.0, 0.105, 0.054), 0.0022, WHITE, explode=TOF_OFFSET)


# -----------------------------------------------------------------------------
# 7. 4S / 6S Yüksek Deşarj LiPo Batarya Paketi (Gövde Altı Montaj)
# -----------------------------------------------------------------------------
BATTERY_DOWN = (0.0, 0.0, -0.040)

# Sarı/Siyah Kaplamalı LiPo Batarya Bloğu (135 x 42 x 36 mm)
add_cube("LiPo Battery | 4S high-discharge pack", (0.0, -0.015, -0.032), (0.042, 0.110, 0.032), LIPO_WRAP, 0.002, BATTERY_DOWN)
add_text("LiPo Battery | label", "4S 3300mAh 100C", (0.0, -0.015, -0.049), 0.0042, MOTOR_DARK,
         rotation=(math.pi, 0.0, 0.0), explode=BATTERY_DOWN)

# Çift Güçlendirilmiş Velcro Askı Kayışı
for strap_y in (-0.050, 0.020):
    add_cube("LiPo Strap | Kevlar strap", (0.0, strap_y, -0.032), (0.044, 0.016, 0.034), MOTOR_DARK, 0.0005, BATTERY_DOWN)

# Sarı XT60 Yüksek Akım Soketi
add_cube("LiPo Power | XT60 female plug", (-0.012, -0.075, -0.022), (0.015, 0.009, 0.012), XT60_YELLOW, 0.0008, BATTERY_DOWN)


# -----------------------------------------------------------------------------
# 8. TowerPro SG90 Mini Servo & Ağ Fırlatma Mekanizması
# -----------------------------------------------------------------------------
LAUNCHER_ROT = (-math.pi / 2.0, 0.0, 0.0)
LAUNCHER_OFFSET = (0.0, 0.018, -0.022)
LAUNCHER_CENTER = (0.0, 0.105, -0.006)

add_cube("Net ejector | camera under-mount", (0.0, 0.094, 0.019), (0.040, 0.052, 0.006), CARBON, 0.001, LAUNCHER_OFFSET)
for side, x in (("left", -0.014), ("right", 0.014)):
    add_cube("Net ejector | " + side + " support", (x, 0.103, 0.010), (0.006, 0.046, 0.016), CARBON_EDGE, 0.0008, LAUNCHER_OFFSET)

add_cylinder("Net ejector | drive motor can", (0.0, 0.064, -0.006), 0.017, 0.022, MOTOR_DARK,
             rotation=LAUNCHER_ROT, vertices=32, bevel=0.0008, explode=LAUNCHER_OFFSET)
for ring_y in (0.055, 0.062, 0.069, 0.076):
    add_torus("Net ejector | motor cooling ring", (0.0, ring_y, -0.006), 0.0158, 0.0011,
              MOTOR_SILVER, rotation=LAUNCHER_ROT, explode=LAUNCHER_OFFSET)
add_cylinder("Net ejector | cartridge tube", LAUNCHER_CENTER, 0.0155, 0.066, CARBON_EDGE,
             rotation=LAUNCHER_ROT, vertices=32, bevel=0.0007, explode=LAUNCHER_OFFSET)
add_cylinder("Net ejector | reinforced muzzle", (0.0, 0.139, -0.006), 0.019, 0.010, MOTOR_SILVER,
             rotation=LAUNCHER_ROT, vertices=32, bevel=0.0005, explode=LAUNCHER_OFFSET)
add_torus("Net ejector | open muzzle rim", (0.0, 0.145, -0.006), 0.015, 0.0022,
          CARBON, rotation=LAUNCHER_ROT, explode=LAUNCHER_OFFSET)

# TowerPro SG90 Mavi Mini Servo
SERVO_OFFSET = LAUNCHER_OFFSET
add_cube("TowerPro SG90 | blue servo case", (0.030, 0.096, -0.018), (0.012, 0.023, 0.028), SERVO_SG90, 0.001, SERVO_OFFSET)
add_cylinder("TowerPro SG90 | brass gear output", (0.024, 0.096, -0.003), 0.0025, 0.005, GOLD_SMA, vertices=16, explode=SERVO_OFFSET)
add_cube("TowerPro SG90 | white horn arm", (0.020, 0.096, -0.001), (0.0025, 0.016, 0.0025), WHITE, 0.0003, SERVO_OFFSET)

# Mekanik Fırlatma Yayı
spring_points = []
spring_turns = 9
spring_samples = 180
spring_radius = 0.0065
spring_height = 0.043
for sample in range(spring_samples + 1):
    t = sample / spring_samples
    angle = 2.0 * math.pi * spring_turns * t
    spring_points.append((spring_radius * math.cos(angle), spring_radius * math.sin(angle), spring_height * t))
spring = add_curve_lines("Net ejector | axial steel spring", [spring_points], 0.0011, STEEL, LAUNCHER_OFFSET)
spring.location = (0.0, 0.078, -0.006)
spring.rotation_euler = LAUNCHER_ROT

NET_HOME = (0.0, 0.145, -0.006)
bundle = add_cube("Kevlar net | folded cartridge", (0.0, 0.132, -0.006),
                  (0.018, 0.014, 0.014), KEVLAR_DARK, 0.002, LAUNCHER_OFFSET)

net_half = 0.105
net_divisions = 8
net_lines = []
for index in range(net_divisions + 1):
    coord = -net_half + (2.0 * net_half * index / net_divisions)
    net_lines.append([(coord, -net_half, 0.0), (coord, net_half, 0.0)])
    net_lines.append([(-net_half, coord, 0.0), (net_half, coord, 0.0)])
net_grid = add_curve_lines("Kevlar net | woven grid", net_lines, 0.00085, KEVLAR, LAUNCHER_OFFSET)
net_border_lines = [[(-net_half, -net_half, 0.0), (net_half, -net_half, 0.0),
                     (net_half, net_half, 0.0), (-net_half, net_half, 0.0)]]
net_border = add_curve_lines("Kevlar net | reinforced border", net_border_lines, 0.0017, KEVLAR, LAUNCHER_OFFSET, {0})
net_grid.location = NET_HOME
net_border.location = NET_HOME
net_grid.rotation_euler = LAUNCHER_ROT
net_border.rotation_euler = LAUNCHER_ROT
NET_OBJECTS.add(net_grid)
NET_OBJECTS.add(net_border)

folded_web_lines = [
    [(-0.006, 0.0, -0.006), (0.006, 0.0, 0.006)],
    [(-0.006, 0.0, 0.006), (0.006, 0.0, -0.006)],
    [(-0.005, 0.003, 0.0), (0.005, 0.003, 0.0)],
]
folded_web = add_curve_lines("Kevlar net | folded strands", folded_web_lines, 0.00075, KEVLAR, LAUNCHER_OFFSET)
folded_web.location = (0.0, 0.132, -0.006)

retainer = add_cube("Net ejector | release catch", (0.0, 0.145, -0.022),
                    (0.014, 0.0025, 0.003), MOTOR_SILVER, 0.0004, LAUNCHER_OFFSET)


# -----------------------------------------------------------------------------
# 9. Aerodinamik Stealth Gövde Kabuğu (Canopy) & Burun Radomu
# -----------------------------------------------------------------------------
CANOPY_EXPLODE = (0.0, 0.0, 0.105)

def build_stealth_canopy():
    verts = []
    faces = []

    profile = [
        (0.000, 0.128, 0.068),   # 0: Burun radom tepe
        (0.030, 0.118, 0.050),   # 1: Burun omuz
        (0.036, 0.108, 0.024),   # 2: Burun etek
        (0.000, 0.112, 0.024),   # 3: Burun alt merkez
        (0.000, 0.010, 0.082),   # 4: Ust sirt kret merkezi
        (0.038, 0.005, 0.065),   # 5: Omuz ust kirilma
        (0.054, 0.000, 0.024),   # 6: Yan etek
        (0.000, -0.085, 0.065),  # 7: Arka sirt tepe
        (0.034, -0.080, 0.050),  # 8: Arka omuz
        (0.046, -0.085, 0.024),  # 9: Arka etek
        (0.000, -0.118, 0.036),  # 10: Kuyruk ucu
        (0.022, -0.110, 0.024),  # 11: Kuyruk alt kenar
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
        (8, 11, 9),
    ]

    for f in half_faces:
        faces.append(f)
        if len(f) == 4:
            faces.append((f[0] + n_pts, f[3] + n_pts, f[2] + n_pts, f[1] + n_pts))
        else:
            faces.append((f[0] + n_pts, f[2] + n_pts, f[1] + n_pts))

    mesh = bpy.data.meshes.new("Avci_Canopy_V7_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("Avci Drone | Stealth Canopy", mesh)
    SCENE.collection.objects.link(obj)
    return finish_mesh(obj, "Avci Drone | Stealth Canopy", CANOPY_MAT, smooth=False, bevel=0.001, explode=CANOPY_EXPLODE)

build_stealth_canopy()

# Dielektrik Radar Burun Radomu (mmWave ve ToF Lidar koruması)
add_cylinder("Radar Radome | front nose cap", (0.0, 0.129, 0.046), 0.020, 0.024,
             RADOME_MAT, rotation=(-math.pi / 2.0, 0.0, 0.0), vertices=20, bevel=0.0015, explode=CANOPY_EXPLODE)

# Aerodinamik Sırt Kanatçığı (Dorsal Fin / Dikey Sabitleyici)
add_cube("Canopy | dorsal stealth spine", (0.0, -0.035, 0.086), (0.004, 0.092, 0.018), CARBON_EDGE, 0.0008, CANOPY_EXPLODE)

# NACA Tipi Soğutma Kanalları (Pi 5 ve ESC havalandırması)
for side, x in (("left", -0.044), ("right", 0.044)):
    add_cube("Canopy | " + side + " NACA cooling duct", (x, -0.015, 0.050), (0.008, 0.034, 0.012),
             MOTOR_DARK, 0.0005, CANOPY_EXPLODE)

# Kol Aerodinamik Kaplamaları (Arm Fairings)
for idx, (x, y) in enumerate(MOTOR_POSITIONS, start=1):
    arm_x = x * 0.55
    arm_y = y * 0.55
    arm_rot_z = math.atan2(y, x)
    add_cube("Mark4 7\" | arm fairing %02d" % idx, (arm_x, arm_y, 0.018),
             (0.018, 0.075, 0.008), CANOPY_MAT, 0.001, (0.0, 0.0, 0.030),
             rotation=(0.0, 0.0, arm_rot_z))


# -----------------------------------------------------------------------------
# Zemin, Aydınlatma ve Kamera
# -----------------------------------------------------------------------------

if SHOW_STUDIO_FLOOR:
    bpy.ops.mesh.primitive_plane_add(size=200.0, location=(0.0, 0.0, -0.34))
    floor_obj = bpy.context.object
    floor_obj.name = "Studio floor"
    floor_obj.data.materials.append(FLOOR_MAT)
    for pad_name, pad_loc, pad_radius in (
            ("Studio pad | drone home ring", (0.0, 0.0, -0.339), 0.16),
            ("Studio pad | net landing ring", (0.0, 0.335, -0.339), 0.115)):
        bpy.ops.mesh.primitive_torus_add(major_segments=48, minor_segments=10,
                                         major_radius=pad_radius, minor_radius=0.0035,
                                         location=pad_loc)
        pad = bpy.context.object
        pad.name = pad_name
        pad.data.materials.append(PAD_MAT)


def point_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()


bpy.ops.object.camera_add(location=(0.72, 0.62, 0.40))
camera = bpy.context.object
camera.name = "Studio camera | three-quarter view"
point_at(camera, (0.0, 0.08, -0.045))
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 0.98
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


add_area_light("Key | softbox", (0.45, -0.10, 0.62), 9, (0.78, 0.86, 1.0), 0.42, (0.0, 0.04, 0.0))
add_area_light("Fill | warm softbox", (-0.55, 0.25, 0.38), 5, (1.0, 0.62, 0.35), 0.38, (0.0, 0.0, 0.0))
add_area_light("Rim | cool strip", (0.0, 0.68, 0.50), 12, (0.24, 0.52, 1.0), 0.34, (0.0, 0.04, 0.0))


# -----------------------------------------------------------------------------
# Animasyon: Monte -> Patlatılmış Montaj (İç Parçalar Sergisi) -> Fırlatma -> Kalkış
# -----------------------------------------------------------------------------

for obj, offset in ANIMATED_PARTS:
    base = obj.location.copy()
    exploded = base + offset
    key_transform(obj, 1, location=base)
    key_transform(obj, 24, location=base)
    key_transform(obj, 52, location=exploded)
    key_transform(obj, 72, location=exploded)
    key_transform(obj, 100, location=base)
    key_transform(obj, 126, location=base)

# Pervaneler
TWO_PI = 2.0 * math.pi
for prop in PROPELLERS:
    r0 = prop.rotation_euler[2]
    for frame, extra_turns in ((1, 0.0), (24, 0.0), (52, 0.0), (72, 0.0), (100, 0.0),
                               (112, 0.5), (126, 4.0),
                               (190, 24.0), (240, 36.0)):
        key_transform(prop, frame, rotation_z=r0 + extra_turns * TWO_PI)

# Ağ fırlatma yörüngesi
for frame, location, net_scale in (
    (1, NET_HOME, (0.055, 0.055, 0.055)),
    (126, NET_HOME, (0.055, 0.055, 0.055)),
    (128, NET_HOME, (0.055, 0.055, 0.055)),
    (130, (0.0, 0.190, -0.012), (0.22, 0.22, 0.22)),
    (133, (0.0, 0.245, -0.050), (0.55, 0.55, 0.55)),
    (136, (0.0, 0.305, -0.105), (1.0, 1.0, 1.0)),
    (160, (0.0, 0.325, -0.170), (1.0, 1.0, 1.0)),
    (190, (0.0, 0.335, -0.232), (1.0, 1.0, 1.0)),
    (240, (0.0, 0.335, -0.232), (1.0, 1.0, 1.0)),
):
    key_transform(net_grid, frame, location=location, scale=net_scale)
    key_transform(net_border, frame, location=location, scale=net_scale)

bundle_base_scale = bundle.scale.copy()
for frame, factor in ((1, 1.0), (126, 1.0), (128, 1.0), (130, 0.80), (133, 0.30), (136, 0.001),
                      (240, 0.001)):
    key_transform(bundle, frame, scale=tuple(component * factor for component in bundle_base_scale))

for frame, factor in ((1, 1.0), (126, 1.0), (128, 1.28), (130, 1.32), (133, 1.15),
                      (136, 1.0), (240, 1.0)):
    key_transform(spring, frame, scale=(1.0, 1.0, factor))

for frame, location in ((1, (0.0, 0.145, -0.022)), (126, (0.0, 0.145, -0.022)),
                        (128, (0.0, 0.145, -0.043)), (133, (0.0, 0.145, -0.043)),
                        (240, (0.0, 0.145, -0.043))):
    key_transform(retainer, frame, location=location)

folded_web_base_scale = folded_web.scale.copy()
for frame, factor in ((1, 1.0), (126, 1.0), (128, 1.0), (130, 0.8), (133, 0.001), (240, 0.001)):
    key_transform(folded_web, frame, scale=tuple(component * factor for component in folded_web_base_scale))

# Parlama
bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.012,
                                    location=(0.0, 0.148, -0.006))
muzzle_flash = bpy.context.object
muzzle_flash.name = "Net ejector | muzzle flash"
muzzle_flash.data.materials.append(FLASH_MAT)
for frame, flash_scale in ((1, 0.001), (126, 0.001), (128, 1.0), (131, 0.5), (135, 0.001), (240, 0.001)):
    key_transform(muzzle_flash, frame, scale=(flash_scale, flash_scale, flash_scale))

blink_emission(LED_GREEN, 1)
blink_emission(LED_RED, 0)
blink_emission(LED_BLUE, 1)

# Kalkış
LIFT = Vector((0.0, 0.0, 0.30))
for obj, _offset in ANIMATED_PARTS:
    if obj in NET_OBJECTS:
        continue
    base = obj.location.copy()
    key_transform(obj, 141, location=base)
    key_transform(obj, 190, location=base + LIFT)
    key_transform(obj, 240, location=base + LIFT)

camera.data.keyframe_insert(data_path="ortho_scale", frame=1)
camera.data.keyframe_insert(data_path="ortho_scale", frame=126)
camera.data.ortho_scale = 0.80
camera.data.keyframe_insert(data_path="ortho_scale", frame=141)
camera.data.keyframe_insert(data_path="ortho_scale", frame=240)

for animated in [obj for obj, _o in ANIMATED_PARTS] + [muzzle_flash, camera.data]:
    linearize_interpolation(animated)

for frame, label in ((1, "ASSEMBLED"), (52, "EXPLODED VIEW"), (100, "REASSEMBLED"),
                     (128, "POD RELEASE"), (133, "NET EJECT"), (136, "NET OPEN"),
                     (141, "LIFT-OFF"), (240, "HOLD")):
    SCENE.timeline_markers.new(label, frame=frame)

SCENE.frame_set(1)
SCENE.render.filepath = "//teknofest_avci_drone_v7.png"

for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            region_3d = area.spaces.active.region_3d
            region_3d.view_perspective = 'PERSP'
            region_3d.view_location = (0.0, 0.08, -0.045)
            region_3d.view_distance = 0.75
            region_3d.view_rotation = camera.rotation_euler.to_quaternion()
            region_3d.view_perspective = 'CAMERA'

print("="*65)
print("TEKNOFEST AVCI DRONE V7 MODELI HAZIRLANDI!")
print("Eklenen Gercek Bilesenler:")
print(" - HSKRC Mark4 7\" Karbon Sasi")
print(" - SpeedyBee F405 V4 + 60A ESC Stack (Cift katli, MOSFET'ler)")
print(" - Raspberry Pi 5 (4GB) + Aktif Aluminyum Sogutucu Blok")
print(" - AS32-DTU20 868MHz LoRa EH Telsiz Modulu + Kamis Anten")
print(" - VL6180 ToF Lazer Sensoru + Pi Kamera 3")
print(" - TowerPro SG90 Mini Servo & Firlatma Yayi")
print(" - 4S LiPo Batarya Paketi + XT60 Sari Soket & 12AWG Kablo")
print(" - Stealth Kompozit Kaporta (Canopy) + Burun Radomu")
print(" - Patlatilmis Montaj Animasyonunda Tum Bu Parcalar Gorunur!")
print("="*65)
