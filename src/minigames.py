"""Desk mini-games: interrogation [W], timing diagram (Day 1), oscilloscope probe (Day 2), grid rebalance (Day 4)."""
import math
import pygame

from .config import (
    WIDTH, PHOSPHOR_GREEN, PHOSPHOR_DIM, AMBER, AMBER_DIM, ALERT_RED, TEXT_LIGHT, TEXT_MUTED, PANEL_BORDER,
    PAPER_BG, PAPER_EDGE, INK_DARK, BLUEPRINT_BG, BLUEPRINT_GRID, COPPER, GRID_BLUE, GRID_BLUE_DIM,
)
from . import ui
from .ui import R, draw_panel, draw_wrapped, text, draw_button
from .characters import CAST, draw_portrait
from . import data as D

FRAME = (24, 72, 1232, 632)
BTN_CLOSE = (1040, 640, 200, 50)
PINK = (240, 120, 140)


def frame(s, title, accent, f, sub=None):
    draw_panel(s, FRAME, bg=(14, 18, 22), border=accent, border_w=3)
    text(s, title, f.h2, accent, (48, 88))
    if sub:
        text(s, sub, f.small, TEXT_MUTED, (48, 118))


class Mini:
    key = None  # key that also closes it
    close_rect = BTN_CLOSE

    def __init__(self, shift):
        self.sh = shift
        self.g = shift.g
        self.age = 0.0
        self.mouse = (0, 0)

    def close(self):
        self.sh.close_mini()

    def handle_key(self, key):
        pass

    def handle_click(self, pos):
        if R(self.close_rect).collidepoint(pos):
            self.close()
            return True
        return False

    def handle_motion(self, pos, buttons):
        self.mouse = pos

    def handle_up(self, pos):
        pass

    def update(self, dt):
        self.age += dt

    def draw_close(self, s, label="BACK TO DESK"):
        draw_button(s, self.close_rect, f"{label}  [{self.key}]", self.g.fonts.body, bg=(30, 42, 52),
                    border=PANEL_BORDER)

    def solve(self, why):
        sh = self.sh
        if sh.t["id"] not in sh.probes:
            sh.probes.add(sh.t["id"])
            self.g.sfx.play("found")
            self.g.check_achievements()
        sh.say("PROBE FINDING: " + why, PHOSPHOR_GREEN)


# ---------------------------------------------------------------------------
class TalkPanel(Mini):
    """Papers, Please-style interrogation at the window."""
    key = "W"
    close_rect = (820, 572, 210, 44)

    def __init__(self, shift):
        super().__init__(shift)
        self.current = None
        self.answer_age = 0.0

    def qs(self):
        return D.ASKS.get(self.sh.t["id"], [])

    def ask(self, i):
        if i >= len(self.qs()):
            return
        self.current = i
        self.answer_age = 0.0
        key = (self.sh.t["id"], i)
        if key not in self.g.asked:
            self.g.asked.add(key)
            self.g.check_achievements()
        self.g.sfx.play("click")

    def q_rect(self, i):
        return R(282, 330 + i * 54, 720, 46)

    def handle_key(self, key):
        if key in (pygame.K_1, pygame.K_2, pygame.K_3):
            self.ask(key - pygame.K_1)
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            if self.current is not None and not self.done_typing():
                self.answer_age = 99.0

    def handle_click(self, pos):
        if super().handle_click(pos):
            return True
        for i in range(len(self.qs())):
            if self.q_rect(i).collidepoint(pos):
                self.ask(i)
                return True
        return False

    def done_typing(self):
        if self.current is None:
            return True
        return self.answer_age * self.g.text_speed() >= len(self.qs()[self.current][1])

    def update(self, dt):
        super().update(dt)
        if self.current is not None:
            sp = self.g.text_speed()
            ans = self.qs()[self.current][1]
            b, a = int(self.answer_age * sp) // 3, int((self.answer_age + dt) * sp) // 3
            if a != b and int((self.answer_age + dt) * sp) < len(ans):
                self.g.sfx.blip(self.sh.visitor())
            self.answer_age += dt

    def draw(self, s):
        g = self.g
        f = g.fonts
        sh = self.sh
        cid = sh.visitor()
        card = R(230, 92, 820, 540)
        draw_panel(s, card, bg=(22, 27, 32), border=AMBER, border_w=3)
        text(s, f"WINDOW // QUESTIONING {CAST[cid]['name']} ABOUT TICKET {sh.t['id']}", f.small, AMBER,
             (card.x + 24, card.y + 16))
        talking = self.current is not None and not self.done_typing()
        draw_portrait(s, g.sprites, cid, (card.x + 28, card.y + 48, 176, 176), g.tick, sh.visitor_mood(),
                      talking=talking, border=AMBER)
        bub = R(card.x + 230, card.y + 48, 560, 176)
        pygame.draw.polygon(s, PAPER_BG, [(bub.x, bub.y + 40), (bub.x - 18, bub.y + 54), (bub.x, bub.y + 66)])
        draw_panel(s, bub, bg=PAPER_BG, border=PAPER_EDGE, radius=8)
        if self.current is None:
            draw_wrapped(s, "(waits for your question)", f.body, (120, 116, 104), bub.inflate(-28, -24))
        else:
            q, a = self.qs()[self.current]
            text(s, "YOU: " + q, f.small, (120, 70, 40), (bub.x + 14, bub.y + 12))
            n = min(len(a), int(self.answer_age * g.text_speed()))
            draw_wrapped(s, '"' + a[:n] + ('"' if n >= len(a) else ""), f.body, INK_DARK,
                         (bub.x + 14, bub.y + 40, bub.width - 28, 130), line_spacing=3)
        text(s, "ASK A QUESTION  (click, or press 1 / 2 / 3)", f.small, TEXT_MUTED, (card.x + 52, card.y + 214 + 22))
        for i, (q, a) in enumerate(self.qs()):
            r = self.q_rect(i)
            asked = (sh.t["id"], i) in g.asked
            hot = r.collidepoint(self.mouse)
            draw_panel(s, r, bg=(40, 34, 20) if hot else (26, 30, 34), border=AMBER if hot else PANEL_BORDER)
            text(s, f"{i + 1}.  {q}", f.body, TEXT_MUTED if asked else TEXT_LIGHT, (r.x + 16, r.centery), anchor="midleft")
            if asked:
                text(s, "asked", f.tiny, PHOSPHOR_DIM, (r.right - 12, r.centery), anchor="midright")
        text(s, f"questions asked so far: {len(g.asked)}", f.tiny, TEXT_MUTED, (card.x + 52, card.bottom - 30))
        self.draw_close(s)


# ---------------------------------------------------------------------------
class WaveViewer(Mini):
    """Day 1: find the clock edge where the AI's simulated output leaves the spec."""
    key = "P"
    X0, CW = 230, 118
    ROWS_Y = 190

    def data(self):
        return D.WAVES[self.sh.t["id"]]

    def rows(self):
        d = self.data()
        rows = [("clk", "clk", None)]
        rows += [(n, k, v) for (n, k, v) in d["inputs"]]
        rows += [(d["out"] + "  SPEC", "bus", d["spec"]), (d["out"] + "  AI DRAFT", "bus", d["ai"])]
        return rows

    def row_y(self, i):
        return self.ROWS_Y + i * 62

    def col_at(self, pos):
        x = pos[0] - self.X0
        if 0 <= x < self.CW * 8:
            return int(x // self.CW)
        return None

    def handle_click(self, pos):
        if super().handle_click(pos):
            return True
        col = self.col_at(pos)
        n = len(self.rows())
        if col is None or not (self.row_y(n - 2) - 10 <= pos[1] <= self.row_y(n - 1) + 46):
            return False
        d = self.data()
        tid = self.sh.t["id"]
        if d["spec"][col] != d["ai"][col]:
            self.solve(D.WAVE_WHY.get(tid, "The AI's output leaves the spec at this edge."))
            self.found_col = col
        else:
            self.g.sfx.play("deny")
            self.sh.say(f"Edge {col}: spec and AI draft agree here ({d['spec'][col]}). Keep scanning.", AMBER)
        return True

    def draw(self, s):
        g = self.g
        f = g.fonts
        sh = self.sh
        d = self.data()
        frame(s, f"TIMING DIAGRAM  //  {sh.t['module']}", PHOSPHOR_GREEN, f,
              "A waveform shows each signal over time. Click the clock edge where the AI draft stops matching the spec.")
        rows = self.rows()
        hover = self.col_at(self.mouse)
        top, bottom = self.row_y(0) - 14, self.row_y(len(rows) - 1) + 50
        for c in range(8):
            x = self.X0 + c * self.CW
            if hover == c:
                pygame.draw.rect(s, (24, 40, 32), (x, top, self.CW, bottom - top))
            pygame.draw.line(s, (30, 44, 40), (x, top), (x, bottom), 1)
            text(s, f"edge {c}", f.tiny, TEXT_MUTED, (x + self.CW // 2, top - 18), anchor="midtop")
        solved = sh.t["id"] in sh.probes
        for i, (name, kind, vals) in enumerate(rows):
            y = self.row_y(i)
            is_spec = name.endswith("SPEC")
            is_ai = name.endswith("AI DRAFT")
            col = PHOSPHOR_GREEN if is_spec else (AMBER if is_ai else (150, 200, 220))
            text(s, name, f.small, col, (48, y + 10))
            hi, lo = y + 4, y + 36
            if kind == "clk":
                pts = []
                for c in range(8):
                    x = self.X0 + c * self.CW
                    pts += [(x, lo), (x, hi), (x + self.CW // 2, hi), (x + self.CW // 2, lo)]
                pts.append((self.X0 + 8 * self.CW, lo))
                pygame.draw.lines(s, col, False, pts, 2)
                for c in range(8):
                    x = self.X0 + c * self.CW
                    pygame.draw.polygon(s, col, [(x - 4, y + 22), (x + 4, y + 22), (x, y + 14)])
            elif kind == "bit":
                pts = []
                for c, v in enumerate(vals):
                    x = self.X0 + c * self.CW
                    yy = hi if v else lo
                    pts += [(x, yy), (x + self.CW, yy)]
                pygame.draw.lines(s, col, False, pts, 2)
            else:
                for c, v in enumerate(vals):
                    x = self.X0 + c * self.CW
                    poly = [(x + 2, y + 20), (x + 10, hi), (x + self.CW - 10, hi), (x + self.CW - 2, y + 20),
                            (x + self.CW - 10, lo), (x + 10, lo)]
                    mism = d["spec"][c] != d["ai"][c]
                    fill = (60, 20, 24) if (solved and mism and (is_spec or is_ai)) else (16, 22, 26)
                    pygame.draw.polygon(s, fill, poly)
                    pygame.draw.polygon(s, ALERT_RED if (solved and mism and (is_spec or is_ai)) else col, poly, 2)
                    text(s, v, f.code, TEXT_LIGHT, (x + self.CW // 2, y + 20), anchor="center")
        box = R(48, 570, 970, 64)
        if solved:
            draw_panel(s, box, bg=(14, 34, 24), border=PHOSPHOR_GREEN)
            draw_wrapped(s, "MISMATCH FOUND: " + D.WAVE_WHY.get(sh.t["id"], ""), f.small, PHOSPHOR_GREEN,
                         box.inflate(-20, -14), line_spacing=2)
        else:
            same = d["spec"] == d["ai"]
            draw_panel(s, box, bg=(18, 22, 26), border=PANEL_BORDER)
            msg = ("Tip: compare the SPEC row with the AI DRAFT row, edge by edge. "
                   "If they agree on every edge, the draft behaves correctly.")
            _ = same
            draw_wrapped(s, msg, f.small, TEXT_MUTED, box.inflate(-20, -14), line_spacing=2)
        self.draw_close(s)


# ---------------------------------------------------------------------------
class SignalLab(Mini):
    """Day 2: turn the input knob, watch the circuit respond live, then judge the AI's claim."""
    key = "P"
    SCALE = 2.1
    SCH = (52, 150)
    KNOB = R(500, 170, 46, 360)
    SCOPE = R(580, 160, 640, 300)

    def __init__(self, shift):
        super().__init__(shift)
        self.knob = 0.0          # -1..1 (level) or 0..1 (frequency)
        self.moved = 0.0         # how much the player has wiggled it
        self.hist_in = []
        self.hist_out = []
        self.t = 0.0
        self.drag = False
        self.judged = None

    def spec(self):
        return D.SIGNAL_LAB[self.sh.t["id"]]

    def set_knob(self, v):
        lo = 0.0 if self.spec()["knob"] == "FREQUENCY" else -1.0
        v = max(lo, min(1.0, v))
        self.moved += abs(v - self.knob)
        self.knob = v

    def knob_from_y(self, y):
        r = self.KNOB
        frac = 1.0 - (y - r.y) / r.height
        if self.spec()["knob"] == "FREQUENCY":
            self.set_knob(frac)
        else:
            self.set_knob(frac * 2 - 1)

    def freq_hz(self):
        return 100 * (1000 ** self.knob)   # 100 Hz .. 100 kHz (log)

    def sample(self):
        """Return (input, output) in -1..1 scope units for the current instant."""
        model = self.spec()["model"]
        if model == "lowpass":
            f = self.freq_hz()
            gain = 1.0 / math.sqrt(1 + (f / 1590.0) ** 2)
            ph = self.t * (2 + 10 * self.knob) * 2 * math.pi
            return 0.7 * math.sin(ph), 0.7 * gain * math.sin(ph - math.atan(f / 1590.0))
        wob = 0.08 * math.sin(self.t * 9)
        x = self.knob * 0.35 + wob
        if model == "noninv":
            return x, max(-0.95, min(0.95, x * 2.6))
        if model == "inverting":
            return x, max(-0.95, min(0.95, -x * 2.6))
        return x, None   # unknown: no extracted layout

    def update(self, dt):
        super().update(dt)
        self.t += dt
        i, o = self.sample()
        self.hist_in.append(i)
        self.hist_out.append(o)
        self.hist_in = self.hist_in[-160:]
        self.hist_out = self.hist_out[-160:]

    def judge(self, says_holds):
        if self.moved < 0.6:
            self.g.sfx.play("deny")
            self.sh.say("Test it first: drag the knob up and down (or use UP/DOWN) and watch the output.", AMBER)
            return
        holds = self.spec()["holds"]
        if says_holds == holds:
            self.judged = says_holds
            if not holds:
                self.solve(D.SIGNAL_WHY[self.sh.t["id"]])
            else:
                self.g.sfx.play("ok")
                self.sh.say("SIGNAL LAB: confirmed. The measurement matches the AI's claim.", PHOSPHOR_GREEN)
        else:
            self.g.sfx.play("deny")
            self.sh.say("Look again: compare how the output actually moves with what the claim says.", AMBER)

    def handle_key(self, key):
        step = 0.12
        if key == pygame.K_UP:
            self.set_knob(self.knob + step)
        elif key == pygame.K_DOWN:
            self.set_knob(self.knob - step)
        elif key == pygame.K_1:
            self.judge(True)
        elif key == pygame.K_2:
            self.judge(False)

    def handle_click(self, pos):
        if super().handle_click(pos):
            return True
        if self.KNOB.inflate(30, 20).collidepoint(pos):
            self.drag = True
            self.knob_from_y(pos[1])
            return True
        if R(580, 560, 300, 52).collidepoint(pos):
            self.judge(True)
            return True
        if R(900, 560, 320, 52).collidepoint(pos):
            self.judge(False)
            return True
        return False

    def handle_motion(self, pos, buttons):
        super().handle_motion(pos, buttons)
        if self.drag and buttons and buttons[0]:
            self.knob_from_y(pos[1])

    def handle_up(self, pos):
        self.drag = False

    def draw(self, s):
        g = self.g
        f = g.fonts
        sh = self.sh
        sp = self.spec()
        frame(s, f"SIGNAL LAB  //  {sh.t['module']}", COPPER, f,
              "Drag the knob to drive the circuit. Watch the input (blue) and the output (green), then judge the claim.")
        small = pygame.Surface((194, 226))
        small.fill(BLUEPRINT_BG)
        for gx in range(0, 194, 12):
            pygame.draw.line(small, BLUEPRINT_GRID, (gx, 0), (gx, 226), 1)
        for gy in range(0, 226, 12):
            pygame.draw.line(small, BLUEPRINT_GRID, (0, gy), (194, gy), 1)
        ui.draw_schematic(small, sh.t["schematic"], (0, 0, 194, 226), f.tiny, accent=COPPER, tick=g.tick)
        big = pygame.transform.scale(small, (int(194 * self.SCALE), int(226 * self.SCALE)))
        s.blit(big, self.SCH)
        pygame.draw.rect(s, (70, 110, 160), (*self.SCH, big.get_width(), big.get_height()), 2)
        # knob (vertical fader)
        k = self.KNOB
        text(s, sp["knob"], f.tiny, AMBER, (k.centerx, k.y - 20), anchor="midtop")
        pygame.draw.rect(s, (20, 18, 14), k, border_radius=6)
        pygame.draw.rect(s, (110, 80, 50), k, 2, border_radius=6)
        frac = self.knob if sp["knob"] == "FREQUENCY" else (self.knob + 1) / 2
        ky = int(k.bottom - frac * k.height)
        pygame.draw.rect(s, AMBER, (k.x - 6, ky - 10, k.width + 12, 20), border_radius=4)
        label = f"{self.freq_hz():,.0f} Hz" if sp["knob"] == "FREQUENCY" else f"{self.knob:+.2f}"
        text(s, label, f.small, TEXT_LIGHT, (k.centerx, k.bottom + 8), anchor="midtop")
        text(s, "drag / UP DOWN", f.tiny, TEXT_MUTED, (k.centerx, k.bottom + 28), anchor="midtop")
        # scope with history traces
        sc = self.SCOPE
        ui.draw_scope_grid(s, sc, bg=(10, 14, 10), border=(110, 80, 50), grid=(30, 40, 26), dx=64, dy=30)
        half = sc.height / 2 - 10
        for hist, col in ((self.hist_in, (110, 160, 255)), (self.hist_out, PHOSPHOR_GREEN)):
            pts = [(sc.x + 6 + i * (sc.width - 12) / 159, sc.centery - v * half)
                   for i, v in enumerate(hist) if v is not None]
            if len(pts) > 1:
                pygame.draw.lines(s, col, False, pts, 3 if col == PHOSPHOR_GREEN else 2)
        if sp["model"] == "unknown":
            text(s, "OUTPUT: NO DATA (layout not drawn yet)", f.body, ALERT_RED, (sc.centerx, sc.centery + 40),
                 anchor="center")
        text(s, "INPUT", f.small, (110, 160, 255), (sc.x + 10, sc.y + 8))
        text(s, "OUTPUT", f.small, PHOSPHOR_GREEN, (sc.x + 80, sc.y + 8))
        # claim + judgement
        cl = R(580, 478, 640, 70)
        draw_panel(s, cl, bg=(40, 30, 18), border=AMBER)
        text(s, "THE AI CLAIMS:", f.small, AMBER, (cl.x + 14, cl.y + 10))
        text(s, sp["claim"], f.body, TEXT_LIGHT, (cl.x + 14, cl.y + 34))
        done = self.judged is not None
        draw_button(s, (580, 560, 300, 52), "CLAIM HOLDS  [1]", f.body, enabled=not done, bg=(22, 74, 46),
                    border=PHOSPHOR_GREEN)
        draw_button(s, (900, 560, 320, 52), "CLAIM IS BROKEN  [2]", f.body, enabled=not done, bg=(92, 24, 24),
                    border=ALERT_RED)
        if sh.t["id"] in sh.probes:
            draw_wrapped(s, D.SIGNAL_WHY.get(sh.t["id"], ""), f.small, PHOSPHOR_GREEN, (52, 640, 960, 40))
        elif self.judged is True:
            text(s, "Verified: the claim matches the measurement.", f.small, PHOSPHOR_GREEN, (52, 650))
        self.draw_close(s)


# ---------------------------------------------------------------------------
class HintPanel(Mini):
    """Ask Dr. Segal: a plain-English nudge from your professor."""
    key = "X"
    close_rect = (820, 470, 210, 44)

    def draw(self, s):
        g = self.g
        f = g.fonts
        card = R(230, 150, 820, 380)
        draw_panel(s, card, bg=(30, 22, 26), border=(220, 120, 130), border_w=3)
        text(s, "ASK THE EDITOR", f.h2, (240, 150, 160), (card.x + 24, card.y + 16))
        draw_portrait(s, g.sprites, "prof", (card.x + 28, card.y + 60, 176, 176), g.tick, "happy",
                      talking=self.age < 1.5, border=(220, 120, 130))
        text(s, CAST["prof"]["name"], f.small, TEXT_LIGHT, (card.x + 116, card.y + 244), anchor="midtop")
        bub = R(card.x + 230, card.y + 60, 560, 176)
        pygame.draw.polygon(s, PAPER_BG, [(bub.x, bub.y + 40), (bub.x - 18, bub.y + 54), (bub.x, bub.y + 66)])
        draw_panel(s, bub, bg=PAPER_BG, border=PAPER_EDGE, radius=8)
        hint = D.HINTS.get(self.sh.t["id"], "Read the spec first, then the draft. Do they say the same thing?")
        n = min(len(hint), int(self.age * g.text_speed()))
        draw_wrapped(s, '"' + hint[:n] + ('"' if n >= len(hint) else ""), f.body, INK_DARK,
                     bub.inflate(-28, -24), line_spacing=3)
        text(s, self.sh.hint_cost_note, f.small, TEXT_MUTED, (card.x + 230, card.y + 262))
        self.draw_close(s)

    def update(self, dt):
        before = int(self.age * self.g.text_speed()) // 3
        super().update(dt)
        after = int(self.age * self.g.text_speed()) // 3
        hint = D.HINTS.get(self.sh.t["id"], "")
        if after != before and after * 3 < len(hint):
            self.g.sfx.blip("prof")


# ---------------------------------------------------------------------------
class GridBalancer(Mini):
    """Day 4: write the grounded dispatch plan the chatbot should have written."""
    key = "P"
    SL_X, SL_W = 640, 520

    def __init__(self, shift):
        super().__init__(shift)
        spec = D.REBALANCE
        self.flows = list(spec["start"])
        self.b12_closed = False
        self.sel = 0
        self.drag = None

    def checks(self):
        spec = D.REBALANCE
        total = sum(self.flows)
        ratings = [r for _, _, r in spec["lines"]]
        return [
            ("PHYSICAL LAWS", f"inflow = Bus 5 demand ({total}/{spec['demand']} MW)", total == spec["demand"]),
            ("NETWORK TOPOLOGY", "Line 7 connected (breaker B12 closed)", self.b12_closed or self.flows[0] == 0),
            ("DISPATCH PRACTICE", "every line under 90% of its rating",
             all(fl <= r * spec["margin"] for fl, r in zip(self.flows, ratings))),
            ("MARKET RULES (demo)", "contracted Line 7 used first (largest share)",
             self.flows[0] >= max(self.flows[1:])),
        ]

    def solved(self):
        return all(ok for _, _, ok in self.checks())

    def bar_rect(self, i):
        return R(self.SL_X, 214 + i * 92, self.SL_W, 26)

    def set_from_x(self, i, x):
        r = self.bar_rect(i)
        v = int(round((x - r.x) / r.width * 700 / 10.0)) * 10
        self.flows[i] = max(0, min(700, v))
        self.after_change()

    def after_change(self):
        if self.solved() and self.sh.t["id"] not in self.sh.probes:
            self.solve("A grounded plan: demand met, topology intact, every line under 90% of its rating. "
                       "You still REJECT the chatbot's order; this is what it should have sent.")

    def handle_key(self, key):
        if key in (pygame.K_1, pygame.K_2, pygame.K_3):
            self.sel = key - pygame.K_1
        elif key == pygame.K_LEFT:
            self.flows[self.sel] = max(0, self.flows[self.sel] - 10)
            self.after_change()
        elif key == pygame.K_RIGHT:
            self.flows[self.sel] = min(700, self.flows[self.sel] + 10)
            self.after_change()
        elif key == pygame.K_o:
            self.toggle_breaker()
        elif key in (pygame.K_UP, pygame.K_DOWN):
            self.sel = (self.sel + (1 if key == pygame.K_DOWN else -1)) % 3

    def toggle_breaker(self):
        self.b12_closed = not self.b12_closed
        self.g.sfx.play("stamp")
        self.after_change()

    def handle_click(self, pos):
        if super().handle_click(pos):
            return True
        if R(80, 520, 220, 44).collidepoint(pos):
            self.toggle_breaker()
            return True
        for i in range(3):
            if self.bar_rect(i).inflate(0, 20).collidepoint(pos):
                self.sel = i
                self.drag = i
                self.set_from_x(i, pos[0])
                return True
        return False

    def handle_motion(self, pos, buttons):
        super().handle_motion(pos, buttons)
        if self.drag is not None and buttons and buttons[0]:
            self.set_from_x(self.drag, pos[0])

    def handle_up(self, pos):
        self.drag = None

    def draw(self, s):
        g = self.g
        f = g.fonts
        sh = self.sh
        spec = D.REBALANCE
        frame(s, "REBALANCE THE GRID  //  write the grounded plan", GRID_BLUE, f,
              f"Bus 5 needs {spec['demand']} MW. Drag the sliders (or 1/2/3 + LEFT/RIGHT) and close breaker B12 [O].")
        # mini one-line diagram
        buses = {"B2": (100, 200), "B3": (540, 200), "B4": (100, 470), "B5": (330, 400)}
        for (name, desc, rating), flow, src in zip(spec["lines"], self.flows, ("B2", "B4", "B3")):
            a, b = buses[src], buses["B5"]
            over = flow > rating
            near = flow > rating * spec["margin"]
            col = ALERT_RED if over else (AMBER if near else (GRID_BLUE if flow else GRID_BLUE_DIM))
            w = 2 + int(flow / 60)
            if name == "L7" and not self.b12_closed:
                col = (90, 90, 100)
            pygame.draw.line(s, col, a, b, max(2, w))
            if flow and not (name == "L7" and not self.b12_closed):
                for k in range(4):
                    u = ((g.tick * 0.01 * (1 + flow / 300)) + k / 4) % 1.0
                    p = (int(a[0] + (b[0] - a[0]) * u), int(a[1] + (b[1] - a[1]) * u))
                    pygame.draw.circle(s, TEXT_LIGHT, p, 3)
            mid = ((a[0] + b[0]) // 2, (a[1] + b[1]) // 2)
            lbl = f.small.render(f"{name}: {flow} MW", True, col)
            box = lbl.get_rect(center=(mid[0], mid[1] - 18))
            pygame.draw.rect(s, (14, 18, 22), box.inflate(8, 4))
            s.blit(lbl, box)
        b12 = (int(100 + (330 - 100) * 0.78), int(200 + (400 - 200) * 0.78))
        pygame.draw.rect(s, (14, 18, 22), (b12[0] - 9, b12[1] - 9, 18, 18))
        pygame.draw.rect(s, PHOSPHOR_GREEN if self.b12_closed else ALERT_RED, (b12[0] - 9, b12[1] - 9, 18, 18), 3)
        for name, p in buses.items():
            pygame.draw.rect(s, GRID_BLUE, (p[0] - 22, p[1] - 6, 44, 12))
            text(s, name, f.small, TEXT_LIGHT, (p[0] - 12, p[1] + 10))
        text(s, f"LOAD {spec['demand']} MW", f.small, AMBER, (buses["B5"][0] - 40, buses["B5"][1] + 32))
        draw_button(s, (80, 520, 220, 44), f"B12: {'CLOSED' if self.b12_closed else 'OPEN'}  [O]", f.body,
                    bg=(20, 50, 30) if self.b12_closed else (70, 20, 20),
                    border=PHOSPHOR_GREEN if self.b12_closed else ALERT_RED)
        text(s, "Chatbot's order: L7 = 620 MW with B12 open", f.tiny, TEXT_MUTED, (80, 574))
        # sliders
        for i, ((name, desc, rating), flow) in enumerate(zip(spec["lines"], self.flows)):
            r = self.bar_rect(i)
            text(s, f"{name}  {desc}   rating {rating} MW", f.small, AMBER if i == self.sel else TEXT_LIGHT,
                 (r.x, r.y - 26))
            pygame.draw.rect(s, (14, 18, 22), r)
            frac = flow / 700
            over = flow > rating
            near = flow > rating * spec["margin"]
            col = ALERT_RED if over else (AMBER if near else GRID_BLUE)
            pygame.draw.rect(s, col, (r.x, r.y, int(r.width * frac), r.height))
            for lim, lc in ((rating * spec["margin"], AMBER), (rating, ALERT_RED)):
                x = r.x + int(r.width * lim / 700)
                pygame.draw.line(s, lc, (x, r.y - 4), (x, r.bottom + 4), 2)
            pygame.draw.rect(s, AMBER if i == self.sel else PANEL_BORDER, r, 2)
            text(s, f"{flow} MW", f.body, TEXT_LIGHT, (r.right + 10, r.y + 2))
        # checks
        y = 500
        for label, desc, ok in self.checks():
            text(s, ("[OK] " if ok else "[XX] ") + label, f.small, PHOSPHOR_GREEN if ok else ALERT_RED, (self.SL_X, y))
            text(s, desc, f.tiny, TEXT_MUTED, (self.SL_X + 230, y + 2))
            y += 24
        if self.solved():
            text(s, "GROUNDED PLAN READY", f.h2, PHOSPHOR_GREEN, (self.SL_X, 604))
        self.draw_close(s)
