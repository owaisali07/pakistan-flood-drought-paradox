"""Author-year (Elsevier Harvard) citations and reference list, in the style of the Paper 9 manuscript.

Parses the verified IEEE-formatted reference strings (shared_tools REFS + EXTRA_REFS) into authors / year / title /
journal / volume / issue / pages / DOI and renders:
  in text   (Pendergrass and Knutti, 2018; Giorgi et al., 2011)   or narrative   Swain et al. (2025)
  list      Surname, I., Surname, I., Year. Title. Journal Vol (Issue), pages. https://doi.org/...
Institutional / web sources (POLICY) carry their own author, year and entry; years are not invented (n.d. if unknown).
"""
import re

POLICY = {  # key: (in-text author, year, reference entry)
    "nap2023": ("MoCC&EC", "2023", "MoCC&EC (Ministry of Climate Change & Environmental Coordination), 2023. National Adaptation Plan Pakistan. Government of Pakistan, Islamabad. https://unfccc.int/sites/default/files/resource/National_Adaptation_Plan_Pakistan.pdf"),
    "nwp2018": ("Government of Pakistan", "2018", "Government of Pakistan, 2018. National Water Policy. Ministry of Water Resources, Islamabad. https://lpr.adb.org/sites/default/files/resource/619/pakistan-national-water-policy-april-2018-final-3.pdf"),
    "nfpp4": ("Federal Flood Commission", "2017", "Federal Flood Commission, 2017. National Flood Protection Plan-IV (2015–2025). Ministry of Water Resources, Islamabad. https://ffc.gov.pk/national-flood-protection-plan-iv/"),
    "ndp": ("MoCC&EC", "n.d.", "MoCC&EC (Ministry of Climate Change & Environmental Coordination), n.d. National Drought Plan 2025–2035 (short version). Government of Pakistan, Islamabad. https://mocc.gov.pk/SiteImage/Misc/files/NDP_ShortVersion.pdf"),
    "ndma2010": ("Government of Pakistan", "2010", "Government of Pakistan, 2010. National Disaster Management Act 2010 (Act No. XXIV of 2010). https://leap.unep.org/en/countries/pk/national-legislation/national-disaster-management-act-2010-act-no-xxiv-2010"),
    "livingindus": ("Dawn", "2022", "Dawn, 2022. [News report on the launch of the Living Indus initiative.] https://www.dawn.com/news/1712688"),
    "gcf207": ("GCF", "2023", "GCF (Green Climate Fund), 2023. FP207: Recharge Pakistan. https://www.greenclimate.fund/project/fp207"),
    "punjabwa": ("Government of Punjab", "2019", "Government of Punjab, 2019. Punjab Water Act 2019. https://piu.punjab.gov.pk/system/files/Punjab%20Water%20Act%202019.pdf"),
    "sindhwp": ("Government of Sindh", "2023", "Government of Sindh, 2023. Sindh Water Policy 2023. https://faolex.fao.org/en/documents/LEX-FAOC220637/sindh-water-policy-2023-pak-2023"),
    "pdna2022": ("World Bank", "2022", "World Bank, 2022. Pakistan: flood damages and economic losses over USD 30 billion and reconstruction needs over USD 16 billion – new assessment. Press release, 28 October 2022. https://www.worldbank.org/en/news/press-release/2022/10/28/pakistan-flood-damages-and-economic-losses-over-usd-30-billion-and-reconstruction-needs-over-usd-16-billion-new-assessme"),
    "ndc3": ("Dawn", "2025", "Dawn, 2025. [News report on Pakistan's NDC 3.0 submission, September 2025.] https://www.dawn.com/news/1997742"),
    "cop31": ("Carbon Brief", "2026", "Carbon Brief, 2026. COP31: key outcomes agreed at the UN climate talks in Antalya. https://www.carbonbrief.org/cop31-key-outcomes-agreed-at-the-un-climate-talks-in-antalya"),
    "hauser2019": ("Hauser et al.", "2019", "Hauser, M., Engelbrecht, F., Fischer, E., 2019. Transient global warming levels for CMIP5 and CMIP6. Zenodo. https://doi.org/10.5281/zenodo.3591806"),
}


def _clean(s):
    return s.replace("*", "").strip()


def _surname_initials(name):
    toks = _clean(name).split()
    ini = [t for t in toks if re.fullmatch(r"(?:[A-Z]\.)+(?:-[A-Z]\.)?|[A-Z]\.-[A-Z]\.", t)]
    sur = [t for t in toks if t not in ini]
    return " ".join(sur), "".join(ini)


def parse(entry):
    m = re.match(r"(.*?),\s*“(.*?),?”\s*(.*)$", entry)
    if not m:
        return None
    auth, title, rest = m.groups()
    etal = "et al." in auth
    auth = re.sub(r"\*?et al\.\*?", "", auth).strip().rstrip(",")
    parts = [p.strip() for p in re.split(r",\s*and\s+|\s+and\s+|,\s*", auth) if p.strip()]
    authors = [_surname_initials(p) for p in parts]
    yr = re.findall(r"\b(19\d{2}|20\d{2})\b", re.sub(r"doi:.*$", "", rest))
    doi = re.search(r"doi:\s*(\S+?)\.?$", rest)
    jour = re.search(r"\*(.+?)\*", rest)
    vol = re.search(r"vol\.\s*([\w-]+)", rest)
    no = re.search(r"\bno\.\s*([\w–-]+)", rest.replace("Art. no.", "ART"))
    pp = re.search(r"pp\.\s*([\d–-]+)", rest)
    art = re.search(r"Art\. no\.\s*([\w.-]+)", rest)
    pub = ""
    if not jour:
        pub = re.sub(r",?\s*doi:.*$", "", rest)
        pub = re.sub(r",?\s*(19|20)\d{2}\.?$", "", pub.strip()).strip().rstrip(",.")
    return dict(authors=authors, etal=etal, year=yr[-1] if yr else "n.d.", title=title.strip().rstrip(","), pub=pub,
                journal=_clean(jour.group(1)) if jour else "", vol=vol.group(1) if vol else "",
                issue=no.group(1) if no else "", pages=pp.group(1) if pp else (art.group(1) if art else ""),
                doi=doi.group(1) if doi else "")


def cite_name(p):
    a = p["authors"]
    if p["etal"] or len(a) >= 3:
        return f"{a[0][0]} et al."
    if len(a) == 2:
        return f"{a[0][0]} and {a[1][0]}"
    return a[0][0]


def entry_text(p):
    names = ", ".join(f"{s}, {i}" for s, i in p["authors"]) + (", et al." if p["etal"] else "")
    doi = f" https://doi.org/{p['doi']}" if p["doi"] else ""
    t = p["title"] + ("" if p["title"][-1:] in "?!" else ".")
    if not p["journal"]:
        return f"{names}, {p['year']}. {t} {p['pub']}.{doi}"
    src = f"*{p['journal']}*"
    if p["vol"]:
        src += f" {p['vol']}"
    if p["issue"]:
        src += f" ({p['issue']})"
    if p["pages"]:
        src += f", {p['pages']}"
    return f"{names}, {p['year']}. {t} {src}.{doi}"


def harvardize(md, refs_ieee):
    """Replace [@a;@b] citations by author-year form; returns (md, reference list text, missing keys, cited keys)."""
    info = {}
    for key in set(re.findall(r"@([\w.-]+)", " ".join(re.findall(r"\[@[^\]]+\]", md)))):
        if key in POLICY:
            n, y, e = POLICY[key]
            info[key] = dict(name=n, year=y, entry=e, sort=(e.split(",")[0].lower(), y))
        elif key in refs_ieee:
            p = parse(refs_ieee[key])
            if p is None:
                continue
            info[key] = dict(name=cite_name(p), year=p["year"], entry=entry_text(p),
                             sort=(p["authors"][0][0].lower(), p["year"]))
    # a/b suffixes for identical author-year labels
    lab = {}
    for k, v in info.items():
        lab.setdefault((v["name"], v["year"]), []).append(k)
    for (n, y), ks in lab.items():
        if len(ks) > 1:
            for j, k in enumerate(sorted(ks, key=lambda x: info[x]["entry"])):
                info[k]["year"] = y + "abcdefgh"[j]
                info[k]["entry"] = info[k]["entry"].replace(f", {y}.", f", {y}{'abcdefgh'[j]}.", 1)
    missing, cited = [], []

    def rep(m):
        keys = [x.lstrip("@") for x in m.group(1).split(";@")]
        pre = md[max(0, m.start() - 60):m.start()].rstrip()
        out = []
        for k in keys:
            if k not in info:
                missing.append(k); out.append(k); continue
            cited.append(k)
            out.append(info[k])
        if len(keys) == 1 and keys[0] in info and pre.endswith(info[keys[0]]["name"]):
            return f"({info[keys[0]]['year']})"                                  # narrative: Swain et al. (2025)
        return "(" + "; ".join(f"{o['name']}, {o['year']}" if isinstance(o, dict) else o for o in out) + ")"
    md = re.sub(r"\s?\[@([^\]]+)\]", lambda m: (" " if not m.group(0).startswith("[") else "") + rep(m), md)
    md = re.sub(r" \(", " (", md)
    keys = sorted(set(cited), key=lambda k: info[k]["sort"])
    refs = "\n".join(info[k]["entry"] for k in keys)
    return md, refs, sorted(set(missing)), keys
