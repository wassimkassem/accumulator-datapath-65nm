# Part II: 8-Bit Logarithmic Left Shifter

Logical left shift by 0 to 7 bits under an encoded 3-bit amount `sa<2:0>`. Three stages shift by 4, 2 and 1. The whole block is one 12-transistor static 2:1 multiplexer cell, sized for equal stage effort on its data path and used 24 times, on the bit-slice of Part I.

**Report:** [part2_shifter_report.pdf](../docs/part2_shifter_report.pdf)

| | |
|:---|:---|
| Transistors | 288 (24 cells × 12) |
| Layout | 79.5 × 33.0 µm, three rows, DRC clean (cell-level), LVS correct |
| Input load | 3.6 fF per data input, 22 fF per select input |
| Worst-case delay | 80.1 ps, select input falling, schematic level |

<table>
<tr>
<td align="center"><img src="images/mux2_sch.png" width="420"><br><sub>The multiplexer cell</sub></td>
<td align="center"><img src="images/shifter8_sch.png" width="300"><br><sub>8-bit shifter schematic</sub></td>
</tr>
</table>

<p align="center"><img src="images/shifter8_layout.png" width="820"></p>
<p align="center"><i>Layout: three rows of eight cells; the long tracks are the shift-by-4 and shift-by-2 connections.</i></p>

<p align="center"><img src="images/wave_out.png" width="820"></p>
<p align="center"><i>Functional simulation across shift amounts.</i></p>

## Files

- `layout/shifter8.gds`: stream-out of the shifter as used in the core
- `images/`: schematics, layouts, test bench, waveforms, delay table, Calibre results
- `scripts/render_gds.py`: renders a GDS to an image
- `report.tex`: report source
