# Part I: 8-Bit Two's Complement Adder/Subtractor

Static ripple-carry adder built from one 40-transistor bit-slice: a 28-transistor mirror full adder plus a 12-transistor XOR that conditionally inverts `b` for subtraction. `subtract` is also the carry into bit 0. Overflow is the XOR of the carries into and out of bit 7. The bit-slice defined here sets the 9.79 µm pitch and 10.895 µm row height used by every later datapath block.

**Report:** [part1_adder_report.pdf](../docs/part1_adder_report.pdf)

| | |
|:---|:---|
| Transistors | 332 (40 per bit + 12 for overflow) |
| Layout | 81.67 × 10.895 µm, single-row bit-stack, DRC clean, LVS correct |
| Worst-case delay | 266.9 ps (`b0` rising to `s7`, subtraction), Spectre, 1.2 V |
| Verification | switch-level check of all 131,072 input combinations; 56-vector Spectre functional test |

<p align="center"><img src="images/ps6_adder_1bit_sch.png" width="820"></p>
<p align="center"><i>Mirror full adder. The carry-in branch is sized 2.4 µm / 1.2 µm; the sum gate is minimum size.</i></p>

<p align="center"><img src="images/ps6_adder_sub_8bit_layout.png" width="820"></p>
<p align="center"><i>8-bit layout: overflow XOR at the left, then bits 7 to 0.</i></p>

<p align="center"><img src="images/ps6_adder_sub_8bit_tb_waveforms.png" width="820"></p>
<p align="center"><i>Functional simulation, 56 vectors.</i></p>

## Critical-path delay (ps)

| Stimulus | ↑ to s7 | ↓ to s7 | ↑ to c8 | ↓ to c8 |
|:---|:---:|:---:|:---:|:---:|
| Addition, a0 | 224.95 | 185.81 | 203.39 | 175.06 |
| Addition, b0 | 259.19 | 219.63 | 237.45 | 208.87 |
| Subtraction, a0 | 184.47 | 247.86 | 163.20 | 237.10 |
| Subtraction, b0 | **266.86** | 206.25 | 256.09 | 184.58 |
| Mode (subtract) | 216.95 | 215.19 | 195.34 | 204.71 |

## Files

- `layout/ps6_adder_sub_8bit.gds`: stream-out of the adder as used in the core
- `images/`: schematics, layouts, stick diagrams, test bench, waveforms, Calibre results
- `critical_path_delay.csv`: the table above
