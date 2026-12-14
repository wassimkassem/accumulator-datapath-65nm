<h1 align="center">8-Bit Accumulator Datapath Core in 65 nm CMOS</h1>

<p align="center">
  <b>Full-custom design, from transistor sizing to a DRC/LVS-clean layout verified at 1.25 GHz from extracted parasitics</b><br>
  Wassim Kassem and Songhang Li &nbsp;·&nbsp; Graduate Digital VLSI Circuits design project, Fall 2026
</p>

<p align="center">
  <img src="https://img.shields.io/badge/process-TSMC%2065%20nm-1f4e9c" alt="process">
  <img src="https://img.shields.io/badge/transistors-2%2C128-2a7f3f" alt="transistors">
  <img src="https://img.shields.io/badge/DRC-0%20violations-2a7f3f" alt="DRC">
  <img src="https://img.shields.io/badge/LVS-correct-2a7f3f" alt="LVS">
  <img src="https://img.shields.io/badge/f__max-1.25%20GHz%20(extracted)-b22222" alt="fmax">
  <img src="https://img.shields.io/badge/power-0.74%20mW%20%40%20250%20MHz-c46a00" alt="power">
</p>

<p align="center">
  <img src="docs/img/core_layout.png" width="640" alt="Layout of the complete core">
</p>
<p align="center"><i>The complete core, 128.8 × 187.4 µm, rendered from the final GDS.</i></p>

## What this is

A small accumulator machine built bottom-up over four project parts: an adder/subtractor, a logarithmic shifter, an SRAM, and finally the latches, multiplexer, bus driver, PLA instruction decoder and clocking that turn them into a working core. Everything is custom: sized schematics, hand-planned bit-slice layout, and a scripted assembly and verification flow for the top level.

The core executes eight instructions under a two-phase non-overlapping clock:

| Opcode | Instruction | Action |
|:---:|:---|:---|
| 000 | NOP | none |
| 001 | LOAD *i* | Mem[*i*] ← bus |
| 010 | STORE *i* | bus ← Mem[*i*] |
| 011 | GET *i* | Acc ← Mem[*i*] |
| 100 | PUT *i* | Mem[*i*] ← Acc |
| 101 | ADD *i* | Acc ← Acc + Mem[*i*] |
| 110 | SUB *i* | Acc ← Acc − Mem[*i*] |
| 111 | SHIFT *i* | Acc ← Acc << *i* |

## Results at a glance

All numbers are from Spectre on the netlist extracted from the final layout (capacitance-only parasitics, typical corner, 1.2 V, 27 °C).

| | |
|:---|:---|
| Technology | TSMC 65 nm, 1.2 V, metal 1 to 4 used |
| Size | 128.8 × 187.4 µm, 2,128 transistors |
| Physical verification | Calibre DRC: 0 real violations · LVS: correct (864 nets, 2,128 devices) |
| Extraction | Calibre xRC, 6,019 parasitic capacitors, 0.89 pF |
| Functional verification | 35-instruction program, all 8 opcodes, matches a behavioural model in every cycle |
| Maximum clock | 1.25 GHz (0.8 ns); the limit is the memory read inside the φ1 window |
| Critical path | 513 ps: memory read → bus latch → subtractor → multiplexer |
| Average power | 0.74 mW at 250 MHz · 2.49 mW at 1.25 GHz |
| Worst-case cycle | ADD 7F + 01: 1.02 mW at 250 MHz |

> **Model note.** The kit has no Spectre models for the foundry SRAM bit-cell devices, so the 384 cell transistors were simulated with logic-device models at 1.5× width (cell ratios preserved). Memory read current is optimistic by up to that factor, so 1.25 GHz is an upper bound. Details are in the final report.

## Architecture

<p align="center"><img src="docs/img/arch.png" width="560" alt="Architecture"></p>

The accumulator is a master/slave latch pair (ACC2 on φ2, ACC1 on φ1) with the shifter inside the loop: with a shift amount of zero the shifter is transparent, so holding the accumulator needs no extra multiplexer input. A third latch captures the bus as the adder's second operand. A pseudo-NMOS PLA decodes the instruction; the signals that steer the datapath are held by a φ1 control latch so the next instruction can be decoded while the current result is captured.

## The four parts

| Part | Block | Highlights | Report |
|:---:|:---|:---|:---:|
| I | [8-bit adder/subtractor](part1_adder) | 28T mirror adder + XOR per bit, ripple carry, overflow detect · 332 transistors · 266.9 ps worst case | [PDF](docs/part1_adder_report.pdf) |
| II | [8-bit logarithmic shifter](part2_shifter) | 3 stages (4, 2, 1) from one 12T multiplexer cell used 24 times · 288 transistors | [PDF](docs/part2_shifter_report.pdf) |
| III | [8 × 8-bit SRAM](part3_memory) | TSMC 6T cell, 4 × 16 array, precharge in φ2, single-ended sensing · 120 ps read | [PDF](docs/part3_memory_report.pdf) |
| IV | [Core integration](part4_core) | latches, 3:1 mux, tristate bus, PLA, clocks, floorplan, routing, extraction, at-speed verification | [PDF](docs/final_core_report.pdf) |

## Circuits added for the core

<table>
<tr>
<td align="center"><img src="docs/img/sch_latch.png" width="380"><br><sub>Gated-feedback pass-gate latch</sub></td>
<td align="center"><img src="docs/img/sch_mux3.png" width="380"><br><sub>3:1 pass-transistor multiplexer with keeper</sub></td>
</tr>
<tr>
<td align="center"><img src="docs/img/sch_tdrv.png" width="380"><br><sub>Tristate bus driver</sub></td>
<td align="center"><img src="docs/img/sch_ckbuf.png" width="380"><br><sub>Clock and enable buffer</sub></td>
</tr>
</table>

<p align="center"><img src="docs/img/sch_pla.png" width="760" alt="PLA personality"></p>
<p align="center"><i>Instruction decoder: a NOR-NOR pseudo-NMOS PLA, 11 product terms and 13 outputs after Espresso minimization with don't-cares.</i></p>

## Layout

<p align="center"><img src="docs/img/new_cells_layout.png" width="700" alt="New cells"></p>
<p align="center"><i>Bit-slices of the new cells (latch, multiplexer, tristate driver, clock buffer), each 9.79 × 10.895 µm.</i></p>

<p align="center"><img src="docs/img/lay_route.png" width="760" alt="Routing"></p>
<p align="center"><i>Routing between rows: horizontal metal-2 tracks in the channels, vertical metal-3 feedthroughs. The eight tracks in the channel are the bus.</i></p>

The top level was not drawn by hand. A Python flow reads the verified GDS of every block, finds pins from their labels, places the rows, routes on a fixed plan (metal 2 horizontal, metal 3 vertical, metal 4 over the adder) and checks every added shape against all existing metal for spacing. A second script proves connectivity over metals 1 to 4 before Calibre is ever run. The first Calibre LVS run on the assembled core came back correct.

```mermaid
flowchart LR
  A[Cell generator<br>layout + netlist from one description] --> B[Calibre DRC / LVS<br>per cell and per row]
  B --> C[Placement and routing<br>with built-in spacing checker]
  C --> D[Connectivity check<br>metal 1 to 4, opens and shorts]
  D --> E[Calibre DRC / LVS<br>full core]
  E --> F[Calibre xRC<br>C-only extraction]
  F --> G[Spectre on extracted netlist<br>checked against behavioural model]
```

## Verification from the extracted layout

<p align="center"><img src="docs/img/sim_functional_4ns.png" width="860" alt="Functional simulation"></p>
<p align="center"><i>The full 35-instruction program at a 4 ns period. Values printed above the traces are what the checker reads.</i></p>

<p align="center"><img src="docs/img/sim_atspeed_0p8ns.png" width="860" alt="At-speed simulation"></p>
<p align="center"><i>The same program at 0.8 ns (1.25 GHz), cycles 9 to 23.</i></p>

<table>
<tr>
<td align="center"><img src="docs/img/crit.png" width="400"><br><sub>Critical path: stage completion times in the slowest cycle</sub></td>
<td align="center"><img src="docs/img/power.png" width="460"><br><sub>Power against frequency and per instruction</sub></td>
</tr>
</table>

| Period | Frequency | Result | Average power |
|:---:|:---:|:---:|:---:|
| 4.0 ns | 250 MHz | pass | 0.74 mW |
| 2.0 ns | 500 MHz | pass | 1.17 mW |
| 1.0 ns | 1.00 GHz | pass | 2.05 mW |
| 0.8 ns | 1.25 GHz | pass | 2.49 mW |
| 0.7 ns | 1.43 GHz | fail (STORE read-out only; accumulator still correct) | 2.81 mW |

Power is linear in frequency: 0.29 mW static (the pseudo-NMOS PLA) plus 1.76 µW/MHz.

## Repository map

```
docs/                 the four reports (PDF) and the images used on this page
part1_adder/          adder/subtractor: GDS, schematics, layouts, simulations, delay table
part2_shifter/        logarithmic shifter: GDS, schematics, layouts, simulations, report source
part3_memory/         SRAM: GDS, schematics, stick and tiling diagrams, layouts, simulation data, report source
part4_core/
  layout/             core.gds (final stream-out) and core.cdl (LVS source netlist)
  cells/              GDS and netlists of the new cells and rows, PLA Espresso input and output
  layout_gen/         cell generator, placement, router, connectivity checker, GDS builder, batch scripts
  verification/       Calibre DRC summary and LVS report
  extraction/         capacitance-only extracted netlist
  sim/                test bench generator, program and behavioural model, checker, results, waveform data
  report_src/         LaTeX source and figure scripts of the final report
```

## Reproducing

The flow needs the TSMC 65 nm kit, Calibre and Spectre, none of which are distributed here. With access to them:

```bash
export TSMC65_INST_DIR=<PDK install directory>
export LAYERMAP65=<GDS layer map of the kit>
export SPECTRE_MODEL65=<Spectre model file of the kit>

cd part4_core/layout_gen
python3 laygen.py            # new cells: layout scripts and LVS netlists
python3 route.py             # place and route the core, print spacing conflicts (expect 0)
python3 verify.py            # metal connectivity check (expect 0 problems)
python3 build.py             # write core.gds and core.cdl
./runcore.sh                 # Calibre DRC and LVS
./runsim.sh                  # extraction and all Spectre runs, checked against the model
```

The scripts were written for one specific lab setup (working directory, rule-deck links, cell libraries), so expect to adjust paths. Without the tools, everything needed to inspect the design is here: open `part4_core/layout/core.gds` in [KLayout](https://www.klayout.de), read the netlists, or replot the waveforms from `part4_core/sim/results/`.

## What is not included

Files that belong to the foundry kit are deliberately left out: device models, DRC/LVS/extraction rule decks, technology files and the layer map. Cadence library directories and raw simulation databases are also omitted; the GDS files, netlists, result tables and waveform data carry the same information.

## Authors

**Wassim Kassem** and **Songhang Li**.
Songhang led the adder (Part I) and the memory (Part III); Wassim led the shifter (Part II) and the core integration, extraction and verification (Part IV).
