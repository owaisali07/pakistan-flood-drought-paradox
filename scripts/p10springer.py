"""Springer 'Basic' author-year citation style (Environment Systems and Decisions submission guidelines).

In text:  (Thompson 1990) · Becker and Seligman (1996) · (Abbott 1991; Barakat et al. 1995a, b; Kelso and Smith 1998)
List:     Gamelin FX, Baquet G, Berthoin S (2009) Title. Eur J Appl Physiol 105:731–738. https://doi.org/...
          Brown B, Aaron M (2001) Title. In: Smith J (ed) Book. Wiley, New York, pp 230–257
          Cartwright J (2007) Title. Publisher. URL. Accessed 26 June 2007
Journal names: ISO 4 / LTWA abbreviations without full stops.
"""
import re

import p10harvard as H

LTWA = {
    "Nat. Rev. Earth Environ.": "Nat Rev Earth Environ", "Geophys. Res. Lett.": "Geophys Res Lett", "J. Climate": "J Clim",
    "Sci. Data": "Sci Data", "Earth Syst. Sci. Data": "Earth Syst Sci Data", "Geosci. Model Dev.": "Geosci Model Dev",
    "Bull. Amer. Meteorol. Soc.": "Bull Am Meteorol Soc", "Nat. Clim. Change": "Nat Clim Chang", "Water Resour. Res.": "Water Resour Res",
    "J. Hydrol.": "J Hydrol", "Adv. Water Resour.": "Adv Water Resour", "Geogr. Anal.": "Geogr Anal",
    "Appl. Eng. Agric.": "Appl Eng Agric", "J. R. Stat. Soc. B (Methodol.)": "J R Stat Soc Ser B Methodol",
    "Proc. Natl. Acad. Sci. USA": "Proc Natl Acad Sci USA", "Commun. Earth Environ.": "Commun Earth Environ",
    "Adv. Clim. Change Res.": "Adv Clim Change Res", "Earth Syst. Environ.": "Earth Syst Environ",
    "J. Geophys. Res. Atmos.": "J Geophys Res Atmos", "Soil Sci. Soc. Am. J.": "Soil Sci Soc Am J",
    "Environ. Res.: Climate": "Environ Res Clim", "Earth’s Future": "Earths Future", "Proc. 8th Conf. Appl. Climatol.": "Proc 8th Conf Appl Climatol",
}

ACC = "Accessed 24 November 2026"
POLICY = {   # key: (in-text author, year, Springer entry) - institutional/web sources (accessed when verified)
    "nap2023": ("MoCC&EC", "2023", f"MoCC&EC (Ministry of Climate Change & Environmental Coordination) (2023) National adaptation plan Pakistan. Government of Pakistan, Islamabad. https://unfccc.int/sites/default/files/resource/National_Adaptation_Plan_Pakistan.pdf. {ACC}"),
    "nwp2018": ("Government of Pakistan", "2018", f"Government of Pakistan (2018) National water policy. Ministry of Water Resources, Islamabad. https://lpr.adb.org/sites/default/files/resource/619/pakistan-national-water-policy-april-2018-final-3.pdf. {ACC}"),
    "nfpp4": ("Federal Flood Commission", "2017", f"Federal Flood Commission (2017) National flood protection plan-IV (2015–2025). Ministry of Water Resources, Islamabad. https://ffc.gov.pk/national-flood-protection-plan-iv/. {ACC}"),
    "ndp": ("MoCC&EC", "n.d.", f"MoCC&EC (Ministry of Climate Change & Environmental Coordination) (n.d.) National drought plan 2025–2035 (short version). Government of Pakistan, Islamabad. https://mocc.gov.pk/SiteImage/Misc/files/NDP_ShortVersion.pdf. {ACC}"),
    "ndma2010": ("Government of Pakistan", "2010", f"Government of Pakistan (2010) National Disaster Management Act 2010 (Act No. XXIV of 2010). https://leap.unep.org/en/countries/pk/national-legislation/national-disaster-management-act-2010-act-no-xxiv-2010. {ACC}"),
    "livingindus": ("Dawn", "2022", f"Dawn (2022) News report on the launch of the Living Indus initiative. https://www.dawn.com/news/1712688. {ACC}"),
    "gcf207": ("GCF", "2023", f"GCF (Green Climate Fund) (2023) FP207: Recharge Pakistan. https://www.greenclimate.fund/project/fp207. {ACC}"),
    "punjabwa": ("Government of Punjab", "2019", f"Government of Punjab (2019) Punjab Water Act 2019. https://piu.punjab.gov.pk/system/files/Punjab%20Water%20Act%202019.pdf. {ACC}"),
    "sindhwp": ("Government of Sindh", "2023", f"Government of Sindh (2023) Sindh water policy 2023. https://faolex.fao.org/en/documents/LEX-FAOC220637/sindh-water-policy-2023-pak-2023. {ACC}"),
    "pdna2022": ("World Bank", "2022", f"World Bank (2022) Pakistan: flood damages and economic losses over USD 30 billion and reconstruction needs over USD 16 billion – new assessment. Press release, 28 October 2022. https://www.worldbank.org/en/news/press-release/2022/10/28/pakistan-flood-damages-and-economic-losses-over-usd-30-billion-and-reconstruction-needs-over-usd-16-billion-new-assessme. {ACC}"),
    "ndc3": ("Dawn", "2025", f"Dawn (2025) News report on Pakistan’s NDC 3.0 submission, September 2025. https://www.dawn.com/news/1997742. {ACC}"),
    "cop31": ("Carbon Brief", "2026", f"Carbon Brief (2026) COP31: key outcomes agreed at the UN climate talks in Antalya. https://www.carbonbrief.org/cop31-key-outcomes-agreed-at-the-un-climate-talks-in-antalya. Accessed 23 November 2026"),
    "hauser2019": ("Hauser et al.", "2019", "Hauser M, Engelbrecht F, Fischer E (2019) Transient global warming levels for CMIP5 and CMIP6. Zenodo. https://doi.org/10.5281/zenodo.3591806"),
    # editorial board / guest editors' work, cited where it supports the text (metadata verified via Crossref)
    "deoliveira2026": ("de Oliveira", "2026", "de Oliveira OJ (2026) Who bears the risk? Environmental decisions in a world under pressure. Environ Syst Decis 46(4):87. https://doi.org/10.1007/s10669-026-10148-0"),
    "sharma2026": ("Sharma and Rupeika-Apoga", "2026", "Sharma V, Rupeika-Apoga R (2026) Perceived vulnerability and coping efficacy in climate-driven FinTech adoption. Int Rev Econ Finance 111:105755. https://doi.org/10.1016/j.iref.2026.105755"),
    "rupeika2026": ("Rupeika-Apoga et al.", "2026", "Rupeika-Apoga R, Keksis HE, Danovi A (2026) Digital leverage for climate finance: insights from Latvia’s banking sector. In: Risk and resilience in sustainable climate finance. World Sustainability Series. Springer, Cham, pp 415–433. https://doi.org/10.1007/978-3-032-19076-5_21"),
    "kristjanpoller2025": ("Kristjanpoller and Minutolo", "2025", "Kristjanpoller W, Minutolo MC (2025) Exploring the dynamic interplay: carbon credit markets and asymmetric multifractal cross-correlations with financial assets. Fractal Fract 9(10):638. https://doi.org/10.3390/fractalfract9100638"),
}


def journal(j):
    return LTWA.get(j, j.replace(".", ""))


def cite_name(p):
    a = p["authors"]
    if p["etal"] or len(a) >= 3:
        return f"{a[0][0]} et al."
    if len(a) == 2:
        return f"{a[0][0]} and {a[1][0]}"
    return a[0][0]


def entry(p):
    names = ", ".join(f"{s} {i.replace('.', '')}" for s, i in p["authors"]) + (" et al" if p["etal"] else "")
    doi = f" https://doi.org/{p['doi']}" if p["doi"] else ""
    title = p["title"].rstrip(".")
    t = title + ("" if title[-1:] in "?!" else ".")
    if not p["journal"]:
        return f"{names} ({p['year']}) {t} {p['pub']}.{doi}".replace("..", ".")
    src = journal(p["journal"])
    if p["vol"]:
        src += f" {p['vol']}"
        if p["issue"]:
            src += f"({p['issue']})"
        if p["pages"]:
            src += f":{p['pages']}"
    elif p["pages"]:
        src += f", pp {p['pages']}"
    return f"{names} ({p['year']}) {t} {src}.{doi}"


def springerize(md, refs_ieee):
    """Replace [@a;@b] by Springer author-year citations; returns (md, reference list, missing, cited keys)."""
    info = {}
    keys_all = set(re.findall(r"@([\w.-]+)", " ".join(re.findall(r"\[@[^\]]+\]", md))))
    for key in keys_all:
        if key in POLICY:
            n, y, e = POLICY[key]
            info[key] = dict(name=n, year=y, entry=e, sort=(re.sub(r"^(de |van |von )", "", e.split(" (")[0].lower()), y))
        elif key in refs_ieee:
            p = H.parse(refs_ieee[key])
            if p is None:
                continue
            info[key] = dict(name=cite_name(p), year=p["year"], entry=entry(p), sort=(p["authors"][0][0].lower(), p["year"]))
    lab = {}
    for k, v in info.items():
        lab.setdefault((v["name"], v["year"]), []).append(k)
    for (n, y), ks in lab.items():
        if len(ks) > 1:
            for j, k in enumerate(sorted(ks, key=lambda x: info[x]["entry"])):
                info[k]["year"] = y + "abcdefgh"[j]
                info[k]["entry"] = info[k]["entry"].replace(f"({y})", f"({y}{'abcdefgh'[j]})", 1)
    missing, cited = [], []

    def rep(m):
        keys = [x.lstrip("@") for x in m.group(1).split(";@")]
        pre = md[max(0, m.start() - 60):m.start()].rstrip()
        ok = [k for k in keys if k in info]
        missing.extend(k for k in keys if k not in info)
        cited.extend(ok)
        if len(ok) == 1 and pre.endswith(info[ok[0]]["name"]):
            return f" ({info[ok[0]]['year']})"
        # group same author: (Barakat et al. 1995a, b)
        parts, seen = [], {}
        for k in ok:
            n = info[k]["name"]
            if n in seen:
                parts[seen[n]] += f", {info[k]['year']}"
            else:
                seen[n] = len(parts); parts.append(f"{n} {info[k]['year']}")
        return " (" + "; ".join(parts) + ")"
    md = re.sub(r"\s?\[@([^\]]+)\]", rep, md)
    keys = sorted(set(cited), key=lambda k: info[k]["sort"])
    return md, "\n".join(info[k]["entry"] for k in keys), sorted(set(missing)), keys
