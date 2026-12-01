"""Tiny flat-shaded 3D renderer (pure pygame, pygbag-safe) + the four inspection models.

Models are built from boxes and prisms. Each model exposes named ANCHORS (a 3D point, an outward
normal, and a label); a ticket's hunt points at one of them as the hidden fault."""
import math
import pygame

LIGHT = (-0.35, 0.8, 0.5)
_ll = math.sqrt(sum(c * c for c in LIGHT))
LIGHT = tuple(c / _ll for c in LIGHT)


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _norm(v):
    m = math.sqrt(_dot(v, v)) or 1.0
    return (v[0] / m, v[1] / m, v[2] / m)


class Mesh:
    def __init__(self, name):
        self.name = name
        self.faces = []    # (points, color, outward_normal, tag, layer)
        self.lines = []    # (p0, p1, color, width, tag)
        self.anchors = {}  # name -> (pos, normal, label)

    def _face(self, pts, color, center, tag, layer=1):
        n = _norm(_cross(_sub(pts[1], pts[0]), _sub(pts[2], pts[0])))
        fc = tuple(sum(p[i] for p in pts) / len(pts) for i in range(3))
        if _dot(n, _sub(fc, center)) < 0:
            n = (-n[0], -n[1], -n[2])
        self.faces.append((pts, color, n, tag, layer))

    def box(self, cx, cy, cz, w, h, d, color, tag=None, layer=1):
        x0, x1 = cx - w / 2, cx + w / 2
        y0, y1 = cy - h / 2, cy + h / 2
        z0, z1 = cz - d / 2, cz + d / 2
        c = (cx, cy, cz)
        for pts in (
            [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],   # top
            [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],   # bottom
            [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],   # front
            [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)],   # back
            [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)],   # left
            [(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)],   # right
        ):
            self._face(pts, color, c, tag, layer)

    def prism(self, cx, cy, cz, r, h, color, sides=8, tag=None, layer=1):
        y0, y1 = cy - h / 2, cy + h / 2
        ring = [(cx + r * math.cos(2 * math.pi * i / sides), cz + r * math.sin(2 * math.pi * i / sides))
                for i in range(sides)]
        c = (cx, cy, cz)
        for i in range(sides):
            (ax, az), (bx, bz) = ring[i], ring[(i + 1) % sides]
            self._face([(ax, y0, az), (bx, y0, bz), (bx, y1, bz), (ax, y1, az)], color, c, tag, layer)
        self._face([(x, y1, z) for x, z in ring], color, c, tag, layer)
        self._face([(x, y0, z) for x, z in ring], color, c, tag, layer)

    def line(self, p0, p1, color, width=2, tag=None):
        self.lines.append((p0, p1, color, width, tag))

    def anchor(self, name, pos, normal, label):
        self.anchors[name] = (pos, _norm(normal), label)


class Camera:
    def __init__(self):
        self.yaw = 0.6
        self.pitch = 0.62
        self.zoom = 1.0
        self.dist = 520.0
        self.focal = 1050.0

    def xform(self, p):
        x, y, z = p
        cy, sy = math.cos(self.yaw), math.sin(self.yaw)
        x, z = x * cy + z * sy, -x * sy + z * cy
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        y, z = y * cp - z * sp, y * sp + z * cp
        return (x, y, z)

    def rot_dir(self, v):
        return self.xform(v)

    def project(self, p, center):
        x, y, z = self.xform(p)
        d = max(60.0, self.dist - z)
        k = self.focal * self.zoom / d
        return (center[0] + x * k, center[1] - y * k), z


def render(surf, mesh, cam, center, xray=False, defect=None, pulse=0.0, hide_tags=()):
    """Draw mesh; returns {anchor_name: (screen_xy, facing)}."""
    items = []
    for pts, color, n, tag, layer in mesh.faces:
        if tag in hide_tags:
            continue
        rn = cam.rot_dir(n)
        if rn[2] <= 0.02:
            continue
        proj = []
        zs = 0.0
        for p in pts:
            sp, z = cam.project(p, center)
            proj.append(sp)
            zs += z
        items.append((layer, zs / len(pts), proj, color, rn, tag))
    items.sort(key=lambda it: (it[0], it[1]))
    for _, _, proj, color, rn, tag in items:
        if xray:
            hot = defect is not None and tag == defect
            fill = (90, 20, 26) if hot else (8, 40, 44)
            edge = (255, 90, 90) if hot else (70, 220, 230)
            pygame.draw.polygon(surf, fill, proj)
            pygame.draw.polygon(surf, edge, proj, 1)
        else:
            lam = max(0.0, _dot(rn, (LIGHT[0], LIGHT[1], abs(LIGHT[2]))))
            k = 0.42 + 0.62 * lam
            c = tuple(max(0, min(255, int(v * k))) for v in color)
            pygame.draw.polygon(surf, c, proj)
            pygame.draw.polygon(surf, tuple(int(v * 0.45) for v in color), proj, 1)
    for p0, p1, color, width, tag in mesh.lines:
        a, _ = cam.project(p0, center)
        b, _ = cam.project(p1, center)
        if xray:
            hot = defect is not None and tag == defect
            color = (255, 90, 90) if hot else (70, 220, 230)
            width = width + (2 if hot else 0)
        pygame.draw.line(surf, color, a, b, max(1, int(width * cam.zoom)))
    out = {}
    for name, (pos, n, label) in mesh.anchors.items():
        sp, _ = cam.project(pos, center)
        facing = cam.rot_dir(n)[2] > -0.15
        out[name] = (sp, facing)
        if xray and name == defect and facing:
            r = int(10 + 6 * pulse)
            pygame.draw.circle(surf, (255, 80, 80), (int(sp[0]), int(sp[1])), r, 3)
            pygame.draw.circle(surf, (255, 200, 120), (int(sp[0]), int(sp[1])), 4)
    return out


# ---------------------------------------------------------------------------
# Models (built once, cached). Fault anchors share their tag with the faces/lines
# that should glow red under the X-ray lens.
# ---------------------------------------------------------------------------
def build_chip():
    m = Mesh("CHIP PACKAGE + DIE")
    m.box(0, -6, 0, 170, 12, 170, (44, 48, 56), layer=0)
    for i in range(7):
        o = -72 + i * 24
        for (x, z, w, d) in ((o, 92, 9, 16), (o, -92, 9, 16), (92, o, 16, 9), (-92, o, 16, 9)):
            m.box(x, -9, z, w, 4, d, (170, 176, 184), layer=0)
    m.box(0, 3, 0, 112, 6, 112, (34, 96, 108))
    palette = [(60, 170, 110), (210, 160, 60), (80, 130, 190), (150, 110, 190)]
    heights = [10, 6, 14, 8, 12, 7, 9, 13, 6, 11, 8, 10, 14, 7, 9, 12]
    tags = {(2, 1): "mixed_block", (0, 3): "enable_gate"}
    k = 0
    for gi, gx in enumerate((-39, -13, 13, 39)):
        for gj, gz in enumerate((-39, -13, 13, 39)):
            h = heights[k]
            tag = tags.get((gi, gj))
            m.box(gx, 6 + h / 2, gz, 20, h, 20, palette[(gi + gj) % 4], tag=tag, layer=2)
            if tag:
                labels = {"mixed_block": "MUX + COUNTER merged in one block (no real clock)",
                          "enable_gate": "Enable gate wired for the wrong polarity"}
                m.anchor(tag, (gx, 6 + h, gz), (0, 1, 0), labels[tag])
            k += 1
    for x in (-52, 52):
        m.line((x, 6.5, -52), (x, 6.5, 52), (230, 200, 120), 1)
    return m


def build_board():
    m = Mesh("CIRCUIT BOARD")
    m.box(0, 0, 0, 230, 6, 160, (28, 92, 54), layer=0)
    for z in (-60, -20, 20, 60):
        m.line((-105, 3.3, z), (105, 3.3, z), (200, 150, 70), 1)
    m.box(-60, 9, -25, 44, 12, 26, (26, 26, 30))                       # op-amp DIP
    for i in range(4):
        for z in (-40, -10):
            m.box(-75 + i * 10, 4, z, 4, 4, 5, (180, 180, 186))
    for i, (x, z) in enumerate(((-10, -45), (-10, -20), (-10, 5))):
        m.box(x, 6, z, 30, 7, 9, (206, 176, 126))                      # resistors
        m.box(x - 6, 6.2, z, 3, 7.4, 9.4, (180, 60, 50))
        m.box(x + 4, 6.2, z, 3, 7.4, 9.4, (60, 60, 160))
    m.prism(-70, 12, 40, 8, 18, (60, 96, 190))                         # capacitors
    m.prism(-45, 10, 45, 6, 14, (60, 96, 190))
    m.prism(35, 10, 35, 8, 16, (30, 30, 34), tag="transistor")         # transistor can
    m.anchor("transistor", (35, 18, 35), (0, 1, 0), "Transistor stage: output actually flips (inverting)")
    m.prism(65, 8, -45, 9, 10, (200, 120, 60))                         # inductors
    m.prism(90, 8, -45, 9, 10, (200, 120, 60))
    m.box(78, 5, 10, 46, 4, 44, (120, 110, 60), tag="rf_core")         # un-drawn layout zone
    m.anchor("rf_core", (78, 7, 10), (0, 1, 0), "RF core: layout not drawn yet -- only a GNN estimate")
    return m


def build_wafer():
    m = Mesh("SILICON WAFER")
    m.prism(0, -3, 0, 112, 4, (40, 70, 84), sides=24, layer=0)
    special = {(2, -3): "ip_die", (-4, 1): "bad_die"}
    for i in range(-7, 8):
        for j in range(-7, 8):
            x, z = i * 14, j * 14
            if x * x + z * z > 100 * 100:
                continue
            tag = special.get((i, j))
            col = (54, 128, 148) if (i + j) % 2 else (60, 140, 160)
            m.box(x, 1, z, 12, 4, 12, col, tag=tag)
    m.anchor("ip_die", (28, 3, -42), (0, 1, 0), "This die holds memorized proprietary RTL ('ACME SECURE IP')")
    m.anchor("bad_die", (-56, 3, 14), (0, 1, 0), "Failing die: scan chain FAIL -> route to fault diagnosis")
    return m


def build_grid():
    m = Mesh("REGION 7 GRID")
    m.box(0, -3, 0, 250, 6, 190, (34, 44, 38), layer=0)
    towers = {"B1": (-90, -50), "B2": (-10, -60), "B3": (85, -50), "B4": (-70, 55), "B5": (60, 55)}
    for name, (x, z) in towers.items():
        tag = {"B4": "bus4"}.get(name)
        m.box(x, 30, z, 6, 60, 6, (150, 160, 176), tag=tag)
        m.box(x, 58, z, 34, 3, 4, (150, 160, 176), tag=tag)
    tops = {k: (x, 58, z) for k, (x, z) in towers.items()}
    for (a, b, tag) in (("B1", "B2", None), ("B2", "B3", None), ("B1", "B4", None), ("B4", "B5", None),
                        ("B3", "B5", None), ("B2", "B5", "line7")):
        col = (120, 172, 255) if tag is None else (150, 190, 255)
        m.line(tops[a], tops[b], col, 2, tag=tag)
    m.box(-10, 8, -30, 26, 16, 20, (110, 116, 126), tag="bus2")        # substation at B2
    m.prism(-16, 20, -30, 4, 8, (180, 180, 190), tag="bus2")
    m.prism(-4, 20, -30, 4, 8, (180, 180, 190), tag="bus2")
    m.prism(85, 10, -20, 10, 20, (180, 140, 60), tag="t3")               # transformer T3
    m.anchor("bus4", (-70, 62, 55), (0, 1, 0.3), "Bus 4: never-seen oscillation (open-set event)")
    m.anchor("bus2", (-10, 25, -30), (0, 1, 0), "Bus 2: odd swing the old rulebook calls 'normal'")
    m.anchor("t3", (85, 21, -20), (0, 1, 0), "Transformer T3: oil temperature trending up")
    mid = tuple((tops["B2"][i] + tops["B5"][i]) / 2 for i in range(3))
    m.anchor("line7", mid, (0, 1, 0.3), "Line 7: 620 MW ordered on a 400 MW line")
    return m


_MODELS = {}


def get_model(name):
    if name not in _MODELS:
        _MODELS[name] = {"chip": build_chip, "board": build_board, "wafer": build_wafer, "grid": build_grid}[name]()
    return _MODELS[name]


def make_lens(src, center, radius):
    """Cut a circular X-ray lens out of `src` (an xray render the same size as the viewport)."""
    size = radius * 2
    lens = pygame.Surface((size, size), pygame.SRCALPHA)
    lens.blit(src, (0, 0), pygame.Rect(center[0] - radius, center[1] - radius, size, size))
    pygame.draw.circle(lens, (0, 0, 0, 0), (radius, radius), int(radius * 1.5), int(radius * 0.5) + 1)
    return lens
