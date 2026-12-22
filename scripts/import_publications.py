#!/usr/bin/env python3
"""Create the publication pages of the site from publications.bib.

The conversion is done by the `academic` package (pip install academic);
this script only rewrites its output in the format of the theme:
structured venue, DOI, no index-term tags, "me" as site owner,
co-author names spelled out, light cite.bib.

Pages that already exist are never touched, so manual edits are safe.
Use --overwrite KEY [KEY ...] to regenerate given BibTeX keys.
"""
import argparse
import json
import re
import subprocess
import tempfile
import time
import urllib.request
from datetime import datetime
from pathlib import Path

import bibtexparser
import yaml

ROOT = Path(__file__).resolve().parent.parent
BIB = ROOT / "publications.bib"
OUT = ROOT / "content" / "publications"
OWNER = "Iudice"
BIB_DROP = {"abstract", "keywords", "url", "file", "owner", "timestamp",
            "eprint", "copyright", "urldate", "eventtitle", "eventdate",
            "eventtitleaddon", "faupublication", "peerreviewed", "cris",
            "date", "journaltitle", "pubmedid", "language"}


def split_name(name):
    """'V. U. Castrillo' -> (['V.', 'U.'], 'Castrillo')."""
    parts = name.split()
    cut = -2 if len(parts) > 2 and parts[-2] in ("Di", "De", "Blefari") else -1
    return parts[:cut], " ".join(parts[cut:])


def full_names(names):
    """Map every spelling of an author to the fullest one in the bib."""
    groups = {}
    for n in names:
        given, family = split_name(n)
        groups.setdefault((given[0][0] if given else "", family), []).append(n)
    table = {}
    for group in groups.values():
        first = {split_name(n)[0][0] for n in group
                 if split_name(n)[0]
                 and len(split_name(n)[0][0].rstrip(".")) > 1}
        if len(first) == 1:  # same initial, two people: leave as they are
            table.update(dict.fromkeys(group, max(group, key=len)))
    return table


def created(doi, year):
    """Registration date of the DOI, used when the bib has no month."""
    url = f"https://api.crossref.org/works/{doi}"
    for wait in (0, 5, 15, 30):  # Crossref limits the request rate
        time.sleep(wait)
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                y, m, d = json.load(r)["message"]["created"]["date-parts"][0]
            break
        except Exception as e:
            error = e
    else:  # offline or unknown DOI: keep January 1
        print(f"  no Crossref date for {doi}: {error}")
        return f"{year}-01-01"
    if y != int(year):
        return f"{year}-{'01-01' if y < int(year) else '12-31'}"
    return f"{y}-{m:02d}-{d:02d}"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--overwrite", nargs="*", default=[], metavar="KEY")
    args = ap.parse_args()

    parser = bibtexparser.bparser.BibTexParser(common_strings=True)
    raw = {e["ID"]: e for e in
           bibtexparser.loads(BIB.read_text("utf-8"), parser).entries}

    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["academic", "import", str(BIB), tmp, "--compact"],
                       check=True, stdout=subprocess.DEVNULL)
        pages = {}
        for md in sorted(Path(tmp).glob("*/index.md")):
            key = re.search(r"@\w+\{([^,]+),",
                            (md.parent / "cite.bib").read_text("utf-8"))[1]
            front = yaml.safe_load(md.read_text("utf-8").split("---\n")[1])
            pages[key] = (md.parent, front)
        names = full_names([a for _, f in pages.values()
                            for a in f["authors"]])

        for key, (src, front) in pages.items():
            dst = OUT / src.name
            if dst.exists() and key not in args.overwrite:
                continue
            e = raw[key]
            doi = e.get("doi", "").replace("https://doi.org/", "")
            venue = re.sub(r"^\*|\*$", "", front.get("publication", ""))
            kind = front["publication_types"]
            if "Conference Series" in venue:
                kind = ["paper-conference"]
            pub = {"name": venue}
            for ours, theirs in (("volume", "volume"), ("issue", "number")):
                if e.get(theirs):
                    pub[ours] = e[theirs]
            pages_ = e.get("pages") or e.get("article-number")
            if pages_:
                pub["pages"] = re.sub(r"(?<=\d)-+(?=[\dX])", "–", pages_)
            if e.get("publisher") and kind == ["chapter"]:
                pub["publisher"] = e["publisher"]
            if "month" in e:
                month = datetime.strptime(e["month"][:3], "%b").month
                date = f"{e['year']}-{month:02d}-01"
            elif doi:
                date = created(doi, e["year"])
            else:
                date = f"{e['year']}-01-01"
            new = {
                "title": front["title"].replace("\\&", "&"),
                "authors": ["me" if split_name(a)[1] == OWNER
                            else names.get(a, a) for a in front["authors"]],
                "date": date,
                "publication_types": kind,
                "publication": pub,
                "featured": False,
            }
            if doi:
                new["hugoblox"] = {"ids": {"doi": doi}}
            if front.get("abstract"):
                new["abstract"] = re.sub(
                    r"^ABSTRACT\s+|\\(?=[\"&%])", "", front["abstract"])
            dst.mkdir(parents=True, exist_ok=True)
            (dst / "index.md").write_text(
                "---\n" + yaml.safe_dump(new, sort_keys=False,
                                         allow_unicode=True, width=78)
                + "---\n", "utf-8")
            db = bibtexparser.bibdatabase.BibDatabase()
            db.entries = [{k: v for k, v in e.items() if k not in BIB_DROP}]
            (dst / "cite.bib").write_text(bibtexparser.dumps(db), "utf-8")
            print("written", dst.relative_to(ROOT))


if __name__ == "__main__":
    main()
