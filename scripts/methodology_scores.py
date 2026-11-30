"""Methodology scoring (Paper 10 – District-level CMIP6 projections of the flood–drought paradox in Pakistan): weighted rubric, totals and heatmap figure.
Edit SCORES below and re-run; totals in the comparison report come from this script."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

OUT = r'D:/Papers/Paper 10/methodology_scores.png'
CRITERIA = [('Data quality & coverage', 15), ('Methodological rigour', 20), ('Uncertainty & robustness', 15),
            ('Validation', 10), ('Physical mechanism', 10), ('Future projection', 10),
            ('Relevance to topic', 15), ('Reproducibility', 5)]
# scores 0-10 per criterion, in CRITERIA order
SCORES = {
    'Fu et al. 2026 (Commun Earth Environ)':   [8, 9, 8, 7, 9, 9, 5, 8],
    'Pendergrass & Knutti 2018 (GRL)':         [8, 8, 8, 7, 7, 9, 6, 8],
    'Chen & Wang 2022 (GRL)':                  [7, 8, 7, 6, 7, 9, 6, 8],
    'Swain et al. 2025 (Nat Rev Earth Env)':   [8, 7, 7, 5, 9, 9, 6, 6],
    'Baig et al. 2026 (Adv Clim Change Res)':  [7, 7, 6, 6, 4, 9, 7, 7],
}
RECOMMENDED = ('Recommended methodology (design score)', [9, 9, 9, 9, 8, 10, 10, 8])

def total(s):
    return sum(v * w / 10 for v, (_, w) in zip(s, CRITERIA))

def draw(scores, recommended, out, title):
    rows = sorted(scores.items(), key=lambda kv: -total(kv[1])) + [recommended]
    names = [r[0] for r in rows]; data = [r[1] for r in rows]
    ramp = LinearSegmentedColormap.from_list('blue', ['#f3f8fe', '#cde2fb', '#86b6ef', '#3987e5', '#1c5cab', '#0d366b'])
    plt.rcParams['font.family'] = 'Arial'
    n = len(rows)
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.5, 0.55 * n + 2.3), dpi=300,
                                 gridspec_kw=dict(width_ratios=[len(CRITERIA), 2.6], wspace=0.04))
    fig.patch.set_facecolor('#fcfcfb')
    ax.imshow(data, cmap=ramp, vmin=0, vmax=10, aspect='auto')
    for i, row in enumerate(data):
        for j, v in enumerate(row):
            ax.text(j, i, v, ha='center', va='center', fontsize=9, color='white' if v >= 6 else '#1f1f1f')
    ax.set_xticks(range(len(CRITERIA)))
    ax.set_xticklabels([f'{c}\n(weight {w})' for c, w in CRITERIA], fontsize=7.6, rotation=35, ha='right', color='#444')
    ax.set_yticks(range(n)); ax.set_yticklabels(names, fontsize=8.8, color='#1f1f1f')
    ax.get_yticklabels()[-1].set_fontweight('bold')
    ax.set_xticks([x - 0.5 for x in range(1, len(CRITERIA))], minor=True)
    ax.set_yticks([y - 0.5 for y in range(1, n)], minor=True)
    ax.grid(which='minor', color='#fcfcfb', lw=2); ax.tick_params(which='both', length=0)
    ax.axhline(n - 1.5, color='#1f1f1f', lw=1.2)
    for s in ax.spines.values(): s.set_visible(False)
    tots = [total(d) for d in data]
    bx.barh(range(n), tots, color=['#2a78d6'] * (n - 1) + ['#0d366b'], height=0.62)
    for i, t in enumerate(tots):
        bx.text(t + 1.5, i, f'{t:.1f}', va='center', fontsize=9, color='#1f1f1f', fontweight='bold' if i == n - 1 else 'normal')
    bx.set_xlim(0, 115); bx.set_ylim(n - 0.5, -0.5); bx.set_yticks([])
    bx.set_xticks([0, 50, 100]); bx.tick_params(labelsize=7.6, colors='#666', length=0)
    bx.set_xlabel('Weighted score / 100', fontsize=8, color='#444')
    for s in ['top', 'right', 'left']: bx.spines[s].set_visible(False)
    bx.spines['bottom'].set_color('#bbb'); bx.set_facecolor('#fcfcfb')
    fig.suptitle(title, fontsize=11, fontweight='bold', color='#1f1f1f', x=0.02, ha='left')
    fig.savefig(out, dpi=300, facecolor='#fcfcfb', bbox_inches='tight', pad_inches=0.08)
    for nme, d in zip(names, data):
        print(f'{total(d):5.1f}  {nme}')

if __name__ == '__main__':
    draw(SCORES, RECOMMENDED, OUT, 'Methodology scores – Projected flood–drought paradox, Pakistan districts')
