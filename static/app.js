/* Meshverse: a small course site. Routes live in the hash, progress in localStorage. */
const {courses, glossary} = CATALOG;
const $ = (s, el = document) => el.querySelector(s), $$ = (s, el = document) => [...el.querySelectorAll(s)];
const app = $("#app"), KEY = "meshverse:v1", VERSION = document.currentScript.src.split("?")[1] || "";
const courseOf = id => courses.find(c => c.id === id), unitOf = (c, id) => c.units.find(u => u.id === id);

/* ---------- page bodies, loaded when needed (script tags, so it also works from a plain folder) ---------- */
const chunks = {}, waiting = {};
window.LOADED = (name, data) => { chunks[name] = data; };
function load(name) {
  if (name in chunks) return Promise.resolve(chunks[name]);
  return waiting[name] ||= new Promise((resolve, reject) => {
    const el = document.createElement("script");
    el.src = `content/${name}.js?${VERSION}`;
    el.onload = () => resolve(chunks[name]);
    el.onerror = () => { delete waiting[name]; el.remove(); reject(new Error(name)); };
    document.head.append(el);
  });
}

/* ---------- saved state ---------- */
const blank = () => ({done: {}, checks: {}, code: {}, lc: {}, cards: {}, last: {}, at: "", theme: ""});
let db = blank();
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(db)); } catch (e) { /* storage blocked */ } };
try {
  const now = localStorage.getItem(KEY), old = localStorage.getItem("z2h:v1");
  if (now) db = {...db, ...JSON.parse(now)};
  else if (old) { // the first version held one course; file its progress under that course
    const was = JSON.parse(old);
    for (const bag of ["done", "checks", "code"]) for (const k in was[bag]) db[bag]["infra/" + k] = was[bag][k];
    Object.assign(db, {lc: was.lc || {}, cards: was.cards || {}, theme: was.theme || ""}); save();
  }
} catch (e) { /* storage blocked */ }
const put = (bag, k, v) => { if (v) db[bag][k] = v; else delete db[bag][k]; save(); };

for (const c of courses) {
  for (const u of c.units) { u.course = c; u.keys = u.lessons.map(l => `${c.id}/${u.id}/${l.id}`); }
  c.pages = c.units.flatMap(u => u.lessons.map((l, i) => ({c, u, l, k: u.keys[i]})));
  c.ticks = [...new Set(c.units.flatMap(u => u.ticks || []))].filter(k => k.includes("/item:"));
  c.problems = c.practice ? [...new Set(c.practice.phases.flatMap(p => p.groups.flatMap(g => g.problems.map(q => q.id))))] : [];
}
const unitDone = u => u.keys.filter(k => db.done[k]).length;
// Some units count ticked items instead of finished pages.
const gauge = u => u.ticks ? [u.ticks.filter(k => db.checks[k]).length, u.ticks.length] : [unitDone(u), u.lessons.length];
const courseDone = c => c.pages.filter(p => db.done[p.k]).length;
const nextIn = c => c.pages.find(p => p.k === db.last[c.id] && !db.done[p.k]) || c.pages.find(p => !db.done[p.k]);

/* ---------- icons and small pieces ---------- */
const ICON = {
  path: "M5 19h4v-5h5V9h5V5", code: "M8 7l-5 5 5 5M16 7l5 5-5 5", box: "M4 8l8-4 8 4v8l-8 4-8-4zM4 8l8 4 8-4M12 12v8",
  book: "M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3zM5 17a3 3 0 0 1 3-3h11", map: "M4 6l5-2 6 2 5-2v14l-5 2-6-2-5 2zM9 4v14M15 6v14",
  search: "M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM16 16l5 5", moon: "M20 14A8 8 0 0 1 10 4a8 8 0 1 0 10 10z",
  sun: "M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.4 1.4M17.6 17.6L19 19M19 5l-1.4 1.4M6.4 17.6L5 19",
  check: "M5 12.5l4.5 4.5L19 7.5", left: "M14 6l-6 6 6 6", right: "M10 6l6 6-6 6", clock: "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7v5l3 2",
  play: "M7 5l12 7-12 7z", stop: "M7 7h10v10H7z", reset: "M4 5v5h5M4.5 10A8 8 0 1 1 4 14", menu: "M4 7h16M4 12h16M4 17h16",
  grid: "M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z", chart: "M5 20V11M12 20V4M19 20v-6", out: "M9 5h10v10M19 5L6 18", copy: "M9 9h11v11H9zM5 15V4h11", lock: "M6 11h12v9H6zM9 11V8a3 3 0 0 1 6 0v3",
};
const icon = n => `<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="${ICON[n]}"/></svg>`;
const bar = (n, of, label) => `<div class="bar" role="progressbar" aria-label="${esc(label)}" aria-valuemin="0" aria-valuemax="${of}" aria-valuenow="${n}"><i style="width:${of ? n / of * 100 : 0}%"></i></div>`;
const plural = (n, w) => `${n} ${w}${n === 1 ? "" : "s"}`;
const spell = m => m >= 60 ? `${Math.floor(m / 60)}h ${m % 60}m` : `${m}m`;
const unitName = u => u.kind ? `${u.kind} ${u.label}` : u.title;
const crumbs = (...parts) => `<p class="crumb">${parts.map(([t, h]) => h !== undefined ? `<a href="#/${h}">${t}</a>` : `<b>${t}</b>`).join(icon("right"))}</p>`;
const tabbar = items => `<div class="tabs">${items.map(([t, h, on]) => `<a href="#/${h}" ${on ? 'aria-current="page"' : ""}>${t}</a>`).join("")}</div>`;
const title = (...t) => { document.title = [...t, "Meshverse"].join(" · "); };

/* ---------- header ---------- */
const NAV = [["", "Courses", "grid"], ["practice", "Practice", "code"], ["projects", "Projects", "box"], ["glossary", "Glossary", "book"], ["progress", "Progress", "chart"]];
function header(route) {
  const here = {c: ""}[route] ?? route;
  $("#top").innerHTML = `<a class="logo" href="#/"><svg viewBox="0 0 24 24" aria-hidden="true"><rect width="24" height="24" rx="6"/><path d="M6 17V8l6 6 6-6v9"/><circle cx="6" cy="8" r="1.9"/><circle cx="18" cy="8" r="1.9"/><circle cx="12" cy="14" r="1.9"/></svg>Meshverse</a>
  <nav aria-label="Main">${NAV.map(([h, t, i]) => `<a href="#/${h}" ${h === here ? 'aria-current="page"' : ""}>${icon(i)}<span>${t}</span></a>`).join("")}</nav>
  <button class="find" data-act="search">${icon("search")}<span>Search</span><kbd>${/Mac/.test(navigator.platform) ? "⌘" : "Ctrl "}K</kbd></button>
  <button class="icon" data-act="theme" aria-label="Switch between light and dark">${icon(document.documentElement.dataset.theme === "dark" ? "sun" : "moon")}</button>`;
}

/* ---------- courses ---------- */
function resume(c) {
  const next = nextIn(c), done = courseDone(c), of = c.pages.length;
  if (!next) return `<div class="continue h${c.h}"><span class="play">${icon("check")}</span><span><b>You finished ${c.title}.</b></span></div>`;
  const first = next.l.id === "overview", fresh = !done && next.k !== db.last[c.id];
  return `<a class="continue h${next.u.h}" href="#/c/${next.k}"><span class="play">${icon("play")}</span><span><small>${fresh ? "Start here" : "Pick up where you left off"}</small><b>${first ? next.u.title : next.l.title}</b><em>${first ? c.title : unitName(next.u) + (next.u.kind ? " · " + next.u.title : "")}</em></span><span class="tally">${done} of ${of} pages done${bar(done, of, c.title)}</span></a>`;
}
function home() {
  title();
  const at = courseOf(db.at);
  app.innerHTML = `<div class="shell solo"><main id="main"><h1>Courses</h1><p class="lead">Pick a course and keep going. Your place in each one is saved.</p>
  ${at ? resume(at) : ""}<div class="grid big">${courses.map(c => { const n = courseDone(c), of = c.pages.length; return `<a class="course h${c.h}" href="#/c/${c.id}"><div class="cover">${artFor(c.art)}</div>
  <div class="body"><h2>${c.title}</h2><p>${c.blurb}</p><div class="meta"><span>${icon("clock")}${c.time}</span><span>${plural(of, "page")}</span>${c.projects.length ? `<span>${plural(c.projects.length, "project")}</span>` : ""}<span class="count">${Math.round(n / of * 100)}%</span></div>${bar(n, of, c.title)}</div></a>`; }).join("")}</div></main></div>`;
}
function coursePage(c, tab) {
  title(c.title);
  const ref = tab === "reference", track = c.tracks.find(t => t.id === tab) || c.tracks[0];
  const tabs = [...c.tracks.map((t, i) => [t.title, `c/${c.id}${i ? "?t=" + t.id : ""}`, !ref && t === track]), ...(c.guides.length ? [["Reference", `c/${c.id}?t=reference`, ref]] : [])];
  const count = p => p.units.map(id => unitOf(c, id)).filter(u => unitDone(u) === u.lessons.length).length;
  app.innerHTML = `<div class="shell ${ref ? "solo" : ""}">${ref ? "" : `<aside class="rail"><nav class="card" aria-label="Sections">${track.phases.map((p, i) => `<a href="#" data-jump="phase-${i}"><span class="dot h${p.h}"></span>${p.title}<small>${count(p)}/${p.units.length}</small></a>`).join("")}</nav></aside>`}
  <main id="main">${crumbs(["Courses", ""], [c.title])}<h1>${c.title}</h1><p class="lead">${c.blurb}</p>${resume(c)}${tabs.length > 1 ? tabbar(tabs) : ""}
  ${ref ? `<div class="reflist">${c.guides.map(g => `<a href="#/c/${c.id}/guides/${g.id}"><b>${g.title}</b><span>${g.line}</span></a>`).join("")}</div>`
    : track.phases.map((p, i) => `<section id="phase-${i}" class="h${p.h}"><div class="sec"><h2>${p.title}</h2><i></i><small>${plural(p.units.length, (unitOf(c, p.units[0]).kind || "guide").toLowerCase())}</small></div>${p.line ? `<p class="sub">${p.line}</p>` : ""}
  ${track.style === "rows" ? `<ol class="weeks">${p.units.map(id => { const u = unitOf(c, id), [n, of] = gauge(u); return `<li><a href="#/c/${c.id}/${u.id}"><span class="n">${unitDone(u) === u.lessons.length ? icon("check") : u.label}</span><span class="t"><b>${u.title}</b>${u.gate ? '<span class="tag gate">Checkpoint</span>' : ""}</span>${bar(n, of, u.title)}<small>${n}/${of}</small></a></li>`; }).join("")}</ol>`
    : `<div class="grid">${p.units.map(id => unitOf(c, id)).map(u => { const n = unitDone(u), of = u.lessons.length; return `<a class="course" href="#/c/${c.id}/${u.id}"><div class="cover">${u.label ? `<span class="num">${u.label}</span>` : ""}${artFor(u.art)}</div>
  <div class="body"><h3>${u.title}</h3><p>${u.blurb}</p><div class="meta"><span>${icon("clock")}${u.kind ? u.time : spell(u.lessons.reduce((a, l) => a + l.min, 0))}</span>${u.lessons.some(l => l.kind === "code") ? '<span class="live">Runs here</span>' : ""}<span class="count">${n === of ? "Complete" : `${n}/${of}`}</span></div>${n ? bar(n, of, u.title) : ""}</div></a>`; }).join("")}</div>`}</section>`).join("")}</main></div>`;
}

/* ---------- one page of a unit ---------- */
let unitNow = null;
async function lesson(c, uid, lid, live) {
  const u = unitOf(c, uid);
  if (!u) return missing();
  const at = lid ? u.lessons.findIndex(l => l.id === lid) : Math.max(0, u.keys.findIndex(k => !db.done[k]));
  if (at < 0) return missing();
  const l = u.lessons[at], k = u.keys[at], data = (await load(`${c.id}/${uid}`))[l.id];
  if (!live()) return;
  const flat = c.pages.findIndex(p => p.k === k), prev = c.pages[flat - 1], next = c.pages[flat + 1], track = c.tracks.find(t => t.phases.some(p => p.units.includes(uid)));
  unitNow = u; db.last[c.id] = k; db.at = c.id; save();
  title(l.title, unitName(u), c.title);
  let group = "";
  const menu = u.lessons.map((x, i) => `${x.group !== group ? `<h3>${group = x.group}</h3>` : ""}<a href="#/c/${u.keys[i]}" data-page="${u.keys[i]}" ${x === l ? 'aria-current="page"' : ""}><span class="n">${i}</span>${x.title}${x.min ? `<small>${x.min}m</small>` : ""}</a>`).join("");
  app.innerHTML = `<div class="shell wide h${u.h}"><aside class="rail lessons">${crumbs(["Courses", ""], [c.title, `c/${c.id}${track !== c.tracks[0] ? "?t=" + track.id : ""}`])}
  <button class="drawer" data-act="drawer" aria-expanded="false">${icon("menu")}<span>${l.title}</span><small>${at + 1} of ${u.lessons.length}</small></button>
  <nav class="card" aria-label="Pages in this unit"><p class="unit">${u.title}</p><div class="prog"><span>${u.kind ? unitName(u) : "Progress"}</span><span id="tally"></span></div><div id="tallybar"></div>${menu}</nav></aside>
  <main id="main"><article><p class="eyebrow">${unitName(u)}${l.min ? ` · ${l.min} min read` : ""}</p><h1>${l.id === "overview" ? u.title : l.title}</h1><div class="prose">${data.html}</div><div id="live"></div>
  <div class="foot"><button class="mark" data-done="${k}"></button><span><a class="btn ${prev ? "" : "off"}" ${prev ? `href="#/c/${prev.k}"` : 'aria-disabled="true"'} aria-label="Previous page">${icon("left")}</a><a class="btn go ${next ? "" : "off"}" ${next ? `href="#/c/${next.k}"` : 'aria-disabled="true"'}>${next && next.u !== u ? "Next " + (next.u.kind || "guide").toLowerCase() : "Next"}${icon("right")}</a></span></div></article></main><aside class="toc" id="toc"></aside></div>`;
  paintDone(u);
  if (l.kind === "code") runner({...l, ...data}, k); else if (l.kind === "exercises") grader({...l, ...data}, k, u);
}
function paintDone(u) {
  const [a, b] = gauge(u);
  $("#tally").textContent = `${a} / ${b}`;
  $("#tallybar").innerHTML = bar(a, b, u.ticks ? "Items done" : "Pages done");
  $$("[data-page]").forEach((a, i) => { $(".n", a).innerHTML = db.done[a.dataset.page] ? icon("check") : i; a.classList.toggle("ok", !!db.done[a.dataset.page]); });
  paintMark();
}
function paintMark() {
  $$("[data-done]").forEach(b => { const on = !!db.done[b.dataset.done]; b.setAttribute("aria-pressed", on); b.innerHTML = `<i>${icon("check")}</i>${on ? "Completed" : "Mark complete"}`; });
}
async function guidePage(c, id, live) {
  const g = c.guides.find(x => x.id === id);
  if (!g) return missing();
  const page = await load(`${c.id}/guide-${id}`);
  if (!live()) return;
  title(g.title, c.title);
  app.innerHTML = `<div class="shell wide"><aside class="rail lessons">${crumbs(["Courses", ""], [c.title, `c/${c.id}?t=reference`])}<button class="drawer" data-act="drawer" aria-expanded="false">${icon("menu")}<span>${g.title}</span></button><nav class="card plain" aria-label="Reference pages">${c.guides.map(x => `<a href="#/c/${c.id}/guides/${x.id}" ${x === g ? 'aria-current="page"' : ""}>${x.title}</a>`).join("")}</nav></aside>
  <main id="main"><article><h1>${g.title}</h1><p class="lead">${g.line}</p><div class="prose">${page}</div></article></main><aside class="toc" id="toc"></aside></div>`;
}

/* ---------- running Python ---------- */
const loading = "Starting Python. The first run downloads it and can take a few seconds.\n";
function runButton(btn, busy, label) { btn.innerHTML = busy ? `${icon("stop")}Stop` : `${icon("play")}${label}`; btn.classList.toggle("busy", busy); }
function runner(l, k) {
  const live = $("#live"), needsInput = /\binput\(/;
  live.innerHTML = `<section class="lab" aria-label="Code"><div class="tools"><span class="file">${l.path.split("/").pop()}</span><button class="btn quiet" data-reset>${icon("reset")}Reset</button><button class="btn run"></button></div><div class="slot"></div>
  <label class="stdin" hidden>Input <span>one line for each input()</span><textarea rows="2" spellcheck="false"></textarea></label>
  <div class="out"><div class="outhead">Output</div><pre aria-live="polite">Run the code to see what it prints.</pre></div></section>
  <p class="hint">${l.trial ? "Your task is at the bottom of the file. " : ""}Change anything and run it again. Your edits are saved in this browser.</p>`;
  const btn = $(".run", live), out = $(".out pre", live), stdin = $(".stdin", live);
  const showInput = v => { stdin.hidden = !needsInput.test(v.replace(/#.*/g, "")); };
  const go = async () => {
    if (Py.busy()) { Py.stop(); return; }
    runButton(btn, true); out.className = ""; out.textContent = Py.state() === "ready" ? "" : loading;
    const res = await Py.run(l.path, {[l.path]: ed.value}, {stdin: $("textarea", stdin).value, onstart: () => { out.textContent = ""; }, onout: t => { out.textContent = t; out.scrollTop = out.scrollHeight; }});
    if (!res || !out.isConnected) return;
    runButton(btn, false, "Run"); out.textContent = res.text || "The program finished without printing anything."; out.classList.toggle("bad", !res.ok);
  };
  const ed = editor(db.code[k] ?? l.code, {label: `Code for ${l.title}`, onrun: go, onchange: v => { put("code", k, v === l.code ? "" : v); showInput(v); }});
  $(".slot", live).replaceWith(ed.el);
  showInput(ed.value); runButton(btn, false, "Run");
  btn.onclick = go;
  $("[data-reset]", live).onclick = () => { if (ed.value === l.code || confirm("Replace your edits with the original lesson code?")) ed.value = l.code; };
}
function grader(l, k, unit) {
  const live = $("#live"), eds = {};
  live.innerHTML = `<p class="lead small">Write each function, then check it. The page is marked complete when all ${l.items.length} pass.</p>
  <div class="score"><span id="score"></span><button class="btn run" id="all"></button></div>
  ${l.items.map(x => `<section class="lab ex" id="ex-${x.name}"><header><span class="n">${x.n}</span><div><h2>${x.title}</h2><small>${x.hint}</small></div><b class="state"></b></header>
  <pre class="ask">${esc(x.text)}</pre>${x.todo ? `<details class="nudge"><summary>Hint</summary><p>${esc(x.todo)}</p></details>` : ""}<div class="slot"></div><div class="tools"><p class="result" aria-live="polite"></p><button class="btn quiet" data-reset>${icon("reset")}Reset</button><button class="btn run"></button></div></section>`).join("")}
  <div class="out"><div class="outhead">Checker output</div><pre>Nothing checked yet.</pre></div>`;
  const out = $(".out pre", live), pass = db.checks[k + ":pass"] || {};
  const paint = () => {
    l.items.forEach(x => { const el = $(`#ex-${x.name}`); el.classList.toggle("ok", !!pass[x.name]); $(".state", el).innerHTML = pass[x.name] ? icon("check") + "Passed" : ""; });
    $("#score").innerHTML = `<b>${l.items.filter(x => pass[x.name]).length} / ${l.items.length}</b> passed`;
  };
  const buttons = () => [$("#all"), ...$$(".ex .run", live)];
  const check = async (only, btn, label) => {
    if (Py.busy()) { Py.stop(); return; }
    buttons().forEach(b => { b.disabled = b !== btn; });
    runButton(btn, true); out.textContent = Py.state() === "ready" ? "" : loading;
    const note = only && $(`#ex-${only.name} .result`); if (note) { note.className = "result"; note.textContent = Py.state() === "ready" ? "Checking" : "Starting Python"; }
    const source = l.head + l.items.map(x => eds[x.name].value).join("\n\n");
    const res = await Py.run(`${l.path}/check.py`, {[`${l.path}/exercises.py`]: source, [`${l.path}/check.py`]: l.check}, {onstart: () => { out.textContent = ""; }, onout: t => { out.textContent = t; }});
    if (!res || !out.isConnected) return;
    buttons().forEach(b => { b.disabled = false; }); runButton(btn, false, label);
    out.textContent = res.text;
    const seen = {};
    for (const line of res.text.split("\n")) { const m = line.match(/^(✅|❌|⬜) (\S+)\s+— (.*)/u); if (m) seen[m[2]] = m; }
    l.items.forEach(x => {
      const m = seen[x.name], el = $(`#ex-${x.name} .result`);
      if (m) pass[x.name] = m[1] === "✅"; 
      if (only && only !== x) return;
      el.className = "result " + (m && m[1] === "✅" ? "good" : m && m[1] === "⬜" ? "" : "bad");
      el.textContent = m ? m[3].replace("— ", "") : res.text.trim().split("\n").pop() || "The checker could not run.";
    });
    db.checks[k + ":pass"] = pass; paint();
    if (l.items.every(x => pass[x.name])) db.done[k] = 1;
    save(); paintDone(unit);
  };
  l.items.forEach(x => {
    const el = $(`#ex-${x.name}`), ck = `${k}/${x.name}`, btn = $(".run", el), go = () => check(x, btn, "Check");
    const ed = eds[x.name] = editor(db.code[ck] ?? x.code, {label: `Your answer for ${x.title}`, onrun: go, onchange: v => put("code", ck, v === x.code ? "" : v)});
    $(".slot", el).replaceWith(ed.el); runButton(btn, false, "Check"); btn.onclick = go;
    $("[data-reset]", el).onclick = () => { if (ed.value === x.code || confirm("Clear your answer to this exercise?")) ed.value = x.code; };
  });
  runButton($("#all"), false, "Check all"); $("#all").onclick = () => check(null, $("#all"), "Check all");
  paint();
}

/* ---------- practice ---------- */
function practicePage(cid, pid) {
  const having = courses.filter(c => c.practice), c = having.find(x => x.id === (cid || db.at)) || (cid ? null : having[0]);
  const ph = c && (pid ? c.practice.phases.find(p => p.id === pid) : c.practice.phases[0]);
  if (!ph) return missing();
  title("Practice", c.title);
  const ids = p => [...new Set(p.groups.flatMap(g => g.problems.map(q => q.id)))], n = p => ids(p).filter(i => db.lc[i]).length;
  const open = Math.max(0, ph.groups.findIndex(g => g.problems.some(q => !db.lc[q.id])));
  app.innerHTML = `<div class="shell"><aside class="rail"><nav class="card" aria-label="Problem lists">${c.practice.phases.map(p => `<a href="#/practice/${c.id}/${p.id}" ${p === ph ? 'aria-current="page"' : ""}>${p.title}<small data-n="${p.id}"></small></a>`).join("")}</nav></aside>
  <main id="main" class="mid"><h1>Practice</h1>${tabbar(having.map(x => [x.title, "practice/" + x.id, x === c]))}<p class="lead">${ph.title}. ${ph.when}. Problems open on LeetCode. A problem you tick here is ticked in every course.</p>
  ${c.practice.notes.length ? `<details class="fold"><summary>How to practise</summary><div class="prose">${c.practice.notes.map(x => `<h3>${x.title}</h3>${x.html}`).join("")}</div></details>` : ""}
  <div class="prose">${ph.html}</div>
  ${ph.groups.map((g, i) => `<details class="set" id="${g.anchor || "set-" + i}" ${i === open ? "open" : ""}><summary><b>${g.title || "Problems"}</b><small></small></summary>
  ${g.guide ? `<a class="guide" href="#/${g.guide}">${icon("book")}Read the pattern guide first</a>` : ""}<ul>${g.problems.map(q => `<li><input type="checkbox" data-lc="${q.id}" aria-label="Solved ${esc(q.name)}" ${db.lc[q.id] ? "checked" : ""}><span class="id">${q.id}</span><span class="name"><a href="https://leetcode.com/problems/${q.slug}/" target="_blank" rel="noopener">${esc(q.name)}</a>${q.note ? `<em>${esc(q.note.replace(/\*/g, ""))}</em>` : ""}</span>${q.locked ? '<span class="tag paid" title="Needs LeetCode Premium">Premium</span>' : ""}${q.diff ? `<span class="tag ${q.diff.toLowerCase()}">${q.diff}</span>` : ""}</li>`).join("")}</ul>${g.html ? `<div class="prose pad">${g.html}</div>` : ""}</details>`).join("")}</main></div>`;
  const count = () => {
    $$(".set").forEach((d, i) => { const q = ph.groups[i].problems, k = q.filter(x => db.lc[x.id]).length; $("summary small", d).textContent = `${k} / ${q.length}`; d.classList.toggle("ok", k === q.length); });
    c.practice.phases.forEach(p => { $(`[data-n="${p.id}"]`).textContent = `${n(p)}/${ids(p).length}`; });
  };
  $$("[data-lc]").forEach(b => { b.onchange = () => { put("lc", b.dataset.lc, b.checked ? 1 : 0); $$(`[data-lc="${b.dataset.lc}"]`).forEach(o => { o.checked = b.checked; }); count(); }; });
  count();
}

/* ---------- projects ---------- */
function projectList() {
  title("Projects");
  app.innerHTML = `<div class="shell solo"><main id="main"><h1>Projects</h1><p class="lead">Get a first version working, then try to break it and fix what fails.</p>
  ${courses.filter(c => c.projects.length).map(c => `<section class="block"><div class="sec"><h2>${c.title}</h2><i></i><small>${plural(c.projects.length, "project")}</small></div><div class="grid">${c.projects.map(p => `<a class="course h${p.h}" href="#/projects/${c.id}/${p.id}"><div class="cover">${p.label ? `<span class="num">${p.label}</span>` : ""}${artFor(p.art)}</div><div class="body"><h3>${p.title}</h3><p class="clamp">${esc(p.summary)}</p><div class="meta"><span>${p.stage}</span>${db.done[`${c.id}/project/${p.id}`] ? '<span class="count">Built</span>' : ""}</div></div></a>`).join("")}</div></section>`).join("")}</main></div>`;
}
async function projectPage(cid, id, tab, live) {
  const c = courseOf(cid), p = c?.projects.find(x => x.id === id);
  if (!p || (tab && !p.tabs.some(t => t[0] === tab))) return missing();
  const data = await load(`${cid}/project-${id}`), t = data.find(x => x.id === tab) || data[0];
  if (!live()) return;
  title(p.title, c.title);
  app.innerHTML = `<div class="shell read h${p.h}"><main id="main">${crumbs(["Projects", "projects"], [c.title, "c/" + cid], [p.title])}<h1>${p.title}</h1><p class="lead">${esc(p.summary)}</p>
  ${tabbar(p.tabs.map(([i, n]) => [n, `projects/${cid}/${id}/${i}`, i === t.id]))}
  ${t.code ? `<div class="codefile"><div class="tools"><span class="file">${t.name}</span><button class="btn quiet" data-copy>${icon("copy")}Copy</button></div><pre><code>${highlight(t.code)}</code></pre></div>` : `${t.copy ? `<button class="btn quiet copy" data-copy>${icon("copy")}Copy template</button>` : ""}<div class="prose">${t.html}</div>`}
  <div class="foot"><button class="mark" data-done="${cid}/project/${id}"></button><a class="btn" href="${p.github}" target="_blank" rel="noopener">Open on GitHub${icon("out")}</a></div></main><aside class="toc" id="toc"></aside></div>`;
  const b = $("[data-copy]"); if (b) b.onclick = async () => { await navigator.clipboard.writeText(t.code || t.copy); b.lastChild.textContent = "Copied"; };
  paintMark();
}

/* ---------- glossary ---------- */
function glossaryPage(mode) {
  title("Glossary");
  const tabs = `<div class="tabs"><a href="#/glossary" ${mode ? "" : 'aria-current="page"'}>Browse</a><a href="#/glossary/cards" ${mode ? 'aria-current="page"' : ""}>Flashcards</a></div>`;
  app.innerHTML = `<div class="shell solo narrow"><main id="main"><h1>Glossary</h1><p class="lead">${glossary.length} terms in plain English.</p>${tabs}<div id="g"></div></main></div>`;
  const g = $("#g"), link = t => t.stages.map(n => courseOf("infra").units[+n]).filter(Boolean).map(u => `<a class="tag" href="#/c/infra/${u.id}">Stage ${u.label}</a>`).join("");
  if (!mode) {
    g.innerHTML = `<label class="field">${icon("search")}<input type="search" placeholder="Filter terms" aria-label="Filter terms"></label><dl class="terms"></dl>`;
    const list = q => { const hit = glossary.filter(t => (t.term + " " + t.html).toLowerCase().includes(q)).sort((a, b) => b.term.toLowerCase().includes(q) - a.term.toLowerCase().includes(q)); $("dl", g).innerHTML = hit.map(t => `<div><dt>${esc(t.term)}</dt><dd>${t.html}</dd><dd class="where">${link(t)}</dd></div>`).join("") || `<p class="empty">No term matches that. Try a shorter word.</p>`; };
    $("input", g).oninput = e => list(e.target.value.trim().toLowerCase()); list("");
    return;
  }
  let queue = glossary.filter(t => !db.cards[t.term]);
  const draw = () => {
    const known = glossary.length - glossary.filter(t => !db.cards[t.term]).length, t = queue[0];
    g.innerHTML = `<div class="prog"><span>Known</span><span>${known} / ${glossary.length}</span></div>${bar(known, glossary.length, "Terms known")}` + (t
      ? `<div class="flash"><h2>${esc(t.term)}</h2><p hidden>${t.html}</p></div><div class="flashes"><button class="btn go" data-f="show">Show meaning</button></div>`
      : `<div class="flash"><h2>You know every term</h2></div><div class="flashes"><button class="btn" data-f="restart">Start again</button></div>`);
    $(".flashes button", g).focus({preventScroll: true});
  };
  g.onclick = e => {
    const f = e.target.closest("[data-f]")?.dataset.f;
    if (f === "show") { $(".flash p", g).hidden = false; $(".flashes", g).innerHTML = `<button class="btn" data-f="again">Show again later</button><button class="btn go" data-f="know">I know this</button>`; $("[data-f=know]", g).focus({preventScroll: true}); }
    if (f === "again") { queue.push(queue.shift()); draw(); }
    if (f === "know") { put("cards", queue.shift().term, 1); draw(); }
    if (f === "restart") { db.cards = {}; save(); queue = [...glossary]; draw(); }
  };
  draw();
}

/* ---------- progress ---------- */
function progressPage() {
  title("Progress");
  const stat = (t, a, b) => `<div><span>${t}</span><b>${a}<small> / ${b}</small></b>${bar(a, b, t)}</div>`;
  const row = u => `<li><a href="#/c/${u.course.id}/${u.id}"><span>${u.kind ? u.label : ""}</span><b>${u.title}</b>${bar(...gauge(u), u.title)}<small>${gauge(u).join("/")}</small></a></li>`;
  app.innerHTML = `<div class="shell solo narrow"><main id="main"><h1>Progress</h1><p class="lead">Saved in this browser. Download a copy to back it up or move it to another computer.</p>
  <div class="row"><button class="btn" data-act="export">Download progress</button><label class="btn">Load a copy<input type="file" accept="application/json,.json" hidden id="load"></label><span id="msg" role="status"></span></div>
  ${courses.map(c => `<section class="h${c.h}"><h2><a href="#/c/${c.id}">${c.title}</a></h2><div class="stats">${stat("Pages", courseDone(c), c.pages.length)}${c.ticks.length ? stat("Items", c.ticks.filter(k => db.checks[k]).length, c.ticks.length) : ""}${c.problems.length ? stat("Problems", c.problems.filter(i => db.lc[i]).length, c.problems.length) : ""}${c.projects.length ? stat("Projects", c.projects.filter(p => db.done[`${c.id}/project/${p.id}`]).length, c.projects.length) : ""}</div>
  ${c.tracks.map(t => `<details class="fold"><summary>${t.title}</summary><ul class="ladder">${t.phases.flatMap(p => p.units).map(id => row(unitOf(c, id))).join("")}</ul></details>`).join("")}${c.progress.length ? `<details class="fold"><summary>Milestones and habits</summary><div class="prose">${c.progress.map(x => `<h3>${x.title}</h3>${x.html}`).join("")}</div></details>` : ""}</section>`).join("")}</main></div>`;
  $("#load").onchange = async e => {
    try {
      const got = JSON.parse(await e.target.files[0].text());
      if (!got || typeof got.done !== "object" || typeof got.last !== "object") throw 0;
      const next = blank(); for (const k in next) if (typeof got[k] === typeof next[k] && got[k]) next[k] = got[k];
      if (!confirm("Replace the progress in this browser with this copy?")) return;
      db = next; save(); progressPage(); dress(app); $("#msg").textContent = "Progress loaded.";
    } catch (err) { $("#msg").textContent = "That file isn't a progress copy from this site."; }
  };
}
const missing = () => { title("Page not found"); app.innerHTML = `<div class="shell solo narrow"><main id="main"><h1>Page not found</h1><p class="lead">There's no page at this address. <a href="#/">See all courses</a></p></main></div>`; };
const broken = () => { app.innerHTML = `<div class="shell solo narrow"><main id="main"><h1>This page didn't load</h1><p class="lead">Check that the site is still running, then try again.</p><button class="btn go" data-act="retry">Try again</button></main></div>`; };

/* ---------- search ---------- */
let index;
async function buildIndex() {
  const plain = h => new DOMParser().parseFromString(h, "text/html").body.textContent;
  const packs = await Promise.all(courses.map(c => load(`${c.id}/search`)));
  index = [
    ...packs.flatMap((rows, i) => rows.map(([t, w, h, x]) => ({t, w: `${w}`, h, x, c: courses[i].title}))),
    ...glossary.map(g => ({t: g.term, w: "Glossary", x: plain(g.html), h: "glossary?q=" + encodeURIComponent(g.term)})),
    ...courses.filter(c => c.practice).flatMap(c => c.practice.phases.flatMap(p => p.groups.flatMap(g => g.problems.map(q => ({t: q.name, w: `Practice · ${g.title || p.title}`, c: c.title, x: String(q.id), h: `practice/${c.id}/${p.id}?q=${q.id}`}))))),
  ].map(e => ({...e, tl: e.t.toLowerCase(), xl: e.x.toLowerCase()}));
}
function openSearch() {
  const d = $("#search");
  d.innerHTML = `<label class="field">${icon("search")}<input type="search" placeholder="Search every course" aria-label="Search"></label><div class="hits"><p class="empty">Try “hash map”, “idempotency” or “Two Sum”.</p></div>`;
  const input = $("input", d), hits = $(".hits", d);
  let sel = 0;
  const mark = () => $$("a", hits).forEach((a, i) => { a.classList.toggle("on", i === sel); if (i === sel) a.scrollIntoView({block: "nearest"}); });
  input.oninput = () => {
    const q = input.value.trim().toLowerCase(), words = q.split(/\s+/);
    if (!q) { hits.innerHTML = ""; return; }
    if (!index) { hits.innerHTML = `<p class="empty">Loading search</p>`; return; }
    const seen = new Set();
    const found = index.map(e => words.every(w => e.tl.includes(w) || e.xl.includes(w)) && {e, s: (e.tl === q ? 50 : 0) + (e.tl.startsWith(q) ? 20 : 0) + (e.tl.includes(q) ? 15 : 0) + (e.xl.includes(q) ? 5 : 0) + words.filter(w => e.tl.includes(w)).length * 4})
      .filter(Boolean).sort((a, b) => b.s - a.s).filter(({e}) => !seen.has(e.h) && seen.add(e.h)).slice(0, 14);
    hits.innerHTML = found.map(({e}) => { const i = e.xl.indexOf(e.xl.includes(q) ? q : words[0]), a = Math.max(0, i - 30); return `<a href="#/${e.h}"><b>${esc(e.t)}</b><small>${esc(e.w)}</small>${i >= 0 && e.x.length > 5 ? `<span>${a ? "…" : ""}${esc(e.x.slice(a, a + 110))}…</span>` : ""}</a>`; }).join("") || `<p class="empty">Nothing found. Try fewer or shorter words.</p>`;
    sel = 0; mark();
  };
  input.onkeydown = e => {
    const all = $$("a", hits), step = {ArrowDown: 1, ArrowUp: -1}[e.key];
    if (step && all.length) { e.preventDefault(); sel = (sel + step + all.length) % all.length; mark(); }
    if (e.key === "Enter" && all[sel]) { e.preventDefault(); location.hash = all[sel].getAttribute("href"); d.close(); }
  };
  hits.onclick = e => { if (e.target.closest("a")) d.close(); };
  d.onclick = e => { if (e.target === d) d.close(); };
  if (!d.open) d.showModal();
  input.focus();
  if (!index) buildIndex().then(() => input.isConnected && input.value && input.oninput(), () => { hits.innerHTML = `<p class="empty">Search didn't load. Close this and try again.</p>`; });
}

/* ---------- after each render ---------- */
let mermaid;
async function diagram(code) { // only a few pages have one, so the library loads on demand
  try {
    mermaid ||= (await import("https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs")).default;
    mermaid.initialize({startOnLoad: false, theme: document.documentElement.dataset.theme === "dark" ? "dark" : "neutral"});
    const {svg} = await mermaid.render("m" + Math.random().toString(36).slice(2), code.textContent);
    const box = document.createElement("div"); box.className = "diagram"; box.innerHTML = svg; code.parentElement.replaceWith(box);
  } catch (e) { /* offline: the source text stays */ }
}
function autoDone(b) { // ticking the last item on a list completes its page; unticking reopens it
  const list = b.closest("[data-auto]"), k = $(".mark")?.dataset.done;
  if (!list || !k) return;
  put("done", k, $$("[data-k]", list).every(x => x.checked) ? 1 : 0); paintDone(unitNow);
}
function dress(root) {
  $$("[data-k]", root).forEach(b => { b.checked = !!db.checks[b.dataset.k]; b.onchange = () => { put("checks", b.dataset.k, b.checked ? 1 : 0); autoDone(b); }; });
  $$("pre code[class^=language-]", root).forEach(c => { const lang = c.className.slice(9); if (lang === "mermaid") diagram(c); else c.innerHTML = highlight(c.textContent, lang); });
  const toc = $("#toc"), hs = $$(".prose h2[id], .prose h3[id]", app).filter(h => !h.closest("details"));
  if (toc && hs.length > 2) toc.innerHTML = `<h2>On this page</h2>${(hs.length > 40 ? hs.filter(h => h.tagName === "H2") : hs).map(h => `<a class="${h.tagName}" href="#" data-jump="${esc(h.id)}">${esc(h.textContent)}</a>`).join("")}`;
}
function jumpTo(id, smooth) {
  const el = document.getElementById(id); if (!el) return;
  for (let d = el.closest("details"); d; d = d.parentElement.closest("details")) d.open = true;
  el.scrollIntoView({behavior: smooth && !matchMedia("(prefers-reduced-motion: reduce)").matches ? "smooth" : "auto"});
}
let turn = 0;
async function route() {
  const mine = ++turn, live = () => mine === turn;
  if (Py.busy()) Py.stop();
  const [path, query = ""] = location.hash.replace(/^#\/?/, "").split("?");
  const [a, b, c2, d] = path.split("/").map(decodeURIComponent), q = new URLSearchParams(query), c = a === "c" && courseOf(b);
  unitNow = null; header(a);
  try {
    if (a === "c") await (!c ? missing() : !c2 ? coursePage(c, q.get("t")) : c2 === "guides" ? guidePage(c, d, live) : lesson(c, c2, d, live));
    else if (a === "projects" && c2) await projectPage(b, c2, d, live);
    else ({"": home, practice: () => practicePage(b, c2), projects: projectList, glossary: () => glossaryPage(b), progress: progressPage}[a] || missing)();
  } catch (e) { if (!live()) return; console.error(e); broken(); }
  if (!live()) return;
  dress(app);
  scrollTo(0, 0);
  if (q.get("h")) jumpTo(q.get("h"));
  if (q.get("q") && a === "glossary") { const i = $(".field input", app); i.value = q.get("q"); i.oninput({target: i}); }
  if (q.get("q") && a === "practice") { const i = $(`[data-lc="${q.get("q")}"]`); if (i) { i.closest("details").open = true; i.closest("li").classList.add("found"); i.scrollIntoView({block: "center"}); } }
  const cur = $(".lessons .card [aria-current]"), box = $(".lessons .card"); if (cur && box) box.scrollTop = cur.offsetTop - box.clientHeight / 2;
}
document.addEventListener("click", e => {
  const jump = e.target.closest("[data-jump]");
  if (jump) { e.preventDefault(); jumpTo(jump.dataset.jump, true); return; }
  const mark = e.target.closest("[data-done]");
  if (mark) { const k = mark.dataset.done; put("done", k, db.done[k] ? 0 : 1); unitNow ? paintDone(unitNow) : paintMark(); return; }
  const act = e.target.closest("[data-act]");
  if (!act) return;
  if (act.dataset.act === "search") openSearch();
  if (act.dataset.act === "retry") route();
  if (act.dataset.act === "theme") { const t = document.documentElement.dataset.theme === "dark" ? "light" : "dark"; document.documentElement.dataset.theme = db.theme = t; save(); act.innerHTML = icon(t === "dark" ? "sun" : "moon"); }
  if (act.dataset.act === "drawer") { const open = act.parentElement.classList.toggle("open"); act.setAttribute("aria-expanded", open); }
  if (act.dataset.act === "export") { const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([JSON.stringify(db, null, 1)], {type: "application/json"})); a.download = "meshverse-progress.json"; a.click(); }
});
document.addEventListener("keydown", e => { if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") { e.preventDefault(); openSearch(); } });
$(".skip").onclick = e => { e.preventDefault(); const m = $("#main"); m.tabIndex = -1; m.focus(); };
addEventListener("hashchange", route);
route();
