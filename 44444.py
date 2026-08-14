import tkinter as tk

# ============================================================
# РЫБАК — КЛЕТОЧНЫЙ ПРОТОТИП
# Карта перенесена с последней таблицы пользователя.
# ============================================================

CELL_W = 30
CELL_H = 20
MAP_W = 21
MAP_H = 30

FOV_RADIUS = 1
MEMORY_TURNS = 12

# Начальная дальность от причала.
START_BOAT_DISTANCE = 8

# Каждые 20 реально пойманных рыб +1 клетка дальности.
FISH_PER_EXTRA_CELL = 20


# ------------------------------------------------------------
# ТИПЫ КЛЕТОК
# ------------------------------------------------------------

LAND = "land"
FOREST = "forest"
SHALLOW = "shallow"
MEDIUM = "medium"
DEEP = "deep"
WATER_GRASS = "water_grass"
ROCK = "rock"

COLORS = {
    LAND: "#70ad47",
    FOREST: "#4f7f2f",
    SHALLOW: "#bdd7ee",
    MEDIUM: "#9bc2e6",
    DEEP: "#2f75b5",
    WATER_GRASS: "#d7eabf",
    ROCK: "#757171",
}

# Открытая ранее карта остаётся различимой:
# лес и обычная суша не превращаются в один и тот же тёмный цвет.
MEMORY_COLORS = {
    LAND: "#5f913d",
    FOREST: "#416b29",
    SHALLOW: "#8fa9c0",
    MEDIUM: "#7898b5",
    DEEP: "#275c87",
    WATER_GRASS: "#a9c58f",
    ROCK: "#5f5d5d",
}

UNKNOWN = "#111111"

HOUSE_COLOR = "#7030a0"
PIER_COLOR = "#833c0c"
SELL_COLOR = "#ed7d31"
LICENSE_COLOR = "#ff0000"
PLAYER_COLOR = "#ffff00"


# ------------------------------------------------------------
# НОВАЯ КАРТА
# ------------------------------------------------------------
#
# L = LAND
# F = DEEP FOREST (2 ходa пешком)
# s = shallow water
# m = medium water
# D = deep water
# G = water grass (2 хода лодкой)
# X = непроходимые камни/скалы
# x = камень в воде / препятствие
#
# Специальные клетки задаются отдельно ниже.
# ------------------------------------------------------------

MAP = [
    "LLsssssssssmmmGGGmDDG",
    "LHLssssssssssmmxmmDxG",
    "LLLLLssssGGGsmmxGmmxD",
    "LLLLLssssssmmmmGGmDxG",
    "LLLFLssssssmm1mmmmDGG",
    "LXLFFss1ssssmmmmmmDDG",
    "LXLFLLsssGsssmmGGmxxG",
    "LXLFLLPsmGmmmmGG1mGxD",
    "LXLLLFsssGm1smmGGmGDD",
    "LXLFFssxsGmsxmmmmmDDD",
    "LXXXXsGxssmsxmxmmmDxD",
    "LXXXXsG1ssssmmmmmmDDD",
    "LLLLLsssssssssm1GGD1D",
    "LFFLLLFsGGGGmmmmmmDDD",
    "XXFFFLFssssmmmxmmmxDD",
    "FXFXXXFFssGsmmxmxmmDD",
    "SXFLXFFsssGs1mmmxmmmD",
    "FXXLXFFBssGssmDDxmGmD",
    "FXLLXLLsssGsGmDDxmGmD",
    "LLLLLLsGssss1mmmxmGGD",
    "LXXXLLsGsGssmmmmmmmDD",
    "LXLSs1sssssxxxmmmmDDD",
    "LXLLLDDsmsssmmmxxmDDD",
    "LXLLLLDGmmssGmmGmmDDD",
    "LXLxxLDmmsGGs1mGmDmxD",
    "LXLFLsDsmsssGmmGmDmxD",
    "LXLFLGDssGGGm1mGGxmxD",
    "LLLFFGGxsGxmmmmGmDmSD",
    "FXXXFss1sGsm1mmmGDDDD",
    "FFFBFssssssmmmmxmBDDD",
]

assert len(MAP) == MAP_H
assert all(len(row) == MAP_W for row in MAP)


# ------------------------------------------------------------
# СПЕЦИАЛЬНЫЕ КЛЕТКИ
# ------------------------------------------------------------

# Дом / старт.
HOUSE = {(2, 2)}

# Причал.
PIER = {(7, 8)}

# Оранжевые — продажа.
SELL_POINTS = {
    (1, 17),
    (4, 22),
    (20, 28),
}

# Красные — лицензии.
LICENSE_POINTS = {
    (8, 18),
    (4, 30),
    (18, 30),
}


# ------------------------------------------------------------
# РЫБНЫЕ ТОЧКИ
# ------------------------------------------------------------
#
# F1 = 20 рыб
# F2 = 10 рыб
# F3 = 5 рыб
# F4 = 3 рыбы
#
# Координаты здесь 1-based, чтобы их можно было сверять
# непосредственно с Excel.
# ------------------------------------------------------------

FISH_CAPACITY = {
    "F1": 20,
    "F2": 10,
    "F3": 5,
    "F4": 3,
}

FISH_POINTS = {
    (4, 2): "F1",
    (8, 2): "F1",
    (17, 2): "F3",
    (21, 3): "F3",
    (14, 5): "F1",
    (8, 6): "F2",
    (17, 8): "F2",
    (20, 8): "F4",
    (12, 9): "F1",
    (8, 12): "F1",
    (16, 13): "F2",
    (20, 13): "F2",
    (13, 17): "F2",
    (18, 19): "F3",
    (13, 20): "F1",
    (6, 22): "F1",
    (14, 25): "F2",
    (14, 27): "F1",
    (18, 27): "F4",
    (21, 27): "F3",
    (11, 28): "F4",
    (8, 29): "F1",
    (13, 29): "F1",
    (16, 30): "F4",
}

# Текущее количество рыбы.
fish_remaining = {
    pos: FISH_CAPACITY[level]
    for pos, level in FISH_POINTS.items()
}


# ------------------------------------------------------------
# ЛИЦЕНЗИИ
# ------------------------------------------------------------

fish_license = 1
water_license = 1

# Очки пока отдельная величина.
points = 0
money = 0

fish_carried = 0
total_fish_caught = 0


# F2 бесплатна, но оформляется в красном магазине.
# Следующие уровни требуют очки.
FISH_LICENSE_COST = {
    2: 0,
    3: 50,
    4: 100,
}

WATER_LICENSE_COST = {
    2: 50,
    3: 100,
    4: 200,
}


# ------------------------------------------------------------
# ЛОДКА
# ------------------------------------------------------------

boat_level = 1
in_boat = False

# Причал, с которого началась текущая поездка.
trip_start_pier = None


# ------------------------------------------------------------
# СОСТОЯНИЕ
# ------------------------------------------------------------

# Старт именно в доме.
player_x, player_y = 2, 2

turn_counter = 0

# 1 = игрок находится в обязательном втором ходе
# после входа в лес или водную траву.
movement_delay = 0

memory = [
    [0 for _ in range(MAP_W)]
    for _ in range(MAP_H)
]

status_text = ""


# ------------------------------------------------------------
# КАРТА
# ------------------------------------------------------------

def inside(x, y):
    return 0 <= x < MAP_W and 0 <= y < MAP_H


def tile_at(x, y):
    if not inside(x, y):
        return ROCK

    # Спецобъекты находятся на земле.
    if (x + 1, y + 1) in HOUSE:
        return LAND

    if (x + 1, y + 1) in PIER:
        return LAND

    if (x + 1, y + 1) in SELL_POINTS:
        return LAND

    if (x + 1, y + 1) in LICENSE_POINTS:
        return LAND

    symbol = MAP[y][x]

    return {
        "L": LAND,
        "F": FOREST,
        "s": SHALLOW,
        "m": MEDIUM,
        "D": DEEP,
        "G": WATER_GRASS,
        "X": ROCK,
        "x": ROCK,
        "S": LAND,
        "B": LAND,
        "H": LAND,
        "P": LAND,
        "1": base_fish_water(x, y),
    }.get(symbol, LAND)


def base_fish_water(x, y):
    # Рыбная точка сама остаётся водой.
    # Глубина берётся по цвету/участку карты.
    #
    # Верхняя F1 находится у берега на мелкой воде.
    if (x + 1, y + 1) == (4, 2):
        return SHALLOW

    # F1 рядом с начальным участком.
    if x < 10:
        return SHALLOW

    if x < 17:
        return MEDIUM

    return DEEP


def is_water(tile):
    return tile in {
        SHALLOW,
        MEDIUM,
        DEEP,
        WATER_GRASS,
    }


def is_walkable_land(tile):
    return tile in {
        LAND,
        FOREST,
    }


def water_depth(tile):
    if tile == SHALLOW:
        return 1

    if tile == MEDIUM:
        return 2

    if tile == DEEP:
        return 3

    # Водная трава находится на воде.
    return 1


# ------------------------------------------------------------
# ЛИЦЕНЗИЯ ВОДЫ
# ------------------------------------------------------------

def water_allowed(tile):
    if not is_water(tile):
        return False

    return water_license >= water_depth(tile)


# ------------------------------------------------------------
# FOV
# ------------------------------------------------------------

def visible_cells():
    result = {(player_x, player_y)}

    # FOV ровно 1 клетка по сторонам.
    for dx, dy in (
        (1, 0),
        (-1, 0),
        (0, 1),
        (0, -1),
    ):
        x = player_x + dx
        y = player_y + dy

        if inside(x, y):
            result.add((x, y))

    return result


def update_fov():
    # Старая информация постепенно исчезает.
    for y in range(MAP_H):
        for x in range(MAP_W):
            if memory[y][x] > 0:
                memory[y][x] -= 1

    # Текущая видимость.
    for x, y in visible_cells():
        memory[y][x] = MEMORY_TURNS


# ------------------------------------------------------------
# ДВИЖЕНИЕ
# ------------------------------------------------------------

def advance_turn(cost):
    global turn_counter

    turn_counter += cost
    update_fov()


def move(dx, dy):
    global player_x, player_y, movement_delay

    # Лес и водная трава занимают 2 хода.
    # Первый ход — вход на клетку.
    # Второй ход — обязательная задержка.
    if movement_delay > 0:
        movement_delay -= 1
        advance_turn(1)

        if movement_delay == 0:
            set_status("Задержка закончилась. Можно двигаться.")
        else:
            set_status("Задержка движения: ещё 1 ход.")

        return

    nx = player_x + dx
    ny = player_y + dy

    if not inside(nx, ny):
        set_status("Край карты.")
        return

    tile = tile_at(nx, ny)

    # ========================================================
    # ЛОДКА
    # ========================================================

    if in_boat:

        # Лодка может двигаться только по воде.
        if not is_water(tile):
            # На причал можно зайти как на специальную клетку.
            if (nx + 1, ny + 1) in PIER:
                player_x = nx
                player_y = ny
                advance_turn(1)
                draw()
                set_status("Ты у причала. E — выйти из лодки.")
                return

            set_status("Лодка не может пройти по суше.")
            return

        # Лицензия воды.
        if not water_allowed(tile):
            required = water_depth(tile)
            set_status(
                f"Нужна лицензия воды LVL{required}."
            )
            return

        # Расстояние считается от причала.
        distance = boat_distance(nx, ny)
        maximum = boat_max_distance()

        # ВАЖНО:
        # Это НЕ проигрыш и НЕ затопление.
        # Просто запрещаем сделать ход дальше.
        if distance > maximum:
            set_status(
                f"Вы слишком далеко от причала. "
                f"{boat_distance(player_x, player_y)}/{maximum}"
            )
            return

        player_x = nx
        player_y = ny

        # Водная трава = 2 хода:
        # текущий ход + обязательный следующий ход.
        if tile == WATER_GRASS:
            advance_turn(1)
            movement_delay = 1
            set_status(
                "Водная трава: движение заняло 1/2 хода. "
                "Следующий ход — задержка."
            )
        else:
            advance_turn(1)

        draw()
        return

    # ========================================================
    # СУША
    # ========================================================

    # Пешком в воду нельзя.
    if is_water(tile):
        set_status(
            "В воду можно только на лодке."
        )
        return

    # Камни / скалы.
    if tile == ROCK:
        set_status("Здесь пройти нельзя.")
        return

    # Лес = 2 хода:
    # текущий ход + обязательный следующий ход.
    if tile == FOREST:
        player_x = nx
        player_y = ny
        advance_turn(1)
        movement_delay = 1
        set_status(
            "Лес: движение заняло 1/2 хода. "
            "Следующий ход — задержка."
        )
        draw()
        return

    # Обычная суша — 1 ход.
    if tile == LAND:
        player_x = nx
        player_y = ny
        advance_turn(1)
        draw()
        return

    set_status("Сюда пройти нельзя.")


# ------------------------------------------------------------
# РАССТОЯНИЕ ОТ ПРИЧАЛА
# ------------------------------------------------------------

def boat_distance(x, y):
    if trip_start_pier is None:
        return 0

    px, py = trip_start_pier

    return abs(x - px) + abs(y - py)


def boat_max_distance():
    # Каждые 20 реально пойманных рыб:
    # +1 клетка к максимальной дальности.
    return START_BOAT_DISTANCE + (
        total_fish_caught // FISH_PER_EXTRA_CELL
    )


# ------------------------------------------------------------
# ЛОДКА
# ------------------------------------------------------------

def interact_pier():
    global in_boat
    global trip_start_pier

    pos = (player_x + 1, player_y + 1)

    if pos not in PIER:
        return

    if in_boat:
        # Выйти можно только на причале.
        in_boat = False
        trip_start_pier = None

        set_status("Ты вышел из лодки на причале.")
        return

    in_boat = True
    trip_start_pier = (player_x, player_y)

    set_status(
        f"Ты сел в лодку. "
        f"Дистанция: 0/{boat_max_distance()}."
    )


# ------------------------------------------------------------
# РЫБАЛКА
# ------------------------------------------------------------

def fish_level_number(level):
    return int(level[1:])


def fish_is_available(pos):
    return pos in FISH_POINTS and fish_remaining[pos] > 0


def fish_access_from_shore(pos):
    # Рыбачить с берега можно, если рыбная клетка находится
    # непосредственно рядом с игроком и между игроком и рыбой
    # нет промежуточной клетки.
    #
    # Для текущей карты верхняя F1 в D2 ловится из C2.
    # При этом игрок остаётся на суше — наступать на воду не надо.

    player_pos = (player_x + 1, player_y + 1)

    # Все направления, чтобы правило было клеточным,
    # а не привязанным к одной координате.
    for fx, fy in FISH_POINTS:
        if (fx, fy) != pos:
            continue

        dx = fx - player_pos[0]
        dy = fy - player_pos[1]

        # Только соседняя клетка.
        if abs(dx) + abs(dy) != 1:
            continue

        # Игрок должен находиться на суше.
        player_tile = tile_at(player_x, player_y)

        if not is_walkable_land(player_tile):
            continue

        # Рыбная клетка должна быть водой.
        fish_tile = tile_at(fx - 1, fy - 1)

        if not is_water(fish_tile):
            continue

        return True

    return False


def fish():
    global fish_carried
    global total_fish_caught
    global points

    current_pos = (player_x + 1, player_y + 1)

    # Сначала ищем рыбную точку прямо под игроком.
    target = None

    if current_pos in FISH_POINTS:
        target = current_pos

    # Если её нет — ищем соседнюю рыбную клетку,
    # доступную с берега.
    elif not in_boat:
        for fish_pos in FISH_POINTS:
            if fish_access_from_shore(fish_pos):
                target = fish_pos
                break

    if target is None:
        if not in_boat:
            set_status(
                "Рыбачить можно на рыбной клетке с лодки "
                "или с берега у доступной рыбной клетки."
            )
        else:
            set_status("На этой клетке нет рыбной точки.")
        return

    level = FISH_POINTS[target]
    required = fish_level_number(level)

    if fish_license < required:
        set_status(
            f"{level}: нужна лицензия рыбы LVL{required}."
        )
        return

    if fish_remaining[target] <= 0:
        set_status("В этой точке рыба закончилась.")
        return

    fish_remaining[target] -= 1
    fish_carried += 1
    total_fish_caught += 1
    points += 1

    advance_turn(1)

    left = fish_remaining[target]
    capacity = FISH_CAPACITY[level]

    if left == 0:
        set_status(
            f"{level}: точка полностью выловлена. "
            f"0/{capacity}."
        )
    else:
        set_status(
            f"{level}: поймана 1 рыба. "
            f"{left}/{capacity} осталось."
        )

    draw()


# ------------------------------------------------------------
# ПРОДАЖА
# ------------------------------------------------------------

def sell_fish():
    global fish_carried, money, points

    if fish_carried <= 0:
        set_status("У тебя нет рыбы.")
        return

    amount = fish_carried

    fish_carried = 0
    money += amount

    set_status(
        f"Продано рыб: {amount}. "
        f"Очки: {points}. Деньги: {money}."
    )

    draw()


# ------------------------------------------------------------
# ЛИЦЕНЗИИ
# ------------------------------------------------------------

def buy_fish_license():
    global fish_license, points

    if fish_license >= 4:
        set_status("Лицензия рыбы уже LVL4.")
        return

    level = fish_license + 1
    cost = FISH_LICENSE_COST[level]

    if points < cost:
        set_status(
            f"Лицензия рыбы LVL{level}: "
            f"нужно {cost} очков."
        )
        return

    points -= cost
    fish_license = level

    set_status(
        f"Получена лицензия рыбы LVL{level}."
    )

    draw()


def buy_water_license():
    global water_license, points

    if water_license >= 4:
        set_status("Лицензия воды уже LVL4.")
        return

    level = water_license + 1
    cost = WATER_LICENSE_COST[level]

    if points < cost:
        set_status(
            f"Лицензия воды LVL{level}: "
            f"нужно {cost} очков."
        )
        return

    points -= cost
    water_license = level

    set_status(
        f"Получена лицензия воды LVL{level}."
    )

    draw()


def license_shop():
    # F2 — бесплатная, но её всё равно надо получить
    # через красный магазин.
    if fish_license == 1:
        buy_fish_license()
        return

    # Дальше по очереди предлагаем следующие уровни.
    if water_license < fish_license and water_license < 4:
        buy_water_license()
        return

    if fish_license < 4:
        buy_fish_license()
        return

    if water_license < 4:
        buy_water_license()
        return

    set_status("Все лицензии уже максимального уровня.")


# ------------------------------------------------------------
# ВЗАИМОДЕЙСТВИЕ
# ------------------------------------------------------------

def interact():
    pos = (player_x + 1, player_y + 1)

    if pos in PIER:
        interact_pier()
        draw()
        return

    if pos in SELL_POINTS:
        sell_fish()
        return

    if pos in LICENSE_POINTS:
        license_shop()
        return

    if pos in HOUSE:
        set_status(
            "Дом. Стартовая точка."
        )
        return

    # Рыба с берега.
    if fish_access_from_shore(pos):
        fish()
        return

    set_status("Здесь нечего делать.")


# ------------------------------------------------------------
# ОКНО
# ------------------------------------------------------------

root = tk.Tk()
root.title("Рыбак — клеточный прототип")
root.configure(bg="#c0c0c0")
root.resizable(False, False)

LEGEND_W = 360

canvas = tk.Canvas(
    root,
    width=MAP_W * CELL_W + LEGEND_W,
    height=MAP_H * CELL_H + 75,
    bg="#c0c0c0",
    highlightthickness=0,
)

canvas.pack()


# ------------------------------------------------------------
# ОТРИСОВКА
# ------------------------------------------------------------

def draw_fish(x, y, level, amount):
    px = x * CELL_W
    py = y * CELL_H

    # Цвет самой рыбной точки.
    canvas.create_rectangle(
        px + 1,
        py + 1,
        px + CELL_W - 1,
        py + CELL_H - 1,
        fill="#00b0f0",
        outline=""
    )

    # Имитация обозначений F1/F2/F3/F4.
    if level == "F1":
        pattern = ""
    elif level == "F2":
        pattern = "····"
    elif level == "F3":
        pattern = "||||"
    else:
        pattern = "####"

    canvas.create_text(
        px + CELL_W // 2,
        py + 6,
        text=level,
        fill="#ffffff",
        font=("Arial", 7, "bold")
    )

    canvas.create_text(
        px + CELL_W // 2,
        py + 15,
        text=pattern,
        fill="#000000",
        font=("Arial", 6, "bold")
    )


def draw_legend(x0):
    y = 10

    canvas.create_text(
        x0,
        y,
        anchor="w",
        text="CELL MECHANICS",
        fill="#111111",
        font=("Arial", 11, "bold")
    )

    y += 24

    legend = [
        ("LAND", LAND),
        ("WATER GRASS 2X MOVE", WATER_GRASS),
        ("DEEP FOREST 2X MOVE", FOREST),
        ("HILL / STONE — NO MOVE", ROCK),
    ]

    for text, tile in legend:
        canvas.create_rectangle(
            x0, y, x0 + 28, y + 17,
            fill=COLORS[tile],
            outline=""
        )
        canvas.create_text(
            x0 + 35, y + 8,
            anchor="w",
            text=text,
            fill="#111111",
            font=("Arial", 8)
        )
        y += 22

    y += 7

    canvas.create_rectangle(
        x0, y, x0 + 28, y + 17,
        fill=LICENSE_COLOR,
        outline=""
    )
    canvas.create_text(
        x0 + 35, y + 8,
        anchor="w",
        text="LICENSE SHOP",
        fill="#111111",
        font=("Arial", 8)
    )

    y += 22

    canvas.create_rectangle(
        x0, y, x0 + 28, y + 17,
        fill=SELL_COLOR,
        outline=""
    )
    canvas.create_text(
        x0 + 35, y + 8,
        anchor="w",
        text="SELL",
        fill="#111111",
        font=("Arial", 8)
    )

    y += 22

    canvas.create_rectangle(
        x0, y, x0 + 28, y + 17,
        fill=HOUSE_COLOR,
        outline=""
    )
    canvas.create_text(
        x0 + 35, y + 8,
        anchor="w",
        text="HOUSE / START",
        fill="#111111",
        font=("Arial", 8)
    )

    y += 22

    canvas.create_rectangle(
        x0, y, x0 + 28, y + 17,
        fill=PIER_COLOR,
        outline=""
    )
    canvas.create_text(
        x0 + 35, y + 8,
        anchor="w",
        text="PIER",
        fill="#111111",
        font=("Arial", 8)
    )

    y += 32

    canvas.create_text(
        x0, y,
        anchor="w",
        text="LICENSES",
        fill="#111111",
        font=("Arial", 10, "bold")
    )

    y += 19

    canvas.create_text(
        x0, y,
        anchor="w",
        text=f"FISH  LVL {fish_license}/4",
        fill="#111111",
        font=("Arial", 8)
    )

    y += 17

    canvas.create_text(
        x0, y,
        anchor="w",
        text=f"WATER LVL {water_license}/4",
        fill="#111111",
        font=("Arial", 8)
    )

    y += 17

    canvas.create_text(
        x0, y,
        anchor="w",
        text=f"BOAT RANGE {boat_max_distance()}",
        fill="#111111",
        font=("Arial", 8)
    )

    y += 17

    canvas.create_text(
        x0, y,
        anchor="w",
        text=f"FISH CAUGHT {total_fish_caught}",
        fill="#111111",
        font=("Arial", 8)
    )

    y += 17

    canvas.create_text(
        x0, y,
        anchor="w",
        text=f"FISH CARRIED {fish_carried}",
        fill="#111111",
        font=("Arial", 8)
    )

    y += 17

    canvas.create_text(
        x0, y,
        anchor="w",
        text=f"POINTS {points}",
        fill="#111111",
        font=("Arial", 8)
    )

    y += 30

    canvas.create_text(
        x0, y,
        anchor="w",
        text="ARROWS  MOVE",
        fill="#111111",
        font=("Arial", 8)
    )

    y += 16

    canvas.create_text(
        x0, y,
        anchor="w",
        text="E  INTERACT",
        fill="#111111",
        font=("Arial", 8)
    )

    y += 16

    canvas.create_text(
        x0, y,
        anchor="w",
        text="F  FISH",
        fill="#111111",
        font=("Arial", 8)
    )

    y += 16

    canvas.create_text(
        x0, y,
        anchor="w",
        text="R  INFO",
        fill="#111111",
        font=("Arial", 8)
    )


def draw():
    canvas.delete("all")

    visible = visible_cells()

    # --------------------------------------------------------
    # КАРТА + FOV
    # --------------------------------------------------------

    for y in range(MAP_H):
        for x in range(MAP_W):

            if (x, y) in visible:
                color = COLORS[tile_at(x, y)]

            elif memory[y][x] > 0:
                tile = tile_at(x, y)
                color = MEMORY_COLORS[tile]

            else:
                color = UNKNOWN

            # Текущий FOV остаётся ярким и имеет тонкую светлую
            # границу, чтобы было сразу видно, что клетка сейчас
            # находится в поле зрения.
            if (x, y) in visible:
                outline = "#f2f2f2"
            elif memory[y][x] > 0:
                outline = "#444444"
            else:
                outline = ""

            canvas.create_rectangle(
                x * CELL_W,
                y * CELL_H,
                (x + 1) * CELL_W,
                (y + 1) * CELL_H,
                fill=color,
                outline=outline
            )

    known = set(visible)

    for y in range(MAP_H):
        for x in range(MAP_W):
            if memory[y][x] > 0:
                known.add((x, y))

    # --------------------------------------------------------
    # ОБЪЕКТЫ
    # --------------------------------------------------------

    for x, y in HOUSE:
        if (x - 1, y - 1) in known:
            canvas.create_rectangle(
                (x - 1) * CELL_W + 1,
                (y - 1) * CELL_H + 1,
                x * CELL_W - 1,
                y * CELL_H - 1,
                fill=HOUSE_COLOR,
                outline=""
            )

    for x, y in PIER:
        if (x - 1, y - 1) in known:
            canvas.create_rectangle(
                (x - 1) * CELL_W + 1,
                (y - 1) * CELL_H + 1,
                x * CELL_W - 1,
                y * CELL_H - 1,
                fill=PIER_COLOR,
                outline=""
            )

    for x, y in SELL_POINTS:
        if (x - 1, y - 1) in known:
            canvas.create_rectangle(
                (x - 1) * CELL_W + 1,
                (y - 1) * CELL_H + 1,
                x * CELL_W - 1,
                y * CELL_H - 1,
                fill=SELL_COLOR,
                outline=""
            )

    for x, y in LICENSE_POINTS:
        if (x - 1, y - 1) in known:
            canvas.create_rectangle(
                (x - 1) * CELL_W + 1,
                (y - 1) * CELL_H + 1,
                x * CELL_W - 1,
                y * CELL_H - 1,
                fill=LICENSE_COLOR,
                outline=""
            )

    # --------------------------------------------------------
    # РЫБА
    # --------------------------------------------------------

    for (x, y), level in FISH_POINTS.items():
        if (x - 1, y - 1) in known and fish_remaining[(x, y)] > 0:
            draw_fish(
                x - 1,
                y - 1,
                level,
                fish_remaining[(x, y)]
            )

    # --------------------------------------------------------
    # ИГРОК
    # --------------------------------------------------------

    if in_boat:
        canvas.create_rectangle(
            player_x * CELL_W + 3,
            player_y * CELL_H + 4,
            player_x * CELL_W + CELL_W - 3,
            player_y * CELL_H + CELL_H - 4,
            fill=PIER_COLOR,
            outline="#ffffff"
        )
    else:
        canvas.create_rectangle(
            player_x * CELL_W + 7,
            player_y * CELL_H + 3,
            player_x * CELL_W + CELL_W - 7,
            player_y * CELL_H + CELL_H - 3,
            fill=PLAYER_COLOR,
            outline="#000000"
        )

    # --------------------------------------------------------
    # ПРАВАЯ ПАНЕЛЬ
    # --------------------------------------------------------

    legend_x = MAP_W * CELL_W + 15

    canvas.create_line(
        legend_x - 8,
        0,
        legend_x - 8,
        MAP_H * CELL_H,
        fill="#777777"
    )

    draw_legend(legend_x)

    # Расстояние:
    # на суше 0/MAX,
    # в лодке — текущее расстояние/MAX.
    if in_boat:
        distance_text = (
            f"{boat_distance(player_x, player_y)}/"
            f"{boat_max_distance()}"
        )
    else:
        distance_text = f"0/{boat_max_distance()}"

    mode = "BOAT" if in_boat else "LAND"

    canvas.create_text(
        5,
        MAP_H * CELL_H + 15,
        anchor="w",
        text=(
            f"X:{player_x + 1} Y:{player_y + 1} | "
            f"{mode} | DIST:{distance_text} | "
            f"FISH:{fish_carried} | "
            f"CAUGHT:{total_fish_caught} | "
            f"POINTS:{points} | "
            f"F-LVL:{fish_license} | "
            f"W-LVL:{water_license} | "
            f"TURNS:{turn_counter}"
        ),
        fill="#111111",
        font=("Arial", 8)
    )

    canvas.create_text(
        5,
        MAP_H * CELL_H + 35,
        anchor="w",
        text=status_text,
        fill="#111111",
        font=("Arial", 8, "bold")
    )


# ------------------------------------------------------------
# СТАТУС
# ------------------------------------------------------------

def set_status(text):
    global status_text
    status_text = text
    draw()


# ------------------------------------------------------------
# КЛАВИАТУРА
# ------------------------------------------------------------

def key_pressed(event):
    key = event.keysym.lower()

    if key == "up":
        move(0, -1)

    elif key == "down":
        move(0, 1)

    elif key == "left":
        move(-1, 0)

    elif key == "right":
        move(1, 0)

    elif key == "e":
        interact()

    elif key == "f":
        fish()

    elif key == "r":
        if in_boat:
            set_status(
                f"До причала: "
                f"{boat_distance(player_x, player_y)}/"
                f"{boat_max_distance()}. "
                f"Задержка: {movement_delay}."
            )
        else:
            set_status(
                f"Дальность лодки сейчас: "
                f"{boat_max_distance()} клеток. "
                f"Поймано рыб: {total_fish_caught}. "
                f"Задержка: {movement_delay}."
            )


# ------------------------------------------------------------
# ЗАПУСК
# ------------------------------------------------------------

update_fov()
draw()

root.bind("<KeyPress>", key_pressed)
root.focus_force()

root.mainloop()
