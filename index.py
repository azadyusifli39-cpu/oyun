from ursina import *
import random
import math

app = Ursina(title="3D Açıq Dünya Maşın və Yuma Oyunu", borderless=False)
window.color = color.rgb(135, 206, 235)  # Səma rəngi

# --- XƏRİTƏ VƏ DÜNYA ---
MAP_SIZE = 240  # Böyük xəritə ölçüsü

# Torpaq / Çəmənlik
ground = Entity(
    model='plane',
    scale=(MAP_SIZE, 1, MAP_SIZE),
    color=color.rgb(65, 130, 65),
    texture='white_cube',
    texture_scale=(40, 40),
    collider='box'
)

# Əsas yollar (Xaç şəklində magistral)
road_ns = Entity(
    model='cube',
    position=(0, 0.02, 0),
    scale=(14, 0.05, MAP_SIZE),
    color=color.rgb(50, 50, 55)
)
road_ew = Entity(
    model='cube',
    position=(0, 0.025, 0),
    scale=(MAP_SIZE, 0.05, 14),
    color=color.rgb(50, 50, 55)
)

# Yol zolaqları
for i in range(-110, 111, 12):
    Entity(model='cube', position=(0, 0.06, i), scale=(0.4, 0.02, 5), color=color.yellow)
    Entity(model='cube', position=(i, 0.06, 0), scale=(5, 0.02, 0.4), color=color.yellow)

# --- AVTOYUMA (CAR WASH) ZONASI ---
WASH_POS = Vec3(22, 0.05, 22)
wash_zone = Entity(
    model='cube',
    position=WASH_POS,
    scale=(16, 0.1, 16),
    color=color.rgba(0, 170, 255, 150)
)
# Avtoyuma tağı (qapısı)
Entity(model='cube', position=WASH_POS + Vec3(-7, 3.5, 0), scale=(1, 7, 14), color=color.white)
Entity(model='cube', position=WASH_POS + Vec3(7, 3.5, 0), scale=(1, 7, 14), color=color.white)
Entity(model='cube', position=WASH_POS + Vec3(0, 7, 0), scale=(15, 1.2, 14), color=color.azure)

wash_label = Text(
    text="AVTOYUMA\n[E bas]",
    position=(0, 0.35),
    origin=(0, 0),
    scale=1.5,
    color=color.cyan,
    enabled=False
)

# --- BİNALAR VƏ AĞACLAR (Xəritəni doldurmaq üçün) ---
buildings = []
for _ in range(28):
    bx = random.randint(-100, 100)
    bz = random.randint(-100, 100)
    # Yolların və avtoyumanın üstünə düşməsin
    if abs(bx) < 15 or abs(bz) < 15 or (abs(bx - 22) < 18 and abs(bz - 22) < 18):
        continue
    h = random.randint(8, 28)
    w = random.randint(8, 16)
    d = random.randint(8, 16)
    c = random.choice([
        color.rgb(180, 180, 190),
        color.rgb(200, 140, 120),
        color.rgb(130, 155, 180),
        color.rgb(210, 200, 160)
    ])
    b = Entity(model='cube', position=(bx, h / 2, bz), scale=(w, h, d), color=c, collider='box')
    buildings.append(b)

for _ in range(60):
    tx = random.randint(-105, 105)
    tz = random.randint(-105, 105)
    if abs(tx) < 12 or abs(tz) < 12 or (abs(tx - 22) < 15 and abs(tz - 22) < 15):
        continue
    Entity(model='cube', position=(tx, 2, tz), scale=(0.8, 4, 0.8), color=color.brown)
    Entity(model='sphere', position=(tx, 5.2, tz), scale=(3.6, 3.8, 3.6), color=color.rgb(34, 139, 34))

# --- OYUNÇU MAŞINI ---
car = Entity(position=(0, 0.8, 0))
car_body = Entity(parent=car, model='cube', scale=(2.2, 0.9, 4.4), color=color.red, position=(0, 0.2, 0))
car_cabin = Entity(parent=car, model='cube', scale=(1.9, 0.75, 2.2), color=color.rgb(220, 230, 255), position=(0, 0.95, -0.2))

# Təkərlər
wheel_positions = [(-1.1, -0.2, 1.3), (1.1, -0.2, 1.3), (-1.1, -0.2, -1.3), (1.1, -0.2, -1.3)]
for wp in wheel_positions:
    Entity(parent=car, model='cylinder', rotation=(0, 0, 90), scale=(0.7, 0.35, 0.7), color=color.black, position=wp)

# Faralar
Entity(parent=car, model='cube', scale=(0.5, 0.2, 0.1), color=color.yellow, position=(-0.7, 0.25, 2.21))
Entity(parent=car, model='cube', scale=(0.5, 0.2, 0.1), color=color.yellow, position=(0.7, 0.25, 2.21))

# --- KAMERA ---
camera.fov = 75

# --- OYUN DƏYİŞƏNLƏRİ ---
speed = 0.0
max_speed = 38.0
dirt_level = 35.0  # 0 = təmiz, 100 = çox palçıqlı
money = 0
minimap_open = True

# --- İNTERFEYS (HUD) ---
info_text = Text(
    text="",
    position=(-0.85, 0.45),
    scale=1.1,
    color=color.white,
    background=True
)
controls_text = Text(
    text="W/S: İrəli-Geri | A/D: Dön | E: Maşını Yu | M: Xəritəni Gizlət/Göstər",
    position=(-0.85, -0.46),
    scale=0.9,
    color=color.yellow
)

# --- MİNİ-XƏRİTƏ (SAĞ ÜST KÜNC) ---
minimap_bg = Entity(
    parent=camera.ui,
    model='quad',
    position=(0.72, 0.34),
    scale=(0.28, 0.28),
    color=color.rgba(20, 30, 20, 210)
)
minimap_road_ns = Entity(parent=minimap_bg, model='quad', scale=(0.08, 1), color=color.gray)
minimap_road_ew = Entity(parent=minimap_bg, model='quad', scale=(1, 0.08), color=color.gray)
minimap_wash = Entity(
    parent=minimap_bg,
    model='quad',
    position=(WASH_POS.x / MAP_SIZE, WASH_POS.z / MAP_SIZE),
    scale=(0.1, 0.1),
    color=color.cyan
)
minimap_player = Entity(
    parent=minimap_bg,
    model='quad',
    scale=(0.06, 0.06),
    color=color.red
)

def update_car_color():
    # Palçıq artdıqca maşın qırmızından qəhvəyiyə çevrilir
    t = clamp(dirt_level / 100.0, 0, 1)
    r = lerp(220, 110, t)
    g = lerp(35, 75, t)
    b = lerp(35, 45, t)
    car_body.color = color.rgb(r, g, b)

def input(key):
    global minimap_open, dirt_level, money
    if key == 'm':
        minimap_open = not minimap_open
        minimap_bg.enabled = minimap_open
    if key == 'e':
        dist = distance_xz(car.position, WASH_POS)
        if dist < 10:
            if dirt_level > 1:
                dirt_level = 0
                money += 50
                update_car_color()
                print("Maşın tərtəmiz oldu! +50 AZN")

def update():
    global speed, dirt_level

    dt = time.dt
    # Sürətlənmə və əyləc
    if held_keys['w'] or held_keys['up arrow']:
        speed = min(speed + 22 * dt, max_speed)
    elif held_keys['s'] or held_keys['down arrow']:
        speed = max(speed - 25 * dt, -14)
    else:
        speed = lerp(speed, 0, 2.5 * dt)

    # Dönmə
    if abs(speed) > 0.5:
        turn_dir = 1 if speed >= 0 else -1
        if held_keys['a'] or held_keys['left arrow']:
            car.rotation_y -= 75 * dt * turn_dir
        if held_keys['d'] or held_keys['right arrow']:
            car.rotation_y += 75 * dt * turn_dir

    # Hərəkət
    old_pos = car.position
    car.position += car.forward * speed * dt

    # Xəritə sərhədi
    limit = MAP_SIZE / 2 - 4
    car.x = clamp(car.x, -limit, limit)
    car.z = clamp(car.z, -limit, limit)

    # Yoldan kənara çıxanda maşın palçıqlanır
    on_road = abs(car.x) < 7 or abs(car.z) < 7
    if not on_road and abs(speed) > 2:
        dirt_level = min(100, dirt_level + 4.5 * dt)

    update_car_color()

    # Avtoyuma zonası yoxlanışı
    dist_to_wash = distance_xz(car.position, WASH_POS)
    wash_label.enabled = dist_to_wash < 10

    # Kamera izləmə (arxadan və yuxarıdan)
    target_cam_pos = car.position - car.forward * 12 + Vec3(0, 5.5, 0)
    camera.position = lerp(camera.position, target_cam_pos, 6 * dt)
    camera.look_at(car.position + Vec3(0, 1.5, 0))

    # Mini-xəritəni yenilə
    if minimap_open:
        minimap_player.position = (car.x / MAP_SIZE, car.z / MAP_SIZE)

    # Mətni yenilə
    info_text.text = (
        f"Sürət: {abs(int(speed * 3))} km/saat\n"
        f"Kirlilik: %{int(dirt_level)}\n"
        f"Balans: {money} AZN\n"
        f"Mövqe: ({int(car.x)}, {int(car.z)})"
    )

app.run()
