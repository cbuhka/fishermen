# ============================================================
# FISHERMEN — MAP4
# ============================================================
# Карта снята непосредственно с последнего Excel-скриншота.
# 88888.py НЕ изменён.
#
# L = LAND
# F = FOREST
# G = WATER GRASS
# S = SHALLOW WATER
# M = MEDIUM WATER
# D = DEEP WATER
# R = ROCK / NO MOVE
#
# Координаты объектов — Excel: колонка, строка.
# ============================================================

MAP_W = 21
MAP_H = 30

MAP = [
    "LLLSSSSSSSSMMMGGGMDDG",
    "LLLSSSSSSSSSSMMRMMDRG",
    "LLLLLSSSSGGGSMMRGMMRG",
    "SSLSLSSSSSSMMMMGGMDRG",
    "LLLSLSSSSSSMMMMMMMDGG",
    "LRLFFSSSSSSSMMMMMMDDG",
    "LRLFLLSSSGSSSMMGGMRRG",
    "LRLSSLSSMGMMMMGGGMGDD",
    "LRLLLFSSSGMMSMMGGMGDD",
    "LRLFFSSRSGMSRMMMMMDDD",
    "LRRRRSGRSSMSRMRMMMDRD",
    "LRRRRSGSSSSSMMMMMMDDD",
    "LLLLLSSSSSSSSSMMGGDDD",
    "SFFLLLFSGGGGMMMMMMDDD",
    "RRFSSLLSSSSMMMRMMMRDD",
    "FRFRRRLFSSGSMMRMRMMDD",
    "LRFLRFLFLSGSMMMMRMMMD",
    "FRRLRSLSSSGSSMDDRMGMD",
    "FRSLRLLSSSGSGMDDRMGMD",
    "LLLLLLSGSSSSMMMMRMGGD",
    "LRRRSLSGSGSSMMMMMMMDD",
    "LRSLSSSSSSSRRRMMMMDDD",
    "LRSLLDDSMSSSMMMRRMDDD",
    "LRLLLLDGMMSSGMMGMMDDD",
    "LRLRRLDMMSGGSMMGMMMRD",
    "LRLSLSDSMSSSGMMGMDMRD",
    "LRLSLGDSSGGGMMMGGMMDD",
    "LLLFFGGRSGGMMMMGMDMLD",
    "FRRRFSSSSGSMMMMMGMDDD",
    "FFFFSSSSSSMMMMMMMMLDD",
]

HOUSE = {(2, 2)}

PIER = {
    (7, 8),
    (8, 18),
    (5, 22),
    (20, 27),
    (18, 29),
}

SELL_POINTS = {
    (1, 17),
    (4, 22),
    (20, 28),
}

BUY_POINTS = {
    (9, 17),
    (4, 30),
    (18, 30),
}

LICENSE_POINTS = BUY_POINTS

FISH_POINTS = {
    (4, 2): 'F1',
    (8, 2): 'F1',
    (17, 2): 'F3',
    (21, 3): 'F3',
    (14, 5): 'F1',
    (8, 6): 'F2',
    (17, 8): 'F2',
    (20, 8): 'F4',
    (12, 9): 'F1',
    (8, 12): 'F1',
    (16, 13): 'F2',
    (20, 13): 'F2',
    (13, 17): 'F2',
    (18, 19): 'F3',
    (13, 20): 'F1',
    (6, 22): 'F1',
    (14, 25): 'F2',
    (14, 27): 'F1',
    (18, 27): 'F4',
    (21, 27): 'F3',
    (11, 28): 'F4',
    (8, 29): 'F1',
    (13, 29): 'F1',
    (16, 30): 'F4',
}

assert len(MAP) == MAP_H
assert all(len(row) == MAP_W for row in MAP)
assert len(FISH_POINTS) == 24