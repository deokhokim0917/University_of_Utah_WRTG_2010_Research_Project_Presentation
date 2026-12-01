"""Story screens: opening credits, the prologue cutscene, the three endings, the end-credits roll,
and the MASTER FILE paper reader (Deokho Kim's full research paper)."""
import math
import pygame

from .config import (
    WIDTH, HEIGHT, PHOSPHOR_GREEN, AMBER, ALERT_RED, TEXT_LIGHT, TEXT_MUTED, LAB_CYAN, PANEL_BORDER,
    INK_DARK, INK_MUTED, VERSION,
)
from .ui import R, draw_panel, draw_wrapped, text, draw_button, wrap_lines
from .characters import CAST, draw_portrait
from . import data as D
from . import paper as P

UTAH_RED = (226, 72, 72)


def shade(s, alpha, rect=None):
    """Black veil over the screen (or a rect); alpha 0..255."""
    alpha = max(0, min(255, int(alpha)))
    if alpha <= 0:
        return
    rect = R(rect) if rect else R(0, 0, WIDTH, HEIGHT)
    veil = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    veil.fill((0, 0, 0, alpha))
    s.blit(veil, rect.topleft)


def wrap_indent(txt, font, width, first=0, rest=0):
    """Word wrap with separate first-line / continuation indents. Returns [(indent, line), ...]."""
    out = []
    line, indent = "", first
    for word in txt.split(" "):
        test = (line + " " + word).strip()
        if font.size(test)[0] <= width - indent:
            line = test
        else:
            if line:
                out.append((indent, line))
            line, indent = word, rest
    if line:
        out.append((indent, line))
    return out


def camera(s, img, t, zoom=(1.0, 1.08), pan=(-1.0, 1.0)):
    """Slow camera move over an oversize image: t in 0..1 zooms from zoom[0] to zoom[1] and drifts
    horizontally from pan[0] to pan[1] (fractions of the spare width)."""
    t = max(0.0, min(1.0, t))
    z = zoom[0] + (zoom[1] - zoom[0]) * t
    iw, ih = img.get_size()
    # at z = 1.0 the whole oversize image is shown; larger z crops tighter
    sw, sh = int(iw / z), int(ih / z)
    sw, sh = min(iw, max(WIDTH // 2, sw)), min(ih, max(HEIGHT // 2, sh))
    px = pan[0] + (pan[1] - pan[0]) * t
    x = int((iw - sw) / 2 * (1 + px))
    y = (ih - sh) // 2
    view = img.subsurface((max(0, min(iw - sw, x)), y, sw, sh))
    s.blit(pygame.transform.scale(view, (WIDTH, HEIGHT)), (0, 0))


def ground_symbol(s, x, y, col, scale=1.0, width=4):
    pygame.draw.line(s, col, (x, y), (x, y + int(26 * scale)), width)
    for i, w in enumerate((26, 17, 8)):
        yy = y + int((26 + i * 9) * scale)
        pygame.draw.line(s, col, (x - int(w * scale), yy), (x + int(w * scale), yy), width)


# ---------------------------------------------------------------------------
class OpeningCredits:
    """Studio-style title cards before the main menu. Any key skips."""
    CARD_T = 3.2
    LOGO_T = 5.0
    CARDS = [
        [("Deokho Kim", "huge", TEXT_LIGHT), ("presents", "body", TEXT_MUTED)],
        [("A research project for", "small", TEXT_MUTED), ("WRTG 2010-306: Intermediate Writing", "h2", AMBER),
         ("Instructor: Dr. Segal  //  Fall 2026", "body", TEXT_LIGHT)],
        [("University of Utah", "title", TEXT_LIGHT), ("Department of Electrical & Computer Engineering", "h2", UTAH_RED)],
        [("Built with Python + pygame-ce", "h2", LAB_CYAN), ("Development assisted by Claude (AI)", "body", TEXT_LIGHT)],
    ]

    def __init__(self, g):
        self.g = g
        self.age = 0.0
        self.card = -1
        self.done = False

    def skip(self):
        if self.done:
            return
        self.done = True
        g = self.g

        def go():
            g.scene = "MENU"
        g.goto(go, "", PHOSPHOR_GREEN)

    def handle_key(self, key):
        self.skip()

    def handle_click(self, pos):
        self.skip()

    def update(self, dt):
        self.age += dt
        n = len(self.CARDS)
        card = min(n, int(self.age / self.CARD_T))
        if card != self.card:
            self.card = card
            self.g.sfx.play("chime" if card < n else "whoosh")
        logo_age = self.age - n * self.CARD_T
        if logo_age >= 1.0 and logo_age - dt < 1.0:
            self.g.sfx.play("boot")
        if logo_age >= self.LOGO_T:
            self.skip()

    def draw(self, s):
        g = self.g
        f = g.fonts
        s.fill((6, 8, 10))
        n = len(self.CARDS)
        if self.card < n:
            t = self.age - self.card * self.CARD_T
            bg = g.sprites.get(f"intro_{self.card + 1}")
            if bg:
                camera(s, bg, t / self.CARD_T, zoom=(1.0, 1.07), pan=((-0.6, 0.6), (0.5, -0.5))[self.card % 2])
                shade(s, 150)
            lines = self.CARDS[self.card]
            heights = [getattr(f, k).get_linesize() + 10 for _, k, _ in lines]
            y = HEIGHT // 2 - sum(heights) // 2
            if bg:
                band = R(0, y - 26, WIDTH, sum(heights) + 42)
                for i, alpha in enumerate((40, 70, 100)):
                    shade(s, alpha, band.inflate(0, -i * 14))
            for (txt, k, col), h in zip(lines, heights):
                font = getattr(f, k)
                text(s, txt, font, (0, 0, 0), (WIDTH // 2 + 2, y + 3), anchor="midtop")
                text(s, txt, font, col, (WIDTH // 2, y), anchor="midtop")
                y += h
            fade = min(1.0, t / 0.6, max(0.0, (self.CARD_T - t) / 0.6))
            shade(s, 255 * (1 - fade))
        else:
            self.draw_logo(s, self.age - n * self.CARD_T)
            return
        text(s, "press any key to skip", f.tiny, (70, 80, 88), (WIDTH - 24, HEIGHT - 28), anchor="topright")

    def draw_logo(self, s, t):
        g = self.g
        f = g.fonts
        logo = g.sprites.get("logo_grounded")
        cy = 250
        if logo:
            r = logo.get_rect(center=(WIDTH // 2, cy))
            s.blit(logo, r)
            gx, gy = r.x + int(r.width * 0.905), r.y + int(r.height * 0.71)
        else:
            text(s, "GROUNDED", f.mega, PHOSPHOR_GREEN, (WIDTH // 2, cy - 40), anchor="midtop")
            gx = WIDTH // 2 + f.mega.size("GROUNDED")[0] // 2 + 30
            ground_symbol(s, gx, cy - 30, AMBER)
            gy = cy + 22
        # a green wire runs in from the left edge and "connects" to the ground symbol
        k = min(1.0, t / 0.9)
        wy = cy + 110
        pygame.draw.line(s, PHOSPHOR_GREEN, (0, wy), (int(gx * k), wy), 3)
        if k >= 1.0:
            pygame.draw.line(s, PHOSPHOR_GREEN, (gx, gy), (gx, wy), 3)
            pygame.draw.circle(s, PHOSPHOR_GREEN, (gx, wy), 5)
        if t >= 1.0:
            boot = min(1.0, (t - 1.0) / 0.5)
            size = int(150 * boot)
            if size > 4:
                draw_portrait(s, g.sprites, "chip_grounded", (WIDTH // 2 - size // 2, 420 + (150 - size) // 2,
                                                              size, size), g.tick, "happy", border=PHOSPHOR_GREEN)
            if t >= 1.6:
                msg = "CHIP v2.0: ONLINE. GROUNDED."
                n = min(len(msg), int((t - 1.6) * 30))
                text(s, msg[:n], f.small, PHOSPHOR_GREEN, (WIDTH // 2, 588), anchor="midtop")
        if t >= 2.6 and (g.tick // 30) % 2 == 0:
            text(s, "PRESS ANY KEY", f.h2, AMBER, (WIDTH // 2, 640), anchor="midtop")
        shade(s, 255 * max(0.0, 1 - t / 0.6))


# ---------------------------------------------------------------------------
PROLOGUE = [
    ("prologue_1", None, "2026. AI copilots now design chips, circuits, and power grids faster than any engineer "
                         "can read them."),
    ("prologue_2", None, "They are fast. They are confident. And sometimes, they are wrong."),
    ("prologue_3", None, "One Friday, an unchecked AI design reached the factory. One wrong bit. An entire batch "
                         "of chips, scrapped."),
    ("prologue_4", None, "Silicon can't be patched. So the factory created a new job: a human desk between the "
                         "machines and the factory."),
    ("prologue_5", None, "You were the engineering student who found that wrong bit, one day too late."),
    ("prologue_6", "prof", "Machines can write. Someone has to read carefully. Welcome to the desk, Inspector."),
]


class Prologue:
    """Six-panel cutscene: how a nameless engineering student ended up at the inspection desk."""
    CPS = 38.0
    HOLD = 4.0

    def __init__(self, g):
        self.g = g
        self.reset()

    def reset(self):
        self.i = 0
        self.age = 0.0
        self.done = False
        self.started = False

    def typed(self):
        return int(max(0.0, self.age - 0.6) * self.CPS)

    def typing_done(self):
        return self.typed() >= len(PROLOGUE[self.i][2])

    def skip(self):
        if self.done:
            return
        self.done = True
        self.g.sfx.play("click")
        self.g.after_prologue()

    def advance(self):
        if not self.typing_done():
            self.age = 0.6 + len(PROLOGUE[self.i][2]) / self.CPS
            return
        if self.i + 1 < len(PROLOGUE):
            self.i += 1
            self.age = 0.0
            self.on_panel()
        else:
            self.skip()

    def on_panel(self):
        sfx = self.g.sfx
        sfx.play({2: "alarm", 5: "chime"}.get(self.i, "whoosh"))
        if self.i == 2:
            sfx.play("thunk")

    def handle_key(self, key):
        if key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_RIGHT):
            self.advance()
        elif key == pygame.K_BACKSPACE:
            self.skip()

    def handle_click(self, pos):
        self.advance()

    def update(self, dt):
        if not self.started:
            self.started = True
            self.on_panel()
        who = PROLOGUE[self.i][1]
        before = self.typed()
        self.age += dt
        if who and self.typed() != before and self.typed() % 3 == 0 and not self.typing_done():
            self.g.sfx.blip(who)
        if self.typing_done() and self.age > 0.6 + len(PROLOGUE[self.i][2]) / self.CPS + self.HOLD and not self.done:
            self.advance()

    def draw(self, s):
        g = self.g
        f = g.fonts
        key, who, caption = PROLOGUE[self.i]
        spr = g.sprites.get(key)
        if spr:
            s.blit(spr, (0, 0))
        else:
            s.fill((12, 14, 18))
            text(s, f"[ {key}.png ]", f.small, (60, 66, 74), (WIDTH // 2, 260), anchor="midtop")
        if self.i == 2 and (g.tick // 10) % 2 == 0 and self.age < 2.0:
            veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            veil.fill((200, 20, 20, 50))
            s.blit(veil, (0, 0))
        if self.i == 5 and self.age < 1.0:
            # the desk lamp flickers on
            flick = (0.0, 0.85, 0.2, 0.7, 0.0, 0.4)[min(5, int(self.age / 0.17))]
            shade(s, 200 * flick)
        # letterbox caption bar
        bar = R(0, 560, WIDTH, 160)
        shade(s, 215, bar)
        pygame.draw.line(s, PANEL_BORDER, (0, bar.y), (WIDTH, bar.y), 2)
        x = 80
        if who:
            draw_portrait(s, g.sprites, who, (40, bar.y + 18, 92, 92), g.tick, "proud",
                          talking=not self.typing_done(), border=AMBER)
            text(s, CAST[who]["name"] + ":", f.small, AMBER, (152, bar.y + 18))
            x = 152
        n = self.typed()
        col = TEXT_LIGHT if not who else (250, 236, 210)
        draw_wrapped(s, caption[:n], f.h2, col, (x, bar.y + (44 if who else 30), WIDTH - x - 80, 100), line_spacing=8)
        text(s, f"{self.i + 1}/{len(PROLOGUE)}", f.tiny, TEXT_MUTED, (WIDTH - 30, bar.y + 14), anchor="topright")
        text(s, "[ENTER] next    [ESC] skip story", f.tiny, TEXT_MUTED, (WIDTH - 30, HEIGHT - 26), anchor="topright")
        shade(s, 255 * max(0.0, 1 - self.age / 0.5))


# ---------------------------------------------------------------------------
ENDINGS_STORY = {
    "CLEARED": ("ending_good", "ENDING: GROUNDED", "proud", PHOSPHOR_GREEN,
                "You read every line like it mattered, because it did. The chips shipped, the grid held, and the "
                "fab is promoting you to Lead Verification Inspector. This badge is yours."),
    "CONDITIONAL": ("credits_bg", "ENDING: REWORK", "concerned", AMBER,
                    "The chips will ship, but a few of them will come back. Close is not the same as verified. "
                    "Tomorrow, read every line twice."),
    "HELD": ("ending_bad", "ENDING: SCRAPPED", "concerned", ALERT_RED,
             "Too many unchecked drafts reached the fab. The AI was fast, but the checks were missing. "
             "That is exactly the risk the research warns about."),
}


class Ending:
    """The morning after Day 4: one of three endings, based on the clearance result."""

    def __init__(self, g):
        self.g = g
        self.kind = "CLEARED"
        self.age = 0.0
        self.badge_shown = False

    def open(self, kind):
        self.kind = kind
        self.age = 0.0
        self.badge_shown = False

    def line(self):
        return ENDINGS_STORY[self.kind][4]

    def typed(self):
        return int(max(0.0, self.age - 1.0) * self.g.text_speed())

    def typing_done(self):
        return self.typed() >= len(self.line())

    def advance(self):
        if not self.typing_done():
            self.age = 1.0 + len(self.line()) / self.g.text_speed() + 0.01
            return
        g = self.g
        g.sfx.play("click")
        g.goto(g.open_report, "COMPILING CLEARANCE REPORT", PHOSPHOR_GREEN)

    def handle_key(self, key):
        if key in (pygame.K_RETURN, pygame.K_SPACE):
            self.advance()

    def handle_click(self, pos):
        self.advance()

    def update(self, dt):
        before = self.typed()
        self.age += dt
        if self.typed() != before and self.typed() % 3 == 0 and not self.typing_done():
            self.g.sfx.blip("prof")
        if self.kind == "CLEARED" and self.typing_done() and not self.badge_shown:
            self.badge_shown = True
            self.badge_age = 0.0
            self.g.sfx.play("jingle")

    def draw(self, s):
        g = self.g
        f = g.fonts
        key, title, mood, col, said = ENDINGS_STORY[self.kind]
        spr = g.sprites.get(key)
        if spr:
            s.blit(spr, (0, 0))
        else:
            s.fill((14, 16, 20))
        banner = R(0, 66, WIDTH, 52)
        shade(s, 170, banner)
        text(s, title, f.title, col, (WIDTH // 2, banner.centery), anchor="center")
        box = R(90, 520, 1100, 172)
        shade(s, 225, box)
        pygame.draw.rect(s, col, box, 3, border_radius=4)
        draw_portrait(s, g.sprites, "prof", (box.x + 18, box.y + 18, 136, 136), g.tick, mood,
                      talking=not self.typing_done(), border=col)
        text(s, CAST["prof"]["name"] + ":", f.h2, AMBER, (box.x + 174, box.y + 16))
        draw_wrapped(s, said[:self.typed()], f.body, TEXT_LIGHT, (box.x + 174, box.y + 52, box.width - 200, 100),
                     line_spacing=5)
        if self.typing_done():
            text(s, "[ENTER] see your clearance report", f.tiny, TEXT_MUTED, (box.right - 16, box.bottom - 22),
                 anchor="topright")
        if self.badge_shown:
            self.draw_badge(s)
        shade(s, 255 * max(0.0, 1 - self.age / 0.6))

    def draw_badge(self, s):
        g = self.g
        f = g.fonts
        t = min(1.0, (self.age - (1.0 + len(self.line()) / g.text_speed())) / 0.4)
        badge = g.sprites.get("inspector_badge_big")
        cx, cy = 1118, 346 + int((1 - t) * 60)
        panel = R(0, 0, 236, 290)
        panel.center = (cx, cy + 22)
        shade(s, 190, panel)
        pygame.draw.rect(s, PHOSPHOR_GREEN, panel, 2, border_radius=4)
        if badge:
            r = badge.get_rect(center=(cx, cy))
            s.blit(badge, r)
            # personalize the blank badge: a nameless silhouette and the new title
            ph = R(r.x + int(r.width * 0.53), r.y + int(r.height * 0.40), int(r.width * 0.28), int(r.height * 0.27))
            pygame.draw.circle(s, (120, 116, 106), (ph.centerx, ph.y + ph.height // 3), max(3, ph.width // 5))
            pygame.draw.rect(s, (120, 116, 106), (ph.x + ph.width // 5, ph.y + int(ph.height * 0.62),
                                                   ph.width * 3 // 5, ph.height // 3), border_radius=4)
        else:
            r = R(0, 0, 110, 80)
            r.center = (cx, cy)
            draw_panel(s, r, bg=(24, 30, 36), border=PHOSPHOR_GREEN)
            ground_symbol(s, r.x + 30, r.y + 14, AMBER, 0.8, 3)
            text(s, "LEAD INSPECTOR", f.tiny, TEXT_LIGHT, (r.centerx, r.bottom - 16), anchor="center")
        text(s, "BADGE EARNED", f.small, PHOSPHOR_GREEN, (cx, panel.bottom - 48), anchor="midtop")
        text(s, "Lead Verification Inspector", f.tiny, TEXT_LIGHT, (cx, panel.bottom - 26), anchor="midtop")


# ---------------------------------------------------------------------------
class EndCredits:
    """Scrolling credits over the sunrise desk. ENTER speeds up; ESC returns to the main menu."""
    SPEED = 46.0

    def __init__(self, g):
        self.g = g
        self.lines = None
        self.reset()

    def reset(self):
        self.age = 0.0
        self.fast = False
        self.scroll = 0.0
        self.leaving = False

    def build(self):
        f = self.g.fonts
        L = []

        def add(txt, font, col=TEXT_LIGHT, gap=6):
            for ln in wrap_lines(txt, font, 560):
                L.append((ln, font, col, font.get_linesize() + gap))

        def space(h=26):
            L.append(("", f.small, TEXT_LIGHT, h))

        add("GROUNDED", f.mega, PHOSPHOR_GREEN)
        add("An AI Verification Desk", f.h2, AMBER)
        space(60)
        add("A GAME BY", f.small, TEXT_MUTED)
        add("Deokho Kim", f.title, TEXT_LIGHT)
        space()
        add("DESIGN, WRITING & RESEARCH", f.small, TEXT_MUTED)
        add("Deokho Kim", f.h2, TEXT_LIGHT)
        space()
        add("BASED ON THE RESEARCH PAPER", f.small, TEXT_MUTED)
        add('"' + P.PAPER_TITLE + '"', f.body, TEXT_LIGHT)
        space()
        add("WRTG 2010-306: INTERMEDIATE WRITING", f.small, TEXT_MUTED)
        add("Instructor: Dr. Segal", f.h2, TEXT_LIGHT)
        add("Fall 2026", f.body, TEXT_LIGHT)
        space()
        add("University of Utah", f.h2, TEXT_LIGHT)
        add("Department of Electrical & Computer Engineering", f.body, UTAH_RED)
        space(50)
        add("THE CAST", f.small, TEXT_MUTED)
        for cid, c in CAST.items():
            if cid == "chip_grounded":
                continue
            add(f"{c['name']}  -  {c['role']}", f.small, TEXT_LIGHT, 4)
        add("Dr. Segal appears as herself, with her permission.", f.tiny, AMBER)
        space(50)
        add(f"THE {len(D.EVIDENCE)} SOURCES", f.small, TEXT_MUTED)
        for _k, name, tag, *_rest in D.EVIDENCE:
            add(f"{name}  {tag}", f.small, TEXT_LIGHT, 4)
        add("Full APA 7 references: press [R] anytime.", f.tiny, TEXT_MUTED)
        space(50)
        add("BUILT WITH", f.small, TEXT_MUTED)
        add("Python + pygame-ce", f.h2, LAB_CYAN)
        add("Every sound and song is synthesized in code.", f.small, TEXT_LIGHT)
        add("Pixel art generated with AI image tools, art-directed by Deokho Kim.", f.small, TEXT_LIGHT)
        space()
        add("DEVELOPMENT ASSISTED BY", f.small, TEXT_MUTED)
        add("Claude (AI)", f.h2, TEXT_LIGHT)
        add("...which is fitting for a game about checking an AI's work.", f.tiny, TEXT_MUTED)
        space(80)
        add("AI drafts. Engineers decide.", f.title, PHOSPHOR_GREEN)
        space(30)
        add("THANK YOU FOR PLAYING", f.h2, AMBER)
        add(f"GROUNDED {VERSION}  //  December 2026", f.tiny, TEXT_MUTED)
        self.lines = L
        self.total = sum(h for *_x, h in L)

    def finished(self):
        return self.lines is not None and self.scroll >= self.total + HEIGHT // 2 - 60

    def skip(self):
        if not self.leaving:
            self.leaving = True
            self.g.sfx.play("click")
            self.g.to_main_menu()

    def handle_key(self, key):
        if key in (pygame.K_RETURN, pygame.K_SPACE):
            if self.finished():
                self.skip()
            else:
                self.fast = not self.fast
                self.g.sfx.play("click")

    def handle_click(self, pos):
        self.handle_key(pygame.K_RETURN)

    def update(self, dt):
        self.age += dt
        if self.lines is not None and not self.finished():
            self.scroll += dt * self.SPEED * (5 if self.fast else 1)

    def draw(self, s):
        g = self.g
        f = g.fonts
        if self.lines is None:
            self.build()
        bg = g.sprites.get("credits_bg")
        if bg:
            s.blit(bg, (0, 0))
        else:
            s.fill((10, 12, 16))
        shade(s, 120, (0, 0, 680, HEIGHT))
        cx = 340
        y = HEIGHT - int(self.scroll)
        for ln, font, col, h in self.lines:
            if -60 < y < HEIGHT + 10 and ln:
                text(s, ln, font, col, (cx, y), anchor="midtop")
            y += h
        if self.finished() and (g.tick // 30) % 2 == 0:
            text(s, "[ENTER] MAIN MENU", f.small, AMBER, (cx, HEIGHT - 50), anchor="midtop")
        elif not self.finished():
            text(s, "[ENTER] fast-forward    [ESC] main menu", f.tiny, TEXT_MUTED, (WIDTH - 24, HEIGHT - 26),
                 anchor="topright")
        shade(s, 255 * max(0.0, 1 - self.age / 0.8))


# ---------------------------------------------------------------------------
class PaperReader:
    """The MASTER FILE: Deokho Kim's full research paper, word for word, as a scrollable page."""
    full = True
    PAGE = R(270, 66, 760, 644)
    BACK = (1070, 76, 180, 40)
    TEXT_W = 680

    def __init__(self, g):
        self.g = g
        self.scroll = 0
        self.items = None
        self.content_h = 0

    def opened(self):
        self.scroll = 0

    def build(self):
        f = self.g.fonts
        items = []          # (y, x_offset, text, font, color, centered)
        y = 30

        def centered(txt, font, col, gap=4):
            nonlocal y
            for ln in wrap_lines(txt, font, self.TEXT_W):
                items.append((y, 0, ln, font, col, True))
                y += font.get_linesize() + gap

        centered(P.PAPER_TITLE, f.h2, INK_DARK, 6)
        y += 14
        for m in P.PAPER_META:
            centered(m, f.small, INK_MUTED, 2)
        y += 34
        lh = f.body.get_linesize() + 9
        for para in P.PAPER_BODY:
            for ind, ln in wrap_indent(para, f.body, self.TEXT_W, first=40):
                items.append((y, ind, ln, f.body, INK_DARK, False))
                y += lh
            y += 6
        y += 30
        centered("References", f.h2, INK_DARK, 14)
        for ref in P.PAPER_REFS:
            for ind, ln in wrap_indent(ref, f.small, self.TEXT_W, rest=36):
                items.append((y, ind, ln, f.small, INK_DARK, False))
                y += f.small.get_linesize() + 4
            y += 10
        self.items = items
        self.content_h = y + 40

    def max_scroll(self):
        return max(0, self.content_h - self.PAGE.height)

    def handle_key(self, key):
        step = {pygame.K_DOWN: 50, pygame.K_UP: -50, pygame.K_PAGEDOWN: 560, pygame.K_PAGEUP: -560,
                pygame.K_SPACE: 560, pygame.K_END: 10 ** 6, pygame.K_HOME: -10 ** 6}.get(key)
        if step:
            self.scroll = max(0, min(self.max_scroll(), self.scroll + step))

    def wheel(self, dy):
        self.scroll = max(0, min(self.max_scroll(), self.scroll - dy * 60))

    def handle_click(self, pos):
        if R(self.BACK).collidepoint(pos):
            self.g.pop_overlay()

    def update(self, dt):
        pass

    def draw(self, s):
        g = self.g
        f = g.fonts
        if self.items is None:
            self.build()
        s.fill((34, 26, 20))
        # side panel
        spr = g.sprites.get("master_file")
        if spr:
            s.blit(spr, spr.get_rect(midtop=(136, 80)))
        else:
            text(s, "MASTER FILE", f.h2, (200, 50, 50), (136, 140), anchor="midtop")
        y = 262
        for ln, font, col in (("THE MASTER FILE", f.small, AMBER), ("Deokho Kim's final", f.tiny, TEXT_LIGHT),
                              ("research paper,", f.tiny, TEXT_LIGHT), ("word for word.", f.tiny, TEXT_LIGHT),
                              ("", f.tiny, TEXT_LIGHT), ("wheel / arrows: scroll", f.tiny, TEXT_MUTED),
                              ("PgUp / PgDn: page", f.tiny, TEXT_MUTED), ("[ESC]: close", f.tiny, TEXT_MUTED)):
            if ln:
                text(s, ln, font, col, (136, y), anchor="midtop")
            y += 22
        # the page
        page = self.PAGE
        pygame.draw.rect(s, (16, 10, 6), page.move(5, 6))
        pygame.draw.rect(s, (240, 236, 224), page)
        s.set_clip(page.inflate(-4, -4))
        x0 = page.x + (page.width - self.TEXT_W) // 2
        for y, ind, ln, font, col, cen in self.items:
            yy = page.y + y - self.scroll
            if yy < page.y - 40 or yy > page.bottom:
                continue
            if cen:
                text(s, ln, font, col, (page.centerx, yy), anchor="midtop")
            else:
                text(s, ln, font, col, (x0 + ind, yy))
        s.set_clip(None)
        # scrollbar + progress
        ms = self.max_scroll()
        frac = self.scroll / ms if ms else 1.0
        track = R(page.right + 14, page.y, 6, page.height)
        pygame.draw.rect(s, (60, 46, 36), track)
        hh = max(40, int(page.height * page.height / max(page.height, self.content_h)))
        pygame.draw.rect(s, AMBER, (track.x, track.y + int((page.height - hh) * frac), 6, hh))
        draw_button(s, self.BACK, "< BACK [ESC]", f.small, bg=(80, 30, 30), border=(220, 120, 120))
        text(s, f"{int(frac * 100)}% read", f.small, TEXT_MUTED, (1160, 130), anchor="midtop")


# ---------------------------------------------------------------------------
DAY_SUBTITLES = [
    "Chips designed in code. One wrong bit is forever.",
    "Analog circuits, where physics has the final word.",
    "Testing before silicon, and guarding the design.",
    "The power grid. Decisions in seconds, at city scale.",
]


class DayCard:
    """Chapter splash before each day: full-screen art with a slow camera move.
    It cannot be skipped: once the animation finishes, "[ENTER] continue" appears and only Enter moves on."""
    DUR = 4.0
    CAM = 12.0          # the camera keeps drifting slowly while the card waits
    PROMPT = (70, 640, 300, 40)

    def __init__(self, g):
        self.g = g
        self.day = 0
        self.age = 0.0
        self.done = False

    def open(self, day):
        self.day = day
        self.age = 0.0
        self.done = False
        self.g.sfx.play("thunk")
        self.g.sfx.play("boot")

    def ready(self):
        return self.age >= self.DUR

    def proceed(self):
        if self.done or not self.ready():
            return
        self.done = True
        g = self.g
        g.sfx.play("click")
        g.goto(lambda: g.open_news(self.day), "THE SILICON TIMES", AMBER)

    def skip(self):
        pass            # ESC does nothing here: the card can't be skipped

    def handle_key(self, key):
        if key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.proceed()

    def handle_click(self, pos):
        if R(self.PROMPT).collidepoint(pos):
            self.proceed()

    def update(self, dt):
        self.age += dt

    def sources(self):
        return [name.split(" (")[0] for _k, name, _tag, _roles, day, _f in D.EVIDENCE if day == self.day]

    def draw(self, s):
        from .config import SHIFT_ACCENTS
        g = self.g
        f = g.fonts
        acc = SHIFT_ACCENTS[self.day]
        img = g.sprites.get(f"day_{self.day + 1}")
        t = min(1.0, self.age / self.CAM)
        if img:
            camera(s, img, t, zoom=(1.0, 1.06), pan=(-1.0, -0.55))
        else:
            s.fill((10, 12, 16))
        # dark gradient over the left third for the title
        for i in range(18):
            shade(s, 225 if i < 11 else 225 - (i - 10) * 30, (i * 40, 0, 40, HEIGHT))
        k = min(1.0, self.age / 0.7)
        ease = 1 - (1 - k) ** 3
        x = int(70 - (1 - ease) * 300)
        text(s, f"DAY {self.day + 1}", f.mega, acc, (x, 210))
        pygame.draw.rect(s, acc, (x, 300, int(380 * ease), 4))
        title = D.BRIEFINGS[self.day]["title"]
        y = draw_wrapped(s, title, f.title, TEXT_LIGHT, (x, 318, 470, 150), line_spacing=4) + 24
        if self.age > 0.8:
            y2 = draw_wrapped(s, DAY_SUBTITLES[self.day], f.body, (220, 220, 210), (x, y, 440, 60), line_spacing=3)
        else:
            y2 = y + 50
        if self.age > 1.4:
            text(s, "SOURCES ON YOUR DESK TODAY", f.tiny, acc, (x, y2 + 26))
            draw_wrapped(s, ",  ".join(self.sources()), f.small, TEXT_LIGHT, (x, y2 + 46, 440, 60), line_spacing=3)
        if self.ready():
            on = (g.tick // 30) % 2 == 0
            pr = R(self.PROMPT)
            pygame.draw.rect(s, (10, 12, 14), pr, border_radius=4)
            pygame.draw.rect(s, acc if on else PANEL_BORDER, pr, 2, border_radius=4)
            text(s, "[ENTER] continue", f.h2, acc if on else TEXT_LIGHT, pr.center, anchor="center")
        shade(s, 255 * max(0.0, 1 - self.age / 0.6))
