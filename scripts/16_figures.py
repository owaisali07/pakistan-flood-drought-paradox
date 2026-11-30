"""16 - All figures (design section 4.7 + policy figures), PNG + PDF (vector), 300 dpi, colour-blind-safe
(Paul Tol palettes, validated with the dataviz palette validator), robustness stippling on maps
(dots = >= 80% sign agreement AND Wilcoxon FDR q < 0.05). Every value is read from results/ or policy/.
"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import BoundaryNorm, ListedColormap, TwoSlopeNorm
from matplotlib.patches import FancyBboxPatch, Patch

from p10common import FIG, POL, PROC, RAW, RES, Run, districts, dtable, PROVS, PC

plt.rcParams.update({"font.family": "Arial", "font.size": 7.5, "axes.titlesize": 8, "axes.labelsize": 7.5,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
                     "savefig.dpi": 300, "pdf.fonttype": 42, "ps.fonttype": 42,
                     "mathtext.fontset": "custom", "mathtext.rm": "Arial", "mathtext.it": "Arial:italic",
                     "mathtext.bf": "Arial:bold", "mathtext.default": "regular"})
INK, MUTED = "#1a1a1a", "#6b6b6b"
DIV = matplotlib.colormaps["RdBu"]          # Tol-compatible diverging (blue = wetter)
DIV_BR = matplotlib.colormaps["BrBG"]
SEQ = matplotlib.colormaps["YlOrBr"]
CLASS_COL = {"paradox": "#AA3377", "wetter-only": "#0077BB", "drier-only": "#EE7733", "no robust change": "#DDDDDD"}
ARCH_COL = {"Dual-urgent": "#CC3311", "Store-and-recharge": "#0077BB", "Flood-defence-first": "#33BBEE",
            "Drought-resilience-first": "#EE7733", "Watch": "#BBBBBB"}
PROV_COL = dict(zip(PROVS, ["#4477AA", "#EE6677", "#228833", "#CCBB44", "#66CCEE", "#AA3377", "#BBBBBB"]))

G = districts().set_index("adm2_pcode").loc[PC()]
G["geometry"] = G.geometry.simplify(0.01)
PROVG = G.dissolve("adm1_name")
K = json.loads((RES / "key_numbers.json").read_text(encoding="utf-8"))


def save(fig, name, folder=FIG):
    fig.savefig(folder / f"{name}.png", dpi=300, bbox_inches="tight")
    fig.savefig(folder / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(folder / f"{name}.tif", dpi=300, bbox_inches="tight", pil_kwargs={"compression": "tiff_lzw"})
    from PIL import Image
    with Image.open(folder / f"{name}.tif") as im:                 # journals prefer flattened RGB colour TIFF
        im = im.convert("RGB")
        maxw = int(round(190 / 25.4 * 300))                       # double-column width: 190 mm at 300 dpi
        if im.size[0] > maxw:
            im = im.resize((maxw, int(round(im.size[1] * maxw / im.size[0]))), Image.LANCZOS)
        im.save(folder / f"{name}.tif", dpi=(300, 300), compression="tiff_lzw")
    # Springer (Environment Systems and Decisions): files named Fig<n>; combination art >= 600 dpi TIFF at <= 174 mm,
    # vector EPS with embedded fonts (Arial)
    import re as _re
    tok = _re.match(r"(Fig(?:S)?\d+)_", name)
    if tok:
        esd = FIG / "ESD"; esd.mkdir(exist_ok=True)
        fig.savefig(esd / f"{tok.group(1)}.eps", bbox_inches="tight")
        fig.savefig(esd / f"{tok.group(1)}.tif", dpi=600, bbox_inches="tight", pil_kwargs={"compression": "tiff_lzw"})
        with Image.open(esd / f"{tok.group(1)}.tif") as im:
            im = im.convert("RGB")
            w174 = int(round(174 / 25.4 * 600))
            if im.size[0] > w174:
                im = im.resize((w174, int(round(im.size[1] * w174 / im.size[0]))), Image.LANCZOS)
            im.save(esd / f"{tok.group(1)}.tif", dpi=(600, 600), compression="tiff_lzw")
    plt.close(fig)
    return folder / f"{name}.png"


# ----------------------------------------------------------------------------- cartographic base layers
import geopandas as gpd
from matplotlib.lines import Line2D
from shapely.geometry import box as _box

EXT = (60.4, 78.2, 23.3, 37.4)                       # lon_min, lon_max, lat_min, lat_max
_bb = _box(EXT[0] - 2, EXT[2] - 2, EXT[1] + 2, EXT[3] + 2)
NE = gpd.read_file(RAW / "ne_countries" / "ne_10m_admin_0_countries.shp")
NE = gpd.clip(NE[NE.intersects(_bb)], _bb)
RIV = gpd.read_file(RAW / "ne_rivers" / "ne_10m_rivers_lake_centerlines.shp")
RIV = gpd.clip(RIV[RIV.intersects(_bb) & RIV["name"].isin(["Indus", "Jhelum", "Chenab", "Ravi", "Sutlej", "Kabul"])], _bb)
ASPECT = 1 / np.cos(np.deg2rad(30.5))                # equirectangular aspect at Pakistan's mid-latitude
SEA, LAND, LAND_EDGE, RIVER = "#e3eef7", "#efefef", "#a0a0a0", "#3d7fb8"
COUNTRY_LABELS = [("AFGHANISTAN", 64.3, 33.9), ("IRAN", 60.6, 26.6), ("INDIA", 75.6, 26.0), ("CHINA", 78.05, 37.1),
                  ("Arabian Sea", 61.0, 23.6)]


def basemap(ax, small=False):
    """Sea, neighbouring countries, frame with graticule, north arrow and scale bar."""
    ax.set_facecolor(SEA)
    NE.plot(ax=ax, color=LAND, edgecolor=LAND_EDGE, linewidth=0.35, zorder=0)
    if not small:
        for t, x, y in COUNTRY_LABELS:
            ax.text(x, y, t, fontsize=4.8, color="#7a7a7a", style="italic" if t == "Arabian Sea" else "normal",
                    ha="right" if t == "CHINA" else "left", va="center", zorder=1)


def finish_map(ax, small=False):
    RIV.plot(ax=ax, color=RIVER, linewidth=0.45 if small else 0.6, alpha=0.85, zorder=4)
    ax.set_xlim(EXT[0], EXT[1]); ax.set_ylim(EXT[2], EXT[3]); ax.set_aspect(ASPECT)
    for sp in ax.spines.values():
        sp.set_visible(True); sp.set_linewidth(0.6); sp.set_color(INK)
    xt, yt = range(62, 79, 4), range(24, 38, 4)
    ax.set_xticks(list(xt)); ax.set_yticks(list(yt))
    ax.set_xticklabels([f"{x}°E" for x in xt]); ax.set_yticklabels([f"{y}°N" for y in yt])
    ax.tick_params(labelsize=4.6 if small else 5.2, length=2, width=0.4, pad=1.2, direction="out")
    ax.grid(color="#9a9a9a", linewidth=0.25, linestyle=":", alpha=0.6, zorder=5)
    ax.set_xlabel(""); ax.set_ylabel("")
    # north arrow (upper left)
    ax.annotate("", xy=(0.075, 0.95), xytext=(0.075, 0.83), xycoords="axes fraction",
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.8, mutation_scale=6 if small else 8), zorder=7)
    ax.text(0.075, 0.965, "N", transform=ax.transAxes, ha="center", va="bottom", fontsize=5 if small else 6,
            fontweight="bold", color=INK, zorder=7)
    # scale bar (lower left, over the Arabian Sea): 0-200-400 km at 24.2 N
    km_deg = 111.32 * np.cos(np.deg2rad(24.2))
    x0, y0, h = 61.0, 24.15, 0.13
    for i, c in enumerate([INK, "white"]):
        ax.add_patch(plt.Rectangle((x0 + i * 200 / km_deg, y0), 200 / km_deg, h, facecolor=c, edgecolor=INK,
                                   linewidth=0.4, zorder=7))
    for d in (0, 200, 400):
        ax.text(x0 + d / km_deg, y0 + h + 0.12, f"{d}", fontsize=4.2 if small else 4.8, ha="center", va="bottom",
                color=INK, zorder=7)
    ax.text(x0 + 400 / km_deg + 0.15, y0 + h / 2, "km", fontsize=4.2 if small else 4.8, va="center", color=INK, zorder=7)


def cmap_map(ax, values, cmap, norm, title, label=None, stipple=None, cbar=True, cats=None, small=False,
             stipple_label=None):
    basemap(ax, small)
    v = values.reindex(G.index)
    if cats is not None:
        cols = v.map(cats).fillna("#FFFFFF")
        G.plot(ax=ax, color=cols, edgecolor="#5a5a5a", linewidth=0.12, zorder=2)
    else:
        G.assign(v=v).plot(ax=ax, column="v", cmap=cmap, norm=norm, edgecolor="#5a5a5a", linewidth=0.12, zorder=2,
                           missing_kwds={"color": "#f2f2f2"})
        if cbar:
            sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
            cb = plt.colorbar(sm, ax=ax, orientation="horizontal", fraction=0.045, pad=0.085 if small else 0.07,
                              shrink=0.85, aspect=32)
            cb.ax.tick_params(labelsize=5 if small else 5.5, width=0.4, length=2)
            cb.outline.set_linewidth(0.4)
            from matplotlib.ticker import MaxNLocator
            if not isinstance(norm, BoundaryNorm):
                cb.ax.xaxis.set_major_locator(MaxNLocator(5))
            if label:
                cb.set_label(label, fontsize=6)
    PROVG.boundary.plot(ax=ax, color=INK, linewidth=0.6, zorder=3)
    if stipple is not None:
        s = stipple.reindex(G.index).fillna(False).astype(bool)
        if s.any():
            pts = G[s].geometry.representative_point()
            ax.scatter(pts.x, pts.y, s=1.0, c=INK, linewidths=0, zorder=6)
            if stipple_label:
                ax.legend(handles=[Line2D([], [], marker="o", ls="", ms=2, color=INK, label=stipple_label)],
                          loc="lower right", fontsize=4.8 if small else 5.5, frameon=True, framealpha=0.9,
                          edgecolor="#bbbbbb", borderpad=0.3, handletextpad=0.2)
    ax.set_title(title, loc="left")
    finish_map(ax, small)


def map_legend(ax, handles, title, ncol=2, below=True, fs=5.5):
    """Titled categorical legend placed below the map frame (keeps any in-map legend already drawn)."""
    old = ax.get_legend()
    if old is not None:
        ax.add_artist(old)
    leg = ax.legend(handles=handles, title=title, title_fontsize=fs + 0.5, fontsize=fs, ncol=ncol, frameon=False,
                    loc="upper center", bbox_to_anchor=(0.5, -0.07) if below else (0.5, 0.0), columnspacing=1.0,
                    handlelength=1.4)
    leg._legend_box.align = "left"
    return leg


def chg(df, idx, window, scen):
    x = df[(df["index"] == idx) & (df.window == window) & (df.scenario == scen)].set_index("pcode")
    return x["median"], (x.robust_up | x.robust_down)


with Run("16_figures") as R:
    for f in ("M1_changes.csv", "paradox_classification.csv", "H3_wetter_yet_drier.csv", "decomposition_drivers.csv",
              "storyline_PR.csv", "risk_district.csv", "gcm_skill_weights.csv", "uncertainty_partition.csv"):
        R.inp(RES / f, required=f != "uncertainty_partition.csv")
    D = dtable()

    # ------------------------------------------------------------ Fig 1 framework + observed paradox
    S1 = pd.read_csv(RAW / "paper9_processed" / "tables" / "Table_S1_district_master.csv", index_col=0)
    R.inp(RAW / "paper9_processed" / "tables" / "Table_S1_district_master.csv")
    fig = plt.figure(figsize=(7.2, 3.3))
    ax0 = fig.add_axes([0.0, 0.02, 0.36, 0.92]); ax0.set_axis_off()
    boxes = [("Observed paradox, 1981–2025\nM1 concentration · M2 mismatch · M3 runoff\nM4 evaporative demand · M5 storage", 0.88, "#EEEEEE"),
             ("33 CMIP6 GCMs (NEX-GDDP), SSP2-4.5 / SSP5-8.5\nprocess-based evaluation + daily QDM", 0.70, "#DDEEFF"),
             ("H1 concentration · H2 paradox classes\nH3 effective rain (RR + bucket)", 0.52, "#DDEEFF"),
             ("Drivers (timing / total rain / PET)\nH4 storyline PR · H5 risk H x E x V", 0.34, "#DDEEFF"),
             ("Policy layer: archetypes, priority matrix,\nstorage stress-test, instrument mapping", 0.15, "#FFE8DD")]
    for txt, y, col in boxes:
        ax0.add_patch(FancyBboxPatch((0.03, y - 0.075), 0.94, 0.15, boxstyle="round,pad=0.01", fc=col, ec=MUTED, lw=0.6))
        ax0.text(0.5, y, txt, ha="center", va="center", fontsize=6.6, color=INK)
    for y in (0.80, 0.62, 0.44, 0.255):
        ax0.annotate("", (0.5, y - 0.025), (0.5, y + 0.02), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=0.8))
    ax0.set_xlim(0, 1); ax0.set_ylim(0, 1); ax0.set_title("a  Framework", loc="left")
    ax1 = fig.add_axes([0.42, 0.12, 0.27, 0.80])
    cmap_map(ax1, S1.FDY_count_1981_2025, SEQ, BoundaryNorm([0, 2, 4, 6, 8, 10, 12, 15, 20], SEQ.N),
             "b  Observed flood-and-drought\n    years, 1981–2025", "flood-and-drought years (count)")
    ax2 = fig.add_axes([0.74, 0.12, 0.26, 0.80])
    typ = S1.typology.fillna("n/a")
    tcol = dict(zip(sorted(typ.unique()), ["#4477AA", "#EE6677", "#228833", "#CCBB44", "#66CCEE", "#AA3377", "#BBBBBB"]))
    cmap_map(ax2, typ, None, None, "c  Dominant mechanism of the\n    observed paradox", cats=tcol)
    map_legend(ax2, [Patch(fc=c, ec="#555555", lw=0.3, label=k) for k, c in tcol.items()], "Dominant mechanism", ncol=2)
    R.out(save(fig, "Fig1_framework_observed_paradox"))

    # ------------------------------------------------------------ Fig 2 GCM evaluation heatmap
    T = pd.read_csv(RES / "gcm_skill_weights.csv", index_col=0).sort_values("CP_rank")
    cols = ["KGE_P", "KGE_ET0", "PSS", "S_D50", "S_CDD", "S_FDY", "S_FDT", "S_proc"]
    fig, (ax, axw) = plt.subplots(1, 2, figsize=(6.6, 6.4), gridspec_kw={"width_ratios": [8, 1.4], "wspace": 0.05})
    Z = T[cols].values
    im = ax.imshow(Z, cmap=matplotlib.colormaps["viridis"], vmin=0.2, vmax=1.0, aspect="auto")
    for i in range(Z.shape[0]):
        for j in range(Z.shape[1]):
            ax.text(j, i, f"{Z[i, j]:.2f}", ha="center", va="center", fontsize=5.2,
                    color="white" if Z[i, j] < 0.6 else INK)
    ax.set_xticks(range(len(cols)), ["KGE P", "KGE ET0", "Perkins", "D50", "CDD", "FDY", "FDT", "S_proc"], rotation=0)
    ax.set_yticks(range(len(T)), [f"{r}. {m}" for m, r in zip(T.index, T.CP_rank)], fontsize=6)
    ax.spines[:].set_visible(False)
    ax.set_title("a  District-median skill, 1985-2014 (raw NEX-GDDP-CMIP6 vs CHIRPS / ERA5-Land)", loc="left")
    cb = plt.colorbar(im, ax=ax, orientation="horizontal", fraction=0.025, pad=0.04); cb.set_label("skill (1 = perfect)")
    axw.barh(range(len(T)), T.weight, color="#4477AA", height=0.7)
    axw.set_ylim(len(T) - 0.5, -0.5); axw.set_yticks([]); axw.set_xlabel("weight")
    axw.set_title("b  Ensemble\n    weight", loc="left")
    R.out(save(fig, "Fig2_gcm_evaluation"))

    # ------------------------------------------------------------ Fig 3 M1 changes + GWL lines
    M1 = pd.read_csv(RES / "M1_changes.csv")
    PG = pd.read_csv(RES / "M1_province_gwl.csv")
    fig = plt.figure(figsize=(7.2, 5.6))
    spec = [("D50", "a  D50 (d)", 2.0), ("R95share", "b  R95pTOT share", 0.12), ("HYINT", "c  HY-INT (ratio)", 0.4),
            ("CDD", "d  CDD (d)", 12)]
    for i, (idx, ttl, lim) in enumerate(spec):
        ax = fig.add_axes([0.02 + 0.25 * i, 0.47, 0.21, 0.48])
        v, rb = chg(M1, idx, "far", "ssp585")
        cm = DIV if idx not in ("CDD", "D50") else DIV.reversed()
        unit = {"D50": "Δ days", "R95share": "Δ share of annual rain", "HYINT": "Δ ratio", "CDD": "Δ days"}[idx]
        cmap_map(ax, v, cm, TwoSlopeNorm(0, -lim, lim), f"{ttl}\n    SSP5-8.5, 2076-2100", unit, stipple=rb, small=True,
                 stipple_label="robust" if i == 0 else None)
    for i, (idx, lab) in enumerate([("D50", "D50 change (d)"), ("R95share", "R95pTOT share change"),
                                    ("HYINT", "HY-INT change"), ("CDD", "CDD change (d)")]):
        ax = fig.add_axes([0.07 + 0.245 * i, 0.07, 0.18, 0.30])
        for pv in ["Pakistan"] + PROVS[:4]:
            g = PG[(PG["index"] == idx) & (PG.region == pv)].sort_values("gwl")
            c = INK if pv == "Pakistan" else PROV_COL[pv]
            ax.plot(g.gwl, g["median"], "-o", color=c, lw=1.6 if pv == "Pakistan" else 1.0, ms=3, label=pv)
            if pv == "Pakistan":
                ax.fill_between(g.gwl, g.p10, g.p90, color="0.8", alpha=0.6, lw=0)
        ax.axhline(0, color=MUTED, lw=0.5); ax.set_xticks([1.5, 2, 3, 4]); ax.set_xlabel("warming level (°C)")
        ax.set_title(["e", "f", "g", "h"][i] + "  " + lab, loc="left", fontsize=7)
        if i == 0:
            hl = ax.get_legend_handles_labels()
    fig.legend(*hl, fontsize=6, loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=5)
    R.out(save(fig, "Fig3_M1_concentration_projections"))

    # ------------------------------------------------------------ Fig 4 paradox classification
    PCL = pd.read_csv(RES / "paradox_classification.csv")
    fig = plt.figure(figsize=(7.2, 3.6))
    for i, (w, ttl) in enumerate([("gwl2.0", "a  +2 °C"), ("gwl3.0", "b  +3 °C")]):
        ax = fig.add_axes([0.02 + 0.355 * i, 0.08, 0.31, 0.82])
        c = PCL[(PCL.window == w) & (PCL.scenario == "gwl")].set_index("pcode")
        n = c["class"].value_counts()
        cmap_map(ax, c["class"], None, None, f"{ttl}: paradox {n.get('paradox', 0)}, wetter-only {n.get('wetter-only', 0)},\n"
                 f"    drier-only {n.get('drier-only', 0)} districts", cats=CLASS_COL,
                 stipple=c.wetter_yet_drier_spei)
    leg = ax.legend(handles=[Patch(fc=CLASS_COL[k], ec="#555555", lw=0.3, label=k) for k in CLASS_COL] +
                    [plt.Line2D([], [], marker="o", ls="", ms=2, color=INK, label="wetter yet drier (SPEI)")],
                    title="District class (robust change: ≥ 80% model agreement and FDR q < 0.05)", title_fontsize=6,
                    fontsize=6, loc="upper center", bbox_to_anchor=(-0.02, -0.09), ncol=5, frameon=False)
    ax = fig.add_axes([0.76, 0.16, 0.23, 0.70])
    rows = []
    for w, lab in [("gwl1.5", "+1.5"), ("gwl2.0", "+2"), ("gwl3.0", "+3"), ("gwl4.0", "+4")]:
        c = PCL[(PCL.window == w) & (PCL.scenario == "gwl")]
        rows.append(dict(w=lab, hg=(c["class"] == "paradox").sum(), spi=(c.class_spi == "paradox").sum(),
                         strict=(c.class_strict == "paradox").sum()))
    rr = pd.DataFrame(rows)
    x = np.arange(len(rr))
    ax.bar(x - 0.27, rr.hg, 0.26, color="#AA3377", label="reference (HG-SPEI)")
    ax.bar(x, rr.strict, 0.26, color="#CC6699", label="strict (Rx5day & SPEI)")
    ax.bar(x + 0.27, rr.spi, 0.26, color="#BBBBBB", label="PET-free (SPI-3)")
    for xi, v in zip(x - 0.27, rr.hg):
        ax.text(xi, v + 2, str(v), ha="center", fontsize=5.5)
    for xi, v in zip(x + 0.27, rr.spi):
        ax.text(xi, v + 2, str(v), ha="center", fontsize=5.5, color=MUTED)
    ax.set_xticks(x, rr.w); ax.set_xlabel("warming level (°C)"); ax.set_ylabel("paradox districts (of 160)")
    ax.set_ylim(0, 190)
    ax.set_title("c  Sensitivity of the count", loc="left"); ax.legend(fontsize=5.5, loc="upper left")
    R.out(save(fig, "Fig4_paradox_classification"))

    # ------------------------------------------------------------ Fig 5 wetter yet drier + drivers
    H3 = pd.read_csv(RES / "H3_wetter_yet_drier.csv")
    DEC = pd.read_csv(RES / "decomposition_drivers.csv")
    fig, axs = plt.subplots(1, 3, figsize=(7.6, 2.9), gridspec_kw={"width_ratios": [1, 1, 1.2], "wspace": 0.55})
    h = H3[(H3.window == "gwl3.0") & (H3.scenario == "gwl")].merge(D[["province"]], left_on="pcode", right_index=True,
                                                                    suffixes=("", "_d"))
    for pv in PROVS:
        x = h[h.province == pv]
        axs[0].scatter(x.d_prcptot_pct, 100 * x.d_EF, s=8, color=PROV_COL[pv], label=pv, edgecolor="white", lw=0.2)
        axs[1].scatter(x.d_prcptot_pct, x.d_ssi_drought_months, s=8, color=PROV_COL[pv], edgecolor="white", lw=0.2)
    wyd = h[h.wetter_yet_drier]
    axs[1].scatter(wyd.d_prcptot_pct, wyd.d_ssi_drought_months, s=22, facecolor="none", edgecolor=INK, lw=0.6,
                   label="robust wetter yet drier")
    for a in axs[:2]:
        a.axhline(0, color=MUTED, lw=0.5); a.axvline(0, color=MUTED, lw=0.5); a.set_xlabel("ΔPRCPTOT (%)")
    axs[0].set_ylabel("Δ effective-rain fraction (pp)"); axs[1].set_ylabel("Δ SSI-3 drought months (month yr$^{-1}$)")
    axs[0].set_title("a  Rain effectiveness, +3 °C", loc="left", fontsize=7)
    axs[1].set_title("b  Soil-moisture drought, +3 °C", loc="left", fontsize=7)
    fig.legend(*axs[0].get_legend_handles_labels(), fontsize=6, loc="upper center", bbox_to_anchor=(0.36, -0.02),
               ncol=4, markerscale=1.5)
    axs[1].legend(fontsize=5.5, loc="lower left")
    comp = ["timing", "total_rain", "pet", "other_p", "interaction"]
    labs = ["rain timing", "total rain", "PET", "other rain", "interaction"]
    cc = ["#AA3377", "#4477AA", "#EE7733", "#66CCEE", "#BBBBBB"]
    ws = [("gwl2.0", "gwl", "+2 °C"), ("gwl3.0", "gwl", "+3 °C"), ("far", "ssp585", "SSP5-8.5\n2076-2100")]
    for i, (w, sc, lab) in enumerate(ws):
        g = DEC[(DEC.window == w) & (DEC.scenario == sc)].set_index("pcode")
        a = D.area_km2.reindex(g.index)
        vals = [(g[c] * a).sum() / a.sum() for c in comp]
        pos, neg = 0, 0
        for v, col, l in zip(vals, cc, labs):
            base_ = pos if v >= 0 else neg
            axs[2].bar(i, v, bottom=base_, color=col, width=0.55, label=l if i == 0 else None, edgecolor="white", lw=0.4)
            if v >= 0:
                pos += v
            else:
                neg += v
        tot = (g.dD_ssi * a).sum() / a.sum()
        axs[2].plot(i, tot, marker="D", color=INK, ms=4, label="net change" if i == 0 else None)
        sp = (g.spei_PET_only * a).sum() / a.sum(); spp = (g.spei_P_only * a).sum() / a.sum()
        axs[2].text(i, -0.30, f"SPEI-3:\nPET-only {sp:+.1f}\nP-only {spp:+.2f}", ha="center", va="top",
                    fontsize=5, color=MUTED, transform=axs[2].get_xaxis_transform())
    axs[2].axhline(0, color=MUTED, lw=0.5)
    axs[2].set_xticks(range(len(ws)), [w[2] for w in ws], fontsize=6)
    axs[2].set_ylabel("Δ SSI-3 drought months (month yr$^{-1}$)")
    axs[2].margins(y=0.08)
    axs[2].set_title("c  Drivers (area mean)", loc="left", fontsize=7)
    axs[2].legend(fontsize=5, loc="upper left", bbox_to_anchor=(1.0, 1.0))
    R.out(save(fig, "Fig5_wetter_yet_drier_drivers"))

    # ------------------------------------------------------------ Fig 6 storyline PR
    PR = pd.read_csv(RES / "storyline_PR.csv")
    fig = plt.figure(figsize=(7.2, 3.0))
    ax = fig.add_axes([0.07, 0.15, 0.36, 0.72])
    for lab, col, off, ls, nm in (("SPEI3", "#AA3377", -0.06, "-", "SPEI-3, vs 1985-2014"), ("SPI3", "#4477AA", -0.02, "-", "SPI-3, vs 1985-2014"),
                                  ("SPEI3_vs1951_1984", "#AA3377", 0.02, "--", "SPEI-3, vs 1951-1984 (out-of-fit)"),
                                  ("SPI3_vs1951_1984", "#4477AA", 0.06, "--", "SPI-3, vs 1951-1984 (out-of-fit)")):
        g = PR[(PR["index"] == lab) & (PR.scenario == "gwl")].groupby("window").first().reset_index()
        g["wl"] = g.window.str[3:].astype(float); g = g.sort_values("wl")
        ax.errorbar(g.wl + off, g.PR_national, yerr=[g.PR_national - g.PR_national_p05, g.PR_national_p95 - g.PR_national],
                    fmt="o", ls=ls, color=col, ms=3.5, lw=1.1, capsize=2, label=nm, mfc=col if ls == "-" else "white")
        if lab in ("SPEI3", "SPEI3_vs1951_1984"):
            for x_, y_ in zip(g.wl + off, g.PR_national):
                ax.text(x_ - 0.1, y_, f"{y_:.2f}", fontsize=5, va="center", ha="right", color=MUTED)
    ax.axhline(1, color=MUTED, lw=0.6); ax.axhline(2, color=MUTED, lw=0.6, ls="--")
    ax.set_xticks([1.5, 2, 3, 4]); ax.set_xlabel("global warming level (°C)")
    ax.set_ylabel("probability ratio vs 1985-2014 (national, 90% CI)")
    ax.set_title("a  Storyline probability ratio\n    (2022-type monsoon -> 2024-25-type Rabi drought)", loc="left", fontsize=7)
    ax.legend(fontsize=5.3, loc="upper left")
    ax.set_ylim(0.8, 4.6)
    ax2 = fig.add_axes([0.52, 0.04, 0.46, 0.86])
    g = PR[(PR["index"] == "SPEI3") & (PR.window == "gwl2.0")].set_index("pcode")
    cmap_map(ax2, g.PR, matplotlib.colormaps["PuRd"], BoundaryNorm([0.5, 1, 1.5, 2, 2.5, 3, 4, 6], 256),
             "b  District probability ratio at +2 °C", "probability ratio vs 1985-2014", stipple=g.PR_p05 > 1,
             stipple_label="90% interval > 1")
    R.out(save(fig, "Fig6_storyline_probability_ratio"))

    # ------------------------------------------------------------ Fig 7 risk
    RK = pd.read_csv(RES / "risk_district.csv")
    DECX = pd.read_csv(RES / "exposure_decomposition.csv")
    r50 = RK[(RK.scenario == "ssp245") & (RK.epoch == "2050")].set_index("pcode")
    fig = plt.figure(figsize=(7.2, 5.4))
    pans = [(r50.H_hat, "a  Hazard H (2050, SSP2-4.5)", SEQ), (r50.E, "b  Exposure E", matplotlib.colormaps["Blues"]),
            (r50.V, "c  Vulnerability V", matplotlib.colormaps["Purples"])]
    for i, (v, t, cm) in enumerate(pans):
        ax = fig.add_axes([0.03 + 0.335 * i, 0.55, 0.28, 0.42])
        cmap_map(ax, v, cm, plt.Normalize(0, 1), t, "normalised index (0–1)", stipple=r50.V_imputed if i == 2 else None,
                 small=True, stipple_label="indicators imputed (GB, AJK)" if i == 2 else None)
    ax = fig.add_axes([0.03, 0.06, 0.28, 0.42])
    qc = ListedColormap(["#FEF0D9", "#FDCC8A", "#FC8D59", "#E34A33", "#B30000"])
    cmap_map(ax, r50.R_quintile_within, qc, BoundaryNorm([0.5, 1.5, 2.5, 3.5, 4.5, 5.5], 5),
             "d  Risk quintile (2050, SSP2-4.5)", None, cbar=False, small=True)
    map_legend(ax, [Patch(fc=c, ec="#555555", lw=0.3, label=l) for c, l in
                    zip(qc.colors, ["Q1 lowest", "Q2", "Q3", "Q4", "Q5 highest"])], "Risk quintile", ncol=5, fs=5)
    ax = fig.add_axes([0.365, 0.06, 0.28, 0.42])
    lcol = {"High-High": "#CC3311", "Low-Low": "#0077BB", "High-Low": "#EE7733", "Low-High": "#33BBEE", "ns": "#EEEEEE"}
    cmap_map(ax, r50.LISA, None, None, f"e  LISA hotspots (Moran's I = {r50.moran_I_global.iloc[0]:.2f})", cats=lcol,
             small=True)
    map_legend(ax, [Patch(fc=c, ec="#555555", lw=0.3, label=("not significant" if k == "ns" else k)) for k, c in lcol.items()],
               "Local Moran's I cluster (p < 0.05)", ncol=3, fs=5)
    ax = fig.add_axes([0.73, 0.09, 0.25, 0.36])
    dn = DECX.groupby(["scenario", "epoch"])[["climate", "population", "interaction"]].sum() / 1e6
    lab = [f"{'SSP2' if s == 'ssp245' else 'SSP5'}\n{e}" for s, e in dn.index]
    bot = np.zeros(len(dn))
    for c, col in (("climate", "#EE7733"), ("population", "#4477AA"), ("interaction", "#BBBBBB")):
        ax.bar(range(len(dn)), dn[c], bottom=bot, color=col, label=c, width=0.6, edgecolor="white", lw=0.4)
        bot += dn[c].values
    ax.set_xticks(range(len(dn)), lab, fontsize=5.5); ax.set_ylabel("Δ hazard-weighted population (M)")
    ax.set_ylim(0, bot.max() * 1.25)
    ax.set_title("f  Exposure change decomposition", loc="left", fontsize=7); ax.legend(fontsize=5.5, loc="upper left")
    R.out(save(fig, "Fig7_risk_hazard_exposure_vulnerability"))

    # ------------------------------------------------------------ Fig 8 policy archetypes + matrix
    PT = pd.read_csv(POL / "district_policy_table.csv", index_col=0)
    R.inp(POL / "district_policy_table.csv")
    fig = plt.figure(figsize=(7.2, 3.6))
    ax = fig.add_axes([0.0, 0.05, 0.46, 0.85])
    n = PT.archetype.value_counts()
    cmap_map(ax, PT.archetype, None, None, "a  District action archetypes (+2 °C / 2050)", cats=ARCH_COL,
             stipple=PT.V_imputed)
    map_legend(ax, [Patch(fc=ARCH_COL[a], ec="#555555", lw=0.3, label=f"{a.replace('defence', 'defense')} ({n.get(a, 0)} districts)") for a in ARCH_COL
                    if n.get(a, 0)] + [plt.Line2D([], [], marker="o", ls="", ms=2, color=INK,
                                                   label="vulnerability indicators imputed")],
               "Action archetype", ncol=2, fs=5.8)
    ax = fig.add_axes([0.55, 0.13, 0.43, 0.75])
    for a, col in ARCH_COL.items():
        x = PT[PT.archetype == a]
        if len(x):
            ax.scatter(x.hazard_H_2050_ssp245, x.vulnerability_V, s=8 + 50 * x.pop_2050_ssp2 / PT.pop_2050_ssp2.max(),
                       c=col, edgecolor=INK, lw=0.25, label=a)
    for q in PT.hazard_H_2050_ssp245.quantile([1 / 3, 2 / 3]):
        ax.axvline(q, color="0.7", lw=0.5, ls="--")
    for q in PT.vulnerability_V.quantile([1 / 3, 2 / 3]):
        ax.axhline(q, color="0.7", lw=0.5, ls="--")
    top = pd.read_csv(POL / "top20_priority_districts.csv", index_col=0).head(5)
    offs = {"Badin": (5, -11), "Tharparkar": (5, 6), "Sanghar": (5, -11), "Sujawal": (-44, 6), "Umer Kot": (6, 8)}
    for pc, r in top.iterrows():
        o = offs.get(r.district, (4, 4))
        ax.annotate(r.district, (r.hazard_H_2050_ssp245, r.vulnerability_V), fontsize=5.3, xytext=o,
                    textcoords="offset points", color=INK, arrowprops=dict(arrowstyle="-", lw=0.3, color=MUTED))
    ax.set_xlabel("paradox hazard H (2050, SSP2-4.5)"); ax.set_ylabel("vulnerability V")
    ax.set_title("b  Priority matrix (marker size = 2050 population)", loc="left")
    R.out(save(fig, "Fig8_policy_archetypes_priority_matrix"))

    # ------------------------------------------------------------ Fig 9 storage-gap curve
    CUR = pd.read_csv(POL / "adaptation_storage_curve.csv")
    GAP = pd.read_csv(POL / "adaptation_storage_gap.csv")
    fig, axs = plt.subplots(1, 3, figsize=(7.4, 2.8), gridspec_kw={"wspace": 0.45})
    for i, (w, t) in enumerate([("gwl2.0", "a  +2 °C"), ("gwl3.0", "b  +3 °C")]):
        c = CUR[(CUR.window == w) & CUR.archetype.isin(["Store-and-recharge", "Dual-urgent"])]
        rise = GAP[(GAP.window == w) & (GAP.gap_status != "no projected rise") & GAP.in_scope].pcode
        for pc, g in c[c.pcode.isin(rise)].groupby("pcode"):
            axs[i].plot(100 * g.f, g.dm_change, color="#0077BB", lw=0.4, alpha=0.35)
        med = c[c.pcode.isin(rise)].groupby("f").dm_change.median()
        axs[i].plot(100 * med.index, med.values, color=INK, lw=1.8, marker="o", ms=3, label=f"median ({len(rise)} districts)")
        axs[i].axhline(0, color="#CC3311", lw=0.8, ls="--", label="baseline drought level")
        axs[i].set_xlabel("storage capacity\n(% of wet-year JJAS surplus)")
        if i == 0:
            axs[i].set_ylabel("Δ SSI-3 drought months\nvs 1985-2014 (month yr$^{-1}$)")
        axs[i].set_title(f"{t} (districts with a rise)", loc="left")
        axs[i].legend(fontsize=5.5, loc="upper center", bbox_to_anchor=(0.5, -0.30), ncol=2)
    g2 = GAP[(GAP.window == "gwl2.0") & GAP.in_scope & (GAP.gap_status == "offset") & (GAP.storage_gap_fraction > 0)]
    axs[2].hist(100 * g2.storage_gap_fraction, bins=[0, 10, 25, 50, 75, 100, 150], color="#0077BB", edgecolor="white")
    axs[2].set_xlabel("storage gap (% of surplus), +2 °C"); axs[2].set_ylabel("districts")
    axs[2].set_title(f"c  Gap to offset the rise (n = {len(g2)};\n    total ≈ {g2.storage_gap_volume_MCM.sum():,.0f} million m³)", loc="left")
    R.out(save(fig, "Fig9_adaptation_storage_gap"))
    fig.savefig(POL / "adaptation_storage_gap_curve.png", dpi=300, bbox_inches="tight") if False else None
    import shutil
    shutil.copy(FIG / "Fig9_adaptation_storage_gap.png", POL / "adaptation_storage_gap_curve.png")
    R.out(POL / "adaptation_storage_gap_curve.png")

    # ------------------------------------------------------------ Fig S1 uncertainty partition, S2 out-of-sample
    HS = pd.read_csv(RES / "uncertainty_partition.csv") if (RES / "uncertainty_partition.csv").exists() else None
    if HS is None:
        R.skip("FigS1: uncertainty_partition.csv not yet available (run 14 first)")
        HS = pd.DataFrame(columns=["variable", "region", "year", "model", "scenario", "internal"])
    fig, axs = plt.subplots(1, 4, figsize=(7.2, 2.2), sharey=True)
    for ax, v, t in zip(axs, ["drought_months", "ssi_drought_months", "Rx5day", "EF"],
                        ["SPEI-3 drought months", "SSI-3 drought months", "Rx5day", "effective-rain fraction"]):
        g = HS[(HS.variable == v) & (HS.region != "Pakistan")].groupby("year")[["model", "scenario", "internal"]].median()
        bot = np.zeros(len(g))
        for c, col in (("internal", "#BBBBBB"), ("model", "#4477AA"), ("scenario", "#EE7733")):
            ax.bar(range(len(g)), g[c], bottom=bot, color=col, label=c, width=0.6, edgecolor="white", lw=0.4)
            bot += g[c].values
        ax.set_xticks(range(len(g)), g.index); ax.set_title(t, loc="left", fontsize=7)
    axs[0].set_ylabel("fraction of variance (district median)")
    axs[-1].legend(fontsize=6, loc="upper left", bbox_to_anchor=(1.02, 1.0))
    R.out(save(fig, "FigS1_uncertainty_partition"))
    OO = pd.read_csv(RES / "out_of_sample_2015_2025.csv")
    fig, ax = plt.subplots(figsize=(4.5, 2.4))
    ax.barh(OO.metric, OO.coverage_5_95, color="#4477AA")
    ax.axvline(0.9, color="#CC3311", ls="--", lw=0.8, label="nominal 90%")
    ax.set_xlabel("share of districts with observed 2015-2025 value inside ensemble 5-95%")
    ax.legend(fontsize=6, loc="lower right"); ax.set_title("Out-of-sample check, SSP2-4.5 vs observed 2015-2025", loc="left")
    R.out(save(fig, "FigS2_out_of_sample_coverage"))
