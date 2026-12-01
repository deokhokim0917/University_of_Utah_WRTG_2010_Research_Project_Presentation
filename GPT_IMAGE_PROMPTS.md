# GPT image prompts: GROUNDED (all batches)

Every PNG in assets/images/ was generated from the prompts below, in this order:
batch 1-2 (stamps, portraits, wafers, copilots), batch 3 (Dr. Segal, logo, CHIP v2.0, newspapers, prologue,
substations, title backdrop), batch 4 (endings, credits, rewards, cat, Dr. Segal's reactions, day backgrounds),
batch 5 (opening-credits backdrops, day title cards, Supply Closet, shop items).
Haze cleanup and resizing were done afterwards; the game also accepts raw GPT output.


---

# Batches 1-2


How to use: open a **new** ChatGPT image chat, paste the **Style Lock** message first, then send the image prompts **one at a time** in the same chat so every image matches. Download each image as PNG, rename it exactly as listed, and drop it into `assets/images/`. The game crops and fits automatically, so 1536×1024 and 1024×1024 outputs both work.

If GPT's own checker complains about "haze" or refuses to call an image finished, save it anyway and send it to Claude: faint haze can be stripped automatically, as was done for the stamps. The desk backgrounds only show in the thin gutters between panels, so do them last.

---

## Message 1 — Style Lock (paste once, before any image)

```
You are my pixel-art asset artist for a retro game called GROUNDED, a chip-and-power-grid AI inspection desk game in the spirit of "Papers, Please" meets "SHENZHEN I/O". I'll request images one at a time. Keep ALL of them in this exact style:

- Genuine 16-bit pixel art: visible square pixels, hard edges, limited palette, 1-2 px dark outlines, dithering for shading. No smooth gradients, no glossy 3D, no photorealism, no lens blur, no vector-flat look.
- Palette: dark slate steel #101418 / #181E24 / #3E4C58, phosphor green #48EB94 (dim #22734A), amber #F5B942, alert red #EB4E4E, paper cream #E8E4D6. Shift 2 adds copper #E28C48 and blueprint blue #142846; Shift 3 adds cyan #56CEE8; Shift 4 adds ice blue #78ACFF.
- Mood: worn industrial hardware, CRT glow, muted lighting.
- No text, letters, numbers, logos, watermarks, or signatures in any image unless I explicitly give you the exact words.
- No real brands, no recognizable real products, no people.
- When I say "transparent background", output a PNG with a truly transparent background (alpha), the subject centered, with nothing else in the frame.
- Transparent means 100% transparent: no faint haze, glow, shadow, ghost letters, or semi-transparent specks anywhere outside the subject.
Reply "ready" and wait for my first request.
```

---


## Status

DONE and already in the game: 4 stamps, 7 character portraits, copilot_ok/glitch, wafer_good/fried.

STILL TO MAKE (in this order):
0. **portrait_prof.png** (new): your professor, the mentor
1. **logo_grounded.png** (new) - the title logo on the main menu
2. **portrait_chip_grounded.png** (new) - CHIP after his upgrade, for the epilogue
3. **news_day1.png ... news_day4.png** (new) - newspaper photos for THE SILICON TIMES
4. **substation_ok.png / substation_alert.png** - Day 4 grid tower
5. **title_bg.png** - backdrop behind the menu, briefings and report
6. desk backgrounds (lowest priority)

Paste the Style Lock message first in a new chat, then each prompt below.

---

## NEW: Your professor, "Chief Editor of the Fab" (opaque, square 1024×1024)

**portrait_prof.png**: attach a photo of her that she's OK with, plus your Dana or Ms. Reyes portrait as a style reference, then send:
```
Turn the person in the attached photo into a portrait for my retro pixel-art game, matching the attached character portrait exactly in style: same head-and-shoulders framing facing forward, same chunky 32x32-style pixel grid, same thin outline and flat 16-bit shading. Keep her recognizable (hair, glasses if any, face shape, skin tone) but simplified into friendly pixel art. She is the "Chief Editor of the Fab", a warm, sharp writing mentor: kind, slightly amused expression, a cardigan, and a red editing pen clipped in her pocket. Background dark burgundy #28181E with faint horizontal stripes. No text.
```
Then send me the name exactly as she'd like it shown (for example "DR. ___"), and I'll put it in the game.

---

## OPTIONAL — Final-report stamps (transparent, landscape 1536×1024)

The game already draws these itself. Make them only if you want them to match your other stamps exactly. Use the same stamp design as before, then change the color and word:

- **stamp_cleared.png**: emerald green (#188C48), reading exactly "CLEARED"
- **stamp_conditional.png**: amber (#C88A1E), reading exactly "CONDITIONAL"
- **stamp_held.png**: crimson red (#C42424), reading exactly "HELD"

---

## NEW — Title logo (transparent, landscape 1536×1024)

**logo_grounded.png**
```
Transparent background, landscape. A retro 16-bit pixel-art video game title logo that reads exactly "GROUNDED" in big chunky blocky capital letters, phosphor green (#48EB94) with a dark 2-pixel outline and a subtle 1-pixel amber (#F5B942) drop shadow. To the right of the word, an amber electrical-ground symbol (one vertical line above three horizontal lines of shrinking width), drawn in the same chunky pixel style. Directly under the word, smaller amber capital letters reading exactly "AN AI VERIFICATION DESK". Nothing else, no background, 100% transparent around the logo, no glow haze.
```
Check the spelling of both lines before saving.

## NEW — Grounded CHIP (opaque, square 1024×1024)

**portrait_chip_grounded.png**
```
Same framing and pixel scale as the CHIP portrait from before: the same cute retro robot with a boxy gray CRT-monitor head, short antenna, and green screen. This is CHIP after an upgrade: calm, confident, kind expression (soft rounded eyes, small honest smile, no smirk), the antenna light glowing steady green, and a small round green badge on the chest showing an electrical-ground symbol (one vertical line over three shrinking horizontal lines). A thin green cable runs from the chassis down out of frame like a ground wire. Background dark green #12281E with faint horizontal stripes. No text.
```
Tip: attach the original CHIP portrait to this message and say "same character, upgraded" so it matches.

## NEW — Newspaper photos (opaque, landscape 1536×1024)

These sit inside THE SILICON TIMES like newspaper photos, so make them look printed: black-and-white or sepia pixel art with a halftone-dot texture, no color, no text.

**news_day1.png**
```
Landscape, opaque. Black-and-white halftone newspaper photo in 16-bit pixel art: a semiconductor cleanroom with engineers in white bunny suits gathered around a friendly boxy robot with a CRT-monitor face being wheeled in on a cart. Busy, hopeful scene, slightly grainy print look, no text, no logos.
```

**news_day2.png**
```
Landscape, opaque. Black-and-white halftone newspaper photo in 16-bit pixel art: an electronics lab bench with an oscilloscope, a breadboard full of resistors and op-amp chips, and a desk magnifier lamp, at night under one lamp. Grainy print look, no text, no logos.
```

**news_day3.png**
```
Landscape, opaque. Black-and-white halftone newspaper photo in 16-bit pixel art: a gloved hand in a cleanroom holding up a finished silicon wafer to the light, rows of chip dies visible on it, a test machine blurred in the background. Grainy print look, no text, no logos.
```

**news_day4.png**
```
Landscape, opaque. Black-and-white halftone newspaper photo in 16-bit pixel art: high-voltage transmission towers across a field under dark storm clouds, with a distant lightning bolt. Dramatic, grainy print look, no text, no logos.
```

---

## Stamps (transparent, landscape 1536×1024)

**stamp_approve.png**
```
Transparent background, landscape. A distressed rubber ink stamp impression in emerald green (#188C48) pixel art, reading exactly "APPROVED" in bold blocky capital letters, inside a double rectangular border with slightly rounded corners. Uneven ink coverage, a few missing pixels for wear, slight 3-degree tilt. The stamp fills about 80% of the width. Nothing else in the image.
```

**stamp_quarantine.png**
```
Same as the previous stamp in every way (size, border, wear, tilt), but crimson red (#C42424) and reading exactly "QUARANTINE". Transparent background.
```

**stamp_dispatch.png**
```
Same stamp design again, emerald green (#188C48), reading exactly "DISPATCHED". Transparent background.
```

**stamp_reject.png**
```
Same stamp design again, crimson red (#C42424), reading exactly "REJECTED". Transparent background.
```

Check the spelling on every stamp before saving; regenerate if any letter is wrong.

---

## Character portraits (opaque, square 1024×1024) — NEW, high priority

These appear on every visitor card and in the bottom bar. All seven must look like one cast: same framing (head and shoulders, facing forward, centered), same chunky pixel grid (about 32×32 "big pixels" across the whole image), same dark textured background tinted to the character, and a thin outline. All characters are fictional. No text in any portrait.

**portrait_chip.png** — CHIP, the overconfident AI copilot
```
Square, opaque. Head-and-shoulders pixel-art portrait of a cute retro robot whose head is a small boxy CRT monitor in dark gray metal, with a short antenna topped by a green light. On the dark green screen: two glowing square #48EB94 eyes and a big confident smile, scanlines visible. A small boxy chassis for shoulders with one green status LED. Background dark green-black #12221C with faint horizontal stripes. Eager, overconfident, cheerful. Chunky 32x32-style pixel grid, no text.
```

**portrait_dana.png** — Dana, rushed junior engineer
```
Same framing and pixel scale as CHIP. A young engineer in a purple hoodie (hood down, two white drawstrings), short messy dark-brown hair, light skin, slightly tired eyes, a hopeful nervous smile. Background dark purple #221C30. Friendly, a bit frazzled. No text.
```

**portrait_reyes.png** — Ms. Reyes, lead verification engineer (mentor)
```
Same framing and pixel scale. A calm senior engineer in her fifties with silver-gray hair in a neat bun, medium-brown skin, thin dark rectangular glasses, a teal collared work shirt. Wise, steady, kind expression. Background dark teal #162228. No text.
```

**portrait_vince.png** — Vince, slick AI-tool sales rep
```
Same framing and pixel scale. A smooth-talking salesman with slicked-back blond hair, light skin, a big salesman grin, dark navy suit, white shirt, bright red tie. Overconfident, a little too eager. Background dark warm brown #281E18. No text, no logos.
```

**portrait_jo.png** — Jo, fab cleanroom technician
```
Same framing and pixel scale. A semiconductor cleanroom technician in a full white bunny suit and hood, blue-tinted safety goggles, and a pale blue face mask so only the eyes show. A small blue ID badge on the chest. Background dark slate blue #1E242E. No text.
```

**portrait_sam.png** — Sam, grid dispatcher
```
Same framing and pixel scale. A power-grid control-room dispatcher with short black hair, brown skin, a navy-blue uniform polo, and a dark headset with a small boom microphone. Alert, focused, slightly concerned expression. Background dark navy #101828. No text.
```

**portrait_legacy.png** — Legacy-9000, old rule-based classifier robot
```
Same framing and pixel scale as CHIP, but a clunky 1990s beige-brown boxy computer-robot: a chunky CRT head with side knobs, two flat rectangular amber #F5B942 eyes, and a speaker-grille mouth. Dusty and old-fashioned. Background dark brown #241E14. No text.
```

---

## Copilot faces (opaque, square 1024×1024)

**copilot_ok.png**
```
Square, opaque. Close-up of a small vintage CRT monitor that fills the whole frame: thick dark-gray industrial bezel with two tiny screws, a dark green phosphor screen with horizontal scanlines. On the screen, a friendly minimal AI face: two rounded-rectangle glowing #48EB94 eyes and a simple curved smile. Calm, helpful mood. No text.
```

**copilot_glitch.png**
```
Same monitor, same framing and bezel as copilot_ok. Now the screen is dark red-black and malfunctioning: X-shaped red (#EB4E4E) eyes, a jagged zig-zag mouth, horizontal amber (#F5B942) tearing bars, corrupted pixel blocks, and static noise. Square, opaque, no text.
```

---

## Wafers (transparent, square 1024×1024)

**wafer_good.png**
```
Transparent background, square. Top-down silicon wafer sprite: a circle with a small flat notch at the bottom, iridescent teal-blue metal (#36768A) with a fine grid of rectangular chip dies, a small bright highlight glint at upper left, 1-2 px dark outline. Centered, about 85% of the frame. No text.
```

**wafer_fried.png**
```
Same wafer, same size and framing, but ruined: dull burgundy-gray dies, a dark scorch blotch, and a jagged glowing amber (#F5B942) crack running diagonally across the center with a few sparks. Transparent background, no text.
```

---

## Substations (transparent, square 1024×1024)

**substation_ok.png**
```
Transparent background, square. Pixel-art high-voltage lattice transmission tower with two crossarms and hanging insulators, drawn in ice blue (#78ACFF) steel with dark outlines, a short ground line at its base. Calm, stable. Centered, about 80% of the frame. No text.
```

**substation_alert.png**
```
Same tower, same framing, but in alarm state: steel tinted alert red (#EB4E4E), a bright amber warning beacon flashing at the top with short radiating lines, and two small electric arcs jumping from the insulators. Transparent background, no text.
```

---

## Title background (opaque, landscape 1536×1024)

**title_bg.png**
```
Landscape, opaque, very dark. Extreme close-up of a silicon die / circuit board seen from above: thin phosphor-green and amber copper traces with via dots, faint chip-pad grid, running mostly along the left and right thirds of the image. The CENTER 70% must stay dark and empty (#101418) because a large text panel covers it. Low contrast, subtle, no text.
```

---

## Desk backgrounds (opaque, landscape 1536×1024) — lowest priority

Each one: almost the whole image is covered by UI panels, so keep detail at the outer edges and keep everything dark and low-contrast.

**desk_bg.png** (Shift 1, Digital RTL Desk)
```
Landscape, opaque. Top-down view of a dark matte slate-steel inspection desk. Edges only: metal console rails with tiny bolts and vent slots along the left and right borders, a worn dark-green cutting mat in the middle. The middle area must be plain and dark. Muted, low contrast, no text, no characters.
```

**bench_bg.png** (Shift 2, Analog & Schematic Bench)
```
Landscape, opaque. Top-down dark analog electronics bench: a faded blueprint-blue (#142846) grid sheet in the middle, copper (#E28C48) resistor leads, coiled wire, and a small breadboard visible only along the outer edges. Middle plain and dark. Muted, low contrast, no text.
```

**verify_bg.png** (Shift 3, Verification & IP Firewall)
```
Landscape, opaque. Dark verification lab seen from above: server-rack edges with tiny cyan (#56CEE8) status LEDs along the left and right borders, a padlocked vault-door corner bottom-right, faint cyan circuit traces. Middle plain and very dark navy (#0E141E). Muted, low contrast, no text.
```

**control_bg.png** (Shift 4, Power Grid Control Room)
```
Landscape, opaque. Dark utility control room seen from above: the edges of a wall-sized ice-blue (#78ACFF) grid map, glowing transmission line segments, and console buttons along the borders. Middle plain and very dark (#0A0E1A). Muted, low contrast, no text.
```


---

# Batch 3


Everything below is still needed. Images that are already in the game (stamps, 7 character portraits, copilot faces, wafers) are not listed.

**How to use**
1. Open a **new** ChatGPT image chat.
2. Paste the **Style Lock** (Step 0) and wait for "ready".
3. Send the prompts **one at a time, in order**, in that same chat.
4. Download each image as PNG and name it **exactly** as shown (for example `logo_grounded.png`).
5. Send them to Claude. Haze and sizing get fixed automatically, so save an image even if GPT complains about it.

**Sizes:** "square" = 1024×1024, "landscape" = 1536×1024.

---

## Step 0: Style Lock (paste once, first)

```
You are my pixel-art asset artist for a retro game called GROUNDED, a chip-and-power-grid AI inspection desk game in the spirit of "Papers, Please" meets "SHENZHEN I/O". I'll request images one at a time. Keep ALL of them in this exact style:

- Genuine 16-bit pixel art: visible square pixels, hard edges, limited palette, 1-2 px dark outlines, dithering for shading. No smooth gradients, no glossy 3D, no photorealism, no lens blur, no vector-flat look.
- Palette: dark slate steel #101418 / #181E24 / #3E4C58, phosphor green #48EB94 (dim #22734A), amber #F5B942, alert red #EB4E4E, paper cream #E8E4D6, copper #E28C48, blueprint blue #142846, cyan #56CEE8, ice blue #78ACFF.
- Mood: worn industrial hardware, CRT glow, muted lighting.
- No text, letters, numbers, logos, watermarks, or signatures in any image unless I explicitly give you the exact words.
- No real brands or recognizable real products. Only include people when my prompt asks for them.
- When I say "transparent background", output a PNG with a truly transparent background (alpha), the subject centered, with nothing else in the frame. Transparent means 100% transparent: no faint haze, glow, shadow, ghost letters, or semi-transparent specks anywhere outside the subject.
Reply "ready" and wait for my first request.
```

---

## Step 1: Dr. Segal portrait (square, opaque)

**portrait_prof.png**. Attach **two images** to this message: a photo of Dr. Segal, and one of your existing character portraits (Dana or Ms. Reyes) as the style reference.

```
Turn the person in the attached photo into a portrait for my retro pixel-art game, matching the attached character portrait exactly in style: same head-and-shoulders framing facing forward, same chunky 32x32-style pixel grid, same thin outline and flat 16-bit shading. Keep her recognizable (hair, glasses if any, face shape, skin tone) but simplified into friendly pixel art. She is the "Chief Editor of the Fab", a warm, sharp writing mentor: kind, slightly amused expression, a cardigan, and a red editing pen clipped in her pocket. Background dark burgundy #28181E with faint horizontal stripes. No text.
```

---

## Step 2: Title logo (landscape, transparent)

**logo_grounded.png**
```
Transparent background, landscape. A retro 16-bit pixel-art video game title logo that reads exactly "GROUNDED" in big chunky blocky capital letters, phosphor green (#48EB94) with a dark 2-pixel outline and a subtle 1-pixel amber (#F5B942) drop shadow. To the right of the word, an amber electrical-ground symbol (one vertical line above three horizontal lines of shrinking width), drawn in the same chunky pixel style. Directly under the word, smaller amber capital letters reading exactly "AN AI VERIFICATION DESK". Nothing else, no background, 100% transparent around the logo, no glow haze.
```
Check that both lines are spelled correctly before saving.

---

## Step 3: Grounded CHIP (square, opaque)

**portrait_chip_grounded.png**. Attach your existing **CHIP portrait** to this message.
```
Same character as the attached portrait, upgraded. Same framing and pixel scale: the same cute retro robot with a boxy gray CRT-monitor head, short antenna, and green screen. This is CHIP after an upgrade: calm, confident, kind expression (soft rounded eyes, small honest smile, no smirk), the antenna light glowing steady green, and a small round green badge on the chest showing an electrical-ground symbol (one vertical line over three shrinking horizontal lines). A thin green cable runs from the chassis down out of frame like a ground wire. Background dark green #12281E with faint horizontal stripes. No text.
```

---

## Step 4: Newspaper photos (landscape, opaque)

These sit inside THE SILICON TIMES, so they should look **printed**: black-and-white halftone pixel art, no color, no text.

**news_day1.png**
```
Landscape, opaque. Black-and-white halftone newspaper photo in 16-bit pixel art: a semiconductor cleanroom with engineers in white bunny suits gathered around a friendly boxy robot with a CRT-monitor face being wheeled in on a cart. Busy, hopeful scene, slightly grainy print look, no text, no logos.
```

**news_day2.png**
```
Landscape, opaque. Black-and-white halftone newspaper photo in 16-bit pixel art: an electronics lab bench with an oscilloscope, a breadboard full of resistors and op-amp chips, and a desk magnifier lamp, at night under one lamp. Grainy print look, no people, no text, no logos.
```

**news_day3.png**
```
Landscape, opaque. Black-and-white halftone newspaper photo in 16-bit pixel art: a gloved hand in a cleanroom holding up a finished silicon wafer to the light, rows of chip dies visible on it, a test machine blurred in the background. Grainy print look, no text, no logos.
```

**news_day4.png**
```
Landscape, opaque. Black-and-white halftone newspaper photo in 16-bit pixel art: high-voltage transmission towers across a field under dark storm clouds, with a distant lightning bolt. Dramatic, grainy print look, no people, no text, no logos.
```

---

## Step 5: Prologue story panels (landscape, opaque)

The game adds the captions, so **no text** in these. Before each one, say "same art style as the previous panel".

**prologue_1.png** (AI everywhere)
```
Landscape, opaque, 16-bit pixel-art cutscene panel. A dim, huge open-plan engineering office at night, rows and rows of glowing green CRT monitors stretching into the distance. On every screen, a small friendly robot face (boxy CRT head, square green eyes) is typing at impossible speed, with streams of glowing code flowing upward from the screens like waterfalls. Dark slate blues and greens, phosphor-green glow. Cinematic wide shot, no people, no text.
```

**prologue_2.png** (confident, but wrong)
```
Same art style as the previous panel. Close-up of one CRT monitor: the boxy robot face on the screen grins very confidently, almost smug. Next to it, a scrolling column of green code where exactly ONE line glows alarm red. Dark background, phosphor-green and one sharp red accent. No people, no text.
```

**prologue_3.png** (the Friday incident)
```
Same art style. Inside a semiconductor factory cleanroom: a silicon wafer on a machine cracks down the middle with a glowing amber fracture and sparks, while red warning lights flash and spin overhead. Technicians in white bunny suits are blurred silhouettes in the background, frozen in shock. Dramatic red and amber lighting. No text.
```

**prologue_4.png** (a new job)
```
Same art style. A single empty inspection desk in a dark room, lit by one warm desk lamp: two rubber stamps (one green, one red), a neat stack of paper tickets, a magnifying glass, and a small CRT monitor that is switched off. A brass nameplate on the desk with no readable writing. Quiet, expectant mood, like Papers, Please. No people, no text.
```

**prologue_5.png** (you, the nameless inspector)
```
Same art style. Over-the-shoulder view from behind a young engineer (face not visible, only the back of the head and shoulders, nameless and gender-neutral) holding a cracked silicon wafer up toward a window, studying it closely. Late evening light, quiet determination. No text, no readable name.
```

**prologue_6.png** (welcome to the desk). Attach the **Dr. Segal portrait** from Step 1 to this message.
```
Same art style as the previous panels. The same inspection desk from panel 4, now with the lamp switched ON and glowing warmly, the CRT monitor booting up with a green glow. Standing beside the desk is the mentor from the attached portrait (match her hair, glasses, and cardigan, with a red pen in her pocket), making an open-handed welcoming gesture, seen from a slight distance so she is small in the frame. Hopeful, warm mood. No text.
```

---

## Step 6: Day 4 grid tower (square, transparent)

**substation_ok.png**
```
Transparent background, square. Pixel-art high-voltage lattice transmission tower with two crossarms and hanging insulators, drawn in ice blue (#78ACFF) steel with dark outlines, a short ground line at its base. Calm, stable. Centered, about 80% of the frame. No text.
```

**substation_alert.png**
```
Same tower, same framing, but in alarm state: steel tinted alert red (#EB4E4E), a bright amber warning beacon flashing at the top with short radiating lines, and two small electric arcs jumping from the insulators. Transparent background, no text.
```

---

## Step 7: Title backdrop (landscape, opaque)

**title_bg.png**
```
Landscape, opaque, very dark. Extreme close-up of a silicon die / circuit board seen from above: thin phosphor-green and amber copper traces with via dots, faint chip-pad grid, running mostly along the left and right thirds of the image. The CENTER 70% must stay dark and empty (#101418) because a large text panel covers it. Low contrast, subtle, no text.
```

---

## Optional extras (only if you still have GPT credit)

### Final-report stamps (landscape, transparent)
The game already draws these. Make them only if you want them to match your other stamps exactly. Attach your existing `stamp_approve.png` and say "same stamp design", then:

- **stamp_cleared.png**: `Same stamp design, emerald green (#188C48), reading exactly "CLEARED". Transparent background.`
- **stamp_conditional.png**: `Same stamp design, amber (#C88A1E), reading exactly "CONDITIONAL". Transparent background.`
- **stamp_held.png**: `Same stamp design, crimson red (#C42424), reading exactly "HELD". Transparent background.`

### Desk backgrounds (landscape, opaque): lowest priority
These only show in the thin gaps between panels.

**desk_bg.png** (Day 1)
```
Landscape, opaque. Top-down view of a dark matte slate-steel inspection desk. Edges only: metal console rails with tiny bolts and vent slots along the left and right borders, a worn dark-green cutting mat in the middle. The middle area must be plain and dark. Muted, low contrast, no text, no people.
```

**bench_bg.png** (Day 2)
```
Landscape, opaque. Top-down dark analog electronics bench: a faded blueprint-blue (#142846) grid sheet in the middle, copper (#E28C48) resistor leads, coiled wire, and a small breadboard visible only along the outer edges. Middle plain and dark. Muted, low contrast, no text, no people.
```

**verify_bg.png** (Day 3)
```
Landscape, opaque. Dark verification lab seen from above: server-rack edges with tiny cyan (#56CEE8) status LEDs along the left and right borders, a padlocked vault-door corner bottom-right, faint cyan circuit traces. Middle plain and very dark navy (#0E141E). Muted, low contrast, no text, no people.
```

**control_bg.png** (Day 4)
```
Landscape, opaque. Dark utility control room seen from above: the edges of a wall-sized ice-blue (#78ACFF) grid map, glowing transmission line segments, and console buttons along the borders. Middle plain and very dark (#0A0E1A). Muted, low contrast, no text, no people.
```

---

## Checklist
- [ ] portrait_prof.png
- [ ] logo_grounded.png
- [ ] portrait_chip_grounded.png
- [ ] news_day1.png
- [ ] news_day2.png
- [ ] news_day3.png
- [ ] news_day4.png
- [ ] prologue_1.png
- [ ] prologue_2.png
- [ ] prologue_3.png
- [ ] prologue_4.png
- [ ] prologue_5.png
- [ ] prologue_6.png
- [ ] substation_ok.png
- [ ] substation_alert.png
- [ ] title_bg.png
- [ ] (optional) stamp_cleared.png, stamp_conditional.png, stamp_held.png
- [ ] (optional) desk_bg.png, bench_bg.png, verify_bg.png, control_bg.png


---

# Batch 4


You already have all the required images. Everything here is extra polish. Make them **in order**, because the most important ones are first. Stop whenever you run out of time; the game works without any of them.

**How to use** (same as before)
1. Open a **new** ChatGPT image chat.
2. Paste the **Style Lock** (Step 0) and wait for "ready".
3. Send the prompts **one at a time, in order**, in that same chat.
4. Download each image as PNG and name it **exactly** as shown (for example `ending_good.png`).
5. Send them to Claude. Haze and sizing get fixed automatically.

**Sizes:** "square" = 1024×1024, "landscape" = 1536×1024.

---

## Step 0: Style Lock (paste once, first)

```
You are my pixel-art asset artist for a retro game called GROUNDED, a chip-and-power-grid AI inspection desk game in the spirit of "Papers, Please" meets "SHENZHEN I/O". I'll request images one at a time. Keep ALL of them in this exact style:

- Genuine 16-bit pixel art: visible square pixels, hard edges, limited palette, 1-2 px dark outlines, dithering for shading. No smooth gradients, no glossy 3D, no photorealism, no lens blur, no vector-flat look.
- Palette: dark slate steel #101418 / #181E24 / #3E4C58, phosphor green #48EB94 (dim #22734A), amber #F5B942, alert red #EB4E4E, paper cream #E8E4D6, copper #E28C48, blueprint blue #142846, cyan #56CEE8, ice blue #78ACFF.
- Mood: worn industrial hardware, CRT glow, muted lighting.
- No text, letters, numbers, logos, watermarks, or signatures in any image unless I explicitly give you the exact words.
- No real brands or recognizable real products. Only include people when my prompt asks for them.
- When I say "transparent background", output a PNG with a truly transparent background (alpha), the subject centered, with nothing else in the frame. Transparent means 100% transparent: no faint haze, glow, shadow, ghost letters, or semi-transparent specks anywhere outside the subject.
Reply "ready" and wait for my first request.
```

---

## Tier 1: the big ones (6 images)

### Endings (landscape, opaque)

**ending_good.png**. Attach your **prologue_6.png** and **portrait_prof.png** to this message.
```
Same art style as the attached cutscene panel. The same inspection desk, now in the morning with warm golden light pouring through the factory window. The mentor from the attached portrait (same hair, cardigan, red pen in her pocket) stands beside the desk, smiling proudly and holding out a small square ID badge toward the viewer. On the desk's CRT monitor, a friendly boxy robot face with soft round green eyes smiles, with a small green ground-symbol badge on its chest. Behind the window, the factory lights glow green. Celebratory but cozy. No text.
```

**ending_bad.png**. Attach your **prologue_4.png**.
```
Same art style as the attached cutscene panel. The same inspection desk at night, but the lamp is off and the room is lit only by a dim red warning light. A metal scrap bin next to the desk is overflowing with cracked silicon wafers. The CRT monitor shows a robot face with a glitchy, nervous expression. A single sheet of paper on the desk has a big red stamp mark on it with no readable text. Quiet, heavy, regretful mood. No people, no text.
```

**credits_bg.png**. Attach your **prologue_4.png**.
```
Same art style as the attached cutscene panel. The same inspection desk at sunrise, seen from a little farther away. The room is empty, the lamp is still on, and a neat stack of finished paper tickets sits next to the two rubber stamps. Soft orange and pink dawn light through the big factory window. The LEFT half of the image must stay calm and dark so scrolling text can sit on top of it. Peaceful, "the shift is over" mood. No people, no text.
```

### Rewards (transparent)

**master_file.png**
```
Transparent background, square. A thick, slightly worn cream-colored (#E8E4D6) paper folder held closed with a copper (#E28C48) paper clip, a few pages peeking out of the edge, and a big red rubber-stamp mark on the front cover reading exactly "MASTER FILE". Slight angle, as if lying on a desk. Centered, about 80% of the frame. Nothing else, 100% transparent around it.
```
Check that "MASTER FILE" is spelled correctly before saving.

**inspector_badge.png**
```
Transparent background, square. A pixel-art ID badge for a verification inspector: a rounded dark-slate rectangle with a phosphor-green (#48EB94) border, a gold amber (#F5B942) electrical-ground symbol (one vertical line over three shrinking horizontal lines) on the left, an empty cream photo box on the right, and two blank cream lines underneath where a name would go. A short lanyard clip on top. No text, no letters. Centered, about 80% of the frame, 100% transparent around it.
```

### Charm

**desk_cat.png**
```
Transparent background, square. A small, chubby pixel-art cat sitting in a loaf pose, gray tabby with a white chest, eyes half closed and content, tail curled around its paws. Side view facing slightly left, so it can sit on the corner of a desk. Centered, about 70% of the frame, 100% transparent around it, no shadow.
```

---

## Tier 2: if you still have time

### Dr. Segal expressions (square, opaque)
These make her react during briefings and the endings. Attach your **portrait_prof.png** to each message.

**portrait_prof_proud.png**
```
Same character, same framing, same pixel grid and background as the attached portrait. Expression: beaming and proud, eyes crinkled from smiling, holding her red pen up like she just gave an A+. No text.
```

**portrait_prof_concerned.png**
```
Same character, same framing, same pixel grid and background as the attached portrait. Expression: gently concerned, one eyebrow raised, lips pressed together, red pen tapping her chin, as if reading a sentence that doesn't add up. Still kind, not angry. No text.
```

### Supply Closet (landscape, opaque)

**shop_bg.png**
```
Landscape, opaque. A cramped factory supply closet seen straight on: metal shelves with a magnifier lens, boxes of colored file tabs, a coffee machine, a potted desk plant, and a small cat bed, all lit by one bare hanging bulb. The CENTER of the image must stay dark and plain because item cards cover it. Cozy, muted, no text, no people.
```

### Day backgrounds (landscape, opaque): lowest priority
The game already supports these. They only show in the thin gaps between panels.

**desk_bg.png** (Day 1)
```
Landscape, opaque. Top-down view of a dark matte slate-steel inspection desk. Edges only: metal console rails with tiny bolts and vent slots along the left and right borders, a worn dark-green cutting mat in the middle. The middle area must be plain and dark. Muted, low contrast, no text, no people.
```

**bench_bg.png** (Day 2)
```
Landscape, opaque. Top-down dark analog electronics bench: a faded blueprint-blue (#142846) grid sheet in the middle, copper (#E28C48) resistor leads, coiled wire, and a small breadboard visible only along the outer edges. Middle plain and dark. Muted, low contrast, no text, no people.
```

**verify_bg.png** (Day 3)
```
Landscape, opaque. Dark verification lab seen from above: server-rack edges with tiny cyan (#56CEE8) status LEDs along the left and right borders, a padlocked vault-door corner bottom-right, faint cyan circuit traces. Middle plain and very dark navy (#0E141E). Muted, low contrast, no text, no people.
```

**control_bg.png** (Day 4)
```
Landscape, opaque. Dark utility control room seen from above: the edges of a wall-sized ice-blue (#78ACFF) grid map, glowing transmission line segments, and console buttons along the borders. Middle plain and very dark (#0A0E1A). Muted, low contrast, no text, no people.
```

---

## Checklist
Tier 1
- [ ] ending_good.png
- [ ] ending_bad.png
- [ ] credits_bg.png
- [ ] master_file.png
- [ ] inspector_badge.png
- [ ] desk_cat.png

Tier 2
- [ ] portrait_prof_proud.png
- [ ] portrait_prof_concerned.png
- [ ] shop_bg.png
- [ ] desk_bg.png, bench_bg.png, verify_bg.png, control_bg.png


---

# Batch 5


10 images total: 9 new ones below, plus **shop_bg.png** from your batch 2 file. That uses all 10 tries.

**How to use** (same as before)
1. Open a **new** ChatGPT image chat.
2. Paste the **Style Lock** (Step 0) and wait for "ready".
3. Send the prompts **one at a time**, in that same chat.
4. Download each image as PNG and name it **exactly** as shown.
5. Send them to Claude.

All 8 are **landscape (1536x1024), opaque, no text, no people's faces up close**.
The game writes the titles on top, so every image needs a **calm, darker area** where the text goes (each prompt says where).

---

## Step 0: Style Lock (paste once, first)

```
You are my pixel-art asset artist for a retro game called GROUNDED, a chip-and-power-grid AI inspection desk game in the spirit of "Papers, Please" meets "SHENZHEN I/O". I'll request images one at a time. Keep ALL of them in this exact style:

- Genuine 16-bit pixel art: visible square pixels, hard edges, limited palette, 1-2 px dark outlines, dithering for shading. No smooth gradients, no glossy 3D, no photorealism, no lens blur, no vector-flat look.
- Palette: dark slate steel #101418 / #181E24 / #3E4C58, phosphor green #48EB94 (dim #22734A), amber #F5B942, alert red #EB4E4E, paper cream #E8E4D6, copper #E28C48, blueprint blue #142846, cyan #56CEE8, ice blue #78ACFF.
- Mood: worn industrial hardware, CRT glow, muted lighting.
- No text, letters, numbers, logos, watermarks, or signatures in any image unless I explicitly give you the exact words.
- No real brands or recognizable real products. Only include people when my prompt asks for them.
- When I say "transparent background", output a PNG with a truly transparent background (alpha), the subject centered, with nothing else in the frame. Transparent means 100% transparent: no faint haze, glow, shadow, ghost letters, or semi-transparent specks anywhere outside the subject.
Reply "ready" and wait for my first request.
```

---

## Opening credits backgrounds (4)
These sit behind the four credit cards, dimmed, with a slow zoom.

**intro_1.png** (behind "Deokho Kim presents")
```
Landscape, opaque. A huge semiconductor factory at night seen from a distance: dark boxy buildings, rows of windows glowing soft phosphor green, a few amber safety lights, light fog, a starry dark navy sky. The CENTER of the image must be dark sky and quiet, with the factory along the bottom third. Moody and cinematic. No text, no people, no logos.
```

**intro_2.png** (behind "WRTG 2010-306 / Dr. Segal")
```
Landscape, opaque. Close-up of a wooden writing desk at night under a warm lamp: an open notebook with handwritten lines (unreadable scribbles, no real words), a red pen lying across it, a stack of printed research papers with a paper clip, and a steaming coffee mug. Warm amber light on the left side; the CENTER and RIGHT fade into soft darkness. Cozy, studious. No readable text, no people, no logos.
```

**intro_3.png** (behind "University of Utah / Department of ECE")
```
Landscape, opaque. A rugged snow-capped mountain range at dawn rising behind a small modern city in a valley, the first pink and orange light on the peaks, city lights still twinkling below, a few power lines in the foreground. The upper CENTER must be calm sky. Peaceful, hopeful. No text, no logos, no recognizable landmarks or buildings, no people.
```

**intro_4.png** (behind "Built with Python + pygame-ce / Development assisted by Claude (AI)")
```
Landscape, opaque. A dark room filled with old CRT monitors stacked on shelves, each screen showing scrolling green code rendered as abstract pixel bars (no readable characters), cables hanging down, a soft green glow on everything. The CENTER must be darker and calm. Retro hacker mood. No readable text, no people, no logos.
```

---

## Day title cards (4)
Full-screen chapter splash before each day. The game writes "DAY 1: DIGITAL RTL DESK" etc. on the **left third**, so keep the left side darker.

**day_1.png** (Digital RTL Desk)
```
Landscape, opaque. A dramatic wide view of a chip-design desk inside a semiconductor fab: a large glowing CRT showing a green chip floorplan made of rectangles, a magnified silicon die on a stand, a gloved hand reaching toward a big red-and-green rubber stamp, a cleanroom window in the background with silhouetted workers in bunny suits. Phosphor-green and amber lighting. The LEFT third must be darker and simple. Cinematic. No text, no faces up close.
```

**day_2.png** (Analog & Schematic Bench)
```
Landscape, opaque. A dramatic wide view of an analog electronics bench at night: a breadboard full of op-amp chips and resistors, an oscilloscope showing a clean green sine wave, a blueprint-blue schematic sheet pinned to the wall, copper wire coils, a soldering iron with a thin curl of smoke. Copper and blueprint-blue lighting. The LEFT third must be darker and simple. Cinematic. No text, no people.
```

**day_3.png** (Pre-Silicon Verification & IP Firewall)
```
Landscape, opaque. A dramatic wide view of a dark verification lab: tall server racks with tiny cyan status lights, a heavy round vault door with a glowing padlock symbol, cyan circuit traces running across the floor like rivers of light, a single monitor showing a coverage graph of green bars. Cyan and deep navy lighting. The LEFT third must be darker and simple. Cinematic, secure, mysterious. No text, no people.
```

**day_4.png** (Power Grid Control Room)
```
Landscape, opaque. A dramatic wide view of an electric utility control room at night: a giant wall map of a power grid drawn in ice-blue glowing lines and nodes, one node flashing red, rows of operator consoles with buttons and small screens, and through a big window a line of transmission towers under a stormy sky with distant lightning. Ice-blue and alert-red lighting. The LEFT third must be darker and simple. Tense and cinematic. No text, no people.
```

---

## Supply Closet items (1 image, 5 items)
One image with all five shop items. The game cuts them apart automatically.

**shop_icons.png**
```
Transparent background, landscape. Five separate pixel-art items in ONE row, evenly spaced with clear empty space between them, all the same size and all facing the viewer, no shadows, nothing touching:
1) a magnifying glass with a brass rim and a slightly glowing violet lens,
2) a thick brown leather rulebook with three colored index tabs (red, green, amber) sticking out of the side,
3) three round pink hint tokens stacked in a small pile, each with a white question mark,
4) a small white ceramic coffee mug with a tiny phosphor-green ground symbol on it and a wisp of steam,
5) a small terracotta pot with a leafy green succulent plant.
100% transparent background around every item: no haze, no glow, no specks.
```

---

## Checklist
- [ ] shop_bg.png (prompt in batch 2 file)
- [ ] intro_1.png
- [ ] intro_2.png
- [ ] intro_3.png
- [ ] intro_4.png
- [ ] day_1.png
- [ ] day_2.png
- [ ] day_3.png
- [ ] day_4.png
- [ ] shop_icons.png


Note: icon sheet shop_icons.png was sliced into icon_lens/tabs/tokens/coffee/plant.png.


---

# Batch 6


**How to use** (same as before): new ChatGPT image chat, paste the Style Lock first, wait for "ready",
then send the 2 prompts one at a time. Save each as PNG with the exact name.

## Step 0: Style Lock (paste once, first)

```
You are my pixel-art asset artist for a retro game called GROUNDED, a chip-and-power-grid AI inspection desk game in the spirit of "Papers, Please" meets "SHENZHEN I/O". I'll request images one at a time. Keep ALL of them in this exact style:

- Genuine 16-bit pixel art: visible square pixels, hard edges, limited palette, 1-2 px dark outlines, dithering for shading. No smooth gradients, no glossy 3D, no photorealism, no lens blur, no vector-flat look.
- Palette: dark slate steel #101418 / #181E24 / #3E4C58, phosphor green #48EB94 (dim #22734A), amber #F5B942, alert red #EB4E4E, paper cream #E8E4D6, copper #E28C48, blueprint blue #142846, cyan #56CEE8, ice blue #78ACFF.
- Mood: worn industrial hardware, CRT glow, muted lighting.
- No text, letters, numbers, logos, watermarks, or signatures in any image unless I explicitly give you the exact words.
- No real brands or recognizable real products. Only include people when my prompt asks for them.
- When I say "transparent background", output a PNG with a truly transparent background (alpha), the subject centered, with nothing else in the frame. Transparent means 100% transparent: no faint haze, glow, shadow, ghost letters, or semi-transparent specks anywhere outside the subject.
Reply "ready" and wait for my first request.
```

---

## 1. epilogue_bg.png
Attach your **prologue_4.png** to this message so the style matches.
```
Landscape, opaque. Same art style as the attached panel. A utility and chip-fab control room at dawn, seen from the doorway: a giant wall screen in the center shows a friendly boxy robot face with soft round green eyes and a small green electrical-ground-symbol badge on its chest, smiling. Warm orange sunrise light comes through tall windows on the right, mixing with the green glow of the screen. Empty operator chairs, coffee cups, and a few neat stacks of paper on the consoles, as if a long night just ended well. The BOTTOM THIRD must be calm and darker because a dialogue box covers it. Hopeful, quiet mood. No text, no people.
```

## 2. difficulty_icons.png
```
Transparent background, landscape. Three separate pixel-art items in ONE row, evenly spaced with clear empty space between them, all the same size, facing the viewer, no shadows, nothing touching:
1) a cozy white coffee mug with a wisp of steam and a small heart on it,
2) a brass magnifying glass with a slightly glowing green lens,
3) a red rubber stamp standing upright on its wooden handle, with a bold red ink pad beside it.
100% transparent background around every item: no haze, no glow, no specks.
```

## Checklist
- [ ] epilogue_bg.png
- [ ] difficulty_icons.png


---

# Batch 7


**How to use** (same as before): new ChatGPT image chat, paste the Style Lock first, wait for "ready",
then send the prompts one at a time. Save each as PNG with the exact name.

## Step 0: Style Lock (paste once, first)

```
You are my pixel-art asset artist for a retro game called GROUNDED, a chip-and-power-grid AI inspection desk game in the spirit of "Papers, Please" meets "SHENZHEN I/O". I'll request images one at a time. Keep ALL of them in this exact style:

- Genuine 16-bit pixel art: visible square pixels, hard edges, limited palette, 1-2 px dark outlines, dithering for shading. No smooth gradients, no glossy 3D, no photorealism, no lens blur, no vector-flat look.
- Palette: dark slate steel #101418 / #181E24 / #3E4C58, phosphor green #48EB94 (dim #22734A), amber #F5B942, alert red #EB4E4E, paper cream #E8E4D6, copper #E28C48, blueprint blue #142846, cyan #56CEE8, ice blue #78ACFF.
- Mood: worn industrial hardware, CRT glow, muted lighting.
- No text, letters, numbers, logos, watermarks, or signatures in any image unless I explicitly give you the exact words.
- No real brands or recognizable real products. Only include people when my prompt asks for them.
- When I say "transparent background", output a PNG with a truly transparent background (alpha), the subject centered, with nothing else in the frame. Transparent means 100% transparent: no faint haze, glow, shadow, ghost letters, or semi-transparent specks anywhere outside the subject.
Reply "ready" and wait for my first request.
```

---

## Part 1: worried visitors (7 images)
Shown when you reject a visitor's ticket. **Attach that visitor's existing portrait** to each message so the
character stays the same.

**portrait_chip_worried.png**. Attach your **portrait_chip.png**.
```
Same character, same framing, same pixel grid, same background as the attached portrait. Expression: the CRT face screen shows nervous, sweating pixel eyes looking to the side, a wobbly zig-zag mouth, and a single pixel sweat drop beside the screen. Same robot, same colors. No text.
```

**portrait_dana_worried.png**. Attach your **portrait_dana.png**.
```
Same character, same framing, same pixel grid, same background as the attached portrait. Expression: anxious and stressed, eyebrows raised in worry, biting her lip, eyes wide, one hand pressed to her forehead. No text.
```

**portrait_reyes_worried.png**. Attach your **portrait_reyes.png**.
```
Same character, same framing, same pixel grid, same background as the attached portrait. Expression: disappointed but composed, one eyebrow raised, lips pressed thin, arms folded, looking over her glasses. No text.
```

**portrait_vince_worried.png**. Attach your **portrait_vince.png**.
```
Same character, same framing, same pixel grid, same background as the attached portrait. Expression: his salesman smile cracking: an awkward forced grin, a bead of sweat on his temple, tugging at his collar. No text.
```

**portrait_jo_worried.png**. Attach your **portrait_jo.png**.
```
Same character, same framing, same pixel grid, same background as the attached portrait. Expression: eyes above the cleanroom mask squeezed with worry, eyebrows tilted up, gloved hands raised as if saying "uh oh". No text.
```

**portrait_sam_worried.png**. Attach your **portrait_sam.png**.
```
Same character, same framing, same pixel grid, same background as the attached portrait. Expression: tense and alarmed, eyebrows furrowed, headset mic pulled close, mouth open as if saying "wait, what?". No text.
```

**portrait_legacy_worried.png**. Attach your **portrait_legacy.png**.
```
Same character, same framing, same pixel grid, same background as the attached portrait. Expression: the old boxy robot looks confused: one indicator light blinking red, a question mark of pixels on its little screen, and a small puff of smoke from a vent. No text.
```

## Part 2: achievement badges (2 images, 5 badges each)
Each image is ONE row of 5 round pixel-art medals. The game cuts them apart, so keep space between them.

**badges_1.png**
```
Transparent background, landscape. Five separate round pixel-art achievement medals in ONE row, evenly spaced with clear empty space between them, all the same size, no text, no shadows, nothing touching. Each medal has a thick gold rim and a dark slate center with one bold icon:
1) a spotless white shield with a check mark,
2) a glowing eye inside a magnifying glass,
3) two puzzle pieces clicking together,
4) a stack of paper documents with a red ribbon,
5) an amber electrical ground symbol (one vertical line over three shrinking horizontal lines).
100% transparent background around every medal: no haze, no glow, no specks.
```

**badges_2.png**
```
Transparent background, landscape. Five separate round pixel-art achievement medals in ONE row, matching the style of the first set: thick gold rim, dark slate center, one bold icon each, evenly spaced with clear empty space between them, no text, no shadows, nothing touching:
1) a handshake with a small green check mark above it,
2) a padlock over a water droplet that is being stopped,
3) a coffee mug filled with gold coins,
4) a speech bubble with a question mark,
5) a cute lab rat holding an oscilloscope probe.
100% transparent background around every medal: no haze, no glow, no specks.
```

## Part 3: screen backgrounds (4 images)
The game draws boxes and text on top, so each prompt asks for a calm, darker CENTER.

**recap_bg.png**
```
Landscape, opaque. A big cork board on a dark factory wall, seen straight on, with pinned index cards, red string connecting a few of them, sticky notes, and pushpins around the EDGES only. The CENTER of the cork board is mostly empty and slightly shadowed. Warm, dim lamp light from the top. No readable text, no people.
```

**ledger_bg.png**
```
Landscape, opaque. A dim payroll office at night seen straight on: a heavy wooden desk with an old cash register on the left, stacks of coins and a green-shaded banker's lamp on the right, a wall calendar and filing cabinets in the background. The CENTER must be dark and plain because a paper ledger covers it. Warm, cozy, a little old-fashioned. No readable text, no people.
```

**brief_bg.png**
```
Landscape, opaque. A professor's office inside a chip factory at night: tall bookshelves full of books and binders, a chalkboard with faint circuit doodles (no readable text), a window showing the glowing fab, a red pen and a stack of graded papers on a desk corner. The CENTER must be darker and calm because a briefing panel covers it. Warm and scholarly. No readable text, no people.
```

**evidence_bg.png**
```
Landscape, opaque. A detective-style cork wall in a dark verification lab, filling the whole image: worn cork texture, a few empty pushpins, faint marks where papers used to hang, a desk lamp glow from the bottom right corner, and a bit of dark metal wall at the very edges. The whole image should be fairly even and calm because 13 cards get pinned on top. No readable text, no people.
```

## Checklist
- [ ] portrait_chip_worried.png
- [ ] portrait_dana_worried.png
- [ ] portrait_reyes_worried.png
- [ ] portrait_vince_worried.png
- [ ] portrait_jo_worried.png
- [ ] portrait_sam_worried.png
- [ ] portrait_legacy_worried.png
- [ ] badges_1.png
- [ ] badges_2.png
- [ ] recap_bg.png
- [ ] ledger_bg.png
- [ ] brief_bg.png
- [ ] evidence_bg.png

That's 13 images, which leaves you 2 spare tries.
