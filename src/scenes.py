"""Non-shift screens: Boot (Intro + Background), Shift Briefings, Clearance Report, Reference Manual."""
import math
import pygame

from .config import (
    WIDTH, HEIGHT, BG_DARK, PANEL_BORDER, PHOSPHOR_GREEN, PHOSPHOR_DIM, AMBER, ALERT_RED, TEXT_LIGHT,
    TEXT_MUTED, SHIFT_ACCENTS, BTN_CENTER_WIDE, COPPER, LAB_CYAN, GRID_BLUE,
)
from . import ui
from .ui import R, draw_panel, draw_wrapped, text, draw_button
from .data import (BOOT_PAGES, IC_LIFECYCLE, BRIEFINGS, CONCLUSION_TEXT, CLOSING_LINE, APA_REFERENCES,
                   ANALOGIES, CHIP_INTRO, GLOSSARY, RULES, ENDINGS, ACHIEVEMENTS)
from .characters import CAST, draw_portrait


def draw_title_bg(g, s, accent=PHOSPHOR_GREEN):
    spr = g.sprites.get("title_bg")
    if spr:
        s.blit(spr, (0, 0))
        return
    s.fill(BG_DARK)
    # procedural die-trace backdrop
    for i in range(18):
        y = 70 + i * 36
        x0 = (i * 97) % 300
        c = ui.mix(BG_DARK, accent, 0.10)
        pygame.draw.line(s, c, (x0, y), (x0 + 260, y), 1)
        pygame.draw.line(s, c, (x0 + 260, y), (x0 + 290, y + 18), 1)
        pygame.draw.circle(s, c, (x0 + 290, y + 18), 3)
        x1 = WIDTH - 40 - (i * 61) % 260
        pygame.draw.line(s, c, (x1, y + 10), (x1 - 220, y + 10), 1)
        pygame.draw.circle(s, c, (x1, y + 10), 3)


# ---------------------------------------------------------------------------
class BootScene:
    def __init__(self, g):
        self.g = g
        self.page = 0
        self.age = 0.0

    def reset(self):
        self.page = 0
        self.age = 0.0

    def next(self):
        g = self.g
        g.sfx.play("click")
        if self.page == 0:
            g.goto(lambda: self._set_page(1), "BACKGROUND & CONTEXT", AMBER)
        else:
            g.after_boot()

    def _set_page(self, p):
        self.page = p
        self.age = 0.0

    def handle_key(self, key):
        if key in (pygame.K_RETURN, pygame.K_SPACE):
            self.next()
        elif key == pygame.K_BACKSPACE and self.page == 1:
            self.g.goto(lambda: self._set_page(0), "INTRODUCTION", PHOSPHOR_GREEN)

    def handle_click(self, pos):
        if R(BTN_CENTER_WIDE).collidepoint(pos):
            self.next()

    def update(self, dt):
        self.age += dt

    def draw(self, s):
        g = self.g
        f = g.fonts
        page = BOOT_PAGES[self.page]
        accent = PHOSPHOR_GREEN if self.page == 0 else AMBER
        dur = 2.5 * 55.0 / g.text_speed()
        draw_title_bg(g, s, accent)
        box = R(110, 78, 1060, 504)
        draw_panel(s, box, bg=(18, 24, 28), border=accent)
        text(s, page["kicker"], f.small, accent, (150, 96))
        text(s, f"{self.page + 1}/2", f.small, TEXT_MUTED, (box.right - 50, 96))
        text(s, page["title"], f.title, PHOSPHOR_GREEN, (150, 118))
        text(s, page["subtitle"], f.body, AMBER, (150, 164))
        pygame.draw.line(s, PANEL_BORDER, (150, 194), (box.right - 40, 194), 1)
        if self.page == 0:
            # type-on body for a live "terminal" feel (skips to full after 2.5 s)
            body = page["body"]
            n = len(body) if self.age > dur else int(len(body) * self.age / max(dur, 1e-6))
            draw_wrapped(s, body[:n], f.body, TEXT_LIGHT, (150, 212, 800, 340), line_spacing=6)
            talking = self.age < 3.5
            draw_portrait(s, g.sprites, "chip", (984, 214, 144, 144), g.tick, "happy", talking=talking,
                          border=PHOSPHOR_GREEN)
            bub = R(962, 372, 190, 120)
            pygame.draw.polygon(s, (232, 228, 214), [(1040, bub.y), (1056, bub.y - 14), (1072, bub.y)])
            draw_panel(s, bub, bg=(232, 228, 214), border=(130, 124, 108), radius=8)
            draw_wrapped(s, CHIP_INTRO, f.small, (24, 28, 32), bub.inflate(-16, -14), line_spacing=2)
        else:
            y = draw_wrapped(s, page["body"], f.body, TEXT_LIGHT, (150, 210, 980, 120), line_spacing=5)
            self.draw_compare(s, y + 10)
            text(s, page["lifecycle_label"], f.body, AMBER, (150, 420))
            self.draw_lifecycle(s, 452)
        draw_button(s, BTN_CENTER_WIDE, page["button"], f.h2, bg=(26, 72, 48), border=PHOSPHOR_GREEN,
                    hot=True, tick=g.tick)
        if self.page == 1:
            text(s, "[BACKSPACE] previous page", f.tiny, TEXT_MUTED, (WIDTH // 2, 672), anchor="midtop")

    def draw_chip(self, s, center):
        cx, cy = center
        tick = self.g.tick
        body = R(0, 0, 120, 120)
        body.center = (cx, cy)
        for i in range(8):
            o = -52 + i * 15
            for (x0, y0, x1, y1) in ((cx + o, body.top - 12, cx + o, body.top), (cx + o, body.bottom, cx + o, body.bottom + 12),
                                     (body.left - 12, cy + o, body.left, cy + o), (body.right, cy + o, body.right + 12, cy + o)):
                pygame.draw.line(s, (150, 160, 170), (x0, y0), (x1, y1), 3)
        draw_panel(s, body, bg=(26, 32, 38), border=PHOSPHOR_GREEN)
        inner = body.inflate(-36, -36)
        pygame.draw.rect(s, (14, 40, 30), inner)
        for k in range(5):
            yy = inner.top + 6 + k * 11
            on = ((tick // 10) + k) % 5 == 0
            pygame.draw.line(s, PHOSPHOR_GREEN if on else PHOSPHOR_DIM, (inner.left + 6, yy), (inner.right - 6, yy), 2)

    def draw_compare(self, s, y):
        f = self.g.fonts
        a = R(150, y, 470, 64)
        b = R(660, y, 470, 64)
        draw_panel(s, a, bg=(16, 40, 28), border=PHOSPHOR_GREEN)
        draw_panel(s, b, bg=(44, 16, 18), border=ALERT_RED)
        text(s, "SOFTWARE", f.small, PHOSPHOR_GREEN, (a.x + 14, a.y + 8))
        text(s, "BUG -> PATCH -> REDEPLOY  (minutes)", f.body, TEXT_LIGHT, (a.x + 14, a.y + 32))
        text(s, "SILICON AFTER TAPE-OUT", f.small, ALERT_RED, (b.x + 14, b.y + 8))
        text(s, "BUG -> WAFERS UNUSABLE  (no patch)", f.body, TEXT_LIGHT, (b.x + 14, b.y + 32))

    def draw_lifecycle(self, s, y):
        f = self.g.fonts
        w, gap = 226, 22
        x = 150
        for i, (num, l1, l2) in enumerate(IC_LIFECYCLE):
            r = R(x, y, w, 76)
            lit = (self.age * 2.0) > i
            draw_panel(s, r, bg=(30, 38, 30) if lit else (20, 24, 28), border=AMBER if lit else PANEL_BORDER)
            text(s, f"STAGE {num}", f.tiny, AMBER if lit else TEXT_MUTED, (r.x + 10, r.y + 8))
            text(s, l1, f.small, TEXT_LIGHT if lit else TEXT_MUTED, (r.x + 10, r.y + 28))
            text(s, l2, f.small, TEXT_LIGHT if lit else TEXT_MUTED, (r.x + 10, r.y + 48))
            if i < 3:
                ax = r.right + 3
                pygame.draw.polygon(s, AMBER if lit else PANEL_BORDER,
                                    [(ax, y + 30), (ax + 14, y + 38), (ax, y + 46)])
            x += w + gap


# ---------------------------------------------------------------------------
class BriefingScene:
    def __init__(self, g):
        self.g = g
        self.index = 0
        self.age = 0.0

    def set_index(self, i):
        self.index = i
        self.age = 0.0

    def start(self):
        g = self.g
        g.sfx.play("click")
        g.goto(lambda: g.open_shift(self.index), None, SHIFT_ACCENTS[self.index])

    def handle_key(self, key):
        if key in (pygame.K_RETURN, pygame.K_SPACE):
            self.start()

    def handle_click(self, pos):
        if R(BTN_CENTER_WIDE).collidepoint(pos):
            self.start()

    def update(self, dt):
        self.age += dt

    def draw(self, s):
        g = self.g
        f = g.fonts
        b = BRIEFINGS[self.index]
        accent = SHIFT_ACCENTS[self.index]
        if not ui.backdrop(g, s, "brief_bg", 90):
            draw_title_bg(g, s, accent)
        box = R(90, 76, 1100, 508)
        draw_panel(s, box, bg=(18, 24, 28), border=accent)
        text(s, "CORE ARGUMENT  //  SHIFT BRIEFING", f.small, TEXT_MUTED, (130, 94))
        text(s, f"SHIFT {b['num']} OF 4", f.h2, accent, (130, 118))
        text(s, b["title"], f.title, TEXT_LIGHT, (130, 146))
        self.draw_emblem(s, (box.right - 90, 150), accent)
        if self.index > 0:
            prev = g.shifts[self.index - 1]
            text(s, f"SHIFT {self.index} LOGGED: {prev.score}/{len(prev.tickets)} correct  |  WAFER {g.wafer}%",
                 f.small, PHOSPHOR_GREEN if prev.score == len(prev.tickets) else AMBER, (box.right - 160, 94),
                 anchor="topright")
        # mentor analogy (everyday terms)
        mood = "neutral"
        if self.index > 0:
            prev = g.shifts[self.index - 1]
            mood = "proud" if prev.score >= len(prev.tickets) - 1 else "concerned"
        draw_portrait(s, g.sprites, "prof", (130, 196, 72, 72), g.tick, mood,
                      talking=self.age < 2.5, border=AMBER)
        bub = R(218, 192, 932, 82)
        draw_panel(s, bub, bg=(232, 228, 214), border=(130, 124, 108), radius=8)
        pygame.draw.polygon(s, (232, 228, 214), [(bub.x, bub.y + 24), (bub.x - 12, bub.y + 34), (bub.x, bub.y + 44)])
        text(s, f"{CAST['prof']['name']} EXPLAINS:", f.tiny, (90, 50, 20), (bub.x + 12, bub.y + 6))
        draw_wrapped(s, ANALOGIES[self.index], f.small, (24, 28, 32), (bub.x + 12, bub.y + 24, bub.width - 24, 56),
                     line_spacing=2)
        rows = [("CLAIM", b["claim"], PHOSPHOR_GREEN),
                ("RISK / COUNTER", b["risk"], ALERT_RED),
                ("GUARDRAIL / REBUTTAL", b["guard"], AMBER)]
        y = 290
        for i, (tag, body, col) in enumerate(rows):
            lit = self.age * 2.2 > i
            tag_r = R(130, y, 220, 30)
            draw_panel(s, tag_r, bg=ui.mix((18, 24, 28), col, 0.22 if lit else 0.05), border=col if lit else PANEL_BORDER)
            text(s, tag, f.small, col if lit else TEXT_MUTED, tag_r.center, anchor="center")
            end = draw_wrapped(s, body, f.body, TEXT_LIGHT if lit else TEXT_MUTED, (370, y + 4, 780, 90), line_spacing=1)
            y = max(y + 40, end + 8)
        pygame.draw.line(s, PANEL_BORDER, (130, 530), (box.right - 40, 530), 1)
        text(s, "CONTROLS: " + b["controls"], f.small, accent, (130, 540))
        nums = [r[1] for r in RULES if r[0] == self.index]
        text(s, f"NEW IN YOUR RULEBOOK [B]: rules {nums[0]}-{nums[-1]}", f.small, AMBER, (130, 560))
        draw_button(s, BTN_CENTER_WIDE, f"BEGIN SHIFT {b['num']} [ENTER]", f.h2, bg=ui.mix((18, 24, 28), accent, 0.3),
                    border=accent, hot=True, tick=g.tick)

    def draw_emblem(self, s, c, accent):
        cx, cy = c
        i = self.index
        if i == 0:  # chip
            r = R(0, 0, 64, 64)
            r.center = c
            for k in range(5):
                o = -24 + k * 12
                pygame.draw.line(s, accent, (cx + o, r.top - 8), (cx + o, r.top), 2)
                pygame.draw.line(s, accent, (cx + o, r.bottom), (cx + o, r.bottom + 8), 2)
                pygame.draw.line(s, accent, (r.left - 8, cy + o), (r.left, cy + o), 2)
                pygame.draw.line(s, accent, (r.right, cy + o), (r.right + 8, cy + o), 2)
            draw_panel(s, r, bg=(20, 30, 26), border=accent)
            text(s, "RTL", self.g.fonts.small, accent, c, anchor="center")
        elif i == 1:  # op-amp
            pygame.draw.polygon(s, accent, [(cx - 30, cy - 34), (cx - 30, cy + 34), (cx + 36, cy)], 3)
            text(s, "+", self.g.fonts.h2, accent, (cx - 20, cy - 16), anchor="center")
            text(s, "-", self.g.fonts.h2, accent, (cx - 20, cy + 14), anchor="center")
        elif i == 2:  # shield
            pts = [(cx, cy - 38), (cx + 32, cy - 24), (cx + 26, cy + 16), (cx, cy + 38), (cx - 26, cy + 16), (cx - 32, cy - 24)]
            pygame.draw.polygon(s, accent, pts, 3)
            pygame.draw.lines(s, accent, False, [(cx - 14, cy), (cx - 3, cy + 12), (cx + 16, cy - 12)], 4)
        else:  # tower
            ui.draw_fallback_substation(s, (cx - 50, cy - 50, 100, 100), alert=False, tick=self.g.tick)


# ---------------------------------------------------------------------------
class ReportScene:
    BTN_REFS = (40, 604, 380, 56)
    BTN_EVID = (450, 604, 380, 56)
    BTN_REPLAY = (860, 604, 380, 56)

    def __init__(self, g):
        self.g = g
        self.age = 0.0

    def reset(self):
        self.age = 0.0

    def handle_key(self, key):
        if key in (pygame.K_RETURN, pygame.K_SPACE):
            self.replay()
        elif key == pygame.K_m:
            self.g.sfx.play("click")
            self.g.to_main_menu()

    def handle_click(self, pos):
        if R(self.BTN_EVID).collidepoint(pos):
            self.g.sfx.play("click")
            self.g.push_overlay("EVID")
        elif R(self.BTN_REFS).collidepoint(pos):
            self.g.sfx.play("click")
            self.g.push_overlay("REFS")
        elif R(self.BTN_REPLAY).collidepoint(pos):
            self.replay()

    def replay(self):
        g = self.g
        g.sfx.play("click")
        g.open_credits()

    def update(self, dt):
        self.age += dt

    def clearance(self):
        g = self.g
        total = sum(sh.score for sh in g.shifts)
        n = sum(len(sh.tickets) for sh in g.shifts)
        if total >= n - 2 and g.wafer >= 50 and g.grid >= 50:
            return total, n, "CLEARED", "CLEARED FOR TAPE-OUT", (80, 225, 130)
        if total >= n // 2:
            return total, n, "CONDITIONAL", "CONDITIONAL CLEARANCE: REWORK FLAGGED", AMBER
        return total, n, "HELD", "TAPE-OUT HELD: VERIFICATION FAILED", ALERT_RED

    def draw(self, s):
        g = self.g
        f = g.fonts
        draw_title_bg(g, s, PHOSPHOR_GREEN)
        box = R(40, 70, 1200, 522)
        draw_panel(s, box, bg=(18, 24, 28), border=PHOSPHOR_GREEN)
        text(s, "CONCLUSION", f.small, TEXT_MUTED, (70, 86))
        text(s, "FINAL CLEARANCE REPORT", f.title, PHOSPHOR_GREEN, (70, 106))
        draw_wrapped(s, CONCLUSION_TEXT, f.body, TEXT_LIGHT, (70, 158, 600, 420), line_spacing=4)
        # right column: stats
        x0 = 712
        pygame.draw.line(s, PANEL_BORDER, (x0 - 20, 150), (x0 - 20, 572), 1)
        text(s, "SHIFT LOG", f.small, AMBER, (x0, 156))
        y = 180
        accents = SHIFT_ACCENTS
        for i, sh in enumerate(g.shifts):
            col = accents[i]
            text(s, f"S{i + 1}  {sh.title}", f.tiny, col, (x0, y))
            text(s, f"{sh.score}/{len(sh.tickets)}", f.small, TEXT_LIGHT, (x0 + 470, y), anchor="topright")
            for k in range(len(sh.tickets)):
                c = PANEL_BORDER
                if k < len(sh.results):
                    c = PHOSPHOR_GREEN if sh.results[k] else ALERT_RED
                pygame.draw.rect(s, c, (x0 + k * 22, y + 18, 18, 10), border_radius=2)
            y += 34
        ui.draw_bar(s, (x0, y + 6, 470, 18), g.wafer / 100.0, f.small, "WAFER INTEGRITY")
        ui.draw_bar(s, (x0, y + 56, 470, 18), g.grid / 100.0, f.small, "GRID STABILITY")
        total, n, word, verdict, vcol = self.clearance()
        text(s, f"OVERALL VERIFICATION SCORE: {total} / {n}", f.h2, TEXT_LIGHT, (x0, y + 100))
        fnd, tot = g.faults()
        dfd, dtot = g.diffs()
        text(s, f"EVIDENCE {g.verified_sources()}/13   FAULTS {fnd}/{tot}   CONTRADICTIONS {dfd}/{dtot}",
             f.small, (170, 130, 240), (x0, y + 128))
        text(s, f"CITATIONS {g.total_citations()}   LAB {g.credits} CR   ACHIEVEMENTS {len(g.unlocked)}/{len(ACHIEVEMENTS)}",
             f.small, (170, 130, 240), (x0, y + 148))
        spr = g.sprites.get("stamp_" + word.lower())
        stamp = ui.build_stamp_surface(word, vcol, f.stamp, spr)
        ui.draw_stamp(s, stamp, (x0 + 400, y + 238), self.age, tilt=-4)
        rank = next(r for thr, r in ENDINGS if total >= thr)

        text(s, "RANK: " + rank, f.small, AMBER, (x0, y + 170))
        badge = g.sprites.get("inspector_badge_small")
        if word == "CLEARED" and badge is not None and self.age > 0.8:
            s.blit(badge, (x0, y + 196))
            text(s, "BADGE EARNED", f.tiny, PHOSPHOR_GREEN, (x0 + 84, y + 206))
            text(s, "Lead Verification", f.tiny, TEXT_MUTED, (x0 + 84, y + 226))
            text(s, "Inspector", f.tiny, TEXT_MUTED, (x0 + 84, y + 244))
        draw_button(s, self.BTN_REFS, f"REFERENCES ({len(APA_REFERENCES)}) [R]", f.h2, bg=(60, 46, 20), border=AMBER)
        draw_button(s, self.BTN_EVID, "EVIDENCE BOARD [E]", f.h2, bg=(60, 40, 26), border=(200, 40, 40))
        draw_button(s, self.BTN_REPLAY, "CREDITS [ENTER]", f.h2, bg=(26, 72, 48), border=PHOSPHOR_GREEN,
                    hot=self.age > 2.0, tick=g.tick)
        draw_wrapped(s, CLOSING_LINE + "  Thank you for watching!  Deokho Kim, University of Utah",
                     f.small, TEXT_MUTED, (70, 670, 1140, 40), line_spacing=2)


# ---------------------------------------------------------------------------
class RefsScene:
    BACK = (1060, 84, 140, 36)
    PAPER = (790, 84, 260, 36)

    def __init__(self, g):
        self.g = g
        self.scroll = 0
        self.content_h = 0

    def max_scroll(self):
        return max(0, self.content_h - 540)

    def handle_key(self, key):
        if key == pygame.K_DOWN:
            self.scroll = min(self.max_scroll(), self.scroll + 40)
        elif key == pygame.K_UP:
            self.scroll = max(0, self.scroll - 40)
        elif key in (pygame.K_PAGEDOWN,):
            self.scroll = min(self.max_scroll(), self.scroll + 300)
        elif key in (pygame.K_PAGEUP,):
            self.scroll = max(0, self.scroll - 300)

    def wheel(self, dy):
        self.scroll = max(0, min(self.max_scroll(), self.scroll - dy * 35))

    def handle_click(self, pos):
        if R(self.BACK).collidepoint(pos):
            self.g.pop_overlay()
        elif R(self.PAPER).collidepoint(pos):
            self.g.open_paper()

    def update(self, dt):
        pass

    def draw(self, s):
        g = self.g
        f = g.fonts
        s.fill(BG_DARK)
        box = R(60, 70, 1160, 628)
        draw_panel(s, box, bg=(18, 22, 26), border=AMBER)
        text(s, f"REFERENCES  //  APA 7  //  {len(APA_REFERENCES)} SOURCES", f.h2, AMBER, (84, 86))
        text(s, "wheel / arrow keys to scroll   [R] or [ESC] to close", f.small, TEXT_MUTED, (84, 116))
        draw_button(s, self.PAPER, "READ THE FULL PAPER", f.small, bg=(26, 72, 48), border=PHOSPHOR_GREEN,
                    hot=True, tick=g.tick)
        draw_button(s, self.BACK, "< BACK [ESC]", f.small, bg=(60, 46, 20), border=AMBER)
        clip = R(84, 142, 1100, 544)
        s.set_clip(clip)
        y0 = clip.y - self.scroll
        y = y0
        for ref in APA_REFERENCES:
            # APA hanging indent: first line full width, continuation lines indented
            first_line = ui.wrap_lines(ref, f.small, 1060)[0]
            text(s, first_line, f.small, TEXT_LIGHT, (clip.x, y))
            y += f.small.get_linesize() + 2
            rest = ref[len(first_line):].strip()
            if rest:
                for ln in ui.wrap_lines(rest, f.small, 1060 - 36):
                    text(s, ln, f.small, TEXT_LIGHT, (clip.x + 36, y))
                    y += f.small.get_linesize() + 2
            y += 10
        self.content_h = y - y0
        s.set_clip(None)
        if self.max_scroll() > 0:
            track = R(1196, 142, 6, 544)
            pygame.draw.rect(s, (30, 36, 42), track)
            frac = self.scroll / self.max_scroll()
            hh = max(40, int(544 * 544 / max(544, self.content_h)))
            pygame.draw.rect(s, AMBER, (1196, 142 + int((544 - hh) * frac), 6, hh))


# ---------------------------------------------------------------------------
class GlossaryScene:
    BACK = (960, 84, 140, 36)

    def __init__(self, g):
        self.g = g

    def handle_key(self, key):
        pass

    def handle_click(self, pos):
        if R(self.BACK).collidepoint(pos):
            self.g.pop_overlay()

    def wheel(self, dy):
        pass

    def update(self, dt):
        pass

    def draw(self, s):
        g = self.g
        f = g.fonts
        s.fill(BG_DARK)
        box = R(40, 70, 1200, 628)
        draw_panel(s, box, bg=(18, 22, 26), border=(170, 130, 240))
        text(s, "GLOSSARY  //  JARGON, DECODED", f.h2, (170, 130, 240), (70, 86))
        text(s, "[H] or [ESC] to close", f.small, TEXT_MUTED, (70, 116))
        draw_button(s, self.BACK, "< BACK [ESC]", f.small, bg=(40, 30, 56), border=(170, 130, 240))
        draw_portrait(s, g.sprites, "prof", (1130, 84, 80, 80), g.tick, "happy", border=AMBER)
        half = (len(GLOSSARY) + 1) // 2
        for col in range(2):
            x = 70 + col * 580
            y = 150
            for term, desc in GLOSSARY[col * half:(col + 1) * half]:
                text(s, term, f.small, AMBER, (x, y))
                y = draw_wrapped(s, desc, f.small, TEXT_LIGHT, (x + 16, y + 20, 540, 60), line_spacing=1) + 10
