"""'Real game' screens: main menu, how-to-play, settings, pause, rulebook, newspaper, end-of-day ledger."""
import math
import random
import pygame

from .config import (
    VERSION, WIDTH, HEIGHT, BG_DARK, PANEL_BORDER, PHOSPHOR_GREEN, AMBER, ALERT_RED, TEXT_LIGHT, TEXT_MUTED,
    PAPER_BG, PAPER_DARK, PAPER_EDGE, INK_DARK, INK_MUTED, INK_BROWN, SHIFT_ACCENTS,
)
from . import ui
from .ui import R, draw_panel, draw_wrapped, text, draw_button, backdrop
from .characters import CAST, draw_portrait
from . import data as D

LAVENDER = (170, 130, 240)


# ---------------------------------------------------------------------------
class MenuList:
    """Vertical list of big buttons: arrows/Enter or mouse hover/click."""

    def __init__(self, items, x, y, w, h=50, gap=10):
        self.items = items  # list of (label_or_callable, action)
        self.x, self.y, self.w, self.h, self.gap = x, y, w, h, gap
        self.sel = 0

    def rects(self):
        return [R(self.x, self.y + i * (self.h + self.gap), self.w, self.h) for i in range(len(self.items))]

    def label(self, i):
        lab = self.items[i][0]
        return lab() if callable(lab) else lab

    def handle_key(self, key, sfx=None):
        if key in (pygame.K_UP, pygame.K_w):
            self.sel = (self.sel - 1) % len(self.items)
            if sfx:
                sfx.play("hover")
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.sel = (self.sel + 1) % len(self.items)
            if sfx:
                sfx.play("hover")
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            self.items[self.sel][1]()
            return True
        return False

    sfx = None

    def handle_motion(self, pos):
        for i, r in enumerate(self.rects()):
            if r.collidepoint(pos):
                if self.sel != i and self.sfx:
                    self.sfx.play("hover")
                self.sel = i

    def handle_click(self, pos):
        for i, r in enumerate(self.rects()):
            if r.collidepoint(pos):
                self.sel = i
                self.items[i][1]()
                return True
        return False

    def draw(self, s, font, tick, accent=PHOSPHOR_GREEN):
        for i, r in enumerate(self.rects()):
            on = i == self.sel
            draw_panel(s, r, bg=ui.mix((18, 24, 28), accent, 0.28 if on else 0.06),
                       border=accent if on else PANEL_BORDER)
            lab = self.label(i)
            text(s, lab, font, TEXT_LIGHT if on else TEXT_MUTED, (r.x + 46, r.centery), anchor="midleft")
            if on and (tick // 15) % 2 == 0:
                text(s, ">", font, accent, (r.x + 18, r.centery), anchor="midleft")


# ---------------------------------------------------------------------------
class MainMenu:
    def __init__(self, g):
        self.g = g
        self.age = 0.0
        self.menu = MenuList([
            ("START GAME", g.open_difficulty),
            ("HOW TO PLAY", lambda: g.push_overlay("HOWTO")),
            ("SETTINGS", lambda: g.push_overlay("SETTINGS")),
            ("REFERENCES (APA 7)", lambda: g.push_overlay("REFS")),
            ("QUIT", g.quit),
        ], 120, 300, 440, 48, 10)
        self.menu.sfx = g.sfx
        self.typed = ""

    def handle_key(self, key):
        # secret: type K-I-M to open the MASTER FILE (the full research paper)
        ch = {pygame.K_k: "k", pygame.K_i: "i", pygame.K_m: "m"}.get(key, "-")
        self.typed = (self.typed + ch)[-3:]
        if self.typed == "kim":
            self.typed = ""
            self.g.open_paper()
            return
        self.menu.handle_key(key, self.g.sfx)

    def handle_click(self, pos):
        self.menu.handle_click(pos)

    def handle_motion(self, pos, buttons):
        self.menu.handle_motion(pos)

    def on_enter(self):
        self.age = 0.0
        self.sparks = []

    def update(self, dt):
        self.age += dt
        sparks = getattr(self, "sparks", None)
        if sparks is None:
            self.sparks = sparks = []
        if len(sparks) < 34 and random.random() < 0.35:
            sparks.append([random.uniform(0, WIDTH), HEIGHT + 4, random.uniform(-12, 12), random.uniform(-70, -26),
                           random.choice((PHOSPHOR_GREEN, AMBER, (120, 230, 170))), random.choice((2, 2, 3, 4))])
        for p in sparks:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[2] += math.sin(self.age * 2 + p[1] * 0.02) * 6 * dt
        self.sparks = [p for p in sparks if p[1] > 60]

    def draw_sparks(self, s):
        for x, y, _vx, _vy, col, size in getattr(self, "sparks", []):
            fade = min(1.0, (y - 60) / 200)
            c = tuple(int(v * (0.35 + 0.65 * fade)) for v in col)
            pygame.draw.rect(s, c, (int(x), int(y), size, size))

    def draw_crt_on(self, s):
        """CRT power-on: a bright line opens into the picture, with a quick flicker."""
        t = self.age
        if t >= 0.75:
            return
        veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        if t < 0.35:
            k = t / 0.35
            h = max(2, int(HEIGHT * k ** 2))
            veil.fill((0, 0, 0, 255))
            pygame.draw.rect(veil, (0, 0, 0, 0), (0, HEIGHT // 2 - h // 2, WIDTH, h))
            pygame.draw.rect(veil, (200, 255, 220, 220), (0, HEIGHT // 2 - h // 2 - 1, WIDTH, 2))
            pygame.draw.rect(veil, (200, 255, 220, 220), (0, HEIGHT // 2 + h // 2 - 1, WIDTH, 2))
        else:
            flick = (0, 120, 0, 60, 0, 0, 30, 0)[int((t - 0.35) / 0.05) % 8]
            veil.fill((0, 0, 0, flick))
        s.blit(veil, (0, 0))

    def draw(self, s):
        g = self.g
        f = g.fonts
        spr = g.sprites.get("title_bg")
        if spr:
            s.blit(spr, (0, 0))
        else:
            s.fill(BG_DARK)
            for i in range(0, WIDTH, 32):
                pygame.draw.line(s, (20, 28, 26), (i, 54), (i, HEIGHT), 1)
            for j in range(54, HEIGHT, 32):
                pygame.draw.line(s, (20, 28, 26), (0, j), (WIDTH, j), 1)
        logo = g.sprites.get("logo_grounded")
        if logo:
            s.blit(logo, (110, 84))
        else:
            glow = int(20 * (0.5 + 0.5 * math.sin(self.age * 2)))
            text(s, "GROUNDED", f.mega, (40 + glow, 120 + glow, 80), (124, 108))
            text(s, "GROUNDED", f.mega, PHOSPHOR_GREEN, (120, 104))
            # electrical ground symbol after the word
            gx, gy = 120 + f.mega.size("GROUNDED")[0] + 30, 112
            pygame.draw.line(s, AMBER, (gx, gy), (gx, gy + 26), 4)
            for i, w in enumerate((26, 17, 8)):
                pygame.draw.line(s, AMBER, (gx - w, gy + 26 + i * 9), (gx + w, gy + 26 + i * 9), 4)
            text(s, "AN AI VERIFICATION DESK", f.h2, AMBER, (124, 176))
        text(s, "Bridging Silicon and Systems: how generative AI is reshaping electrical engineering",
             f.small, TEXT_LIGHT, (124, 232))
        text(s, "a game by Deokho Kim", f.body, AMBER, (124, 256))
        self.draw_sparks(s)
        self.menu.draw(s, f.h2, g.tick)
        # cast lineup
        text(s, "TODAY'S VISITORS", f.small, TEXT_MUTED, (640, 300))
        ids = [c for c in CAST.keys() if c not in ("chip_grounded", "prof")]
        for i, cid in enumerate(ids):
            x = 640 + (i % 4) * 150
            y = 326 + (i // 4) * 170
            bob = int(3 * math.sin(self.age * 2 + i))
            draw_portrait(s, g.sprites, cid, (x, y + bob, 120, 120), g.tick, "happy" if i % 2 else "neutral",
                          border=SHIFT_ACCENTS[i % 4])
            text(s, CAST[cid]["name"], f.tiny, TEXT_LIGHT, (x + 60, y + 128), anchor="midtop")
        text(s, f"WRTG 2010-306  //  Deokho Kim  //  University of Utah ECE  //  Fall 2026  //  {VERSION}",
             f.tiny, TEXT_MUTED, (124, 680))
        tip = {0: "Four days at the inspection desk: check AI-made chips, circuits, and grid orders against "
                  "the research."}
        if self.menu.sel in tip:
            draw_wrapped(s, tip[self.menu.sel], f.tiny, AMBER, (120, 604, 440, 40), line_spacing=1)
        else:
            text(s, "arrows + ENTER or mouse", f.tiny, TEXT_MUTED, (120, 610))
        self.draw_crt_on(s)


# ---------------------------------------------------------------------------
class HowTo:
    full = True

    def __init__(self, g):
        self.g = g
        self.page = 0

    def handle_key(self, key):
        if key in (pygame.K_RIGHT, pygame.K_RETURN, pygame.K_SPACE):
            if self.page < len(D.HOWTO_PAGES) - 1:
                self.page += 1
            elif key != pygame.K_RIGHT:
                self.g.pop_overlay()
        elif key == pygame.K_LEFT:
            self.page = max(0, self.page - 1)

    def handle_click(self, pos):
        if R(980, 620, 200, 50).collidepoint(pos):
            self.handle_key(pygame.K_RETURN)
        elif R(100, 620, 200, 50).collidepoint(pos):
            self.page = max(0, self.page - 1)

    def update(self, dt):
        pass

    def draw(self, s):
        g = self.g
        f = g.fonts
        s.fill(BG_DARK)
        box = R(80, 72, 1120, 540)
        draw_panel(s, box, bg=(18, 24, 28), border=PHOSPHOR_GREEN)
        title, body = D.HOWTO_PAGES[self.page]
        text(s, f"HOW TO PLAY  //  {self.page + 1}/{len(D.HOWTO_PAGES)}", f.small, TEXT_MUTED, (116, 90))
        text(s, title, f.title, PHOSPHOR_GREEN, (116, 112))
        draw_wrapped(s, body, f.body, TEXT_LIGHT, (116, 168, 820, 430), line_spacing=4)
        draw_portrait(s, g.sprites, "prof", (980, 150, 176, 176), g.tick, "happy", border=AMBER)
        text(s, CAST["prof"]["name"], f.small, AMBER, (1068, 334), anchor="midtop")
        text(s, "Chief Editor of the Fab", f.tiny, TEXT_MUTED, (1068, 354), anchor="midtop")
        text(s, "(your mentor)", f.tiny, TEXT_MUTED, (1068, 370), anchor="midtop")
        draw_button(s, (100, 620, 200, 50), "< BACK", f.body, enabled=self.page > 0)
        last = self.page == len(D.HOWTO_PAGES) - 1
        draw_button(s, (980, 620, 200, 50), "DONE [ENTER]" if last else "NEXT >", f.body,
                    bg=(26, 72, 48), border=PHOSPHOR_GREEN, hot=True, tick=g.tick)
        text(s, "[ESC] close", f.tiny, TEXT_MUTED, (WIDTH // 2, 640), anchor="midtop")


# ---------------------------------------------------------------------------
class Settings:
    full = True
    SPEEDS = ["NORMAL", "FAST", "INSTANT"]

    def __init__(self, g):
        self.g = g
        st = g.settings
        onoff = lambda k: (lambda: f"{k.upper():<20} {'ON' if st[k] else 'OFF'}")  # noqa: E731
        self.menu = MenuList([
            (onoff("music"), lambda: self.toggle("music")),
            (onoff("sound"), lambda: self.toggle("sound")),
            (onoff("scanlines"), lambda: self.toggle("scanlines")),
            (onoff("shake"), lambda: self.toggle("shake")),
            (lambda: f"{'PRESENTER TIMER':<20} {'ON' if g.show_timer else 'OFF'}", self.toggle_timer),
            (lambda: f"{'TEXT SPEED':<20} {self.SPEEDS[st['text_speed']]}", self.cycle_speed),
            (onoff("tutorial"), lambda: self.toggle("tutorial")),
            ("BACK", g.pop_overlay),
        ], 360, 156, 560, 42, 6)
        self.menu.sfx = g.sfx

    def toggle(self, k):
        self.g.settings[k] = not self.g.settings[k]
        self.g.sfx.play("click")

    def toggle_timer(self):
        self.g.show_timer = not self.g.show_timer
        self.g.sfx.play("click")

    def cycle_speed(self):
        st = self.g.settings
        st["text_speed"] = (st["text_speed"] + 1) % 3
        self.g.sfx.play("click")

    def handle_key(self, key):
        if key in (pygame.K_LEFT, pygame.K_RIGHT):
            if self.menu.sel < len(self.menu.items) - 1:
                self.menu.items[self.menu.sel][1]()
        else:
            self.menu.handle_key(key, self.g.sfx)

    def handle_click(self, pos):
        self.menu.handle_click(pos)

    def handle_motion(self, pos, buttons):
        self.menu.handle_motion(pos)

    def update(self, dt):
        pass

    def draw(self, s):
        f = self.g.fonts
        s.fill(BG_DARK)
        box = R(300, 72, 680, 600)
        draw_panel(s, box, bg=(18, 24, 28), border=AMBER)
        text(s, "SETTINGS", f.title, AMBER, (360, 96))
        self.menu.draw(s, f.code, self.g.tick, AMBER)
        draw_wrapped(s, "PRESENTER TIMER: [T] shows or hides it, SHIFT+T resets it to 00:00. It turns green at 05:00.",
                     f.tiny, TEXT_MUTED, (360, 598, 560, 40))
        text(s, "UP/DOWN select  -  ENTER or LEFT/RIGHT change  -  ESC back", f.tiny, TEXT_MUTED,
             (WIDTH // 2, 642), anchor="midtop")


# ---------------------------------------------------------------------------
class Pause:
    full = False

    def __init__(self, g):
        self.g = g
        self.confirm = None
        self.menu = MenuList([
            ("RESUME", g.pop_overlay),
            ("RULEBOOK", lambda: g.push_overlay("RULES")),
            ("HOW TO PLAY", lambda: g.push_overlay("HOWTO")),
            ("SETTINGS", lambda: g.push_overlay("SETTINGS")),
            ("MAIN MENU", lambda: self.ask("MAIN MENU")),
            ("QUIT GAME", lambda: self.ask("QUIT")),
        ], WIDTH // 2 - 200, 200, 400, 50, 10)
        self.menu.sfx = g.sfx

    def ask(self, what):
        self.confirm = what
        self.g.sfx.play("deny")

    def on_escape(self):
        if self.confirm:
            self.confirm = None
            return True
        return False

    def handle_key(self, key):
        if self.confirm:
            if key in (pygame.K_RETURN, pygame.K_y):
                self.do_confirm()
            elif key == pygame.K_n:
                self.confirm = None
            return
        self.menu.handle_key(key, self.g.sfx)

    def do_confirm(self):
        what = self.confirm
        self.confirm = None
        if what == "QUIT":
            self.g.quit()
        else:
            self.g.to_main_menu()

    def handle_click(self, pos):
        if self.confirm:
            if R(WIDTH // 2 - 200, 470, 190, 50).collidepoint(pos):
                self.do_confirm()
            elif R(WIDTH // 2 + 10, 470, 190, 50).collidepoint(pos):
                self.confirm = None
            return
        self.menu.handle_click(pos)

    def handle_motion(self, pos, buttons):
        if not self.confirm:
            self.menu.handle_motion(pos)

    def update(self, dt):
        pass

    def draw(self, s):
        f = self.g.fonts
        box = R(WIDTH // 2 - 240, 110, 480, 470)
        draw_panel(s, box, bg=(16, 20, 24), border=PHOSPHOR_GREEN, border_w=3)
        text(s, "PAUSED", f.title, PHOSPHOR_GREEN, (WIDTH // 2, 130), anchor="midtop")
        if self.confirm:
            msg = "Leave to the main menu? Progress resets." if self.confirm == "MAIN MENU" else "Quit the game?"
            draw_wrapped(s, msg, f.body, AMBER, (box.x + 40, 260, box.width - 80, 80))
            draw_button(s, (WIDTH // 2 - 200, 470, 190, 50), "YES [ENTER]", f.body, bg=(92, 24, 24), border=ALERT_RED)
            draw_button(s, (WIDTH // 2 + 10, 470, 190, 50), "NO [ESC]", f.body)
        else:
            self.menu.draw(s, f.h2, self.g.tick)


# ---------------------------------------------------------------------------
class Rulebook:
    full = True

    def __init__(self, g):
        self.g = g
        self.page = 0

    def opened(self):
        self.page = max(0, min(3, self.g.max_day))

    PREV = (90, 640, 220, 44)
    NEXT = (970, 640, 220, 44)

    def turn(self, step):
        new = max(0, min(3, self.page + step))
        if new != self.page:
            self.page = new
            self.g.sfx.play("paper")

    def handle_key(self, key):
        if key == pygame.K_RIGHT:
            self.turn(1)
        elif key == pygame.K_LEFT:
            self.turn(-1)

    def handle_click(self, pos):
        if R(WIDTH // 2 - 80, 640, 160, 44).collidepoint(pos):
            self.g.pop_overlay()
        elif R(self.PREV).collidepoint(pos):
            self.turn(-1)
        elif R(self.NEXT).collidepoint(pos):
            self.turn(1)

    def update(self, dt):
        pass

    def draw(self, s):
        g = self.g
        f = g.fonts
        s.fill((14, 10, 8))
        # leather book with two pages
        book = R(60, 66, 1160, 568)
        draw_panel(s, book, bg=(78, 44, 28), border=(40, 22, 14), border_w=4, radius=10)
        left = R(84, 84, 548, 532)
        right = R(648, 84, 548, 532)
        for pg in (left, right):
            draw_panel(s, pg, bg=PAPER_BG, border=PAPER_EDGE, radius=4)
        pygame.draw.line(s, (120, 100, 80), (640, 84), (640, 616), 3)
        unlocked = self.page <= max(0, g.max_day)
        b = D.BRIEFINGS[self.page]
        text(s, f"INSPECTOR'S RULEBOOK  //  RULES IN FORCE ON DAY {self.page + 1}", f.small, INK_BROWN,
             (left.x + 20, left.y + 16))
        text(s, f"- page {self.page + 1} of 4 -", f.tiny, INK_MUTED, (left.centerx, left.bottom - 26), anchor="midtop")
        text(s, b["title"], f.h2, INK_DARK, (left.x + 20, left.y + 40))
        pygame.draw.line(s, PAPER_EDGE, (left.x + 20, left.y + 72), (left.right - 20, left.y + 72), 1)
        y = left.y + 86
        if unlocked:
            for day in range(self.page + 1):
                for (d, num, full_txt, _short) in D.RULES:
                    if d != day:
                        continue
                    new = d == self.page
                    col = INK_DARK if new else INK_MUTED
                    text(s, f"{num:>2}.", f.body, (160, 40, 30) if new else INK_MUTED, (left.x + 20, y))
                    y = draw_wrapped(s, full_txt, f.small, col, (left.x + 58, y + 2, left.width - 80, 80),
                                     line_spacing=1) + 6
        else:
            draw_wrapped(s, f"LOCKED.\nThese rules arrive on Day {self.page + 1}.", f.body, INK_MUTED,
                         (left.x + 20, y, left.width - 40, 100))
        # right page: stamps + pay
        text(s, "STAMPS", f.small, INK_BROWN, (right.x + 20, right.y + 16))
        verbs = [("APPROVE / DISPATCH", "Work is correct and safe.", "stamp_approve", (24, 140, 72)),
                 ("QUARANTINE / REJECT", "Anything breaks a rule above.", "stamp_quarantine", (196, 36, 36))]
        y = right.y + 44
        for name, desc, key, col in verbs:
            spr = g.sprites.get(key)
            if spr:
                img = pygame.transform.smoothscale(spr, (150, int(150 * spr.get_height() / spr.get_width())))
                s.blit(img, (right.x + 20, y))
            else:
                pygame.draw.rect(s, col, (right.x + 20, y, 150, 50), 4)
            text(s, name, f.small, col, (right.x + 190, y + 6))
            text(s, desc, f.small, INK_DARK, (right.x + 190, y + 28))
            y += 72
        text(s, "PAYROLL (lab credits, CR)", f.small, INK_BROWN, (right.x + 20, y + 10))
        y += 36
        dif = g.diff()
        for line in (f"Correct stamp ............ +{dif['pay']}",
                     f"Fault tagged in 3D [I] ... +{D.BONUS_TAG}",
                     "First citation each day .. warning",
                     f"Each further citation .... -{dif['fine']}" if dif["fine"] else
                     "Each further citation .... warning",
                     f"Daily lab bills .......... -{sum(v for _, v in D.DAILY_EXPENSES)}"):
            text(s, line, f.code, INK_DARK, (right.x + 20, y))
            y += 24
        draw_wrapped(s, "Remember: rejecting good work is a violation too.", f.small, (160, 40, 30),
                     (right.x + 20, y + 14, right.width - 40, 40))
        draw_button(s, self.PREV, "< PREV PAGE", f.body, enabled=self.page > 0)
        draw_button(s, self.NEXT, "NEXT PAGE >", f.body, enabled=self.page < 3)
        text(s, f"PAGE {self.page + 1} / 4   (arrow keys turn pages)", f.tiny, TEXT_MUTED, (WIDTH // 2, 694),
             anchor="midtop")
        draw_button(s, (WIDTH // 2 - 80, 640, 160, 44), "CLOSE [ESC]", f.body, bg=(60, 40, 26), border=AMBER)


# ---------------------------------------------------------------------------
class Newspaper:
    def __init__(self, g):
        self.g = g
        self.day = 0
        self.age = 0.0

    AUTO = 8.0

    SPIN = 0.85

    def set_day(self, d):
        self.day = d
        self.age = 0.0
        self.cache = None
        self.slammed = False
        self.g.sfx.play("fwip")

    def edition(self):
        paper = D.NEWSPAPERS[self.day]
        if self.day == 0 or paper["bad"] is None:
            return paper["good"], paper["side"], True
        prev = self.g.shifts[self.day - 1]
        good = prev.score >= len(prev.tickets) - 1
        return (paper["good"] if good else paper["bad"]), paper["side"], good

    def next(self):
        g = self.g
        g.sfx.play("click")
        b = D.BRIEFINGS[self.day]
        g.goto(lambda: g.open_briefing(self.day), f"DAY {self.day + 1} // {b['title']}", SHIFT_ACCENTS[self.day])

    def handle_key(self, key):
        if key in (pygame.K_RETURN, pygame.K_SPACE):
            if self.age < self.SPIN:
                self.age = self.SPIN
            else:
                self.next()

    def handle_click(self, pos):
        if R(WIDTH // 2 - 200, 642, 400, 52).collidepoint(pos) and self.age >= self.SPIN:
            self.next()

    def update(self, dt):
        self.age += dt
        if self.age >= self.SPIN and not getattr(self, "slammed", True):
            self.slammed = True
            self.g.sfx.play("thunk")
            self.g.sfx.play("paper")
            if self.g.settings["shake"]:
                self.g.shake = 0.18

    def draw(self, s):
        g = self.g
        f = g.fonts
        s.fill((20, 16, 14))
        if getattr(self, "cache", None) is None:
            page = self.build_page()
            self.cache = (page, pygame.transform.rotozoom(page, -1.5, 1.0))
        page, final = self.cache
        k = min(1.0, self.age / self.SPIN)
        if k < 1.0:
            e = 1 - (1 - k) ** 3
            img = pygame.transform.rotozoom(page, -1.5 + (1 - e) * 720, 0.08 + 0.92 * e)
        else:
            img = final
        s.blit(img, img.get_rect(center=(WIDTH // 2, 352)))
        if k >= 1.0:
            draw_button(s, (WIDTH // 2 - 200, 642, 400, 52), f"START DAY {self.day + 1} [ENTER]", f.h2,
                        bg=(26, 72, 48), border=PHOSPHOR_GREEN, hot=True, tick=g.tick)

    def build_page(self):
        g = self.g
        f = g.fonts
        page = pygame.Surface((860, 560))
        page.fill((236, 230, 212))
        for y in range(0, 560, 3):
            pygame.draw.line(page, (228, 222, 204), (0, y), (860, y), 1)
        ink = (30, 28, 26)
        text(page, "THE SILICON TIMES", f.mega, ink, (430, 18), anchor="midtop")
        pygame.draw.line(page, ink, (30, 86), (830, 86), 3)
        text(page, f"DAY {self.day + 1} OF 4   //   FAB EDITION   //   A FICTIONAL IN-GAME PAPER   //   2 CR",
             f.tiny, ink, (430, 92), anchor="midtop")
        pygame.draw.line(page, ink, (30, 112), (830, 112), 1)
        (head, sub), (side_h, side_t), good = self.edition()
        lines = ui.wrap_lines(head, f.title, 780)
        y = 126
        for ln in lines:
            text(page, ln, f.title, ink, (430, y), anchor="midtop")
            y += 42
        y = draw_wrapped(page, sub, f.body, (70, 64, 58), (60, y + 6, 740, 60), line_spacing=2) + 8
        pygame.draw.line(page, ink, (30, y), (830, y), 1)
        # picture box
        pic = R(40, y + 14, 470, max(140, 546 - (y + 14)))
        pygame.draw.rect(page, (210, 204, 186), pic)
        photo = g.sprites.get(f"news_day{self.day + 1}")
        if photo:
            page.blit(pygame.transform.smoothscale(photo, pic.size), pic.topleft)
        else:
            self.draw_icon(page, pic, D.NEWSPAPERS[self.day]["icon"], good)
        pygame.draw.rect(page, ink, pic, 2)
        # side column
        sx = 534
        text(page, side_h, f.h2, ink, (sx, y + 16))
        draw_wrapped(page, side_t, f.small, (70, 64, 58), (sx, y + 50, 290, 120), line_spacing=2)
        draw_wrapped(page, "WEATHER: cloudy, with a 100% chance of tape-out deadlines.", f.tiny, (90, 84, 76),
                     (sx, page.get_height() - 80, 290, 40), line_spacing=1)
        return page

    def draw_icon(self, s, r, icon, good):
        ink = (40, 38, 34)
        cx, cy = r.center
        if icon == "chip":
            body = R(0, 0, 110, 110)
            body.center = (cx, cy)
            for k in range(6):
                o = -45 + k * 18
                pygame.draw.line(s, ink, (cx + o, body.top - 14), (cx + o, body.top), 4)
                pygame.draw.line(s, ink, (cx + o, body.bottom), (cx + o, body.bottom + 14), 4)
                pygame.draw.line(s, ink, (body.left - 14, cy + o), (body.left, cy + o), 4)
                pygame.draw.line(s, ink, (body.right, cy + o), (body.right + 14, cy + o), 4)
            pygame.draw.rect(s, ink, body)
            text(s, "AI", self.g.fonts.title, (210, 204, 186), (cx, cy), anchor="center")
        elif icon == "board" or icon == "wafer":
            rad = min(r.width, r.height) // 2 - 20
            pygame.draw.circle(s, ink, (cx, cy), rad, 3)
            for o in range(-rad + 12, rad, 16):
                ch = int(math.sqrt(max(0, rad * rad - o * o))) - 4
                pygame.draw.line(s, ink, (cx - ch, cy + o), (cx + ch, cy + o), 1)
                pygame.draw.line(s, ink, (cx + o, cy - ch), (cx + o, cy + ch), 1)
            if not good:
                pygame.draw.line(s, (160, 40, 30), (cx - rad // 2, cy - rad // 2), (cx + rad // 2, cy + rad // 2), 6)
        else:
            ui.draw_fallback_substation(s, (cx - 70, cy - 70, 140, 140), alert=not good, tick=self.g.tick)
        cap = "Photo: staff (good news)" if good else "Photo: staff (bad news)"
        text(s, cap, self.g.fonts.tiny, ink, (r.x + 8, r.bottom - 18))


# ---------------------------------------------------------------------------
class Ledger:
    def __init__(self, g):
        self.g = g
        self.idx = 0
        self.age = 0.0
        self.lines = []
        self.before = 0
        self.after = 0
        self.last_shown = 0

    def open(self, idx, lines, before, after):
        self.idx = idx
        self.lines = lines
        self.before = before
        self.after = after
        self.age = 0.0
        self.last_shown = 0

    def next(self):
        g = self.g
        g.sfx.play("click")
        g.after_ledger(self.idx)

    def handle_key(self, key):
        if key in (pygame.K_RETURN, pygame.K_SPACE):
            if self.shown() < len(self.lines) + 2:
                self.age = 99.0
            else:
                self.next()

    def handle_click(self, pos):
        if R(WIDTH // 2 - 200, 642, 400, 52).collidepoint(pos):
            self.handle_key(pygame.K_RETURN)

    def shown(self):
        return int(self.age / 0.28)

    def update(self, dt):
        self.age += dt
        n = self.shown()
        if n != self.last_shown and n <= len(self.lines) + 1:
            if 1 <= n <= len(self.lines):
                amt = self.lines[n - 1][1]
                self.g.sfx.play("coin" if amt > 0 else ("debit" if amt < 0 else "click"))
            else:
                self.g.sfx.play("stamp")
        self.last_shown = n

    def draw(self, s):
        g = self.g
        f = g.fonts
        if not backdrop(g, s, "ledger_bg", 120):
            s.fill((14, 16, 18))
        sh = g.shifts[self.idx]
        text(s, f"END OF DAY {self.idx + 1}  //  {sh.title}", f.h2, SHIFT_ACCENTS[self.idx], (WIDTH // 2, 70),
             anchor="midtop")
        n = self.shown()
        rows = len(self.lines) + 3
        h = 150 + rows * 30
        receipt = R(WIDTH // 2 - 280, 108, 560, min(520, h))
        # torn-edge receipt
        pygame.draw.rect(s, PAPER_BG, receipt)
        for x in range(receipt.x, receipt.right, 12):
            pygame.draw.polygon(s, PAPER_BG, [(x, receipt.bottom), (x + 6, receipt.bottom + 8), (x + 12, receipt.bottom)])
        y = receipt.y + 18
        text(s, "FAB LAB PAYROLL OFFICE", f.h2, INK_DARK, (receipt.centerx, y), anchor="midtop")
        y += 34
        text(s, "(fictional lab credits, CR)", f.tiny, INK_MUTED, (receipt.centerx, y), anchor="midtop")
        y += 26
        text(s, "STARTING BALANCE", f.code, INK_DARK, (receipt.x + 30, y))
        text(s, f"{self.before:>5} CR", f.code, INK_DARK, (receipt.right - 30, y), anchor="topright")
        y += 30
        pygame.draw.line(s, INK_MUTED, (receipt.x + 24, y - 6), (receipt.right - 24, y - 6), 1)
        for i, (label, amt) in enumerate(self.lines):
            if i >= n:
                break
            col = (24, 120, 60) if amt > 0 else ((160, 40, 30) if amt < 0 else INK_MUTED)
            text(s, label, f.code, INK_DARK, (receipt.x + 30, y))
            sign = "+" if amt > 0 else ("" if amt < 0 else " ")
            text(s, f"{sign}{amt} CR" if amt != 0 else "warning", f.code, col, (receipt.right - 30, y), anchor="topright")
            y += 28
        if n > len(self.lines):
            pygame.draw.line(s, INK_DARK, (receipt.x + 24, y + 2), (receipt.right - 24, y + 2), 2)
            y += 12
            col = (24, 120, 60) if self.after >= 0 else (160, 40, 30)
            text(s, "LAB BALANCE", f.h2, INK_DARK, (receipt.x + 30, y))
            text(s, f"{self.after} CR", f.h2, col, (receipt.right - 30, y), anchor="topright")
            y += 36
            if self.after < 0:
                text(s, "WARNING: the lab is over budget!", f.small, (160, 40, 30), (receipt.centerx, y), anchor="midtop")
        cid = "prof" if self.after >= 0 else "vince"
        good = sh.score >= len(sh.tickets) - 1
        draw_portrait(s, g.sprites, cid, (WIDTH // 2 + 320, 140, 120, 120), g.tick,
                      ("proud" if good else "concerned") if cid == "prof" else "worried", border=AMBER)
        quip = "Good work today. Rest up." if sh.score >= len(sh.tickets) - 1 else "Tomorrow, read the rulebook first."
        draw_wrapped(s, quip, f.small, TEXT_LIGHT, (WIDTH // 2 + 300, 270, 190, 80))
        last = self.idx == 3
        label = "EPILOGUE [ENTER]" if last else "SUPPLY CLOSET [ENTER]"
        draw_button(s, (WIDTH // 2 - 200, 642, 400, 52), label, f.h2, bg=(26, 72, 48), border=PHOSPHOR_GREEN,
                    hot=n > len(self.lines), tick=g.tick)


# ---------------------------------------------------------------------------
ROLE_COL = {"CLAIM": PHOSPHOR_GREEN, "RISK": ALERT_RED, "GUARDRAIL": AMBER}


class EvidenceBoard:
    """Corkboard of 13 case files -- one per source -- arranged by the paper's argument."""
    full = True
    CW, CH = 222, 158

    def __init__(self, g):
        self.g = g

    def card_rect(self, i):
        row, col = divmod(i, 5)
        n_in_row = 5 if row < 2 else 3
        x0 = 61 + (5 - n_in_row) * (self.CW + 12) // 2
        return R(x0 + col * (self.CW + 12), 116 + row * (self.CH + 12), self.CW, self.CH)

    BACK = (1096, 662, 130, 30)
    MASTER = (997, 452, 222, 164)

    def master_unlocked(self):
        return self.g.verified_sources() >= len(D.EVIDENCE)

    def handle_key(self, key):
        if key in (pygame.K_RETURN, pygame.K_SPACE) and self.master_unlocked():
            self.g.open_paper()

    def handle_click(self, pos):
        if R(self.BACK).collidepoint(pos):
            self.g.pop_overlay()
        elif self.master_unlocked() and R(self.MASTER).collidepoint(pos):
            self.g.open_paper()

    def update(self, dt):
        pass

    def draw(self, s):
        g = self.g
        f = g.fonts
        if not backdrop(g, s, "evidence_bg", 40):
            s.fill((60, 40, 26))
            for y in range(54, HEIGHT, 6):
                for x in range((y // 6) % 2 * 3, WIDTH, 6):
                    pygame.draw.rect(s, (70, 48, 32), (x, y, 2, 2))
            pygame.draw.rect(s, (36, 22, 14), (20, 62, WIDTH - 40, HEIGHT - 74), 10)
        text(s, f"EVIDENCE BOARD  //  {g.verified_sources()}/13 SOURCES VERIFIED", f.h2, PAPER_BG, (60, 78))
        legend_x = 640
        for role, col in ROLE_COL.items():
            pygame.draw.rect(s, col, (legend_x, 84, 14, 14))
            r = text(s, role, f.small, PAPER_BG, (legend_x + 20, 82))
            legend_x = r.right + 18
        text(s, "red string: risk -> guardrail", f.tiny, (230, 200, 190), (legend_x, 84))
        state = g.evidence_state
        rects = {}
        for i, (key, name, tag, roles, day, finding) in enumerate(D.EVIDENCE):
            rects[key] = self.card_rect(i)
        for i, (key, name, tag, roles, day, finding) in enumerate(D.EVIDENCE):
            r = rects[key]
            st = state.get(key)
            tilt_bg = (236, 230, 212) if st else (120, 96, 70)
            pygame.draw.rect(s, (30, 20, 12), r.move(3, 4))
            pygame.draw.rect(s, tilt_bg, r)
            if st:
                text(s, name, f.small, INK_DARK, (r.x + 10, r.y + 14))
                text(s, tag, f.tiny, INK_MUTED, (r.x + 10, r.y + 32))
                rx = r.x + 10
                for role in roles:
                    w = f.tiny.size(role)[0] + 10
                    pygame.draw.rect(s, ROLE_COL[role], (rx, r.y + 50, w, 16))
                    text(s, role, f.tiny, INK_DARK, (rx + 5, r.y + 51))
                    rx += w + 4
                draw_wrapped(s, finding, f.tiny, INK_DARK, (r.x + 10, r.y + 70, r.width - 18, 76), line_spacing=0)
                col = (24, 120, 60) if st == "VERIFIED" else (180, 40, 50)
                stamp = f.tiny.render(st, True, col)
                stamp = pygame.transform.rotozoom(stamp, 12, 1.0)
                s.blit(stamp, (r.right - stamp.get_width() - 6, r.y + 46))
            else:
                text(s, "?", f.mega, (90, 70, 50), r.center, anchor="center")
                text(s, f"filed on Day {day + 1}", f.tiny, (60, 44, 30), (r.centerx, r.bottom - 22), anchor="midtop")
            pygame.draw.circle(s, (200, 40, 40), (r.centerx, r.y + 6), 6)
            pygame.draw.circle(s, (250, 140, 140), (r.centerx - 2, r.y + 4), 2)
        # red string pinned on top, pin to pin
        for a, b in D.EVIDENCE_LINKS:
            if a in state and b in state:
                pa = (rects[a].centerx, rects[a].y + 6)
                pb = (rects[b].centerx, rects[b].y + 6)
                mid = ((pa[0] + pb[0]) // 2, max(pa[1], pb[1]) + 18)
                pygame.draw.lines(s, (210, 30, 40), False, [pa, mid, pb], 2)
        # the hidden 14th card: all 13 sources verified -> the full paper
        if self.master_unlocked():
            mr = R(self.MASTER)
            bob = int(3 * math.sin(g.tick * 0.08))
            spr = g.sprites.get("master_file")
            if spr:
                s.blit(spr, spr.get_rect(center=(mr.centerx, mr.centery - 8 + bob)))
            else:
                folder = R(mr.x + 14, mr.y + 20 + bob, mr.width - 28, mr.height - 50)
                pygame.draw.rect(s, (30, 20, 12), folder.move(3, 4))
                pygame.draw.rect(s, (226, 206, 160), folder)
                pygame.draw.rect(s, (226, 206, 160), (folder.x, folder.y - 12, 70, 14))
                pygame.draw.rect(s, (190, 30, 40), folder.inflate(-30, -50), 3)
                text(s, "MASTER FILE", f.h2, (190, 30, 40), folder.center, anchor="center")
            lab = R(0, 0, 196, 22)
            lab.midbottom = (mr.centerx, mr.bottom + 4)
            pygame.draw.rect(s, (24, 16, 10), lab, border_radius=4)
            on = (g.tick // 30) % 2 == 0
            text(s, "MASTER FILE: CLICK TO READ", f.tiny, AMBER if on else PAPER_BG, lab.center, anchor="center")
        # achievements strip
        text(s, f"ACHIEVEMENTS {len(g.unlocked)}/{len(D.ACHIEVEMENTS)}", f.small, PAPER_BG, (58, 640))
        for i, (key, name, desc) in enumerate(D.ACHIEVEMENTS):
            if i % 5 == 0:
                ax = 238
            ay = 630 + (i // 5) * 28
            got = key in g.unlocked
            icon = g.sprites.get(f"badge_{key}")
            iw = 24 if icon else 0
            w = f.tiny.size(name)[0] + 16 + iw
            rr = R(ax, ay, w, 26)
            pygame.draw.rect(s, (170, 130, 240) if got else (50, 34, 24), rr, border_radius=4)
            if icon:
                s.blit(icon, (rr.x + 2, rr.y))
                if not got:
                    dim = pygame.Surface((26, 26), pygame.SRCALPHA)
                    dim.fill((40, 28, 20, 170))
                    s.blit(dim, (rr.x + 2, rr.y))
            text(s, name, f.tiny, INK_DARK if got else (120, 96, 70), (rr.x + iw + (w - iw) // 2, rr.centery),
                 anchor="center")
            ax += w + 6
        draw_button(s, self.BACK, "< BACK [ESC]", f.small, bg=(80, 30, 30), border=(220, 120, 120))


# ---------------------------------------------------------------------------
class Epilogue:
    """CHIP gets grounded: the thesis, as a conversation."""

    def __init__(self, g):
        self.g = g
        self.reset()

    def reset(self):
        self.i = 0
        self.age = 0.0

    def line(self):
        return D.EPILOGUE[self.i]

    def typing_done(self):
        return self.age * self.g.text_speed() >= len(self.line()[1])

    def advance(self):
        g = self.g
        if not self.typing_done():
            self.age = 999.0
            return
        g.sfx.play("click")
        if self.i + 1 < len(D.EPILOGUE):
            self.i += 1
            self.age = 0.0
        else:
            g.goto(g.open_ending, "THE NEXT MORNING", AMBER)

    def handle_key(self, key):
        if key in (pygame.K_RETURN, pygame.K_SPACE):
            self.advance()

    def handle_click(self, pos):
        self.advance()

    def update(self, dt):
        sp = self.g.text_speed()
        who, said = self.line()
        b, a = int(self.age * sp) // 3, int((self.age + dt) * sp) // 3
        if a != b and int((self.age + dt) * sp) < len(said):
            self.g.sfx.blip(who)
        self.age += dt

    def draw(self, s):
        g = self.g
        f = g.fonts
        bg = g.sprites.get("epilogue_bg")
        if bg:
            s.blit(bg, (0, 0))
            veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            veil.fill((0, 0, 0, 120))
            s.blit(veil, (0, 0))
        else:
            s.fill((10, 14, 12))
            for y in range(54, HEIGHT, 4):
                pygame.draw.line(s, (14, 20, 17), (0, y), (WIDTH, y), 1)
        text(s, "EPILOGUE  //  CHIP GETS GROUNDED", f.title, PHOSPHOR_GREEN, (WIDTH // 2, 76), anchor="midtop")
        who, said = self.line()
        talking = not self.typing_done()
        for cid, x in (("chip_grounded", 170), ("reyes", 870)):
            active = cid == who
            size = 240 if active else 200
            y = 150 if active else 176
            draw_portrait(s, g.sprites, cid, (x + (240 - size) // 2, y, size, size), g.tick,
                          "happy", talking=active and talking, border=PHOSPHOR_GREEN if active else PANEL_BORDER)
            if not active:
                shade = pygame.Surface((size, size), pygame.SRCALPHA)
                shade.fill((0, 0, 0, 120))
                s.blit(shade, (x + (240 - size) // 2, y))
            text(s, CAST[cid]["name"], f.h2, TEXT_LIGHT if active else TEXT_MUTED, (x + 120, 400), anchor="midtop")
            text(s, CAST[cid]["role"], f.tiny, TEXT_MUTED, (x + 120, 428), anchor="midtop")
        # ground symbol between them (the backdrop already shows one on CHIP's big screen)
        cx = WIDTH // 2
        if not bg:
            pygame.draw.line(s, AMBER, (cx, 220), (cx, 280), 4)
            for k, w in enumerate((40, 26, 12)):
                pygame.draw.line(s, AMBER, (cx - w, 280 + k * 12), (cx + w, 280 + k * 12), 4)
        box = R(90, 470, 1100, 150)
        draw_panel(s, box, bg=(16, 22, 20), border=PHOSPHOR_GREEN, border_w=3)
        text(s, CAST[who]["name"] + ":", f.h2, AMBER, (box.x + 24, box.y + 16))
        n = min(len(said), int(self.age * g.text_speed()))
        draw_wrapped(s, said[:n], f.body, TEXT_LIGHT, (box.x + 24, box.y + 52, box.width - 48, 90), line_spacing=4)
        text(s, f"{self.i + 1}/{len(D.EPILOGUE)}   [ENTER] continue", f.tiny, TEXT_MUTED,
             (box.right - 20, box.bottom - 22), anchor="topright")


# ---------------------------------------------------------------------------
class DifficultyPicker:
    def __init__(self, g):
        self.g = g
        names = list(D.DIFFICULTIES.keys())
        self.menu = MenuList([(n, (lambda n=n: g.start_game(difficulty=n))) for n in names] +
                             [("BACK", self.back)], WIDTH // 2 - 260, 220, 520, 54, 12)
        self.menu.sel = 1
        self.menu.sfx = g.sfx

    def back(self):
        self.g.sfx.play("click")
        self.g.scene = "MENU"

    def handle_key(self, key):
        if key == pygame.K_BACKSPACE:
            self.back()
            return
        self.menu.handle_key(key, self.g.sfx)

    def handle_click(self, pos):
        self.menu.handle_click(pos)

    def handle_motion(self, pos, buttons):
        self.menu.handle_motion(pos)

    def update(self, dt):
        pass

    def draw(self, s):
        g = self.g
        f = g.fonts
        s.fill(BG_DARK)
        text(s, "CHOOSE YOUR DIFFICULTY", f.title, AMBER, (WIDTH // 2, 120), anchor="midtop")
        text(s, "You can always ask Dr. Segal for help... unless you pick Expert.", f.small, TEXT_MUTED,
             (WIDTH // 2, 170), anchor="midtop")
        self.menu.draw(s, f.h2, g.tick, AMBER)
        names = list(D.DIFFICULTIES.keys())
        for i, (n, r) in enumerate(zip(names, self.menu.rects())):
            small = g.sprites.get(f"diff_{n.lower()}_s")
            if small:
                s.blit(small, small.get_rect(midright=(r.right - 14, r.centery)))
        if self.menu.sel < len(names):
            big = g.sprites.get(f"diff_{names[self.menu.sel].lower()}")
            if big:
                bob = int(4 * math.sin(g.tick * 0.07))
                s.blit(big, big.get_rect(center=(WIDTH // 2 - 420, 300 + bob)))
        if self.menu.sel < len(names):
            d = D.DIFFICULTIES[names[self.menu.sel]]
            box = R(WIDTH // 2 - 300, 500, 600, 90)
            draw_panel(s, box, bg=(30, 26, 20), border=AMBER)
            draw_wrapped(s, d["desc"], f.body, TEXT_LIGHT, box.inflate(-30, -24), line_spacing=3)
        draw_portrait(s, g.sprites, "prof", (WIDTH // 2 + 300, 220, 140, 140), g.tick, "happy", border=AMBER)


# ---------------------------------------------------------------------------
class Recap:
    """End-of-day research recap: the day's sources and the takeaway, right before the payroll ledger."""

    def __init__(self, g):
        self.g = g
        self.idx = 0
        self.age = 0.0

    def open(self, idx):
        self.idx = idx
        self.age = 0.0

    def keys(self):
        seen = []
        for t in self.g.shifts[self.idx].tickets:
            if t["source_key"] not in seen:
                seen.append(t["source_key"])
        return seen

    def next(self):
        g = self.g
        g.sfx.play("click")
        g.open_ledger(self.idx)

    def handle_key(self, key):
        if key in (pygame.K_RETURN, pygame.K_SPACE):
            self.next()

    def handle_click(self, pos):
        if R(WIDTH // 2 - 220, 642, 440, 52).collidepoint(pos):
            self.next()

    def update(self, dt):
        before = int(self.age / 0.35)
        self.age += dt
        if int(self.age / 0.35) != before and int(self.age / 0.35) <= len(self.keys()):
            self.g.sfx.play("paper")

    def draw(self, s):
        g = self.g
        f = g.fonts
        if not backdrop(g, s, "recap_bg", 80):
            s.fill((44, 30, 20))
        b = D.BRIEFINGS[self.idx]
        sh = g.shifts[self.idx]
        text(s, f"DAY {self.idx + 1} RESEARCH RECAP  //  {b['title']}", f.title, PAPER_BG, (WIDTH // 2, 70),
             anchor="midtop")
        text(s, f"{sh.score}/{len(sh.tickets)} correct calls today", f.small, (230, 200, 170), (WIDTH // 2, 112),
             anchor="midtop")
        keys = self.keys()
        n = len(keys)
        cw, ch = 280, 250
        total = n * cw + (n - 1) * 18
        x0 = WIDTH // 2 - total // 2
        shown = int(self.age / 0.35)
        for i, key in enumerate(keys):
            if i >= shown:
                break
            _k, name, tag, roles, _d, finding = D.EVIDENCE_BY_KEY[key]
            r = R(x0 + i * (cw + 18), 150, cw, ch)
            pygame.draw.rect(s, (20, 12, 8), r.move(4, 5))
            pygame.draw.rect(s, (236, 230, 212), r)
            pygame.draw.circle(s, (200, 40, 40), (r.centerx, r.y + 6), 6)
            text(s, name, f.body, INK_DARK, (r.x + 14, r.y + 20))
            text(s, tag, f.small, INK_MUTED, (r.x + 14, r.y + 44))
            rx = r.x + 14
            for role in roles:
                col = {"CLAIM": PHOSPHOR_GREEN, "RISK": ALERT_RED, "GUARDRAIL": AMBER}[role]
                w = f.tiny.size(role)[0] + 10
                pygame.draw.rect(s, col, (rx, r.y + 68, w, 18))
                text(s, role, f.tiny, INK_DARK, (rx + 5, r.y + 70))
                rx += w + 4
            draw_wrapped(s, finding, f.small, INK_DARK, (r.x + 14, r.y + 96, r.width - 28, 150), line_spacing=2)
        if shown > n:
            box = R(150, 430, 980, 170)
            draw_panel(s, box, bg=(30, 22, 26), border=(220, 120, 130), border_w=3)
            mood = "proud" if sh.score >= len(sh.tickets) - 1 else "concerned"
            draw_portrait(s, g.sprites, "prof", (box.x + 18, box.y + 18, 130, 130), g.tick, mood,
                          border=(220, 120, 130))
            text(s, f"{CAST['prof']['name']}: THE TAKEAWAY", f.small, (240, 150, 160), (box.x + 168, box.y + 18))
            draw_wrapped(s, D.TAKEAWAYS[self.idx], f.body, TEXT_LIGHT, (box.x + 168, box.y + 46, box.width - 190, 110),
                         line_spacing=4)
        label = "PAYROLL LEDGER [ENTER]"
        draw_button(s, (WIDTH // 2 - 220, 642, 440, 52), label, f.h2, bg=(26, 72, 48), border=PHOSPHOR_GREEN,
                    hot=shown > n, tick=g.tick)


# ---------------------------------------------------------------------------
class SupplyCloset:
    """Full game: spend your lab credits between days."""

    def __init__(self, g):
        self.g = g
        self.idx = 0
        self.sel = 0
        self.msg = ""

    def open(self, idx):
        self.idx = idx
        self.sel = 0
        self.msg = "Spend your credits, or save them for a better final rank."

    def rect(self, i):
        return R(120 + (i % 3) * 350, 170 + (i // 3) * 200, 330, 180)

    def tokens_useless(self):
        return self.g.diff()["hint"] in (0, None)

    def buy(self, i):
        g = self.g
        key, name, price, desc, once = D.SHOP[i]
        if key == "tokens" and self.tokens_useless():
            self.msg = ("Hints are already free on Story difficulty." if g.diff()["hint"] == 0
                        else "Expert difficulty has no hints, so tokens would be useless.")
            g.sfx.play("deny")
            return
        if once and g.owned(key):
            self.msg = f"You already own the {name.lower()}."
            g.sfx.play("deny")
            return
        if g.credits < price:
            self.msg = f"Not enough credits for the {name.lower()} ({price} CR)."
            g.sfx.play("deny")
            return
        g.credits -= price
        if key == "tokens":
            g.hint_tokens += 3
        else:
            g.purchases.add(key)
        if key == "cat":
            g.sfx.play("mew2")
        self.msg = f"Bought: {name}. Balance: {g.credits} CR."
        g.sfx.play("register")

    def next(self):
        g = self.g
        g.sfx.play("click")
        g.goto(lambda: g.open_daycard(self.idx + 1), f"DAY {self.idx + 2}", SHIFT_ACCENTS[self.idx + 1])

    def handle_key(self, key):
        if key == pygame.K_LEFT:
            self.sel = (self.sel - 1) % len(D.SHOP)
            self.g.sfx.play("hover")
        elif key == pygame.K_RIGHT:
            self.sel = (self.sel + 1) % len(D.SHOP)
            self.g.sfx.play("hover")
        elif key in (pygame.K_UP, pygame.K_DOWN):
            self.sel = (self.sel + 3) % len(D.SHOP)
            self.g.sfx.play("hover")
        elif key == pygame.K_SPACE:
            self.buy(self.sel)
        elif key == pygame.K_RETURN:
            self.next()

    def handle_click(self, pos):
        if R(WIDTH // 2 - 220, 642, 440, 52).collidepoint(pos):
            self.next()
            return
        for i in range(len(D.SHOP)):
            if self.rect(i).collidepoint(pos):
                self.sel = i
                self.buy(i)

    def handle_motion(self, pos, buttons):
        for i in range(len(D.SHOP)):
            if self.rect(i).collidepoint(pos) and self.sel != i:
                self.sel = i
                self.g.sfx.play("hover")

    def update(self, dt):
        pass

    def draw(self, s):
        g = self.g
        f = g.fonts
        bg = g.sprites.get("shop_bg")
        if bg:
            s.blit(bg, (0, 0))
            veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            veil.fill((0, 0, 0, 110))
            s.blit(veil, (0, 0))
        else:
            s.fill((26, 22, 30))
            for y in range(54, 720, 40):
                pygame.draw.line(s, (34, 30, 40), (0, y), (WIDTH, y), 2)
        text(s, "SUPPLY CLOSET", f.title, AMBER, (120, 76))
        text(s, f"LAB BALANCE: {g.credits} CR      HINT TOKENS: {g.hint_tokens}", f.h2, PHOSPHOR_GREEN,
             (WIDTH - 120, 84), anchor="topright")
        text(s, "click to buy, or arrows + SPACE.  ENTER when done.", f.small, TEXT_MUTED, (120, 124))
        for i, (key, name, price, desc, once) in enumerate(D.SHOP):
            r = self.rect(i)
            owned = once and g.owned(key)
            hot = i == self.sel
            draw_panel(s, r, bg=(40, 34, 26) if hot else (30, 28, 32), border=AMBER if hot else PANEL_BORDER)
            self.icon(s, key, (r.x + 50, r.y + 70))
            text(s, name, f.body, TEXT_LIGHT, (r.x + 100, r.y + 20))
            draw_wrapped(s, desc, f.small, TEXT_MUTED, (r.x + 100, r.y + 50, r.width - 116, 70), line_spacing=2)
            tag = "OWNED" if owned else f"{price} CR"
            col = PHOSPHOR_GREEN if owned else (AMBER if g.credits >= price else ALERT_RED)
            if key == "tokens" and self.tokens_useless():
                tag, col = ("HINTS ARE FREE" if g.diff()["hint"] == 0 else "NO HINTS ON EXPERT"), TEXT_MUTED
            text(s, tag, f.h2, col, (r.right - 16, r.bottom - 36), anchor="topright")
        if self.msg:
            mw = min(1040, f.body.size(self.msg)[0] + 28)
            pygame.draw.rect(s, (14, 12, 10), (106, 572, mw, 38), border_radius=4)
        draw_wrapped(s, self.msg, f.body, AMBER, (120, 580, 1040, 40))
        draw_button(s, (WIDTH // 2 - 220, 642, 440, 52), f"START DAY {self.idx + 2} [ENTER]", f.h2, bg=(26, 72, 48),
                    border=PHOSPHOR_GREEN)

    def icon(self, s, key, c):
        x, y = c
        spr = self.g.sprites.get("icon_" + key)
        if spr:
            s.blit(spr, spr.get_rect(center=(x, y)))
        elif key == "lens":
            pygame.draw.circle(s, (170, 130, 240), (x, y), 26, 4)
            pygame.draw.line(s, (170, 130, 240), (x + 18, y + 18), (x + 36, y + 36), 6)
        elif key == "tabs":
            pygame.draw.rect(s, (120, 70, 40), (x - 26, y - 30, 44, 60))
            for k, col in enumerate(((220, 80, 80), (80, 200, 120), (240, 190, 70))):
                pygame.draw.rect(s, col, (x + 18, y - 24 + k * 18, 10, 12))
        elif key == "tokens":
            for k in range(3):
                pygame.draw.circle(s, (240, 150, 160), (x - 18 + k * 18, y), 12)
                text(s, "?", self.g.fonts.small, INK_DARK, (x - 18 + k * 18, y), anchor="center")
        elif key == "coffee":
            pygame.draw.rect(s, (230, 226, 214), (x - 16, y - 16, 30, 32))
            pygame.draw.rect(s, (230, 226, 214), (x + 14, y - 8, 10, 16), 3)
            pygame.draw.rect(s, (90, 50, 30), (x - 12, y - 12, 22, 6))
        elif key == "plant":
            pygame.draw.rect(s, (150, 80, 50), (x - 14, y + 4, 28, 24))
            for dx, dy, w, h in ((-2, -30, 6, 34), (-12, -18, 6, 22), (8, -22, 6, 26)):
                pygame.draw.rect(s, (60, 170, 80), (x + dx, y + dy, w, h))
        elif key == "cat" and self.g.sprites.get("desk_cat_big"):
            spr = self.g.sprites["desk_cat_big"]
            s.blit(spr, spr.get_rect(center=(x, y)))
        elif key == "cat":
            fur = (236, 150, 70)
            pygame.draw.rect(s, fur, (x - 28, y - 4, 50, 22), border_radius=10)
            pygame.draw.rect(s, fur, (x + 12, y - 18, 22, 20), border_radius=6)
            pygame.draw.polygon(s, fur, [(x + 14, y - 16), (x + 17, y - 26), (x + 21, y - 16)])
            pygame.draw.polygon(s, fur, [(x + 25, y - 16), (x + 29, y - 26), (x + 32, y - 16)])
