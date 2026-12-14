# Part IV: Core Integration

The final part adds the storage, steering and control circuits and assembles the complete accumulator core, then verifies it from the extracted layout.

**Report:** [final_core_report.pdf](../docs/final_core_report.pdf)

## Added circuits

| Circuit | Design |
|:---|:---|
| Latch (×32) | Gated-feedback complementary pass-gate latch, 10 transistors. D to Q 24.5 ps. |
| 3:1 multiplexer | Three nMOS pass devices with decoded selects, weak pMOS keeper, two inverters. |
| Tristate bus driver | NAND/NOR pre-driver, single 2.4 µm / 1.2 µm output devices. |
| Instruction decoder | Static pseudo-NMOS NOR-NOR PLA, 6 inputs, 13 outputs, 11 product terms (Espresso with don't-cares). Shift bypass folded into the PLA. |
| Control latch | One more latch row on φ1 for the multiplexer selects, `subtract` and the shift amount. |
| Clock buffers | Two-inverter buffer giving true and complement, used for φ1, φ2 and the bus-driver enable. |

## Floorplan

Rows on the common 9.79 µm bit pitch, bit 7 on the left, bottom to top: PLA, clock and enable buffers, control latch, shifter, ACC1, ACC2, tristate driver, bus latch, multiplexer, adder. The memory sits to the right next to the bus channel. Metal 2 runs horizontally in the channels, metal 3 vertically over the rows, and the adder operands cross the adder on metal 4. Power is on two 1 µm metal-3 straps.

<p align="center"><img src="../docs/img/core_layout.png" width="560"></p>

<table>
<tr>
<td align="center"><img src="../docs/img/lay_pla.png" width="520"><br><sub>PLA: inputs, loads and output inverters above, AND/OR array below</sub></td>
<td align="center"><img src="../docs/img/lay_addtop.png" width="300"><br><sub>Operands crossing the adder on metal 4</sub></td>
</tr>
</table>

## Results

| | |
|:---|:---|
| DRC (Calibre, full deck) | 0 real violations |
| LVS | correct: 21 ports, 864 nets, 1,134 nMOS, 994 pMOS |
| Extraction (Calibre xRC, C only) | 6,019 capacitors, 0.89 pF |
| Functional (4 ns) | 35 instructions, every cycle matches the model |
| At speed | passes to 0.8 ns (1.25 GHz); fails at 0.7 ns on STORE read-out only |
| Critical path | 513 ps (SUB): read to bus 248 ps, bus latch 289 ps, adder 456 ps, mux 513 ps |
| Power | 0.74 mW at 250 MHz, 2.49 mW at 1.25 GHz; 0.29 mW static in the PLA |

## Folders

| Folder | Contents |
|:---|:---|
| `layout/` | `core.gds` (final stream-out), `core.cdl` (LVS source netlist) |
| `cells/` | GDS and netlists of the new cells and 8-bit rows; `dec6.pla` and `dec6.out` are the Espresso input and result |
| `layout_gen/` | `laygen.py` cell generator · `place.py` placement and pin discovery · `route.py` router with spacing checker · `verify.py` connectivity checker · `build.py` GDS and netlist writer · `probe.py` adds text labels on internal nets for simulation · batch scripts for Calibre and Spectre |
| `verification/` | DRC summary and the Calibre LVS report |
| `extraction/` | `net.dist` and `net.dist.CORE.pxi`, the extracted netlist |
| `sim/` | `prog.py` test program and behavioural model · `tb.py` test bench generator · `conv.py` extracted netlist to Spectre · `post.py` checker and measurements · `results/` tables and waveform data |
| `report_src/` | LaTeX source and the scripts that draw the report figures |

## Test program

LOAD seven words, then GET, PUT and STORE to move data through the accumulator and back to the bus; ADD and SUB with and without overflow, including a carry through all eight bits (FF + 01); SHIFT by 1, 3 and 7; NOP to hold; and a final read-back of two words written at the start. The expected accumulator, bus and overflow values come from `sim/prog.py`, written independently of the circuit.
