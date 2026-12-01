"""Game state machine + async main loop (pygbag-ready: one `await asyncio.sleep(0)` per frame).

Base scenes: INTRO (opening credits) -> MENU -> DIFFICULTY -> PROLOGUE -> BOOT (intro + background)
-> per day: NEWS -> BRIEF -> SHIFT -> RECAP -> LEDGER -> SHOP -> ... -> EPILOGUE -> ENDING -> REPORT -> CREDITS.
Overlays sit on a stack above the base scene: PAUSE, HOWTO, SETTINGS, RULES, REFS, GLOSS, EVID, PAPER.
"""
import asyncio
import pygame

from .config import (
    WIDTH, HEIGHT, FPS, TITLE, HUD_BG, PANEL_BORDER, PHOSPHOR_GREEN, AMBER, TEXT_LIGHT,
    TEXT_MUTED, BTN_REFS, BTN_TIMER, BTN_GLOSS, BTN_RULES, BTN_EVID, TIMER_GOAL_SECONDS, WAFER_PENALTY, GRID_PENALTY,
    SHIFT_ACCENTS,
)
from . import ui
from .ui import R, draw_panel, text
from .assets import Fonts, load_all_sprites
from .audio import init_mixer, Sfx, Music, AMBIENCE, render_ambience
from .shifts import build_shifts
from .scenes import BootScene, BriefingScene, ReportScene, RefsScene, GlossaryScene
from .menus import (MainMenu, HowTo, Settings, Pause, Rulebook, Newspaper, Ledger, EvidenceBoard, Epilogue,
                    DifficultyPicker, Recap, SupplyCloset)
from .story import OpeningCredits, Prologue, Ending, EndCredits, PaperReader, DayCard
from . import data as D

BREADCRUMB = ["INTRO", "BKGD", "DAY1", "DAY2", "DAY3", "DAY4", "CONCL", "REFS"]
INFO_OVERLAYS = ("RULES", "REFS", "GLOSS", "EVID")
CINEMATIC = ("INTRO", "PROLOGUE", "CREDITS", "DAYCARD")     # full-screen scenes: no HUD, ESC skips


class Game:
    def __init__(self):
        pygame.init()
        init_mixer()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.canvas = pygame.Surface((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.fonts = Fonts()
        self.sprites = {}
        self._load_t0 = pygame.time.get_ticks()
        self.draw_loading(0.0, "warming up the inspection desk")
        load_all_sprites(lambda d, n: self.draw_loading(0.85 * d / n, f"loading pixel art  {d}/{n}")
                         if d % 3 == 0 or d == n else None, into=self.sprites)
        self.draw_loading(0.88, "tuning the synthesizers")
        self.sfx = Sfx()
        self.draw_loading(1.0, "grounding CHIP")
        self.music = Music()
        self.ambience = Music(AMBIENCE, render_ambience, volume=0.95)
        self.scanlines = ui.make_scanlines()
        self.transition = ui.Transition()
        self.dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.dim.fill((4, 6, 8, 178))

        self.settings = {"sound": True, "music": True, "scanlines": True, "shake": True, "text_speed": 0,
                         "tutorial": True}
        self.difficulty = "INSPECTOR"
        self.purchases = set()
        self.hint_tokens = 0
        self.tutorial_done = False
        self.show_timer = True
        self.start_ticks = pygame.time.get_ticks()
        self.tick = 0
        self.phase = 0.0
        self.shake = 0.0
        self.running = True

        self.wafer = 100
        self.grid = 100
        self.credits = D.START_CREDITS
        self.max_day = -1
        self.evidence_state = {}
        self.tools_used = set()
        self.unlocked = []
        self.toasts = []
        self.asked = set()
        self.shifts = build_shifts(self)
        self.scenes = {
            "MENU": MainMenu(self), "BOOT": BootScene(self), "NEWS": Newspaper(self),
            "BRIEF": BriefingScene(self), "LEDGER": Ledger(self), "REPORT": ReportScene(self),
            "EPILOGUE": Epilogue(self), "DIFFICULTY": DifficultyPicker(self), "RECAP": Recap(self),
            "SHOP": SupplyCloset(self), "INTRO": OpeningCredits(self), "PROLOGUE": Prologue(self),
            "ENDING": Ending(self), "CREDITS": EndCredits(self), "DAYCARD": DayCard(self),
        }
        self.boot = self.scenes["BOOT"]
        self.briefing = self.scenes["BRIEF"]
        self.report = self.scenes["REPORT"]
        self.refs = RefsScene(self)
        self.gloss = GlossaryScene(self)
        self.overlay_objs = {
            "PAUSE": Pause(self), "HOWTO": HowTo(self), "SETTINGS": Settings(self),
            "RULES": Rulebook(self), "REFS": self.refs, "GLOSS": self.gloss, "EVID": EvidenceBoard(self),
            "PAPER": PaperReader(self),
        }
        self.overlays = []
        self.scene = "INTRO"
        self.shift_idx = 0

    # ----- settings helpers -----
    def text_speed(self):
        idx = self.settings["text_speed"]
        return [55.0, 120.0, 100000.0][idx]

    def music_track(self):
        sc = self.scene
        if sc == "INTRO":
            return None
        if sc in ("MENU", "BOOT"):
            return "menu"
        if sc == "PROLOGUE":
            return "prologue"
        if sc == "ENDING":
            return "somber" if self.scenes["ENDING"].kind == "HELD" else "epilogue"
        if sc == "CREDITS":
            return "credits"
        if sc == "DAYCARD":
            return f"day{self.scenes['DAYCARD'].day + 1}"
        if sc in ("NEWS", "LEDGER", "SHOP", "RECAP", "DIFFICULTY"):
            return "news" if sc != "DIFFICULTY" else "menu"
        if sc in ("EPILOGUE", "REPORT"):
            return "epilogue"
        if sc == "BRIEF":
            return f"day{self.briefing.index + 1}"
        return f"day{self.shift_idx + 1}"

    def update_music(self):
        m = self.music
        m.enabled = self.settings["music"]
        duck = bool(self.overlays)
        if self.scene == "SHIFT":
            sh = self.shifts[self.shift_idx]
            duck = duck or sh.arrival
        if self.scene == "EPILOGUE":
            duck = True
        m.duck = duck
        m.play(self.music_track())
        amb = None
        if self.scene == "SHIFT" and self.settings["sound"]:
            sh = self.shifts[self.shift_idx]
            amb = ["cleanroom", "bench", "lab", "control"][self.shift_idx]
            if self.shift_idx == 3 and sh.t["detector"][1] == "alert" and not sh.decided and not sh.arrival:
                amb = "alarm"
        self.ambience.duck = bool(self.overlays)
        self.ambience.play(amb)

    def quit(self):
        self.running = False

    def draw_loading(self, frac, label):
        """Startup loading screen: logo, a ground symbol, and a progress bar of the real loading steps."""
        try:
            pygame.event.pump()
        except Exception:
            pass
        s = self.screen
        f = self.fonts
        s.fill((8, 10, 12))
        logo = self.sprites.get("logo_grounded")
        if logo:
            s.blit(logo, logo.get_rect(center=(WIDTH // 2, 270)))
        else:
            ui.text(s, "GROUNDED", f.mega, PHOSPHOR_GREEN, (WIDTH // 2, 220), anchor="midtop")
        bar = R(WIDTH // 2 - 260, 430, 520, 18)
        pygame.draw.rect(s, (40, 48, 56), bar, 2)
        pygame.draw.rect(s, PHOSPHOR_GREEN, (bar.x + 4, bar.y + 4, int((bar.width - 8) * frac), bar.height - 8))
        dots = "." * (1 + (pygame.time.get_ticks() // 300) % 3)
        ui.text(s, "LOADING" + dots, f.h2, AMBER, (bar.x, bar.y - 38))
        ui.text(s, f"{int(frac * 100)}%", f.h2, AMBER, (bar.right, bar.y - 38), anchor="topright")
        ui.text(s, label, f.small, (120, 130, 140), (WIDTH // 2, bar.bottom + 16), anchor="midtop")
        ui.text(s, "a game by Deokho Kim", f.tiny, (80, 88, 96), (WIDTH // 2, HEIGHT - 40), anchor="midtop")
        try:
            pygame.display.flip()
        except Exception:
            pass

    def diff(self):
        return D.DIFFICULTIES[self.difficulty]

    def owned(self, item):
        return item in self.purchases

    def lens_radius(self):
        r = self.diff()["lens"]
        return int(r * 1.4) if self.owned("lens") else r

    # ----- run lifecycle -----
    def reset_run(self):
        self.wafer = 100
        self.grid = 100
        self.credits = D.START_CREDITS
        self.max_day = -1
        self.evidence_state = {}
        self.tools_used = set()
        self.unlocked = []
        self.toasts = []
        self.asked = set()
        self.purchases = set()
        self.hint_tokens = 0
        self.tutorial_done = False
        for sh in self.shifts:
            sh.reset()
        self.shift_idx = 0
        self.boot.reset()
        self.report.reset()
        self.refs.scroll = 0
        self.overlays = []

    def start_game(self, difficulty=None):
        self.sfx.play("click")
        if difficulty is not None:
            self.difficulty = difficulty

        def go():
            self.reset_run()
            self.scenes["PROLOGUE"].reset()
            self.scene = "PROLOGUE"
            self.start_ticks = pygame.time.get_ticks()
        self.goto(go, f"NEW GAME // {self.difficulty}", PHOSPHOR_GREEN)

    def after_prologue(self):
        self.goto(lambda: setattr(self, "scene", "BOOT"), "INTRODUCTION", PHOSPHOR_GREEN)

    def open_difficulty(self):
        self.sfx.play("click")
        self.scene = "DIFFICULTY"

    def after_boot(self):
        self.goto(lambda: self.open_daycard(0), "DAY 1", PHOSPHOR_GREEN)

    def after_ledger(self, idx):
        if idx < 3:
            def go():
                self.scenes["SHOP"].open(idx)
                self.scene = "SHOP"
            self.goto(go, "SUPPLY CLOSET", AMBER)
        else:
            self.goto(self.open_epilogue, "EPILOGUE", PHOSPHOR_GREEN)

    def to_main_menu(self):
        def go():
            self.reset_run()
            self.scene = "MENU"
        self.overlays = []
        self.goto(go, "MAIN MENU", PHOSPHOR_GREEN)

    def goto(self, setup, label=None, accent=PHOSPHOR_GREEN):
        self.sfx.play("whoosh")
        self.transition.start(setup, label or "", accent)

    def open_daycard(self, day):
        self.scenes["DAYCARD"].open(day)
        self.scene = "DAYCARD"

    def open_news(self, day):
        self.scenes["NEWS"].set_day(day)
        self.scene = "NEWS"

    def open_briefing(self, i):
        self.max_day = max(self.max_day, i)
        self.briefing.set_index(i)
        self.scene = "BRIEF"

    def open_shift(self, i):
        self.shift_idx = i
        self.scene = "SHIFT"

    def open_report(self):
        self.report.reset()
        self.check_achievements(final=True)
        self.sfx.play("fanfare")
        self.scene = "REPORT"

    def open_epilogue(self):
        self.scenes["EPILOGUE"].reset()
        self.scene = "EPILOGUE"

    def open_ending(self):
        self.scenes["ENDING"].open(self.report.clearance()[2])
        self.scene = "ENDING"

    def open_credits(self):
        def go():
            self.scenes["CREDITS"].reset()
            self.scene = "CREDITS"
        self.goto(go, "CREDITS", AMBER)

    def open_paper(self):
        self.sfx.play("found")
        self.push_overlay("PAPER")

    # ----- evidence, tools, achievements, toasts -----
    def toast(self, msg, color=AMBER, icon=None):
        self.toasts.append([msg, color, 0.0, icon])

    def file_evidence(self, key, verified, ticket):
        prev = self.evidence_state.get(key)
        state = "VERIFIED" if (verified or prev == "VERIFIED") else "DISPUTED"
        self.evidence_state[key] = state
        if prev != state:
            name = D.EVIDENCE_BY_KEY[key][1]
            self.toast(f"EVIDENCE {'FILED' if not prev else 'UPDATED'}: {name} [E]",
                       PHOSPHOR_GREEN if state == "VERIFIED" else (240, 120, 140))
        self.check_achievements()

    def use_tool(self, name):
        if name not in self.tools_used:
            self.tools_used.add(name)
            self.check_achievements()

    def diffs(self):
        found = sum(len(sh.diffs) for sh in self.shifts)
        return found, len(D.DISCREPANCIES)

    def verified_sources(self):
        return sum(1 for v in self.evidence_state.values() if v == "VERIFIED")

    def check_achievements(self, final=False):
        conds = {
            "faults": self.faults()[0] >= self.faults()[1],
            "diffs": self.diffs()[0] >= self.diffs()[1],
            "tools": D.ALL_TOOLS <= self.tools_used,
            "leak": self.shifts[2].leak_approved,
            "asker": len(self.asked) >= 15,
            "probe": sum(len(sh.probes) for sh in self.shifts) >= 5,
        }
        if final:
            false_rejects = sum(1 for sh in self.shifts for r, c in zip(sh.results, sh.choices)
                                if not r and c == sh.verbs[1])
            conds.update({
                "zero": self.total_citations() == 0,
                "papers": self.verified_sources() >= len(D.EVIDENCE),
                "trust": false_rejects == 0 and all(len(sh.results) == len(sh.tickets) for sh in self.shifts),
                "rich": self.credits >= 400,
            })
        for key, ok in conds.items():
            if ok and key not in self.unlocked:
                self.unlocked.append(key)
                name = next(a[1] for a in D.ACHIEVEMENTS if a[0] == key)
                self.toast(f"ACHIEVEMENT UNLOCKED: {name}", (170, 130, 240), icon=f"badge_{key}_big")
                self.sfx.play("jingle")

    def ledger_lines(self, sh):
        lines = []
        pay = self.diff()["pay"]
        fine = self.diff()["fine"]
        lines.append((f"Correct stamps   {sh.score} x {pay}", sh.score * pay))
        nf = len(sh.found)
        lines.append((f"Faults tagged    {nf} x {D.BONUS_TAG}", nf * D.BONUS_TAG))
        nd = len(sh.diffs)
        lines.append((f"Contradictions   {nd} x {D.BONUS_DIFF}", nd * D.BONUS_DIFF))
        npb = len(sh.probes)
        if npb:
            lines.append((f"Probe findings   {npb} x {D.BONUS_PROBE}", npb * D.BONUS_PROBE))
        if sh.citations:
            lines.append(("Citation #1 (warning)", 0))
            if sh.citations > 1 and fine:
                lines.append((f"Citations        {sh.citations - 1} x {fine}", -(sh.citations - 1) * fine))
        for name, cost in D.DAILY_EXPENSES:
            lines.append((name, -cost))
        return lines

    def shift_finished(self):
        idx = self.shift_idx

        def go_recap():
            self.scenes["RECAP"].open(idx)
            self.scene = "RECAP"
        self.goto(go_recap, f"DAY {idx + 1} RESEARCH RECAP", AMBER)

    def open_ledger(self, idx):
        sh = self.shifts[idx]
        lines = self.ledger_lines(sh)
        before = self.credits
        self.credits = before + sum(a for _, a in lines)

        def go():
            self.scenes["LEDGER"].open(idx, lines, before, self.credits)
            self.scene = "LEDGER"
        self.goto(go, f"END OF DAY {idx + 1}", AMBER)

    def faults(self):
        found = sum(len(sh.found) for sh in self.shifts)
        total = sum(1 for sh in self.shifts for t in sh.tickets if t["hunt"][1])
        return found, total

    def total_citations(self):
        return sum(sh.citations for sh in self.shifts)

    def damage(self, stat):
        if stat == "grid":
            self.grid = max(0, self.grid - GRID_PENALTY)
        else:
            self.wafer = max(0, self.wafer - WAFER_PENALTY)
        if self.settings["shake"]:
            self.shake = 0.35

    # ----- overlays -----
    def push_overlay(self, name):
        if self.overlays and self.overlays[-1] == name:
            return
        if self.overlays and self.overlays[-1] in INFO_OVERLAYS and name in INFO_OVERLAYS:
            self.overlays[-1] = name
        else:
            self.overlays.append(name)
        obj = self.overlay_objs[name]
        if hasattr(obj, "opened"):
            obj.opened()

    def pop_overlay(self):
        if self.overlays:
            self.overlays.pop()
            self.sfx.play("click")

    def toggle_overlay(self, name):
        self.sfx.play("click")
        if self.overlays and self.overlays[-1] == name:
            self.pop_overlay()
        else:
            self.push_overlay(name)

    # ----- routing -----
    def base(self):
        if self.scene == "SHIFT":
            return self.shifts[self.shift_idx]
        return self.scenes[self.scene]

    def active(self):
        if self.overlays:
            return self.overlay_objs[self.overlays[-1]]
        return self.base()

    def section_index(self):
        if self.overlays and self.overlays[-1] == "REFS":
            return 7
        if self.scene == "MENU":
            return -1
        if self.scene == "BOOT":
            return self.boot.page
        if self.scene == "SHIFT":
            return 2 + self.shift_idx
        if self.scene == "BRIEF":
            return 2 + self.briefing.index
        if self.scene == "NEWS":
            return 2 + self.scenes["NEWS"].day
        if self.scene == "DAYCARD":
            return 2 + self.scenes["DAYCARD"].day
        if self.scene == "LEDGER":
            return 2 + self.scenes["LEDGER"].idx
        if self.scene in ("SHOP", "RECAP"):
            return 2 + self.scenes[self.scene].idx
        if self.scene in ("DIFFICULTY", "INTRO", "PROLOGUE", "CREDITS"):
            return -1
        return 6  # EPILOGUE / ENDING / REPORT = conclusion

    def hud_mode(self):
        """'none' for cinematic scenes, 'menu' for the title screens, 'full' in the game."""
        if self.scene in CINEMATIC and not self.overlays:
            return "none"
        if self.scene in ("MENU", "DIFFICULTY"):
            return "menu"
        return "full"

    # ----- input -----
    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            return
        if self.transition.active and not self.transition.fired:
            return
        act = self.active()
        mode = self.hud_mode()
        if mode == "none":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    act.skip()
                else:
                    act.handle_key(event.key)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                act.handle_click(event.pos)
            return
        if event.type == pygame.KEYDOWN:
            key = event.key
            sh = self.shifts[self.shift_idx] if (self.scene == "SHIFT" and not self.overlays) else None
            if key == pygame.K_ESCAPE:
                if self.overlays:
                    top = self.overlay_objs[self.overlays[-1]]
                    if not (hasattr(top, "on_escape") and top.on_escape()):
                        self.pop_overlay()
                elif sh is not None and sh.hunt_open:
                    sh.close_hunt()
                elif sh is not None and sh.mini is not None:
                    sh.close_mini()
                elif sh is not None and sh.note_open:
                    sh.note_open = False
                    self.sfx.play("paper")
                elif self.scene == "DIFFICULTY":
                    self.scenes["DIFFICULTY"].back()
                elif self.scene != "MENU":
                    self.sfx.play("click")
                    self.push_overlay("PAUSE")
            elif key == pygame.K_t and not (self.overlays and self.overlays[-1] == "SETTINGS"):
                if event.mod & pygame.KMOD_SHIFT:
                    self.start_ticks = pygame.time.get_ticks()
                else:
                    self.show_timer = not self.show_timer
            elif key == pygame.K_h:
                self.toggle_overlay("GLOSS")
            elif key == pygame.K_r:
                self.toggle_overlay("REFS")
            elif key == pygame.K_b:
                self.toggle_overlay("RULES")
            elif key == pygame.K_e and mode == "full":
                self.toggle_overlay("EVID")
            else:
                act.handle_key(key)
        elif event.type == pygame.MOUSEWHEEL:
            if hasattr(act, "wheel"):
                act.wheel(event.y)
            elif hasattr(act, "handle_wheel"):
                act.handle_wheel(event.y)
        elif event.type == pygame.MOUSEMOTION:
            if hasattr(act, "handle_motion"):
                act.handle_motion(event.pos, getattr(event, "buttons", (0, 0, 0)))
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if hasattr(act, "handle_up"):
                act.handle_up(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if R(BTN_REFS).collidepoint(pos):
                self.toggle_overlay("REFS")
            elif R(BTN_GLOSS).collidepoint(pos):
                self.toggle_overlay("GLOSS")
            elif R(BTN_RULES).collidepoint(pos):
                self.toggle_overlay("RULES")
            elif R(BTN_EVID).collidepoint(pos) and mode == "full":
                self.toggle_overlay("EVID")
            elif R(BTN_TIMER).collidepoint(pos):
                self.show_timer = not self.show_timer
            else:
                act.handle_click(pos)

    # ----- frame -----
    def update(self, dt):
        self.tick += 1
        self.phase += dt * 4.5
        self.shake = max(0.0, self.shake - dt)
        self.sfx.enabled = self.settings["sound"]
        self.update_music()
        self.transition.update(dt)
        if self.scene == "MENU" and getattr(self, "_prev_scene", None) not in ("MENU", "DIFFICULTY"):
            self.scenes["MENU"].on_enter()
        self._prev_scene = self.scene
        for t in self.toasts:
            t[2] += dt
        self.toasts = [t for t in self.toasts if t[2] < 3.6]
        self.active().update(dt)

    def draw_hud(self, s):
        f = self.fonts
        mode = self.hud_mode()
        if mode == "none":
            return
        pygame.draw.rect(s, HUD_BG, (0, 0, WIDTH, 54))
        pygame.draw.line(s, (34, 42, 50), (0, 53), (WIDTH, 53), 1)
        text(s, "GROUNDED", f.h2, PHOSPHOR_GREEN, (22, 14))
        if mode == "full":
            # where we are: one clean label + a slim progress strip (replaces the word breadcrumb)
            cur = self.section_index()
            pygame.draw.line(s, (44, 54, 64), (150, 14), (150, 40), 1)
            label = self.section_label(cur)
            acc = SHIFT_ACCENTS[cur - 2] if 2 <= cur <= 5 else AMBER
            text(s, label, f.small, acc, (166, 12))
            seg_w = 24
            for i in range(len(BREADCRUMB)):
                col = acc if i == cur else ((92, 104, 116) if i < cur else (40, 48, 56))
                pygame.draw.rect(s, col, (166 + i * (seg_w + 4), 36, seg_w, 4), border_radius=2)
        top = self.overlays[-1] if self.overlays else None
        mouse = pygame.mouse.get_pos()
        buttons = ((BTN_EVID, "E", f"FILES {self.verified_sources()}/13", "EVID"),) if mode == "full" else ()
        for rect, k, label, name in buttons + ((BTN_RULES, "B", "RULES", "RULES"), (BTN_GLOSS, "H", "TERMS", "GLOSS"),
                                                (BTN_REFS, "R", "REFS", "REFS")):
            r = R(rect)
            active = top == name
            hover = r.collidepoint(mouse)
            col = AMBER if active else (TEXT_LIGHT if hover else (176, 186, 196))
            kw = f.tiny.size(k)[0] + 10
            lw = f.small.size(label)[0]
            x0 = r.centerx - (kw + 6 + lw) // 2
            key_r = R(x0, r.centery - 9, kw, 18)
            pygame.draw.rect(s, (40, 50, 60) if not active else (70, 56, 24), key_r, border_radius=3)
            text(s, k, f.tiny, col, key_r.center, anchor="center")
            text(s, label, f.small, col, (key_r.right + 6, r.centery), anchor="midleft")
            if active or hover:
                pygame.draw.line(s, col, (x0, r.bottom - 2), (key_r.right + 6 + lw, r.bottom - 2), 2)
        elapsed = (pygame.time.get_ticks() - self.start_ticks) // 1000
        mins, secs = divmod(elapsed, 60)
        tr = R(BTN_TIMER)
        if self.show_timer:
            tcol = PHOSPHOR_GREEN if elapsed >= TIMER_GOAL_SECONDS else (176, 186, 196)
            pygame.draw.circle(s, tcol, (tr.x + 22, tr.centery), 5, 2)
            text(s, f"{mins:02d}:{secs:02d}", f.h2, tcol, (tr.x + 36, tr.centery), anchor="midleft")
        else:
            text(s, "T  timer off", f.tiny, (90, 100, 110), (tr.x + 20, tr.centery), anchor="midleft")

    SECTION_NAMES = ["INTRODUCTION", "BACKGROUND", None, None, None, None, "CONCLUSION", "REFERENCES"]

    def section_label(self, i):
        if 2 <= i <= 5:
            return f"DAY {i - 1}  //  {D.BRIEFINGS[i - 2]['title']}"
        if 0 <= i < len(self.SECTION_NAMES):
            return self.SECTION_NAMES[i]
        return ""

    def draw_toasts(self, s):
        f = self.fonts
        y = 62
        for msg, col, age, icon in self.toasts[-3:]:
            slide = min(1.0, age / 0.25) if age < 3.2 else max(0.0, (3.6 - age) / 0.4)
            spr = self.sprites.get(icon) if icon else None
            h = 46 if spr else 30
            w = f.small.size(msg)[0] + 30 + (48 if spr else 0)
            x = WIDTH - int(slide * (w + 12))
            r = R(x, y, w, h)
            draw_panel(s, r, bg=(16, 18, 24), border=col)
            if spr:
                s.blit(spr, (r.x + 8, r.y + 3))
            text(s, msg, f.small, col, (r.x + 14 + (48 if spr else 0), r.centery), anchor="midleft")
            y += h + 6

    def draw(self):
        c = self.canvas
        top = self.overlay_objs[self.overlays[-1]] if self.overlays else None
        if top is not None and getattr(top, "full", True):
            top.draw(c)
        else:
            self.base().draw(c)
            if top is not None:
                c.blit(self.dim, (0, 0))
                top.draw(c)
        self.draw_hud(c)
        self.draw_toasts(c)
        if self.settings["scanlines"]:
            c.blit(self.scanlines, (0, 0))
        self.transition.draw(c, self.fonts.title)
        ox = oy = 0
        if self.shake > 0:
            amp = int(8 * self.shake / 0.35)
            ox = (self.tick * 7) % (2 * amp + 1) - amp if amp else 0
            oy = (self.tick * 3) % (amp + 1) - amp // 2 if amp else 0
            self.screen.fill((0, 0, 0))
        self.screen.blit(c, (ox, oy))
        pygame.display.flip()

    async def run(self):
        while self.running:
            dt = min(0.05, self.clock.tick(FPS) / 1000.0)
            for event in pygame.event.get():
                self.handle_event(event)
            self.update(dt)
            self.draw()
            await asyncio.sleep(0)
        pygame.quit()


async def main():
    game = Game()
    await game.run()
