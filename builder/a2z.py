"""Course: a 40-week interview plan that follows takeUforward's A2Z sheet.

data/a2z.json lists the sheet's items: [slug, name, label, minutes, layout, category] under topic and section.
Only names and links are kept here; the lessons themselves live on takeuforward.org.
Ticks are saved per item, so moving an item to another week never loses progress.
"""
import html
import json

from .core import Course

SITE = "https://takeuforward.org"
SHEET = f"{SITE}/dsa/strivers-a2z-sheet-learn-dsa-a-to-z"
PHASES = [("Learn to code", "Think in steps, then write Python without looking things up.", 3),
          ("Beginner problems", "Small problems, recursion and sorting. This is where coding starts to feel normal.", 4),
          ("Arrays to strings", "The topics most first rounds are built from.", 6),
          ("Recursion and linked lists", "Trust the smaller call, and move pointers without losing them.", 6),
          ("Greedy, windows and stacks", "Patterns that turn slow loops into one pass.", 6),
          ("Trees and heaps", "Recursion again, now on a shape you can draw.", 7),
          ("Graphs and dynamic programming", "The hardest topics, once everything under them is solid.", 8)]
# (title, first item): a week runs from its first item to the next week's.
WEEKS = [("Think like a programmer", "breaking-the-myth"), ("Learn Python", "learn-python"),
         ("Loops and your first patterns", "easy-and-medium"),
         ("Harder patterns and time complexity", "pattern-11"), ("Basic maths", "basic-maths"),
         ("Basic arrays, hashing and strings", "sum-of-array-elements"), ("First recursion, and sorting", "sum-of-first-n-numbers"),
         ("Array fundamentals", "linear-search"), ("Array interview questions", "majority-element-i"),
         ("Matrices, Two Sum and Kadane", "rotate-matrix-by-90-degrees"), ("Harder arrays, and hashing", "majority-element-ii"),
         ("Binary search", "search-x-in-sorted-array"), ("Search on answers, and strings", "find-square-root-of-a-number"),
         ("Recursion", "pow(x,n)"), ("Subsequences and backtracking", "learn-all-patterns-of-subsequences"),
         ("Singly linked lists", "introduction-to-singly-linkedlist"), ("Doubly linked lists", "introduction-to-doubly-ll"),
         ("Linked list interview questions", "remove-nth-node-from-the-back-of-the-ll"), ("Sorting lists, and bits", "sort-ll"),
         ("Greedy", "assign-cookies"), ("Intervals and scheduling", "job-sequencing-problem"), ("Sliding window", "theory"),
         ("Build stacks and queues", "implementation-using-different-ds"), ("Monotonic stack", "next-greater-element"),
         ("Stack interview questions", "implement-min-stack"),
         ("Tree traversals", "introduction-"), ("Tree recursion", "maximum-depth-in-bt"), ("Tree views and paths", "zig-zag-or-spiral-traversal"),
         ("Build trees, and meet BSTs", "requirements-needed-to-construct-a-unique-bt"), ("Binary search trees", "insert-a-given-node-in-bst"),
         ("Build a heap", "heaps-theory"), ("Heap interview questions", "sort-a-k-sorted-array"),
         ("Graph traversals", "introduction-to-graph"), ("Grids and cycles", "rotten-oranges"),
         ("Course Schedule and shortest paths", "course-schedule-i"), ("Spanning trees and union-find", "mst-theory"),
         ("Dynamic programming in 1D and grids", "introduction-to-dp"), ("Stocks and knapsack", "best-time-to-buy-and-sell-stock"),
         ("Sequences and strings", "target-sum"), ("Tries, and a full review", "bit-prerequisites-for-trie-problems")]
# Pro problems that interviews ask often enough to do the first time through.
MUST = {"lru-cache", "trapping-rainwater", "minimum-window-substring-", "course-schedule-i", "course-schedule-ii", "word-search",
        "merge-k-sorted-lists", "find-median-from-data-stream"}
SKIP = {"learn-cpp", "learn-java", "stl", "java-collections"}
SKIP_SECTIONS = {"Prefix, Infix and Postfix Conversions"}
LATER = {"Strings (Advanced Algo)", "Maths"}
CONTESTS = {"Arrays", "Hashing", "Binary Search", "Recursion", "Linked-List", "Bit Manipulation", "Greedy Algorithms",
            "Sliding Window / 2 Pointer", "Stack / Queues", "Binary Trees", "Binary Search Trees", "Heaps", "Graphs", "Dynamic Programming"}
NAMES = {"Linked-List": "Linked List", "Sliding Window / 2 Pointer": "Sliding Window", "Stack / Queues": "Stack and Queue", "Greedy Algorithms": "Greedy"}


def site(route, text):
    return f'<a href="#/{route}">{text}</a>'


ALSO = {1: [f"Run your first two programs: {site('c/infra/01_python/01_hello_world', 'Hello, World!')} and {site('c/infra/01_python/02_variables_and_types', 'Variables and types')}",
            "Watch the first half hour of Learn Python and type every example yourself"],
        2: [f"Finish the runnable {site('c/infra/01_python', 'Python lessons')}, up to functions",
            "From a blank file, write a loop, a function, and a program that counts words with a dictionary"],
        3: [f"Pass at least 5 of the 8 {site('c/infra/01_python/exercises', 'graded Python exercises')}"],
        4: ["Say the time complexity of five problems you already solved"],
        7: ["Write merge sort from a blank file"],
        13: ["Solve two problems you've done before in 45 minutes, without help"],
        20: [f"Halfway. Choose one {site('projects', 'project for your résumé')} and give it 2 to 3 hours a week from now on"],
        25: ["Explain one solution out loud, start to finish, as if someone were listening"],
        30: [f"Do your first timed {site('c/sde/16-interview-prep/mock-interviews', 'mock interview')}. Plan one every two weeks from here"],
        32: ["Mock interview"], 34: ["Mock interview"], 36: ["Mock interview"], 38: ["Mock interview"],
        35: [f"Write three {site('c/sde/16-interview-prep/behavioral', 'behavioral stories')} from classes, projects or work"],
        37: ["Finish your project's README and add it to your résumé"],
        40: ["Mock interview", "List your three weakest topics. They are where your second pass starts"]}

HOW = """## Each week

Plan for about 10 hours: 6 or 7 on new items and 3 or 4 on redoing old ones.

1. Work down the week's list in order. Tick an item when you can write it yourself, not when you've watched it.
2. Do the week's **Redo and check** page last.
3. Mark the week complete and move on, even if one or two items are still open.

## Each problem

1. Read it and say it back in your own words. Work one example on paper.
2. Try it for 20 to 30 minutes. A slow solution counts.
3. Stuck? Take one hint. Still stuck? Watch the solution.
4. Close the solution and write the code from a blank editor.
5. Say the time and space complexity out loud.
6. Redo it after 3 days, 1 week and 1 month.

## Which language

Use Python for every problem. When a video uses C++ or Java, follow the idea and write it in Python.

## Labels

Basic, Core and Pro are the sheet's own labels. This plan covers nearly all of Basic and Core, plus eight Pro problems that interviews ask often. The rest are in [Second pass](site/c/a2z/guides/second-pass) and [Skipped for now](site/c/a2z/guides/skipped).
"""
BEHIND = """## One week behind

Do nothing special. Finish the week you're on and keep going. The dates don't matter; the order does.

## Two or more weeks behind

Cut in this order:

1. Doubly linked list items in week 17, except the introduction and Reverse a Doubly Linked List.
2. Recursive Bubble Sort and Recursive Insertion Sort in week 7.
3. Converting and checking min heaps in week 31.
4. The topic contests.

## Never cut

- The **Redo and check** page. Problems you never redo are problems you forget.
- Arrays, hashing, binary search, trees and graph traversals.
- Mock interviews from week 30.

## Exams or a busy month

Pause new items. Do the redo page for 20 minutes a day so nothing fades, then pick up where you stopped.

## A topic won't click

Give it one more day, then move on and write it down. The next topic often explains the last one. Your [SDE Roadmap topic guide](site/c/sde/03-dsa) has a second explanation and a template for each pattern.
"""


class A2ZCourse(Course):
    def route_for(self, path):
        return path[5:] if path.startswith("site/") else None

    def tick(self, key, body, extra=""):
        self.ticks.append(f"{self.id}/{key}")
        return f'<li><label><input type="checkbox" data-k="{self.id}/{key}"><span class="name">{body}</span></label>{extra}</li>'

    def item(self, x, key=""):
        slug, name, label, mins, layout, cat = x
        where = "learning" if layout == "theory" else "practice"
        url = f"{SITE}/{where}/dsa/{html.escape(slug)}?category={cat}&amp;source=strivers-a2z-dsa-sheet"
        link = f'<a href="{url}" target="_blank" rel="noopener">{html.escape(name)}</a>'
        tag = f'<span class="tag {label.lower()}">{label}</span>' if label else ""
        return self.tick(key + "item:" + slug, link, tag + f"<small>{f'{mins}m' if mins else ''}</small>")

    def listing(self, items, level=2):
        """Items under a heading per topic and section."""
        out, last = "", None
        for topic, section, x in items:
            if (topic, section) != last:
                out += ("</ul>" if last else "") + f'<h{level}>{html.escape(NAMES.get(topic, topic))}: {html.escape(section.strip())}</h{level}><ul class="todo">'
                last = (topic, section)
            out += self.item(x)
        return out + ("</ul>" if last else "")

    @staticmethod
    def pick(items, n):
        """n problems spread across a week, leaving out lessons and the easiest ones when there are enough."""
        solve = [i for i in items if i[2][4] == "practice"]
        solve = [i for i in solve if i[2][2] != "Basic"] if sum(i[2][2] != "Basic" for i in solve) >= n else solve
        return [solve[k * len(solve) // n] for k in range(n)] if len(solve) >= n else solve

    def build(self):
        tree, path, second, skipped, seen = json.loads(self.read("a2z.json")), [], [], [], set()
        for topic, secs in tree:
            for section, items in secs:
                for x in items:
                    if x[0] in seen:
                        continue
                    seen.add(x[0])
                    first = x[0] in MUST or (x[2] != "Pro" and topic not in LATER)
                    bag = skipped if x[0] in SKIP or section.strip() in SKIP_SECTIONS else path if first else second
                    bag.append((topic, section, x))
        starts = [next(i for i, p in enumerate(path) if p[2][0] == slug) for _, slug in WEEKS]
        assert starts[0] == 0 and starts == sorted(set(starts)) and len(WEEKS) == sum(p[2] for p in PHASES)
        self.weeks = [path[a:b] for a, b in zip(starts, starts[1:] + [len(path)])]
        self.path, self.second, self.skipped = path, second, skipped
        final = {topic: max(i for i, p in enumerate(path) if p[0] == topic) for topic in CONTESTS}

        units, ends = [], [sum(p[2] for p in PHASES[:i + 1]) for i in range(len(PHASES))]
        for n, ((title, _), items) in enumerate(zip(WEEKS, self.weeks), 1):
            uid, self.ticks = f"week-{n:02d}", []
            pages = [self.page(uid, "overview", "Do", "This week", '<div data-auto>' + self.listing(items) + "</div>")]
            redo = ""
            for back, count, when in ((1, 4, "From last week"), (4, 3, "From a month ago")):
                chosen = self.pick(self.weeks[n - 1 - back], count) if n > back else []
                if chosen:
                    redo += f'<h2>{when}</h2><ul class="todo">' + "".join(self.item(x, f"w{n}:") for _, _, x in chosen) + "</ul>"
            if redo:
                redo = "<p>Solve these again from a blank editor, without looking. If one takes more than 25 minutes, redo it in three days.</p>" + redo
            also = list(ALSO.get(n, []))
            for topic, at in final.items():
                if starts[n - 1] <= at < starts[n - 1] + len(items):
                    also.append(f'Take the {NAMES.get(topic, topic)} contest on the <a href="{SHEET}" target="_blank" rel="noopener">sheet page</a> (2 hours)')
            also += [] if n == 1 else ["Write down the one idea from this week you'd forget first"]
            redo += '<h2>Also this week</h2><ul class="todo">' + "".join(self.tick(f"w{n}:also{i}", t) for i, t in enumerate(also)) + "</ul>"
            pages.append(self.page(uid, "redo", "Do", "Redo and check", f"<div data-auto>{redo}</div>"))
            for p in pages:
                p["min"] = 0
            units.append({"id": uid, "label": str(n), "kind": "Week", "title": title, "blurb": "", "art": "", "time": "", "lessons": pages,
                          "h": next(i for i, e in enumerate(ends) if n <= e) % 6, "ticks": self.ticks})
        self.ticks = []
        guides = [("how", "How to use this plan", "The weekly rhythm and how to work on one problem.", self.render(HOW)),
                  ("behind", "When you fall behind", "What to cut, and what never to cut.", self.render(BEHIND)),
                  ("second-pass", "Second pass", f"{len(second)} harder or rarer items for after week 40.",
                   "<p>Start with the topics you found hardest. You don't need all of these to be ready.</p>" + self.listing(second)),
                  ("skipped", "Skipped for now", f"{len(skipped)} items you don't need for Python interviews.",
                   "<p>C++ and Java lessons and libraries, and expression conversions that interviews rarely ask.</p>" + self.listing(skipped))]
        for gid, _, _, page in guides:
            self.chunks["guide-" + gid] = page
        self.meta = {
            "title": "A2Z Interview Plan", "h": 2, "art": 3, "time": f"{len(WEEKS)} weeks",
            "blurb": "takeUforward's A2Z sheet in Python, a week at a time, from your first line of code to interviews.",
            "tracks": [{"id": "plan", "title": "Weekly plan", "style": "rows", "phases": [
                {"title": t, "line": line, "h": i % 6, "units": [f"week-{k:02d}" for k in range(ends[i] - count + 1, ends[i] + 1)]}
                for i, (t, line, count) in enumerate(PHASES)]}],
            "units": units, "guides": [{"id": g, "title": t, "line": line} for g, t, line, _ in guides],
            "projects": [], "practice": None, "progress": []}
