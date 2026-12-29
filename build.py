"""Build Meshverse.

    pip install markdown-it-py
    python3 build.py            # writes dist/
    python3 build.py --pull     # get the newest course content from GitHub first
"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from builder.a2z import A2ZCourse
from builder.core import NotesCourse, plain
from builder.infra import InfraCourse
from builder.sde import SdeCourse

HERE = Path(__file__).resolve().parent
DIST = HERE / "dist"
REPOS = [("infra", InfraCourse, "https://github.com/mehwishzahidd/Zero-to-Hero"),
         ("sde", SdeCourse, "https://github.com/mehwishzahidd/swe-roadmap-2026")]


def dump(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def fetch(cid, url, pull):
    folder = HERE / "repos" / cid
    if not folder.exists():
        subprocess.run(["git", "clone", "-q", "--depth", "1", url, str(folder)], check=True)
    elif pull:
        subprocess.run(["git", "-C", str(folder), "pull", "-q", "--ff-only"], check=True)
    return folder


def search_rows(course):
    """[title, where, route, text]: headings plus the start of each page, to keep the file small."""
    def text(page):
        heads = " · ".join(plain(h) for h in re.findall(r"<h[2-4][^>]*>(.*?)</h[2-4]>", page, re.S))
        return heads + " " + plain(page)[:1600]

    rows, meta = [], course.meta
    for u in meta["units"]:
        where = f"{u['kind']} {u['label']} · {u['title']}" if u.get("kind") else u["title"]
        for p in u["lessons"]:
            data = course.chunks[u["id"]][p["id"]]
            title = u["title"] if p["id"] == "overview" else p["title"]
            rows.append([title, where, f"c/{course.id}/{u['id']}/{p['id']}", text(data["html"]) + data.get("code", "")[:1500]])
    for g in meta["guides"]:
        rows.append([g["title"], "Reference", f"c/{course.id}/guides/{g['id']}", text(course.chunks["guide-" + g["id"]])])
    for p in meta["projects"]:
        for t in course.chunks["project-" + p["id"]]:
            if "html" in t:
                rows.append([p["title"], f"Project · {t['title']}", f"projects/{course.id}/{p['id']}/{t['id']}", text(t["html"])])
    return rows


def main():
    courses = [A2ZCourse("a2z", HERE / "data")] + [cls(cid, fetch(cid, url, "--pull" in sys.argv), url) for cid, cls, url in REPOS]
    own = HERE / "my-courses"
    courses += [NotesCourse(p.name, p) for p in sorted(own.iterdir()) if p.is_dir()] if own.exists() else []
    glossary = []
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(HERE / "static", DIST)
    for c in courses:
        c.build()
        if c.id == "infra":
            glossary = c.build_glossary()
        folder = DIST / "content" / c.id
        folder.mkdir(parents=True)
        for name, data in {**c.chunks, "search": search_rows(c)}.items():
            (folder / f"{name}.js").write_text(f"LOADED({json.dumps(c.id + '/' + name)},{dump(data)})", encoding="utf-8")
    catalog = {"courses": [{"id": c.id, **c.meta} for c in courses], "glossary": glossary}
    (DIST / "catalog.js").write_text(f"window.CATALOG={dump(catalog)};", encoding="utf-8")
    # Version the file links so browsers never show stale pages after an update.
    stamp = hashlib.sha1(b"".join(p.read_bytes() for p in sorted(DIST.rglob("*")) if p.is_file())).hexdigest()[:8]
    index = (DIST / "index.html").read_text(encoding="utf-8")
    (DIST / "index.html").write_text(index.replace("__V__", stamp), encoding="utf-8")
    for c in courses:
        print(f"{c.meta['title']}: {len(c.meta['units'])} units, {sum(len(u['lessons']) for u in c.meta['units'])} pages, "
              f"{len(c.meta['projects'])} projects")


if __name__ == "__main__":
    main()
