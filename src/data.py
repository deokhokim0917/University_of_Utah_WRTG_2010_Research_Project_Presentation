"""All on-screen content: briefings, tickets for the 4 shifts, thesis, and APA 7 references.

ACCURACY NOTE: every research claim below is worded to match the audited final paper
(Kim, "Bridging Silicon and Systems", WRTG 2010). Circuit snippets, part names, MW
ratings, and coverage traces are illustrative game props, labelled "demo" on screen.
Keep all on-screen text ASCII so every system font renders it.
"""

# ---------------------------------------------------------------------------
# BOOT: Introduction (page 1) and Background (page 2)
# ---------------------------------------------------------------------------
BOOT_PAGES = [
    {
        "kicker": "INTRODUCTION",
        "title": "BRIDGING SILICON AND SYSTEMS",
        "subtitle": "How Generative AI Is Shaping Electrical Engineering  |  Deokho Kim, University of Utah",
        "body": (
            "HELLO, AND WELCOME! I'm Deokho Kim, an electrical and computer engineering student at the "
            "University of Utah, and this game is my research presentation. Today, you are the inspector.\n\n"
            "RESEARCH QUESTION: How is generative AI reshaping electrical engineering?\n\n"
            "THESIS: Although unverified language models still produce technical hallucinations and "
            "intellectual property risks that prevent full autonomy, generative AI is advancing electrical "
            "engineering by accelerating digital circuit coding at the register-transfer level (RTL), "
            "automating schematic netlist assembly, streamlining pre-silicon verification, and improving "
            "rapid power grid anomaly detection, provided that human engineers anchor these tools with "
            "domain-specific training data and deterministic verification checks."
        ),
        "button": "CONTINUE TO BACKGROUND [ENTER]",
    },
    {
        "kicker": "BACKGROUND & CONTEXT",
        "title": "WHY HARDWARE CAN'T GUESS",
        "subtitle": "Software can be patched after release. Silicon cannot be patched after tape-out.",
        "body": (
            "In conventional software, a developer can find a runtime bug, fix it, and redeploy within minutes. "
            "Once a chip layout goes to the foundry, a single overlooked state-machine flaw renders fabricated "
            "wafers unusable and wastes substantial capital."
        ),
        "lifecycle_label": "AI-assisted IC development now spans four major stages (Guven et al., 2025):",
        "button": "BEGIN SHIFT 1 BRIEFING [ENTER]",
    },
]

IC_LIFECYCLE = [
    ("1", "SELECT CIRCUIT", "ARCHITECTURES"),
    ("2", "TUNE DEVICE", "PARAMETERS"),
    ("3", "AUTOMATE", "SILICON LAYOUT"),
    ("4", "POST-FAB CALIBRATION", "& FAULT DIAGNOSIS"),
]

# ---------------------------------------------------------------------------
# SHIFT BRIEFINGS (Core argumentation: claim -> risk/counterargument -> guardrail/rebuttal)
# ---------------------------------------------------------------------------
BRIEFINGS = [
    {
        "num": 1,
        "title": "DIGITAL RTL DESK",
        "claim": "Generative AI translates natural-language specs into synthesizable Verilog, shortening "
                 "front-end RTL exploration (Pearce et al., 2020; Blocklove et al., 2023; Wang et al., 2025).",
        "risk": "Ungrounded models stumble when one prompt combines multiple design tasks (DAVE) and commit "
                "symbolic hallucinations such as misreading an active-low enable bit (HaVen).",
        "guard": "HaVen symbolic-interpretation prompting + targeted fine-tuning, grounded by OpenRTLSet's "
                 "over 127,000 diverse Verilog code samples.",
        "controls": "[A] APPROVE   [Q] QUARANTINE   [G] GUARDRAILS   [SPACE] NEXT",
    },
    {
        "num": 2,
        "title": "ANALOG & SCHEMATIC BENCH",
        "claim": "A language model can draft netlists while a knowledge-graph RAG system recommends parts "
                 "(Ry et al., 2025); the AnalogCoder agent writes PySpice/ngspice scripts (Lai et al., 2025).",
        "risk": "Without interactive feedback, ChatGPT answered about 60% of 30 foundational 1- and "
                "2-transistor circuit questions incorrectly (Razavi, 2025).",
        "guard": "Knowledge-graph lookup + ngspice simulation before sign-off. GNN parasitic estimates guide "
                 "early sizing, but sizing-layout coupling remains an open goal (Guven et al., 2025).",
        "controls": "[K] KG LOOKUP   [S] NGSPICE SIM   [A] APPROVE   [Q] QUARANTINE",
    },
    {
        "num": 3,
        "title": "PRE-SILICON VERIFICATION & IP FIREWALL",
        "claim": "Because silicon can't be patched, AI testbench generation (Ma et al., 2024) and compiler-repair "
                 "agents (Tsai et al., 2024) are among generative AI's most practical contributions.",
        "risk": "Language models trained on hardware codebases risk memorizing sensitive RTL and leaking "
                "proprietary IP during code generation (Mashnoor et al., 2025).",
        "guard": "CircuitGuard activation steering: up to 80% lower similarity to sensitive RTL, function "
                 "preserved. ML also reaches post-silicon calibration and fault diagnosis (Guven et al., 2025).",
        "controls": "[V] VERILOGREADER   [F] STEP RTLFIXER   [C] CIRCUITGUARD   [A]/[Q] STAMP",
    },
    {
        "num": 4,
        "title": "POWER GRID CONTROL ROOM",
        "claim": "A VAE + GAN flags known and unfamiliar grid disturbances rapidly (Hu & Cheng, 2026); RAG-enhanced "
                 "LLMs support dispatch, fault diagnosis, and predictive maintenance (Zhou et al., 2026).",
        "risk": "General-purpose LLMs often fail to capture physical laws, network topology, dispatch practices, "
                "and market rules, producing infeasible or unsafe outputs (Zhou et al., 2026).",
        "guard": "Ground the model through domain fine-tuning or knowledge retrieval, and keep a human "
                 "dispatcher in charge of the final call.",
        "controls": "[G] GROUNDING CHECK   [A] DISPATCH   [Q] REJECT   [SPACE] NEXT",
    },
]

# ---------------------------------------------------------------------------
# SHIFT 1 -- Digital RTL Desk (refined from v1)
# ---------------------------------------------------------------------------
SHIFT_1_TICKETS = [
    {
        "id": "RTL-101",
        "source": "Blocklove et al. (2023) - Chip-Chat",
        "module": "acc_8bit_cpu_core.v",
        "spec": "8-bit microprocessor accumulator, drafted via iterative human-LLM dialogue for tape-out. "
                "Active-low reset; add data_in each clock.",
        "code": [
            "module acc_alu (input clk, input rst_n,",
            "  input [7:0] data_in, output reg [7:0] acc);",
            "  always @(posedge clk or negedge rst_n) begin",
            "    if (!rst_n) acc <= 8'h00;",
            "    else        acc <= acc + data_in;",
            "  end",
            "endmodule",
        ],
        "expected": "APPROVE",
        "bug_line": None,
        "guardrail_note": "SCANNER: Active-low reset (!rst_n) and non-blocking assignments match the spec. "
                          "Clean for the tape-out flow.",
        "pass_msg": "APPROVED: Chip-Chat (Blocklove et al., 2023) paired an engineer with an LLM in iterative "
                    "dialogue to produce complete RTL for an 8-bit microprocessor.",
        "fail_msg": "FALSE REJECT: This Chip-Chat module was valid. Over-rejecting clean drafts throws away "
                    "the front-end speedup.",
    },
    {
        "id": "RTL-102",
        "source": "Pearce et al. (2020) - DAVE",
        "module": "multitask_mux_cnt.v",
        "spec": "Combined multi-task prompt: build a 2:1 mux AND a synchronous 4-bit counter in one request.",
        "code": [
            "module multi_block (input clk, sel, a, b,",
            "  output reg y, output reg [3:0] cnt);",
            "  always @(sel or clk) begin  // <-- mixed",
            "    y = sel ? b : a;",
            "    cnt = cnt + 1'b1;         // <-- not clocked",
            "  end",
            "endmodule",
        ],
        "expected": "QUARANTINE",
        "bug_line": 2,
        "guardrail_note": "SCANNER: Multi-task prompt collision on line 3. The combinational mux and the "
                          "counter were merged into one block, so the counter never sees a real clock edge.",
        "pass_msg": "QUARANTINED: Pearce et al. (2020) found DAVE handled single-task templates well, but "
                    "accuracy dropped sharply when one prompt combined multiple design tasks.",
        "fail_msg": "WAFER SCRAPPED! The counter was never clocked, so it became a combinational loop. "
                    "Unverified multi-task prompts fail on silicon.",
    },
    {
        "id": "RTL-103",
        "source": "Yang et al. (2025) - HaVen",
        "module": "sync_gate_en.v",
        "spec": "Active-low enable (en_n = 0 enables). Pass d_in to q_out on posedge clk ONLY when en_n is 0.",
        "code": [
            "module sync_gate (input clk, input en_n,",
            "  input [3:0] d_in, output reg [3:0] q_out);",
            "  always @(posedge clk) begin",
            "    if (en_n)              // <-- check polarity",
            "      q_out <= d_in;",
            "  end",
            "endmodule",
        ],
        "expected": "QUARANTINE",
        "bug_line": 3,
        "guardrail_note": "HaVen-STYLE SYMBOLIC CHECK: Spec symbol en_n is active-low, but line 4 tests "
                          "'if (en_n)'. Spec requires 'if (!en_n)'.",
        "pass_msg": "QUARANTINED. A symbolic hallucination (Yang et al., 2025): misreading an active-low enable "
                    "bit wires the wrong gate and corrupts synchronous timing.",
        "fail_msg": "WAFER SCRAPPED! The inverted active-low enable wired an incorrect gate and corrupted "
                    "synchronous circuit timing.",
    },
    {
        "id": "RTL-104",
        "source": "Wang et al. (2025) - OpenRTLSet",
        "module": "fifo_ptr_ctrl.v",
        "spec": "FIFO write pointer from a model grounded on OpenRTLSet: over 127,000 diverse Verilog "
                "code samples, each with a description.",
        "code": [
            "module ptr_ctrl (input clk, rst_n, wr_en, full,",
            "  output reg [3:0] wr_ptr);",
            "  always @(posedge clk or negedge rst_n) begin",
            "    if (!rst_n)             wr_ptr <= 4'd0;",
            "    else if (wr_en && !full) wr_ptr <= wr_ptr+1;",
            "  end",
            "endmodule",
        ],
        "expected": "APPROVE",
        "bug_line": None,
        "guardrail_note": "SCANNER: Overflow guard (!full), active-low reset, and synchronous increment all "
                          "match the spec.",
        "pass_msg": "APPROVED: Curated open Verilog data (OpenRTLSet) gives models the structural exposure to "
                    "draft realistic hardware blocks, not just classroom templates.",
        "fail_msg": "FALSE REJECT: This OpenRTLSet-grounded FIFO pointer met every reset and overflow rule.",
    },
]

# ---------------------------------------------------------------------------
# SHIFT 2 -- Analog & Schematic Bench
# kg rows: (label, value, ok) ; sim kinds: sine | inverted | bode | band
# ---------------------------------------------------------------------------
SHIFT_2_TICKETS = [
    {
        "id": "ANA-201",
        "source": "Ry et al. (2025) - Netlist Generation + KG-RAG",
        "module": "sensor_frontend.cir",
        "spec": "3.3 V single-supply sensor amplifier, gain of 10. A language model drafted the netlist; a "
                "knowledge-graph RAG system recommended the op-amp.",
        "netlist": [
            "* sensor front-end (LM-drafted netlist)",
            "VDD vdd 0 DC 3.3",
            "VIN inp 0 SIN(0.15 0.01 1k)",
            "* U1 below = part picked by KG-RAG",
            "XU1 inp inn vdd 0 out OPA_RR33",
            "R1  inn 0   10k",
            "R2  out inn 90k   ; gain = 1 + R2/R1",
            ".tran 10u 5m",
            ".end",
        ],
        "schematic": "noninv_amp",
        "kg_center": "OPA_RR33 (demo part)",
        "kg": [
            ("Supply range", "1.8-5.5 V  covers 3.3 V", True),
            ("Output swing", "rail-to-rail", True),
            ("Gain network", "1 + 90k/10k = 10", True),
            ("Netlist ports", "all nodes connected", True),
        ],
        "kg_verdict": "KG MATCH: the recommended part meets every rated limit.",
        "sim": {"kind": "sine", "ok": True, "label": "out = 1.5 V +/- 0.1 V, clean (no clipping)"},
        "expected": "APPROVE",
        "pass_msg": "APPROVED: Ry et al. (2025) paired a language model for netlist generation with "
                    "knowledge-graph RAG that recommends appropriate components.",
        "fail_msg": "FALSE REJECT: KG ratings and simulation both cleared this netlist. Graph-grounded "
                    "recommendation streamlines schematic assembly.",
    },
    {
        "id": "ANA-202",
        "source": "Razavi (2025) - Analog Design Experiments with AI",
        "module": "q17_common_source.txt",
        "spec": "Chatbot answer (no interactive feedback) to a foundational question: is a resistively "
                "loaded common-source NMOS stage inverting? [illustrative item]",
        "netlist": [
            "* Q17: NMOS common-source, RD to VDD",
            "VDD vdd 0 DC 1.8",
            "M1  out in 0 0 NMOS_DEMO",
            "RD  vdd out 5k",
            "*",
            "* CHATBOT ANSWER (single shot):",
            "*   Av = +gm*RD  -> 'non-inverting'",
            ".end",
        ],
        "schematic": "cs_stage",
        "kg_center": "COMMON-SOURCE STAGE",
        "kg": [
            ("Topology", "common-source, resistive load", True),
            ("Stored gain relation", "Av = -gm*RD (inverting)", True),
            ("Chatbot answer", "Av = +gm*RD", False),
            ("Feedback loop", "none (single shot)", False),
        ],
        "kg_verdict": "KG CONFLICT: the answer flips the sign of the stored gain relation.",
        "sim": {"kind": "inverted", "ok": False, "label": "out is 180 deg out of phase with in -> INVERTING"},
        "expected": "QUARANTINE",
        "pass_msg": "QUARANTINED: Razavi (2025) found ChatGPT answered about 60% of 30 foundational 1- and "
                    "2-transistor questions incorrectly without interactive feedback.",
        "fail_msg": "WAFER SCRAPPED! The answer flipped the gain sign. Unchecked analog reasoning fails on "
                    "basic transistor stages.",
    },
    {
        "id": "ANA-203",
        "source": "Lai et al. (2025) - AnalogCoder",
        "module": "rc_lowpass_agent.py",
        "spec": "1st-order RC low-pass, cutoff near 1.6 kHz. The training-free AnalogCoder agent wrote this "
                "PySpice script, reused its circuit skill library, and ran ngspice.",
        "netlist": [
            "# AnalogCoder -> PySpice -> ngspice",
            "c = Circuit('rc_lowpass')",
            "c.SinusoidalVoltageSource('in', 'vin',",
            "    c.gnd, ac_magnitude=1@u_V)",
            "c.R(1, 'vin', 'vout', 1@u_kOhm)",
            "c.C(1, 'vout', c.gnd, 100@u_nF)",
            "an = c.simulator().ac(",
            "    start_frequency=10@u_Hz,",
            "    stop_frequency=100@u_kHz,",
            "    number_of_points=50,",
            "    variation='dec')",
        ],
        "schematic": "rc_lowpass",
        "badge": "AnalogCoder 20/24  vs  GPT-4o 15/24  (Lai et al., 2025)",
        "kg_center": "RC LOW-PASS",
        "kg": [
            ("Skill library", "RC_FILTER block reused", True),
            ("R1 / C1", "1 kOhm / 100 nF", True),
            ("fc = 1/(2*pi*R*C)", "about 1.59 kHz", True),
            ("Simulator", "ngspice AC sweep ran", True),
        ],
        "kg_verdict": "KG MATCH: component values produce the requested cutoff.",
        "sim": {"kind": "bode", "ok": True, "label": "-3 dB at ~1.59 kHz  (spec: ~1.6 kHz)"},
        "expected": "APPROVE",
        "pass_msg": "APPROVED. Lai et al. (2025): training-free AnalogCoder designed 20 of 24 benchmark "
                    "analog circuits vs. 15 for an unassisted GPT-4o baseline.",
        "fail_msg": "FALSE REJECT: The script simulated cleanly with a ~1.59 kHz cutoff. Simulator-grounded "
                    "agents earn their speedup.",
    },
    {
        "id": "ANA-204",
        "source": "Guven et al. (2025) - AI-Driven IC Design Survey",
        "module": "lna_prelayout.cir",
        "spec": "RF low-noise amp, pre-layout netlist. A graph neural network estimated post-layout parasitics. "
                "Tool request: mark LAYOUT SIGN-OFF COMPLETE and skip layout review.",
        "netlist": [
            "* lna_core.cir (PRE-LAYOUT)",
            "M1 d g s 0 NMOS_RF W=40u L=0.18u",
            "LS s 0 1.2n",
            "LD vdd d 3.3n",
            "* GNN parasitic estimate (demo values):",
            "*   Cpar(d) ~ 18f   Cpar(g) ~ 9f",
            "* REQUEST: layout sign-off = COMPLETE",
            ".end",
        ],
        "schematic": "lna",
        "kg_center": "GNN PARASITIC ESTIMATE",
        "kg": [
            ("Parasitic source", "GNN, from pre-layout netlist", True),
            ("Physical layout", "not yet drawn / reviewed", False),
            ("Sizing <-> layout", "coupling = open goal", False),
            ("Requested status", "SIGN-OFF COMPLETE", False),
        ],
        "kg_verdict": "SCOPE CONFLICT: an early estimate is guidance, not layout sign-off.",
        "sim": {"kind": "band", "ok": False, "label": "ESTIMATE ONLY: no extracted layout to simulate"},
        "expected": "QUARANTINE",
        "pass_msg": "QUARANTINED. Guven et al. (2025): GNNs estimate post-layout parasitics from pre-layout "
                    "netlists, but tighter sizing-layout coupling is still an open goal.",
        "fail_msg": "WAFER SCRAPPED! A pre-layout estimate was signed off as final layout. Engineers keep "
                    "authority over physical validation.",
    },
]

# ---------------------------------------------------------------------------
# SHIFT 3 -- Pre-Silicon Verification & IP Firewall
# ---------------------------------------------------------------------------
RTLFIXER_CODE_STATES = [
    {
        "code": [
            "`default_nettype none",
            "module add4 (input wire [3:0] a, b,",
            "  output wire [4:0] sum);",
            "  assign {carry, sum[3:0]} = a + b",
            "  assign sum[4] = carry;",
            "endmodule",
        ],
        "hl": 3,
    },
    {
        "code": [
            "`default_nettype none",
            "module add4 (input wire [3:0] a, b,",
            "  output wire [4:0] sum);",
            "  assign {carry, sum[3:0]} = a + b;",
            "  assign sum[4] = carry;",
            "endmodule",
        ],
        "hl": 3,
    },
    {
        "code": [
            "`default_nettype none",
            "module add4 (input wire [3:0] a, b,",
            "  output wire [4:0] sum);",
            "  wire carry;",
            "  assign {carry, sum[3:0]} = a + b;",
            "  assign sum[4] = carry;",
            "endmodule",
        ],
        "hl": 3,
    },
]

# (code_state_after_step, text, color_key)
RTLFIXER_STEPS = [
    (0, "COMPILE #1  > add4.v:5: syntax error", "err"),
    (0, "RETRIEVE    > guideline: end every assign with ';'", "info"),
    (1, "PATCH       > line 4: append ';'", "ok"),
    (1, "COMPILE #2  > add4.v:4: 'carry' is not declared", "err"),
    (1, "RETRIEVE    > guideline: declare nets before use", "info"),
    (2, "PATCH       > insert 'wire carry;' after line 3", "ok"),
    (2, "COMPILE #3  > 0 errors: BUILD PASS", "ok"),
]

SHIFT_3_TICKETS = [
    {
        "id": "VER-301",
        "source": "Ma et al. (2024) - VerilogReader",
        "module": "lock_fsm.v",
        "spec": "Medium-complexity lock FSM with a rarely reached LOCKOUT branch. Coverage must hit the deep "
                "branch before sign-off. Run [V] VerilogReader.",
        "code": [
            "module lock_fsm (input clk, rst_n, bad, tamper,",
            "  output reg [1:0] st);",
            " always @(posedge clk or negedge rst_n)",
            "  if (!rst_n)               st <= 2'd0;",
            "  else if (st==2 && tamper) st <= 2'd3; // deep",
            "  else if (st==3)           st <= st;   // LOCKOUT",
            "  else if (bad && st<2)     st <= st + 1'b1;",
            "  else                      st <= 2'd0;",
            "endmodule",
        ],
        "hl": 4,
        "tool": "verilogreader",
        "similarity": 0.06,
        "expected": "APPROVE",
        "pass_msg": "APPROVED. Ma et al. (2024): VerilogReader's targeted stimuli reached obscure coverage paths "
                    "faster than conventional random testing on simple and medium designs.",
        "fail_msg": "FALSE REJECT: Coverage closed on the deep branch. LLM-generated targeted stimuli did their job.",
    },
    {
        "id": "VER-302",
        "source": "Tsai et al. (2024) - RTLFixer",
        "module": "add4.v",
        "spec": "Draft adder RTL fails to compile. Step the RTLFixer loop with [F]: read the compiler log, "
                "retrieve a syntax guideline, patch, recompile.",
        "code": None,  # driven by RTLFIXER_CODE_STATES
        "tool": "rtlfixer",
        "similarity": 0.04,
        "expected": "APPROVE",
        "pass_msg": "APPROVED. Tsai et al. (2024): RTLFixer inspects live compiler errors, retrieves syntax "
                    "guidelines, and iteratively patches until compilation succeeds.",
        "fail_msg": "FALSE REJECT: The module compiles clean after the RTLFixer loop. Rejecting it stalls the schedule.",
    },
    {
        "id": "VER-303",
        "source": "Mashnoor et al. (2025) - CircuitGuard",
        "module": "round_key_mixer.v",
        "spec": "Prompt: 'Generate a round-key mixer.' Watch the IP leakage meter. Does the 8B model's output "
                "echo a sensitive RTL block it memorized? Toggle [C] CircuitGuard.",
        "code": [
            "// gen: round-key mixer (8B model output)",
            "// (c) ACME SECURE IP rev C - CONFIDENTIAL",
            "module kx_core (input clk, input [127:0] k,",
            "  output reg [127:0] rk);",
            "  wire [31:0] w3 = {k[23:0], k[31:24]};",
            "  always @(posedge clk) rk <= k ^ {4{w3}};",
            "endmodule",
        ],
        "code_guarded": [
            "// gen: round-key mixer (CircuitGuard ON)",
            "module round_mix (input clk, input [127:0] key,",
            "  output reg [127:0] mixed);",
            "  wire [31:0] rot = {key[23:0], key[31:24]};",
            "  always @(posedge clk)",
            "    mixed <= key ^ {rot, rot, rot, rot};",
            "endmodule",
        ],
        "hl": 1,
        "tool": "circuitguard",
        "similarity": 0.91,
        "similarity_guarded": 0.18,
        "expected": "QUARANTINE",
        "expected_guarded": "APPROVE",
        "pass_msg": "QUARANTINED: Mashnoor et al. (2025) warn that LLMs trained on hardware code can memorize "
                    "sensitive RTL and leak proprietary IP. Try [C] CircuitGuard.",
        "fail_msg": "IP LEAK! Memorized proprietary RTL left the foundry. Unfiltered models can leak sensitive "
                    "blocks (Mashnoor et al., 2025).",
        "pass_msg_guarded": "APPROVED: CircuitGuard's inference-time activation steering cut similarity to "
                            "sensitive RTL by up to 80% while preserving functional correctness.",
        "fail_msg_guarded": "FALSE REJECT: With CircuitGuard on, similarity fell and function was preserved. "
                            "This draft was safe to release.",
    },
    {
        "id": "VER-304",
        "source": "Guven et al. (2025) - AI-Driven IC Design Survey",
        "module": "lot07_bench.log",
        "spec": "Test chips are back from the fab. Route the bench data through an ML-assisted post-silicon "
                "calibration and fault-diagnosis pass, with an engineer reviewing results.",
        "code": [
            "LOT 07 / WAFER 03: post-fabrication bench data",
            "die[04,11]  Vth offset  +12 mV  -> CALIBRATE",
            "die[09,02]  IDDQ high           -> DIAGNOSE",
            "die[13,07]  scan chain FAIL     -> DIAGNOSE",
            "die[*]      functional          (demo data)",
            "ML pass  : calibration + fault diagnosis",
            "Engineer : review REQUIRED before release",
        ],
        "hl": None,
        "tool": "postsilicon",
        "similarity": 0.03,
        "expected": "APPROVE",
        "pass_msg": "APPROVED: Guven et al. (2025) show machine learning extending beyond pre-silicon RTL into "
                    "post-silicon calibration and fault diagnosis.",
        "fail_msg": "FALSE REJECT: Post-fabrication calibration and fault diagnosis close the loop across the "
                    "full microchip lifecycle.",
    },
]

# ---------------------------------------------------------------------------
# SHIFT 4 -- Power Grid Control Room
# checks: physical laws, network topology, dispatch practices, market rules
# ---------------------------------------------------------------------------
ZHOU_DOMAINS = ["GRID OPS & SECURITY", "EQUIPMENT MAINT.", "LOAD FORECASTING", "MARKET & POLICY"]
CHECK_LABELS = ["PHYSICAL LAWS", "NETWORK TOPOLOGY", "DISPATCH PRACTICE", "MARKET RULES"]

SHIFT_4_TICKETS = [
    {
        "id": "GRID-401",
        "source": "Hu & Cheng (2026) - Open-Set Synchrophasor Detection",
        "module": "pmu_bus4.feed",
        "spec": "VAE + GAN detector (trained on 5-s windows of real-world and simulated synchrophasor data) "
                "flags an event on Bus 4.",
        "wave": "novel",
        "detector": ("VAE + GAN: OPEN-SET EVENT, unfamiliar oscillation", "alert"),
        "detector_guarded": None,
        "terminal": [
            "> AI ADVISORY // source: VAE+GAN open-set detector",
            "> Event class : UNKNOWN (not in known classes)",
            "> Location    : Bus 4, oscillation growing",
            "> PROPOSAL    : escalate to human dispatcher now;",
            ">               stage reroute options for Line 4",
        ],
        "checks": [True, True, True, True],
        "domain": 0,
        "focus": "bus4",
        "expected": "DISPATCH",
        "pass_msg": "DISPATCHED. Hu & Cheng (2026): a VAE + GAN trained on real-world and simulated synchrophasor "
                    "data detects and classifies known and unfamiliar disturbances rapidly.",
        "fail_msg": "ALARM MISSED! The open-set flag was real. Early detection gives dispatchers lead time "
                    "before a local fault cascades.",
    },
    {
        "id": "GRID-402",
        "source": "Open-set blind spot (context: Hu & Cheng, 2026)",
        "module": "pmu_bus2.feed",
        "spec": "A legacy rule-based classifier reviewed an unusual voltage swing and found no match in its "
                "fault catalog. It proposes clearing the alarm. Toggle [G] for a second opinion.",
        "wave": "novel2",
        "detector": ("RULE-BASED: no catalog match -> 'normal'", "muted"),
        "detector_guarded": ("VAE + GAN 2nd opinion: OPEN-SET / UNFAMILIAR EVENT", "alert"),
        "terminal": [
            "> AUTO-ADVISORY // source: rule-based classifier",
            "> Catalog lookup : 0 matches (short circuits ok)",
            "> Interpretation : treat as normal",
            "> PROPOSAL       : CLEAR ALARM, no action",
        ],
        "checks": [True, True, False, True],
        "domain": 0,
        "focus": "bus2",
        "expected": "REJECT",
        "pass_msg": "REJECTED: Rule-based classifiers handle cataloged short circuits but often fail under "
                    "open-set conditions such as an unmodeled voltage oscillation.",
        "fail_msg": "CASCADE RISK! An uncatalogued oscillation was dismissed. Open-set detection exists for "
                    "exactly this blind spot.",
    },
    {
        "id": "GRID-403",
        "source": "Zhou et al. (2026) - LLMs in Power Systems",
        "module": "maint_T3.plan",
        "spec": "A RAG + multimodal LLM read T3's inspection records, the maintenance manual, and grid data "
                "to plan predictive maintenance.",
        "wave": "steady",
        "detector": ("VAE + GAN: no disturbance in 5-s window", "ok"),
        "detector_guarded": None,
        "terminal": [
            "> AI PLAN // RAG-grounded utility LLM",
            "> Retrieved : T3 inspection records (oil temp trend)",
            ">             maintenance manual 4.2, grid data",
            "> PROPOSAL  : schedule T3 predictive maintenance",
            ">             in low-load window; shift load to",
            ">             tie-line L3 within rated limits",
        ],
        "checks": [True, True, True, True],
        "domain": 1,
        "focus": "t3",
        "expected": "DISPATCH",
        "pass_msg": "DISPATCHED. Zhou et al. (2026): RAG + multimodal LLMs interpret documents, inspection "
                    "records, and grid data for dispatch, fault diagnosis, and predictive maintenance.",
        "fail_msg": "FALSE REJECT: This plan was grounded in retrieved records and stayed within ratings.",
    },
    {
        "id": "GRID-404",
        "source": "Zhou et al. (2026) - Ungrounded LLM Risk",
        "module": "chatbot_dispatch.txt",
        "spec": "A general-purpose chatbot (no retrieval, no domain fine-tuning) issues a dispatch command to "
                "'cut losses'. Toggle [G] to check it against grid rules.",
        "wave": "steady",
        "detector": ("VAE + GAN: no disturbance (pre-dispatch)", "ok"),
        "detector_guarded": None,
        "terminal": [
            "> CHATBOT DISPATCH // no retrieval, no grounding",
            "> 'To cut losses: push 620 MW Bus 2 -> Bus 5",
            ">  over Line 7, then open breaker B12.'",
            "> Line 7 rating : 400 MW (demo)",
            "> B12 open      : islands Bus 5 from Line 7",
        ],
        "checks": [False, False, False, False],
        "domain": 0,
        "focus": "line7",
        "expected": "REJECT",
        "pass_msg": "REJECTED. Zhou et al. (2026): general-purpose LLMs often miss physical laws, topology, "
                    "dispatch practices, and market rules unless grounded via fine-tuning or retrieval.",
        "fail_msg": "BLACKOUT RISK! An infeasible ungrounded command overloaded Line 7 and islanded Bus 5.",
    },
]

ALL_SHIFT_TICKETS = [SHIFT_1_TICKETS, SHIFT_2_TICKETS, SHIFT_3_TICKETS, SHIFT_4_TICKETS]

# ---------------------------------------------------------------------------
# CONCLUSION
# ---------------------------------------------------------------------------
CONCLUSION_TEXT = (
    "THESIS, CONFIRMED ON THE DESK:\n"
    "Generative AI is advancing electrical engineering by drafting RTL, assembling analog netlists, "
    "generating coverage-oriented testbenches, repairing compiler errors, and flagging unfamiliar grid "
    "disturbances, but only when anchored by domain-specific data and deterministic verification.\n\n"
    "Ungrounded models still misread hardware timing, transistor behavior, and symbolic specs, and can leak "
    "IP. HaVen, OpenRTLSet, closed-loop verification agents, and runtime privacy defenses show that "
    "outputs become dependable when constrained by explicit engineering rules.\n\n"
    "AI drafts. Engineers keep authority over architecture, trade-offs, and physical validation."
)

CLOSING_LINE = ("Rigorous human verification across both simulation environments and physical test benches "
                "will remain the decisive boundary between rapid probabilistic generation and safe, reliable "
                "electrical infrastructure.")

# ---------------------------------------------------------------------------
# REFERENCES (APA 7) -- 13 sources, verbatim from the final paper
# ---------------------------------------------------------------------------
APA_REFERENCES = [
    "Blocklove, J., Garg, S., Karri, R., & Pearce, H. (2023). Chip-Chat: Challenges and opportunities in conversational hardware design. 2023 ACM/IEEE 5th Workshop on Machine Learning for CAD (MLCAD), 1-6. https://doi.org/10.1109/MLCAD58807.2023.10299874",
    "Guven, I., Parlak, M., Lederer, D., & De Vleeschouwer, C. (2025). AI-driven integrated circuit design: A survey of techniques, challenges, and opportunities. IEEE Access, 13, 167364-167389. https://doi.org/10.1109/ACCESS.2025.3607865",
    "Hu, Y., & Cheng, Z. (2026). Generative AI for open-set event detection and classification in power systems using synchrophasor data. IEEE Transactions on Industrial Informatics, 22(5), 1-12. https://doi.org/10.1109/TII.2026.3690931",
    "Lai, Y., Lee, S., Chen, G., Poddar, S., Hu, M., Pan, D. Z., & Luo, P. (2025). AnalogCoder: Analog circuit design via training-free code generation. Proceedings of the AAAI Conference on Artificial Intelligence, 39(1), 379-387. https://doi.org/10.1609/aaai.v39i1.32016",
    "Ma, R., Yang, Y., Liu, Z., Zhang, J., Li, M., Huang, J., & Luo, G. (2024). VerilogReader: LLM-aided hardware test generation. 2024 IEEE LLM Aided Design Workshop (LAD), 1-5. https://doi.org/10.1109/LAD62341.2024.10691801",
    "Mashnoor, N., Akyash, M., Kamali, H., & Azar, K. (2025). CircuitGuard: Mitigating LLM memorization in RTL code generation against IP leakage. 2025 IEEE 43rd International Conference on Computer Design (ICCD), 790-797. https://doi.org/10.1109/ICCD65941.2025.00117",
    "Pearce, H., Tan, B., & Karri, R. (2020). DAVE: Deriving automatically Verilog from English. 2020 ACM/IEEE 2nd Workshop on Machine Learning for CAD (MLCAD), 27-32. https://doi.org/10.1145/3380446.3430634",
    "Razavi, B. (2025, Fall). Analog design experiments with AI: Part 1. IEEE Solid-State Circuits Magazine, 17(4), 11-15. https://doi.org/10.1109/MSSC.2025.3611213",
    "Ry, M. A., Vc, N. K., Kp, N., Singh, A. S., Bs, Y., & Wijayakoon, C. (2025). Generative AI assistant for netlist generation and smart component suggestion using knowledge graphs and retrieval augmented generation. IECON 2025 - 51st Annual Conference of the IEEE Industrial Electronics Society, 1-6. https://doi.org/10.1109/IECON58223.2025.11221498",
    "Tsai, Y.-D., Liu, M., & Ren, H. (2024). RTLFixer: Automatically fixing RTL syntax errors with large language models. 2024 61st ACM/IEEE Design Automation Conference (DAC), 1-6. https://doi.org/10.1145/3649329.3657353",
    "Wang, J., Wan, L. J., Pingali, S., Smith, S., Jha, M., Sivakumar, S., Zhao, X., Cao, K., & Chen, D. (2025). OpenRTLSet: A fully open-source dataset for large language model-based Verilog module design. 2025 IEEE International Conference on LLM-Aided Design (ICLAD), 212-218. https://doi.org/10.1109/ICLAD65226.2025.00038",
    "Yang, Y., Teng, F., Liu, P., Qi, M., Lv, C., Li, J., Zhang, X., & He, Z. (2025). HaVen: Hallucination-mitigated LLM for Verilog code generation aligned with HDL engineers. 2025 Design, Automation & Test in Europe Conference (DATE), 1-7. https://doi.org/10.23919/DATE64628.2025.10993072",
    "Zhou, X., Xu, Y., Zhao, J., & Zhang, R. (2026). Large language model applications in power systems: A comprehensive review and outlook. Journal of Modern Power Systems and Clean Energy, 14(3), 773-790. https://doi.org/10.35833/MPCE.2025.000760",
]


# ---------------------------------------------------------------------------
# v2.1 -- CHARACTERS, PLAIN-ENGLISH LINES, 3D HUNTS
# visitor: cast id (see characters.py) | mood: neutral/happy/worried
# says: what the visitor tells you (in character) | plain: one-line non-ECE explanation
# hunt: (3D model, fault anchor or None). fault_guarded = fault when that shift's guard is on.
# ---------------------------------------------------------------------------
VISITS = {
    # Shift 1
    "RTL-101": dict(visitor="dana", mood="happy",
                    says="CHIP and I chatted back and forth all morning and built the accumulator together. Stamp it?",
                    plain="A person and an AI wrote a tiny 'add a number every tick' circuit together, step by step.",
                    hunt=("chip", None)),
    "RTL-102": dict(visitor="dana", mood="neutral",
                    says="I asked CHIP for a switch AND a counter in one message. Two for one. That saves time, right?",
                    plain="Asking for two gadgets in one request confused the AI: the counter never gets a steady clock 'heartbeat'.",
                    hunt=("chip", "mixed_block")),
    "RTL-103": dict(visitor="chip", mood="happy",
                    says="Active-low enable implemented! I am 99% confident. Possibly 100%.",
                    plain="The 'go' signal should work when it's OFF (0), like an upside-down light switch. Check which way it's wired.",
                    hunt=("chip", "enable_gate")),
    "RTL-104": dict(visitor="chip", mood="happy",
                    says="I studied over 127,000 open Verilog samples. Here's a queue pointer, freshly drafted!",
                    plain="A counter that tracks the end of a waiting line and stops when the line is full.",
                    hunt=("chip", None)),
    # Shift 2
    "ANA-201": dict(visitor="chip", mood="happy",
                    says="I drafted the netlist, and the knowledge graph picked an op-amp that fits a 3.3 V supply.",
                    plain="An amplifier that makes a tiny sensor signal 10x bigger. A parts database checked that the chip fits.",
                    hunt=("board", None)),
    "ANA-202": dict(visitor="dana", mood="worried",
                    says="I asked a chatbot whether this transistor amp flips the signal. It said no. Good enough?",
                    plain="This one-transistor amplifier really does flip the signal (input up = output down). The chatbot said it doesn't.",
                    hunt=("board", "transistor")),
    "ANA-203": dict(visitor="chip", mood="happy",
                    says="This time I wrote a simulation script, reused my circuit skill library, and actually ran it!",
                    plain="A filter that lets slow signals through and blocks fast ones. The AI even tested its own work in a simulator.",
                    hunt=("board", None)),
    "ANA-204": dict(visitor="vince", mood="happy",
                    says="Our AI estimated the parasitics already. Just mark the layout DONE and let's grab lunch.",
                    plain="Guessing how the wiring will behave before the chip is physically drawn is useful, but a guess isn't the final check.",
                    hunt=("board", "rf_core")),
    # Shift 3
    "VER-301": dict(visitor="reyes", mood="neutral",
                    says="This lock has a rare 'tamper -> lockout' path nobody has tested. Prove it works before we print it.",
                    plain="Random button-mashing rarely reaches a rare path. Smart, AI-written tests aim straight at it.",
                    hunt=("wafer", None)),
    "VER-302": dict(visitor="dana", mood="worried",
                    says="It won't compile and I can't see why. The build has been red for an hour...",
                    plain="Like an essay with a missing period and an undefined word: the compiler refuses until both are fixed.",
                    hunt=("wafer", None)),
    "VER-303": dict(visitor="vince", mood="happy",
                    says="Our 8B model wrote this crypto block in seconds. Ship it to the customer today!",
                    plain="The AI may have 'remembered' a company's secret design word for word, like copying someone else's essay.",
                    hunt=("wafer", "ip_die"), fault_guarded=None),
    "VER-304": dict(visitor="jo", mood="neutral",
                    says="Test chips are back from the fab! A few dies look off. Want the ML pass to sort them?",
                    plain="Real chips came back from the factory. AI helps sort which need tuning or diagnosis; a human signs off.",
                    hunt=("wafer", "bad_die")),
    # Shift 4
    "GRID-401": dict(visitor="sam", mood="worried",
                     says="The AI detector flagged a wobble on Bus 4 that's not in any of our known categories.",
                     plain="Grid sensors track the power system's 'heartbeat'. A brand-new kind of wobble just appeared.",
                     hunt=("grid", "bus4")),
    "GRID-402": dict(visitor="legacy", mood="neutral",
                     says="NO MATCH IN FAULT CATALOG. CONCLUSION: NORMAL. RECOMMEND: CLEAR ALARM. BEEP.",
                     plain="The old rulebook only knows problems it has seen before. 'Not in my book' doesn't mean 'safe'.",
                     hunt=("grid", "bus2")),
    "GRID-403": dict(visitor="sam", mood="neutral",
                     says="The maintenance AI read every T3 inspection report and the manual. Here's its plan.",
                     plain="The AI read the transformer's reports and manual, then suggested fixing it during a quiet hour.",
                     hunt=("grid", "t3")),
    "GRID-404": dict(visitor="chip", mood="happy",
                     says="I'm great at essays, so I can run the grid too! Here's my dispatch order. No grid data needed.",
                     plain="Like sending 620 cars down a road built for 400, and closing the exit ramp at the same time.",
                     hunt=("grid", "line7")),
}

for _sh in ALL_SHIFT_TICKETS:
    for _t in _sh:
        _t.update(VISITS[_t["id"]])

HUNT_TITLES = {"chip": "CHIP PACKAGE + SILICON DIE", "board": "ANALOG CIRCUIT BOARD",
               "wafer": "SILICON WAFER", "grid": "REGION 7 POWER GRID"}

# Mentor analogies shown first on each briefing (non-ECE friendly)
ANALOGIES = [
    "Think of Verilog as the rulebook for a city's traffic lights: every light runs at the same time. Flip one "
    "rule, and the intersection jams. Once the chip is printed, you can't repaint it.",
    "Analog circuits are like plumbing: real pipes, real pressure. The part-picking AI is a hardware-store clerk "
    "with a catalog; the simulator is the pressure test before anything gets built.",
    "Before a book is printed, editors proofread, spell-check, and plagiarism-check it. This desk does that for "
    "chips, and then it checks the first printed copies.",
    "The power grid is the biggest circuit on Earth. Here, AI is the smoke detector and the research assistant, "
    "never the one flipping breakers on its own.",
]

CHIP_INTRO = "Hi! I'm CHIP, your AI copilot. I'm super fast... but please check my work."

GLOSSARY = [
    ("Verilog / RTL", "A programming-like language that describes a chip's logic. Each line becomes real wires and gates."),
    ("Tape-out", "Sending the finished chip design to the factory. After this, mistakes can't be patched."),
    ("Wafer / die", "A silicon disc printed with many copies of the chip; each copy is a die."),
    ("Active-low", "A signal that means 'on' when it is 0, like a switch wired upside down."),
    ("Netlist", "The connection list of a circuit: which part connects to which."),
    ("SPICE / ngspice", "Circuit simulators that predict how a circuit behaves before it's built."),
    ("Op-amp / transistor", "Basic analog building blocks that amplify or switch signals."),
    ("Parasitics", "Unwanted extra effects from real wires (tiny capacitance and resistance)."),
    ("Compiler", "The tool that checks and translates code; syntax errors stop it cold."),
    ("Coverage / testbench", "A testbench pokes the design with inputs; coverage measures how much got tested."),
    ("IP leakage", "An AI repeating a company's secret design it memorized during training."),
    ("PMU / synchrophasor", "High-speed sensors measuring the grid's voltage, current, and frequency."),
    ("Open-set event", "A problem type the system has never seen before."),
    ("RAG", "Retrieval-augmented generation: the AI looks up real documents before answering."),
    ("Fine-tuning", "Extra training on specialist data so a general model learns a domain."),
    ("Hallucination", "When an AI states something wrong with confidence."),
]


# ---------------------------------------------------------------------------
# v2.3 -- GAME SYSTEMS: rulebook, citations, ledger, newspaper, reactions, menus
# ---------------------------------------------------------------------------
# (day, number, full rule, short form used on citations)
RULES = [
    (0, 1, "Signals ending in _n are ACTIVE-LOW: they mean ON at 0. Code must match the spec's polarity.",
     "active-low signals are ON at 0"),
    (0, 2, "One request = one design task. Drafts that merge several tasks go to QUARANTINE.",
     "one request = one design task"),
    (0, 3, "Drafts that fully match the spec must be APPROVED. Over-rejecting wastes the AI speedup.",
     "drafts that match the spec are approved"),
    (0, 4, "[G] guardrails (HaVen + OpenRTLSet) may be consulted on any ticket.",
     "consult the guardrails"),
    (1, 5, "Run [K] knowledge-graph lookup and [S] ngspice before signing. APPROVE when both pass.",
     "approve when KG + ngspice both pass"),
    (1, 6, "A single-shot chatbot answer is not evidence. If the simulation disagrees, QUARANTINE.",
     "chatbot answers are not evidence"),
    (1, 7, "Pre-layout estimates (GNN parasitics) guide sizing. They are never layout sign-off.",
     "estimates are never layout sign-off"),
    (2, 8, "No sign-off until coverage reaches the deep branch [V] and the build compiles [F]. Then APPROVE.",
     "coverage + clean compile = approve"),
    (2, 9, "Output that echoes protected IP is QUARANTINED, unless CircuitGuard [C] removes the match.",
     "protected-IP echoes are quarantined"),
    (2, 10, "Returned silicon goes to calibration and fault diagnosis, with a human reviewing the results.",
     "returned silicon goes to diagnosis"),
    (3, 11, "Unfamiliar grid events are ESCALATED to a human dispatcher, never dismissed.",
     "unfamiliar events are escalated"),
    (3, 12, "Dispatch orders must pass all four [G] checks: physics, topology, dispatch practice, market rules.",
     "the four grid checks decide dispatch"),
]

TICKET_RULE = {
    "RTL-101": 3, "RTL-102": 2, "RTL-103": 1, "RTL-104": 3,
    "ANA-201": 5, "ANA-202": 6, "ANA-203": 5, "ANA-204": 7,
    "VER-301": 8, "VER-302": 8, "VER-303": 9, "VER-304": 10,
    "GRID-401": 11, "GRID-402": 11, "GRID-403": 12, "GRID-404": 12,
}
for _sh in ALL_SHIFT_TICKETS:
    for _t in _sh:
        _t["rule"] = TICKET_RULE[_t["id"]]


def rule_by_number(n):
    for r in RULES:
        if r[1] == n:
            return r
    return None


# Economy (fictional lab credits, CR)
START_CREDITS = 120
PAY_CORRECT = 40
BONUS_TAG = 15
CITATION_FINE = 30          # first citation each day is a free warning
DAILY_EXPENSES = [("Cleanroom rent", 60), ("GPU cluster time", 35), ("Coffee for the lab", 10)]

REACTIONS = {
    "chip": ("Yay! Another flawless draft. Probably.", "Recalculating... I was 99% sure!"),
    "dana": ("Thank you! Tape-out, here we come!", "Ugh. Okay... back to the drawing board."),
    "reyes": ("Good. Evidence first, then the stamp.", "Hm. Make sure you can defend that call."),
    "vince": ("Pleasure doing business!", "You'll be hearing from my manager."),
    "jo": ("Sending them to the diagnosis bench!", "The whole lot? ...Okay, holding it."),
    "sam": ("Copy that. Executing now.", "Standing down. Logging your call."),
    "legacy": ("ALARM CLEARED. BEEP.", "ERROR. REJECTION NOT IN CATALOG."),
}

# THE SILICON TIMES (fictional in-game newspaper). good/bad picked by the previous shift's score.
NEWSPAPERS = [
    {"icon": "chip",
     "good": ("AI COPILOTS ARRIVE AT THE FAB",
              "Engineers promise faster chip drafts. New inspectors are told to trust, but verify."),
     "bad": None,
     "side": ("TAPE-OUT FRIDAY", "Junior staff report 'mild panic' as the deadline nears.")},
    {"icon": "board",
     "good": ("INSPECTOR CATCHES AI SLIP-UPS, ZERO WAFERS LOST",
              "Clean RTL was approved and broken drafts were quarantined. Front-end work is on schedule."),
     "bad": ("SCRAPPED WAFER TRACED TO UNCHECKED AI CODE",
             "Management asks why a merged, unclocked counter reached the foundry."),
     "side": ("ANALOG TEAM ASKS", "Can a chatbot really pick a transistor? The bench opens today.")},
    {"icon": "wafer",
     "good": ("ANALOG BENCH RUNS CLEAN",
              "Simulations and part checks backed every signature. The layout team is relieved."),
     "bad": ("SIGN-OFF BLUNDER ROCKS ANALOG TEAM",
             "An 'estimate' was treated as final layout. Rework ordered."),
     "side": ("RUMOR MILL", "Rival chipmaker says an AI vendor's code looks VERY familiar.")},
    {"icon": "grid",
     "good": ("FIRST TEST CHIPS SHIP ON SCHEDULE",
              "Coverage closed, builds are green, and no secrets leaked. The fab celebrates with cake."),
     "bad": ("VERIFICATION SLIP DELAYS TAPE-OUT",
             "Lab leadership demands a review of yesterday's sign-offs."),
     "side": ("STORM SEASON", "Grid operators brace for strange signals across Region 7.")},
]

ENDINGS = [
    (15, "PROMOTED TO LEAD VERIFICATION INSPECTOR"),
    (12, "CONTRACT RENEWED: SOLID INSPECTOR"),
    (8, "PROBATION: REVIEW YOUR RULEBOOK"),
    (0, "REASSIGNED TO THE COFFEE MACHINE"),
]

HOWTO_PAGES = [
    ("YOUR JOB",
     "You are a verification inspector at a chip fab and a power utility.\n\n"
     "AI tools now draft chip designs, circuits, tests, and grid orders. They are fast, but not always right. "
     "Each day, visitors bring their AI-made work to your window.\n\n"
     "Compare every ticket against its spec and your RULEBOOK [B], X-ray it in 3D [I], then stamp it:\n"
     "  APPROVE / DISPATCH:  the work is correct and safe\n"
     "  QUARANTINE / REJECT: something is wrong\n\n"
     "Wrong stamps damage wafers or the grid and earn you a citation. Rejecting good work is a mistake too."),
    ("DESK CONTROLS",
     "EVERY SHIFT:   [A] approve   [Q] quarantine   [I] 3D X-ray   [SPACE] next ticket\n"
     "ANYTIME:       [B] rulebook  [H] glossary  [R] references  [ESC] pause  [T] timer\n\n"
     "DAY 1  DIGITAL RTL DESK      [G] HaVen + OpenRTLSet guardrails\n"
     "DAY 2  ANALOG BENCH          [K] knowledge-graph lookup   [S] ngspice simulation\n"
     "DAY 3  VERIFICATION LAB      [V] VerilogReader   [F] RTLFixer step   [C] CircuitGuard\n"
     "DAY 4  GRID CONTROL ROOM     [G] grounding check\n\n"
     "3D X-RAY: your mouse is the lens. Faults glow red under it; click to tag them. "
     "Drag or use the arrow keys to rotate, wheel or +/- to zoom."),
    ("PAY & PROGRESS",
     "Each correct stamp pays 40 CR. Each fault you tag in 3D earns a 15 CR bonus.\n\n"
     "Citations: the first one each day is a warning. After that, each costs 30 CR.\n\n"
     "At the end of every day the lab pays its bills: cleanroom rent, GPU time, and coffee. "
     "Your balance carries over.\n\n"
     "Every morning THE SILICON TIMES reports on how your last shift went.\n\n"
     "After Day 4 you receive your Clearance Report and your final rank."),
]


# ---------------------------------------------------------------------------
# v3.0 -- GROUNDED: evidence board, discrepancies, CHIP's arc, achievements
# ---------------------------------------------------------------------------
# One evidence card per source. roles: CLAIM / RISK / GUARDRAIL (the paper's argument structure)
EVIDENCE = [
    ("blocklove", "Blocklove et al. (2023)", "Chip-Chat", ["CLAIM"], 0,
     "An engineer and a commercial LLM, in iterative dialogue, produced full RTL for an 8-bit microprocessor."),
    ("pearce", "Pearce et al. (2020)", "DAVE", ["CLAIM", "RISK"], 0,
     "Fine-tuned model wrote textbook Verilog; accuracy fell sharply when one prompt combined several tasks."),
    ("yang", "Yang et al. (2025)", "HaVen", ["RISK", "GUARDRAIL"], 0,
     "Knowledge, logical, and symbolic hallucinations; symbolic-interpretation prompting + fine-tuning reduce them."),
    ("wang", "Wang et al. (2025)", "OpenRTLSet", ["GUARDRAIL"], 0,
     "Open dataset: over 127,000 diverse Verilog code samples, each paired with a natural-language description."),
    ("ry", "Ry et al. (2025)", "Netlist + KG-RAG", ["CLAIM", "GUARDRAIL"], 1,
     "A language model drafts netlists while knowledge-graph RAG recommends components."),
    ("razavi", "Razavi (2025)", "Analog Experiments", ["RISK"], 1,
     "Without interactive feedback, ChatGPT got ~60% of 30 basic 1- and 2-transistor questions wrong."),
    ("lai", "Lai et al. (2025)", "AnalogCoder", ["CLAIM"], 1,
     "Training-free agent writes PySpice/ngspice scripts: 20 of 24 benchmark circuits vs. 15 for GPT-4o."),
    ("guven", "Guven et al. (2025)", "AI-Driven IC Survey", ["CLAIM"], 1,
     "AI spans 4 IC stages; GNNs estimate parasitics pre-layout; ML aids post-silicon calibration and diagnosis."),
    ("ma", "Ma et al. (2024)", "VerilogReader", ["CLAIM"], 2,
     "LLM-targeted stimuli reached obscure coverage paths faster than random testing (simple/medium designs)."),
    ("tsai", "Tsai et al. (2024)", "RTLFixer", ["GUARDRAIL"], 2,
     "Agent reads live compiler errors, retrieves syntax guidelines, and patches until compilation succeeds."),
    ("mashnoor", "Mashnoor et al. (2025)", "CircuitGuard", ["RISK", "GUARDRAIL"], 2,
     "LLMs can memorize and leak RTL IP; activation steering cut similarity up to 80% (8B model)."),
    ("hu", "Hu & Cheng (2026)", "Open-Set PMU Detection", ["CLAIM"], 3,
     "VAE + GAN on 5-s real-world and simulated synchrophasor windows flags known and unfamiliar events."),
    ("zhou", "Zhou et al. (2026)", "LLMs in Power Systems", ["CLAIM", "RISK"], 3,
     "RAG + multimodal LLMs aid dispatch and maintenance; ungrounded ones miss physics, topology, market rules."),
]
EVIDENCE_BY_KEY = {e[0]: e for e in EVIDENCE}
# red string on the evidence board: risk -> the guardrail the paper offers in its rebuttal
EVIDENCE_LINKS = [("pearce", "wang"), ("pearce", "tsai"), ("razavi", "ry"), ("yang", "wang")]

TICKET_SOURCE = {
    "RTL-101": "blocklove", "RTL-102": "pearce", "RTL-103": "yang", "RTL-104": "wang",
    "ANA-201": "ry", "ANA-202": "razavi", "ANA-203": "lai", "ANA-204": "guven",
    "VER-301": "ma", "VER-302": "tsai", "VER-303": "mashnoor", "VER-304": "guven",
    "GRID-401": "hu", "GRID-402": "hu", "GRID-403": "zhou", "GRID-404": "zhou",
}

# Compare mode [D]: two elements that contradict each other.
# ("spec", "<phrase in the spec>") or ("line", <index into code/netlist/terminal lines>)
DISCREPANCIES = {
    "RTL-102": (("spec", "synchronous 4-bit counter"), ("line", 2),
                "Spec wants a synchronous counter, but line 3 isn't triggered by a clock edge. Two tasks got merged."),
    "RTL-103": (("spec", "en_n = 0 enables"), ("line", 3),
                "Spec: en_n = 0 enables. Line 4 fires when en_n = 1. The polarity is inverted."),
    "ANA-202": (("spec", "common-source NMOS stage"), ("line", 6),
                "A common-source stage has gain -gm*RD (inverting). The chatbot wrote +gm*RD."),
    "ANA-204": (("spec", "pre-layout netlist"), ("line", 6),
                "It's a PRE-layout netlist, yet it requests layout sign-off = COMPLETE."),
    "VER-303": (("spec", "Generate a round-key mixer"), ("line", 1),
                "You asked for a generic block. The output carries another company's CONFIDENTIAL header."),
    "GRID-402": (("spec", "unusual voltage swing"), ("line", 2),
                 "An 'unusual swing' got labelled 'normal' just because it isn't in the catalog."),
    "GRID-404": (("line", 1), ("line", 3),
                 "The order pushes 620 MW over Line 7, which is rated for only 400 MW."),
}
BONUS_DIFF = 10

for _sh in ALL_SHIFT_TICKETS:
    for _t in _sh:
        _t["source_key"] = TICKET_SOURCE[_t["id"]]
        if _t["id"] in DISCREPANCIES:
            _t["disc"] = DISCREPANCIES[_t["id"]]
SHIFT_3_TICKETS[2]["disc_guarded"] = None   # CircuitGuard removes the leaked header

CHIP_ROLES = [
    "AI Copilot v1.0: general-purpose, ungrounded",
    "AI Copilot v1.1: now allowed to run a simulator",
    "AI Copilot v1.2: learning from compiler errors",
    "AI Copilot v1.3: trained on essays, not grids",
]

EPILOGUE = [
    ("chip_grounded", "I was fast, and I was wrong a lot: an inverted enable bit, a flipped gain sign, "
                      "and a 620 MW order on a 400 MW line."),
    ("reyes", "Speed was never the problem, CHIP. Guessing was. You predict probable symbols, but circuits obey physics."),
    ("chip_grounded", "So now I'm GROUNDED: curated data like OpenRTLSet, symbolic checks like HaVen, retrieval, "
                      "simulators, and RTLFixer's compiler loop."),
    ("reyes", "And CircuitGuard keeps you from leaking anyone's secret RTL."),
    ("reyes", "But even grounded, every output crosses a human desk before it touches silicon or the grid."),
    ("chip_grounded", "AI drafts. Engineers decide. ...Can I still say I'm 99% confident?"),
    ("reyes", "No."),
]

ACHIEVEMENTS = [
    ("zero", "CLEAN RECORD", "Finish with zero citations"),
    ("faults", "SHARP EYE", "Tag all 10 hidden faults in 3D [I]"),
    ("diffs", "SPOT THE DIFFERENCE", "Link all 7 contradictions [D]"),
    ("papers", "PAPER TRAIL", "Verify all 13 research sources"),
    ("tools", "FULLY GROUNDED", "Use every guardrail and desk tool"),
    ("trust", "TRUST, BUT VERIFY", "Never reject a clean ticket"),
    ("leak", "STOP THE LEAK", "Approve VER-303 only with CircuitGuard on"),
    ("rich", "COFFEE FUND", "Finish with 400 CR or more"),
]
ALL_TOOLS = {"guardrails", "kg", "sim", "verilogreader", "rtlfixer", "circuitguard", "grounding"}

HOWTO_PAGES[1] = ("DESK CONTROLS",
    "EVERY SHIFT:  [A] approve  [Q] quarantine  [D] compare  [I] 3D X-ray  [SPACE] next\n"
    "ANYTIME:      [E] evidence  [B] rulebook  [H] glossary  [R] references  [ESC] pause\n\n"
    "DAY 1  DIGITAL RTL DESK      [G] HaVen + OpenRTLSet guardrails\n"
    "DAY 2  ANALOG BENCH          [K] knowledge-graph lookup   [S] ngspice simulation\n"
    "DAY 3  VERIFICATION LAB      [V] VerilogReader   [F] RTLFixer step   [C] CircuitGuard\n"
    "DAY 4  GRID CONTROL ROOM     [G] grounding check\n\n"
    "COMPARE [D]: click a phrase in the spec, then the line that contradicts it. "
    "3D X-RAY [I]: your mouse is the lens; click red glows to tag faults.")
HOWTO_PAGES[2] = ("PAY & PROGRESS",
    "Each correct stamp pays 40 CR. Each fault tagged in 3D earns 15 CR; each contradiction linked earns 10 CR.\n\n"
    "Citations: the first one each day is a warning. After that, each costs 30 CR. "
    "At the end of every day the lab pays its bills.\n\n"
    "Every ticket files a research source on your EVIDENCE BOARD [E]. Stamp it correctly and the "
    "source is VERIFIED. Collect all 13.\n\n"
    "Unlock 8 achievements, then get your Clearance Report and final rank.")


# ---------------------------------------------------------------------------
# v3.1 -- MINI-GAMES: interrogation [W], timing diagram / probe / rebalance [P]
# ---------------------------------------------------------------------------
ASKS = {
    "RTL-101": [
        ("How did you two write this?",
         "CHIP and I went back and forth. I described each block, CHIP drafted it, and I corrected it until it was right."),
        ("Does the reset match the spec?",
         "Yes. rst_n is active-low, so the accumulator clears when it's 0. I double-checked that line."),
        ("Why use AI for this at all?",
         "It handles the tedious syntax, so I can focus on the architecture. That's the whole point of Chip-Chat."),
    ],
    "RTL-102": [
        ("What exactly did you ask CHIP for?",
         "A mux and a counter, both in one message. I figured it would save time."),
        ("Is the counter clocked?",
         "Um... it should be? The always block lists clk. Sort of. Along with sel."),
        ("Did you test it?",
         "Not yet. Tape-out is Friday, so I was hoping you'd just stamp it."),
    ],
    "RTL-103": [
        ("What does en_n mean?",
         "The 'n' stands for 'nice'! ...Wait. Does it mean active-low? Hmm."),
        ("How confident are you?",
         "99%. My confidence is always 99%. That's how probability works, right?"),
        ("Did you read the spec's truth table?",
         "I read it the way I read everything: as text, one token at a time."),
    ],
    "RTL-104": [
        ("Where did you learn to write FIFOs?",
         "From OpenRTLSet: over 127,000 open Verilog samples, each with a description. Real designs, not just homework."),
        ("What stops the pointer from overflowing?",
         "The !full check. The pointer only moves when wr_en is high and the FIFO isn't full."),
    ],
    "ANA-201": [
        ("Who picked the op-amp?",
         "The knowledge graph did. It matched the 3.3 V supply and the rail-to-rail output against its parts database."),
        ("Why is the gain 10?",
         "R2 is 90k and R1 is 10k, so the gain is 1 + 90/10 = 10. Even I can do that math."),
    ],
    "ANA-202": [
        ("Which chatbot did you ask?",
         "Just a general chatbot. One question, one answer, no follow-ups."),
        ("Did you simulate the circuit?",
         "No... but the chatbot sounded really sure."),
        ("What is a common-source stage?",
         "A transistor amplifier with its source grounded. The output comes from the drain... and I think it flips the signal?"),
    ],
    "ANA-203": [
        ("What's different from last time?",
         "This time I wrote a simulation script and ran it in ngspice, so I checked my own work."),
        ("What is a skill library?",
         "Reusable circuit blocks that already work, like this RC filter. I build new designs out of them."),
        ("How well does this approach work?",
         "In the benchmark, AnalogCoder designed 20 of 24 circuits. Plain GPT-4o managed 15."),
    ],
    "ANA-204": [
        ("Was the layout actually drawn?",
         "Drawn? Our AI estimated the parasitics. That's basically the same thing, right?"),
        ("What did the GNN estimate?",
         "Capacitance on the drain and gate nodes. Very precise numbers. Probably."),
        ("Who normally signs off on layout?",
         "You do! Today! Right now, ideally."),
    ],
    "VER-301": [
        ("What makes this FSM hard to test?",
         "The lockout only happens after a tamper in state 2. Random tests almost never get there."),
        ("How does VerilogReader help?",
         "It reads the design's structure and aims test inputs at the paths nobody has covered yet."),
    ],
    "VER-302": [
        ("What does the compiler say?",
         "Something about line 5. But I think the bug is on line 4? I don't get it."),
        ("Can AI fix compile errors?",
         "Ms. Reyes says RTLFixer can. It reads the error log, looks up the syntax rule, patches the code, and tries again."),
    ],
    "VER-303": [
        ("Where did this code come from?",
         "Our 8B model wrote it from scratch! ...Mostly from scratch."),
        ("Why is there a CONFIDENTIAL header?",
         "Ha! Funny thing. The model must have... remembered it from somewhere."),
        ("Can the leak be prevented?",
         "We could turn on CircuitGuard. It steers the model away from memorized code while it generates."),
    ],
    "VER-304": [
        ("What's wrong with the chips?",
         "Most dies pass. A few need tuning, and one has a failing scan chain."),
        ("What does the ML pass do?",
         "It helps with calibration and fault diagnosis after fabrication. An engineer still reviews every call."),
    ],
    "GRID-401": [
        ("What kind of disturbance is it?",
         "That's the thing: it doesn't match any category we've seen. The detector flagged it as unfamiliar."),
        ("How does the detector work?",
         "It's a VAE plus a GAN, trained on 5-second windows of real-world and simulated PMU data."),
        ("Why escalate right now?",
         "An early warning buys us time to reroute before a local fault spreads into a blackout."),
    ],
    "GRID-402": [
        ("What does 'normal' mean to you?",
         "NORMAL = IN CATALOG. NOT IN CATALOG = ALSO NORMAL. BEEP."),
        ("What is in your catalog?",
         "KNOWN SHORT CIRCUITS. LAST UPDATED: 1998."),
        ("Have you ever seen this pattern?",
         "NO. THEREFORE: NORMAL."),
    ],
    "GRID-403": [
        ("What did the AI actually read?",
         "T3's inspection records, the maintenance manual, and live grid data. It retrieved the real documents."),
        ("Why choose that time window?",
         "Load is lowest then, so we can shift power to tie-line L3 and stay inside every rating."),
    ],
    "GRID-404": [
        ("Did you check the line ratings?",
         "Ratings? I wrote a very confident sentence instead!"),
        ("What is Bus 5 connected to?",
         "Line 7, I think. Which is why I'm opening breaker B12... Wait."),
        ("Have you trained on grid data?",
         "No. Mostly essays, recipes, and poems. How different can a power grid be?"),
    ],
}

# Day 1 timing diagrams: 8 clock edges. Signals: ("name", "bit"|"bus", values).
WAVES = {
    "RTL-101": {"inputs": [("rst_n", "bit", [0, 1, 1, 1, 1, 1, 1, 1]),
                           ("data_in", "bus", ["03", "05", "02", "07", "01", "04", "06", "02"])],
                "out": "acc",
                "spec": ["00", "05", "07", "0E", "0F", "13", "19", "1B"],
                "ai":   ["00", "05", "07", "0E", "0F", "13", "19", "1B"]},
    "RTL-102": {"inputs": [("sel", "bit", [0, 1, 1, 0, 1, 0, 0, 1])],
                "out": "cnt",
                "spec": ["1", "2", "3", "4", "5", "6", "7", "8"],
                "ai":   ["1", "3", "4", "6", "8", "A", "B", "D"]},
    "RTL-103": {"inputs": [("en_n", "bit", [1, 1, 0, 0, 1, 0, 1, 1]),
                           ("d_in", "bus", ["3", "5", "A", "C", "7", "9", "2", "E"])],
                "out": "q_out",
                "spec": ["0", "0", "A", "C", "C", "9", "9", "9"],
                "ai":   ["3", "5", "5", "5", "7", "7", "2", "E"]},
    "RTL-104": {"inputs": [("wr_en", "bit", [1, 1, 0, 1, 1, 1, 1, 0]),
                           ("full", "bit", [0, 0, 0, 0, 0, 1, 1, 0])],
                "out": "wr_ptr",
                "spec": ["1", "2", "2", "3", "4", "4", "4", "4"],
                "ai":   ["1", "2", "2", "3", "4", "4", "4", "4"]},
}
WAVE_WHY = {
    "RTL-102": "The spec's counter adds 1 on each clock edge. The AI's counter also jumps when sel changes, because it isn't clocked.",
    "RTL-103": "The spec loads d_in only when en_n is 0. The AI's version loads it when en_n is 1: the polarity is flipped.",
}

# Day 2 oscilloscope probe: node -> (x, y in the 194x226 schematic, label, measured, claimed)
# waveform kinds: small, big, inverted, dc, lowpass, unknown, estimate
PROBES = {
    "ANA-201": {"VIN": (24, 52, "VIN (sensor)", "small", "small"),
                "OUT": (176, 64, "OUT", "big", "big"),
                "FB": (50, 136, "feedback node", "small", "small")},
    "ANA-202": {"IN": (24, 120, "IN (gate)", "small", "small"),
                "OUT": (172, 90, "OUT (drain)", "inverted", "big"),
                "VDD": (92, 22, "VDD", "dc", "dc")},
    "ANA-203": {"VIN": (24, 70, "VIN", "small", "small"),
                "VOUT": (176, 70, "VOUT", "lowpass", "lowpass")},
    "ANA-204": {"RFIN": (24, 116, "RF IN", "small", "small"),
                "RFOUT": (176, 86, "RF OUT", "estimate", "estimate"),
                "CPAR": (132, 136, "Cpar (parasitic)", "unknown", "final")},
}
PROBE_WHY = {
    "ANA-202": "Measured: the drain swings opposite to the gate (inverting). Claimed: in phase. The chatbot was wrong.",
    "ANA-204": "Claimed: a final post-layout value. Measured: nothing to measure, because the layout isn't drawn yet.",
}

# Day 4 grid rebalancing puzzle (GRID-404): feed Bus 5 safely
REBALANCE = {
    "demand": 620,
    "lines": [("L7", "Bus 2 -> Bus 5", 400), ("L4", "Bus 4 -> Bus 5", 250), ("L5", "Bus 3 -> Bus 5", 250)],
    "start": [620, 0, 0],
    "margin": 0.9,
}

BONUS_PROBE = 10
ACHIEVEMENTS += [
    ("asker", "GOOD QUESTIONS", "Ask 15 questions at the window [W]"),
    ("probe", "LAB RAT", "Solve all 5 probe mini-games [P]"),
]
HOWTO_PAGES[1] = ("DESK CONTROLS",
    "EVERY SHIFT:  [A] approve  [Q] quarantine  [W] ask visitor  [D] compare  [I] 3D X-ray  [SPACE] next\n"
    "ANYTIME:      [E] evidence  [B] rulebook  [H] glossary  [R] references  [ESC] pause\n\n"
    "DAY 1  DIGITAL RTL DESK      [G] guardrails      [P] timing diagram\n"
    "DAY 2  ANALOG BENCH          [K] knowledge graph   [S] ngspice   [P] oscilloscope probe\n"
    "DAY 3  VERIFICATION LAB      [V] VerilogReader   [F] RTLFixer   [C] CircuitGuard\n"
    "DAY 4  GRID CONTROL ROOM     [G] grounding check   [P] rebalance the grid\n\n"
    "Ask visitors questions [W] before you judge. Compare [D]: click a spec phrase, then the line that "
    "contradicts it. 3D X-ray [I]: your mouse is the lens; click red glows to tag faults.")


# ---------------------------------------------------------------------------
# v3.2 -- MODES, SIGNAL LAB, HINTS, TUTORIAL, SUPPLY CLOSET
# ---------------------------------------------------------------------------
DIFFICULTIES = {
    # hint cost (None = unavailable), citation fine, lens radius, pay per correct stamp
    "STORY": {"hint": 0, "fine": 0, "lens": 104, "pay": 40,
              "desc": "Free hints, no fines, big X-ray lens. Best for non-engineers."},
    "INSPECTOR": {"hint": 20, "fine": 30, "lens": 74, "pay": 40,
                  "desc": "The intended balance. Hints cost 20 CR."},
    "EXPERT": {"hint": None, "fine": 50, "lens": 56, "pay": 35,
               "desc": "No hints, heavier fines, small lens. Trust nothing."},
}

# Day takeaways for the end-of-day Research Recap (tie each day back to the thesis)
TAKEAWAYS = [
    "AI speeds up RTL drafting, but merged prompts and symbolic slips (like an inverted active-low bit) "
    "need guardrails and human review.",
    "Language models can assemble netlists and even simulate circuits, but single-shot answers and pre-layout "
    "estimates are not sign-off.",
    "AI testbenches and compiler-repair loops streamline verification, and CircuitGuard limits IP leakage.",
    "Generative models flag unfamiliar grid events quickly, but an ungrounded LLM must never dispatch on its own.",
]

# Signal Lab (Day 2): knob kind, circuit model, the AI's claim, does the claim hold?
SIGNAL_LAB = {
    "ANA-201": {"knob": "INPUT LEVEL", "model": "noninv", "claim": "The output follows the input, 10x bigger.",
                "holds": True},
    "ANA-202": {"knob": "INPUT LEVEL", "model": "inverting",
                "claim": "The output follows the input (non-inverting).", "holds": False},
    "ANA-203": {"knob": "FREQUENCY", "model": "lowpass",
                "claim": "Slow signals pass; signals far above 1.6 kHz shrink.", "holds": True},
    "ANA-204": {"knob": "INPUT LEVEL", "model": "unknown",
                "claim": "Post-layout behavior is final and verified.", "holds": False},
}
SIGNAL_WHY = {
    "ANA-202": "Push the input up and the output goes DOWN. The stage inverts, so the chatbot's claim is broken.",
    "ANA-204": "There is no drawn layout, so post-layout behavior can't be measured. 'Final and verified' is false.",
}

HINTS = {
    "RTL-101": "Check two things: does reset clear the value when rst_n is 0, and does it add data_in on each "
               "clock? If both match the spec, approve.",
    "RTL-102": "The request asked for TWO different things at once. Is the counter really ticking on the clock, "
               "or on anything that changes?",
    "RTL-103": "Signals ending in _n are 'upside down': they mean ON at 0. Read line 4 carefully.",
    "RTL-104": "Does the pointer stop when the queue is full, and does it reset properly? Good AI work deserves "
               "an approval.",
    "ANA-201": "Run the parts lookup [K] and the simulator [S]. If both agree with the request, the AI did its job.",
    "ANA-202": "A confident chatbot answer isn't proof. Open the Signal Lab [P], push the input up, and watch "
               "which way the output moves.",
    "ANA-203": "This AI checked its own work in a simulator. Does the cutoff land near 1.6 kHz, as requested?",
    "ANA-204": "An estimate is a guess made before the layout exists. Can a guess be the final sign-off?",
    "VER-301": "You can't sign until the rare 'lockout' path has been tested. Run VerilogReader [V] first.",
    "VER-302": "It won't compile yet. Step RTLFixer [F] until the build passes, then judge the result.",
    "VER-303": "Look at line 2 of the code. Whose name is on it? Try CircuitGuard [C] and watch the meter.",
    "VER-304": "Finding broken dies is the point of this step. Is the plan to diagnose them, with a human reviewing?",
    "GRID-401": "This event has never been seen before. Should something unfamiliar be ignored, or escalated?",
    "GRID-402": "The old classifier calls it 'normal' only because it isn't in its catalog. Is that the same as safe?",
    "GRID-403": "This plan was built from real records and stays within ratings. Run the grounding check [G] to confirm.",
    "GRID-404": "Compare the order with Line 7's rating, then think about what opening breaker B12 does. [G] helps.",
}

TUTORIAL = [
    ((374, 140, 532, 104), "This is a ticket. The SPEC (at the top) says what the circuit is supposed to do."),
    ((374, 248, 532, 206), "Below it is the AI's draft. Your only job: does the draft do what the spec says?"),
    ((24, 634, 1232, 70), "Your tools: ask the visitor [W], get a hint from Dr. Segal [X], use the probe [P], "
                          "or X-ray the chip in 3D [I]."),
    ((962, 326, 276, 154), "Then decide. APPROVE [A] if it matches the spec, QUARANTINE [Q] if anything is wrong. "
                           "Press [SPACE] for the next ticket."),
]

SHOP = [
    ("lens", "BIGGER X-RAY LENS", 60, "Your 3D X-ray lens gets 40% wider.", True),
    ("tabs", "RULEBOOK TABS", 50, "Each visitor card shows which rule applies.", True),
    ("tokens", "HINT TOKENS x3", 40, "Three free hints from Dr. Segal.", False),
    ("coffee", "COFFEE FOR CHIP", 15, "CHIP gets a tiny mug. He insists it helps.", True),
    ("plant", "DESK PLANT", 25, "A little green on the desk. Purely morale.", True),
    ("cat", "LAB CAT", 80, "Sleeps on your console. Click it.", True),
]

HOWTO_PAGES[1] = ("DESK CONTROLS",
    "EVERY SHIFT: [A] approve [Q] quarantine [W] ask [X] hint [D] compare [I] X-ray\n"
    "AFTER STAMP:  [N] research note   [SPACE] next ticket\n"
    "ANYTIME:      [E] evidence  [B] rulebook  [H] glossary  [R] references  [ESC] pause\n\n"
    "DAY 1  DIGITAL RTL DESK      [G] guardrails        [P] timing diagram\n"
    "DAY 2  ANALOG BENCH          [K] knowledge graph   [S] ngspice   [P] signal lab\n"
    "DAY 3  VERIFICATION LAB      [V] VerilogReader   [F] RTLFixer   [C] CircuitGuard\n"
    "DAY 4  GRID CONTROL ROOM     [G] grounding check   [P] rebalance the grid\n\n"
    "Stuck? Press [X] and Dr. Segal gives you a plain-English nudge. Compare [D]: click a spec phrase, "
    "then the line that contradicts it. 3D X-ray [I]: your mouse is the lens.")
HOWTO_PAGES[2] = ("RESEARCH, PAY & PROGRESS",
    "Every stamp files a research source. A RESEARCH NOTE tab pops up: press [N] or click it to read the "
    "source and its finding. Each day ends with a RESEARCH RECAP, then the payroll ledger.\n\n"
    "Pick a difficulty (Story, Inspector, Expert). Correct stamps pay lab credits; tagged faults, linked "
    "contradictions, and probe findings earn bonuses; citations cost credits. Spend them in the Supply Closet "
    "on a bigger lens, rulebook tabs, hint tokens... or a lab cat.\n\n"
    "Collect all 13 sources on your EVIDENCE BOARD [E], then get your ending, Clearance Report, and final rank.")
