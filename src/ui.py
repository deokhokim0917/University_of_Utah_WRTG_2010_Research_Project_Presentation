"""Drawing helpers, procedural fallback art, instruments, and the shutter transition."""
import math
import pygame

from .config import (
    WIDTH, HEIGHT, PANEL_BG, PANEL_BORDER, PHOSPHOR_GREEN, PHOSPHOR_DIM, AMBER, ALERT_RED,
    TEXT_LIGHT, TEXT_MUTED, PAPER_BG, BG_DARK, BLUEPRINT_INK, COPPER, TRANSITION_HALF,
)


# ---------------------------------------------------------------------------
# Basics
# ---------------------------------------------------------------------------
def R(*args):
    return pygame.Rect(*args)


def draw_panel(surface, rect, bg=PANEL_BG, border=PANEL_BORDER, border_w=2, radius=4):
    pygame.draw.rect(surface, bg, rect, border_radius=radius)
    if border_w:
        pygame.draw.rect(surface, border, rect, width=border_w, border_radius=radius)


def wrap_lines(text, font, width):
    out = []
    for paragraph in text.split("\n"):
        if paragraph == "":
            out.append("")
            continue
        line = ""
        for word in paragraph.split(" "):
            test = (line + " " + word).strip()
            if font.size(test)[0] <= width:
                line = test
            else:
                if line:
                    out.append(line)
                line = word
        if line:
            out.append(line)
    return out


def draw_wrapped(surface, text, font, color, rect, line_spacing=4, blank_h=None):
    """Word-wrap `text` into `rect` (width-bound). Returns the y just below the last line."""
    rect = pygame.Rect(rect)
    y = rect.y
    lh = font.get_linesize()
    for line in wrap_lines(text, font, rect.width):
        if line == "":
            y += blank_h if blank_h is not None else lh // 2 + line_spacing
            continue
        surf = font.render(line, True, color)
        surface.blit(surf, (rect.x, y))
        y += lh + line_spacing
    return y


def text(surface, s, font, color, pos, anchor="topleft"):
    surf = font.render(s, True, color)
    r = surf.get_rect()
    setattr(r, anchor, pos)
    surface.blit(surf, r)
    return r


def draw_button(surface, rect, label, font, enabled=True, bg=(30, 42, 52), border=PANEL_BORDER,
                fg=TEXT_LIGHT, hot=False, tick=0):
    rect = pygame.Rect(rect)
    if not enabled:
        bg = tuple(max(0, int(c * 0.55)) for c in bg)
        border = tuple(int(c * 0.5) for c in border)
        fg = TEXT_MUTED
    draw_panel(surface, rect, bg=bg, border=border)
    if hot and enabled:
        pulse = 2 + int(1.5 + 1.5 * math.sin(tick * 0.15))
        pygame.draw.rect(surface, border, rect.inflate(pulse * 2, pulse * 2), width=1, border_radius=6)
    lbl = font.render(label, True, fg)
    surface.blit(lbl, lbl.get_rect(center=rect.center))


def make_scanlines():
    s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for y in range(0, HEIGHT, 3):
        pygame.draw.line(s, (0, 0, 0, 34), (0, y), (WIDTH, y), 1)
    # soft vignette corners
    for i in range(24):
        a = int(70 * (1 - i / 24))
        pygame.draw.rect(s, (0, 0, 0, a // 6), (i, i, WIDTH - 2 * i, HEIGHT - 2 * i), width=1)
    return s


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))


# ---------------------------------------------------------------------------
# Procedural fallback art
# ---------------------------------------------------------------------------
def draw_fallback_copilot(surface, rect, glitch=False, tick=0, accent=PHOSPHOR_GREEN):
    rect = pygame.Rect(rect)
    draw_panel(surface, rect, bg=(12, 22, 18) if not glitch else (30, 12, 14),
               border=accent if not glitch else ALERT_RED)
    cx, cy = rect.centerx, rect.centery
    col = ALERT_RED if glitch else accent
    jitter = int(math.sin(tick * 0.6) * 4) if glitch else 0
    if glitch:
        for dx in (-26, 26):
            x0 = cx + dx + (jitter if dx < 0 else -jitter)
            pygame.draw.line(surface, col, (x0 - 12, cy - 26), (x0 + 12, cy - 4), 4)
            pygame.draw.line(surface, col, (x0 + 12, cy - 26), (x0 - 12, cy - 4), 4)
        pts = [(cx - 36, cy + 28), (cx - 18, cy + 16), (cx, cy + 32), (cx + 18, cy + 16), (cx + 36, cy + 28)]
        pygame.draw.lines(surface, col, False, pts, 3)
        for k in range(3):
            yy = rect.top + 20 + ((tick * 7 + k * 47) % (rect.height - 40))
            pygame.draw.rect(surface, AMBER, (rect.left + 6, yy, rect.width - 12, 3))
    else:
        blink = (tick // 8) % 40 == 0
        eye_h = 4 if blink else 16
        pygame.draw.rect(surface, col, (cx - 36, cy - 14 - eye_h // 2, 20, eye_h), border_radius=2)
        pygame.draw.rect(surface, col, (cx + 16, cy - 14 - eye_h // 2, 20, eye_h), border_radius=2)
        pygame.draw.arc(surface, col, (cx - 28, cy + 4, 56, 28), math.pi, 2 * math.pi, 3)
    for sy in range(rect.top + 4, rect.bottom - 4, 6):
        pygame.draw.line(surface, (0, 0, 0), (rect.left + 2, sy), (rect.right - 2, sy), 1)


def draw_fallback_wafer(surface, center, radius, fried=False, tick=0):
    col = (95, 42, 42) if fried else (54, 118, 138)
    rim = ALERT_RED if fried else PHOSPHOR_GREEN
    pygame.draw.circle(surface, col, center, radius)
    # flat notch
    pygame.draw.rect(surface, PANEL_BG, (center[0] - 16, center[1] + radius - 5, 32, 8))
    pygame.draw.circle(surface, rim, center, radius, 3)
    line_col = (30, 50, 60) if not fried else (60, 20, 20)
    for offset in range(-radius + 14, radius, 14):
        chord = int(math.sqrt(max(0, radius * radius - offset * offset))) - 4
        if chord > 4:
            pygame.draw.line(surface, line_col, (center[0] - chord, center[1] + offset),
                             (center[0] + chord, center[1] + offset), 1)
            pygame.draw.line(surface, line_col, (center[0] + offset, center[1] - chord),
                             (center[0] + offset, center[1] + chord), 1)
    if fried:
        pygame.draw.line(surface, AMBER, (center[0] - 28, center[1] - 22), (center[0] + 6, center[1] + 4), 3)
        pygame.draw.line(surface, AMBER, (center[0] + 6, center[1] + 4), (center[0] + 30, center[1] + 28), 3)
        if (tick // 6) % 2 == 0:
            pygame.draw.circle(surface, AMBER, (center[0] + 6, center[1] + 4), 4)
    else:
        glint_x = center[0] - radius + ((tick * 2) % (2 * radius))
        pygame.draw.line(surface, (120, 200, 210), (glint_x, center[1] - 30), (glint_x + 12, center[1] - 42), 2)


def draw_fallback_substation(surface, rect, alert=False, tick=0):
    rect = pygame.Rect(rect)
    col = ALERT_RED if alert else (120, 172, 255)
    cx = rect.centerx
    base = rect.bottom - 10
    top = rect.top + 14
    # lattice tower
    pygame.draw.line(surface, col, (cx - 34, base), (cx - 8, top), 3)
    pygame.draw.line(surface, col, (cx + 34, base), (cx + 8, top), 3)
    for i in range(1, 6):
        t = i / 6
        y = int(lerp(base, top, t))
        half = int(lerp(34, 8, t))
        pygame.draw.line(surface, col, (cx - half, y), (cx + half, y), 1)
        y2 = int(lerp(base, top, (i - 1) / 6))
        half2 = int(lerp(34, 8, (i - 1) / 6))
        pygame.draw.line(surface, col, (cx - half2, y2), (cx + half, y), 1)
    for arm_y, w in ((top + 12, 46), (top + 34, 38)):
        pygame.draw.line(surface, col, (cx - w, arm_y), (cx + w, arm_y), 3)
        for sx in (-w, w):
            pygame.draw.line(surface, TEXT_MUTED, (cx + sx, arm_y), (cx + sx, arm_y + 10), 2)
    if alert and (tick // 10) % 2 == 0:
        pygame.draw.circle(surface, AMBER, (cx, top - 4), 6)
        for a in range(0, 360, 45):
            ra = math.radians(a)
            pygame.draw.line(surface, AMBER, (cx + 9 * math.cos(ra), top - 4 + 9 * math.sin(ra)),
                             (cx + 15 * math.cos(ra), top - 4 + 15 * math.sin(ra)), 2)


# ---------------------------------------------------------------------------
# Instruments
# ---------------------------------------------------------------------------
def draw_scope_grid(surface, rect, bg=(8, 18, 14), border=PHOSPHOR_DIM, grid=(18, 42, 30), dx=28, dy=22):
    rect = pygame.Rect(rect)
    draw_panel(surface, rect, bg=bg, border=border)
    for gx in range(rect.left + dx, rect.right - 2, dx):
        pygame.draw.line(surface, grid, (gx, rect.top + 2), (gx, rect.bottom - 3), 1)
    for gy in range(rect.top + dy, rect.bottom - 2, dy):
        pygame.draw.line(surface, grid, (rect.left + 2, gy), (rect.right - 3, gy), 1)


def draw_trace(surface, rect, fn, color, width=2, reveal=1.0, step=3):
    """Plot fn(u) for u in [0,1] -> y in [-1,1] inside rect (u up to `reveal`)."""
    rect = pygame.Rect(rect)
    pts = []
    x_end = rect.left + 6 + (rect.width - 12) * max(0.0, min(1.0, reveal))
    x = rect.left + 6
    half = rect.height / 2 - 7
    while x <= x_end:
        u = (x - rect.left - 6) / max(1, rect.width - 12)
        y = rect.centery - fn(u) * half
        y = max(rect.top + 5, min(rect.bottom - 5, y))
        pts.append((int(x), int(y)))
        x += step
    if len(pts) > 1:
        pygame.draw.lines(surface, color, False, pts, width)
    return pts[-1] if pts else None


def draw_oscilloscope(surface, rect, phase, noisy=False, accent=PHOSPHOR_GREEN):
    draw_scope_grid(surface, rect)
    col = ALERT_RED if noisy else accent

    def fn(u):
        nx = u * 9.5
        y = math.sin(nx + phase) * 0.55
        if noisy:
            y += math.sin(nx * 5.7 - phase * 3.1) * 0.38
        return y

    draw_trace(surface, rect, fn, col, 2, step=4)


def draw_gauge(surface, center, radius, value, label, font_big, font_small, accent, threshold=0.5):
    """Semi-circular needle gauge; value 0..1."""
    cx, cy = center
    # arc segments
    seg = 40
    for i in range(seg):
        a0 = math.pi * (1 - i / seg)
        a1 = math.pi * (1 - (i + 1) / seg)
        t = i / seg
        col = PHOSPHOR_GREEN if t < threshold * 0.8 else (AMBER if t < threshold else ALERT_RED)
        p0 = (cx + math.cos(a0) * radius, cy - math.sin(a0) * radius)
        p1 = (cx + math.cos(a1) * radius, cy - math.sin(a1) * radius)
        pygame.draw.line(surface, col, p0, p1, 8)
    # ticks
    for i in range(11):
        a = math.pi * (1 - i / 10)
        r0, r1 = radius - 16, radius - 6
        pygame.draw.line(surface, TEXT_MUTED, (cx + math.cos(a) * r0, cy - math.sin(a) * r0),
                         (cx + math.cos(a) * r1, cy - math.sin(a) * r1), 2)
    # threshold marker
    at = math.pi * (1 - threshold)
    pygame.draw.line(surface, ALERT_RED, (cx + math.cos(at) * (radius - 22), cy - math.sin(at) * (radius - 22)),
                     (cx + math.cos(at) * (radius + 8), cy - math.sin(at) * (radius + 8)), 2)
    # needle
    v = max(0.0, min(1.0, value))
    an = math.pi * (1 - v)
    tip = (cx + math.cos(an) * (radius - 10), cy - math.sin(an) * (radius - 10))
    pygame.draw.line(surface, TEXT_LIGHT, center, tip, 4)
    pygame.draw.circle(surface, accent, center, 8)
    col = PHOSPHOR_GREEN if v < threshold * 0.8 else (AMBER if v < threshold else ALERT_RED)
    text(surface, f"{int(round(v * 100))}%", font_big, col, (cx, cy + 14), anchor="midtop")
    text(surface, label, font_small, TEXT_MUTED, (cx, cy + 50), anchor="midtop")


def draw_bar(surface, rect, frac, font, label, good=70, warn=35):
    rect = pygame.Rect(rect)
    pygame.draw.rect(surface, (14, 18, 22), rect)
    pct = max(0, min(100, int(round(frac * 100))))
    col = PHOSPHOR_GREEN if pct >= good else (AMBER if pct >= warn else ALERT_RED)
    pygame.draw.rect(surface, col, (rect.x, rect.y, int(rect.width * pct / 100), rect.height))
    for sx in range(rect.x + 10, rect.right, 10):
        pygame.draw.line(surface, (14, 18, 22), (sx, rect.y), (sx, rect.bottom - 1), 1)
    pygame.draw.rect(surface, PANEL_BORDER, rect, 2)
    if label:
        text(surface, f"{label}: {pct}%", font, TEXT_LIGHT, (rect.x, rect.bottom + 6))


# ---------------------------------------------------------------------------
# Rubber stamp (drops in with a squash and a slight tilt)
# ---------------------------------------------------------------------------
_STAMP_FONT = []


def build_stamp_surface(word, color, font, sprite=None):
    """Chunky pixel-ink stamp: drawn small, scaled up 2x with nearest-neighbour, then worn."""
    if sprite is not None:
        return sprite
    if not _STAMP_FONT:
        from .assets import get_font
        _STAMP_FONT.append(get_font(16, bold=True))
    sf = _STAMP_FONT[0]
    lbl = sf.render(word, True, color)
    w = max(96, lbl.get_width() + 22)
    h = 38
    small = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(small, color, (0, 0, w, h), 3)              # outer border
    pygame.draw.rect(small, color, (5, 5, w - 10, h - 10), 1)    # inner border
    small.blit(lbl, lbl.get_rect(center=(w // 2, h // 2)))
    # worn-ink specks (deterministic so the stamp doesn't flicker)
    for i in range(int(w * 0.5)):
        x = (i * 37 + 11) % w
        y = (i * 23 + 5) % h
        pygame.draw.rect(small, (0, 0, 0, 0), (x, y, 1, 1))
    for x in range(8, w - 8, 17):                                 # gaps in the border, like real ink
        pygame.draw.rect(small, (0, 0, 0, 0), (x, 0, 2, 1))
        pygame.draw.rect(small, (0, 0, 0, 0), (x + 6, h - 1, 2, 1))
    return pygame.transform.scale(small, (w * 2, h * 2))


def draw_stamp(surface, stamp_surf, center, age, tilt=-8):
    """age: seconds since stamped."""
    t = min(1.0, age / 0.16)
    scale = 1.7 - 0.7 * (1 - (1 - t) ** 3)
    img = pygame.transform.rotozoom(stamp_surf, tilt, scale)
    if t < 1.0:
        img.set_alpha(int(120 + 135 * t))
    surface.blit(img, img.get_rect(center=center))


# ---------------------------------------------------------------------------
# Tiny schematic symbols for the analog bench (blueprint ink)
# ---------------------------------------------------------------------------
INK = BLUEPRINT_INK


def sym_resistor(s, p0, p1, col=INK):
    (x0, y0), (x1, y1) = p0, p1
    n = 6
    vertical = abs(x1 - x0) < abs(y1 - y0)
    L = (y1 - y0) if vertical else (x1 - x0)
    a = 0.25
    pts = [p0]
    if vertical:
        pts.append((x0, y0 + L * a))
        for i in range(n):
            t = a + (1 - 2 * a) * (i + 0.5) / n
            pts.append((x0 + (7 if i % 2 == 0 else -7), y0 + L * t))
        pts.append((x0, y0 + L * (1 - a)))
    else:
        pts.append((x0 + L * a, y0))
        for i in range(n):
            t = a + (1 - 2 * a) * (i + 0.5) / n
            pts.append((x0 + L * t, y0 + (7 if i % 2 == 0 else -7)))
        pts.append((x0 + L * (1 - a), y0))
    pts.append(p1)
    pygame.draw.lines(s, col, False, pts, 2)


def sym_cap(s, p0, p1, col=INK):
    (x0, y0), (x1, y1) = p0, p1
    my = (y0 + y1) // 2
    pygame.draw.line(s, col, p0, (x0, my - 4), 2)
    pygame.draw.line(s, col, (x0, my + 4), p1, 2)
    pygame.draw.line(s, col, (x0 - 12, my - 4), (x0 + 12, my - 4), 3)
    pygame.draw.line(s, col, (x0 - 12, my + 4), (x0 + 12, my + 4), 3)


def sym_ind(s, p0, p1, col=INK):
    (x0, y0), (x1, y1) = p0, p1
    L = y1 - y0
    pygame.draw.line(s, col, p0, (x0, y0 + L * 0.2), 2)
    n = 4
    seg = L * 0.6 / n
    for i in range(n):
        yy = y0 + L * 0.2 + seg * i
        pygame.draw.arc(s, col, (x0 - 7, yy, 14, seg), -math.pi / 2, math.pi / 2, 2)
    pygame.draw.line(s, col, (x0, y0 + L * 0.8), p1, 2)


def sym_gnd(s, p, col=INK):
    x, y = p
    pygame.draw.line(s, col, (x, y), (x, y + 6), 2)
    for i, w in enumerate((12, 8, 4)):
        pygame.draw.line(s, col, (x - w, y + 6 + i * 4), (x + w, y + 6 + i * 4), 2)


def sym_opamp(s, x, y, col=INK):
    """Triangle with left edge at x, centered on y; returns (inp, inn, out) points."""
    pts = [(x, y - 26), (x, y + 26), (x + 46, y)]
    pygame.draw.polygon(s, col, pts, 2)
    pygame.draw.line(s, col, (x + 5, y - 12), (x + 13, y - 12), 2)
    pygame.draw.line(s, col, (x + 9, y - 16), (x + 9, y - 8), 2)
    pygame.draw.line(s, col, (x + 5, y + 12), (x + 13, y + 12), 2)
    return (x, y - 12), (x, y + 12), (x + 46, y)


def sym_nmos(s, x, y, col=INK):
    """Gate lead enters from the left at (x, y). Returns (gate, drain, source)."""
    pygame.draw.line(s, col, (x, y), (x + 14, y), 2)
    pygame.draw.line(s, col, (x + 14, y - 14), (x + 14, y + 14), 2)
    pygame.draw.line(s, col, (x + 20, y - 16), (x + 20, y + 16), 3)
    pygame.draw.line(s, col, (x + 20, y - 11), (x + 32, y - 11), 2)
    pygame.draw.line(s, col, (x + 20, y + 11), (x + 32, y + 11), 2)
    pygame.draw.line(s, col, (x + 32, y - 11), (x + 32, y - 24), 2)
    pygame.draw.line(s, col, (x + 32, y + 11), (x + 32, y + 24), 2)
    pygame.draw.polygon(s, col, [(x + 26, y + 11), (x + 21, y + 7), (x + 21, y + 15)])
    return (x, y), (x + 32, y - 24), (x + 32, y + 24)


def draw_node_dot(s, p, col=INK):
    pygame.draw.circle(s, col, (int(p[0]), int(p[1])), 3)


def draw_schematic(s, kind, rect, font, accent=COPPER, tick=0):
    rect = pygame.Rect(rect)
    x, y, w, h = rect
    col = INK
    lab = lambda txt, p: text(s, txt, font, accent, p)  # noqa: E731
    if kind == "noninv_amp":
        inp, inn, out = sym_opamp(s, x + 70, y + 64)
        pygame.draw.line(s, col, (x + 14, inp[1]), inp, 2)
        lab("VIN", (x + 6, inp[1] - 18))
        pygame.draw.line(s, col, (out[0], out[1]), (x + w - 14, out[1]), 2)
        lab("OUT", (x + w - 40, out[1] - 18))
        node = (x + 50, inn[1])
        pygame.draw.line(s, col, inn, node, 2)
        pygame.draw.line(s, col, node, (node[0], y + 136), 2)
        fb_y = y + 136
        sym_resistor(s, (node[0], fb_y), (x + w - 30, fb_y))
        pygame.draw.line(s, col, (x + w - 30, fb_y), (x + w - 30, out[1]), 2)
        draw_node_dot(s, (x + w - 30, out[1]))
        draw_node_dot(s, (node[0], fb_y))
        lab("R2 90k", (x + 92, fb_y + 8))
        sym_resistor(s, (node[0], fb_y), (node[0], fb_y + 50))
        sym_gnd(s, (node[0], fb_y + 50))
        lab("R1", (node[0] + 12, fb_y + 18))
        lab("10k", (node[0] + 12, fb_y + 32))
        lab("U1", (x + 82, y + 22))
    elif kind == "cs_stage":
        g, d, src = sym_nmos(s, x + 60, y + 120)
        pygame.draw.line(s, col, (x + 14, g[1]), g, 2)
        lab("IN", (x + 8, g[1] - 20))
        sym_resistor(s, (d[0], y + 22), d)
        lab("RD 5k", (d[0] + 14, y + 52))
        pygame.draw.line(s, col, (d[0] - 20, y + 22), (d[0] + 20, y + 22), 2)
        lab("VDD", (d[0] - 16, y + 4))
        outp = (d[0], d[1] - 6)
        draw_node_dot(s, outp)
        pygame.draw.line(s, col, outp, (x + w - 14, outp[1]), 2)
        lab("OUT", (x + w - 42, outp[1] - 20))
        sym_gnd(s, src)
        if (tick // 20) % 2 == 0:
            lab("Av = ?", (x + 8, y + h - 24))
    elif kind == "rc_lowpass":
        yy = y + 70
        pygame.draw.line(s, col, (x + 14, yy), (x + 40, yy), 2)
        lab("VIN", (x + 8, yy - 22))
        sym_resistor(s, (x + 40, yy), (x + 120, yy))
        lab("R1 1k", (x + 56, yy - 28))
        pygame.draw.line(s, col, (x + 120, yy), (x + w - 14, yy), 2)
        lab("VOUT", (x + w - 50, yy - 22))
        draw_node_dot(s, (x + 140, yy))
        sym_cap(s, (x + 140, yy), (x + 140, yy + 70))
        sym_gnd(s, (x + 140, yy + 70))
        lab("C1", (x + 156, yy + 22))
        lab("100n", (x + 156, yy + 36))
    elif kind == "lna":
        g, d, src = sym_nmos(s, x + 60, y + 116)
        pygame.draw.line(s, col, (x + 14, g[1]), g, 2)
        lab("RF IN", (x + 6, g[1] - 20))
        sym_ind(s, (d[0], y + 22), d)
        lab("LD", (d[0] + 12, y + 46))
        pygame.draw.line(s, col, (d[0] - 20, y + 22), (d[0] + 20, y + 22), 2)
        sym_ind(s, src, (src[0], src[1] + 40))
        lab("LS", (src[0] + 12, src[1] + 10))
        sym_gnd(s, (src[0], src[1] + 40))
        pygame.draw.line(s, col, (d[0], d[1] - 6), (x + w - 14, d[1] - 6), 2)
        draw_node_dot(s, (d[0], d[1] - 6))
        lab("RF OUT", (x + w - 64, d[1] - 26))
        # dashed "estimated parasitic" capacitor
        px = d[0] + 40
        for yy in range(d[1] - 6, d[1] + 40, 8):
            pygame.draw.line(s, AMBER, (px, yy), (px, yy + 4), 2)
        pygame.draw.line(s, AMBER, (px - 10, d[1] + 42), (px + 10, d[1] + 42), 2)
        pygame.draw.line(s, AMBER, (px - 10, d[1] + 48), (px + 10, d[1] + 48), 2)
        lab("Cpar?", (px - 4, d[1] + 54))


# ---------------------------------------------------------------------------
# Shutter transition between scenes
# ---------------------------------------------------------------------------
class Transition:
    def __init__(self):
        self.active = False
        self.t = 0.0
        self.fired = False
        self.callback = None
        self.label = ""
        self.accent = PHOSPHOR_GREEN

    def start(self, callback, label="", accent=PHOSPHOR_GREEN):
        if self.active:
            return
        self.active = True
        self.t = 0.0
        self.fired = False
        self.callback = callback
        self.label = label
        self.accent = accent

    def update(self, dt):
        if not self.active:
            return
        self.t += dt
        if not self.fired and self.t >= TRANSITION_HALF:
            self.fired = True
            if self.callback:
                self.callback()
        if self.t >= TRANSITION_HALF * 2.3:
            self.active = False

    def coverage(self):
        h = TRANSITION_HALF
        if self.t < h:
            c = self.t / h
        elif self.t < h * 1.3:
            c = 1.0
        else:
            c = 1.0 - (self.t - h * 1.3) / h
        c = max(0.0, min(1.0, c))
        return 1 - (1 - c) ** 2

    def draw(self, surface, font):
        if not self.active:
            return
        c = self.coverage()
        half = int((HEIGHT / 2) * c) + 1
        pygame.draw.rect(surface, BG_DARK, (0, 0, WIDTH, half))
        pygame.draw.rect(surface, BG_DARK, (0, HEIGHT - half, WIDTH, half))
        pygame.draw.line(surface, self.accent, (0, half), (WIDTH, half), 3)
        pygame.draw.line(surface, self.accent, (0, HEIGHT - half), (WIDTH, HEIGHT - half), 3)
        # hazard ticks on the shutter edges
        for x in range(0, WIDTH, 40):
            pygame.draw.line(surface, AMBER, (x, half - 8), (x + 16, half - 8), 4)
            pygame.draw.line(surface, AMBER, (x + 20, HEIGHT - half + 8), (x + 36, HEIGHT - half + 8), 4)
        if c > 0.85 and self.label:
            text(surface, self.label, font, self.accent, (WIDTH // 2, HEIGHT // 2), anchor="center")


def backdrop(g, s, key, veil=110):
    """Full-screen background image (if present) under a dark veil. Returns True if drawn."""
    spr = g.sprites.get(key)
    if spr is None:
        return False
    s.blit(spr, (0, 0))
    if veil:
        v = pygame.Surface((s.get_width(), s.get_height()), pygame.SRCALPHA)
        v.fill((0, 0, 0, veil))
        s.blit(v, (0, 0))
    return True
