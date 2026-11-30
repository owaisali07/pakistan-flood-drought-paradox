"""Methodology flowchart: District-level CMIP6 projections of Pakistan's flood-drought paradox
(same visual style as Papers 4-6).
Run:  python methodology_flowchart.py          -> methodology_flowchart.png
      python methodology_flowchart.py --mono   -> methodology_flowchart_bw.png (IEEE document)"""
import sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon

OUT = r'D:/Papers/Paper 10/methodology_flowchart.png'
plt.rcParams['font.family'] = 'Arial'
fig = plt.figure(figsize=(7.4, 9.9), dpi=400)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(136, 0); ax.axis('off')
INK = '#1f1f1f'
COL = dict(inp=('#e3eef9', '#2f6aa6'), proc=('#fdf1dc', '#c8862a'), dec=('#fbe3e3', '#b8383b'),
           integ=('#ece6f5', '#6c4a9e'), out=('#e5f2e1', '#3c8a3a'))


def box(x, y, w, h, kind, text, fs=7.8, bold=True):
    fc, ec = COL[kind]
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle='round,pad=0,rounding_size=1.6', fc=fc, ec=ec, lw=1.5))
    ax.text(x, y, text, ha='center', va='center', fontsize=fs, color=INK, fontweight='bold' if bold else 'normal', linespacing=1.22)


def inp(x, y, w, h, text, fs=7.8):
    fc, ec = COL['inp']; s = 2.0
    ax.add_patch(Polygon([[x - w / 2 + s, y - h / 2], [x + w / 2 + s, y - h / 2], [x + w / 2 - s, y + h / 2], [x - w / 2 - s, y + h / 2]],
                         closed=True, fc=fc, ec=ec, lw=1.5))
    ax.text(x, y, text, ha='center', va='center', fontsize=fs, color=INK, fontweight='bold', linespacing=1.22)


def diamond(x, y, w, h, text):
    fc, ec = COL['dec']
    ax.add_patch(Polygon([[x, y - h / 2], [x + w / 2, y], [x, y + h / 2], [x - w / 2, y]], closed=True, fc=fc, ec=ec, lw=1.5))
    ax.text(x, y, text, ha='center', va='center', fontsize=7.8, color=INK, fontweight='bold', linespacing=1.2)


def arrow(pts):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color='#444', lw=1.2, solid_capstyle='butt')
    ax.annotate('', xy=pts[-1], xytext=pts[-2], arrowprops=dict(arrowstyle='-|>', color='#444', lw=1.2, mutation_scale=10))


def label(x, y, t, **kw):
    ax.text(x, y, t, fontsize=7.8, style='italic', color='#444', **kw)


A, B, W = 26, 74, 45
ax.text(50, 2.5, 'Will Pakistan get more floods and more drought together?', ha='center', fontsize=9.8, fontweight='bold', color='#333')
ax.text(A, 7, 'Observed reference (Paper 9)', ha='center', fontsize=8.8, fontweight='bold', color='#555')
ax.text(B, 7, 'CMIP6 projections (2025\u20132100)', ha='center', fontsize=8.8, fontweight='bold', color='#555')

# left: observed reference
inp(A, 16, W, 11, 'District rainfall (4 datasets), ERA5-Land\nPM inputs and soil moisture;\nPaper 9 mechanism metrics')
box(A, 32, W, 8, 'proc', 'Observed D50, PCI, CDD, HY-INT,\nflood-and-drought years, transitions')
box(A, 46, W, 8, 'proc', 'Runoff-ratio function RR(rain intensity,\nantecedent SSI) from ERA5-Land')
box(A, 60, W, 8, 'proc', 'Soil-water bucket calibrated to\nERA5-Land SSI (effective rainfall)')
box(A, 74, W, 8, 'proc', 'Storyline thresholds: 2022 flood \u2192\n2024\u201325 drought; check 2015\u20132025')
for y0, y1 in [(21.5, 28), (36, 42), (50, 56), (64, 70)]:
    arrow([(A, y0), (A, y1)])

# right: CMIP6
inp(B, 16, W, 11, 'NEX-GDDP-CMIP6, 33 GCMs: pr, tas,\ntasmax, tasmin, hurs, rsds, sfcWind;\nSSP2-4.5, SSP5-8.5')
box(B, 32, W, 8, 'proc', 'Evaluate: KGE + process skill\n(D50, CDD, FDY, transitions)')
diamond(B, 45, 26, 10, 'Skilful for\nPakistan?')
box(B, 60, W, 8, 'proc', 'Daily quantile delta mapping (wet-day\nadjusted); skill-weighted ensemble')
box(B, 74, W, 8, 'proc', 'Future metrics: 2025\u201350, 2051\u201375,\n2076\u20132100; +1.5/2/3/4 \u00b0C')
arrow([(B, 21.5), (B, 28)]); arrow([(B, 36), (B, 40)])
arrow([(B, 50), (B, 56)]); label(B + 1.5, 53.5, 'Yes')
ax.plot([B + 13, 99, 99], [45, 45, 32], color='#444', lw=1.2)
arrow([(99, 32), (B + W / 2, 32)]); label(B + 14.5, 46.3, 'No: drop\nmodel', va='top')
arrow([(B, 64), (B, 70)])
ax.plot([A + W / 2, B - W / 2], [60, 60], color='#444', lw=1.0, ls=(0, (2, 2)))

# integration
ax.text(50, 84.5, 'Paradox projection, drivers and risk', ha='center', fontsize=9.2, fontweight='bold', color='#555')
arrow([(A, 78), (A, 88)]); arrow([(B, 78), (B, 88)])
box(50, 93, 92, 10, 'integ', 'Paradox districts (robust rise in flood AND drought indicators); "wetter yet drier";\n'
    'decomposition: rain timing vs total rain vs PET; probability ratio of a 2022\u21922024\u201325 sequence')
arrow([(50, 98), (50, 102)])
box(50, 107, 80, 9, 'integ', 'Risk = hazard \u00d7 exposure \u00d7 vulnerability (SSP population, cropland,\n'
    'census / PSLM / wealth); uncertainty partition; LISA hotspots')
ax.plot([50, 50], [111.5, 115], color='#444', lw=1.2)
ax.plot([17, 83], [115, 115], color='#444', lw=1.2)
for x in (17, 50, 83):
    arrow([(x, 115), (x, 118.5)])
for x, t in [(17, 'District atlas of\nthe future flood\u2013\ndrought paradox'), (50, 'Risk hotspots by\nSSP and warming\nlevel'),
             (83, 'Where storage and\nrecharge, not only\nflood defence, matter')]:
    box(x, 125.5, 30, 12, 'out', t)

if '--mono' in sys.argv:  # black-and-white variant for IEEE-style documents
    from matplotlib.text import Annotation, Text
    from matplotlib.lines import Line2D
    from matplotlib.colors import to_hex
    GRAY = {COL['integ'][0]: '#e6e6e6', COL['out'][0]: '#f2f2f2'}
    for a in ax.get_children():
        if isinstance(a, Annotation):
            if a.arrow_patch is not None:
                a.arrow_patch.set_color('black')
        elif isinstance(a, Text):
            a.set_color('black')
        elif isinstance(a, Line2D):
            a.set_color('black')
        elif isinstance(a, (FancyBboxPatch, Polygon)):
            a.set_facecolor(GRAY.get(to_hex(a.get_facecolor()), '#ffffff')); a.set_edgecolor('black')
    OUT = OUT.replace('.png', '_bw.png')
fig.savefig(OUT, dpi=400, facecolor='white', bbox_inches='tight', pad_inches=0.05)
print('saved', OUT)
