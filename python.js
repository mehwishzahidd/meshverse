/* Python in the browser: a Pyodide worker, a small highlighter and a small editor. */
const Py = (() => {
  const CDN = "https://cdn.jsdelivr.net/pyodide/v0.28.3/full/";
  const source = `
importScripts("${CDN}pyodide.js");
const ready = loadPyodide({indexURL: "${CDN}"});
ready.then(() => postMessage({type: "ready"}), e => postMessage({type: "fail", text: String(e)}));
onmessage = async ({data}) => {
  const py = await ready;
  const out = s => postMessage({type: "out", text: s + "\\n"});
  py.setStdout({batched: out});
  py.setStderr({batched: out});
  const lines = data.stdin ? data.stdin.split("\\n") : [];
  py.setStdin({stdin: () => lines.length ? lines.shift() : null});
  for (const [path, text] of Object.entries(data.files)) {
    const full = "/repo/" + path;
    py.FS.mkdirTree(full.slice(0, full.lastIndexOf("/")));
    py.FS.writeFile(full, text);
  }
  py.globals.set("entry", data.entry);
  let ok = false;
  try {
    ok = py.runPython(\`
import os, runpy, sys, traceback
def _run():
    os.chdir("/repo")
    sys.dont_write_bytecode = True
    sys.modules.pop("exercises", None)
    saved = list(sys.path)
    try:
        runpy.run_path(entry, run_name="__main__")
        return True
    except SystemExit:
        return True
    except BaseException as e:
        tb = e.__traceback__
        while tb and ("runpy" in tb.tb_frame.f_code.co_filename or tb.tb_frame.f_code.co_name == "_run"):
            tb = tb.tb_next
        text = "".join(traceback.format_exception(type(e), e, tb))
        print(text.rstrip())
        if isinstance(e, EOFError):
            print("\\\\nThis program asked for more input. Add one line per input() in the Input box.")
        return False
    finally:
        sys.path[:] = saved
        sys.stdout.flush(); sys.stderr.flush()
_run()
\`);
  } catch (e) { out(String(e)); }
  postMessage({type: "done", ok});
};`;
  let worker, job, state = "off";
  function boot() {
    if (worker) return;
    state = "loading";
    worker = new Worker(URL.createObjectURL(new Blob([source], {type: "text/javascript"})));
    worker.onerror = e => fail("Python could not load. Check your internet connection, then run it again.");
    worker.onmessage = ({data}) => {
      if (data.type === "ready") { state = "ready"; job && job.onstart && job.onstart(); }
      else if (data.type === "fail") fail("Python could not load. Check your internet connection, then run it again.");
      else if (data.type === "out" && job) {
        job.text += data.text;
        if (job.text.length > 200000) { fail("Stopped: the program printed too much. Look for a loop that never ends."); return; }
        job.onout && job.onout(job.text);
      } else if (data.type === "done" && job) { const j = job; job = null; j.resolve({ok: data.ok, text: j.text}); }
    };
  }
  function kill() { if (worker) worker.terminate(); worker = null; state = "off"; }
  function fail(message) { kill(); if (job) { const j = job; job = null; j.resolve({ok: false, text: j.text + message + "\n", stopped: true}); } }
  return {
    boot, state: () => state, busy: () => !!job,
    stop: () => fail("Stopped."),
    run(entry, files, {stdin = "", onout, onstart} = {}) {
      if (job) return Promise.resolve(null);
      boot();
      return new Promise(resolve => {
        job = {resolve, onout, onstart, text: ""};
        if (state === "ready" && onstart) onstart();
        worker.postMessage({entry, files, stdin});
      });
    },
  };
})();

const esc = s => String(s).replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));

const TOKENS = /(#[^\n]*)|([rbfuRBFU]{0,2}(?:"""[\s\S]*?(?:"""|$)|'''[\s\S]*?(?:'''|$)|"(?:\\.|[^"\\\n])*"?|'(?:\\.|[^'\\\n])*'?))|\b(def|class)(\s+)(\w+)|\b(and|as|assert|async|await|break|class|continue|def|del|elif|else|except|finally|for|from|global|if|import|in|is|lambda|nonlocal|not|or|pass|raise|return|try|while|with|yield|None|True|False|self)\b|\b(\d[\d_]*(?:\.\d+)?)\b|(@\w[\w.]*)|\b(\w+)(?=\()/g;
/* Other languages: comments, strings, keywords, numbers and types. */
const WORDS = "abstract as async await boolean break byte case catch class const continue def default do double else enum export extends false final finally float for from function if implements import in instanceof int interface let long new null of package permits private protected public readonly record return sealed short static super switch synchronized this throw throws true try type typeof undefined var void volatile while yield";
const SQL = "add all alter analyze and as asc begin between by cascade case check commit constraint create cross default delete desc distinct drop else end exists explain false for foreign from full group having if in index inner insert into is join key lateral left like limit not null offset on or order outer over partition primary recursive references returning right rollback select set table then true union unique update using values view when where with";
const SHELL = "case do done elif else esac exit export fi for function if in local return set then while";
const FAMILY = {java: 0, js: 0, javascript: 0, ts: 0, typescript: 0, tsx: 0, jsx: 0, cpp: 0, kotlin: 0, json: 0, jsonc: 0, css: 0, sql: 1, bash: 2, sh: 2, yaml: 2, toml: 2, ini: 2, dockerfile: 2, properties: 2, gitignore: 2, cron: 2, nginx: 2};
const RULES = [["(\\/\\/[^\\n]*|\\/\\*[\\s\\S]*?\\*\\/)", WORDS, ""], ["(--[^\\n]*|\\/\\*[\\s\\S]*?\\*\\/)", SQL, "i"], ["((?<=^|\\s)#[^\\n]*)", SHELL, ""]]
  .map(([com, words, f]) => new RegExp(com + "|(\"\"\"[\\s\\S]*?\"\"\"|\"(?:\\\\.|[^\"\\\\\\n])*\"|'(?:\\\\.|[^'\\\\\\n])*'|`(?:\\\\.|[^`\\\\])*`)|\\b(" + words.split(" ").join("|") + ")\\b|(@\\w+)|\\b(\\d[\\d_]*(?:\\.\\d+)?)\\b|\\b(\\w+)(?=\\()", "gm" + f));
const CLASS = ["", "com", "str", "key", "def", "num", "fn"];
function highlight(code, lang = "python") {
  if (lang !== "python") {
    if (!(lang in FAMILY)) return esc(code);
    let out = "", at = 0;
    for (const m of code.matchAll(RULES[FAMILY[lang]])) {
      const n = m.findIndex((g, i) => i && g !== undefined);
      out += esc(code.slice(at, m.index)) + `<span class="t-${CLASS[n]}">${esc(m[0])}</span>`;
      at = m.index + m[0].length;
    }
    return out + esc(code.slice(at));
  }
  let out = "", at = 0;
  for (const m of code.matchAll(TOKENS)) {
    out += esc(code.slice(at, m.index));
    at = m.index + m[0].length;
    const wrap = (c, s) => `<span class="t-${c}">${esc(s)}</span>`;
    out += m[1] ? wrap("com", m[1]) : m[2] ? wrap("str", m[2])
      : m[3] ? wrap("key", m[3]) + m[4] + wrap("def", m[5])
      : m[6] ? wrap("key", m[6]) : m[7] ? wrap("num", m[7]) : m[8] ? wrap("def", m[8]) : wrap("fn", m[9]);
  }
  return out + esc(code.slice(at));
}

/* A textarea laid over highlighted text. Tab indents; Escape then Tab leaves the editor. */
function editor(value, {label, onchange, onrun}) {
  const el = document.createElement("div");
  el.className = "editor";
  el.innerHTML = `<div class="gutter" aria-hidden="true"></div><div class="pane"><pre aria-hidden="true"></pre><textarea spellcheck="false" autocapitalize="off" autocomplete="off" autocorrect="off" wrap="off" aria-label="${esc(label)}"></textarea></div>`;
  const [gutter, pre, ta] = [el.querySelector(".gutter"), el.querySelector("pre"), el.querySelector("textarea")];
  let free = false;
  const paint = () => {
    pre.innerHTML = highlight(ta.value) + "\n";
    gutter.textContent = ta.value.split("\n").map((_, i) => i + 1).join("\n");
  };
  const insert = text => { document.execCommand("insertText", false, text); };
  ta.value = value;
  paint();
  ta.addEventListener("input", () => { paint(); onchange(ta.value); });
  ta.addEventListener("keydown", e => {
    const start = ta.selectionStart, lineStart = ta.value.lastIndexOf("\n", start - 1) + 1;
    const line = ta.value.slice(lineStart, start);
    if ((e.metaKey || e.ctrlKey) && e.key === "Enter") { e.preventDefault(); onrun(); }
    else if (e.key === "Escape") free = true;
    else if (e.key === "Tab" && !free) {
      e.preventDefault();
      if (!e.shiftKey) insert("    ");
      else if (ta.value.startsWith("    ", lineStart)) {
        ta.setSelectionRange(lineStart, lineStart + 4); insert(""); 
        const p = Math.max(lineStart, start - 4); ta.setSelectionRange(p, p);
      }
    } else if (e.key === "Enter") { e.preventDefault(); insert("\n" + line.match(/^ */)[0] + (/:\s*(#.*)?$/.test(line) ? "    " : "")); }
    else if (e.key === "Backspace" && start === ta.selectionEnd && line && /^( {4})+$/.test(line)) {
      e.preventDefault(); ta.setSelectionRange(start - 4, start); insert("");
    }
    if (!["Escape", "Shift"].includes(e.key)) free = false;
  });
  return {el, get value() { return ta.value; }, set value(v) { ta.value = v; paint(); onchange(v); }};
}
