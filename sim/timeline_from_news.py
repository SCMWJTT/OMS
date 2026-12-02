#!/usr/bin/env python3
"""Builds timeline/moments.csv (ONE Data Standard Part G) for a pack from the news stories and highlights people wrote.

  python3 sim/timeline_from_news.py ace-default

Each Markdown story or highlight becomes one moment (source "news"); the story's front matter gives the date, site, element,
importance and links. Word stories are listed by their file name and date. Briefs are not written for these: the story is the brief."""
import csv, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLS = ["moment_id", "date", "type", "importance", "tone", "site", "element", "title", "summary", "links", "brief", "source", "story"]


def front(path):
    text = open(path, encoding="utf-8").read()
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if not m: return {}, text
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1); fm[k.strip()] = v.strip()
    return fm, m.group(2)


def main():
    pack = sys.argv[1] if len(sys.argv) > 1 else "ace-default"
    base = os.path.join(ROOT, "packs", pack)
    rows = []
    for folder, kind in (("news", "story"), ("highlights", "highlight")):
        d = os.path.join(base, folder)
        if not os.path.isdir(d): continue
        for f in sorted(os.listdir(d)):
            p = os.path.join(d, f)
            if f.endswith(".md") and f != "README.md":
                fm, body = front(p)
                links = [x.strip() for x in fm.get("links", "").strip("[]").split(",") if x.strip()]
                for k, pre in (("process", "PRS"), ("ci", "CI"), ("kpi", "KPI")):
                    if fm.get(k): links.append(f"{pre}:{fm[k]}")
                first = re.sub(r"\s+", " ", body.strip().split("\n\n")[0])[:240]
                rows.append(dict(date=fm.get("date", f[:10]), type="milestone" if kind == "highlight" else "company", importance=fm.get("importance", "2"),
                                 tone="good" if kind == "highlight" else "neutral", site=fm.get("site", "ACE"), element=fm.get("element", ""),
                                 title=fm.get("title", f), summary=fm.get("standfirst", first), links="; ".join(links), brief="", source="news",
                                 story=f"{folder}/{f}"))
            elif f.endswith(".docx") and re.match(r"\d{4}-\d{2}-\d{2}", f):
                rows.append(dict(date=f[:10], type="company", importance="2", tone="neutral", site="ACE", element="", title=f[11:-5].replace("-", " ").capitalize(),
                                 summary="Word story", links="", brief="", source="news", story=f"{folder}/{f}"))
    rows.sort(key=lambda r: r["date"]); seq = {}
    for r in rows:
        y = r["date"][:4]; seq[y] = seq.get(y, 0) + 1; r["moment_id"] = f"MOM-{y}-{seq[y]:03d}"
    os.makedirs(os.path.join(base, "timeline"), exist_ok=True)
    with open(os.path.join(base, "timeline", "moments.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS); w.writeheader(); w.writerows(rows)
    print(f"{pack}: {len(rows)} moments from news and highlights")


if __name__ == "__main__":
    main()
