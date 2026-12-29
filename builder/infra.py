"""Course: Infrastructure & ML Inference, from the Zero-to-Hero repo."""
import html
import re

from .core import Course, EMOJI, clean, gh_slug, md, sections

PHASES = [
    ("Foundations", "Computers, Python, algorithms and the everyday tools. Everything later stands on this.", range(0, 5)),
    ("Backend engineering", "Store data, serve it over a network, and know what the machine is doing underneath.", range(5, 9)),
    ("Systems at scale", "Many things at once, on many machines, without falling over.", range(9, 14)),
    ("ML inference", "From a single neuron to serving large models across GPUs.", range(14, 20)),
    ("Interviews and beyond", "Turn what you built into offers, then keep going.", range(20, 22)),
]
GUIDES = [  # file, route id, title, one-liner
    ("LEARNING_GUIDE.md", "learning-guide", "How to learn", "Read this first: the method, the routine and the tools to install."),
    ("PLACEMENT.md", "placement", "Where to start", "Already know some programming? Find your stage."),
    ("ROADMAP.md", "roadmap", "Full roadmap", "All 40 skill groups, the milestones and the interview rounds."),
    ("RESOURCES.md", "resources", "Top resources", "One starting point per stage."),
    ("AI_TUTOR.md", "ai-tutor", "Learning with AI", "Use Claude or ChatGPT without cheating yourself."),
    ("BUDGET.md", "budget", "Budget", "What this costs, and the free path."),
    ("YEAR_ONE_JOB.md", "year-one-job", "Getting hired", "Finding a job on the way up."),
]
PRACTICE = {"A": ("Get comfortable", "After Stage 01 or 02"), "B": ("The patterns", "During Stage 03"),
            "C": ("Interview rounds", "From Stage 09"), "D": ("Keep sharp", "From Stage 14")}
SLUGS = {19: "remove-nth-node-from-end-of-list", 104: "maximum-depth-of-binary-tree", 167: "two-sum-ii-input-array-is-sorted",
         102: "binary-tree-level-order-traversal", 1448: "count-good-nodes-in-binary-tree", 98: "validate-binary-search-tree",
         105: "construct-binary-tree-from-preorder-and-inorder-traversal", 208: "implement-trie-prefix-tree",
         211: "design-add-and-search-words-data-structure", 973: "k-closest-points-to-origin", 235: "lowest-common-ancestor-of-a-binary-search-tree",
         323: "number-of-connected-components-in-an-undirected-graph", 50: "powx-n", 230: "kth-smallest-element-in-a-bst",
         2115: "find-all-possible-recipes-from-given-supplies", 588: "design-in-memory-file-system", 1396: "design-underground-system",
         1472: "design-browser-history", 380: "insert-delete-getrandom-o1", 1851: "minimum-interval-to-include-each-query"}


def problems(text):
    """'Two Sum (1) · 3Sum (15, hard)' -> list of problem dicts."""
    text = re.sub(r"\s+", " ", text.replace("**", ""))
    found = []
    for piece in re.split(r" · | / (?=Design)|(?<=\)) and (?=[A-Z])", text):
        m = re.match(r"(.*?)\s*\((\d{1,4})\b([^)]*)\)(.*)", piece.strip())
        if not m:
            continue
        name = re.split(r"(?:list|graphs|[12]-D): ", m[1])[-1].strip()
        extra = m[3].strip(" ,—🔒") + (" " + m[4] if m[4].lstrip().startswith("—") else "")
        hard = "hard" in m[3]
        note = re.sub(r"\bhard\b|🔒", "", extra).strip(" ,—·")
        num = int(m[2])
        slug = SLUGS.get(num) or re.sub(r"[^a-z0-9]+", "-", name.lower().replace("'", "")).strip("-")
        found.append({"id": num, "name": name, "slug": slug, "diff": "Hard" if hard else "", "locked": "🔒" in m[3], "note": note})
    return found


BLURBS = {"00_how_computers_work": "What a computer, a program and the internet actually are",
          "01_python": "Variables, lists, loops and functions, run right on the page"}
ROUTES = {"LEETCODE.md": "practice/infra", "GLOSSARY.md": "glossary", "PROJECTS.md": "projects", "PROGRESS.md": "progress",
          "README.md": "c/infra", "projects": "projects", "projects/README.md": "projects"}
ROUTES.update({f: f"c/infra/guides/{gid}" for f, gid, _, _ in GUIDES})
ART = [1, 6, 7, 11, 4, 10, 5, 12, 17, 18, 8]  # one drawing per project, in order


class InfraCourse(Course):
    def route_for(self, path):
        path = path.rstrip("/")
        if path in ROUTES:
            return ROUTES[path]
        m = re.match(r"stages/([^/]+)(?:/(.*))?$", path)
        if m and (self.root / "stages" / m[1]).is_dir():
            rest = m[2] or ""
            if rest.startswith("exercises"):
                return f"c/infra/{m[1]}/exercises"
            if re.match(r"\d\d_.*\.py$", rest):
                return f"c/infra/{m[1]}/{rest[:-3]}"
            return f"c/infra/{m[1]}"
        m = re.match(r"projects/(p[^/]+)", path)
        return f"projects/infra/{m[1]}" if m and (self.root / "projects" / m[1]).is_dir() else None

    def section_route(self, route, anchor):
        # Stage READMEs are split into pages, so their sections are pages too.
        if route.startswith("c/infra/") and "/guides/" not in route:
            return (route + "/resources" if "resources" in anchor else route), ""
        return (route, anchor) if "/guides/" in route else (route, "")

    def bare_code_route(self, name, scope):
        if re.match(r"\d\d_\w+\.py$", name):
            return f"c/infra/{scope}/{name[:-3]}"
        return self.route_for(name) if "/" in name or name in ROUTES else None

    def py_lesson(self, path, stage):
        source = path.read_text(encoding="utf-8")
        m = re.match(r'"""\n(.*?)\n"""\n+', source, re.S)
        doc, code = m[1], source[m.end():]
        title, _, intro = doc.partition("\n")
        intro = re.sub(r"^=+\n", "", intro)
        intro = re.sub(r"\n*Run me:?.*?python3 \S+[^\n]*", "", intro, flags=re.S).strip()
        trial = re.search(r"# (?:🧪 YOUR TURN|TRY):", code)
        page = ("".join(f"<p>{html.escape(' '.join(p.split()))}</p>" if not re.search(r"\n\s{2,}\S", "\n" + p)
                                else f"<pre><code>{html.escape(p)}</code></pre>" for p in re.split(r"\n\s*\n", intro) if p))
        return self.page(stage, path.stem, "Lessons", re.sub(r"^LESSON \d+ — ", "", title), page, "code",
                         path=str(path.relative_to(self.root)), code=code.rstrip() + "\n", trial=bool(trial))

    def exercises(self, folder, stage):
        source = (folder / "exercises.py").read_text(encoding="utf-8")
        parts = re.split(r"(?m)^(?=# -{20,}\n# EXERCISE )", source)
        items = []
        for part in parts[1:]:
            m = re.match(r"# -+\n# EXERCISE (\d+) — (.*?)\n(.*?)# -{20,}\n", part, re.S)
            name, _, hint = m[2].partition("  (")
            text = re.sub(r"(?m)^# ?", "", m[3]).strip()
            code = re.sub(r"(?m)^ *# TODO.*\n", "", part[m.end():]).rstrip() + "\n"
            todo = re.search(r"# TODO:? *(.+)", part)
            items.append({"n": int(m[1]), "name": name.strip().split(" / ")[-1], "title": name.strip(),
                          "hint": hint.split(")")[0], "text": text, "code": code,
                          "todo": todo[1] if todo else ""})
        return self.page(stage, "exercises", "Lessons", "Graded exercises", "", "exercises", head=parts[0], items=items,
                         check=(folder / "check.py").read_text(encoding="utf-8"), path=str(folder.relative_to(self.root)))

    def build_stage(self, folder, blurbs, h):
        sid, folder_path = folder.name, f"stages/{folder.name}"
        source = self.read(f"{folder_path}/README.md")
        # The closing "tick PROGRESS.md and commit" note is what the site's progress bar is for.
        source = re.sub(r"\n(?:---\n\s*)?> (?:When the checkpoint|Done\?).*\Z", "\n", source, flags=re.S)
        title_line, _, rest = source.partition("\n")
        title = clean(re.sub(r"^# Stage \d+ — ", "", title_line))
        short = re.sub(r"\s*\((?:the on-ramp|optional.*)\)$", "", title).partition(": ")[0]
        pre, secs = sections(rest)
        overview, lessons = [pre], []

        def add(lid, group, name, body, **kw):
            lessons.append(self.page(sid, lid, group, name, self.render(body, folder_path, sid, **kw)))

        for raw, body in secs:
            name = clean(raw)
            low = name.lower()
            if low.startswith("if you") or low.startswith("the runnable"):
                overview.append(f"## {name}\n\n{body}")
            elif low.startswith("modules") or low == "what you learn":
                add("modules", "Study", "Modules", body, tick_ordered=True)
            elif low.startswith("resources"):
                add("resources", "Study", "Resources", body)
            elif low.startswith("practice"):
                add("practice", "Practise", "Practice tasks", body)
            elif low.startswith("beginner pitfalls"):
                add("pitfalls", "Practise", "Common pitfalls", body)
            elif low.startswith("checkpoint"):
                add("checkpoint", "Finish", "Checkpoint", "You're done with this stage when all of these are true.\n\n" + body)
            elif low.startswith("project"):
                add("project", "Finish", "Project", body)
            else:
                add(gh_slug(name)[:40].strip("-"), "Topics", re.sub(r"^[A-Z] · ", "", name), body)

        code = [self.py_lesson(p, sid) for p in sorted(folder.glob("[0-9][0-9]_*.py"))]
        if (folder / "exercises").is_dir():
            code.append(self.exercises(folder / "exercises", sid))
        first = self.page(sid, "overview", "Start", "Overview",
                          self.render("\n\n".join(p for p in overview if p), folder_path, sid))
        weeks = re.search(r"\*\*Time:\*\* (\d+–\d+ weeks)", source)
        num = int(sid[:2])
        return {"id": sid, "label": f"{num:02d}", "kind": "Stage", "h": h, "art": num, "title": short, "blurb": blurbs.get(sid, ""),
                "time": weeks[1] if weeks else {0: "2–3 weeks", 21: "Optional"}.get(num, ""),
                "lessons": [first, *code, *lessons]}

    def build_practice(self):
        _, secs = sections(self.read("LEETCODE.md"))
        phases, notes = [], []
        for raw, body in secs:
            m = re.match(r"Phase ([A-D]) — (.*)", raw)
            if not m:
                notes.append({"title": clean(re.sub(r"\(this matters.*\)", "", raw)), "html": self.render(body)})
                continue
            pre, groups = sections(body, 3)
            paras = pre.split("\n\n")
            prose = [p for p in paras if len(problems(p)) < 3]
            direct = [q for p in paras if len(problems(p)) >= 3 for q in problems(p)]
            out = [{"title": "", "problems": direct, "html": ""}] if direct else []
            for title, text in groups:
                ps = text.split("\n\n")
                out.append({"title": clean(re.sub(r"^\d+ · ", "", title)),
                            "problems": [q for p in ps for q in problems(p)],
                            "html": self.render("\n\n".join(p for p in ps if not problems(p)))})
            name, when = PRACTICE[m[1]]
            phases.append({"id": m[1].lower(), "title": name, "when": when, "html": self.render("\n\n".join(prose)), "groups": out})
        return {"phases": phases, "notes": notes}

    def build_projects(self):
        _, secs = sections(self.read("PROJECTS.md"))
        briefs = {}
        for raw, body in secs:
            m = re.match(r"P(\d+|-mini) — (.*?)(?: \*\((Stages?.*?)\)\*)?$", raw)
            if m:
                briefs["pmini" if m[1] == "-mini" else f"p{int(m[1]):02d}"] = (m[2], m[3] or "", body)
        out = []
        for folder in sorted((self.root / "projects").glob("p*_*")):
            name, stage, body = briefs[folder.name.split("_")[0]]
            path = f"projects/{folder.name}"
            done = re.search(r"\*\*Done when:\*\*", body)
            build = re.sub(r"\*\*Build[^*]*\*\*", "", body, count=1).strip().split("\n\n")[0]
            plain = clean(re.sub(r"\s+", " ", re.split(r"\*\*(?:Then|Done|Attacks|The catch)", build)[0]))
            plain = re.sub(r"^\(.*?\)\S*\s*", "", plain).lstrip(": ")
            tabs = [("brief", "Brief", self.render(re.sub(r"(?m)^(\*\*(?:Then add|Done when|Attacks|The catch):)", r"\n\1", body), "", folder.name)),
                    ("spec", "Spec", self.render(self.read(f"{path}/README.md").partition("\n")[2], path, folder.name)),
                    ("design", "Design doc", self.render(self.read(f"{path}/DESIGN.md").partition("\n")[2], path, folder.name))]
            data = [{"id": i, "title": t, "html": h} for i, t, h in tabs]
            data[2]["copy"] = self.read(f"{path}/DESIGN.md")
            for f in [folder / "attack.py", *sorted((folder / "tests").glob("*.py"))]:
                if f.exists():
                    data.append({"id": f.stem, "title": "Tests" if "tests" in f.parts else "Attack script",
                                 "name": str(f.relative_to(folder)), "code": f.read_text(encoding="utf-8")})
            self.chunks["project-" + folder.name] = data
            n = int((re.search(r"\d+", stage) or [0])[0])
            out.append({"id": folder.name, "label": "Mini" if folder.name.startswith("pmini") else f"P{int(folder.name[1:3])}",
                        "title": name, "stage": stage, "summary": plain[0].upper() + plain[1:], "art": ART[len(out)],
                        "h": next(i for i, p in enumerate(PHASES) if n in p[2]), "tabs": [[t["id"], t["title"]] for t in data],
                        "github": f"{self.github}/tree/HEAD/{path}"})
        return out

    def build_glossary(self):
        rows = []
        for line in self.read("GLOSSARY.md").splitlines():
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", line)[1:-1]]
            if len(cells) == 3 and cells[0].startswith("**"):
                rows.append({"term": clean(cells[0]), "html": md.renderInline(cells[1]),
                             "stages": re.findall(r"\d\d", cells[2])})
        return rows

    def build(self):
        blurbs = {}
        for m in re.finditer(r"\| \d+ \| \[`(\w+)`\]\S+ — (.*?) \|", self.read("README.md")):
            text = clean(m[2])
            blurbs[m[1]] = text[0].upper() + text[1:]
        blurbs.update(BLURBS)
        units = []
        for d in sorted(p for p in (self.root / "stages").iterdir() if p.is_dir()):
            h = next(i for i, p in enumerate(PHASES) if int(d.name[:2]) in p[2])
            units.append(self.build_stage(d, blurbs, h))
        guides = []
        for file, gid, title, line in GUIDES:
            guides.append({"id": gid, "title": title, "line": line})
            self.chunks["guide-" + gid] = self.render(self.read(file).partition("\n")[2], "", gid)
        _, prog = sections(self.read("PROGRESS.md"))
        self.meta = {
            "title": "Infrastructure & ML Inference", "h": 0, "art": 19, "time": "22 stages",
            "blurb": "From your first line of Python to serving large language models across GPUs.",
            "tracks": [{"id": "stages", "title": "Stages", "style": "cards", "phases": [
                {"title": t, "line": line, "h": i, "units": [u["id"] for u in units if int(u["label"]) in r]}
                for i, (t, line, r) in enumerate(PHASES)]}],
            "units": units, "guides": guides, "practice": self.build_practice(), "projects": self.build_projects(),
            "progress": [{"title": clean(re.sub(r"\(every.*\)", "", h)), "html": self.render(b, "", "progress")}
                         for h, b in prog if h not in ("Stages", "LeetCode", "Projects")]}
