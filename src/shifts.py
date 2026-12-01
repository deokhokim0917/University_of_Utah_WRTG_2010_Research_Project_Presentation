"""The four playable desks. Each shift shares the same stamp/next controls on the right column
(so recording is muscle memory) but has its own instruments, palette, and inspection mechanic."""
import math
import random
import pygame

from .config import (
    WIDTH, HEIGHT, MINI_PORTRAIT, BTN_INSPECT, BTN_PROBE, BTN_HINT,
    LEFT_RECT, CENTER_RECT, RIGHT_RECT, CONSOLE_RECT, BTN_A, BTN_Q, BTN_NEXT,
    PANEL_BG, PANEL_BORDER, PAPER_BG, PAPER_DARK, PAPER_EDGE, INK_DARK, INK_MUTED, INK_BROWN, CODE_BG,
    PHOSPHOR_GREEN, PHOSPHOR_DIM, AMBER, AMBER_DIM, ALERT_RED, TEXT_LIGHT, TEXT_MUTED, BG_DARK,
    BLUEPRINT_BG, BLUEPRINT_GRID, BLUEPRINT_INK, COPPER,
    LAB_CYAN, LAB_CYAN_DIM, LAB_BG, GRID_BLUE, GRID_BLUE_DIM, CONTROL_BG,
)
from . import ui
from . import view3d
from .characters import CAST, draw_portrait
from .minigames import TalkPanel, WaveViewer, SignalLab, GridBalancer, HintPanel
from . import data as D
from .ui import R, draw_panel, draw_wrapped, text, draw_button
from .data import (
    SHIFT_1_TICKETS, SHIFT_2_TICKETS, SHIFT_3_TICKETS, SHIFT_4_TICKETS,
    RTLFIXER_CODE_STATES, RTLFIXER_STEPS, ZHOU_DOMAINS, CHECK_LABELS, HUNT_TITLES,
    REACTIONS, CITATION_FINE, rule_by_number, CHIP_ROLES,
)

VIEWPORT = (36, 84, 860, 608)
BTN_DIFF = (826, 80, 90, 24)
HUNT_SIDE = (908, 84, 336, 608)
BTN_TAKE = (WIDTH // 2 - 200, 520, 400, 58)
BTN_HUNT_CLOSE = (926, 616, 300, 60)
LENS_R = 74

STAMP_WORDS = {"APPROVE": "APPROVED", "QUARANTINE": "QUARANTINE", "DISPATCH": "DISPATCHED", "REJECT": "REJECTED"}
GOOD_INK = (24, 140, 72)
BAD_INK = (196, 36, 36)


class Shift:
    title = "SHIFT"
    short = "S"
    accent = PHOSPHOR_GREEN
    verbs = ("APPROVE", "QUARANTINE")
    stamp_keys = ("stamp_approve", "stamp_quarantine")
    bg_key = None
    stat = "wafer"
    stamp_center = (640, 420)
    intro_msg = "Inspect the draft against the spec, then stamp it."
    next_msg = "New ticket arrived. Cross-check the draft against the spec before stamping."

    def __init__(self, game, index, tickets):
        self.g = game
        self.index = index
        self.tickets = tickets
        f = game.fonts
        self.stamps = [
            ui.build_stamp_surface(STAMP_WORDS[self.verbs[0]], GOOD_INK, f.stamp, game.sprites.get(self.stamp_keys[0])),
            ui.build_stamp_surface(STAMP_WORDS[self.verbs[1]], BAD_INK, f.stamp, game.sprites.get(self.stamp_keys[1])),
        ]
        self.reset()

    # ----- state -----
    def reset(self):
        self.idx = 0
        self.results = []
        self.found = set()
        self.diffs = set()
        self.probes = set()
        self.choices = []
        self.leak_approved = False
        self.citations = 0
        self.start_ticket(first=True)

    def start_ticket(self, first=False):
        self.decided = False
        self.choice = None
        self.correct = True
        self.stamp_age = 0.0
        self.t_age = 0.0
        self.citation = None
        self.cit_age = 0.0
        self.note_open = False
        self.glitch_age = None
        self.splatter = None
        # compare mode (Papers, Please-style discrepancy linking)
        self.diff_mode = False
        self.diff_sel = None
        self.diff_msg_bad = 0.0
        self.spec_words = []
        self.line_rects = {}
        self.mini = None
        self.hint_paid = False
        self.hint_cost_note = ""
        self.tut_step = None
        self.console_msg = self.intro_msg if first else self.next_msg
        self.console_color = TEXT_LIGHT
        # visitor arrival + 3D inspection state
        self.arrival = True
        self.arrival_age = 0.0
        self.hunt_open = False
        self.hunt_seen = False
        self.hunt_msg = ""
        self.cam = view3d.Camera()
        self.cam.yaw = 0.5 + 0.4 * (self.idx % 3)
        self.mouse = (VIEWPORT[0] + VIEWPORT[2] // 2, VIEWPORT[1] + VIEWPORT[3] // 2)
        self.drag_from = None
        self.dragged = False
        self.anchors = {}
        self.on_ticket()

    def on_ticket(self):
        pass

    @property
    def t(self):
        return self.tickets[self.idx]

    @property
    def score(self):
        return sum(1 for r in self.results if r)

    def expected(self):
        return self.t["expected"]

    def gate(self):
        return None

    def result_msgs(self):
        return self.t["pass_msg"], self.t["fail_msg"]

    def say(self, msg, color=TEXT_LIGHT):
        self.console_msg = msg
        self.console_color = color

    # ----- actions -----
    def verdict(self, which):
        if self.decided or self.arrival or self.hunt_open or self.mini:
            return
        blocked = self.gate()
        if blocked:
            self.say(blocked, AMBER)
            self.g.sfx.play("deny")
            return
        self.diff_mode = False
        self.diff_sel = None
        choice = self.verbs[which]
        exp = self.expected()
        pass_msg, fail_msg = self.result_msgs()
        self.decided = True
        self.choice = choice
        self.choices.append(choice)
        if self.t["id"] == "VER-303" and getattr(self, "guard", False) and choice == "APPROVE":
            self.leak_approved = True
        self.stamp_age = 0.0
        self.g.sfx.play("stamp")
        self.make_splatter(which)
        if self.g.settings["shake"]:
            self.g.shake = max(self.g.shake, 0.12)
        if choice == exp:
            self.correct = True
            self.results.append(True)
            self.say(pass_msg, PHOSPHOR_GREEN)
            self.g.sfx.play("ok")
        else:
            self.correct = False
            self.results.append(False)
            self.say(fail_msg, ALERT_RED)
            self.g.sfx.play("wah")
            self.g.sfx.play("static")
            self.glitch_age = 0.0
            self.g.damage(self.stat)
            self.citations += 1
            rule = rule_by_number(self.t["rule"])
            self.citation = {
                "num": self.g.total_citations(),
                "rule": f"Rule {rule[1]}: {rule[3]}",
                "penalty": ("WARNING (first today)" if self.citations == 1 else
                            (f"PENALTY: -{self.g.diff()['fine']} CR" if self.g.diff()["fine"] else "WARNING (no fines)")),
            }
            self.cit_age = 0.0
            self.g.sfx.play("paper")
        self.g.file_evidence(self.t["source_key"], self.correct, self.t)
        self.on_decided()

    def on_decided(self):
        pass

    def advance(self):
        if not self.decided:
            self.say("Stamp this ticket first: [A] or [Q].", AMBER)
            self.g.sfx.play("deny")
            return
        self.g.sfx.play("click")
        if self.idx + 1 < len(self.tickets):
            self.idx += 1
            self.start_ticket()
        else:
            self.g.shift_finished()

    def handle_key(self, key):
        if self.arrival:
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                self.take_ticket()
            return
        if self.tut_step is not None:
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                self.tut_next()
            elif key == pygame.K_BACKSPACE:
                self.tut_step = None
                self.g.tutorial_done = True
            return
        if self.hunt_open:
            self.hunt_key(key)
            return
        if self.mini is not None:
            if (key == pygame.K_w and isinstance(self.mini, TalkPanel)) or \
                    (key == pygame.K_x and isinstance(self.mini, HintPanel)) or \
                    (key == pygame.K_p and not isinstance(self.mini, (TalkPanel, HintPanel))):
                self.close_mini()
            else:
                self.mini.handle_key(key)
            return
        if key == pygame.K_n and self.decided:
            self.toggle_note()
            return
        if self.note_open:
            self.note_open = False
            self.g.sfx.play("paper")
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                return
        if key == pygame.K_w:
            self.open_mini(TalkPanel)
            return
        if key == pygame.K_x:
            self.open_hint()
            return
        if key == pygame.K_p:
            self.open_probe()
            return
        if key == pygame.K_i:
            self.diff_mode = False
            self.open_hunt()
            return
        if key == pygame.K_d:
            self.toggle_diff()
            return
        if key == pygame.K_a:
            self.verdict(0)
        elif key == pygame.K_q:
            self.verdict(1)
        elif key in (pygame.K_SPACE, pygame.K_RETURN):
            self.advance()
        else:
            self.on_key(key)

    def on_key(self, key):
        pass

    def handle_click(self, pos):
        if self.arrival:
            if R(BTN_TAKE).collidepoint(pos):
                self.take_ticket()
            return
        if self.hunt_open:
            if R(BTN_HUNT_CLOSE).collidepoint(pos):
                self.close_hunt()
            elif R(VIEWPORT).collidepoint(pos):
                self.mouse = pos
                self.drag_from = pos
                self.dragged = False
            return
        if self.tut_step is not None:
            self.tut_next()
            return
        if self.mini is not None:
            self.mini.handle_click(pos)
            return
        if self.note_open:
            self.note_open = False
            self.g.sfx.play("paper")
            return
        if self.decided and R(self.NOTE_TAB).collidepoint(pos):
            self.toggle_note()
            return
        if self.g.owned("cat") and R(self.CAT_RECT).collidepoint(pos):
            self.g.sfx.play(random.choice(("mew1", "mew2", "mew3")))
            self.g.sfx.play("purr")
            self.cat_pet = 1.5
            return
        if R(BTN_HINT).collidepoint(pos):
            self.open_hint()
            return
        if R(MINI_PORTRAIT).collidepoint(pos):
            self.open_mini(TalkPanel)
            return
        if R(BTN_PROBE).collidepoint(pos) and self.probe_kind():
            self.open_probe()
            return
        if self.diff_mode and self.diff_click(pos):
            return
        if R(BTN_DIFF).collidepoint(pos):
            self.toggle_diff()
            return
        if R(BTN_INSPECT).collidepoint(pos):
            self.diff_mode = False
            self.open_hunt()
            return
        if R(BTN_A).collidepoint(pos):
            self.verdict(0)
        elif R(BTN_Q).collidepoint(pos):
            self.verdict(1)
        elif R(BTN_NEXT).collidepoint(pos):
            self.advance()
        else:
            self.on_click(pos)

    def on_click(self, pos):
        pass

    def update(self, dt):
        self.stamp_age += dt
        if getattr(self, "glitch_age", None) is not None:
            self.glitch_age += dt
        self.t_age += dt
        if self.arrival:
            speed = self.g.text_speed()
            before = int(self.arrival_age * speed) // 3
            after = int((self.arrival_age + dt) * speed) // 3
            if after != before and int((self.arrival_age + dt) * speed) < len(self.t["says"]):
                self.g.sfx.blip(self.visitor())
        self.arrival_age += dt
        self.cit_age += dt
        self.cat_pet = max(0.0, getattr(self, "cat_pet", 0.0) - dt)
        if self.mini is not None:
            self.mini.update(dt)
        if self.hunt_open and not R(VIEWPORT).collidepoint(self.mouse) and self.drag_from is None:
            self.cam.yaw += dt * 0.25
        self.on_update(dt)

    # ----- visitor -----
    def visitor(self):
        return self.t["visitor"]

    def take_ticket(self):
        self.arrival = False
        self.g.sfx.play("click")
        if (self.index == 0 and self.idx == 0 and not self.g.tutorial_done and self.g.settings["tutorial"]):
            self.tut_step = 0
            self.g.sfx.play("pop")

    def tut_next(self):
        self.tut_step += 1
        self.g.sfx.play("pop")
        if self.tut_step >= len(D.TUTORIAL):
            self.tut_step = None
            self.g.tutorial_done = True

    def open_hint(self):
        g = self.g
        cost = g.diff()["hint"]
        if cost is None:
            self.say("EXPERT MODE: Dr. Segal is out of the office. No hints today.", AMBER)
            g.sfx.play("deny")
            return
        if not self.hint_paid:
            if cost == 0:
                self.hint_cost_note = "This hint is free."
            elif g.hint_tokens > 0:
                g.hint_tokens -= 1
                self.hint_cost_note = f"Used a hint token ({g.hint_tokens} left)."
            elif g.credits >= cost:
                g.credits -= cost
                self.hint_cost_note = f"Hint cost {cost} CR. Lab balance: {g.credits} CR."
                g.sfx.play("debit")
            else:
                self.say(f"Not enough credits for a hint ({cost} CR needed).", AMBER)
                g.sfx.play("deny")
                return
            self.hint_paid = True
        self.open_mini(HintPanel)

    def visitor_mood(self):
        if not self.decided:
            return self.t.get("mood", "neutral")
        return "happy" if self.choice == self.verbs[0] else "worried"

    # ----- mini-games -----
    def probe_kind(self):
        if self.index == 0:
            return WaveViewer
        if self.index == 1:
            return SignalLab
        if self.index == 3 and self.t["id"] == "GRID-404":
            return GridBalancer
        return None

    def open_probe(self):
        kind = self.probe_kind()
        if kind is None:
            self.say("No probe target on this ticket.", TEXT_MUTED)
            self.g.sfx.play("deny")
            return
        self.open_mini(kind)

    def open_mini(self, cls):
        self.diff_mode = False
        if isinstance(self.mini, cls):
            return
        self.mini = cls(self)
        self.g.sfx.play("whoosh")

    def close_mini(self):
        self.mini = None
        self.g.sfx.play("click")

    # ----- compare mode -----
    def disc(self):
        t = self.t
        if getattr(self, "guard", False) and "disc_guarded" in t:
            return t["disc_guarded"]
        return t.get("disc")

    def toggle_diff(self):
        if self.decided:
            self.say("Ticket already stamped. Compare mode is for open tickets.", TEXT_MUTED)
            return
        self.diff_mode = not self.diff_mode
        self.diff_sel = None
        self.g.sfx.play("tool" if self.diff_mode else "click")
        if self.diff_mode:
            self.say("COMPARE MODE: click a phrase in the spec, then the line that contradicts it. [D] to exit.",
                     (240, 120, 140))

    def _hit(self, pos):
        for i, (r, a, b) in enumerate(self.spec_words):
            if r.collidepoint(pos):
                return ("word", i)
        for idx, r in self.line_rects.items():
            if r.collidepoint(pos):
                return ("line", idx)
        return None

    def _norm(self, el):
        """Map a clicked element onto the discrepancy vocabulary."""
        if el[0] == "line":
            return el
        d = self.disc()
        r, a, b = self.spec_words[el[1]]
        if d:
            spec = self.t["spec"]
            for part in d[:2]:
                if part[0] == "spec":
                    start = spec.find(part[1])
                    if start >= 0 and a < start + len(part[1]) and b > start:
                        return part
        return ("spec", None)

    def diff_click(self, pos):
        hit = self._hit(pos)
        if hit is None:
            return False
        if self.diff_sel is None:
            self.diff_sel = hit
            self.g.sfx.play("click")
            return True
        first, self.diff_sel = self.diff_sel, None
        if first == hit:
            return True
        d = self.disc()
        pair = {self._norm(first), self._norm(hit)}
        if d and pair == {d[0], d[1]}:
            self.diffs.add(self.t["id"])
            self.diff_mode = False
            self.say("CONTRADICTION LINKED: " + d[2], (240, 120, 140))
            self.g.sfx.play("link")
            self.g.check_achievements()
        else:
            self.g.sfx.play("deny")
            self.diff_msg_bad = 1.2
            self.say("No contradiction between those two. Keep comparing, or maybe this draft is clean.", AMBER)
        return True

    def draw_spec(self, s, font, color, rect, line_spacing=2):
        """Word-wrapped spec that records each word's rect for compare mode."""
        rect = R(rect)
        spec = self.t["spec"]
        self.spec_words = []
        x, y = rect.x, rect.y
        lh = font.get_linesize()
        space = font.size(" ")[0]
        pos = 0
        for word in spec.split(" "):
            a = spec.find(word, pos)
            b = a + len(word)
            pos = b
            w = font.size(word)[0]
            if x > rect.x and x + w > rect.right:
                x = rect.x
                y += lh + line_spacing
            text(s, word, font, color, (x, y))
            self.spec_words.append((R(x - 1, y - 1, w + 2, lh + 1), a, b))
            x += w + space
        return y + lh

    def draw_diff_layer(self, s):
        d = self.disc()
        tid = self.t["id"]
        mouse = self.mouse
        pink = (240, 120, 140)

        def el_rects(part):
            if part[0] == "line":
                r = self.line_rects.get(part[1])
                return [r] if r else []
            spec = self.t["spec"]
            start = spec.find(part[1])
            return [r for (r, a, b) in self.spec_words if a < start + len(part[1]) and b > start]

        if tid in self.diffs and d:
            ra, rb = el_rects(d[0]), el_rects(d[1])
            for r in ra + rb:
                pygame.draw.rect(s, ALERT_RED, r.inflate(4, 2), 2)
            if ra and rb:
                a = ra[len(ra) // 2].center
                b = rb[0].center
                pygame.draw.line(s, ALERT_RED, a, b, 3)
                pygame.draw.circle(s, ALERT_RED, a, 5)
                pygame.draw.circle(s, ALERT_RED, b, 5)
        if not self.diff_mode:
            return
        banner = R(359, 136, 562, 4)
        pygame.draw.rect(s, pink, banner)
        hit = self._hit(mouse)
        if hit:
            r = self.spec_words[hit[1]][0] if hit[0] == "word" else self.line_rects[hit[1]]
            pygame.draw.rect(s, pink, r.inflate(4, 2), 1)
        if self.diff_sel:
            r = self.spec_words[self.diff_sel[1]][0] if self.diff_sel[0] == "word" else self.line_rects[self.diff_sel[1]]
            pygame.draw.rect(s, pink, r.inflate(4, 2), 3)
            pygame.draw.line(s, pink, r.center, mouse, 2)

    # ----- 3D inspection hunt -----
    def fault(self):
        t = self.t
        if getattr(self, "guard", False) and "fault_guarded" in t:
            return t["fault_guarded"]
        return t["hunt"][1]

    def open_hunt(self):
        self.hunt_open = True
        self.hunt_seen = True
        self.drag_from = None
        self.g.sfx.play("whoosh")
        if not self.hunt_msg:
            self.hunt_msg = "Sweep the X-ray lens over the model. Faults glow red under the lens."

    def close_hunt(self):
        self.hunt_open = False
        self.drag_from = None
        self.g.sfx.play("click")

    def hunt_key(self, key):
        c = self.cam
        if key in (pygame.K_i, pygame.K_ESCAPE):
            self.close_hunt()
        elif key == pygame.K_LEFT:
            c.yaw -= 0.25
        elif key == pygame.K_RIGHT:
            c.yaw += 0.25
        elif key == pygame.K_UP:
            c.pitch = max(0.15, c.pitch - 0.15)
        elif key == pygame.K_DOWN:
            c.pitch = min(1.35, c.pitch + 0.15)
        elif key in (pygame.K_EQUALS, pygame.K_PLUS):
            c.zoom = min(2.2, c.zoom + 0.15)
        elif key == pygame.K_MINUS:
            c.zoom = max(0.6, c.zoom - 0.15)
        elif key in (pygame.K_SPACE, pygame.K_RETURN):
            self.try_tag(self.mouse)

    def handle_motion(self, pos, buttons):
        self.mouse = pos
        if self.mini is not None:
            self.mini.handle_motion(pos, buttons)
            return
        if self.hunt_open and self.drag_from is not None and buttons and buttons[0]:
            dx = pos[0] - self.drag_from[0]
            dy = pos[1] - self.drag_from[1]
            if abs(dx) + abs(dy) > 4 or self.dragged:
                self.dragged = True
                self.cam.yaw += dx * 0.01
                self.cam.pitch = max(0.15, min(1.35, self.cam.pitch + dy * 0.01))
                self.drag_from = pos

    def handle_up(self, pos):
        if self.mini is not None:
            self.mini.handle_up(pos)
            return
        if self.hunt_open and self.drag_from is not None:
            if not self.dragged:
                self.try_tag(pos)
            self.drag_from = None
            self.dragged = False

    def handle_wheel(self, dy):
        if self.hunt_open:
            self.cam.zoom = max(0.6, min(2.2, self.cam.zoom + dy * 0.12))

    def try_tag(self, pos):
        fault = self.fault()
        vx, vy = VIEWPORT[0], VIEWPORT[1]
        local = (pos[0] - vx, pos[1] - vy)
        if fault and fault in self.anchors:
            (sx, sy), facing = self.anchors[fault]
            if facing and (sx - local[0]) ** 2 + (sy - local[1]) ** 2 <= 30 ** 2:
                if self.t["id"] not in self.found:
                    self.found.add(self.t["id"])
                    self.g.sfx.play("found")
                    self.g.check_achievements()
                label = view3d.get_model(self.t["hunt"][0]).anchors[fault][2]
                self.hunt_msg = "FAULT TAGGED: " + label
                return
        self.g.sfx.play("deny")
        self.hunt_msg = "Nothing wrong at that spot. Keep sweeping, or decide that this one is clean."

    def on_update(self, dt):
        pass

    # ----- shared drawing -----
    def draw_bg(self, s):
        spr = self.g.sprites.get(self.bg_key) if self.bg_key else None
        if spr:
            s.blit(spr, (0, 0))
        else:
            s.fill(BG_DARK)
            # faint desk texture so each shift reads distinct even without art
            for x in range(0, 1280, 64):
                pygame.draw.line(s, ui.mix(BG_DARK, self.accent, 0.06), (x, 54), (x, 720), 1)

    def draw_controls(self, s):
        f = self.g.fonts
        tick = self.g.tick
        en = not self.decided
        draw_button(s, BTN_A, f"{self.verbs[0]}  [A]", f.h2, enabled=en, bg=(22, 74, 46), border=PHOSPHOR_GREEN)
        draw_button(s, BTN_Q, f"{self.verbs[1]} [Q]", f.h2, enabled=en, bg=(92, 24, 24), border=ALERT_RED)
        last = self.idx + 1 >= len(self.tickets)
        lbl = ("FINISH SHIFT [SPACE] >>" if last else "NEXT TICKET [SPACE] >>")
        draw_button(s, BTN_NEXT, lbl, f.body, enabled=self.decided, bg=(38, 62, 86),
                    border=AMBER if self.decided else PANEL_BORDER, hot=self.decided, tick=tick)

    def draw_console(self, s):
        f = self.g.fonts
        border = self.console_color if (self.decided or self.console_color == AMBER) else PANEL_BORDER
        draw_panel(s, CONSOLE_RECT, bg=(12, 16, 20), border=border)
        cf = f.small if len(ui.wrap_lines(self.console_msg, f.small, 628)) <= 3 else f.tiny
        draw_wrapped(s, self.console_msg, cf, self.console_color, (114, 641, 628, 62), line_spacing=1)

    def draw_progress(self, s, x=42, y=566, color=None):
        f = self.g.fonts
        text(s, f"TICKET {self.idx + 1} / {len(self.tickets)}", f.small, TEXT_MUTED, (x, y))
        text(s, f"ACCURACY: {self.score}/{len(self.tickets)}", f.small, color or self.accent, (x, y + 22))
        # ticket pips
        for i in range(len(self.tickets)):
            c = PANEL_BORDER
            if i < len(self.results):
                c = PHOSPHOR_GREEN if self.results[i] else ALERT_RED
            elif i == self.idx:
                c = AMBER
            pygame.draw.rect(s, c, (x + 200 + i * 20, y + 4, 14, 14), border_radius=2)

    def make_splatter(self, which):
        """Ink droplets thrown out when the stamp slams down."""
        rnd = random.Random(hash(self.t["id"]) + which)
        cx, cy = self.stamp_center
        self.splatter = []
        for _ in range(26):
            ang = rnd.uniform(0, math.tau)
            dist = rnd.uniform(70, 170)
            self.splatter.append((cx + math.cos(ang) * dist * 1.3, cy + math.sin(ang) * dist * 0.55,
                                  rnd.choice((2, 3, 3, 4, 5, 6)), ang))
        self.splatter_col = (24, 140, 72) if which == 0 else (196, 36, 36)

    def draw_stamp(self, s):
        if self.decided:
            which = 0 if self.choice == self.verbs[0] else 1
            k = min(1.0, max(0.0, (self.stamp_age - 0.12) / 0.16))
            if k > 0 and getattr(self, "splatter", None):
                cx, cy = self.stamp_center
                for x, y, r, ang in self.splatter:
                    px, py = cx + (x - cx) * k, cy + (y - cy) * k
                    pygame.draw.circle(s, self.splatter_col, (int(px), int(py)), r)
                    if k < 1.0:
                        pygame.draw.line(s, self.splatter_col, (int(px), int(py)),
                                         (int(px - math.cos(ang) * 10), int(py - math.sin(ang) * 4)), max(1, r - 1))
            ui.draw_stamp(s, self.stamps[which], self.stamp_center, self.stamp_age, tilt=-7 if which else 6)

    def draw_glitch(self, s):
        """Wrong stamp: CHIP's glitch face flashes on screen for a moment."""
        age = getattr(self, "glitch_age", None)
        if age is None or age > 0.75:
            return
        g = self.g
        veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        veil.fill((120, 0, 0, int(90 * (1 - age / 0.75))))
        s.blit(veil, (0, 0))
        if (g.tick // 3) % 3 == 2:
            return
        img = g.sprites.get("copilot_glitch_big")
        if img is None:
            return
        rnd = random.Random(g.tick)
        w, h = img.get_size()
        x0, y0 = WIDTH // 2 - w // 2, HEIGHT // 2 - h // 2 - 20
        strip = 20
        for y in range(0, h, strip):
            dx = rnd.choice((0, 0, 0, -18, 14, -8, 26))
            s.blit(img, (x0 + dx, y0 + y), (0, y, w, strip))
        for _ in range(6):
            yy = y0 + rnd.randrange(h)
            pygame.draw.line(s, (90, 255, 160), (x0 - 30, yy), (x0 + w + 30, yy), 1)

    def draw_header(self, s, strip, title_col, sub_col):
        f = self.g.fonts
        pygame.draw.rect(s, strip, (359, 75, 562, 58))
        title = f"TICKET {self.t['id']}  |  {self.t['module']}"
        tf = f.h2 if f.h2.size(title)[0] <= 440 else f.body
        text(s, title, tf, title_col, (374, 84))
        text(s, f"SOURCE: {self.t['source']}", f.small, sub_col, (374, 112))

    def draw_code_box(self, s, rect, lines, hl=None, bg=CODE_BG, border=(70, 84, 96), col=PHOSPHOR_GREEN,
                      hl_col=AMBER, hl_bg=(95, 32, 24), spacing=26, font=None, numbers=True):
        rect = R(rect)
        font = font or self.g.fonts.code
        draw_panel(s, rect, bg=bg, border=border)
        s.set_clip(rect.inflate(-4, -4))
        y = rect.y + 10
        self.line_rects = {}
        for i, line in enumerate(lines):
            self.line_rects[i] = R(rect.x + 4, y - 3, rect.width - 8, spacing - 2)
            is_hl = hl is not None and i == hl
            if is_hl:
                pygame.draw.rect(s, hl_bg, (rect.x + 4, y - 3, rect.width - 8, spacing - 2))
            label = f"{i + 1:02d} | {line}" if numbers else line
            text(s, label, font, hl_col if is_hl else col, (rect.x + 12, y))
            y += spacing
        s.set_clip(None)

    def draw(self, s):
        self.draw_bg(s)
        self.draw_left(s)
        self.draw_center(s)
        self.draw_right(s)
        self.draw_controls(s)
        self.draw_stamp(s)
        self.draw_console(s)
        self.draw_bottom_bar(s)
        self.draw_cosmetics(s)
        self.draw_research_note(s)
        self.draw_diff_layer(s)
        self.draw_diff_tab(s)
        self.draw_citation(s)
        self.draw_reaction(s)
        self.draw_glitch(s)
        if self.arrival:
            self.draw_arrival(s)
        elif self.hunt_open:
            self.draw_hunt(s)
        elif self.mini is not None:
            s.blit(self.g.dim, (0, 0))
            self.mini.draw(s)
        if self.tut_step is not None and not self.arrival:
            self.draw_tutorial(s)

    CAT_RECT = (600, 606, 64, 30)

    def draw_cosmetics(self, s):
        g = self.g
        coffee, plant = g.sprites.get("desk_coffee"), g.sprites.get("desk_plant")
        if g.owned("plant") and plant:
            s.blit(plant, (870, 640 - plant.get_height()))
        elif g.owned("plant"):
            x, y = 300, 546
            pygame.draw.rect(s, (150, 80, 50), (x, y + 26, 22, 18))
            pygame.draw.rect(s, (120, 60, 40), (x - 2, y + 24, 26, 5))
            for dx, dy, w, h in ((8, 0, 6, 26), (2, 8, 6, 14), (14, 6, 6, 16), (-2, 14, 6, 8), (18, 14, 6, 8)):
                pygame.draw.rect(s, (60, 170, 80), (x + dx, y + dy, w, h))
        if g.owned("coffee") and coffee:
            x, y = 372, 640 - coffee.get_height()
            s.blit(coffee, (x, y))
        elif g.owned("coffee"):
            x, y = 266, 594
            pygame.draw.rect(s, (230, 226, 214), (x, y, 16, 16))
            pygame.draw.rect(s, (230, 226, 214), (x + 16, y + 4, 5, 8), 2)
            pygame.draw.rect(s, (90, 50, 30), (x + 2, y + 2, 12, 3))
            if (g.tick // 20) % 2 == 0:
                pygame.draw.line(s, (200, 200, 210), (x + 6, y - 4), (x + 8, y - 10), 1)
        if g.owned("cat") and g.sprites.get("desk_cat"):
            x, y, w, h = self.CAT_RECT
            spr = g.sprites["desk_cat"]
            lift = 2 if self.cat_pet > 0 and (g.tick // 4) % 2 == 0 else 0
            s.blit(spr, (x, y + h - spr.get_height() - lift))
            if self.cat_pet > 0 or (g.tick // 90) % 3 == 0:
                text(s, "<3" if self.cat_pet > 0 else "z", g.fonts.tiny, (240, 150, 160), (x + 4, y - 30))
        elif g.owned("cat"):
            x, y, w, h = self.CAT_RECT
            fur, dark = (236, 150, 70), (170, 96, 40)
            pygame.draw.rect(s, fur, (x + 8, y + 10, 44, 18), border_radius=8)
            pygame.draw.rect(s, fur, (x + 44, y + 4, 18, 16), border_radius=5)
            pygame.draw.polygon(s, fur, [(x + 46, y + 6), (x + 49, y - 2), (x + 52, y + 6)])
            pygame.draw.polygon(s, fur, [(x + 54, y + 6), (x + 57, y - 2), (x + 60, y + 6)])
            for k in range(3):
                pygame.draw.line(s, dark, (x + 16 + k * 10, y + 11), (x + 18 + k * 10, y + 20), 2)
            pygame.draw.line(s, (40, 30, 30), (x + 48, y + 12), (x + 52, y + 12), 1)
            pygame.draw.line(s, (40, 30, 30), (x + 55, y + 12), (x + 59, y + 12), 1)
            pygame.draw.rect(s, fur, (x, y + 18, 12, 6), border_radius=3)
            if self.cat_pet > 0 or (g.tick // 90) % 3 == 0:
                text(s, "<3" if self.cat_pet > 0 else "z", g.fonts.tiny, (240, 150, 160), (x + 60, y - 14))

    NOTE_TAB = (30, 80, 300, 40)

    def toggle_note(self):
        self.note_open = not self.note_open
        self.g.sfx.play("paper")

    def draw_research_note(self, s):
        """After each stamp: a small RESEARCH NOTE tab. Click it or press [N] for the full card."""
        g = self.g
        if not self.decided or self.mini or self.hunt_open:
            return
        f = g.fonts
        key = self.t["source_key"]
        _k, name, tag, roles, _day, finding = D.EVIDENCE_BY_KEY[key]
        t = min(1.0, max(0.0, (self.stamp_age - 0.5) / 0.3))
        if t <= 0:
            return
        if not self.note_open:
            tab = R(self.NOTE_TAB).move(-int((1 - t) * 340), 0)
            pygame.draw.rect(s, (20, 14, 10), tab.move(3, 4))
            pygame.draw.rect(s, (236, 230, 212), tab)
            pulse = (g.tick // 24) % 2 == 0 and self.stamp_age < 8
            pygame.draw.rect(s, AMBER if pulse else (160, 40, 30), tab, 2)
            pygame.draw.circle(s, (200, 40, 40), (tab.x + 16, tab.centery), 6)
            pygame.draw.circle(s, (250, 140, 140), (tab.x + 14, tab.centery - 2), 2)
            text(s, "RESEARCH NOTE [N]", f.small, (160, 40, 30), (tab.x + 30, tab.y + 4))
            text(s, f"{name}: {tag}"[:34], f.tiny, INK_DARK, (tab.x + 30, tab.y + 21))
            return
        card = R(30, 80, 300, 300)
        pygame.draw.rect(s, (20, 14, 10), card.move(4, 5))
        pygame.draw.rect(s, (236, 230, 212), card)
        pygame.draw.rect(s, (200, 40, 40), (card.centerx - 6, card.y - 4, 12, 12), border_radius=6)
        text(s, "RESEARCH NOTE", f.small, (160, 40, 30), (card.x + 14, card.y + 14))
        text(s, name, f.body, INK_DARK, (card.x + 14, card.y + 38))
        text(s, tag, f.small, INK_MUTED, (card.x + 14, card.y + 62))
        rx = card.x + 14
        for role in roles:
            col = {"CLAIM": PHOSPHOR_GREEN, "RISK": ALERT_RED, "GUARDRAIL": AMBER}[role]
            w = f.tiny.size(role)[0] + 10
            pygame.draw.rect(s, col, (rx, card.y + 86, w, 18))
            text(s, role, f.tiny, INK_DARK, (rx + 5, card.y + 88))
            rx += w + 4
        draw_wrapped(s, finding, f.small, INK_DARK, (card.x + 14, card.y + 114, card.width - 28, 150), line_spacing=2)
        text(s, "[N] / click / ESC: close", f.tiny, INK_MUTED, (card.centerx, card.bottom - 22), anchor="midtop")

    def draw_tutorial(self, s):
        g = self.g
        f = g.fonts
        rect, msg = D.TUTORIAL[self.tut_step]
        hr = R(rect).inflate(12, 12)
        shade = (4, 6, 8, 190)
        for r in ((0, 54, WIDTH, hr.y - 54), (0, hr.bottom, WIDTH, HEIGHT - hr.bottom),
                  (0, hr.y, hr.x, hr.height), (hr.right, hr.y, WIDTH - hr.right, hr.height)):
            if r[2] > 0 and r[3] > 0:
                sh = pygame.Surface((r[2], r[3]), pygame.SRCALPHA)
                sh.fill(shade)
                s.blit(sh, (r[0], r[1]))
        pulse = 2 + int(2 * math.sin(g.tick * 0.2))
        pygame.draw.rect(s, AMBER, hr.inflate(pulse, pulse), 3, border_radius=6)
        bub_y = hr.bottom + 16 if hr.bottom < 400 else hr.y - 136
        bub = R(200, bub_y, 880, 120)
        draw_panel(s, bub, bg=(30, 22, 26), border=(220, 120, 130), border_w=3)
        draw_portrait(s, g.sprites, "prof", (bub.x + 14, bub.y + 14, 92, 92), g.tick, "happy", border=(220, 120, 130))
        text(s, f"{CAST['prof']['name']}  //  TUTORIAL {self.tut_step + 1}/{len(D.TUTORIAL)}", f.small,
             (240, 150, 160), (bub.x + 122, bub.y + 12))
        draw_wrapped(s, msg, f.body, TEXT_LIGHT, (bub.x + 122, bub.y + 36, bub.width - 140, 60), line_spacing=2)
        text(s, "[ENTER] or click: next    [BACKSPACE]: skip tutorial", f.tiny, TEXT_MUTED,
             (bub.right - 14, bub.bottom - 20), anchor="topright")


    def draw_citation(self, s):
        c = self.citation
        if not c:
            return
        f = self.g.fonts
        slip = pygame.Surface((440, 128), pygame.SRCALPHA)
        slip.fill((246, 196, 206))
        pygame.draw.rect(slip, (190, 90, 110), (0, 0, 440, 128), 3)
        for x in range(0, 440, 10):
            pygame.draw.circle(slip, (190, 90, 110), (x + 5, 4), 2)
        text(slip, f"CITATION #{c['num']}  //  FAB VERIFICATION AUTHORITY", f.small, (120, 20, 40), (14, 12))
        text(slip, "Protocol violated:", f.tiny, (90, 40, 50), (14, 40))
        text(slip, c["rule"], f.small, (40, 16, 20), (14, 60))
        text(slip, c["penalty"], f.body, (170, 20, 30), (14, 92))
        t = min(1.0, self.cit_age / 0.35)
        img = pygame.transform.rotozoom(slip, 3, 1.0)
        y = int(200 - (1 - (1 - t) ** 3) * 0 - (1 - t) * 240)
        s.blit(img, img.get_rect(center=(640, y)))

    def draw_diff_tab(self, s):
        f = self.g.fonts
        r = R(BTN_DIFF)
        on = self.diff_mode
        done = self.t["id"] in self.diffs
        col = ALERT_RED if done else (240, 120, 140)
        pygame.draw.rect(s, (60, 20, 34) if on else (34, 22, 30), r, border_radius=4)
        pygame.draw.rect(s, col, r, 2, border_radius=4)
        text(s, "LINKED" if done else ("[D] ON" if on else "[D] DIFF"), f.tiny, TEXT_LIGHT, r.center, anchor="center")

    def draw_reaction(self, s):
        if not self.decided or self.stamp_age > 4.5 or self.arrival or self.hunt_open:
            return
        f = self.g.fonts
        line = REACTIONS[self.visitor()][0 if self.choice == self.verbs[0] else 1]
        w = f.small.size(line)[0] + 28
        bub = R(30, 590, w, 34)
        draw_panel(s, bub, bg=PAPER_BG, border=PAPER_EDGE, radius=8)
        pygame.draw.polygon(s, PAPER_BG, [(44, bub.bottom - 1), (58, bub.bottom - 1), (46, bub.bottom + 10)])
        text(s, line, f.small, INK_DARK, (bub.x + 14, bub.centery), anchor="midleft")

    def draw_bottom_bar(self, s):
        f = self.g.fonts
        g = self.g
        cid = self.visitor()
        glitch = cid == "chip" and self.decided and self.choice == self.verbs[1]
        draw_portrait(s, g.sprites, cid, MINI_PORTRAIT, g.tick, self.visitor_mood(), glitch=glitch,
                      border=self.accent)
        tag = R(MINI_PORTRAIT[0], MINI_PORTRAIT[1] + 52, 70, 18)
        pygame.draw.rect(s, (40, 34, 20), tag)
        text(s, "[W] ASK", f.tiny, AMBER, tag.center, anchor="center")
        hb = R(BTN_HINT)
        hint_ok = g.diff()["hint"] is not None
        draw_panel(s, hb, bg=(40, 22, 28) if hint_ok else (24, 22, 24), border=(220, 120, 130) if hint_ok else PANEL_BORDER)
        draw_portrait(s, g.sprites, "prof", (hb.x + 12, hb.y + 6, 40, 40), g.tick, "happy",
                      border=(220, 120, 130) if hint_ok else PANEL_BORDER)
        text(s, "[X] HINT", f.tiny, (240, 150, 160) if hint_ok else TEXT_MUTED, (hb.centerx, hb.y + 50), anchor="midtop")
        kind = self.probe_kind()
        if kind is not None:
            pr = R(BTN_PROBE)
            solved = self.t["id"] in self.probes
            label = {WaveViewer: "WAVES", SignalLab: "SIGNAL", GridBalancer: "REPLAN"}[kind]
            draw_button(s, pr, "", f.h2, bg=(20, 44, 40) if not solved else (24, 60, 40),
                        border=PHOSPHOR_GREEN if solved else (90, 200, 190), tick=g.tick)
            text(s, f"{label} [P]", f.h2, TEXT_LIGHT, (pr.centerx, pr.y + 12), anchor="midtop")
            text(s, "FOUND" if solved else "mini-game", f.small, PHOSPHOR_GREEN if solved else TEXT_MUTED,
                 (pr.centerx, pr.y + 42), anchor="midtop")
        tagged = self.t["id"] in self.found
        sub = "FAULT TAGGED" if tagged else ("X-ray the model" if not self.hunt_seen else "inspected")
        r = R(BTN_INSPECT)
        draw_button(s, r, "", f.h2, bg=(40, 30, 56) if not tagged else (24, 60, 40),
                    border=PHOSPHOR_GREEN if tagged else (170, 130, 240),
                    hot=not self.hunt_seen and not self.decided, tick=g.tick)
        text(s, "INSPECT 3D  [I]", f.h2, TEXT_LIGHT, (r.centerx, r.y + 12), anchor="midtop")
        text(s, sub, f.small, PHOSPHOR_GREEN if tagged else TEXT_MUTED, (r.centerx, r.y + 42), anchor="midtop")

    def draw_arrival(self, s):
        g = self.g
        f = g.fonts
        t = self.t
        cid = self.visitor()
        p = CAST[cid]
        s.blit(g.dim, (0, 0))
        card = R(230, 92, 820, 500)
        draw_panel(s, card, bg=(22, 27, 32), border=self.accent, border_w=3)
        text(s, f"WINDOW // VISITOR WITH TICKET {t['id']}", f.small, self.accent, (card.x + 24, card.y + 16))
        speed = g.text_speed()
        says = t["says"]
        n = min(len(says), int(self.arrival_age * speed))
        talking = n < len(says)
        draw_portrait(s, g.sprites, cid, (card.x + 28, card.y + 48, 176, 176), g.tick, t.get("mood", "neutral"),
                      talking=talking, border=self.accent)
        text(s, p["name"], f.title, TEXT_LIGHT, (card.x + 230, card.y + 44))
        role = CHIP_ROLES[self.index] if cid == "chip" else p["role"]
        text(s, role, f.small, TEXT_MUTED, (card.x + 232, card.y + 86))
        bub = R(card.x + 230, card.y + 114, 560, 110)
        pygame.draw.polygon(s, PAPER_BG, [(bub.x, bub.y + 30), (bub.x - 18, bub.y + 44), (bub.x, bub.y + 56)])
        draw_panel(s, bub, bg=PAPER_BG, border=PAPER_EDGE, radius=8)
        draw_wrapped(s, '"' + says[:n] + ('"' if not talking else ""), f.body, INK_DARK,
                     (bub.x + 14, bub.y + 12, bub.width - 28, bub.height - 20), line_spacing=3)
        pe = R(card.x + 28, card.y + 246, 762, 112)
        draw_panel(s, pe, bg=(40, 34, 20), border=AMBER)
        text(s, "IN PLAIN ENGLISH", f.small, AMBER, (pe.x + 14, pe.y + 10))
        draw_wrapped(s, t["plain"], f.body, TEXT_LIGHT, (pe.x + 14, pe.y + 34, pe.width - 28, 74), line_spacing=3)
        text(s, f"SOURCE: {t['source']}", f.small, TEXT_MUTED, (card.x + 28, card.y + 374))
        if g.owned("tabs"):
            text(s, f"RULEBOOK TAB: rule {t['rule']} applies to this ticket.", f.small, AMBER,
                 (card.x + 420, card.y + 374))
        text(s, "Compare spec vs. draft [D], X-ray it in 3D [I], check the Rulebook [B], then stamp.",
             f.small, TEXT_MUTED,
             (card.x + 28, card.y + 396))
        draw_button(s, BTN_TAKE, "TAKE THE TICKET [ENTER]", f.h2, bg=ui.mix((22, 27, 32), self.accent, 0.3),
                    border=self.accent, hot=not talking, tick=g.tick)

    def draw_hunt(self, s):
        g = self.g
        f = g.fonts
        t = self.t
        model_name = t["hunt"][0]
        mesh = view3d.get_model(model_name)
        fault = self.fault()
        s.blit(g.dim, (0, 0))
        vp = R(VIEWPORT)
        view = pygame.Surface(vp.size)
        view.fill((8, 10, 14))
        for gx in range(0, vp.width, 40):
            pygame.draw.line(view, (16, 22, 28), (gx, 0), (gx, vp.height), 1)
        for gy in range(0, vp.height, 40):
            pygame.draw.line(view, (16, 22, 28), (0, gy), (vp.width, gy), 1)
        center = (vp.width // 2, vp.height // 2 + 30)
        pulse = 0.5 + 0.5 * math.sin(g.tick * 0.2)
        self.anchors = view3d.render(view, mesh, self.cam, center)
        local = (self.mouse[0] - vp.x, self.mouse[1] - vp.y)
        inside = vp.collidepoint(self.mouse)
        if inside:
            xr = pygame.Surface(vp.size)
            xr.fill((4, 16, 20))
            view3d.render(xr, mesh, self.cam, center, xray=True, defect=fault, pulse=pulse)
            lr = g.lens_radius()
            lens = view3d.make_lens(xr, local, lr)
            view.blit(lens, (local[0] - lr, local[1] - lr))
            pygame.draw.circle(view, (170, 130, 240), local, lr, 3)
            pygame.draw.circle(view, (60, 40, 90), local, lr + 4, 2)
            pygame.draw.line(view, (170, 130, 240), (local[0] - 8, local[1]), (local[0] + 8, local[1]), 1)
            pygame.draw.line(view, (170, 130, 240), (local[0], local[1] - 8), (local[0], local[1] + 8), 1)
        if t["id"] in self.found and fault in self.anchors:
            (ax, ay), facing = self.anchors[fault]
            if facing:
                pygame.draw.circle(view, PHOSPHOR_GREEN, (int(ax), int(ay)), 16, 2)
                text(view, "TAGGED", f.small, PHOSPHOR_GREEN, (int(ax) + 20, int(ay) - 22))
        s.blit(view, vp.topleft)
        pygame.draw.rect(s, (170, 130, 240), vp, 3)
        text(s, "3D INSPECTION // " + HUNT_TITLES[model_name], f.h2, (170, 130, 240), (vp.x + 16, vp.y + 12))
        text(s, f"yaw {math.degrees(self.cam.yaw) % 360:5.1f}   tilt {math.degrees(self.cam.pitch):4.1f}   "
                f"zoom {self.cam.zoom:.2f}x", f.tiny, TEXT_MUTED, (vp.x + 16, vp.bottom - 22))
        # side panel
        side = R(HUNT_SIDE)
        draw_panel(s, side, bg=(20, 18, 28), border=(170, 130, 240))
        draw_portrait(s, g.sprites, self.visitor(), (side.x + 16, side.y + 16, 72, 72), g.tick,
                      self.visitor_mood(), border=self.accent)
        text(s, CAST[self.visitor()]["name"], f.body, TEXT_LIGHT, (side.x + 100, side.y + 22))
        text(s, f"ticket {t['id']}", f.small, TEXT_MUTED, (side.x + 100, side.y + 48))
        y = draw_wrapped(s, "HOW TO INSPECT", f.small, AMBER, (side.x + 16, side.y + 104, 300, 20))
        y = draw_wrapped(s, "- Mouse = X-ray lens. Click a red glow to tag it.\n- Drag or arrow keys to rotate.\n"
                            "- Wheel or +/- to zoom.  [I] closes.", f.small, TEXT_LIGHT,
                         (side.x + 16, y + 2, 304, 120), line_spacing=2, blank_h=0)
        tagged = t["id"] in self.found
        col = PHOSPHOR_GREEN if tagged else (AMBER if self.hunt_msg.startswith("Nothing") else TEXT_LIGHT)
        msg_box = R(side.x + 16, y + 14, 304, 150)
        draw_panel(s, msg_box, bg=(12, 12, 18), border=col)
        draw_wrapped(s, self.hunt_msg, f.small, col, msg_box.inflate(-20, -16), line_spacing=2)
        if tagged:
            draw_wrapped(s, "WHY IT MATTERS: " + t["plain"], f.small, TEXT_LIGHT,
                         (side.x + 16, msg_box.bottom + 12, 304, 140), line_spacing=2)
        else:
            draw_wrapped(s, "Not every ticket hides a fault. Rejecting clean work is a mistake too.", f.small,
                         TEXT_MUTED, (side.x + 16, msg_box.bottom + 12, 304, 140), line_spacing=2)
        draw_button(s, BTN_HUNT_CLOSE, "BACK TO DESK  [I]", f.h2, bg=(40, 30, 56), border=(170, 130, 240))

    def draw_left(self, s):
        pass

    def draw_center(self, s):
        pass

    def draw_right(self, s):
        pass

    def draw_wafer_block(self, s):
        f = self.g.fonts
        g = self.g
        draw_panel(s, RIGHT_RECT)
        text(s, "FOUNDRY WAFER STATUS", f.small, AMBER, (962, 86))
        fried = g.wafer < 70 or (self.decided and not self.correct)
        key = "wafer_fried" if fried else "wafer_good"
        if g.sprites.get(key):
            s.blit(g.sprites[key], (1036, 116))
        else:
            ui.draw_fallback_wafer(s, (1100, 180), 62, fried=fried, tick=g.tick)
        ui.draw_bar(s, (962, 260, 276, 22), g.wafer / 100.0, f.small, "WAFER INTEGRITY")


# ===========================================================================
# SHIFT 1 -- Digital RTL Desk
# ===========================================================================
class RtlShift(Shift):
    title = "DIGITAL RTL DESK"
    short = "S1"
    accent = PHOSPHOR_GREEN
    bg_key = "desk_bg"
    stamp_center = (640, 425)
    intro_msg = "Inspect the Verilog against the spec. Press [A] APPROVE or [Q] QUARANTINE. Toggle [G] Guardrails."
    next_msg = "New ticket arrived. Cross-check the Verilog against the specification before stamping."
    BTN_G = (42, 470, 276, 70)

    def reset(self):
        self.guard = False
        super().reset()

    def on_key(self, key):
        if key == pygame.K_g:
            self.toggle()

    def on_click(self, pos):
        if R(self.BTN_G).collidepoint(pos):
            self.toggle()

    def toggle(self):
        self.guard = not self.guard
        if self.guard:
            self.g.use_tool("guardrails")
        self.g.sfx.play("tool" if self.guard else "click")
        if not self.decided:
            self.say("GUARDRAILS ON: HaVen-style symbolic check + OpenRTLSet grounding scanning the draft."
                     if self.guard else "GUARDRAILS OFF: manual inspection only.",
                     PHOSPHOR_GREEN if self.guard else TEXT_LIGHT)

    def draw_left(self, s):
        f = self.g.fonts
        t = self.t
        buggy = t["expected"] == "QUARANTINE"
        glitch = (self.decided and not self.correct) or (buggy and self.guard)
        draw_panel(s, LEFT_RECT)
        text(s, "AI COPILOT TELEMETRY", f.small, AMBER, (42, 86))
        pr = R(100, 114, 160, 160)
        key = "copilot_glitch" if glitch else "copilot_ok"
        if self.g.sprites.get(key):
            s.blit(self.g.sprites[key], pr.topleft)
            pygame.draw.rect(s, ALERT_RED if glitch else PHOSPHOR_GREEN, pr, 2)
        else:
            draw_portrait(s, self.g.sprites, "chip", pr, self.g.tick, "happy", glitch=glitch,
                          border=ALERT_RED if glitch else PHOSPHOR_GREEN)
        mode = "MODE: HaVen + OpenRTLSet" if self.guard else "MODE: UNGROUNDED LLM"
        text(s, mode, f.small, PHOSPHOR_GREEN if self.guard else AMBER, (42, 286))
        ui.draw_oscilloscope(s, R(42, 314, 276, 98), self.g.phase, noisy=glitch)
        text(s, "SIGNAL INTEGRITY TRACE", f.small, TEXT_MUTED, (42, 420))
        on = self.guard
        draw_panel(s, self.BTN_G, bg=(22, 68, 46) if on else (46, 36, 24), border=PHOSPHOR_GREEN if on else AMBER)
        text(s, "GUARDRAILS: ON  [G]" if on else "GUARDRAILS: OFF [G]", f.body,
             PHOSPHOR_GREEN if on else AMBER, (58, 482))
        text(s, "HaVen + OpenRTLSet Scanner", f.small, TEXT_LIGHT, (58, 512))
        self.draw_progress(s)

    def draw_center(self, s):
        f = self.g.fonts
        t = self.t
        buggy = t["expected"] == "QUARANTINE"
        draw_panel(s, CENTER_RECT, bg=PAPER_BG, border=PAPER_EDGE, border_w=3)
        self.draw_header(s, PAPER_DARK, INK_DARK, INK_MUTED)
        text(s, "ENGINEERING SPECIFICATION:", f.small, INK_BROWN, (374, 144))
        self.draw_spec(s, f.body, INK_DARK, (374, 164, 532, 80), line_spacing=2)
        reveal = self.guard or self.decided
        self.draw_code_box(s, (374, 248, 532, 206), t["code"], hl=t["bug_line"] if reveal else None)
        diag = R(374, 468, 532, 134)
        if reveal:
            draw_panel(s, diag, bg=(245, 224, 218) if buggy else (224, 236, 224),
                       border=ALERT_RED if buggy else PHOSPHOR_DIM)
            draw_wrapped(s, t["guardrail_note"], f.body, INK_DARK, (diag.x + 12, diag.y + 12, diag.width - 24, 110))
        else:
            draw_panel(s, diag, bg=PAPER_DARK, border=(160, 154, 138))
            draw_wrapped(s, "MANUAL INSPECTION ONLY.\nToggle [G] HaVen + OpenRTLSet guardrails on the left "
                            "console to run symbolic & logic checks.", f.body, (75, 75, 75),
                         (diag.x + 12, diag.y + 16, diag.width - 24, 100))

    def draw_right(self, s):
        self.draw_wafer_block(s)


# ===========================================================================
# SHIFT 2 -- Analog & Schematic Bench
# ===========================================================================
class AnalogShift(Shift):
    title = "ANALOG & SCHEMATIC BENCH"
    short = "S2"
    accent = COPPER
    bg_key = "bench_bg"
    stamp_center = (700, 566)
    intro_msg = ("Analog bench online. Run [K] Knowledge-Graph lookup and [S] ngspice sim, then stamp "
                 "[A] APPROVE or [Q] QUARANTINE.")
    next_msg = "New schematic request on the bench. Look up the parts [K] and simulate [S] before stamping."
    BTN_K = (42, 470, 276, 50)
    BTN_S = (962, 278, 276, 40)
    # static background constellation for the knowledge graph
    CONSTELLATION = [(52, 122), (96, 112), (150, 126), (214, 116), (270, 124), (308, 150), (62, 178),
                     (300, 214), (48, 246), (306, 268), (70, 292), (130, 300), (230, 298), (286, 300)]

    def on_ticket(self):
        self.kg_t = -1.0   # <0 = not run
        self.sim_t = -1.0

    def on_key(self, key):
        if key == pygame.K_k:
            self.run_kg()
        elif key == pygame.K_s:
            self.run_sim()

    def on_click(self, pos):
        if R(self.BTN_K).collidepoint(pos):
            self.run_kg()
        elif R(self.BTN_S).collidepoint(pos):
            self.run_sim()

    def run_kg(self):
        self.g.use_tool("kg")
        if self.kg_t < 0:
            self.kg_t = 0.0
            self.g.sfx.play("tool")
            if not self.decided:
                self.say("KNOWLEDGE GRAPH: querying component ratings and stored circuit relations...", COPPER)

    def run_sim(self):
        self.g.use_tool("sim")
        if self.sim_t < 0:
            self.sim_t = 0.0
            self.g.sfx.play("tool")
            if not self.decided:
                self.say("NGSPICE: running the netlist through the simulator...", COPPER)

    def on_update(self, dt):
        if self.kg_t >= 0:
            prev = self.kg_t
            self.kg_t = min(1.0, self.kg_t + dt / 1.4)
            if prev < 1.0 <= self.kg_t and not self.decided:
                ok = all(r[2] for r in self.t["kg"])
                self.say(self.t["kg_verdict"], PHOSPHOR_GREEN if ok else ALERT_RED)
        if self.sim_t >= 0:
            prev = self.sim_t
            self.sim_t = min(1.0, self.sim_t + dt / 1.6)
            if prev < 1.0 <= self.sim_t and not self.decided:
                sim = self.t["sim"]
                self.say("NGSPICE RESULT: " + sim["label"], PHOSPHOR_GREEN if sim["ok"] else ALERT_RED)

    # --- left: knowledge graph ---
    def draw_left(self, s):
        f = self.g.fonts
        t = self.t
        tick = self.g.tick
        draw_panel(s, LEFT_RECT, bg=(30, 26, 22), border=(110, 80, 50))
        text(s, "KNOWLEDGE GRAPH LOOKUP", f.small, COPPER, (42, 86))
        area = R(36, 108, 288, 196)
        draw_panel(s, area, bg=(20, 18, 16), border=(70, 56, 40))
        # constellation
        pts = self.CONSTELLATION
        for i in range(len(pts)):
            a, b = pts[i], pts[(i * 5 + 3) % len(pts)]
            pygame.draw.line(s, (52, 44, 34), a, b, 1)
        for p in pts:
            pygame.draw.circle(s, (80, 66, 48), p, 3)
        center = (180, 206)
        sats = [(84, 146), (276, 146), (84, 268), (276, 268)]
        run = self.kg_t >= 0
        for i, (lab, val, ok) in enumerate(t["kg"]):
            start = i * 0.2
            prog = 0.0 if not run else max(0.0, min(1.0, (self.kg_t - start) / 0.25))
            sp = sats[i]
            if prog > 0:
                end = (int(ui.lerp(center[0], sp[0], prog)), int(ui.lerp(center[1], sp[1], prog)))
                pygame.draw.line(s, PHOSPHOR_GREEN if ok else ALERT_RED, center, end, 2)
            col = (PHOSPHOR_GREEN if ok else ALERT_RED) if prog >= 1 else (70, 60, 46)
            pygame.draw.circle(s, (20, 18, 16), sp, 13)
            pygame.draw.circle(s, col, sp, 13, 2)
            text(s, str(i + 1), f.small, col, sp, anchor="center")
        # center node
        pulse = 0 if run else int(2 + 2 * math.sin(tick * 0.2))
        cr = R(0, 0, 170, 34)
        cr.center = center
        draw_panel(s, cr.inflate(pulse, pulse), bg=(52, 34, 20), border=COPPER)
        label = t["kg_center"] if run else "QUERY  [K]"
        lbl = f.tiny.render(label, True, TEXT_LIGHT)
        if lbl.get_width() > cr.width - 8:
            lbl = pygame.transform.smoothscale(lbl, (cr.width - 8, lbl.get_height()))
        s.blit(lbl, lbl.get_rect(center=center))
        # rows
        y = 312
        for i, (lab, val, ok) in enumerate(t["kg"]):
            shown = run and self.kg_t >= i * 0.2 + 0.25
            text(s, f"{i + 1}. {lab}", f.tiny, TEXT_MUTED, (42, y))
            if shown:
                tag = "[OK]" if ok else "[!!]"
                text(s, f"{tag} {val}", f.tiny, PHOSPHOR_GREEN if ok else ALERT_RED, (58, y + 16))
            else:
                text(s, "  ????", f.tiny, (90, 80, 64), (58, y + 16))
            y += 38
        draw_button(s, self.BTN_K, "RUN KG LOOKUP  [K]" if not run else "KG LOOKUP: DONE", f.body,
                    enabled=True, bg=(70, 44, 22) if not run else (40, 34, 28), border=COPPER,
                    hot=not run and not self.decided, tick=tick)
        self.draw_progress(s, color=COPPER)

    # --- center: blueprint ---
    def draw_center(self, s):
        f = self.g.fonts
        t = self.t
        draw_panel(s, CENTER_RECT, bg=BLUEPRINT_BG, border=(70, 110, 160), border_w=3)
        cr = R(CENTER_RECT)
        for gx in range(cr.left + 12, cr.right, 16):
            pygame.draw.line(s, BLUEPRINT_GRID, (gx, 136), (gx, cr.bottom - 4), 1)
        for gy in range(140, cr.bottom, 16):
            pygame.draw.line(s, BLUEPRINT_GRID, (cr.left + 4, gy), (cr.right - 4, gy), 1)
        self.draw_header(s, (14, 28, 52), COPPER, (150, 180, 210))
        text(s, "DESIGN REQUEST:", f.small, COPPER, (374, 144))
        self.draw_spec(s, f.small, BLUEPRINT_INK, (374, 164, 532, 66), line_spacing=2)
        nl = R(374, 236, 330, 226)
        draw_panel(s, nl, bg=(10, 20, 36), border=(70, 110, 160))
        s.set_clip(nl.inflate(-4, -4))
        y = nl.y + 8
        step = 21 if len(t["netlist"]) <= 10 else 19
        self.line_rects = {}
        for li, line in enumerate(t["netlist"]):
            self.line_rects[li] = R(nl.x + 4, y - 2, nl.width - 8, step)
            col = AMBER if ("CHATBOT" in line or "REQUEST" in line or "Av = +" in line) else BLUEPRINT_INK
            if line.startswith("*") or line.startswith("#"):
                col = col if col == AMBER else (120, 150, 180)
            text(s, line, f.tiny, col, (nl.x + 8, y))
            y += step
        s.set_clip(None)
        sch = R(712, 236, 194, 226)
        draw_panel(s, sch, bg=(16, 34, 62), border=(70, 110, 160))
        ui.draw_schematic(s, t["schematic"], sch, f.tiny, accent=COPPER, tick=self.g.tick)
        diag = R(374, 468, 532, 134)
        kg_done = self.kg_t >= 1.0
        sim_done = self.sim_t >= 1.0
        if kg_done or sim_done or self.decided:
            kg_ok = all(r[2] for r in t["kg"])
            ok = kg_ok and t["sim"]["ok"]
            draw_panel(s, diag, bg=(14, 30, 24) if ok else (40, 18, 18), border=PHOSPHOR_GREEN if ok else ALERT_RED)
            y = diag.y + 10
            if kg_done or self.decided:
                y = draw_wrapped(s, t["kg_verdict"], f.small, PHOSPHOR_GREEN if kg_ok else ALERT_RED,
                                 (diag.x + 12, y, diag.width - 24, 40), line_spacing=1)
            if sim_done or self.decided:
                y = draw_wrapped(s, "NGSPICE: " + t["sim"]["label"], f.small,
                                 PHOSPHOR_GREEN if t["sim"]["ok"] else ALERT_RED,
                                 (diag.x + 12, y + 2, diag.width - 24, 40), line_spacing=1)
        else:
            draw_panel(s, diag, bg=(14, 26, 44), border=(70, 110, 160))
            draw_wrapped(s, "BENCH CHECKS PENDING.\nRun [K] knowledge-graph lookup (left) and [S] ngspice "
                            "simulation (right) before you sign.", f.small, (150, 180, 210),
                         (diag.x + 12, diag.y + 12, diag.width - 24, 100), line_spacing=2)
            y = diag.y + 80
        if t.get("badge"):
            b = R(diag.x + 10, diag.bottom - 34, diag.width - 20, 26)
            draw_panel(s, b, bg=(52, 34, 20), border=COPPER)
            text(s, t["badge"], f.tiny, AMBER, b.center, anchor="center")

    # --- right: ngspice scope ---
    def draw_right(self, s):
        f = self.g.fonts
        g = self.g
        t = self.t
        draw_panel(s, RIGHT_RECT, bg=(30, 26, 22), border=(110, 80, 50))
        text(s, "NGSPICE SIMULATION CHECK", f.small, COPPER, (962, 86))
        scope = R(962, 108, 276, 128)
        ui.draw_scope_grid(s, scope, bg=(16, 14, 10), border=(110, 80, 50), grid=(44, 36, 26), dx=23, dy=21)
        run = self.sim_t >= 0
        kind = t["sim"]["kind"]
        reveal = max(0.0, self.sim_t) if run else 0.0
        if run:
            if kind == "sine":
                ui.draw_trace(s, scope, lambda u: 0.12 * math.sin(u * 28), (90, 120, 160), 1, reveal)
                ui.draw_trace(s, scope, lambda u: 0.62 * math.sin(u * 28), PHOSPHOR_GREEN, 2, reveal)
                text(s, "in", f.tiny, (90, 120, 160), (scope.x + 6, scope.y + 4))
                text(s, "out", f.tiny, PHOSPHOR_GREEN, (scope.x + 30, scope.y + 4))
            elif kind == "inverted":
                ui.draw_trace(s, scope, lambda u: 0.35 * math.sin(u * 22), (90, 120, 160), 1, reveal)
                ui.draw_trace(s, scope, lambda u: -0.75 * math.sin(u * 22), ALERT_RED, 2, reveal)
                text(s, "in", f.tiny, (90, 120, 160), (scope.x + 6, scope.y + 4))
                text(s, "out (inverted)", f.tiny, ALERT_RED, (scope.x + 30, scope.y + 4))
            elif kind == "bode":
                fc_u = 0.45

                def bode(u):
                    ratio = 10 ** ((u - fc_u) * 4)
                    db = -10 * math.log10(1 + ratio * ratio)
                    return 0.7 + db / 30.0
                ui.draw_trace(s, scope, bode, PHOSPHOR_GREEN, 2, reveal)
                if reveal > fc_u:
                    x = scope.x + 6 + int((scope.width - 12) * fc_u)
                    for yy in range(scope.y + 4, scope.bottom - 4, 6):
                        pygame.draw.line(s, AMBER, (x, yy), (x, yy + 3), 1)
                    text(s, "-3 dB @ 1.59 kHz", f.tiny, AMBER, (x + 4, scope.y + 4))
                text(s, "|H(f)| AC sweep", f.tiny, PHOSPHOR_GREEN, (scope.x + 6, scope.bottom - 18))
            elif kind == "band":
                def gain(u):
                    return 0.5 * math.exp(-((u - 0.5) ** 2) / 0.04) - 0.2
                for k in range(-5, 6, 2):
                    ui.draw_trace(s, scope, lambda u, k=k: gain(u) + k * 0.04, AMBER_DIM, 1, reveal, step=6)
                ui.draw_trace(s, scope, gain, AMBER, 2, reveal)
                if (g.tick // 18) % 2 == 0:
                    text(s, "ESTIMATE ONLY", f.small, ALERT_RED, scope.center, anchor="center")
        else:
            text(s, "NO TRACE: PRESS [S]", f.small, (110, 90, 60), scope.center, anchor="center")
        if self.sim_t >= 1.0:
            draw_wrapped(s, t["sim"]["label"], f.tiny, PHOSPHOR_GREEN if t["sim"]["ok"] else ALERT_RED,
                         (962, 239, 276, 32), line_spacing=0)
        draw_button(s, self.BTN_S, "RUN NGSPICE SIM  [S]" if not run else "SIMULATION: DONE", f.small,
                    bg=(70, 44, 22) if not run else (40, 34, 28), border=COPPER,
                    hot=not run and not self.decided, tick=g.tick)
        # compact wafer integrity under the controls
        ui.draw_bar(s, (962, 572, 276, 14), g.wafer / 100.0, f.small, "WAFER INTEGRITY")


# ===========================================================================
# SHIFT 3 -- Pre-Silicon Verification & IP Firewall
# ===========================================================================
class VerifyShift(Shift):
    title = "PRE-SILICON VERIFICATION & IP FIREWALL"
    short = "S3"
    accent = LAB_CYAN
    bg_key = "verify_bg"
    stamp_center = (770, 410)
    intro_msg = ("Verification lab online. Use [V] VerilogReader, [F] RTLFixer, and [C] CircuitGuard, "
                 "then stamp [A] or [Q].")
    next_msg = "Next build in the queue. Run the tool this ticket needs and watch the IP leakage meter."
    BTN_C = (42, 330, 276, 62)
    BTN_V = (42, 404, 276, 46)
    BTN_F = (42, 458, 276, 46)

    def reset(self):
        self.guard = False
        super().reset()

    def on_ticket(self):
        self.cov_t = -1.0
        self.fix_step = 0
        tgt = self.target_similarity()
        self.needle = tgt

    def target_similarity(self):
        t = self.t
        if self.guard:
            return t.get("similarity_guarded", t["similarity"] * 0.2)
        return t["similarity"]

    # gating & guard-dependent outcome
    def gate(self):
        tool = self.t.get("tool")
        if tool == "verilogreader" and self.cov_t < 1.0:
            return "PROCEDURE: run [V] VerilogReader coverage before sign-off. The deep branch is unverified."
        if tool == "rtlfixer" and self.fix_step < len(RTLFIXER_STEPS):
            return "PROCEDURE: the module doesn't compile yet. Step [F] RTLFixer until the build passes."
        return None

    def expected(self):
        if self.guard and "expected_guarded" in self.t:
            return self.t["expected_guarded"]
        return self.t["expected"]

    def result_msgs(self):
        t = self.t
        if self.guard and "pass_msg_guarded" in t:
            return t["pass_msg_guarded"], t["fail_msg_guarded"]
        return t["pass_msg"], t["fail_msg"]

    def on_key(self, key):
        if key == pygame.K_c:
            self.toggle_guard()
        elif key == pygame.K_v:
            self.run_cov()
        elif key == pygame.K_f:
            self.step_fix()

    def on_click(self, pos):
        if R(self.BTN_C).collidepoint(pos):
            self.toggle_guard()
        elif R(self.BTN_V).collidepoint(pos):
            self.run_cov()
        elif R(self.BTN_F).collidepoint(pos):
            self.step_fix()

    def toggle_guard(self):
        if self.decided:
            self.say("Ticket already stamped. The CircuitGuard setting is locked for this build.", AMBER)
            return
        self.guard = not self.guard
        if self.guard:
            self.g.use_tool("circuitguard")
        self.hunt_msg = ""
        self.g.sfx.play("tool" if self.guard else "click")
        if self.guard:
            self.say("CIRCUITGUARD ON: inference-time activation steering suppresses memorized RTL patterns.", LAB_CYAN)
        else:
            self.say("CIRCUITGUARD OFF: raw 8B model output.", TEXT_LIGHT)

    def run_cov(self):
        if self.t.get("tool") != "verilogreader":
            self.say("VERILOGREADER: no open coverage target on this ticket.", TEXT_MUTED)
            self.g.sfx.play("deny")
            return
        self.g.use_tool("verilogreader")
        if self.cov_t < 0:
            self.cov_t = 0.0
            self.g.sfx.play("tool")
            self.say("VERILOGREADER: LLM reads the design structure and generates targeted stimuli...", LAB_CYAN)

    def step_fix(self):
        if self.t.get("tool") != "rtlfixer":
            self.say("RTLFIXER: this build already compiles cleanly.", TEXT_MUTED)
            self.g.sfx.play("deny")
            return
        self.g.use_tool("rtlfixer")
        if self.fix_step < len(RTLFIXER_STEPS):
            _, msg, kind = RTLFIXER_STEPS[self.fix_step]
            self.fix_step += 1
            self.g.sfx.play("fail" if kind == "err" else "tool")
            col = {"err": ALERT_RED, "info": AMBER, "ok": PHOSPHOR_GREEN}[kind]
            self.say(f"RTLFIXER LOOP {self.fix_step}/{len(RTLFIXER_STEPS)}: {msg}", col)
        else:
            self.say("RTLFIXER: build already passing.", TEXT_MUTED)

    def on_update(self, dt):
        tgt = self.target_similarity()
        self.needle += (tgt - self.needle) * min(1.0, dt * 4.0)
        if self.cov_t >= 0:
            prev = self.cov_t
            self.cov_t = min(1.0, self.cov_t + dt / 2.4)
            if prev < 1.0 <= self.cov_t and not self.decided:
                self.say("COVERAGE CLOSED: targeted stimulus hit the deep branch (st==2 && tamper). "
                         "Random testing never reached it in this demo run.", PHOSPHOR_GREEN)
                self.g.sfx.play("ok")

    # --- drawing ---
    def draw_left(self, s):
        f = self.g.fonts
        tick = self.g.tick
        draw_panel(s, LEFT_RECT, bg=(16, 24, 34), border=LAB_CYAN_DIM)
        text(s, "IP FIREWALL // LEAKAGE METER", f.small, LAB_CYAN, (42, 86))
        ui.draw_gauge(s, (180, 214), 96, self.needle, "SIMILARITY TO SENSITIVE RTL (demo)", f.h2, f.tiny,
                      LAB_CYAN, threshold=0.5)
        on = self.guard
        draw_panel(s, self.BTN_C, bg=(18, 56, 70) if on else (46, 36, 24), border=LAB_CYAN if on else AMBER)
        text(s, "CIRCUITGUARD: ON  [C]" if on else "CIRCUITGUARD: OFF [C]", f.body, LAB_CYAN if on else AMBER,
             (58, 340))
        text(s, "activation steering @ inference", f.tiny, TEXT_LIGHT, (58, 368))
        tool = self.t.get("tool")
        v_need = tool == "verilogreader" and self.cov_t < 1.0
        f_need = tool == "rtlfixer" and self.fix_step < len(RTLFIXER_STEPS)
        draw_button(s, self.BTN_V, "RUN VERILOGREADER  [V]", f.small, bg=(18, 44, 60), border=LAB_CYAN,
                    hot=v_need and self.cov_t < 0, tick=tick, enabled=tool == "verilogreader")
        lbl = f"STEP RTLFIXER  [F]  {self.fix_step}/{len(RTLFIXER_STEPS)}" if tool == "rtlfixer" else "STEP RTLFIXER  [F]"
        draw_button(s, self.BTN_F, lbl, f.small, bg=(18, 44, 60), border=LAB_CYAN, hot=f_need, tick=tick,
                    enabled=tool == "rtlfixer")
        status = {
            "verilogreader": ("REQUIRED: coverage on deep branch", self.cov_t >= 1.0),
            "rtlfixer": ("REQUIRED: clean compile", self.fix_step >= len(RTLFIXER_STEPS)),
            "circuitguard": ("CHECK: leakage meter vs. threshold", None),
            "postsilicon": ("POST-SILICON: bench data returned", None),
        }.get(tool)
        if status:
            msg, done = status
            col = TEXT_MUTED if done is None else (PHOSPHOR_GREEN if done else AMBER)
            tag = "" if done is None else (" [DONE]" if done else " [OPEN]")
            text(s, msg + tag, f.tiny, col, (42, 522))
        self.draw_progress(s, color=LAB_CYAN)

    def current_code(self):
        t = self.t
        if t.get("tool") == "rtlfixer":
            st = RTLFIXER_STEPS[self.fix_step - 1][0] if self.fix_step > 0 else 0
            state = RTLFIXER_CODE_STATES[st]
            return state["code"], (state["hl"] if self.fix_step < len(RTLFIXER_STEPS) else None)
        if self.guard and t.get("code_guarded"):
            return t["code_guarded"], None
        hl = t.get("hl")
        if t.get("tool") == "verilogreader" and self.cov_t < 0:
            hl = None
        return t["code"], hl

    def draw_center(self, s):
        f = self.g.fonts
        t = self.t
        draw_panel(s, CENTER_RECT, bg=LAB_BG, border=LAB_CYAN_DIM, border_w=3)
        self.draw_header(s, (20, 36, 52), LAB_CYAN, (130, 170, 190))
        text(s, "VERIFICATION ORDER:", f.small, AMBER, (374, 144))
        self.draw_spec(s, f.small, TEXT_LIGHT, (374, 164, 532, 66), line_spacing=2)
        code, hl = self.current_code()
        leak = t.get("tool") == "circuitguard" and not self.guard
        self.draw_code_box(s, (374, 236, 532, 204), code, hl=hl, bg=(8, 14, 22), border=LAB_CYAN_DIM,
                           col=(150, 230, 245), hl_col=ALERT_RED if leak else AMBER,
                           hl_bg=(70, 20, 24) if leak else (60, 44, 16), spacing=21)
        self.draw_tool_console(s, R(374, 448, 532, 154))

    def draw_tool_console(self, s, box):
        f = self.g.fonts
        t = self.t
        tool = t.get("tool")
        draw_panel(s, box, bg=(6, 10, 16), border=LAB_CYAN_DIM)
        if tool == "verilogreader":
            text(s, "COVERAGE vs. CYCLES  (DEMO TRACE - illustrative)", f.tiny, TEXT_MUTED, (box.x + 10, box.y + 6))
            plot = R(box.x + 10, box.y + 26, box.width - 20, box.height - 54)
            pygame.draw.rect(s, (12, 20, 28), plot)
            pygame.draw.line(s, LAB_CYAN_DIM, (plot.x, plot.y + 6), (plot.right, plot.y + 6), 1)
            text(s, "100% coverage", f.tiny, LAB_CYAN_DIM, (plot.x + 4, plot.y + 8))
            if self.cov_t >= 0:
                rv = self.cov_t

                def rnd(u):
                    return 0.74 * (1 - math.exp(-5 * u))

                def tgt(u):
                    return min(1.0, 1.05 * (1 - math.exp(-6 * u)) + (0.12 if u > 0.55 else 0))

                for fn, col in ((rnd, TEXT_MUTED), (tgt, LAB_CYAN)):
                    pts = []
                    n = max(2, int(60 * rv))
                    for i in range(n + 1):
                        u = rv * i / n
                        pts.append((plot.x + int(u * plot.width), plot.bottom - 2 - int(fn(u) * (plot.height - 10))))
                    if len(pts) > 1:
                        pygame.draw.lines(s, col, False, pts, 2)
                if rv > 0.55:
                    hx = plot.x + int(0.55 * plot.width)
                    pygame.draw.circle(s, PHOSPHOR_GREEN, (hx, plot.y + 8), 5)
                    text(s, "deep branch HIT", f.tiny, PHOSPHOR_GREEN, (hx + 8, plot.y + 10))
            else:
                text(s, "press [V] to generate targeted stimuli", f.small, LAB_CYAN_DIM, plot.center, anchor="center")
            text(s, "-- RANDOM TESTING", f.tiny, TEXT_MUTED, (box.x + 10, box.bottom - 22))
            text(s, "-- VERILOGREADER (targeted stimuli)", f.tiny, LAB_CYAN, (box.x + 170, box.bottom - 22))
        elif tool == "rtlfixer":
            text(s, "RTLFIXER LOOP // compiler log -> retrieve guideline -> patch", f.tiny, TEXT_MUTED,
                 (box.x + 10, box.y + 6))
            y = box.y + 26
            if self.fix_step == 0:
                text(s, "press [F] to compile and start the repair loop", f.small, LAB_CYAN_DIM,
                     (box.centerx, box.centery + 6), anchor="center")
            for i in range(self.fix_step):
                _, msg, kind = RTLFIXER_STEPS[i]
                col = {"err": ALERT_RED, "info": AMBER, "ok": PHOSPHOR_GREEN}[kind]
                text(s, msg, f.tiny, col, (box.x + 10, y))
                y += 17
        elif tool == "circuitguard":
            sim = self.needle
            lines = [
                ("SIMILARITY SCAN vs. sensitive RTL vault (demo values)", TEXT_MUTED),
                (f"  raw 8B model output      : {int(t['similarity'] * 100)}%", ALERT_RED),
            ]
            if self.guard:
                lines += [
                    (f"  with CircuitGuard        : {int(t['similarity_guarded'] * 100)}%   (up to -80%)", LAB_CYAN),
                    ("  functional testbench     : PASS (correctness preserved)", PHOSPHOR_GREEN),
                    ("  release decision         : below leak threshold", PHOSPHOR_GREEN),
                ]
            else:
                lines += [
                    ("  memorized header detected: 'ACME SECURE IP' (line 2)", ALERT_RED),
                    ("  release decision         : ABOVE leak threshold", ALERT_RED),
                    ("  tip: toggle [C] CircuitGuard and re-scan", AMBER),
                ]
            y = box.y + 10
            for ln, col in lines:
                text(s, ln, f.tiny, col, (box.x + 10, y))
                y += 20
            _ = sim
        elif tool == "postsilicon":
            text(s, "WAFER 03 DIE MAP  (demo)   ML: calibrate / diagnose", f.tiny, TEXT_MUTED, (box.x + 10, box.y + 6))
            cells_x, cells_y = 22, 5
            cw, ch = 16, 16
            ox = box.x + 14
            oy = box.y + 28
            for j in range(cells_y):
                for i in range(cells_x):
                    seed = (i * 7 + j * 13) % 29
                    col = (40, 140, 90)
                    if seed == 3:
                        col = AMBER
                    elif seed == 11 and (i + j) % 2 == 0:
                        col = ALERT_RED
                    pygame.draw.rect(s, col, (ox + i * (cw + 3), oy + j * (ch + 3), cw, ch))
            text(s, "green=pass  amber=calibrate  red=diagnose  -> engineer review", f.tiny, TEXT_LIGHT,
                 (box.x + 10, box.bottom - 18))

    def draw_right(self, s):
        self.draw_wafer_block(s)


# ===========================================================================
# SHIFT 4 -- Power Grid Control Room
# ===========================================================================
BUSES = {"B1": (74, 148), "B2": (180, 148), "B3": (290, 148), "B4": (96, 286), "B5": (262, 286)}
LINES = [("L1", "B1", "B2"), ("L2", "B2", "B3"), ("L3", "B1", "B4"), ("L4", "B4", "B5"),
         ("L5", "B3", "B5"), ("L7", "B2", "B5")]


class GridShift(Shift):
    title = "POWER GRID CONTROL ROOM"
    short = "S4"
    accent = GRID_BLUE
    verbs = ("DISPATCH", "REJECT")
    stamp_keys = ("stamp_dispatch", "stamp_reject")
    bg_key = "control_bg"
    stat = "grid"
    stamp_center = (770, 556)
    intro_msg = ("Control room online. Watch the 5-s PMU window, read the AI advisory, toggle [G] grounding "
                 "check, then [A] DISPATCH or [Q] REJECT.")
    next_msg = "New advisory incoming on the dispatch terminal. Check it against grid rules before acting."
    BTN_G = (42, 372, 276, 60)

    def reset(self):
        self.guard = False
        self.clock = 0.0
        super().reset()

    def on_ticket(self):
        self.t0 = self.clock
        self.decide_time = None
        if self.t["detector"][1] == "alert":
            self.g.sfx.play("alarm")

    def on_decided(self):
        self.decide_time = self.clock

    def on_key(self, key):
        if key == pygame.K_g:
            self.toggle()

    def on_click(self, pos):
        if R(self.BTN_G).collidepoint(pos):
            self.toggle()

    def toggle(self):
        self.guard = not self.guard
        if self.guard:
            self.g.use_tool("grounding")
        self.g.sfx.play("tool" if self.guard else "click")
        if not self.decided:
            if self.guard:
                ok = all(self.t["checks"])
                self.say("GROUNDING CHECK (RAG + domain rules): " +
                         ("all four constraint classes satisfied." if ok else "constraint violations found. See the left panel."),
                         PHOSPHOR_GREEN if ok else ALERT_RED)
            else:
                self.say("GROUNDING CHECK OFF: you are reading the raw advisory.", TEXT_LIGHT)

    def on_update(self, dt):
        self.clock += dt

    # waveform model ---------------------------------------------------------
    def wave_value(self, tau):
        kind = self.t["wave"]
        base = 0.07 * math.sin(2 * math.pi * 0.31 * tau) + 0.035 * math.sin(2 * math.pi * 1.9 * tau + 1.3)
        start = self.t0 + 0.8
        env = max(0.0, min(1.0, (tau - start) / 2.5))
        if self.decide_time is not None and self.correct and kind in ("novel", "novel2"):
            env *= max(0.15, 1.0 - (tau - self.decide_time) / 2.5) if tau > self.decide_time else 1.0
        if kind == "novel":
            return base + 0.62 * env * math.sin(2 * math.pi * 0.95 * tau)
        if kind == "novel2":
            saw = ((tau * 1.25) % 1.0) * 2 - 1
            sag = -0.22 * env
            return base + sag + 0.4 * env * saw * (0.6 + 0.4 * math.sin(2 * math.pi * 0.4 * tau))
        if self.decide_time is not None and not self.correct and self.t["id"] == "GRID-404":
            e2 = max(0.0, min(1.0, (tau - self.decide_time) / 1.2))
            return base + e2 * (0.8 * math.sin(2 * math.pi * 2.1 * tau) + 0.25 * math.sin(2 * math.pi * 7.3 * tau))
        return base

    # drawing ----------------------------------------------------------------
    def draw_left(self, s):
        f = self.g.fonts
        t = self.t
        tick = self.g.tick
        draw_panel(s, LEFT_RECT, bg=(14, 20, 34), border=GRID_BLUE_DIM)
        text(s, "ONE-LINE DIAGRAM // REGION 7", f.small, GRID_BLUE, (42, 86))
        area = R(36, 106, 288, 256)
        draw_panel(s, area, bg=(8, 12, 22), border=GRID_BLUE_DIM)
        focus = t["focus"]
        bad = self.decided and not self.correct
        for name, a, b in LINES:
            pa, pb = BUSES[a], BUSES[b]
            col = GRID_BLUE_DIM
            w = 2
            if focus == "line7" and name == "L7":
                col = ALERT_RED if (self.guard or self.decided) else AMBER
                w = 4
            if focus == "t3" and name == "L3":
                col = PHOSPHOR_GREEN if self.guard else col
                w = 3 if self.guard else w
            pygame.draw.line(s, col, pa, pb, w)
            # flow dots
            speed = 0.6 if not (bad and focus == "line7") else 2.2
            for k in range(3):
                u = ((self.clock * speed + k / 3.0) % 1.0)
                p = (int(ui.lerp(pa[0], pb[0], u)), int(ui.lerp(pa[1], pb[1], u)))
                pygame.draw.circle(s, (170, 200, 255) if col == GRID_BLUE_DIM else col, p, 2)
            mid = ((pa[0] + pb[0]) // 2, (pa[1] + pb[1]) // 2)
            text(s, name, f.tiny, TEXT_MUTED, (mid[0] + 4, mid[1] - 16))
        # breaker B12 on L7 near B5
        b12 = (int(ui.lerp(BUSES["B2"][0], BUSES["B5"][0], 0.78)), int(ui.lerp(BUSES["B2"][1], BUSES["B5"][1], 0.78)))
        open_b = focus == "line7" and (self.guard or self.decided)
        pygame.draw.rect(s, (8, 12, 22), (b12[0] - 7, b12[1] - 7, 14, 14))
        pygame.draw.rect(s, ALERT_RED if open_b else GRID_BLUE, (b12[0] - 7, b12[1] - 7, 14, 14), 2)
        text(s, "B12", f.tiny, ALERT_RED if open_b else TEXT_MUTED, (b12[0] - 38, b12[1] + 2))
        for name, p in BUSES.items():
            pulse = (name == "B4" and focus == "bus4") or (name == "B2" and focus == "bus2")
            col = GRID_BLUE
            if pulse:
                col = ALERT_RED
                r = 10 + int(6 * (0.5 + 0.5 * math.sin(tick * 0.2)))
                pygame.draw.circle(s, ALERT_RED, p, r, 1)
            pygame.draw.rect(s, col, (p[0] - 16, p[1] - 4, 32, 8))
            text(s, name, f.tiny, TEXT_LIGHT, (p[0] - 8, p[1] + 8))
        # generator on B1, transformer T3 on B3
        g1 = (BUSES["B1"][0], BUSES["B1"][1] - 28)
        pygame.draw.line(s, GRID_BLUE, BUSES["B1"], g1, 2)
        pygame.draw.circle(s, (8, 12, 22), g1, 10)
        pygame.draw.circle(s, GRID_BLUE, g1, 10, 2)
        text(s, "G", f.tiny, GRID_BLUE, g1, anchor="center")
        t3 = (BUSES["B3"][0], BUSES["B3"][1] - 30)
        t3col = AMBER if focus == "t3" else GRID_BLUE
        pygame.draw.line(s, t3col, BUSES["B3"], (t3[0], t3[1] + 8), 2)
        pygame.draw.circle(s, t3col, (t3[0], t3[1] + 4), 7, 2)
        pygame.draw.circle(s, t3col, (t3[0], t3[1] - 5), 7, 2)
        text(s, "T3", f.tiny, t3col, (t3[0] - 30, t3[1] - 6))
        for ld in ("B4", "B5"):
            p = BUSES[ld]
            pygame.draw.line(s, GRID_BLUE, p, (p[0], p[1] + 32), 2)
            pygame.draw.polygon(s, GRID_BLUE, [(p[0] - 6, p[1] + 30), (p[0] + 6, p[1] + 30), (p[0], p[1] + 40)])
        if focus == "line7" and (self.guard or self.decided):
            text(s, "L7: cmd 620 MW > 400 MW rating", f.tiny, ALERT_RED, (44, 340))
        # grounding switch
        on = self.guard
        draw_panel(s, self.BTN_G, bg=(20, 40, 76) if on else (46, 36, 24), border=GRID_BLUE if on else AMBER)
        text(s, "GROUNDING CHECK: ON  [G]" if on else "GROUNDING CHECK: OFF [G]", f.small,
             GRID_BLUE if on else AMBER, (56, 382))
        text(s, "RAG + physical/market rule engine", f.tiny, TEXT_LIGHT, (56, 406))
        y = 442
        if on:
            for i, lab in enumerate(CHECK_LABELS):
                ok = t["checks"][i]
                text(s, ("[OK] " if ok else "[XX] ") + lab, f.small, PHOSPHOR_GREEN if ok else ALERT_RED, (46, y))
                y += 28
        else:
            draw_wrapped(s, "Constraint checks hidden.\nPress [G] to test the advisory against physical laws, "
                            "topology, dispatch practice, and market rules.", f.tiny, TEXT_MUTED,
                         (46, y, 270, 110), line_spacing=1)
        self.draw_progress(s, color=GRID_BLUE)

    def draw_center(self, s):
        f = self.g.fonts
        t = self.t
        tick = self.g.tick
        draw_panel(s, CENTER_RECT, bg=CONTROL_BG, border=GRID_BLUE_DIM, border_w=3)
        self.draw_header(s, (18, 28, 52), GRID_BLUE, (140, 160, 200))
        self.draw_spec(s, f.small, TEXT_LIGHT, (374, 142, 532, 58), line_spacing=1)
        # PMU scrolling waveform (5-second window)
        scope = R(374, 204, 532, 134)
        ui.draw_scope_grid(s, scope, bg=(6, 10, 20), border=GRID_BLUE_DIM, grid=(18, 28, 48), dx=532 // 10, dy=22)
        lim_hi = scope.centery - int(0.72 * (scope.height / 2 - 7))
        lim_lo = scope.centery + int(0.72 * (scope.height / 2 - 7))
        for x in range(scope.x + 4, scope.right - 4, 10):
            pygame.draw.line(s, AMBER_DIM, (x, lim_hi), (x + 5, lim_hi), 1)
            pygame.draw.line(s, AMBER_DIM, (x, lim_lo), (x + 5, lim_lo), 1)
        now = self.clock
        danger = t["wave"] in ("novel", "novel2") or (self.decided and not self.correct and t["id"] == "GRID-404")
        col = ALERT_RED if danger and not (self.decided and self.correct) else GRID_BLUE
        ui.draw_trace(s, scope, lambda u: self.wave_value(now - 5.0 * (1 - u)), col, 2, step=3)
        text(s, "PMU SYNCHROPHASOR  f (Hz) around 60.00", f.tiny, TEXT_MUTED, (scope.x + 8, scope.y + 4))
        text(s, "-5 s", f.tiny, TEXT_MUTED, (scope.x + 6, scope.bottom - 17))
        text(s, "now", f.tiny, TEXT_MUTED, (scope.right - 32, scope.bottom - 17))
        text(s, "LIMIT", f.tiny, AMBER_DIM, (scope.right - 46, lim_hi + 3))
        # detector strip
        det, mood = t["detector"]
        if self.guard and t.get("detector_guarded"):
            det, mood = t["detector_guarded"]
        strip = R(374, 344, 532, 36)
        mood_col = {"alert": ALERT_RED, "ok": PHOSPHOR_GREEN, "muted": TEXT_MUTED}[mood]
        blink = mood == "alert" and (tick // 15) % 2 == 0 and not self.decided
        draw_panel(s, strip, bg=(60, 16, 18) if blink else (12, 18, 32), border=mood_col)
        text(s, det, f.small, mood_col, (strip.x + 10, strip.y + 10))
        # dispatch terminal (type-on)
        term = R(374, 388, 532, 214)
        draw_panel(s, term, bg=(4, 8, 14), border=GRID_BLUE_DIM)
        text(s, "AI UTILITY DISPATCH TERMINAL", f.tiny, GRID_BLUE, (term.x + 10, term.y + 6))
        budget = int((self.clock - self.t0) * 90)
        y = term.y + 28
        self.line_rects = {}
        for li, line in enumerate(t["terminal"]):
            self.line_rects[li] = R(term.x + 6, y - 2, term.width - 12, 22)
            shown = line[:max(0, budget)]
            budget -= len(line)
            if not shown:
                break
            lc = AMBER if ("PROPOSAL" in line or "'" in line) else (170, 200, 240)
            text(s, shown, f.code, lc, (term.x + 10, y))
            y += 24
        if budget > 0 and (tick // 20) % 2 == 0 and not self.decided:
            pygame.draw.rect(s, GRID_BLUE, (term.x + 12, y + 2, 10, 16))
        # Zhou domain tag
        text(s, "DOMAIN: " + ZHOU_DOMAINS[t["domain"]], f.tiny, TEXT_MUTED, (term.x + 10, term.bottom - 20))

    def draw_right(self, s):
        f = self.g.fonts
        g = self.g
        t = self.t
        draw_panel(s, RIGHT_RECT, bg=(14, 20, 34), border=GRID_BLUE_DIM)
        text(s, "GRID STABILITY", f.small, AMBER, (962, 86))
        alert = g.grid < 70 or (self.decided and not self.correct) or (t["detector"][1] == "alert" and not self.decided)
        key = "substation_alert" if alert else "substation_ok"
        if g.sprites.get(key):
            s.blit(g.sprites[key], (1036, 106))
        else:
            ui.draw_fallback_substation(s, (1036, 106, 128, 128), alert=alert, tick=g.tick)
        ui.draw_bar(s, (962, 250, 276, 22), g.grid / 100.0, f.small, "GRID STABILITY")
        # Zhou et al. four application domains
        text(s, "LLM DOMAINS (Zhou et al., 2026)", f.tiny, TEXT_MUTED, (962, 564))
        for i, dom in enumerate(ZHOU_DOMAINS):
            r = R(962 + (i % 2) * 140, 582 + (i // 2) * 18, 136, 16)
            hot = i == t["domain"]
            pygame.draw.rect(s, (30, 52, 96) if hot else (16, 22, 36), r)
            pygame.draw.rect(s, GRID_BLUE if hot else GRID_BLUE_DIM, r, 1)
            lbl = f.tiny.render(dom, True, TEXT_LIGHT if hot else TEXT_MUTED)
            if lbl.get_width() > r.width - 4:
                lbl = pygame.transform.smoothscale(lbl, (r.width - 4, lbl.get_height()))
            s.blit(lbl, lbl.get_rect(center=r.center))


def build_shifts(game):
    return [
        RtlShift(game, 0, SHIFT_1_TICKETS),
        AnalogShift(game, 1, SHIFT_2_TICKETS),
        VerifyShift(game, 2, SHIFT_3_TICKETS),
        GridShift(game, 3, SHIFT_4_TICKETS),
    ]
