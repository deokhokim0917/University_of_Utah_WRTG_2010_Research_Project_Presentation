"""The cast: fictional visitors who hand you tickets. Portraits are procedural 32x32 pixel art
(scaled up with nearest-neighbour), automatically replaced by assets/images/portrait_<id>.png."""
import pygame

GREEN = (72, 235, 148)

# Your writing professor as the mentor ("Chief Editor of the Fab").
# Change PROF_NAME to the name she would like shown; drop her pixel portrait in as assets/images/portrait_prof.png.
PROF_NAME = "DR. SEGAL"
AMBER = (245, 185, 66)
INK = (20, 22, 26)

CAST = {
    "chip": {"name": "CHIP", "role": "AI Copilot (general-purpose LLM)", "kind": "robot",
             "body": (70, 78, 88), "screen": (12, 40, 28), "eye": GREEN, "bg": (18, 34, 28)},
    "dana": {"name": "DANA", "role": "Junior Engineer (tape-out is Friday)", "kind": "human",
             "skin": (238, 190, 152), "hair": (66, 42, 30), "style": "hood", "shirt": (96, 72, 168), "bg": (34, 28, 48)},
    "prof": {"name": PROF_NAME, "role": "Chief Editor of the Fab (your mentor)", "kind": "human",
             "skin": (226, 180, 146), "hair": (96, 62, 40), "style": "long", "shirt": (150, 60, 70),
             "glasses": True, "pen": True, "bg": (40, 26, 30)},
    "reyes": {"name": "MS. REYES", "role": "Lead Verification Engineer", "kind": "human",
              "skin": (196, 146, 108), "hair": (176, 176, 182), "style": "bun", "shirt": (52, 92, 112),
              "glasses": True, "bg": (22, 34, 40)},
    "vince": {"name": "VINCE", "role": "Sales Rep, 'AutoSign AI' (fictional)", "kind": "human",
              "skin": (242, 204, 176), "hair": (226, 186, 84), "style": "slick", "shirt": (40, 44, 62),
              "tie": (206, 40, 40), "bg": (40, 30, 24)},
    "jo": {"name": "JO", "role": "Fab Cleanroom Technician", "kind": "cleanroom",
           "suit": (232, 234, 240), "visor": (84, 164, 206), "bg": (30, 36, 46)},
    "sam": {"name": "SAM", "role": "Grid Dispatcher, Region 7", "kind": "human",
            "skin": (150, 100, 70), "hair": (26, 22, 22), "style": "short", "shirt": (40, 72, 124),
            "headset": True, "bg": (16, 24, 40)},
    "chip_grounded": {"name": "CHIP v2.0", "role": "AI Copilot -- GROUNDED (data, retrieval, checks)",
                      "kind": "robot", "body": (70, 78, 88), "screen": (12, 40, 28), "eye": GREEN,
                      "bg": (18, 40, 30), "grounded": True},
    "legacy": {"name": "LEGACY-9000", "role": "Rule-Based Event Classifier (1998)", "kind": "robot",
               "body": (128, 106, 72), "screen": (36, 26, 8), "eye": AMBER, "boxy": True, "bg": (36, 30, 20)},
}

_cache = {}


def _px(s, c, x, y, w=1, h=1):
    pygame.draw.rect(s, c, (x, y, w, h))


def _shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def _human(s, p, mood, blink, talk):
    skin, hair, shirt = p["skin"], p["hair"], p["shirt"]
    if p.get("style") == "hood":
        _px(s, _shade(shirt, 0.8), 6, 5, 20, 19)          # hood behind head
    _px(s, shirt, 3, 25, 26, 7)                            # shoulders
    _px(s, _shade(shirt, 0.75), 3, 25, 26, 1)
    _px(s, _shade(skin, 0.85), 13, 21, 6, 4)               # neck
    _px(s, skin, 9, 7, 14, 15)                             # head
    for (x, y) in ((9, 7), (22, 7), (9, 21), (22, 21)):
        _px(s, p["bg"] if p.get("style") != "hood" else _shade(shirt, 0.8), x, y)
    _px(s, _shade(skin, 0.9), 8, 12, 1, 4)                 # ears
    _px(s, _shade(skin, 0.9), 23, 12, 1, 4)
    st = p.get("style")
    if st in ("short", "hood"):
        _px(s, hair, 9, 5, 14, 4)
        _px(s, hair, 9, 8, 2, 3)
        _px(s, hair, 21, 8, 2, 3)
    elif st == "bun":
        _px(s, hair, 9, 5, 14, 4)
        _px(s, hair, 13, 2, 6, 3)
        _px(s, hair, 9, 8, 1, 5)
        _px(s, hair, 22, 8, 1, 5)
    elif st == "long":
        _px(s, hair, 9, 5, 14, 4)
        _px(s, hair, 7, 7, 3, 17)
        _px(s, hair, 22, 7, 3, 17)
        _px(s, _shade(hair, 0.8), 10, 6, 6, 2)
    elif st == "slick":
        _px(s, hair, 9, 4, 14, 4)
        _px(s, _shade(hair, 0.7), 12, 5, 1, 3)
        _px(s, hair, 20, 7, 3, 2)
    # eyes
    if blink:
        _px(s, INK, 12, 14, 3, 1)
        _px(s, INK, 18, 14, 3, 1)
    else:
        _px(s, (250, 250, 250), 12, 13, 3, 2)
        _px(s, (250, 250, 250), 18, 13, 3, 2)
        _px(s, INK, 13, 13, 2, 2)
        _px(s, INK, 19, 13, 2, 2)
    brow = INK if mood != "worried" else _shade(hair, 0.6)
    if mood == "worried":
        _px(s, brow, 12, 11, 2, 1)
        _px(s, brow, 14, 12, 1, 1)
        _px(s, brow, 19, 11, 2, 1)
        _px(s, brow, 18, 12, 1, 1)
    else:
        _px(s, _shade(hair, 0.7), 12, 11, 3, 1)
        _px(s, _shade(hair, 0.7), 18, 11, 3, 1)
    if p.get("glasses"):
        g = (40, 40, 44)
        pygame.draw.rect(s, g, (11, 12, 5, 4), 1)
        pygame.draw.rect(s, g, (17, 12, 5, 4), 1)
        _px(s, g, 16, 13, 1, 1)
    # mouth
    m = (140, 60, 60)
    if talk:
        _px(s, INK, 14, 18, 4, 2)
        _px(s, m, 15, 19, 2, 1)
    elif mood == "happy":
        _px(s, INK, 14, 19, 4, 1)
        _px(s, INK, 13, 18, 1, 1)
        _px(s, INK, 18, 18, 1, 1)
    elif mood == "worried":
        _px(s, INK, 14, 18, 4, 1)
        _px(s, INK, 13, 19, 1, 1)
        _px(s, INK, 18, 19, 1, 1)
    else:
        _px(s, INK, 14, 18, 4, 1)
    if p.get("pen"):
        _px(s, (200, 40, 40), 24, 24, 1, 6)          # red editing pen in the pocket
        _px(s, (240, 240, 240), 24, 23, 1, 1)
        _px(s, _shade(p["shirt"], 0.7), 12, 25, 1, 7)  # cardigan edges
        _px(s, _shade(p["shirt"], 0.7), 19, 25, 1, 7)
    if p.get("tie"):
        _px(s, (236, 236, 236), 13, 25, 6, 2)
        _px(s, p["tie"], 15, 25, 2, 7)
    if p.get("style") == "hood":
        _px(s, (230, 230, 230), 12, 26, 1, 3)
        _px(s, (230, 230, 230), 19, 26, 1, 3)
    if p.get("headset"):
        hs = (50, 52, 58)
        _px(s, hs, 8, 4, 16, 1)
        _px(s, hs, 7, 5, 1, 7)
        _px(s, hs, 24, 5, 1, 7)
        _px(s, hs, 6, 11, 3, 4)
        _px(s, hs, 23, 11, 3, 4)
        _px(s, hs, 23, 15, 1, 3)
        _px(s, hs, 19, 18, 4, 1)
        _px(s, AMBER, 18, 18, 1, 1)


def _robot(s, p, mood, blink, talk, glitch):
    body, scr, eye = p["body"], p["screen"], p["eye"]
    if glitch:
        eye = (235, 78, 78)
    _px(s, _shade(body, 0.8), 5, 24, 22, 8)                # chassis
    _px(s, _shade(body, 0.6), 12, 21, 8, 3)                # neck
    _px(s, body, 5, 4, 22, 17)                             # monitor head
    _px(s, _shade(body, 1.25), 5, 4, 22, 1)
    _px(s, _shade(body, 0.6), 5, 20, 22, 1)
    _px(s, scr, 7, 6, 18, 13)                              # screen
    for y in range(6, 19, 2):
        _px(s, _shade(scr, 0.7), 7, y, 18, 1)             # scanlines
    if p.get("boxy"):
        _px(s, _shade(body, 0.5), 2, 9, 3, 6)              # side knobs
        _px(s, _shade(body, 0.5), 27, 9, 3, 6)
        _px(s, eye, 10, 9, 4, 2 if not blink else 1)
        _px(s, eye, 18, 9, 4, 2 if not blink else 1)
        for x in range(10, 22, 2):
            _px(s, _shade(eye, 0.6 if not talk else 1.0), x, 15, 1, 2)
    else:
        _px(s, (140, 146, 156), 15, 1, 2, 3)               # antenna
        _px(s, eye, 15, 0, 2, 1)
        if glitch:
            for (x, y) in ((10, 9), (12, 11), (12, 9), (10, 11), (19, 9), (21, 11), (21, 9), (19, 11)):
                _px(s, eye, x, y, 1, 1)
            _px(s, eye, 11, 10, 1, 1)
            _px(s, eye, 20, 10, 1, 1)
            _px(s, AMBER, 7, 13, 18, 1)
        else:
            _px(s, eye, 10, 9, 3, 3 if not blink else 1)
            _px(s, eye, 19, 9, 3, 3 if not blink else 1)
        if talk:
            _px(s, eye, 13, 15, 6, 2)
        elif mood == "happy" and not glitch:
            _px(s, eye, 12, 15, 1, 1)
            _px(s, eye, 19, 15, 1, 1)
            _px(s, eye, 13, 16, 6, 1)
        else:
            _px(s, eye, 13, 16, 6, 1)
    _px(s, (90, 210, 140) if not glitch else (235, 78, 78), 22, 26, 2, 2)   # status LED


def _cleanroom(s, p, mood, blink, talk):
    suit, visor = p["suit"], p["visor"]
    _px(s, suit, 3, 24, 26, 8)
    _px(s, _shade(suit, 0.85), 15, 24, 2, 8)              # zipper
    _px(s, suit, 7, 4, 18, 20)                            # hood
    _px(s, _shade(suit, 0.88), 7, 4, 18, 1)
    _px(s, (238, 190, 152), 10, 10, 12, 4)                # skin strip around eyes
    _px(s, visor, 9, 9, 14, 6)                            # goggles
    _px(s, _shade(visor, 1.4), 10, 10, 3, 1)
    if not blink:
        _px(s, INK, 12, 11, 2, 2)
        _px(s, INK, 18, 11, 2, 2)
    _px(s, (200, 214, 230), 10, 15, 12, 6)                # face mask
    _px(s, (170, 184, 200), 10, 17, 12, 1)
    if talk:
        _px(s, (150, 164, 180), 14, 18, 4, 1)
    _px(s, (84, 164, 206), 20, 27, 5, 3)                  # badge


def portrait(sprites, cid, size=160, mood="neutral", blink=False, talk=False, glitch=False):
    spr = sprites.get("portrait_" + cid) if sprites else None
    if cid == "prof" and mood in ("proud", "concerned") and sprites and sprites.get("portrait_prof_" + mood):
        spr = sprites["portrait_prof_" + mood]
        cid = "prof_" + mood
    elif mood == "worried" and sprites and sprites.get(f"portrait_{cid}_worried"):
        spr = sprites[f"portrait_{cid}_worried"]
        cid = cid + "_worried"
    if spr is None and cid == "chip_grounded" and sprites and sprites.get("portrait_chip") is not None:
        key = ("grounded_from_sprite", size)
        if key not in _cache:
            base = pygame.transform.smoothscale(sprites["portrait_chip"], (size, size))
            _ground_badge(base, size)
            _cache[key] = base
        return _cache[key]
    if spr is not None:
        if spr.get_width() == size:
            return spr
        key = ("sprite", cid, size)
        if key not in _cache:
            _cache[key] = pygame.transform.smoothscale(spr, (size, size))
        return _cache[key]
    key = (cid, size, mood, blink, talk, glitch)
    if key in _cache:
        return _cache[key]
    p = CAST[cid]
    s = pygame.Surface((32, 32))
    s.fill(p["bg"])
    for y in range(0, 32, 4):
        pygame.draw.line(s, _shade(p["bg"], 1.15), (0, y), (31, y), 1)
    kind = p["kind"]
    if kind == "robot":
        _robot(s, p, mood, blink, talk, glitch)
        if p.get("grounded"):
            _px(s, (90, 210, 140), 2, 2, 28, 1)
    elif kind == "cleanroom":
        _cleanroom(s, p, mood, blink, talk)
    else:
        _human(s, p, mood, blink, talk)
    out = pygame.transform.scale(s, (size, size))
    if p.get("grounded"):
        _ground_badge(out, size)
    _cache[key] = out
    return out


def _ground_badge(surf, size):
    """Electrical-ground symbol badge in the corner: CHIP is now GROUNDED."""
    r = max(14, size // 5)
    cx, cy = size - r - 4, size - r - 4
    pygame.draw.circle(surf, (14, 40, 28), (cx, cy), r)
    pygame.draw.circle(surf, GREEN, (cx, cy), r, 2)
    w = r * 0.9
    pygame.draw.line(surf, GREEN, (cx, cy - r * 0.6), (cx, cy - r * 0.1), 2)
    for i, k in enumerate((1.0, 0.65, 0.3)):
        y = cy - r * 0.1 + i * r * 0.28
        pygame.draw.line(surf, GREEN, (cx - w * k, y), (cx + w * k, y), 2)


def draw_portrait(surface, sprites, cid, rect, tick=0, mood="neutral", talking=False, glitch=False, border=None):
    rect = pygame.Rect(rect)
    blink = (tick // 6) % 50 == 0
    talk = talking and (tick // 6) % 2 == 0
    img = portrait(sprites, cid, rect.width, mood, blink, talk, glitch)
    surface.blit(img, rect.topleft)
    pygame.draw.rect(surface, border or (62, 76, 88), rect, 2)
