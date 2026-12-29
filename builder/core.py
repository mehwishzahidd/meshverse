"""Shared pieces: Markdown rendering, links between pages, and the notes-folder course."""
import hashlib
import html
import posixpath
import re

from markdown_it import MarkdownIt

EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D]+")
TAGS = {"⭐": '<span class="tag top">Top pick</span>', "🆓": '<span class="tag free">Free</span>',
        "💰": '<span class="tag paid">Paid</span>'}
SAFE = {"details", "summary", "b", "i", "em", "strong", "code", "sub", "sup", "br", "kbd"}

md = MarkdownIt("commonmark", {"html": True}).enable(["table", "strikethrough"])


def _safe_html(text):
    """Keep a few harmless tags; show anything else (like <pid>) as the text it was meant to be."""
    text = re.sub(r"<summary>(.*?)</summary>", lambda m: f"<summary>{md.renderInline(m[1])}</summary>", text, flags=re.S)

    def tag(m):
        name = m[2].lower()
        return f"<{m[1]}{name}>" if name in SAFE else html.escape(m[0])

    return re.sub(r"<(/?)([a-zA-Z][\w-]*)([^<>]*)>|<!--.*?-->", lambda m: tag(m) if m[2] else "", text, flags=re.S)


md.add_render_rule("html_block", lambda self, tokens, i, options, env: _safe_html(tokens[i].content))
md.add_render_rule("html_inline", lambda self, tokens, i, options, env: _safe_html(tokens[i].content))


def clean(text):
    """Heading or title text without emoji and Markdown marks."""
    text = re.sub(r"\((?:⭐ start here|in order[^)]*)\)", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return re.sub(r"\s+", " ", EMOJI.sub("", text).replace("`", "").replace("*", "")).strip(" —·")


def title_of(line):
    """'# 02 — Joins (Week 2)' -> 'Joins'."""
    text = clean(re.sub(r"^#+ ", "", line))
    text = re.sub(r"^(?:#?\s*)?\d\d\s*[—·-]\s*", "", text)
    return re.sub(r"\s*\((?=[^)]*(?:Weeks?\b|W\d|≈))[^)]*\)$", "", text).strip(" —·")


def gh_slug(text):
    return re.sub(r"[^\w\- ]", "", re.sub(r"[`*]", "", text).lower()).strip("\n").replace(" ", "-")


def key(text):
    return hashlib.sha1(re.sub(r"\W+", "", text).lower().encode()).hexdigest()[:10]


def sections(source, level=2):
    """(preamble, [(raw heading, body), ...]) ignoring headings inside code fences."""
    pre, found, fenced = [], [], False
    for line in source.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        if not fenced and line.startswith("#" * level + " "):
            found.append((line[level + 1:], []))
        else:
            (found[-1][1] if found else pre).append(line)

    def tidy(lines):
        return re.sub(r"(\n---\s*)+$", "", "\n" + "\n".join(lines).strip()).strip()

    return tidy(pre), [(h, tidy(b)) for h, b in found]


def body_of(source):
    """Drop the first '# Title' line."""
    return re.sub(r"\A\s*# [^\n]*\n", "", source)


def plain(page_html):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page_html))).strip()


def minutes(page_html):
    return max(1, round(len(plain(page_html).split()) / 220))


class Course:
    """One course: where its files live and how its links turn into site routes."""

    def __init__(self, cid, root, github=""):
        self.id, self.root, self.github = cid, root, github.rstrip("/")
        self.chunks, self.meta = {}, {}

    def read(self, path):
        return (self.root / path).read_text(encoding="utf-8")

    def route_for(self, path):
        return None

    def section_route(self, route, anchor):
        """Where a link to one section of a file ends up."""
        return route, anchor

    def bare_code_route(self, name, scope):
        """Route for a file named in `code` without a link; None when unsure."""
        return self.route_for(name) if "/" in name else None

    def page(self, unit, lid, group, title, page_html, kind="md", **extra):
        """Store a page's body in its unit's file and return the entry for the menu."""
        self.chunks.setdefault(unit, {})[lid] = {"html": page_html, **extra}
        return {"id": lid, "group": group, "title": title, "kind": kind,
                "min": 0 if kind != "md" else minutes(page_html)}

    def render(self, source, folder="", scope="", tick_ordered=False):
        source = re.sub(r"</summary>[ \t]*\n?(?=[^\n])", "</summary>\n\n", source)
        source = re.sub(r"\n([ \t]*)</details>", r"\n\n\1</details>", source)
        out = md.render(source)

        def link(m):
            href = html.unescape(m[1])
            if re.match(r"[a-z]+:", href):
                return f'<a href="{m[1]}" target="_blank" rel="noopener"'
            path, _, anchor = href.partition("#")
            if not path:
                return f'<a href="#" data-jump="{html.escape(anchor)}"'
            full = posixpath.normpath(posixpath.join(folder, path))
            route = self.route_for(full)
            if route is None:
                where = f"{self.github}/blob/HEAD/{full}" if self.github else "#/"
                return f'<a href="{where}" target="_blank" rel="noopener"'
            route, anchor = self.section_route(route, anchor)
            return f'<a href="#/{route}{"?h=" + html.escape(anchor) if anchor else ""}"'

        out = re.sub(r'<a href="([^"]*)"', link, out)

        def code_link(m):
            route = self.bare_code_route(m[1], scope)
            return m[0] if route is None else f'<a href="#/{route}">{m[0]}</a>'

        out = re.sub(r"(?<!\">)<code>([\w./-]+\.\w+|[\w./-]+/)</code>(?!</a>)", code_link, out)
        seen = {}

        def heading(m):
            slug = gh_slug(html.unescape(re.sub(r"<[^>]+>", "", m[2])))
            n = seen[slug] = seen.get(slug, -1) + 1
            text = EMOJI.sub("", m[2]).strip()
            return f'<h{m[1]} id="{html.escape(slug + (f"-{n}" if n else ""))}">{text}</h{m[1]}>'

        out = re.sub(r"<h([1-6])>(.*?)</h\1>", heading, out, flags=re.S)
        where = f"{self.id}/{scope}"

        def task(m):
            k = f"{where}:{key(re.sub('<[^>]+>', '', m[2]))}"
            return f'<li class="task">{m[1]}<label><input type="checkbox" data-k="{k}"><span>{m[2]}</span></label>'

        out = re.sub(r"<li>(\s*(?:<p>)?)\[[ x]\] (.*?)(?=</p>|</li>|\n<ul>)", task, out, flags=re.S)
        if tick_ordered:
            out = re.sub(r"<ol>.*</ol>", lambda m: self._ticks(m[0], where), out, count=1, flags=re.S)
        for mark, tag in TAGS.items():
            out = out.replace(mark, tag)
        return out.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")

    @staticmethod
    def _ticks(ol, where):
        """Turn a stage's numbered modules into items that can be ticked off."""
        n = 0

        def item(m):
            nonlocal n
            n += 1
            return (f'<li class="module"><label><input type="checkbox" data-k="{where}:m{n}" '
                    f'aria-label="Module {n} studied"><i>{n}</i></label><div>{m[1]}</div></li>')

        return re.sub(r"<li>(.*?)</li>(?=\n(?:<li>|</ol>))", item, ol, flags=re.S).replace("<ol>", '<ol class="modules">')


class NotesCourse(Course):
    """A course made from any folder: each subfolder is a unit and each Markdown file a page."""

    def route_for(self, path):
        path = re.sub(r"(?:^|/)README\.md$", "", path)
        if path in ("", "."):
            return f"c/{self.id}"
        unit, _, rest = path.partition("/")
        if (self.root / unit).is_dir() and (not rest or (self.root / path).is_file()):
            return f"c/{self.id}/{unit}" + (f"/{rest[:-3]}" if rest.endswith(".md") else "")
        return None

    def unit_from_folder(self, folder, num, h, art, label="", blurb=""):
        uid = folder.name
        files = sorted(folder.glob("*.md"), key=lambda p: (p.name != "README.md", not p.name[0].isdigit(), p.name))
        pages = []
        for f in files:
            source = f.read_text(encoding="utf-8")
            first = f.name == "README.md"
            name = title_of(source.lstrip().split("\n")[0]) if source.lstrip().startswith("# ") else f.stem.replace("-", " ").capitalize()
            pages.append(self.page(uid, "overview" if first else f.stem, "Start" if first else "Guides",
                                   "Overview" if first else name,
                                   self.render(body_of(source), str(folder.relative_to(self.root)), uid)))
        readme = folder / "README.md"
        title = title_of(readme.read_text(encoding="utf-8").lstrip().split("\n")[0]) if readme.exists() else re.sub(r"^\d+[-_ ]*", "", uid).replace("-", " ").capitalize()
        return {"id": uid, "label": label or f"{num:02d}", "title": title, "blurb": blurb, "h": h, "art": art,
                "time": f"{len(pages)} page{'s' if len(pages) != 1 else ''}", "lessons": pages}

    def build(self):
        readme = self.root / "README.md"
        source = readme.read_text(encoding="utf-8") if readme.exists() else ""
        lines = [x for x in body_of(source).split("\n\n") if x.strip()]
        folders = sorted(p for p in self.root.iterdir() if p.is_dir() and any(p.glob("*.md")))
        units = [self.unit_from_folder(f, i, i % 6, "notes") for i, f in enumerate(folders, 1)]
        self.meta = {"title": title_of(source.split("\n")[0]) if source.startswith("# ") else self.id.replace("-", " ").capitalize(),
                     "blurb": clean(lines[0]) if lines else "", "time": f"{len(units)} unit{'s' if len(units) != 1 else ''}", "h": 5, "art": "notes",
                     "tracks": [{"id": "units", "title": "Units", "style": "cards",
                                 "phases": [{"title": "Units", "line": "", "h": 5, "units": [u["id"] for u in units]}]}],
                     "units": units, "guides": [], "projects": [], "practice": None, "progress": []}
