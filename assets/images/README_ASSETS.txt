CUSTOM GRAPHIC ASSET SPEC SHEET (v5.0) -- drop PNGs into this folder
===================================================================
The game auto-loads any of these files that exist. Anything missing uses the built-in
procedural art, so the game always runs. Exact pixel sizes are NOT required:
  - "cover" images are scaled to fill and center-cropped (any 16:9 or 3:2 image works).
  - "contain" images have transparent margins trimmed, then are fit inside the box.
So you can save GPT's 1536x1024 / 1024x1024 outputs straight into this folder.

Style lock (all files): 16-bit retro industrial pixel art (Papers, Please meets SHENZHEN I/O),
muted dark slate steel, phosphor green #48EB94 and amber #F5B942 accents, crisp hard pixel edges,
no anti-aliased gradients, no glossy 3D, no text unless listed.

PRIORITY (what shows the most on screen in your recording)
  1. stamps (4)  2. character portraits (7)  3. wafers (2)  4. substations (2)  5. title_bg  6. desk backgrounds
  copilot_ok/glitch are optional now: CHIP's portrait art is drawn automatically on the Shift 1 monitor.
  Desk backgrounds only peek through the ~20 px gutters between panels -- nice to have, low impact.

FILE                  GAME BOX    FIT       BACKGROUND     USED IN
--------------------  ----------  --------  -------------  ---------------------------------------
title_bg.png          1280x720    cover     opaque         Boot, Briefings, Clearance Report
desk_bg.png           1280x720    cover     opaque         Shift 1 (Digital RTL Desk)
bench_bg.png          1280x720    cover     opaque         Shift 2 (Analog & Schematic Bench)
verify_bg.png         1280x720    cover     opaque         Shift 3 (Verification & IP Firewall)
control_bg.png        1280x720    cover     opaque         Shift 4 (Power Grid Control Room)
copilot_ok.png        160x160     cover     opaque         Shift 1 left panel (normal)
copilot_glitch.png    160x160     cover     opaque         Shift 1 left panel (hallucinating)
wafer_good.png        128x128     contain   transparent    Shifts 1 & 3 right panel
wafer_fried.png       128x128     contain   transparent    Shifts 1 & 3 right panel (after a bad call)
substation_ok.png     128x128     contain   transparent    Shift 4 right panel
substation_alert.png  128x128     contain   transparent    Shift 4 right panel (alarm / bad call)
stamp_approve.png     240x86      contain   transparent    Shifts 1-3 "APPROVED"
stamp_quarantine.png  240x86      contain   transparent    Shifts 1-3 "QUARANTINE"
stamp_dispatch.png    240x86      contain   transparent    Shift 4 "DISPATCHED"
stamp_reject.png      240x86      contain   transparent    Shift 4 "REJECTED"
portrait_chip.png     176x176     cover     opaque         visitor cards + bottom bar (also legacy,
portrait_dana.png / portrait_reyes.png / portrait_vince.png / portrait_jo.png / portrait_sam.png /
portrait_legacy.png   176x176     cover     opaque         same -- one per cast member
portrait_chip_grounded.png 176x176 cover   opaque         epilogue (CHIP v2.0); falls back to CHIP + ground badge
logo_grounded.png     520x150     contain   transparent    main menu title logo
news_day1..4.png      470x300     cover     opaque         SILICON TIMES photos (halftone B&W)
portrait_prof.png     176x176     cover     opaque         Dr. Segal (briefings, tutorial, hints, recap)
portrait_prof_proud.png / portrait_prof_concerned.png
                      176x176     cover     opaque         Dr. Segal reacting to your last shift + endings
stamp_cleared/conditional/held.png 270x92 contain transparent final report (optional; pixel-ink fallback is used)
prologue_1..6.png     1280x720    cover     opaque         prologue cutscene panels (captions drawn by the game)
ending_good.png       1280x720    cover     opaque         ending: GROUNDED (perfect clearance)
ending_bad.png        1280x720    cover     opaque         ending: SCRAPPED (tape-out held)
credits_bg.png        1280x720    cover     opaque         ending: REWORK + end-credits roll
shop_bg.png           1280x720    cover     opaque         Supply Closet backdrop (optional)
master_file.png       200x170     contain   transparent    hidden Evidence Board card + paper reader
inspector_badge.png   110x116     contain   transparent    report (perfect clearance) + good ending
desk_cat.png          62x50       contain   transparent    the lab cat on your desk + Supply Closet icon
intro_1..4.png        1280x720    cover     opaque         opening-credits backdrops (slow camera move)
day_1..4.png          1280x720    cover     opaque         day title cards (keep the left third dark)
icon_lens/tabs/tokens/coffee/plant.png  78x78  contain  transparent  Supply Closet items; coffee + plant
                                                           also sit on your desk once bought

Full GPT prompts: see GPT_IMAGE_PROMPTS.md in the repo root.

Optional font: put a monospace pixel font at assets/fonts/pixel.ttf (OFL-licensed, e.g.
"VT323" or "Press Start 2P" -- check the license). If you use a very wide font such as
Press Start 2P, test every screen, because the layout was tuned for Consolas/DejaVu Sans Mono widths.

v4.2-v5.0 additions
epilogue_bg.png                    1280x720 cover   opaque       epilogue backdrop
diff_story/inspector/expert.png    170x170 contain  transparent  difficulty icons (sliced from one sheet)
portrait_<id>_worried.png          176x176 cover    opaque       visitor face after a reject (chip, dana, reyes,
                                                                 vince, jo, sam, legacy)
badge_<achievement>.png            26x26 / 40x40    transparent  10 achievement medals (sliced from 2 sheets)
recap_bg / ledger_bg / brief_bg / evidence_bg.png  1280x720 cover  opaque  screen backdrops
