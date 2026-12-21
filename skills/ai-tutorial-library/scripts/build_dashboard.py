#!/usr/bin/env python3
"""
Build a searchable, filterable dashboard for a folder of course/tutorial subfolders.

Given a root folder (each immediate subfolder = one course) and a JSON file
describing category + tags for each course, this script:

  1. Generates a `course-home.html` browse page inside every course subfolder,
     listing that folder's contents (files/subfolders, sizes, modified dates).
     Any subfolder inside a course (a "section" or "module") also gets its
     own `index.html` one level deeper, so browsing carries all the way down
     instead of dropping into a raw OS folder listing after the first click.
  2. Generates a single `course-finder.html` dashboard at the root, with:
     - search, sort, and category/tag filtering
     - a "date added" filter (derived from each course folder's own filesystem
       modified time, which is stable even if files are added inside it later)
     - each course's folder size (computed by walking its files), shown per
       course and sortable/filterable, useful for spotting which large
       folders are eating disk space
     - per-course progress tracking (Not started / In progress / Done) and
       starring, persisted in the browser via localStorage
     - a "Surprise me" random-pick button
     - conservative near-duplicate detection (flagged for manual review, never
       auto-merged) and a build-time broken-link check
     - a light/dark/auto theme toggle

Usage:
    python3 build_dashboard.py --root "/path/to/tutorials" \\
        --courses courses.json --title "My Tutorials - Course Finder"

`courses.json` is a JSON array of objects, one per course subfolder:
    [{"category": "Video Editing", "name": "Premiere Pro Basics", "tags": ["Video Editing", "Premiere Pro"]}, ...]

- `name` MUST exactly match the subfolder's name under --root.
- `tags[0]` is conventionally the category itself (kept for backward
  compatibility with the tag-count math); pass it as the first tag.
- `category` groups courses into collapsible sections in the dashboard.
- `dateAdded`, `path`, `dupGroup`, `brokenLink`, and `sizeBytes` are computed
  by this script -- don't include them in courses.json.

Re-run this script any time to rescan: it regenerates every course-home.html
and rebuilds the dashboard from the current courses.json + folder listing.
Folder modified-time is used as "date added" and is stable across reruns on
most filesystems (adding a file inside a folder does not bump the folder's
own mtime on Windows/NTFS; behavior can differ on some Linux filesystems).
"""

import argparse
import difflib
import html
import json
import os
import sys
import datetime
from collections import defaultdict

DUP_THRESHOLD = 0.95  # conservative: only very close name matches get flagged


def format_size(n):
    if n < 1024:
        return f"{n} B"
    if n < 1024 ** 2:
        return f"{n / 1024:,.1f} KB"
    if n < 1024 ** 3:
        return f"{n / 1024 ** 2:,.1f} MB"
    return f"{n / 1024 ** 3:,.1f} GB"


def norm_name(name):
    n = name.lower()
    n = "".join(ch if ch.isalnum() or ch == " " else " " for ch in n)
    return " ".join(n.split())


def detect_duplicates(courses):
    """Union-find on near-identical normalized names. Conservative threshold:
    flags candidates for human review, never auto-merges or deletes anything."""
    names = [norm_name(c["name"]) for c in courses]
    n = len(courses)
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    buckets = defaultdict(list)
    for i, nm in enumerate(names):
        words = nm.split()
        buckets[words[0] if words else ""].append(i)

    for idxs in buckets.values():
        for a in range(len(idxs)):
            for b in range(a + 1, len(idxs)):
                i, j = idxs[a], idxs[b]
                ratio = difflib.SequenceMatcher(None, names[i], names[j]).ratio()
                if ratio >= DUP_THRESHOLD:
                    union(i, j)

    groups = defaultdict(list)
    for i in range(n):
        groups[find(i)].append(i)

    group_id = 0
    for idxs in groups.values():
        if len(idxs) > 1:
            group_id += 1
            for i in idxs:
                courses[i]["dupGroup"] = group_id
    return courses


def dir_size(path):
    """Recursive folder size in bytes, tolerant of permission errors and
    symlinks (skipped to avoid double-counting or loops)."""
    total = 0
    stack = [path]
    while stack:
        cur = stack.pop()
        try:
            with os.scandir(cur) as it:
                for entry in it:
                    try:
                        if entry.is_symlink():
                            continue
                        if entry.is_dir(follow_symlinks=False):
                            stack.append(entry.path)
                        else:
                            total += entry.stat(follow_symlinks=False).st_size
                    except OSError:
                        continue
        except OSError:
            continue
    return total


def join_path(root, *parts):
    """Join path parts using the same separator style as `root`, so links work
    whether this targets a Windows path (G:\\Tutorials) or a POSIX path
    (/home/user/tutorials)."""
    sep = "\\" if "\\" in root and "/" not in root else "/"
    cleaned = root.rstrip("\\/")
    return sep.join([cleaned, *parts])


HOME_TEMPLATE = '''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>__TITLE__</title>
  <style>
    :root { color-scheme: light dark; --bg:#101218; --surface:#191d27; --surface2:#222838; --text:#f0f3fa; --muted:#aeb7c7; --line:#343c4e; --accent:#84a9ff; }
    @media (prefers-color-scheme: light) { :root { --bg:#f5f7fb; --surface:#fff; --surface2:#eef2f8; --text:#182033; --muted:#536078; --line:#d5dbea; --accent:#285ec9; } }
    * { box-sizing:border-box; }
    body { margin:0; background:var(--bg); color:var(--text); font:15px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif; }
    main { max-width:1180px; margin:auto; padding:28px 20px 48px; }
    a { color:inherit; text-decoration:none; } a:hover { color:var(--accent); text-decoration:underline; }
    .back { color:var(--accent); display:inline-block; margin-bottom:16px; }
    h1 { font-size:1.55rem; margin:0 0 4px; overflow-wrap:anywhere; }
    .subtitle, .status { color:var(--muted); margin:0 0 18px; }
    .desc { color:var(--text); opacity:.9; margin:0 0 14px; max-width:70ch; line-height:1.5; }
    input { width:100%; padding:13px 15px; border:1px solid var(--line); border-radius:10px; background:var(--surface); color:var(--text); font:inherit; }
    ul { list-style:none; margin:16px 0 0; padding:0; background:var(--surface); border:1px solid var(--line); border-radius:10px; overflow:hidden; }
    li { border-top:1px solid var(--line); } li:first-child { border-top:0; }
    .item { display:flex; gap:14px; align-items:center; padding:11px 14px; }
    .icon { color:var(--accent); min-width:3.2rem; text-align:center; } .name { flex:1; overflow-wrap:anywhere; }
    .meta { color:var(--muted); font-size:.85rem; text-align:right; white-space:nowrap; }
    .empty { color:var(--muted); padding:16px 0; }
    @media (max-width:640px) { .item { align-items:flex-start; } .meta { white-space:normal; max-width:9rem; } }
  </style>
</head>
<body>
  <main>
    <a class="back" href="__HOME_URL__">&larr; All courses</a>
    <h1>__TITLE__</h1>
    __DESC_BLOCK__
    <p class="subtitle">Course contents</p>
    <input id="search" type="search" placeholder="Search this course..." autocomplete="off">
    <p id="status" class="status"></p>
    <ul id="items" aria-label="Course contents"></ul>
  </main>
  <script>
    const items = __ITEM_DATA__;
    const search = document.getElementById('search');
    const list = document.getElementById('items');
    const status = document.getElementById('status');
    const esc = value => String(value).replace(/[&<>'"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[c]));
    const encodePath = path => 'file:///' + path.replace(/\\\\/g, '/').split('/').map(encodeURIComponent).join('/');
    function render() {
      const query = search.value.trim().toLowerCase();
      const matched = items.filter(item => item.name.toLowerCase().includes(query));
      status.textContent = `${matched.length} of ${items.length} items - Last updated: __STAMP__`;
      list.innerHTML = matched.map(item => `<li><a class="item" href="${encodePath(item.path)}"><span class="icon" aria-hidden="true">${item.kind === 'Folder' ? '[DIR]' : '[FILE]'}</span><span class="name">${esc(item.name)}</span><span class="meta">${esc(item.kind)}${item.size ? ' - ' + esc(item.size) : ''}<br>${esc(item.modified)}</span></a></li>`).join('') || '<li class="empty">No matching items.</li>';
    }
    search.addEventListener('input', render);
    render();
  </script>
</body>
</html>
'''


SECTION_TEMPLATE = '''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>__TITLE__</title>
  <style>
    :root { color-scheme: light dark; --bg:#101218; --surface:#191d27; --surface2:#222838; --text:#f0f3fa; --muted:#aeb7c7; --line:#343c4e; --accent:#84a9ff; }
    @media (prefers-color-scheme: light) { :root { --bg:#f5f7fb; --surface:#fff; --surface2:#eef2f8; --text:#182033; --muted:#536078; --line:#d5dbea; --accent:#285ec9; } }
    * { box-sizing:border-box; }
    body { margin:0; background:var(--bg); color:var(--text); font:15px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif; }
    main { max-width:1180px; margin:auto; padding:28px 20px 48px; }
    a { color:inherit; text-decoration:none; } a:hover { color:var(--accent); text-decoration:underline; }
    .crumbs { color:var(--muted); margin:0 0 16px; }
    .crumbs a { color:var(--accent); } .crumbs a:hover { text-decoration:underline; }
    h1 { font-size:1.55rem; margin:0 0 4px; overflow-wrap:anywhere; }
    .subtitle, .status { color:var(--muted); margin:0 0 18px; }
    input { width:100%; padding:13px 15px; border:1px solid var(--line); border-radius:10px; background:var(--surface); color:var(--text); font:inherit; }
    ul { list-style:none; margin:16px 0 0; padding:0; background:var(--surface); border:1px solid var(--line); border-radius:10px; overflow:hidden; }
    li { border-top:1px solid var(--line); } li:first-child { border-top:0; }
    .item { display:flex; gap:14px; align-items:center; padding:11px 14px; }
    .icon { color:var(--accent); min-width:3.2rem; text-align:center; } .name { flex:1; overflow-wrap:anywhere; }
    .meta { color:var(--muted); font-size:.85rem; text-align:right; white-space:nowrap; }
    .empty { color:var(--muted); padding:16px 0; }
    @media (max-width:640px) { .item { align-items:flex-start; } .meta { white-space:normal; max-width:9rem; } }
  </style>
</head>
<body>
  <main>
    <p class="crumbs"><a href="__HOME_URL__">&larr; All courses</a> &rsaquo; <a href="__COURSE_URL__">__COURSE_NAME__</a></p>
    <h1>__TITLE__</h1>
    <p class="subtitle">Section contents</p>
    <input id="search" type="search" placeholder="Search this section..." autocomplete="off">
    <p id="status" class="status"></p>
    <ul id="items" aria-label="Section contents"></ul>
  </main>
  <script>
    const items = __ITEM_DATA__;
    const search = document.getElementById('search');
    const list = document.getElementById('items');
    const status = document.getElementById('status');
    const esc = value => String(value).replace(/[&<>'"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[c]));
    const encodePath = path => 'file:///' + path.replace(/\\\\/g, '/').split('/').map(encodeURIComponent).join('/');
    function render() {
      const query = search.value.trim().toLowerCase();
      const matched = items.filter(item => item.name.toLowerCase().includes(query));
      status.textContent = `${matched.length} of ${items.length} items - Last updated: __STAMP__`;
      list.innerHTML = matched.map(item => `<li><a class="item" href="${encodePath(item.path)}"><span class="icon" aria-hidden="true">${item.kind === 'Folder' ? '[DIR]' : '[FILE]'}</span><span class="name">${esc(item.name)}</span><span class="meta">${esc(item.kind)}${item.size ? ' - ' + esc(item.size) : ''}<br>${esc(item.modified)}</span></a></li>`).join('') || '<li class="empty">No matching items.</li>';
    }
    search.addEventListener('input', render);
    render();
  </script>
</body>
</html>
'''


def build_section_homes(scan_root, link_root, courses, stamp):
    """Generates an `index.html` inside every immediate subfolder of every
    course folder (the "section" level, one level below the course itself),
    listing that section's own immediate contents. Returns (written_count,
    section_index) where section_index is a set of (course_name, section_name)
    tuples for every section an index.html was successfully written into --
    build_course_homes uses this set to link a course's folder items to the
    section's index.html instead of the bare folder."""
    home_url = "file:///" + join_path(link_root, "course-finder.html").replace("\\", "/").replace(" ", "%20")
    written = 0
    section_index = set()
    for c in courses:
        course_folder = os.path.join(scan_root, c["name"])
        if not os.path.isdir(course_folder):
            continue
        course_url = "file:///" + join_path(link_root, c["name"], "course-home.html").replace("\\", "/").replace(" ", "%20")
        try:
            with os.scandir(course_folder) as it:
                section_dirs = [e.name for e in it if e.is_dir(follow_symlinks=False)]
        except OSError:
            continue
        for sec_name in section_dirs:
            sec_folder = os.path.join(course_folder, sec_name)
            entries = []
            try:
                with os.scandir(sec_folder) as it2:
                    for entry in it2:
                        if entry.name == "index.html":
                            continue
                        try:
                            st = entry.stat(follow_symlinks=False)
                        except OSError:
                            continue
                        is_dir = entry.is_dir(follow_symlinks=False)
                        mtime = datetime.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M")
                        entries.append({
                            "name": entry.name,
                            "kind": "Folder" if is_dir else "File",
                            "path": join_path(link_root, c["name"], sec_name, entry.name),
                            "size": "" if is_dir else format_size(st.st_size),
                            "modified": mtime,
                        })
            except OSError:
                continue
            entries.sort(key=lambda e: (e["kind"] != "Folder", e["name"].lower()))
            item_json = json.dumps(entries, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
            page = (SECTION_TEMPLATE
                    .replace("__TITLE__", html.escape(sec_name))
                    .replace("__HOME_URL__", home_url)
                    .replace("__COURSE_URL__", course_url)
                    .replace("__COURSE_NAME__", html.escape(c["name"]))
                    .replace("__ITEM_DATA__", item_json)
                    .replace("__STAMP__", stamp))
            try:
                with open(os.path.join(sec_folder, "index.html"), "w", encoding="utf-8") as f:
                    f.write(page)
            except OSError:
                continue
            written += 1
            section_index.add((c["name"], sec_name))
    return written, section_index


def build_course_homes(scan_root, link_root, courses, stamp, section_index=None):
    """scan_root is the actual filesystem path to read files from (may be a
    sandbox mount). link_root is the path that should appear inside the
    generated href/file:// links, i.e. what the user's own OS/browser will
    resolve -- these differ whenever --scan-root was passed.

    section_index, if given (see build_section_homes), is a set of
    (course_name, section_name) tuples; a folder item matching an entry in
    this set links to that section's own index.html instead of the bare
    folder, so the browse experience carries one level deeper."""
    home_url = "file:///" + join_path(link_root, "course-finder.html").replace("\\", "/").replace(" ", "%20")
    section_index = section_index or set()
    written = 0
    for c in courses:
        folder = os.path.join(scan_root, c["name"])
        if not os.path.isdir(folder):
            print(f"  SKIP (folder not found): {c['name']}", file=sys.stderr)
            continue
        entries = []
        with os.scandir(folder) as it:
            for entry in it:
                if entry.name == "course-home.html":
                    continue
                st = entry.stat(follow_symlinks=False)
                is_dir = entry.is_dir(follow_symlinks=False)
                mtime = datetime.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M")
                if is_dir and (c["name"], entry.name) in section_index:
                    item_path = join_path(link_root, c["name"], entry.name, "index.html")
                else:
                    item_path = join_path(link_root, c["name"], entry.name)
                entries.append({
                    "name": entry.name,
                    "kind": "Folder" if is_dir else "File",
                    "path": item_path,
                    "size": "" if is_dir else format_size(st.st_size),
                    "modified": mtime,
                })
        entries.sort(key=lambda e: (e["kind"] != "Folder", e["name"].lower()))
        item_json = json.dumps(entries, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
        desc = (c.get("desc") or "").strip()
        desc_block = f'<p class="desc">{html.escape(desc)}</p>' if desc else ""
        page = (HOME_TEMPLATE
                .replace("__TITLE__", html.escape(c["name"]))
                .replace("__HOME_URL__", home_url)
                .replace("__ITEM_DATA__", item_json)
                .replace("__DESC_BLOCK__", desc_block)
                .replace("__STAMP__", stamp))
        with open(os.path.join(folder, "course-home.html"), "w", encoding="utf-8") as f:
            f.write(page)
        written += 1
    return written


DASHBOARD_TEMPLATE_PATH = os.path.join(os.path.dirname(__file__), "dashboard_template.html")


def build_dashboard(root, courses, title, out_path, stamp):
    with open(DASHBOARD_TEMPLATE_PATH, encoding="utf-8") as f:
        template = f.read()
    courses_literal = json.dumps(courses, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
    page = (template
            .replace("__TITLE__", html.escape(title))
            .replace("__COURSES_JSON__", courses_literal)
            .replace("__TODAY__", stamp))
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(page)


GLOSSARY_TEMPLATE_PATH = os.path.join(os.path.dirname(__file__), "glossary_template.html")


def build_glossary(courses, glossary_data, title, out_path):
    """glossary_data shape: {"categories": {catName: description}, "tags": {tagName: [group, description]}}.
    Categories/tags present in `courses` but missing from glossary_data get a
    placeholder description rather than failing the build -- this keeps a
    partially-written glossary usable while descriptions are being filled in."""
    from collections import Counter

    cat_counts = Counter(c["category"] for c in courses)
    categories = sorted(cat_counts.keys())
    cat_desc = glossary_data.get("categories", {})
    cat_out = [
        {"name": cat, "count": cat_counts[cat], "desc": cat_desc.get(cat, "No description yet.")}
        for cat in categories
    ]

    tag_counts = Counter()
    for c in courses:
        for t in c["tags"][1:]:
            tag_counts[t] += 1
    tag_info = glossary_data.get("tags", {})
    tag_out = []
    for tag in sorted(tag_counts.keys()):
        group, desc = tag_info.get(tag, ["Other", "No description yet."])
        tag_out.append({"name": tag, "group": group, "desc": desc, "count": tag_counts[tag]})

    with open(GLOSSARY_TEMPLATE_PATH, encoding="utf-8") as f:
        template = f.read()
    data_literal = json.dumps({"categories": cat_out, "tags": tag_out}, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
    page = (template
            .replace("__TITLE__", html.escape(title))
            .replace("__GLOSSARY_DATA__", data_literal))
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(page)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", required=True, help="Folder containing the course subfolders (the path style, / or \\, determines the links Windows/Mac/Linux will use)")
    ap.add_argument("--courses", required=True, help="Path to a JSON file: [{\"category\":...,\"name\":...,\"tags\":[...]}, ...]")
    ap.add_argument("--title", default="Course Finder", help="Dashboard title, e.g. 'My Tutorials - Course Finder'")
    ap.add_argument("--out", default=None, help="Output path for course-finder.html (defaults to <root>/course-finder.html style, written under --scan-root)")
    ap.add_argument("--scan-root", default=None, help="Actual filesystem path to scan/write into, if different from --root (e.g. root is a Windows path for links, but this process runs on Linux against a mounted copy of that folder). Defaults to --root.")
    ap.add_argument("--skip-sizes", action="store_true", help="Skip computing folder sizes (faster rescans for very large libraries; existing sizeBytes values from courses.json, if any, are kept as-is)")
    ap.add_argument("--glossary", default=None, help="Path to a JSON file: {\"categories\": {catName: description}, \"tags\": {tagName: [group, description]}}. If given, also generates glossary.html next to course-finder.html, and the dashboard's sidebar links to it.")
    args = ap.parse_args()

    scan_root = args.scan_root or args.root
    if not os.path.isdir(scan_root):
        print(f"ERROR: scan root does not exist: {scan_root}", file=sys.stderr)
        sys.exit(1)

    with open(args.courses, encoding="utf-8") as f:
        courses = json.load(f)

    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    today = datetime.datetime.now().strftime("%Y-%m-%d")

    # compute dateAdded from each course folder's own mtime
    missing = []
    for c in courses:
        folder = os.path.join(scan_root, c["name"])
        if not os.path.isdir(folder):
            missing.append(c["name"])
            continue
        st = os.stat(folder)
        c["dateAdded"] = datetime.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d")
        c["path"] = join_path(args.root, c["name"], "course-home.html")

    if missing:
        print(f"WARNING: {len(missing)} course(s) in courses.json have no matching folder and were skipped:", file=sys.stderr)
        for m in missing:
            print(f"  - {m}", file=sys.stderr)
        courses = [c for c in courses if c["name"] not in missing]

    if not args.skip_sizes:
        print(f"Computing folder sizes for {len(courses)} courses (this walks every file, can take a while for large libraries)...")
        for c in courses:
            folder = os.path.join(scan_root, c["name"])
            c["sizeBytes"] = dir_size(folder)
        print("  done")

    print(f"Building section-level index.html pages (one level below each course)...")
    written_sections, section_index = build_section_homes(scan_root, args.root, courses, stamp)
    print(f"  wrote {written_sections} section index.html pages")

    print(f"Building course-home.html pages for {len(courses)} courses...")
    written = build_course_homes(scan_root, args.root, courses, stamp, section_index)
    print(f"  wrote {written} course-home.html pages")

    print("Checking for near-duplicate course names (conservative, for manual review)...")
    courses = detect_duplicates(courses)
    dup_count = sum(1 for c in courses if c.get("dupGroup"))
    print(f"  flagged {dup_count} course(s) as possible duplicates")

    print("Verifying every course's course-home.html now exists...")
    broken = 0
    for c in courses:
        if not os.path.isfile(os.path.join(scan_root, c["name"], "course-home.html")):
            c["brokenLink"] = True
            broken += 1
    print(f"  broken links: {broken}")

    out_path = args.out or os.path.join(scan_root, "course-finder.html")
    print(f"Writing dashboard to {out_path} ...")
    build_dashboard(args.root, courses, args.title, out_path, today)

    if args.glossary:
        with open(args.glossary, encoding="utf-8") as f:
            glossary_data = json.load(f)
        glossary_out = os.path.join(os.path.dirname(out_path), "glossary.html")
        print(f"Writing glossary to {glossary_out} ...")
        build_glossary(courses, glossary_data, args.title, glossary_out)

    print()
    print(f"Done. {len(courses)} courses, {len(set(c['category'] for c in courses))} categories, "
          f"{len(set(t for c in courses for t in c['tags'][1:]))} tags.")


if __name__ == "__main__":
    main()
