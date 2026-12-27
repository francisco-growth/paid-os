"""The one Google Ads export reader in paid-os, for mine-search-terms, audit-google and report-google.

Google's export format: UTF-16, tab-separated, 2 title rows, a "Total: ..." row, commas in every
number, " --" blank, "> 90%" / "< 10%" as bounds. Also the '- key: value' settings reader and the one
rule for a campaign's theme. Stdlib only.
"""
import csv
import datetime as dt
import glob
import os
import re

GOOGLE = "raw/performance/google"
THEMES = ("brand", "nonbrand", "competitor")


def read_section(path, heading):
    """The '- key: value' lines under a '## <n>. <heading>' section, or None if the file or section is missing."""
    if not os.path.exists(path):
        return None
    text = open(path, encoding="utf-8").read()
    m = re.search(r"^##\s*(?:\d+\.\s*)?" + heading + r"\b[^\n]*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    if not m:
        return None
    return dict(re.findall(r"^-\s*([a-z_]+):\s*(.+?)\s*$", m.group(1), re.M))


def newest(client_dir, sub, pattern):
    files = glob.glob(os.path.join(client_dir, sub, pattern))
    return max(files, key=os.path.getmtime) if files else None


def read_google(path):
    """(title, window_text, rows). Drops every row whose first cell is blank or starts with 'Total'."""
    raw = open(path, "rb").read()
    enc = "utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    lines = raw.decode(enc).splitlines()
    title, window = lines[0].strip(), lines[1].strip()
    rows = []
    for r in csv.DictReader(lines[2:], delimiter="\t"):
        first = (next(iter(r.values())) or "").strip()
        if not first or first.lower().startswith("total"):
            continue
        rows.append({k.strip(): (v or "").strip() for k, v in r.items() if k})
    return title, window, rows


def val(v):
    """(number, bound). Commas stripped, '%' dropped, '--' -> (None, ''), '> 90%' -> (90, '>')."""
    v = (v or "").strip()
    if v in ("", "--"):
        return None, ""
    bound = v[0] if v[0] in "<>" else ""
    v = v.lstrip("<> ").replace(",", "").rstrip("%")
    try:
        return float(v), bound
    except ValueError:
        return None, ""


def window_dates(text):
    """'September 26, 2026 - October 25, 2026' -> (date, date)."""
    a, b = [x.strip() for x in text.split(" - ")]
    p = lambda x: dt.datetime.strptime(x, "%B %d, %Y").date()
    return p(a), p(b)


def theme_of(name, naming, answers):
    """(theme, note). The client's own answer first (campaign_themes: 'name = brand; name = competitor'), then
    the theme part of the name as campaign_naming orders it. Never guessed: anything else is unlabelled, and
    the note asks."""
    for pair in answers.split(";"):
        camp, _, answer = pair.rpartition("=")
        if camp.strip() == name and answer.strip().lower() in THEMES:
            return answer.strip().lower(), None
    labelled = dict(zip(naming.lower().split("_"), name.lower().split("_")))
    if labelled.get("theme") in THEMES:
        return labelled["theme"], None
    return "unlabelled", (f"ASK: is '{name}' brand, nonbrand or competitor? Its name does not say. Write the answer in "
                          "google.md Report settings, campaign_themes, then run again")
