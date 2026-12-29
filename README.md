# Meshverse

One website for all your courses: https://mehwishzahidd.github.io/meshverse/

It reads Markdown and Python files and turns them into course
pages, runnable lessons, a LeetCode tracker, projects, flashcards and search.

```bash
pip install -r requirements.txt
python3 build.py                     # writes dist/
python3 build.py --pull              # same, with the newest content from GitHub
python3 -m http.server 4173 -d dist  # open http://localhost:4173
```

## Courses

| Course | Content comes from | Builder |
|---|---|---|
| A2Z Interview Plan | `data/a2z.json` (names and links from takeUforward's A2Z sheet) | `builder/a2z.py` |
| Infrastructure & ML Inference | `mehwishzahidd/Zero-to-Hero` | `builder/infra.py` |
| SDE Roadmap | `mehwishzahidd/swe-roadmap-2026` | `builder/sde.py` |

Edit a course in its own repo, push, then run `./publish.sh` here to update the live site. Files in `repos/` are copies.
To move items between weeks in the A2Z plan, change `WEEKS` in `builder/a2z.py`; ticks are kept.

## Add a course

Make a folder in `my-courses/` and build again. No code needed:

```
my-courses/
  aws-certification/
    README.md            # "# Course title", then one line about it
    01-storage/
      README.md          # "# Unit title" and the unit's overview page
      s3.md              # each further file is a page
    02-networking/
      vpc.md
```

`- [ ] item` becomes a checkbox that remembers its state.

## Where things are kept

`static/` is the site itself: plain HTML, CSS and JavaScript. Progress and code edits are saved in
your browser; back them up on the Progress page. Python runs through Pyodide, loaded from a CDN.
