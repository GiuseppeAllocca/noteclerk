#!/usr/bin/env python3
"""Read-only check of a noteclerk vault. It prints a report and never writes, moves or fixes a file.

Usage:
    python3 check_vault.py [VAULT] [--all]

VAULT is the vault folder, or any folder inside it (default: the current one).

What it reports, most important first:
    decision   open decisions that are old, undated, or left in a finished context
    state      trackers, pages, indexes and Dashboard that disagree or are out of date
    deadline   deadlines in the Dashboard that have passed
    link       broken or ambiguous links in the files the agent keeps
    note-link  links in the user's notes with no file behind them (maybe notes still to write)
    waiting    files left in raw/ or drafts/ for a long time
    orphan     notes of an active context that nothing links to
    size       trackers that have grown too long
    setup      placeholders left over from the setup
    privacy    possible bank account or card numbers

A finding the user is happy with is accepted with a line in the schema:
    - accept: link `wiki/study/Old notes/*` — imported, stays as it is
(the kind, or * for every kind; then the file, where * matches anything; then the reason)

Exit codes: 0 the check ran, with or without findings; 2 it could not run.
Python 3.8 or later, standard library only. No network.
"""
import argparse
import datetime as dt
import fnmatch
import os
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote

KINDS = ("decision", "state", "deadline", "link", "note-link", "waiting", "orphan", "size", "setup", "privacy")
STATUSES = ("active", "done", "paused")
SCHEMA_FILES = ("CLAUDE.md", "AGENTS.md", "GEMINI.md")
SCHEMA_TITLE = "# Vault schema (noteclerk)"
DECISION_DAYS, TRACKER_DAYS, RAW_DAYS, DRAFT_DAYS = 14, 30, 7, 30
TRACKER_CHARS = 8000
SHOWN = 15  # findings printed per kind, unless --all

SKIP_DIRS = {"node_modules", "__pycache__"}  # and every folder starting with a dot
SKIP_FILES = {"Icon\r", "desktop.ini", "Thumbs.db"}  # and every file starting with a dot
ISO = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
MATH = re.compile(r"\$\$.*?\$\$|\$[^$\n]+\$", re.S)
WIKILINK = re.compile(r"\[\[([^\[\]\n]+)\]\]")
MDLINK = re.compile(r"\[[^\]\n]*\]\((<[^>\n]+>|[^)\s]+)(?:\s+\"[^\"\n]*\")?\)")


def key(text):
    return unicodedata.normalize("NFC", text).casefold()


def to_date(text):
    try:
        return dt.date.fromisoformat(text)
    except ValueError:
        return None


def first_date(text):
    """The first date above the first section: "Last updated", in whatever language."""
    m = ISO.search(re.split(r"^## ", text, maxsplit=1, flags=re.M)[0])
    return to_date(m.group()) if m else None


def front_matter(text):
    m = re.match(r"---\n(.*?)\n---(\n|$)", text, re.S)
    pairs = (line.split(":", 1) for line in m.group(1).split("\n") if ":" in line) if m else ()
    return {k.strip(): v.strip().strip("\"'") for k, v in pairs}


def blank(m):
    return re.sub(r"[^\n]", " ", m.group())


def plain(text):
    """The text with code and comments blanked out; line numbers stay the same."""
    text = re.sub(r"^[ \t>]*(```|~~~).*?(^[ \t>]*\1[^\n]*$|\Z)", blank, text, flags=re.S | re.M)
    text = re.sub(r"<!--.*?-->|%%.*?%%", blank, text, flags=re.S)
    text = re.sub(r"`[^`\n]*`", blank, text)
    return re.sub(r"\$\$.*?\$\$", lambda m: blank(m) if "[[" not in m.group() else m.group(), text, flags=re.S)


def heading(text):
    text = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", key(text))
    return " ".join(re.sub(r"[*_`=~\[\]#|^:%\\]", " ", text).split())


def cells(line):
    """The cells of a table row. The | of a link, escaped or not, does not split a cell."""
    line = WIKILINK.sub(lambda m: m.group().replace("\\|", "\0").replace("|", "\0"), line.strip())
    line = line.replace("\\|", "\0").strip("|")
    return [c.strip().replace("\0", "|") for c in line.split("|")]


class Vault:
    def __init__(self, root, schema, today):
        self.root, self.schema, self.today = root, schema, today
        self.found = []  # (kind, file, line, message)
        self.files, self.folders, self.text = [], set(), {}
        for folder, subs, names in os.walk(root):
            subs[:] = sorted(s for s in subs if not s.startswith(".") and s not in SKIP_DIRS)
            rel = Path(folder).relative_to(root).as_posix()
            self.folders.add(key(rel))
            prefix = "" if rel == "." else rel + "/"
            self.files += [prefix + n for n in sorted(names) if not n.startswith(".") and n not in SKIP_FILES]
        self.by_path, self.by_name = {}, defaultdict(list)
        for f in self.files:
            for alias in {f, f[:-3] if f.lower().endswith(".md") else f}:
                self.by_path[key(alias)] = f
                self.by_name[key(alias.rsplit("/", 1)[-1])].append(f)
        self.notes = [f for f in self.files
                      if f.lower().endswith(".md") and not key(f).startswith(("templates/", "backups/"))]
        for f in self.notes:
            try:
                self.text[f] = (root / f).read_text(encoding="utf-8-sig", errors="replace")
            except OSError as e:
                self.text[f] = ""
                self.add("setup", f, 0, "could not be read (%s)" % e.strerror)
        self.plain = {f: plain(t) for f, t in self.text.items()}
        self.contexts = {}  # context page -> status
        self.linked = set()
        self.front = {schema}  # files kept in the root: the schema, the Dashboard and the Index

    def add(self, kind, file, line, message):
        self.found.append((kind, file, line, message))

    def age(self, date):
        return (self.today - date).days

    def file_age(self, f):
        # shortcut: the later of "modified" and "changed on disk" is only close to the day the file
        # arrived, and syncing can reset it; keep a record of first sightings if that is not enough
        s = (self.root / f).stat()
        return self.age(dt.date.fromtimestamp(max(s.st_mtime, s.st_ctime)))

    # links

    def resolve(self, source, target, wiki):
        """The files a link may point to. A markdown link may also point to a folder."""
        target = target.strip().rstrip("\\").strip()
        if not target:
            return [source]
        here = os.path.dirname(source)
        beside = os.path.normpath(os.path.join(here, target)).replace(os.sep, "/")
        absolute = key(target.lstrip("/").rstrip("/"))
        for path in ((absolute, key(beside)) if wiki else (key(beside), absolute)):
            if path in self.by_path:
                return [self.by_path[path]]
            if path in self.folders and not wiki:
                return [path]
        if not wiki:
            return []
        if "/" in target:
            return sorted({f for p, f in self.by_path.items() if p.endswith("/" + absolute)})
        return self.by_name.get(absolute, [])

    def links(self, f, text):
        """Every link in the text: (what is written, candidate files, section or None)."""
        for m in WIKILINK.finditer(text):
            target = re.split(r"\\?\|", m.group(1), maxsplit=1)[0]
            name, _, section = target.partition("#")
            yield target, self.resolve(f, name, True), section
        for m in MDLINK.finditer(MATH.sub(blank, text)):  # y[n](k) in a formula is not a link
            target = m.group(1).strip("<>")
            if re.match(r"[a-z][a-z0-9+.-]*:|#", target, re.I):
                continue
            name = target.split("#")[0].split("?")[0]  # before decoding: %23 is a # in the file name
            yield unquote(target), self.resolve(f, unquote(name), False), None

    def has_section(self, f, section):
        if section.startswith("^"):
            return re.search(re.escape(section) + r"\s*$", self.text[f], re.M)
        titles = re.findall(r"^#{1,6}\s+(.+?)\s*$", self.plain[f], re.M)
        return heading(section.split("#")[-1]) in map(heading, titles)

    def check_links(self):
        for f in self.notes:
            if f == self.schema or f.startswith("raw/") or "/materials/" in f:
                continue  # the links in the schema are examples
            kept = self.is_kept(f)
            for n, line in enumerate(self.plain[f].split("\n"), 1):
                for written, targets, section in self.links(f, line):
                    if not is_log(f):
                        self.linked.update(t for t in targets if t != f)
                    kind = "link" if kept else "note-link"
                    if not targets:
                        self.add(kind, f, n, "no file for the link: %s" % written)
                    elif len(targets) > 1:
                        if kept:
                            self.add(kind, f, n, "%s could be any of %d files, write the path: %s"
                                     % (written, len(targets), ", ".join(targets[:4])))
                    elif section and targets[0] in self.text and not self.has_section(targets[0], section):
                        self.add(kind, f, n, "no such section: %s" % written)

    # contexts

    def is_kept(self, f):
        """Files the agent keeps, as opposed to the user's notes."""
        if f in self.contexts:  # in a vault set up in place, the page is a note of the user, without a status
            return "status" in front_matter(self.text[f])
        return (f in self.front or is_log(f) or f.startswith("wiki/maps/")
                or os.path.basename(f) in ("_index.md", "TRACKER.md") or os.path.basename(f).startswith("TRACKER "))

    def read_contexts(self):
        if not any(f.endswith("/_index.md") for f in self.notes):
            self.add("setup", "_index.md", 0, "no area has one, so no context was checked")
        for f in self.notes:
            if "/" not in f and any(t[0].endswith("/_index.md") for _, t, _ in self.links(f, self.plain[f]) if t):
                self.front.add(f)
            if not f.endswith("/_index.md"):
                continue
            for n, line in enumerate(self.plain[f].split("\n"), 1):
                targets = next((t for _, t, _ in self.links(f, line)), []) if re.match(r"\s*[-*] ", line) else []
                if len(targets) != 1 or targets[0] not in self.text or targets[0].endswith("/_index.md"):
                    continue  # a broken link is reported by check_links
                page = targets[0]
                listed = re.search(r"\b(active|done|paused)\W*$", line)
                status = front_matter(self.text[page]).get("status") or (listed.group(1) if listed else "")
                self.contexts[page] = status
                if status not in STATUSES:
                    self.add("state", page, 0, "the status is %s, it should be active, done or paused"
                             % ("“%s”" % status if status else "missing"))
                elif listed and listed.group(1) != status:
                    self.add("state", f, n, "%s is %s here and %s on its page" % (stem(page), listed.group(1), status))
        homes = {os.path.dirname(p) for p in self.contexts}
        for folder in sorted({"/".join(f.split("/")[:3]) for f in self.notes if f.startswith("wiki/")
                              and f.count("/") > 2 and not f.startswith("wiki/maps/")}):
            if not any(h == folder or h.startswith(folder + "/") for h in homes):
                self.add("state", folder + "/", 0, "this folder is not in its area's _index.md")

    def check_trackers(self):
        self.updated = {}
        for page, status in self.contexts.items():
            home = os.path.dirname(page)
            tracker = home + "/TRACKER.md"
            own = "%s/TRACKER %s.md" % (home, stem(page))  # a context that is one note in a shared folder
            if own in self.text:
                tracker = own
            if tracker not in self.text:
                if status == "active":
                    self.add("state", page, 0, "active, but it has no TRACKER.md")
                continue
            text = self.plain[tracker]
            still_open = [(n, to_date(m.group(1) or ""), m.group(2).strip()[:120])
                          for n, line in enumerate(text.split("\n"), 1)
                          for m in [re.match(r"\s*[-*] \[ \]\s*(\d{4}-\d{2}-\d{2})?(.*)", line)] if m]
            if status == "done" and still_open:
                self.add("decision", tracker, 0, "the context is done, but %d still open" % len(still_open))
            if status != "active":
                continue
            for n, date, what in still_open:
                if not date:
                    self.add("decision", tracker, n, "open, without a date: %s" % what)
                elif self.age(date) > DECISION_DAYS:
                    self.add("decision", tracker, n, "open for %d days: %s" % (self.age(date), what))
            date = self.updated[page] = first_date(text)
            entries = [d for f in self.notes if os.path.dirname(f) == home and is_log(f)
                       and (tracker != own or key(stem(f)) == key("Log " + stem(page)))
                       for d in map(to_date, re.findall(r"^## \W*(\d{4}-\d{2}-\d{2})", self.plain[f], re.M)) if d]
            if not date:
                self.add("state", tracker, 0, "no date of last update at the top")
            elif entries and max(entries) > date:
                self.add("state", tracker, 0, "updated on %s, but the log has an entry of %s" % (date, max(entries)))
            elif self.age(date) > TRACKER_DAYS:
                self.add("state", tracker, 0, "not updated for %d days: still active, or paused?" % self.age(date))
            inner = tuple(h + "/" for h in map(os.path.dirname, self.contexts) if h.startswith(home + "/"))
            mtime = lambda f: (self.root / f).stat().st_mtime
            # the hour is for copied or cloned vaults, where every file gets the same recent date
            changed = [f for f in self.notes if date and f.startswith(home + "/") and not self.is_kept(f)
                       and "/materials/" not in f and not (inner and f.startswith(inner))
                       and (tracker != own or f == page)
                       and dt.date.fromtimestamp(mtime(f)) > date and mtime(f) > mtime(tracker) + 3600]
            if changed:
                self.add("state", tracker, 0, "updated on %s, but %d of the notes changed later (%s)"
                         % (date, len(changed), ", ".join(map(stem, changed[:3]))))
            if len(self.text[tracker]) > TRACKER_CHARS:
                self.add("size", tracker, 0, "%d characters: move history to the log" % len(self.text[tracker]))

    def check_dashboard(self):
        """The Dashboard's name follows the user's language, so it is recognized by its table of contexts,
        or by its list of contexts if the user prefers one."""
        rows = defaultdict(dict)
        for f in self.notes:
            if "/" in f or f == self.schema or is_log(f):
                continue
            for n, line in enumerate(self.plain[f].split("\n"), 1):
                if re.match(r"\s*(\||[-*] )", line):
                    row = cells(line) if line.lstrip().startswith("|") else [line]
                    page = next((t[0] for _, t, _ in self.links(f, row[0]) if t and t[0] in self.contexts), None)
                    if page:
                        rows[f][page] = (n, row)
        active = [p for p, s in self.contexts.items() if s == "active"]
        if not rows:
            if active:
                self.add("state", "Dashboard", 0, "none of the %d active contexts has a line in it" % len(active))
            return
        # a line with only the link is an index of the user's, not a Dashboard
        f = max(rows, key=lambda name: (any(len(row) > 1 for _, row in rows[name].values()),
                                        sum(bool(re.search(r"\w", re.sub(r"\[\[.*?\]\]|\[[^\]]*\]\([^)]*\)", "", row[0])))
                                            for _, row in rows[name].values()),
                                        len(rows[name])))
        self.front.add(f)
        date = first_date(self.plain[f])
        for page in active:
            if page not in rows[f]:
                self.add("state", f, 0, "no line for %s, which is active" % stem(page))
            elif date and self.updated.get(page) and self.updated[page] > date:
                self.add("state", f, 0, "updated on %s, before the tracker of %s (%s)"
                         % (date, stem(page), self.updated[page]))
        for page, (n, row) in rows[f].items():
            if self.contexts[page] in ("done", "paused"):
                self.add("state", f, n, "%s has a line, but it is %s" % (stem(page), self.contexts[page]))
            self.past(f, n, row[-1], stem(page))
        for n, line in enumerate(self.plain[f].split("\n"), 1):
            row = cells(line) if line.lstrip().startswith("|") else [""]
            if len(row) > 1 and ISO.match(row[0]):
                self.past(f, n, row[0], row[1])

    def past(self, f, n, cell, what):
        dates = [d for d in map(to_date, ISO.findall(cell)) if d]
        if dates and max(dates) < self.today:
            self.add("deadline", f, n, "%s has passed: %s" % (max(dates), what[:100]))

    # files

    def check_files(self):
        active = tuple(os.path.dirname(p) + "/" for p, s in self.contexts.items() if s == "active")
        for f in self.files:
            in_active = bool(active) and f.startswith(active)
            limit = RAW_DAYS if f.startswith("raw/") else DRAFT_DAYS if in_active and "/drafts/" in f else None
            if limit is not None:
                if self.file_age(f) > limit:
                    self.add("waiting", f, 0, "here for about %d days" % self.file_age(f))
            elif (in_active and f in self.text and f not in self.linked and not self.is_kept(f)
                  and "/materials/" not in f):
                self.add("orphan", f, 0, "nothing links to it")

    def check_text(self):
        for f in self.notes:
            for n, line in enumerate(self.plain[f].split("\n"), 1):
                if self.is_kept(f) and re.search(r"\{\{[A-Z_]+\}\}|YYYY-MM-DD(?! Title)", line) and f != self.schema:
                    self.add("setup", f, n, "placeholder never filled in: %s" % line.strip()[:80])
            for n, line in enumerate(self.text[f].split("\n"), 1):
                for m in re.finditer(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]){11,30}\b", line):
                    if is_iban(m.group().replace(" ", "")):
                        self.add("privacy", f, n, "possible bank account number %s…" % m.group()[:4])
                for m in re.finditer(r"(?<![\d-])(?:\d{4}[ -]){3}\d{4}(?![\d-])", line):
                    if luhn(re.sub(r"\D", "", m.group())):
                        self.add("privacy", f, n, "possible card number …%s" % m.group()[-4:])
        for m in re.finditer(r"\{\{[A-Z_]+\}\}", self.text[self.schema]):
            self.add("setup", self.schema, 0, "placeholder never filled in: %s" % m.group())
        if SCHEMA_TITLE not in self.text[self.schema].splitlines():
            self.add("setup", self.schema, 0, "heading from an older version, change it to: %s" % SCHEMA_TITLE)

    def run(self):
        self.read_contexts()
        self.check_trackers()
        self.check_dashboard()
        self.check_links()
        self.check_files()
        self.check_text()
        accepted = re.findall(r"^[-*] accept: (\S+) `([^`\n]+)`", self.text[self.schema], re.M)
        kept = [x for x in self.found
                if not any(k in ("*", x[0]) and fnmatch.fnmatchcase(key(x[1]), key(g)) for k, g in accepted)]
        return sorted(set(kept), key=lambda x: (KINDS.index(x[0]), x[1], x[2], x[3])), len(self.found) - len(kept)


def stem(f):
    return os.path.basename(f)[:-3]


def is_log(f):
    return key(os.path.basename(f)).startswith("log ") or f == "log.md"


def is_iban(s):
    return 15 <= len(s) <= 34 and int("".join(str(int(c, 36)) for c in s[4:] + s[:4])) % 97 == 1


def luhn(s):
    return sum(sum(divmod(int(c) * (1 + i % 2), 10)) for i, c in enumerate(reversed(s))) % 10 == 0


def find_schema(start):
    """The vault root and its schema: this folder, or the nearest one above it that has one."""
    for folder in (start, *start.parents):
        for name in SCHEMA_FILES:
            try:
                text = (folder / name).read_text(encoding="utf-8-sig", errors="replace")
            except OSError:
                continue
            old = all(x in text for x in ("noteclerk", "TRACKER.md", "_index.md", "wiki/"))  # 0.1.0, any language
            if SCHEMA_TITLE in text.splitlines() or old:
                return folder, name
    return None, None


def main():
    for stream in (sys.stdout, sys.stderr):  # a Windows console may not be UTF-8
        stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("vault", nargs="?", default=".", help="the vault folder (default: the current one)")
    ap.add_argument("--all", action="store_true", help="print every finding, not the first %d per kind" % SHOWN)
    ap.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today(), help=argparse.SUPPRESS)
    args = ap.parse_args()
    root, schema = find_schema(Path(args.vault).resolve())
    if not root:
        print("Not checked: no CLAUDE.md, AGENTS.md or GEMINI.md in %s, or in the folders above it, has the "
              "heading “%s”." % (Path(args.vault).resolve(), SCHEMA_TITLE), file=sys.stderr)
        return 2
    vault = Vault(root, schema, args.today)
    found, accepted = vault.run()
    active = sum(s == "active" for s in vault.contexts.values())
    print("Vault: %s\nRead: %d markdown files, %d contexts (%d active)\nFindings: %d%s"
          % (root, len(vault.notes), len(vault.contexts), active, len(found),
             ", plus %d accepted in the schema" % accepted if accepted else ""))
    if not vault.contexts:
        print("No context is listed in any _index.md, so trackers and decisions were not checked.")
    for kind in KINDS:
        these = [x for x in found if x[0] == kind]
        if these:
            print("\n%s (%d)" % (kind, len(these)))
        for _, f, n, message in these if args.all else these[:SHOWN]:
            print("- %s%s: %s" % (f, ":%d" % n if n else "", message))
        if not args.all and len(these) > SHOWN:
            print("- and %d more, shown with --all" % (len(these) - SHOWN))
    return 0


if __name__ == "__main__":
    sys.exit(main())
