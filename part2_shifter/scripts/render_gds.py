import sys, gdstk, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.collections import PatchCollection

gds, cellname, out, show_labels = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] == "1"
lib = gdstk.read_gds(gds)
cell = [c for c in lib.cells if c.name == cellname][0].copy(cellname + "_flat").flatten()

# (layer: face, edge, alpha, z, hatch)
style = {
    3:  ("#f2e6a0", "#b8a640", 0.55, 0, None),    # NW
    25: ("none", "#c03ad0", 1.0, 1, None),        # PP
    26: ("none", "#2aa0a0", 1.0, 1, None),        # NP
    6:  ("#57b05a", "#2e7a31", 0.85, 2, None),    # OD
    17: ("#d43a3a", "#9a1f1f", 0.85, 3, None),    # PO
    30: ("#111111", "#111111", 1.0, 6, None),     # CO
    31: ("#3b6fd8", "#1d3f8a", 0.50, 4, None),    # M1
    51: ("#111111", "#111111", 1.0, 7, None),     # VIA1
    32: ("#c050c0", "#7a2a7a", 0.45, 5, None),    # M2
    52: ("#ffffff", "#000000", 1.0, 8, None),     # VIA2
    33: ("#f09a20", "#a8620a", 0.55, 6, None),    # M3
}
bb = cell.bounding_box()
w, h = bb[1][0] - bb[0][0], bb[1][1] - bb[0][1]
scale = 7.0 / max(w, h) if w < 20 else 16.0 / w
fig, ax = plt.subplots(figsize=(w * scale + 0.4, h * scale + 0.4), dpi=300)
for layer in sorted(style, key=lambda l: style[l][3]):
    face, edge, alpha, z, hatch = style[layer]
    polys = [Polygon(p.points, closed=True) for p in cell.polygons if p.layer == layer]
    if not polys:
        continue
    pc = PatchCollection(polys, facecolor=face, edgecolor=edge, alpha=alpha,
                         linewidth=0.3 if layer in (25, 26) else 0.15, zorder=z)
    ax.add_collection(pc)
if show_labels:
    for l in cell.labels:
        if l.layer == 131 and l.text in ("VDD", "GND", "S", "D0", "D1", "Y"):
            ax.text(l.origin[0], l.origin[1], l.text, fontsize=7, ha="center", va="center",
                    zorder=10, color="black", fontweight="bold",
                    bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))
ax.set_xlim(bb[0][0] - 0.2, bb[1][0] + 0.2)
ax.set_ylim(bb[0][1] - 0.2, bb[1][1] + 0.2)
ax.set_aspect("equal")
ax.set_xlabel(r"x ($\mu$m)", fontsize=7)
ax.set_ylabel(r"y ($\mu$m)", fontsize=7)
ax.tick_params(labelsize=6)
fig.tight_layout()
fig.savefig(out, bbox_inches="tight")
print(out, w, h)
