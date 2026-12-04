# GROUNDED // An AI Verification Desk

*A game by Deokho Kim. Bridging Silicon and Systems.*

A playable research presentation for WRTG 2010-306: Intermediate Writing (Dr. Segal, Fall 2026),
University of Utah, Department of Electrical & Computer Engineering.

You are a nameless inspector at a chip fab and a power utility. AI copilots draft chips, circuits, tests, and
grid orders; you check each one against its spec, the rulebook, and the research before it reaches the
factory. Every ticket is built on one of the 13 sources in the final paper.

## Watch the presentation

[![Watch the GROUNDED presentation on YouTube](https://img.youtube.com/vi/mNjEXJT0cbQ/maxresdefault.jpg)](https://youtu.be/mNjEXJT0cbQ)

**YouTube:** https://youtu.be/mNjEXJT0cbQ: a narrated walkthrough of the whole game and research paper (about 5 minutes).

## Play it

**In your browser:** https://deokhokim0917.github.io/University_of_Utah_WRTG_2010_Research_Project_Presentation/
(click the page once to start; the first load takes a little while)

**Player's guide (PDF):** [docs/GROUNDED_Players_Guide.pdf](docs/GROUNDED_Players_Guide.pdf): how each day works, every control, a clue for each ticket, and an answer key at the end.

**On your computer:**

```bash
pip install pygame-ce
python main.py
```

The web version is built automatically with pygbag and published to GitHub Pages on every push
to `main` (see `.github/workflows/web.yml`).

## The flow

1. **Opening credits** over pixel-art backdrops (any key skips), then the **main menu** powers on like a CRT:
   Start Game, How to Play, Settings, References, Quit.
2. **Difficulty**: Story (free hints, no fines), Inspector (intended), Expert (no hints).
3. **Prologue**: a six-panel story of how you ended up at the desk ([ENTER] next, [ESC] skips).
4. **Introduction** and **Background** (the thesis, word for word from the paper).
5. **Four days**, each: a chapter title card, THE SILICON TIMES newspaper (it spins in), Dr. Segal's briefing (claim / risk / guardrail),
   the desk itself, a **Research Recap** of the day's sources, the **payroll ledger**, and the **Supply Closet**.
6. **Epilogue** (CHIP gets grounded), one of **three endings** (Grounded / Rework / Scrapped),
   the **Final Clearance Report**, and the **end credits**.

After every stamp a **RESEARCH NOTE** tab appears: press [N] or click it for the source and its finding.
Stamps splatter ink; a wrong stamp makes CHIP's glitch face flash on screen, and visitors look worried
when you reject their work. Achievements come with pixel medals on the Evidence Board.

All sound is synthesized in code: layered stamp hits, per-character typewriter voices, a lo-fi title
theme, dark themes for the four desks, and desk ambience (cleanroom air, bench hum, server fans, rain).
The browser version plays pre-rendered copies of the same sounds from `assets/audio/`
(made with `python tools/bake_audio.py`), because live synthesis is too slow in WebAssembly.

## Controls

| Key | Action |
| --- | --- |
| Enter / Space | Continue, take the ticket from the visitor, next ticket once stamped |
| A / Q | Approve / Quarantine (Day 4: Dispatch / Reject) |
| N | Research note for the ticket you just stamped |
| I | 3D X-ray inspection (mouse = lens, click red glows, drag/arrows rotate, wheel/+/- zoom) |
| D | Compare mode: click a spec phrase, then the draft line that contradicts it |
| W | Ask the visitor questions (or click their portrait) |
| X | Ask Dr. Segal for a plain-English hint |
| P | Mini-game: timing diagram (Day 1), Signal Lab (Day 2), grid rebalance (Day 4) |
| G | Day 1: HaVen + OpenRTLSet guardrails. Day 4: grounding check |
| K / S | Day 2: knowledge-graph lookup / ngspice simulation |
| V / F / C | Day 3: VerilogReader coverage / step RTLFixer / CircuitGuard |
| E | Evidence board: one case file per source (CLAIM / RISK / GUARDRAIL) |
| B / H / R | Rulebook / glossary / references (anytime) |
| T | Presenter timer on/off (turns green at 05:00). Shift+T resets it |
| Esc | Pause menu |

## Extras

- **The MASTER FILE**: the full research paper, word for word, in an in-game reader. Open it from the
  References screen ("READ THE FULL PAPER"), from the hidden 14th card on the Evidence Board once all 13 sources
  are verified, or by typing K-I-M on the main menu.
- Supply Closet: bigger X-ray lens, rulebook tabs, hint tokens, coffee for CHIP, a desk plant, and a lab cat (click it).
- 10 achievements, a rank on the final report, and an inspector badge for a perfect clearance.

## Structure

```
main.py              entry point (asyncio, pygbag-ready)
src/config.py        screen size, palette, layout, version
src/data.py          on-screen text: briefings, 16 tickets, rules, evidence, conclusion, 13 APA references
src/paper.py         the full research paper (for the MASTER FILE reader)
src/story.py         opening credits, prologue, endings, end credits, paper reader
src/scenes.py        introduction/background, briefings, clearance report, references, glossary
src/menus.py         main menu, how to play, settings, pause, rulebook, newspaper, recap, ledger, shop, evidence board
src/shifts.py        the four playable desks
src/minigames.py     interrogation, timing diagram, Signal Lab, hints, grid rebalance
src/view3d.py        tiny flat-shaded 3D renderer and the X-ray lens
src/characters.py    the cast and procedural pixel portraits
src/audio.py         synthesized sound effects, talk blips, chiptune music, ambience
assets/audio/        pre-rendered .ogg copies for the web build (tools/bake_audio.py)
src/ui.py            drawing helpers, fallback art, stamps, shutter transition
assets/images/       pixel art (see README_ASSETS.txt and GPT_IMAGE_PROMPTS.md)
```

Every image is optional: if a PNG is missing, the game draws a procedural fallback.

## Accuracy

Research claims on screen match the final paper. Circuit snippets, part names, MW ratings, similarity meters,
and coverage curves are illustrative game props. The newspaper, the fab, and the visitors are fictional;
Dr. Segal appears as herself, with her permission.

Development assisted by Claude (AI).

## License

The source code is MIT-licensed (see `LICENSE`). The research paper text (`src/paper.py`), the pixel art
in `assets/images/`, and Dr. Segal's likeness are **not** covered by that license and remain all rights
reserved. The bundled DejaVu Sans Mono font has its own free license (`assets/fonts/DejaVu-LICENSE.txt`).
