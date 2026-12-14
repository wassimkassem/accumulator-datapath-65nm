# Part III: 64-Bit SRAM (8 Words × 8 Bits)

The datapath memory, built on the TSMC 6T cell. The array is 4 rows of 16 columns with a 2-to-4 row decoder and a 2:1 column multiplexer per data bit. Bitlines precharge during φ2. During φ1 the wordline rises and either a skewed inverter senses the selected bitline and drives the bus through a tristate stage, or the write driver pulls one bitline low. Because φ1 and φ2 never overlap, precharge never fights a read or a write.

**Report:** [part3_memory_report.pdf](../docs/part3_memory_report.pdf)

| | |
|:---|:---|
| Organization | 64 cells, 4 × 16, 8 words of 8 bits |
| Layout | 30.8 × 30.4 µm, 2.1 µm bit-slice pitch set by the cell, DRC clean (cell-level), LVS correct |
| Read delay, φ1 to bus | 119.9 ps typical (97.8 ps FF to 150.0 ps SS), 20 fF bus |
| Verification | write and read of both values at five corners, read stability, writability |

<table>
<tr>
<td align="center"><img src="images/block_diagram.png" width="400"><br><sub>Block diagram</sub></td>
<td align="center"><img src="images/lay_mem.png" width="400"><br><sub>Layout of the complete memory</sub></td>
</tr>
</table>

<p align="center"><img src="images/dg_ps8_mem_tiling.png" width="620"></p>
<p align="center"><i>Tiling of the four top-level blocks.</i></p>

<p align="center"><img src="images/sim_write_read_1.png" width="820"></p>
<p align="center"><i>Write then read of a 1.</i></p>

## Files

- `layout/ps8_mem.gds`: stream-out of the memory as used in the core
- `images/`: schematics (`sch_*`), stick and tiling diagrams (`dg_*`), layouts (`lay_*`), simulations (`sim_*`, `rp_*`), Calibre results (`ver_*`)
- `data/`: timing, sizing and functional summaries (CSV)
- `report.tex`: report source
