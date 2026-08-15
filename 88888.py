import tkinter as tk

# ============================================================
# FISHERMEN — 55555
# Клеточный прототип глобального морского симулятора
# ============================================================

CELL_W = 30
CELL_H = 20
MAP_W = 21
MAP_H = 30

FOV_RADIUS = 1
MEMORY_TURNS = 12

RESTORE_EVERY = 20
RESTORE_AMOUNT = 1

START_BOAT_DISTANCE = 8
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


from map import (
    MAP_W,
    MAP_H,
    MAP,
    HOUSE,
    PIER,
    SELL_POINTS,
    LICENSE_POINTS,
    FISH_POINTS,
)
print("MAP FROM:", MAP[0])
print("MAP SIZE:", MAP_W, MAP_H)

FISH_CAPACITY = {
    "F1": 20,
    "F2": 10,
    "F3": 5,
    "F4": 3,
}

FISH_WEIGHT = {
    "F1": 1,
    "F2": 2,
    "F3": 3,
    "F4": 5,
}

FISH_PRICE = {
    "F1": 2,
    "F2": 5,
    "F3": 9,
    "F4": 15,
}
fish_remaining = {
    pos: FISH_CAPACITY[level]
    for pos, level in FISH_POINTS.items()
}


# ------------------------------------------------------------
# ЛИЦЕНЗИИ
# ------------------------------------------------------------

fish_license = 1
water_license = 1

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
# ЭКОНОМИКА
# ------------------------------------------------------------

money = 0
points = 0

fish_carried = 0
fish_weight_carried = 0
total_fish_caught = 0
total_money_earned = 0

# Состав текущего улова.
catch_inventory = []


# ------------------------------------------------------------
# ЛОДКИ
# ------------------------------------------------------------

# 1   = 15 рыб / 15 т
# 2   = 20 рыб / 30 т
# 2+  = 40 рыб / 35 т
# 3   = 30 рыб / 45 т
# 3+  = 40 рыб / 60 т

BOAT_SPECS = {
    1:  {"name": "BOAT 1",  "fish": 15, "tonnage": 15},
    2:  {"name": "BOAT 2",  "fish": 20, "tonnage": 30},
    21: {"name": "BOAT 2+", "fish": 40, "tonnage": 35},
    3:  {"name": "BOAT 3",  "fish": 30, "tonnage": 45},
    31: {"name": "BOAT 3+", "fish": 40, "tonnage": 60},
}

# Цена именно в деньгах.
BOAT_PRICE = {
    1: 0,
    2: 60,
    21: 140,
    3: 260,
    31: 500,
}

BOAT_FISH_REQUIREMENT = {
    1: 1,
    2: 2,
    21: 3,
    3: 3,
    31: 4,
}

boat_level = 1
in_boat = False
trip_start_pier = None


# ------------------------------------------------------------
# СОСТОЯНИЕ
# ------------------------------------------------------------

player_x, player_y = 1, 1

turn_counter = 0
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


def fish_water_tile(x, y):
    """
    Рыбная клетка всегда является водой.
    Если в исходной карте под маркером рыбы случайно остался
    лес/камень, рыбная клетка всё равно получает тип воды.
    """
    symbol = MAP[y][x]

    if symbol in ("S", "G"):
        return SHALLOW

    if symbol == "M":
        return MEDIUM

    if symbol == "D":
        return DEEP

    if symbol in ("1", "?"):
        if x >= 17:
            return DEEP
        if x >= 10:
            return MEDIUM
        return SHALLOW

    # Для fish-point, который в таблице оказался поверх
    # земли/препятствия, определяем глубину по зоне карты.
    if x >= 17:
        return DEEP
    if x >= 10:
        return MEDIUM
    return SHALLOW


def tile_at(x, y):
    if not inside(x, y):
        return ROCK

    pos = (x + 1, y + 1)

    if pos in HOUSE:
        return LAND
    if pos in PIER:
        return LAND
    if pos in SELL_POINTS:
        return LAND
    if pos in LICENSE_POINTS:
        return LAND

    # Рыба — это вода, независимо от символа, который находится
    # под маркером на клеточной схеме.
    if pos in FISH_POINTS:
        return fish_water_tile(x, y)

    symbol = MAP[y][x]

    return {
    "L": LAND,
    "F": FOREST,

    "S": SHALLOW,
    "M": MEDIUM,
    "D": DEEP,
    "G": WATER_GRASS,

    "X": ROCK,
    "x": ROCK,
    "R": ROCK,

    "B": LAND,
    "H": LAND,
    "P": LAND,
    "C": LAND,

    "1": fish_water_tile(x, y),
    "?": fish_water_tile(x, y),
    }.get(symbol, LAND)

def is_water(tile):
    return tile in {
        SHALLOW,
        MEDIUM,
        DEEP,
        WATER_GRASS,
    }


def is_land(tile):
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
    if tile == WATER_GRASS:
        return 1
    return 0


def water_allowed(tile):
    return is_water(tile) and water_license >= water_depth(tile)


# ------------------------------------------------------------
# FOV
# ------------------------------------------------------------

full_map_visible = False


def visible_cells():
    if full_map_visible:
        return {
            (x, y)
            for y in range(MAP_H)
            for x in range(MAP_W)
        }

    result = {(player_x, player_y)}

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
    for y in range(MAP_H):
        for x in range(MAP_W):
            if memory[y][x] > 0:
                memory[y][x] -= 1

    for x, y in visible_cells():
        memory[y][x] = MEMORY_TURNS


# ------------------------------------------------------------
# ТИКИ / ВОССТАНОВЛЕНИЕ
# ------------------------------------------------------------

def restore_fish():
    restored = 0

    for pos, level in FISH_POINTS.items():
        maximum = FISH_CAPACITY[level]

        if fish_remaining[pos] < maximum:
            fish_remaining[pos] = min(
                maximum,
                fish_remaining[pos] + RESTORE_AMOUNT
            )
            restored += 1

    return restored


def advance_turn(cost=1):
    global turn_counter

    turn_counter += cost

    if turn_counter % RESTORE_EVERY == 0:
        restore_fish()

    update_fov()


# ------------------------------------------------------------
# ДАЛЬНОСТЬ / ЛОДКА
# ------------------------------------------------------------

def boat_distance(x, y):
    if trip_start_pier is None:
        return 0

    px, py = trip_start_pier
    return abs(x - px) + abs(y - py)


def boat_max_distance():
    return START_BOAT_DISTANCE + (
        total_fish_caught // FISH_PER_EXTRA_CELL
    )


def current_boat_spec():
    return BOAT_SPECS[boat_level]


def current_boat_max_fish():
    return current_boat_spec()["fish"]


def current_boat_tonnage():
    return current_boat_spec()["tonnage"]


# ------------------------------------------------------------
# ДВИЖЕНИЕ
# ------------------------------------------------------------

def move(dx, dy):
    global player_x, player_y, movement_delay

    # Обязательный второй ход после леса / водной травы.
    if movement_delay > 0:
        movement_delay -= 1
        advance_turn(1)

        if movement_delay == 0:
            set_status("Задержка закончилась. Можно двигаться.")
        else:
            set_status("Задержка движения.")

        draw()
        return

    nx = player_x + dx
    ny = player_y + dy

    if not inside(nx, ny):
        set_status("Край карты.")
        return

    tile = tile_at(nx, ny)

    # --------------------------------------------------------
    # ЛОДКА
    # --------------------------------------------------------

    if in_boat:

        if not is_water(tile):
            if (nx + 1, ny + 1) in PIER:
                player_x = nx
                player_y = ny
                advance_turn(1)
                set_status("Ты у причала. E — выйти из лодки.")
                draw()
                return

            set_status("Лодка не может пройти по суше.")
            return

        if not water_allowed(tile):
            required = water_depth(tile)
            set_status(f"Нужна лицензия воды LVL{required}.")
            return

        distance = boat_distance(nx, ny)
        maximum = boat_max_distance()

        # Это не проигрыш. Просто дальше двигаться нельзя.
        if distance > maximum:
            set_status(
                f"Вы слишком далеко от причала. "
                f"{boat_distance(player_x, player_y)}/{maximum}"
            )
            return

        player_x = nx
        player_y = ny

        if tile == WATER_GRASS:
            advance_turn(1)
            movement_delay = 1
            set_status(
                "Водная трава: 1/2 хода. "
                "Следующий ход — задержка."
            )
        else:
            advance_turn(1)

        draw()
        return

    # --------------------------------------------------------
    # СУША
    # --------------------------------------------------------

    if is_water(tile):
        set_status("В воду можно только на лодке.")
        return

    if tile == ROCK:
        set_status("Здесь пройти нельзя.")
        return

    if tile == FOREST:
        player_x = nx
        player_y = ny
        advance_turn(1)
        movement_delay = 1
        set_status(
            "Лес: 1/2 хода. Следующий ход — задержка."
        )
        draw()
        return

    if tile == LAND:
        player_x = nx
        player_y = ny
        advance_turn(1)
        draw()
        return

    set_status("Сюда пройти нельзя.")


# ------------------------------------------------------------
# ПРИЧАЛ
# ------------------------------------------------------------

def interact_pier():
    global in_boat, trip_start_pier

    pos = (player_x + 1, player_y + 1)

    if pos not in PIER:
        return

    if in_boat:
        in_boat = False
        trip_start_pier = None
        set_status("Ты вышел из лодки на причале.")
        draw()
        return

    in_boat = True
    trip_start_pier = (player_x, player_y)

    set_status(
        f"{current_boat_spec()['name']}: "
        f"{current_boat_max_fish()} рыб / "
        f"{current_boat_tonnage()} т. "
        f"Дальность 0/{boat_max_distance()}."
    )
    draw()


# ------------------------------------------------------------
# РЫБАЛКА
# ------------------------------------------------------------

def fish_level_number(level):
    return int(level[1:])


def fish_access_from_shore(pos):
    # Только верхняя F1 доступна непосредственно с суши.
    # Она находится в D2, а береговая клетка — C2.
    if pos != (4, 2):
        return False

    return (
        not in_boat
        and (player_x + 1, player_y + 1) == (3, 2)
        and is_land(tile_at(player_x, player_y))
    )

def find_fishing_target():
    current_pos = (player_x + 1, player_y + 1)

    if current_pos in FISH_POINTS:
        return current_pos

    if not in_boat:
        for fish_pos in FISH_POINTS:
            if fish_access_from_shore(fish_pos):
                return fish_pos

    return None


def fish():
    global fish_carried
    global fish_weight_carried
    global total_fish_caught
    global points

    target = find_fishing_target()

    if target is None:
        set_status("Здесь нельзя рыбачить.")
        return

    level = FISH_POINTS[target]
    required = fish_level_number(level)

    if fish_license < required:
        set_status(f"{level}: нужна лицензия рыбы LVL{required}.")
        return

    if fish_remaining[target] <= 0:
        set_status("В этой точке рыба закончилась.")
        return

    weight = FISH_WEIGHT[level]

    if in_boat:
        if fish_carried >= current_boat_max_fish():
            set_status(
                f"Лодка заполнена: "
                f"{fish_carried}/{current_boat_max_fish()} рыб."
            )
            return

        if fish_weight_carried + weight > current_boat_tonnage():
            set_status(
                f"Превышен тоннаж: "
                f"{fish_weight_carried + weight}/"
                f"{current_boat_tonnage()} т."
            )
            return

    fish_remaining[target] -= 1
    fish_carried += 1
    fish_weight_carried += weight
    total_fish_caught += 1

    # Очки — прогресс лицензий/дальности.
    # Деньги — отдельная экономика.
    points += 1

    catch_inventory.append({
        "level": level,
        "weight": weight,
        "price": FISH_PRICE[level],
    })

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
            f"{level}: +1 рыба. "
            f"Осталось {left}/{capacity}. "
            f"Вес улова: {fish_weight_carried} т."
        )

    draw()


# ------------------------------------------------------------
# ПРОДАЖА
# ------------------------------------------------------------

def sell_fish():
    global fish_carried
    global fish_weight_carried
    global money
    global total_money_earned

    if not catch_inventory:
        set_status("У тебя нет рыбы.")
        return

    amount = len(catch_inventory)
    revenue = sum(item["price"] for item in catch_inventory)

    fish_carried = 0
    fish_weight_carried = 0
    catch_inventory.clear()

    money += revenue
    total_money_earned += revenue

    set_status(
        f"Продано {amount} рыб за {revenue}. "
        f"Деньги: {money}."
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
            f"FISH LVL{level}: нужно {cost} очков. "
            f"Сейчас {points}."
        )
        return

    points -= cost
    fish_license = level

    set_status(f"Получена лицензия рыбы LVL{fish_license}.")
    draw()


def buy_water_license():
    global water_license, points

    if water_license >= 4:
        set_status("Лицензия воды уже LVL4.")
        return

    level = water_license + 1

    if level > fish_license:
        set_status(
            f"Сначала нужна лицензия рыбы LVL{level}."
        )
        return

    cost = WATER_LICENSE_COST[level]

    if points < cost:
        set_status(
            f"WATER LVL{level}: нужно {cost} очков. "
            f"Сейчас {points}."
        )
        return

    points -= cost
    water_license = level

    set_status(f"Получена лицензия воды LVL{water_license}.")
    draw()


# ------------------------------------------------------------
# ЛОДОЧНЫЙ МАГАЗИН
# ------------------------------------------------------------

def buy_boat(next_level):
    global boat_level, money

    if next_level not in BOAT_SPECS:
        set_status("Такой лодки нет.")
        return

    if next_level <= boat_level:
        set_status("Эта лодка уже куплена или недоступна.")
        return

    required_fish = BOAT_FISH_REQUIREMENT[next_level]

    if fish_license < required_fish:
        set_status(
            f"Для {BOAT_SPECS[next_level]['name']} "
            f"нужна FISH LVL{required_fish}."
        )
        return

    price = BOAT_PRICE[next_level]

    if money < price:
        set_status(
            f"{BOAT_SPECS[next_level]['name']}: "
            f"нужно {price} денег. Сейчас {money}."
        )
        return

    if in_boat:
        set_status("Сначала выйди из текущей лодки.")
        return

    money -= price
    boat_level = next_level

    set_status(
        f"Куплена {BOAT_SPECS[next_level]['name']}: "
        f"{BOAT_SPECS[next_level]['fish']} рыб / "
        f"{BOAT_SPECS[next_level]['tonnage']} т."
    )
    draw()


def boat_shop():
    if boat_level == 1:
        buy_boat(2)
    elif boat_level == 2:
        buy_boat(21)
    elif boat_level == 21:
        buy_boat(3)
    elif boat_level == 3:
        buy_boat(31)
    else:
        set_status("Лодка уже максимальной текущей ступени.")


# ------------------------------------------------------------
# МАГАЗИН ЛИЦЕНЗИЙ
# ------------------------------------------------------------

def license_shop():
    # F2 бесплатна, но её нужно оформить.
    if fish_license == 1:
        buy_fish_license()
        return

    # Сначала догоняем водой уровень рыбы.
    if water_license < fish_license and water_license < 4:
        buy_water_license()
        return

    # Потом следующая рыбная лицензия.
    if fish_license < 4:
        buy_fish_license()
        return

    if water_license < 4:
        buy_water_license()
        return

    set_status("Лицензии максимального уровня.")


# ------------------------------------------------------------
# ВЗАИМОДЕЙСТВИЕ
# ------------------------------------------------------------

def interact():
    pos = (player_x + 1, player_y + 1)

    if pos in PIER:
        interact_pier()
        return

    if pos in SELL_POINTS:
        sell_fish()
        return

    if pos in LICENSE_POINTS:
        if fish_license < 4 or water_license < 4:
            license_shop()
        else:
            boat_shop()
        return

    if pos in HOUSE:
        set_status(
            "Дом. Стартовая точка."
        )
        return

    if find_fishing_target() is not None:
        fish()
        return

    set_status("Здесь нечего делать.")


# ------------------------------------------------------------
# DEBUG
# ------------------------------------------------------------

def debug_max():
    global fish_license
    global water_license
    global boat_level
    global points
    global money
    global total_fish_caught

    fish_license = 4
    water_license = 4
    boat_level = 31
    points = 9999
    money = 9999
    total_fish_caught = 1000

    set_status("DEBUG: EVERYTHING MAX.")


# ------------------------------------------------------------
# ПРОВЕРКА КАРТЫ
# ------------------------------------------------------------

for fish_pos in FISH_POINTS:
    fx, fy = fish_pos
    assert tile_at(fx - 1, fy - 1) in {
        SHALLOW, MEDIUM, DEEP, WATER_GRASS
    }, f"Fish cell is not water: {fish_pos}"

# ------------------------------------------------------------
# ОКНО / ОТРИСОВКА
# ------------------------------------------------------------

root = tk.Tk()
root.title("Fishermen — 55555")
root.configure(bg="#c0c0c0")
root.resizable(False, False)

LEGEND_W = 410

canvas = tk.Canvas(
    root,
    width=MAP_W * CELL_W + LEGEND_W,
    height=MAP_H * CELL_H + 95,
    bg="#c0c0c0",
    highlightthickness=0,
)

canvas.pack()


def draw_fish(x, y, level, amount):
    px = x * CELL_W
    py = y * CELL_H

    canvas.create_rectangle(
        px + 1,
        py + 1,
        px + CELL_W - 1,
        py + CELL_H - 1,
        fill="#00b0f0",
        outline=""
    )

    pattern = {
        "F1": "",
        "F2": "····",
        "F3": "||||",
        "F4": "####",
    }[level]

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
        x0, y,
        anchor="w",
        text="CELL MECHANICS",
        fill="#111111",
        font=("Arial", 11, "bold")
    )
    y += 22

    legend = [
        ("LAND", LAND),
        ("FOREST 2 MOVE", FOREST),
        ("WATER GRASS 2 MOVE", WATER_GRASS),
        ("SHALLOW WATER", SHALLOW),
        ("MEDIUM WATER", MEDIUM),
        ("DEEP WATER", DEEP),
        ("ROCK / NO MOVE", ROCK),
    ]

    for text, tile in legend:
        canvas.create_rectangle(
            x0, y - 7, x0 + 16, y + 8,
            fill=COLORS[tile],
            outline=""
        )
        canvas.create_text(
            x0 + 23, y,
            anchor="w",
            text=text,
            fill="#111111",
            font=("Arial", 8)
        )
        y += 19

    y += 8

    canvas.create_text(
        x0, y,
        anchor="w",
        text="PLAYER / ECONOMY",
        fill="#111111",
        font=("Arial", 10, "bold")
    )
    y += 18

    canvas.create_text(
        x0, y,
        anchor="w",
        text=f"FISH LICENSE  {fish_license}/4",
        fill="#111111",
        font=("Arial", 8)
    )
    y += 16

    canvas.create_text(
        x0, y,
        anchor="w",
        text=f"WATER LICENSE {water_license}/4",
        fill="#111111",
        font=("Arial", 8)
    )
    y += 16

    spec = current_boat_spec()

    canvas.create_text(
        x0, y,
        anchor="w",
        text=(
            f"{spec['name']}  "
            f"{spec['fish']} fish / {spec['tonnage']} t"
        ),
        fill="#111111",
        font=("Arial", 8)
    )
    y += 16

    canvas.create_text(
        x0, y,
        anchor="w",
        text=f"RANGE {boat_max_distance()}",
        fill="#111111",
        font=("Arial", 8)
    )
    y += 16

    canvas.create_text(
        x0, y,
        anchor="w",
        text=f"FISH ON BOARD {fish_carried}/{spec['fish']}",
        fill="#111111",
        font=("Arial", 8)
    )
    y += 16

    canvas.create_text(
        x0, y,
        anchor="w",
        text=f"TONNAGE {fish_weight_carried}/{spec['tonnage']}",
        fill="#111111",
        font=("Arial", 8)
    )
    y += 16

    canvas.create_text(
        x0, y,
        anchor="w",
        text=f"POINTS {points}   MONEY {money}",
        fill="#111111",
        font=("Arial", 8)
    )
    y += 16

    canvas.create_text(
        x0, y,
        anchor="w",
        text=f"CAUGHT {total_fish_caught}",
        fill="#111111",
        font=("Arial", 8)
    )
    y += 25

    canvas.create_text(
        x0, y,
        anchor="w",
        text="FISH ECONOMY",
        fill="#111111",
        font=("Arial", 10, "bold")
    )
    y += 17

    for level in ("F1", "F2", "F3", "F4"):
        canvas.create_text(
            x0, y,
            anchor="w",
            text=(
                f"{level}: weight {FISH_WEIGHT[level]} t | "
                f"sell {FISH_PRICE[level]}"
            ),
            fill="#111111",
            font=("Arial", 8)
        )
        y += 15

    y += 10

    canvas.create_text(
        x0, y,
        anchor="w",
        text="CONTROLS",
        fill="#111111",
        font=("Arial", 10, "bold")
    )
    y += 17

    canvas.create_text(
        x0, y,
        anchor="w",
        text="ARROWS MOVE   E INTERACT   F FISH   R INFO",
        fill="#111111",
        font=("Arial", 8)
    )
    y += 16

    canvas.create_text(
        x0, y,
        anchor="w",
        text="Z DEBUG MAX",
        fill="#111111",
        font=("Arial", 8)
    )


def draw():
    canvas.delete("all")

    visible = visible_cells()

    for y in range(MAP_H):
        for x in range(MAP_W):

            if (x, y) in visible:
                color = COLORS[tile_at(x, y)]
                outline = "#f2f2f2"

            elif memory[y][x] > 0:
                tile = tile_at(x, y)
                color = MEMORY_COLORS[tile]
                outline = "#444444"

            else:
                color = UNKNOWN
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

    for (x, y), level in FISH_POINTS.items():
        if (x - 1, y - 1) in known and fish_remaining[(x, y)] > 0:
            draw_fish(
                x - 1,
                y - 1,
                level,
                fish_remaining[(x, y)]
            )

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

    legend_x = MAP_W * CELL_W + 15

    canvas.create_line(
        legend_x - 8,
        0,
        legend_x - 8,
        MAP_H * CELL_H,
        fill="#777777"
    )

    draw_legend(legend_x)

    if in_boat:
        distance_text = (
            f"{boat_distance(player_x, player_y)}/"
            f"{boat_max_distance()}"
        )
        mode = "BOAT"
    else:
        distance_text = f"0/{boat_max_distance()}"
        mode = "LAND"

    canvas.create_text(
        5,
        MAP_H * CELL_H + 15,
        anchor="w",
        text=(
            f"X:{player_x + 1} Y:{player_y + 1} | "
            f"{mode} | DIST:{distance_text} | "
            f"FISH:{fish_carried} | TON:{fish_weight_carried} | "
            f"POINTS:{points} | MONEY:{money} | "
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

    canvas.create_text(
        5,
        MAP_H * CELL_H + 55,
        anchor="w",
        text=(
            f"Boat: {current_boat_spec()['name']} | "
            f"{current_boat_max_fish()} fish | "
            f"{current_boat_tonnage()} t"
        ),
        fill="#111111",
        font=("Arial", 8)
    )


def set_status(text):
    global status_text
    status_text = text
    draw()


# ------------------------------------------------------------
# УПРАВЛЕНИЕ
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
                f"{boat_max_distance()} | "
                f"{current_boat_spec()['name']} | "
                f"{fish_carried}/{current_boat_max_fish()} рыб | "
                f"{fish_weight_carried}/{current_boat_tonnage()} т."
            )
        else:
            set_status(
                f"Дальность лодки: {boat_max_distance()} | "
                f"поймано: {total_fish_caught} | "
                f"очки: {points} | деньги: {money}."
            )

    elif key == "x":
        global full_map_visible
        full_map_visible = not full_map_visible

        if not full_map_visible:
            for y in range(MAP_H):
                for x in range(MAP_W):
                    memory[y][x] = 0

            update_fov()

        draw()

    elif key == "z":
        debug_max()


# ------------------------------------------------------------
# ЗАПУСК
# ------------------------------------------------------------

update_fov()
draw()

root.bind("<KeyPress>", key_pressed)
root.focus_force()
root.mainloop()
