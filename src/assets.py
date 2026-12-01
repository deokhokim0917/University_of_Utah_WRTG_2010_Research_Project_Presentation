"""Fonts and optional sprite loading from assets/images/ (procedural fallbacks are used when missing)."""
import os
import pygame

from .config import FONT_PATH, FONT_BOLD_PATH, IMAGE_DIR, WIDTH, HEIGHT

# name -> (size, fit mode). "cover" fills and center-crops (backgrounds);
# "contain" trims transparent margins and letterboxes inside the box (sprites, stamps).
SPRITE_SPECS = {
    # Shift 1 + shared (v1 files)
    "desk_bg": ((WIDTH, HEIGHT), "cover"),
    "copilot_ok": ((160, 160), "cover"),
    "copilot_glitch": ((160, 160), "cover"),
    "wafer_good": ((128, 128), "contain"),
    "wafer_fried": ((128, 128), "contain"),
    "stamp_approve": ((270, 92), "contain"),
    "stamp_quarantine": ((270, 92), "contain"),
    # v2 additions
    "title_bg": ((WIDTH, HEIGHT), "cover"),
    "bench_bg": ((WIDTH, HEIGHT), "cover"),
    "verify_bg": ((WIDTH, HEIGHT), "cover"),
    "control_bg": ((WIDTH, HEIGHT), "cover"),
    "stamp_dispatch": ((270, 92), "contain"),
    "stamp_reject": ((270, 92), "contain"),
    "substation_ok": ((128, 128), "contain"),
    "substation_alert": ((128, 128), "contain"),
    # v2.1 character portraits (square, opaque)
    "portrait_chip": ((176, 176), "cover"),
    "portrait_dana": ((176, 176), "cover"),
    "portrait_reyes": ((176, 176), "cover"),
    "portrait_vince": ((176, 176), "cover"),
    "portrait_jo": ((176, 176), "cover"),
    "portrait_sam": ((176, 176), "cover"),
    "portrait_legacy": ((176, 176), "cover"),
    "portrait_prof": ((176, 176), "cover"),
    # v3.0
    "portrait_chip_grounded": ((176, 176), "cover"),
    "logo_grounded": ((520, 150), "contain"),
    "stamp_cleared": ((270, 92), "contain"),
    "stamp_conditional": ((270, 92), "contain"),
    "stamp_held": ((270, 92), "contain"),
    "news_day1": ((470, 300), "cover"),
    "news_day2": ((470, 300), "cover"),
    "news_day3": ((470, 300), "cover"),
    "news_day4": ((470, 300), "cover"),
    # v4.0: story, endings, rewards, mentor reactions
    "prologue_1": ((WIDTH, HEIGHT), "cover"),
    "prologue_2": ((WIDTH, HEIGHT), "cover"),
    "prologue_3": ((WIDTH, HEIGHT), "cover"),
    "prologue_4": ((WIDTH, HEIGHT), "cover"),
    "prologue_5": ((WIDTH, HEIGHT), "cover"),
    "prologue_6": ((WIDTH, HEIGHT), "cover"),
    "ending_good": ((WIDTH, HEIGHT), "cover"),
    "ending_bad": ((WIDTH, HEIGHT), "cover"),
    "credits_bg": ((WIDTH, HEIGHT), "cover"),
    "shop_bg": ((WIDTH, HEIGHT), "cover"),
    "master_file": ((200, 170), "contain"),
    "inspector_badge_big": ((190, 200), "contain"),
    # v4.1 cinematic: credits backdrops + day title cards (loaded 10% oversize for slow camera moves)
    "intro_1": ((1408, 792), "cover"),
    "intro_2": ((1408, 792), "cover"),
    "intro_3": ((1408, 792), "cover"),
    "intro_4": ((1408, 792), "cover"),
    "day_1": ((1408, 792), "cover"),
    "day_2": ((1408, 792), "cover"),
    "day_3": ((1408, 792), "cover"),
    "day_4": ((1408, 792), "cover"),
    "copilot_glitch_big": ((340, 340), "cover"),
    # Supply Closet items (sliced from one GPT sheet) + the desk versions
    "icon_lens": ((78, 78), "contain"),
    "icon_tabs": ((78, 78), "contain"),
    "icon_tokens": ((78, 78), "contain"),
    "icon_coffee": ((78, 78), "contain"),
    "icon_plant": ((78, 78), "contain"),
    "desk_coffee": ((40, 46), "contain"),
    "epilogue_bg": ((WIDTH, HEIGHT), "cover"),
    "portrait_chip_worried": ((176, 176), "cover"),
    "portrait_dana_worried": ((176, 176), "cover"),
    "portrait_reyes_worried": ((176, 176), "cover"),
    "portrait_vince_worried": ((176, 176), "cover"),
    "portrait_jo_worried": ((176, 176), "cover"),
    "portrait_sam_worried": ((176, 176), "cover"),
    "portrait_legacy_worried": ((176, 176), "cover"),
    "badge_zero": ((26, 26), "contain"),
    "badge_zero_big": ((40, 40), "contain"),
    "badge_faults": ((26, 26), "contain"),
    "badge_faults_big": ((40, 40), "contain"),
    "badge_diffs": ((26, 26), "contain"),
    "badge_diffs_big": ((40, 40), "contain"),
    "badge_papers": ((26, 26), "contain"),
    "badge_papers_big": ((40, 40), "contain"),
    "badge_tools": ((26, 26), "contain"),
    "badge_tools_big": ((40, 40), "contain"),
    "badge_trust": ((26, 26), "contain"),
    "badge_trust_big": ((40, 40), "contain"),
    "badge_leak": ((26, 26), "contain"),
    "badge_leak_big": ((40, 40), "contain"),
    "badge_rich": ((26, 26), "contain"),
    "badge_rich_big": ((40, 40), "contain"),
    "badge_asker": ((26, 26), "contain"),
    "badge_asker_big": ((40, 40), "contain"),
    "badge_probe": ((26, 26), "contain"),
    "badge_probe_big": ((40, 40), "contain"),
    "recap_bg": ((WIDTH, HEIGHT), "cover"),
    "ledger_bg": ((WIDTH, HEIGHT), "cover"),
    "brief_bg": ((WIDTH, HEIGHT), "cover"),
    "evidence_bg": ((WIDTH, HEIGHT), "cover"),
    "diff_story": ((170, 170), "contain"),
    "diff_inspector": ((170, 170), "contain"),
    "diff_expert": ((170, 170), "contain"),
    "diff_story_s": ((40, 40), "contain"),
    "diff_inspector_s": ((40, 40), "contain"),
    "diff_expert_s": ((40, 40), "contain"),
    "desk_plant": ((48, 54), "contain"),
    "inspector_badge_small": ((72, 76), "contain"),
    "desk_cat": ((62, 50), "contain"),
    "desk_cat_big": ((84, 68), "contain"),
    "portrait_prof_proud": ((176, 176), "cover"),
    "portrait_prof_concerned": ((176, 176), "cover"),
}

# a few sprites are loaded twice at different sizes from the same file
SPRITE_FILES = {"badge_zero_big": "badge_zero", "badge_faults_big": "badge_faults", "badge_diffs_big": "badge_diffs", "badge_papers_big": "badge_papers", "badge_tools_big": "badge_tools", "badge_trust_big": "badge_trust", "badge_leak_big": "badge_leak", "badge_rich_big": "badge_rich", "badge_asker_big": "badge_asker", "badge_probe_big": "badge_probe",
                "desk_cat_big": "desk_cat", "copilot_glitch_big": "copilot_glitch",
                "desk_coffee": "icon_coffee", "diff_story_s": "diff_story",
                "diff_inspector_s": "diff_inspector", "diff_expert_s": "diff_expert", "desk_plant": "icon_plant", "inspector_badge_big": "inspector_badge",
                "inspector_badge_small": "inspector_badge"}


class Fonts:
    def __init__(self):
        self.title = get_font(34, bold=True)
        self.h2 = get_font(22, bold=True)
        self.body = get_font(17)
        self.code = get_font(15)
        self.small = get_font(14)
        self.tiny = get_font(13)
        self.stamp = get_font(28, bold=True)
        self.huge = get_font(46, bold=True)
        self.mega = get_font(60, bold=True)


def get_font(size, bold=False):
    path = FONT_BOLD_PATH if bold and os.path.exists(FONT_BOLD_PATH) else FONT_PATH
    if os.path.exists(path):
        try:
            return pygame.font.Font(path, size)
        except Exception:
            pass
    try:
        return pygame.font.SysFont("consolas,couriernew,dejavusansmono,monospace", size, bold=bold)
    except Exception:
        return pygame.font.Font(None, size + 4)


def _scale(img, size):
    """Nearest-neighbour keeps pixel art crisp; large downscales use smoothscale to avoid shimmer."""
    w, h = img.get_size()
    if w >= size[0] * 2 and h >= size[1] * 2:
        try:
            return pygame.transform.smoothscale(img, size)
        except Exception:
            pass
    return pygame.transform.scale(img, size)


def _fit(img, size, mode):
    tw, th = size
    if mode == "contain":
        try:
            bounds = img.get_bounding_rect()
            if bounds.width > 0 and bounds.height > 0:
                img = img.subsurface(bounds).copy()
        except Exception:
            pass
        w, h = img.get_size()
        k = min(tw / w, th / h)
        scaled = _scale(img, (max(1, int(w * k)), max(1, int(h * k))))
        out = pygame.Surface(size, pygame.SRCALPHA)
        out.blit(scaled, ((tw - scaled.get_width()) // 2, (th - scaled.get_height()) // 2))
        return out
    # cover
    w, h = img.get_size()
    k = max(tw / w, th / h)
    scaled = _scale(img, (max(tw, int(w * k + 0.5)), max(th, int(h * k + 0.5))))
    x = (scaled.get_width() - tw) // 2
    y = (scaled.get_height() - th) // 2
    return scaled.subsurface(pygame.Rect(x, y, tw, th)).copy()


def load_sprite(name, size, mode):
    path = os.path.join(IMAGE_DIR, SPRITE_FILES.get(name, name) + ".png")
    if not os.path.exists(path):
        return None
    try:
        img = pygame.image.load(path).convert_alpha()
        return _fit(img, size, mode)
    except Exception:
        return None


def load_all_sprites(progress=None, into=None):
    """Load every sprite (logo first, so the loading screen can show it). `progress(done, total)` is
    called after each one."""
    out = {} if into is None else into
    names = sorted(SPRITE_SPECS, key=lambda n: n != "logo_grounded")
    for i, name in enumerate(names):
        size, mode = SPRITE_SPECS[name]
        out[name] = load_sprite(name, size, mode)
        if progress:
            progress(i + 1, len(names))
    return out
