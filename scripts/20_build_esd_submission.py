"""20 - Submission package for Environment Systems and Decisions (Springer Nature), following the journal's submission
guidelines (https://link.springer.com/journal/10669/submission-guidelines; retrieved 30 Nov 2026):

* double-blind review  -> separate Title Page (identifying) + anonymised Manuscript (+ anonymised Online Resources)
* abstract 150-250 words without undefined abbreviations; 4-6 keywords; decimal headings (<= 3 levels)
* Springer 'basic' author-year citations and reference list with DOI links; journal names abbreviated (LTWA)
* figure captions 'Fig. N' (bold, no punctuation after the number, no full stop at the end); tables 'Table N'
* figures: EPS (vector) + TIFF 600 dpi (combination art), RGB, Arial, <= 174 mm wide, files named Fig1, Fig2, ...
* 'Statements and Declarations' before the references; use of large language models documented in the Methods
* word count 5-10k suggested for regular papers (<= 12,000 including references)

The narrative, tables and figure captions are taken from the revised manuscript (17_build_manuscript.py) so that every
number still comes from results/key_numbers.json.
Output folder: submission_ESD/
"""
import re
import shutil
import subprocess
from pathlib import Path

import pandas as pd

from p10common import FIG, LOG, MAN, POL, RES, ROOT, Run, update_key_numbers

OUT = ROOT / "submission_ESD"
REPO_URL = "https://github.com/owaisali07/pakistan-flood-drought-paradox"
TITLE = "Why future floods will not end drought in Pakistan: district-level CMIP6 projections and policy responses"
AUTHORS = [("Owais Ali", "a", False), ("Muhammad Shahid Iqbal", "a", True)]
AFFIL = {"a": "Department of Space Science, Institute of Space Technology, Islamabad, Pakistan"}
CORR = ("Muhammad Shahid Iqbal", "shahid.iqbal@grel.ist.edu.pk")
ORCID = {"Owais Ali": "0000-0002-8414-8453"}
ESD_EDITORS = "Prof. Otavio Jose de Oliveira (Editor-in-Chief) and the Guest Editors, Dr. Vikas Sharma, Prof. Ramona Rupeika-Apoga and Dr. Marcel C. Minutolo"

# ------------------------------------------------------------------ reuse the narrative of 17 (prelude only)
src17 = (ROOT / "scripts" / "17_build_manuscript.py").read_text(encoding="utf-8")
ns = {"__name__": "esd_prelude", "__file__": str(ROOT / "scripts" / "17_build_manuscript.py")}
exec(compile(src17[:src17.index('with Run("17_build_manuscript")')], "17_prelude", "exec"), ns)
K, k, ki, k2, pct = ns["K"], ns["k"], ns["ki"], ns["k2"], ns["pct"]
gfrac2 = ns["gfrac2"]
US = [("modelled", "modeled"), ("Modelled", "Modeled"), ("modelling", "modeling"), ("defence", "defense"), ("Defence", "Defense"),
      ("stylised", "stylized"), ("normalised", "normalized"), ("centred", "centered"), ("coloured", "colored"), ("colour", "color"),
      ("standardised", "standardized"), ("Standardised", "Standardized"), ("synchronised", "synchronized"),
      ("summarises", "summarizes"), ("prioritised", "prioritized")]


def us(t):
    for a, b in US:
        t = t.replace(a, b)
    return re.sub(r"(?<=[A-Za-z0-9])'(?=[A-Za-z])", "’", t)


MAIN = ns["MAIN"]
EDITS = [
    # decimal headings without terminal stops; the corresponding author's sub-titles folded into the section headings
    ("## 1. Introduction", "## 1 Introduction"), ("## 2. Methods", "## 2 Methods"), ("## 3. Results", "## 3 Results"),
    ("## 4. Use Cases\n\n*Operationalizing Projections for Subnational Adaptation Planning*\n",
     "## 4 Use cases: operationalizing projections for subnational adaptation planning\n"),
    ("## 5. Discussion\n\n*Decoupling Atmospheric Thirst from Soil-Moisture Drought Under Warming*\n",
     "## 5 Discussion: decoupling atmospheric thirst from soil-moisture drought under warming\n"),
    ("## 6. Conclusions", "## 6 Conclusions"),
    # anonymisation (double-blind): no self-identifying reference to the authors' own unpublished companion study
    ("Our companion observational assessment traced this present-day paradox", "A companion observational assessment traced this present-day paradox"),
    ("used in our companion study", "used in the companion observational study"),
    ("identical to the companion study", "identical to the companion observational study"),
    # who bears the risk (editorial in the target journal)
    ("identify where and upon whom the compounding burden will fall,",
     "identify where and upon whom the compounding burden will fall—the question of who bears the risk that sits at the heart of environmental decision-making [@deoliveira2026]—"),
    # supplementary references point to Online Resource 1
    ("(Fig. S1)", "(Online Resource 1, Fig. S1)"),
    ("using the distance D_i of their normalized scores from an ideal model,",
     "using the distance D_i of their normalized scores from an ideal model (scores and weights of all models in Online Resource 1, Table S1),"),
    ("against ERA5-Land soil moisture, and against the observed decade 2015–2025.",
     "against ERA5-Land soil moisture, and against the observed decade 2015–2025 (Online Resource 1, Tables S3 and S4)."),
    ("storage capacity, runoff function, model weighting and vulnerability weighting.",
     "storage capacity, runoff function, model weighting and vulnerability weighting (Online Resource 1, Table S2)."),
    ("and simulated dry spells remain too long.", "and simulated dry spells remain too long (Online Resource 1, Fig. S2)."),
]
for a, b in EDITS:
    if a not in MAIN:
        raise SystemExit(f"ESD edit anchor not found: {a[:70]}")
    MAIN = MAIN.replace(a, b)

# adaptation finance: market-based and digital channels (verified works of the collection's editors, cited for content)
FIN_ANCHOR = "are where such finance would reduce both types of loss at once."
FIN_ADD = (" Mobilizing such finance increasingly runs through market-based and digital channels. The Adaptation Fund can receive "
           "5% of the proceeds of Article 6.4 carbon-market transactions [@cop31], a revenue stream whose value depends on "
           "carbon-credit markets that show asymmetric multifractal cross-correlations with other financial assets "
           "[@kristjanpoller2025]; banks are leveraging digital channels to scale climate finance [@rupeika2026]; and "
           "the uptake of climate-driven financial technology depends on users' perceived vulnerability and coping efficacy "
           "[@sharma2026]. These conditions bear directly on delivering crop insurance and shock-responsive social protection "
           "in the dual-urgent districts, where vulnerability is highest.")
assert FIN_ANCHOR in MAIN, "finance anchor missing"
MAIN = MAIN.replace(FIN_ANCHOR, FIN_ANCHOR + FIN_ADD)

# use of large language models (journal policy: document in the Methods)
LLM = ("\n\nGenerative artificial intelligence was used as a programming and writing aid. A large language model (Claude, "
       "Anthropic) assisted with code development for the analysis pipeline, preparation of figures, and language editing "
       "under the authors' direction. All data processing choices, analyses, results and interpretations were specified, "
       "checked and approved by the authors, who take full responsibility for the content of this article.\n\n## 3 Results")
MAIN = MAIN.replace("\n\n## 3 Results", LLM, 1)

ABSTRACT = (
    f"Pakistan moved from the catastrophic 2022 mega-flood to a severe drought in 2024–2025 within 30 months. We examine "
    f"whether this flood–drought paradox will intensify under climate warming, where its risks concentrate and how water "
    f"planning should respond. Projections from {ki('GCM_n')} downscaled models of the Coupled Model Intercomparison Project "
    f"Phase 6 (CMIP6), weighted by process-based skill and bias-adjusted by daily quantile delta mapping under two emission "
    f"scenarios, were evaluated for all 160 districts; precipitation was routed through an empirical runoff function and a "
    f"soil-water balance model calibrated against reanalysis soil moisture (median Kling–Gupta efficiency "
    f"{k2('BUCKET_KGE_SSI3_median')}). At 2 °C of global warming, maximum 5-day precipitation increases by "
    f"{k('H2_gwl2.0_median_d_Rx5day')}%, and flood indicators and atmospheric drought months intensify together robustly in "
    f"{ki('H2_gwl2.0_n_paradox')} districts ({ki('H2_gwl3.0_n_paradox')} at 3 °C). This drought signal is governed by rising "
    f"evaporative demand rather than declining rainfall: under a precipitation-only index, no district meets the "
    f"joint-intensification threshold. Effective rainfall declines in {ki('H3_gwl2.0_n_EF_robust_down')} districts, whereas "
    f"soil-moisture drought rises despite wetter conditions in only {ki('H3_gwl3.0_n_wetter_yet_drier')} northern districts. "
    f"A 2022-to-2025-type wet-to-dry sequence becomes {k2('H4_SPEI3_vs1951_1984_gwl2.0_PR_national')}–"
    f"{k2('H4_SPEI3_gwl2.0_PR_national')} times as likely at 2 °C. Risk clusters in lower Sindh, southern Punjab and "
    f"Balochistan, where climate change drives {pct('H5_dE_ssp245_2050_climate_share')} of exposure growth to 2050. A decision "
    f"typology identifies {ki('POL_n_Store_and_recharge')} store-and-recharge and {ki('POL_n_Dual_urgent')} dual-urgent "
    f"districts, and a storage stress test shows that retaining about {gfrac2:.0f}% of wet-year flood surplus offsets the "
    f"projected rise in soil-moisture drought in many districts. Flood defense must be planned together with managed aquifer "
    f"recharge.")
KEYWORDS = ["Compound flood–drought extremes", "CMIP6 projections", "Effective rainfall", "Evaporative demand",
            "Managed aquifer recharge", "Adaptation decision-making"]

DECL = f"""## Statements and Declarations

**Funding** The authors declare that no funds, grants, or other support were received during the preparation of this manuscript.

**Competing interests** The authors have no relevant financial or non-financial interests to disclose.

**Author contributions** Author contributions are provided on the separate title page to preserve anonymity during double-blind review.

**Data availability** All input data are openly available from their providers: NEX-GDDP-CMIP6 from the NASA Center for Climate Simulation, CHIRPS v2.0 from the UCSB Climate Hazards Center, ERA5-Land from the Copernicus Climate Data Store, CMIP6 warming-level crossing years [@hauser2019], SSP population grids [@wang2022pop], ESA WorldCover 2021, SoilGrids, Pakistan Bureau of Statistics census and survey tables, and the Meta relative wealth index. The district-level datasets generated in this study (paradox classes, effective-rainfall and soil-moisture changes, risk components, policy typology and storage curves) are provided as Online Resource 2 and are archived in a public repository whose link is given on the title page.

**Code availability** The full analysis code (Python), configuration and run logs are available in a public repository; the link is given on the separate title page to preserve anonymity during review.

**Ethics approval** Not applicable. The study uses publicly available, aggregated environmental and socioeconomic data and involves no human participants or animals.

**Consent to participate** Not applicable.

**Consent to publish** Not applicable.
"""

with Run("20_build_esd_submission") as R:
    import importlib
    import p10springer as S
    for f in ("Title_Page", "Manuscript", "Figures", "Online_Resources", "Cover_Letter"):
        (OUT / f).mkdir(parents=True, exist_ok=True)
    R.inp(ROOT / "scripts" / "17_build_manuscript.py"); R.inp(RES / "key_numbers.json")

    MAIN_F, SUPP, placed, unplaced, fig_seq, tab_seq = ns["inline_floats"](MAIN, ns["TABLES"].replace(" (all local; no data were downloaded for this study)", ""), ns["FIGS"])
    assert not unplaced and fig_seq and tab_seq, (placed, unplaced)
    FIGT = ns["FIG_TITLES"]

    def fig_caption(m):
        n, desc, path = m.group(1), m.group(2).strip(), m.group(3)
        desc = desc.rstrip(". ")
        return f"![**Fig. {n}** {FIGT[n]}. {desc}]({path})"
    MAIN_F = re.sub(r"!\[\*\*Fig\. (\d+)\.\*\*\s*(.*)\]\((.*)\)", fig_caption, MAIN_F)
    MAIN_F = re.sub(r"\*\*Table (\d+)\.\*\* (.*)", lambda m: f"**Table {m.group(1)}** {m.group(2).rstrip('. ')}", MAIN_F)

    body = f"## Abstract\n\n{ABSTRACT}\n\n**Keywords** {' · '.join(KEYWORDS)}\n\n" + MAIN_F + "\n" + DECL + "\n## References\n\n{REFERENCES}\n"
    body = re.sub(r"^\$\$(.*)\$\$", lambda m: "$$" + ns["upright"](m.group(1)) + "$$", body, flags=re.M)
    body, refs, missing, order = S.springerize(body, {**ns["REFS"], **ns["EXTRA_REFS"]})
    if missing:
        raise SystemExit(f"missing references: {missing}")
    ri = body.index("## References")
    body = us(body[:ri]) + body[ri:].replace("{REFERENCES}", refs)
    main_txt = body[body.index("## 1 Introduction"):body.index("## Statements and Declarations")]
    nmain, nabs = ns["count_words"](main_txt), ns["count_words"](ABSTRACT)
    nrefs_words = ns["count_words"](refs)
    assert 150 <= nabs <= 250, f"abstract has {nabs} words"
    assert 4 <= len(KEYWORDS) <= 6
    total_words = nmain + nrefs_words + ns["count_words"](DECL)
    update_key_numbers({"ESD_words_main": nmain, "ESD_words_abstract": nabs, "ESD_words_total_incl_refs": total_words,
                        "ESD_n_references": len(order)})
    (OUT / "Manuscript" / "Manuscript_anonymised.md").write_text(f"# {TITLE}\n\n" + body, encoding="utf-8")

    # ------------------------------------------------------------------ Word writer (Springer manuscript style)
    import docx
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_BREAK
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt
    import latex2mathml.converter as l2m
    from lxml import etree
    XSL = etree.XSLT(etree.parse(r"C:/Program Files/Microsoft Office/root/Office16/MML2OMML.XSL"))
    J, C, L = WD_ALIGN_PARAGRAPH.JUSTIFY, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT
    TEXT_W = 21.0 - 5.0
    SUBRE = re.compile(r"(?<![A-Za-z0-9/])([A-Za-z]{1,2}0?)_(max|min|mean|proc|mod|obs|ij|[A-Za-z0-9](?:,[a-z])?)(?![A-Za-z0-9_])")

    def new_doc(line_numbers=True):
        D = docx.Document()
        sec = D.sections[0]
        sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
        sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Cm(2.5)
        st = D.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(12)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        fp = sec.footer.paragraphs[0]; fp.alignment = C
        r_ = fp.add_run()
        for t, txt in (("begin", None), (None, "PAGE"), ("end", None)):
            el = OxmlElement("w:fldChar" if t else "w:instrText")
            if t:
                el.set(qn("w:fldCharType"), t)
            else:
                el.set(qn("xml:space"), "preserve"); el.text = txt
            r_._r.append(el)
        if line_numbers:
            sp = sec._sectPr
            ln = sp.makeelement(qn("w:lnNumType"), {qn("w:countBy"): "1", qn("w:restart"): "continuous"})
            sp.append(ln)
        return D

    def fmt(p, align=J, ls=1.5, sb=0, sa=6, fi=None, li=None):
        pf = p.paragraph_format
        p.alignment = align; pf.line_spacing = ls; pf.space_before = Pt(sb); pf.space_after = Pt(sa)
        if fi is not None:
            pf.first_line_indent = Cm(fi)
        if li is not None:
            pf.left_indent = Cm(li)
        return p

    def runs(p, text, size=None, bold=None, subs=True):
        for part in re.split(r"(\*\*[^*]+\*\*|(?<!\\)\*[^*]+\*|`[^`]+`|\^[^^]+\^)", text):
            if not part:
                continue
            kind, body_ = None, part
            if part.startswith("**"):
                kind, body_ = "b", part[2:-2]
            elif part.startswith("^") and part.endswith("^"):
                kind, body_ = "sup", part[1:-1]
            elif part.startswith("*") and part.endswith("*") and len(part) > 2:
                kind, body_ = "i", part[1:-1]
            elif part.startswith("`"):
                body_ = part[1:-1]
            pieces = SUBRE.split(body_) if subs else [body_]
            for j, t_ in enumerate(pieces):
                if not t_:
                    continue
                if subs and j % 3 == 1:
                    rr = p.add_run(t_)
                elif subs and j % 3 == 2:
                    rr = p.add_run(t_); rr.font.subscript = True
                else:
                    rr = p.add_run(t_)
                rr.bold = True if (kind == "b" or bold) else None
                rr.italic = True if kind == "i" else None
                if kind == "sup":
                    rr.font.superscript = True
                if size:
                    rr.font.size = Pt(size)
        return p

    def equation(D, tex, num):
        p = fmt(D.add_paragraph(), L, 1.0, 6, 6)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W / 2), WD_TAB_ALIGNMENT.CENTER)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
        p.add_run("\t"); p._p.append(XSL(etree.fromstring(l2m.convert(tex).encode())).getroot()); p.add_run(f"\t({num})")

    def table(D, rows, size=9):
        t = D.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"; t.alignment = 1
        for a, row in enumerate(rows):
            for b, cell in enumerate(row):
                c = t.cell(a, b); c.text = ""
                runs(fmt(c.paragraphs[0], L, 1.0, 0, 0), cell, size, True if a == 0 else None)
        # column widths proportional to content length (header words count less), so long labels get room
        lens = [max(max((len(r[b]) for r in rows[1:]), default=4), int(max(len(w) for w in rows[0][b].split()) * 1.5) + 2)
                for b in range(len(rows[0]))]
        lens = [min(max(x, 9), 32) for x in lens]
        t.autofit = False
        for b, x in enumerate(lens):
            w = Cm(TEXT_W * x / sum(lens))
            for a in range(len(rows)):
                t.cell(a, b).width = w
        fmt(D.add_paragraph(), J, 1.0, 0, 6)

    def render(D, md, fig_dir=FIG):
        lines = md.splitlines(); section = None; i = 0
        while i < len(lines):
            ln = lines[i]
            if ln.startswith("# "):
                runs(fmt(D.add_paragraph(), L, 1.15, 0, 12), ln[2:].strip(), 14, True)
            elif ln.startswith("## "):
                section = ln[3:].strip()
                runs(fmt(D.add_paragraph(), L, 1.5, 12, 6), section, None, True)
            elif ln.startswith("**Keywords**"):
                p = fmt(D.add_paragraph(), J, 1.5, 6, 12)
                runs(p, "**Keywords** "); runs(p, ln.replace("**Keywords**", "").strip(), subs=False)
            elif ln.startswith("$$"):
                m = re.match(r"\$\$(.*)\$\$\s*\((\d+)\)", ln); equation(D, m.group(1), m.group(2))
            elif ln.startswith("!["):
                m = re.match(r"!\[(.*)\]\((.*)\)", ln)
                pth = (MAN / m.group(2)).resolve()
                if pth.exists():
                    pic = fmt(D.add_paragraph(), C, 1.0, 6, 3); pic.paragraph_format.keep_with_next = True
                    pic.add_run().add_picture(str(pth), width=Cm(TEXT_W - 0.6))
                runs(fmt(D.add_paragraph(), J, 1.0, 0, 12), m.group(1), 10)
            elif ln.startswith("**Table"):
                runs(fmt(D.add_paragraph(), J, 1.0, 6, 4), ln, 10)
            elif ln.startswith("|"):
                rows = []
                while i < len(lines) and lines[i].startswith("|"):
                    if not re.match(r"^\|[-| ]+\|$", lines[i]):
                        rows.append([c.strip() for c in lines[i].strip("|").split("|")])
                    i += 1
                table(D, rows); continue
            elif section == "References" and ln.strip():
                runs(fmt(D.add_paragraph(), L, 1.0, 0, 4, fi=-0.635, li=0.635), ln, 11, subs=False)
            elif section == "Statements and Declarations" and ln.strip():
                runs(fmt(D.add_paragraph(), J, 1.5, 0, 6), ln)
            elif ln.strip():
                prev = next((l for l in reversed(lines[:i]) if l.strip()), "")
                cont = prev.startswith("$$") and ln[:1].islower()
                first = section not in ("Abstract",) and not cont
                runs(fmt(D.add_paragraph(), J, 1.5, 0, 6, fi=0.635 if first else None), ln)
            i += 1

    def to_pdf(path):
        r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                            r"D:\Papers\shared_tools\docx_to_pdf.ps1", "-Paths", str(path)], capture_output=True, text=True, timeout=900)
        if path.with_suffix(".pdf").exists():
            R.out(path.with_suffix(".pdf"))
        else:
            R.note(f"PDF failed for {path.name}: {r.stdout[-200:]} {r.stderr[-200:]}")

    # ---- Online Resource 1 content (Tables S1-S5, Figs. S1-S2), all values read from results/
    ts1 = SUPP[SUPP.index("**Table S1.**"):SUPP.index("![**Fig. S1")].strip()
    ts1 = ts1.replace("**Table S1.** GCM skill (district medians, 1985–2014) and ensemble weights.",
                      "**Table S1** Skill of the 33 CMIP6 models against observations (district medians, 1985–2014) and ensemble weights. "
                      "KGE, Kling–Gupta efficiency of monthly precipitation (P) and reference evapotranspiration (ET0); Perkins score, "
                      "skill score of the daily wet-day rainfall distribution; S_proc, process skill; rank, compromise-programming rank; "
                      "weight, skill- and independence-based ensemble weight")

    def num(x, d=0):
        if pd.isna(x):
            return "–"
        return f"{x:.{d}f}" if d else f"{x:.0f}"
    q = pd.read_csv(RES / "qdm_split_sample_interleaved_summary.csv")
    ts2 = pd.DataFrame({"Variable": q["var"].map({"pr": "Precipitation", "et0": "ET0"}),
                        "Series": q["version"].map({"raw": "Raw NEX-GDDP-CMIP6", "qdm": "Bias-adjusted (QDM)"}),
                        "Annual bias (%)": q.annual_bias_pct_median.map(lambda x: num(x, 1)),
                        "Absolute annual bias (%)": q.annual_abs_bias_pct_median.map(lambda x: num(x, 1)),
                        "Wet-day frequency bias (%)": q.wetday_freq_bias_pct_median.map(lambda x: num(x, 1)),
                        "Absolute 95th-percentile bias (%)": q.p95_abs_bias_pct_median.map(lambda x: num(x, 1))})
    o = pd.read_csv(RES / "out_of_sample_2015_2025.csv")
    MN = {"D50": "D50 (days)", "d_D50": "ΔD50", "CDD": "CDD (days)", "d_CDD": "ΔCDD", "Rx5day": "Rx5day (mm)", "d_Rx5day": "ΔRx5day",
          "prcptot": "Annual precipitation (mm)", "d_prcptot": "ΔAnnual precipitation"}
    ts3 = pd.DataFrame({"Metric": o["metric"].map(lambda m: MN.get(m, m.replace("_", " "))),
                        "Districts inside 5–95% range (%)": (o.coverage_5_95 * 100).map(lambda x: num(x)),
                        "Spatial correlation r": o.spatial_r.map(lambda x: num(x, 2)),
                        "Observed median": o.obs_median.map(lambda x: num(x, 2)),
                        "Model median": o.model_median.map(lambda x: num(x, 2))})
    sv = pd.read_csv(RES / "sensitivity_summary.csv")
    sv["variant"] = (sv["variant"].str.replace("stylised", "stylized")
                     .str.replace("(CHIRPS, HG-SPEI, weights, 80%/FDR 0.05)",
                                  "(CHIRPS, Hargreaves SPEI, skill weights, 80% agreement, FDR 0.05)", regex=False))
    ts4 = pd.DataFrame({"Variant": sv.variant, "GWL": sv.window.map({"gwl2.0": "+2 °C", "gwl3.0": "+3 °C"}),
                        "Paradox": sv.paradox.map(num),
                        "WYD SPEI": sv.wetter_yet_drier_spei.map(num),
                        "WYD SSI": sv.wetter_yet_drier_ssi.map(num),
                        "EF decline": sv.EF_robust_down.map(num),
                        "Median ΔEF (pp)": sv.median_dEF_pp.map(lambda x: num(x, 2))})
    figs = re.findall(r"!\[.*\]\(.*\)", SUPP)
    fig_md = "\n\n".join(re.sub(r"!\[\*\*Fig\. (S\d+)\.\*\*\s*(.*)\]\((.*)\)",
                                lambda m: f"![**Fig. {m.group(1)}** {m.group(2).rstrip('. ')}]({m.group(3)})", f) for f in figs)
    md_t = ns["md_table"]
    esm = us(f"""## Contents

This Online Resource supports the article. It contains Table S1 (skill and weights of the CMIP6 models), Table S2 (sensitivity of the headline counts to methodological choices), Table S3 (split-sample validation of the bias adjustment), Table S4 (out-of-sample evaluation against the observed decade 2015–2025) and Figs. S1–S2. District-level results are provided in Online Resource 2 (Excel workbook; sheets listed in Table S5).

## Model evaluation and weighting

{ts1}

## Sensitivity analysis

**Table S2** Sensitivity of the headline district counts to methodological choices. Columns give the number of districts classified as paradox, wetter yet drier by SPEI-3 (WYD SPEI) or by soil moisture (WYD SSI), and with a robust decline in the effective-rainfall fraction (EF decline), and the median change in that fraction (ΔEF), at each global warming level (GWL). Each variant changes one choice relative to the reference configuration; – indicates a quantity that the variant does not affect or that was not recomputed for it. S_max, soil-water storage capacity; RR, runoff ratio; SSI, standardized soil-moisture index; pp, percentage points

{md_t(ts4)}
## Validation of the bias adjustment

**Table S3** Split-sample validation of daily quantile delta mapping (QDM). Odd years of 1985–2014 were used for calibration and even years for evaluation; values are district medians, across models, of the bias relative to observations (CHIRPS precipitation; ERA5-Land-based ET0). A chronological split (1985–1999 versus 2000–2014) is not used as the primary test because CHIRPS wet-day frequency itself shifts by about 21% between the two halves

{md_t(ts2)}
## Out-of-sample evaluation, 2015–2025

**Table S4** Evaluation of the SSP2-4.5 ensemble against the observed decade 2015–2025, which was not used for bias adjustment or weighting. Coverage is the share of the 160 districts whose observed value lies within the ensemble 5–95% range; Δ denotes the change relative to 1985–2014

{md_t(ts3)}
## Supplementary figures

{fig_md}

## District-level results (Online Resource 2)

**Table S5** Sheets of Online Resource 2 (Excel workbook)

| Sheet | Content |
|---|---|
| district_policy | District typology, hazard and vulnerability tiers, changes at +2 °C and recommended interventions |
| paradox_classes | Paradox classification per district, warming level or period, and scenario |
| risk | Hazard, exposure, vulnerability and risk, quintiles and LISA clusters per epoch and scenario |
| storage_gap | Storage stress test: change in drought months and storage gap per district |
| gcm_weights | CMIP6 model skill and ensemble weights |
""")
    ESM_MD = esm
    # ---- 1. anonymised manuscript
    D = new_doc()
    render(D, f"# {TITLE}\n\n" + body)
    D.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    render(D, "# Online Resource 1: Supplementary information\n\n" + ESM_MD)
    D.core_properties.author = ""; D.core_properties.last_modified_by = ""; D.core_properties.title = TITLE
    D.core_properties.comments = ""
    p_man = OUT / "Manuscript" / "Manuscript_anonymised.docx"
    D.save(p_man); R.out(p_man); to_pdf(p_man)

    # ---- 1b. tables as separate editable Word files (Tables/Table1.docx ... ; Tables/Supplementary/TableS1.docx ...)
    def table_blocks(md):
        out, lines, i = [], md.splitlines(), 0
        while i < len(lines):
            m = re.match(r"\*\*Table (S?\d+)\*\*", lines[i])
            if m:
                j = i + 1
                while j < len(lines) and not lines[j].startswith("|"):
                    j += 1
                k = j
                while k < len(lines) and lines[k].startswith("|"):
                    k += 1
                out.append((m.group(1), lines[i] + "\n\n" + "\n".join(lines[j:k]) + "\n"))
                i = k
            else:
                i += 1
        return out
    TB = OUT / "Tables"
    (TB / "Supplementary").mkdir(parents=True, exist_ok=True)
    main_md = body[:body.index("## References")]
    all_main = new_doc(line_numbers=False)
    blocks = table_blocks(main_md)
    for n, md_ in blocks:
        Dt = new_doc(line_numbers=False); render(Dt, md_)
        pt = TB / f"Table{n}.docx"; Dt.save(pt); R.out(pt)
        render(all_main, md_)
    all_main.save(TB / "All_main_tables.docx"); R.out(TB / "All_main_tables.docx"); to_pdf(TB / "All_main_tables.docx")
    all_s = new_doc(line_numbers=False)
    for n, md_ in table_blocks(ESM_MD):
        Dt = new_doc(line_numbers=False); render(Dt, md_)
        pt = TB / "Supplementary" / f"Table{n}.docx"; Dt.save(pt); R.out(pt)
        render(all_s, md_)
    all_s.save(TB / "Supplementary" / "All_supplementary_tables.docx"); R.out(TB / "Supplementary" / "All_supplementary_tables.docx")
    assert len(blocks) == 4, [b[0] for b in blocks]

    # ---- 2. title page (identifying information)
    T = new_doc(line_numbers=False)
    runs(fmt(T.add_paragraph(), L, 1.15, 0, 14), TITLE, 15, True)
    p = fmt(T.add_paragraph(), L, 1.15, 0, 6)
    for j, (nm, af, corr) in enumerate(AUTHORS):
        runs(p, nm, 12); rr = p.add_run(af + ("†" if corr else "")); rr.font.superscript = True
        if j < len(AUTHORS) - 1:
            p.add_run(", ")
    for a_, txt in AFFIL.items():
        q = fmt(T.add_paragraph(), L, 1.15, 0, 3); rr = q.add_run(a_); rr.font.superscript = True; rr.font.size = Pt(10)
        rr = q.add_run(txt); rr.font.size = Pt(10)
    q = fmt(T.add_paragraph(), L, 1.15, 0, 3); rr = q.add_run("†"); rr.font.superscript = True; rr.font.size = Pt(10)
    rr = q.add_run(f"Corresponding author: {CORR[0]}. E-mail: {CORR[1]}"); rr.font.size = Pt(10)
    for nm, oid in ORCID.items():
        runs(fmt(T.add_paragraph(), L, 1.15, 0, 2), f"ORCID ({nm}): https://orcid.org/{oid}", 10)
    tp = f"""
**Article type** Original Paper

**Word count** Main text {nmain:,} words; abstract {nabs} words; main text, declarations and references {total_words:,} words (journal limit 12,000); 4 tables; 9 figures; {len(order)} references.

**Acknowledgments** We thank the providers of the data used in this study: the World Climate Research Programme and the CMIP6 modeling groups, NASA for NEX-GDDP-CMIP6, the Climate Hazards Center at the University of California, Santa Barbara for CHIRPS, the European Centre for Medium-Range Weather Forecasts and the Copernicus Climate Change Service for ERA5-Land, the European Space Agency for WorldCover, ISRIC – World Soil Information for SoilGrids, Wang and colleagues for the SSP population grids, the Pakistan Bureau of Statistics for census and survey data, and Meta Data for Good for the relative wealth index.

**Funding** The authors declare that no funds, grants, or other support were received during the preparation of this manuscript.

**Competing interests** The authors have no relevant financial or non-financial interests to disclose.

**Author contributions** Conceptualization: Owais Ali, Muhammad Shahid Iqbal; Methodology: Owais Ali; Software: Owais Ali; Formal analysis and investigation: Owais Ali; Visualization: Owais Ali; Writing – original draft preparation: Owais Ali; Writing – review and editing: Muhammad Shahid Iqbal, Owais Ali; Supervision: Muhammad Shahid Iqbal. All authors read and approved the final manuscript.

**Data availability** All input data are openly available from their providers (listed in the manuscript). The district-level datasets generated in this study are provided as Online Resource 2 and archived at {REPO_URL}.

**Code availability** The complete analysis pipeline (Python 3.12), configuration, run logs and derived district tables are available at {REPO_URL} under the MIT License.

**Ethics approval, consent to participate, consent to publish** Not applicable.

**Use of generative AI** A large language model (Claude, Anthropic) assisted with code development, figure preparation and language editing under the authors' direction; this is documented in the Methods. The authors take full responsibility for the content.
"""
    for ln in tp.strip().splitlines():
        if ln.strip():
            runs(fmt(T.add_paragraph(), J, 1.3, 0, 8), ln, 11)
    p_tp = OUT / "Title_Page" / "Title_Page.docx"
    T.core_properties.title = TITLE; T.core_properties.author = "Owais Ali; Muhammad Shahid Iqbal"
    T.save(p_tp); R.out(p_tp); to_pdf(p_tp)

    # ---- 3. Online Resource 1 (anonymised): Table S1, Fig. S1, Fig. S2
    E = new_doc(line_numbers=False)
    runs(fmt(E.add_paragraph(), L, 1.15, 0, 4), "Online Resource 1", 14, True)
    runs(fmt(E.add_paragraph(), L, 1.15, 0, 12), f"Supplementary information for: {TITLE}", 11)
    render(E, esm)
    p_esm = OUT / "Online_Resources" / "Online_Resource_1.docx"
    E.save(p_esm); R.out(p_esm); to_pdf(p_esm)

    # ---- 4. Online Resource 2: district workbook (anonymised)
    PT = pd.read_csv(POL / "district_policy_table.csv", index_col=0)
    RK = pd.read_csv(RES / "risk_district.csv"); PC_ = pd.read_csv(RES / "paradox_classification.csv")
    GAP = pd.read_csv(POL / "adaptation_storage_gap.csv"); GCM = pd.read_csv(RES / "gcm_skill_weights.csv")
    readme = pd.DataFrame({"sheet": ["district_policy", "paradox_classes", "risk", "storage_gap", "gcm_weights"],
                           "content": ["District typology, hazard/vulnerability tiers, changes at +2 °C, recommended interventions",
                                       "Paradox classification per district, window (warming level or period) and scenario",
                                       "Hazard, exposure, vulnerability, risk, quintiles and LISA clusters per epoch and scenario",
                                       "Storage stress test: drought-month change and storage gap per district",
                                       "CMIP6 model skill and ensemble weights"]})
    p_xl = OUT / "Online_Resources" / "Online_Resource_2_district_results.xlsx"
    with pd.ExcelWriter(p_xl) as xw:
        readme.to_excel(xw, "README", index=False)
        PT.to_excel(xw, "district_policy"); PC_.to_excel(xw, "paradox_classes", index=False)
        RK.to_excel(xw, "risk", index=False); GAP.to_excel(xw, "storage_gap", index=False); GCM.to_excel(xw, "gcm_weights", index=False)
    R.out(p_xl)

    # ---- 5. figures (named Fig1..Fig9; EPS + TIFF 600 dpi) and supplementary figures
    for f in sorted((FIG / "ESD").glob("Fig*.*")):
        dst = OUT / ("Online_Resources" if f.stem.startswith("FigS") else "Figures") / f.name
        shutil.copy2(f, dst)
    R.inp(FIG / "ESD"); R.out(OUT / "Figures")
    (OUT / "Figures" / "Figure_information.txt").write_text(
        "Figures 1-9 for 'Why future floods will not end drought in Pakistan'.\n"
        "Created with Python 3.12 / matplotlib 3.9 (geopandas for maps). Lettering: Arial (embedded in EPS).\n"
        "Formats: EPS (vector, fonts embedded) and TIFF (RGB, LZW, 600 dpi, 174 mm wide; combination art).\n"
        "Captions are included in the manuscript text file, not in the figure files.\n"
        "Maps: district boundaries OCHA COD-AB 2022; country outlines and rivers Natural Earth (public domain).\n", encoding="utf-8")

    # ---- 6. cover letter (not anonymised)
    CL = new_doc(line_numbers=False)
    cl = f"""**Owais Ali** and **Muhammad Shahid Iqbal**
Department of Space Science, Institute of Space Technology, Islamabad, Pakistan

30 November 2026

To: {ESD_EDITORS}
Environment Systems and Decisions, Springer Nature

Dear Editors,

On behalf of my co-author, I am pleased to submit our manuscript “{TITLE}” for consideration as an Original Paper in the journal collection hosted by Environment Systems and Decisions.

In 2022, record floods submerged one-third of Pakistan; by 2024–2025, the same provinces were in drought. Our study asks whether this flood–drought paradox will intensify under warming, who will bear the resulting risk, and what decisions can break it. Using {ki('GCM_n')} bias-adjusted CMIP6 models across all 160 districts, an observed runoff function and a calibrated soil-water model, we show that flood indicators and atmospheric drought intensify together in {ki('H2_gwl2.0_n_paradox')} districts at 2 °C of warming, that rainfall becomes less effective at recharging soils in {ki('H3_gwl2.0_n_EF_robust_down')} districts, and that a 2022-to-2025-type sequence becomes {k2('H4_SPEI3_vs1951_1984_gwl2.0_PR_national')}–{k2('H4_SPEI3_gwl2.0_PR_national')} times as likely.

We believe the paper fits the scope of Environment Systems and Decisions because it links environmental-system projections to risk, resilience and decisions. It translates the projections into decision-ready outputs for planners and financiers: a district action typology ({ki('POL_n_Store_and_recharge')} store-and-recharge and {ki('POL_n_Dual_urgent')} dual-urgent districts), automated district risk briefs, a storage stress test that sizes managed aquifer recharge, and an alignment of the results with Pakistan's policy instruments and adaptation-finance channels. These outputs speak directly to the question of who bears environmental risk and how decisions under pressure should allocate scarce adaptation resources.

The manuscript has been prepared for double-blind review. The anonymised manuscript, figures and online resources contain no identifying information; author details, acknowledgments and the code repository link are given on the separate title page. All data are openly available, and the complete code and derived district datasets are archived in a public repository.

We confirm that this work is original, has not been published elsewhere and is not under consideration by another journal. Both authors have approved the manuscript and agree with its submission. The authors have no competing interests to declare. The use of a large language model as a programming and writing aid is documented in the Methods.

Correspondence should be addressed to the corresponding author, {CORR[0]} ({CORR[1]}).

Thank you for considering our manuscript.

Yours sincerely,

Owais Ali (submitting author), on behalf of both authors
Department of Space Science, Institute of Space Technology, Islamabad, Pakistan
"""
    for ln in cl.splitlines():
        runs(fmt(CL.add_paragraph(), L if (not ln or len(ln) < 90) else J, 1.15, 0, 4 if len(ln) < 90 else 8), ln, 11)
    p_cl = OUT / "Cover_Letter" / "Cover_Letter.docx"
    CL.save(p_cl); R.out(p_cl); to_pdf(p_cl)

    # ---- 7. supplementary material as one zip (anonymised content only)
    import zipfile
    pz = OUT / "Supplementary_Material.zip"
    members = [(OUT / "Online_Resources" / f, f"Online_Resource_1/{f}") for f in
               ("Online_Resource_1.docx", "Online_Resource_1.pdf", "FigS1.eps", "FigS1.tif", "FigS2.eps", "FigS2.tif")]
    members += [(OUT / "Online_Resources" / "Online_Resource_2_district_results.xlsx", "Online_Resource_2/Online_Resource_2_district_results.xlsx")]
    members += [(f, f"Supplementary_Tables/{f.name}") for f in sorted((OUT / "Tables" / "Supplementary").glob("*.docx"))]
    readme_txt = ("Supplementary material for: " + TITLE + "\n\n"
                  "Online_Resource_1/  Supplementary information: Tables S1-S5 and Figs. S1-S2 (Word and PDF);\n"
                  "                    Fig. S1 and Fig. S2 as EPS (vector) and TIFF (600 dpi)\n"
                  "Online_Resource_2/  District-level results (Excel workbook; sheets described in Table S5)\n"
                  "Supplementary_Tables/  Tables S1-S5 as separate editable Word files\n")
    with zipfile.ZipFile(pz, "w", zipfile.ZIP_DEFLATED) as z:
        for src_, arc in members:
            assert src_.exists(), src_
            z.write(src_, arc)
        z.writestr("README.txt", readme_txt)
    R.out(pz)

    R.note(f"ESD package: main text {nmain} words, abstract {nabs} words, total with references {total_words}, "
           f"{len(order)} references (Springer style)")
