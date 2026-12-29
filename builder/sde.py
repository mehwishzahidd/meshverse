"""Course: SDE Roadmap, from the swe-roadmap-2026 repo."""
import re

from .core import NotesCourse, body_of, clean, gh_slug, sections

PHASES = [("Foundation", "Python, Java, Git, SQL and a first look at Spring.", range(1, 4)),
          ("FlowGrid", "A fulfillment and inventory platform.", range(4, 9)),
          ("LedgerX", "A wallet on a double-entry ledger, proven correct.", range(9, 14)),
          ("ForgeCI", "A CI/CD platform that runs builds in Docker.", range(14, 20)),
          ("FlagForge", "Feature flags, gradual rollouts and a Java SDK.", range(20, 24)),
          ("Polish and interviews", "Harden all four projects and run the interview loop.", range(24, 27))]
# folder number -> (card title, what it covers, drawing)
TOPICS = {1: ("Java 21", "Syntax to the JVM, collections, streams and concurrency", "java"),
          19: ("Python for interviews", "The language you solve coding problems in", 1),
          20: ("C++ basics", "Enough to read it", 2), 7: ("JavaScript & TypeScript", "Core, async, types and the HTML and CSS you need", "braces"),
          3: ("Data structures & algorithms", "23 patterns, each with a template and problems", 3),
          14: ("CS fundamentals", "Operating systems, networking, memory and concurrency", 0),
          4: ("SQL, Postgres & Redis", "Queries, schemas, indexes, transactions and caching", 5),
          5: ("Spring Boot 3", "Web layer, JPA, security, transactions and scheduling", "leaf"),
          6: ("REST APIs", "HTTP, API design and testing by hand", 6), 8: ("React", "Components, hooks, forms, auth and architecture", "tree"),
          9: ("Testing", "JUnit, Mockito, Testcontainers and frontend tests", "flask"),
          2: ("Git", "Daily commands, workflows and broken-repo drills", 4), 10: ("Linux", "Commands and shell scripts that matter", 8),
          11: ("Docker", "Images, containers and Compose", 13), 12: ("AWS", "IAM, EC2, S3, RDS and staying within budget", "cloud"),
          13: ("CI/CD", "GitHub Actions and real pipelines", "loop"),
          15: ("System design", "The framework, caching and eight worked problems", 11),
          16: ("Interview prep", "Behavioral, coding method, mocks and deep dives", 20),
          17: ("Résumé tech defense", "Drill questions for every tool you list", "doc"),
          21: ("Debugging & code reading", "Find your way around code you didn't write", "lens")}
GROUPS = [("Languages", "What you write code in.", (19, 1, 7, 20)), ("Computer science", "The ideas interviews keep testing.", (3, 14, 21)),
          ("Building applications", "Databases, backends, frontends and tests.", (4, 5, 6, 8, 9)),
          ("Shipping", "From your laptop to production.", (2, 10, 11, 12, 13)), ("Interviews", "Say it out loud, under pressure.", (15, 16, 17))]
GUIDES = [("ROADMAP.md", "roadmap", "Full roadmap", "How the 26 weeks fit together, and what to do when you fall behind."),
          ("PYTHON_INTERVIEW_CHEATSHEET.md", "python-cheatsheet", "Python cheatsheet", "Syntax, standard library and pattern templates for coding rounds."),
          ("OA_PREP.md", "oa-prep", "Online assessments", "How to prepare for timed coding tests."),
          ("JOB_READINESS.md", "job-readiness", "Job readiness", "When to apply, for what, and how to know."),
          ("INTERVIEW_CHECKLIST.md", "interview-checklist", "Interview checklist", "Before, during and after."),
          ("RESUME_TECH_DEFENSE.md", "resume-defense", "Defending your résumé", "The method and the readiness matrix."),
          ("RESUME_INTERVIEW_QUESTIONS.md", "resume-questions", "Résumé question bank", "Probing questions with answers."),
          ("PROJECTS.md", "projects", "The four projects", "How the flagship projects build on each other."),
          ("PROJECT_SELECTION.md", "project-selection", "Which project to feature", "Match a project to the job."),
          ("18-projects/README.md", "project-method", "How to run a project", "The process every project follows."),
          ("checkpoints/README.md", "checkpoints", "How checkpoints work", "The rules for the pass or fail gates."),
          ("18-projects/templates/design-doc.md", "design-doc", "Template: design doc", "Copy this before you build."),
          ("18-projects/templates/adr.md", "adr", "Template: decision record", "One page per decision."),
          ("18-projects/templates/benchmark-report.md", "benchmark-report", "Template: benchmark report", "Numbers you can defend."),
          ("RESOURCES.md", "resources", "Resources", "Books, docs, courses and practice sites.")]
GUIDE_ROUTES = {f: f"c/sde/guides/{gid}" for f, gid, _, _ in GUIDES}
# Week section number -> (page id, menu group, title)
WEEK = {12: ("daily-plan", "Start", "Daily plan"), 3: ("topics", "Learn", "Learning topics"), 4: ("concepts", "Learn", "Concepts"),
        5: ("resources", "Learn", "Resources"), 6: ("exercises", "Build", "Exercises"), 7: ("dsa", "Build", ""),
        8: ("project", "Build", ""), 9: ("git", "Build", "Git activity"), 10: ("interview", "Review", "Interview prep"),
        11: ("revision", "Review", "Revision"), 13: ("test", "Finish", "End-of-week test"), 14: ("mastery", "Finish", "Mastery checklist"),
        15: ("deliverables", "Finish", "Deliverables"), 16: ("behind", "Finish", "Behind or ahead")}
PROJECTS = [("flowgrid", "FlowGrid", "Weeks 4–8", 1, 6), ("ledgerx", "LedgerX", "Weeks 9–13", 2, 5),
            ("forgeci", "ForgeCI", "Weeks 14–19", 3, "loop"), ("flagforge", "FlagForge", "Weeks 20–23", 4, "flag")]
SUMMARY = {"flowgrid": "Multi-warehouse inventory and order fulfillment, with reservations that hold up when two customers want the last item.",
           "ledgerx": "A digital wallet on an immutable double-entry ledger, with idempotent transfers, reconciliation and fault injection.",
           "forgeci": "A CI/CD platform: webhooks in, a job queue, workers that run builds in Docker, and live logs.",
           "flagforge": "Feature flags with gradual rollouts, a small rule engine and a Java SDK that keeps working offline."}
TABS = [("README", "plan", "Plan"), ("milestones", "milestones", "Milestones"), ("failure-engineering", "failures", "Break it"),
        ("interview-questions", "questions", "Questions"), ("docs-and-resume", "docs", "Docs & résumé")]


class SdeCourse(NotesCourse):
    def route_for(self, path):
        path = path.rstrip("/")
        if path in GUIDE_ROUTES:
            return GUIDE_ROUTES[path]
        if path in ("README.md", ".", "weeks"):
            return "c/sde"
        if path == "checkpoints":
            return GUIDE_ROUTES["checkpoints/README.md"]
        if path == "trackers/dsa-tracker.md":
            return "practice/sde"
        if m := re.match(r"weeks/(week-\d\d)(?:/README\.md)?$", path):
            return f"c/sde/{m[1]}"
        if m := re.match(r"checkpoints/checkpoint-(\d\d)\.md$", path):
            return f"c/sde/week-{m[1]}/checkpoint"
        if path == "18-projects":
            return "projects"
        if m := re.match(r"18-projects/(\w+)(?:/([\w-]+)\.md)?$", path):
            tab = dict((f, t) for f, t, _ in TABS).get(m[2] or "README")
            return f"projects/sde/{m[1]}/{tab}" if m[1] in SUMMARY and tab else None
        if m := re.match(r"(\d\d-[\w-]+)(?:/([\w-]+)\.md)?$", path):
            if (self.root / path).exists() and int(m[1][:2]) in TOPICS:
                return f"c/sde/{m[1]}" + ("/overview" if m[2] == "README" else f"/{m[2]}" if m[2] else "")
        return None

    def section_route(self, route, anchor):
        if route == "practice/sde" and not re.match(r"\d\d--", anchor):
            return route, ""  # the tracker's other sections became the page itself
        return route, anchor

    def bare_code_route(self, name, scope):
        return self.route_for(name)

    def week(self, n, h):
        uid, folder = f"week-{n:02d}", f"weeks/week-{n:02d}"
        source = self.read(f"{folder}/README.md")
        title = clean(re.sub(r"^# Week \d+ — ", "", source.split("\n")[0]))
        title = re.sub(r"\s*·?\s*Checkpoint \d+$", "", title)
        pre, secs = sections(body_of(source))
        pre = "\n\n".join(p for p in pre.split("\n\n") if not re.match(r"\[.*ROADMAP\.md", p))
        by_num, extra = {}, []
        for raw, body in secs:
            m = re.match(r"(\d+)\. (.*)", raw)
            if m:
                by_num[int(m[1])] = (clean(m[2]), body)
            else:
                extra.append(f"## {raw}\n\n{body}")
        intro = [pre] + [f"## {by_num[i][0]}\n\n{by_num[i][1]}" for i in (1, 2) if i in by_num] + extra
        pages = [self.page(uid, "overview", "Start", "Overview", self.render("\n\n".join(intro), folder, uid))]
        for i, (pid, group, name) in WEEK.items():
            if i not in by_num:
                continue
            raw, body = by_num[i]
            if not name:
                name = re.sub(r"\s*\([^()]*\)\s*$", "", raw)
                name = re.sub(r"^DSA — ", "LeetCode: ", re.sub(r"^Project work — ", "Project: ", name))
                name = name[0].upper() + name[1:]
            pages.append(self.page(uid, pid, group, name, self.render(body, folder, uid)))
            gate = self.root / f"checkpoints/checkpoint-{n:02d}.md"
            if i == 13 and gate.exists():
                pages.append(self.page(uid, "checkpoint", "Finish", f"Checkpoint {n}",
                                       self.render(body_of(gate.read_text(encoding="utf-8")), "checkpoints", uid)))
        return {"id": uid, "label": str(n), "kind": "Week", "title": title, "blurb": "", "h": h, "art": "", "time": "",
                "gate": gate.exists(), "lessons": pages}

    def practice(self):
        _, secs = sections(self.read("trackers/dsa-tracker.md"))
        by = {re.sub(r"^\d+\. ", "", h): b for h, b in secs}
        core, stretch = [], []
        for raw, body in sections(by["Problem tables"], 3)[1]:
            rows = re.findall(r"^\| (\d+) \| \[(.+?)\]\(https://leetcode\.com/problems/([\w-]+)/?\)(.*?)\| ([EMH]) \| (.*?) \|", body, re.M)
            guide = re.search(r"\]\(\.\./(03-dsa/[\w-]+)\.md\)", body)
            for bag, want in ((core, False), (stretch, True)):
                qs = [{"id": int(i), "name": n, "slug": s, "locked": "🔒" in x or "remium" in x, "note": "",
                       "diff": {"E": "Easy", "M": "Medium", "H": "Hard"}[d]} for i, n, s, x, d, _ in rows if ("stretch" in x) == want]
                if qs:
                    bag.append({"anchor": gh_slug(raw), "title": re.sub(r"^\d+ — ", "", clean(raw)), "problems": qs, "html": "",
                                "guide": f"c/sde/{guide[1]}" if guide else ""})
        notes = [{"title": t, "html": self.render(by[t], "trackers", "practice")} for t in ("Spaced repetition schedule", "Status legend") if t in by]
        return {"phases": [{"id": "core", "title": "Core patterns", "when": "Weeks 1 to 19", "html": "", "groups": core},
                           {"id": "stretch", "title": "Stretch pool", "when": "Weeks 20 to 26", "html": "", "groups": stretch}], "notes": notes}

    def build(self):
        weeks = [self.week(n, h) for h, p in enumerate(PHASES) for n in p[2]]
        topics = {}
        for folder in sorted(self.root.glob("[0-9][0-9]-*")):
            n = int(folder.name[:2])
            if n in TOPICS:
                name, blurb, art = TOPICS[n]
                unit = self.unit_from_folder(folder, n, next(i for i, g in enumerate(GROUPS) if n in g[2]), art, name, blurb)
                unit.update(title=name, label="", kind="")
                for page in unit["lessons"]:
                    page["title"] = page["title"].partition(" — ")[0]
                topics[n] = unit
        projects = []
        for pid, name, stage, h, art in PROJECTS:
            tabs = [{"id": tid, "title": t, "html": self.render(body_of(self.read(f"18-projects/{pid}/{f}.md")), f"18-projects/{pid}", pid)}
                    for f, tid, t in TABS]
            self.chunks["project-" + pid] = tabs
            projects.append({"id": pid, "label": "", "title": name, "stage": stage, "summary": SUMMARY[pid], "art": art, "h": h,
                             "tabs": [[t["id"], t["title"]] for t in tabs], "github": f"{self.github}/tree/HEAD/18-projects/{pid}"})
        for file, gid, _, _ in GUIDES:
            folder = file.rpartition("/")[0]
            self.chunks["guide-" + gid] = self.render(body_of(self.read(file)), folder, gid)
        self.meta = {
            "title": "SDE Roadmap", "h": 1, "art": "weeks", "time": "26 weeks",
            "blurb": "Python for interviews, Java and Spring for real work, and four serious projects to show for it.",
            "tracks": [{"id": "plan", "title": "Weekly plan", "style": "rows", "phases": [
                            {"title": t, "line": line, "h": i, "units": [f"week-{n:02d}" for n in r]} for i, (t, line, r) in enumerate(PHASES)]},
                       {"id": "topics", "title": "Topic guides", "style": "cards", "phases": [
                            {"title": t, "line": line, "h": i, "units": [topics[n]["id"] for n in ns]} for i, (t, line, ns) in enumerate(GROUPS)]}],
            "units": weeks + [topics[n] for g in GROUPS for n in g[2]],
            "guides": [{"id": gid, "title": t, "line": line} for _, gid, t, line in GUIDES],
            "practice": self.practice(), "projects": projects, "progress": []}
