"""Tests of check_vault.py: python3 -m unittest discover tests"""
import hashlib
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "skills/noteclerk-check/scripts/check_vault.py"
TEMPLATES = REPO / "skills/noteclerk/assets/templates"
TODAY = "2026-12-21"

ENGLISH = {}
ITALIAN = {  # what the setup translates: names of the files the user reads, headings, sentences
    "Dashboard": "Cruscotto", "Index": "Indice", "Profile": "Profilo",
    "Last updated": "Ultimo aggiornamento", "Last vault check": "Ultimo controllo del vault",
    "Active contexts": "Contesti attivi", "Deadlines": "Scadenze",
    "Open decisions and commitments": "Decisioni e impegni aperti", "Next steps": "Prossimi passi",
}


def snapshot(root):
    return {str(p.relative_to(root)): (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns)
            for p in Path(root).rglob("*") if p.is_file()}


class VaultTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "my vault"

    def write(self, path, text):
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        self.touch(path, TODAY)

    def touch(self, path, day):
        noon = time.mktime(time.strptime(day, "%Y-%m-%d")) + 12 * 3600
        os.utime(self.root / path, (noon, noon))

    def edit(self, path, old, new):
        text = (self.root / path).read_text(encoding="utf-8")
        self.assertIn(old, text)
        self.write(path, text.replace(old, new))

    def check(self, *args, vault=None, code=0):
        before = snapshot(self.root)
        r = subprocess.run([sys.executable, "-B", str(SCRIPT), str(vault or self.root), "--today", TODAY, *args],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8")
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        self.assertEqual(before, snapshot(self.root), "the check changed the vault")
        return r.stdout + r.stderr

    def build(self, words=ENGLISH, obsidian=True):
        """A vault as the setup leaves it, with one context, made from the real templates."""
        def put(path, template, *changes):
            text = (TEMPLATES / template).read_text(encoding="utf-8")
            if not path.startswith("templates/"):
                text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
                for old, new in changes:
                    self.assertIn(old, text, template)
                    text = text.replace(old, new)
                for old, new in words.items():
                    text = text.replace(old, new)
                text = text.replace("YYYY-MM-DD", TODAY) if template != "schema-AGENTS.md" else text
                if not obsidian and template != "schema-AGENTS.md":
                    text = re.sub(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", lambda m: self.markdown(path, m), text)
            self.write(path, text)

        w = lambda name: words.get(name, name)
        self.names = {"index": w("Index"), "log": "log", "CLAUDE": "CLAUDE", w("Dashboard"): w("Dashboard"),
                      w("Index"): w("Index"), "wiki/study/_index": "wiki/study/_index",
                      "Calculus": "wiki/study/Calculus/Calculus", "Log Calculus": "wiki/study/Calculus/Log Calculus",
                      "wiki/study/Calculus/TRACKER": "wiki/study/Calculus/TRACKER"}
        schema = (TEMPLATES / "schema-AGENTS.md").read_text(encoding="utf-8")
        put("CLAUDE.md", "schema-AGENTS.md", *[(h, "x") for h in sorted(set(re.findall(r"\{\{\w+\}\}", schema)))])
        put(w("Dashboard") + ".md", "Dashboard.md",
            ("|---|---|---|---|\n", "|---|---|---|---|\n| [[Calculus]] | Unit 1 | Unit 2 | 2027-01-20 |\n"))
        put(w("Index") + ".md", "Index.md", ("{{SCHEMA_FILE}}", "CLAUDE"),
            ("## Areas\n", "## Areas\n\n- [[wiki/study/_index|Study]]\n"))
        put(w("Profile") + ".md", "Profile.md")
        put("log.md", "vault-log.md")
        put("wiki/study/_index.md", "area-index.md",
            ("## Contexts\n", "## Contexts\n\n- [[Calculus]] — exam · active\n"))
        home = "wiki/study/Calculus/"
        put(home + "Calculus.md", "context-page.md", ("exam | course | project | topic", "exam"),
            ("active | done | paused", "active"), ("Context name", "Calculus"), ("wiki/area", "wiki/study"))
        put(home + "TRACKER.md", "TRACKER.md", ("Context name", "Calculus"))
        put(home + "Log Calculus.md", "Log.md", ("Context name", "Calculus"))
        for t in ("context-page", "TRACKER", "Log", "map", "lesson-notes"):
            put("templates/%s.md" % t, t + ".md")
        (self.root / "raw").mkdir()

    def markdown(self, path, m):
        target = os.path.relpath(self.names[m.group(1)] + ".md", os.path.dirname(path) or ".")
        return "[%s](%s)" % (m.group(2) or m.group(1), target.replace(os.sep, "/").replace(" ", "%20"))

    # a healthy vault gives no findings, whatever the choices made in the setup

    def test_fresh_vaults_are_clean(self):
        for words, obsidian in ((ENGLISH, True), (ITALIAN, True), (ENGLISH, False), (ITALIAN, False)):
            with self.subTest(italian=bool(words), obsidian=obsidian):
                self.root = self.root.with_name("vault %d%d" % (bool(words), obsidian))
                self.build(words, obsidian)
                out = self.check()
                self.assertIn("1 contexts (1 active)", out)
                self.assertIn("Findings: 0\n", out)

    def test_ordinary_things_are_not_findings(self):
        self.build()
        home = "wiki/study/Calculus/"
        self.write(home + "Limits.md", "# Limits\n\n## The *main* idea\n\nText ^b1\n\n```\n[[in code]]\n```\n"
                                       "$\\mathcal{F}[x](f)$ and $$\ny[n](k)\n$$\nMatrix [[1, 0], [0, 1]], <!-- [[hidden]] --> and `[[inline]]`.\n")
        self.write(home + "C# notes.md", "[site](https://example.com) and [top](#top)\n")
        self.write(home + "materials/slides.pdf", "x")
        self.write(home + "materials/Imported.md", "[[Not here]]\n")
        self.write(".agents/skills/x/SKILL.md", "[[Broken]]\n")
        self.write(".obsidian/app.json", "{}")
        self.write("raw/clip.md", "[[Broken]]\n")
        self.edit(home + "Calculus.md", "## Links",
                  "| a | b |\n|---|---|\n| [[Limits#The main idea\\|idea]] | [[Limits#^b1]] |\n\n"
                  "[[Limits.md]] [[slides.pdf#page=3|p. 3]] [c](C%23%20notes.md) [m](<materials/slides.pdf>) "
                  "[folder](materials/) [[limits]]\n\n## Links")
        self.edit("Dashboard.md", "| [[Calculus]] |", "| [[wiki/study/Calculus/Calculus\\|Calculus]] |")
        self.assertIn("Findings: 0\n", self.check())

    def test_dashboard_as_a_list(self):
        self.build()
        self.write("Dashboard.md", "# Dashboard\n\n> Last updated: %s\n\n- [[Calculus]], exam 2026-12-01\n" % TODAY)
        out = self.check()
        self.assertIn("Findings: 1\n", out)
        self.assertIn("2026-12-01 has passed: Calculus", out)

    def test_vault_set_up_in_place(self):
        """The user's own folders and notes, untouched, with only the missing files added next to them."""
        self.build()
        import shutil
        shutil.rmtree(self.root / "wiki")
        tracker = "# TRACKER\n\n> Last updated: %s.\n\n- [ ] 2026-12-20 Which one?\n" % TODAY
        self.write("1 Projects/_index.md", "- [[Kitchen]] — renovation · active\n")
        self.write("1 Projects/Kitchen/Kitchen.md", "# Kitchen\n\n[[Quotes]]\n")
        self.write("1 Projects/Kitchen/Quotes.md", "x\n")
        self.write("1 Projects/Kitchen/TRACKER.md", tracker)
        self.write("Clients/_index.md", "- [[Client 1]] — negotiation · active\n- [[Client 2]] — negotiation · active\n")
        for n in "12":
            self.write("Clients/Client %s.md" % n, "---\nstage: negotiation\n---\nx\n")
            self.write("Clients/TRACKER Client %s.md" % n, tracker)
            self.write("Clients/Log Client %s.md" % n, "# Log\n\n## %s — Call\n" % TODAY)
        self.write("Templates/Daily.md", "[[placeholder]] YYYY-MM-DD\n")
        self.write("Index.md", "[[1 Projects/_index|Projects]] [[Clients/_index|Clients]]\n")
        self.write("Dashboard.md", "> Last updated: %s.\n\n- [[Kitchen]]\n- [[Client 1]]\n- [[Client 2]]\n" % TODAY)
        out = self.check()
        self.assertIn("3 contexts (3 active)", out)
        self.assertIn("Findings: 0\n", out)
        # the user's own index, older and with only links, is not taken for the status page
        self.write("Dashboard.md", "> Last updated: %s.\n\n- [[Kitchen]] quotes\n- [[Client 1]]: see [[Quotes]]\n" % TODAY)
        self.write("Home.md", "2026-12-01\n\n- [Kitchen](1%20Projects/Kitchen/Kitchen.md)\n- [[Client 1]]\n- [[Client 2]]\n")
        out = self.check()
        self.assertIn("Dashboard.md: no line for Client 2", out)
        self.assertNotIn("Home.md", out)
        (self.root / "Home.md").unlink()
        self.write("Dashboard.md", "> Last updated: %s.\n\n- [[Kitchen]]\n- [[Client 1]]\n- [[Client 2]]\n" % TODAY)
        self.edit("Clients/TRACKER Client 2.md", "2026-12-20", "2026-11-20")
        self.write("Clients/Log Client 1.md", "# Log\n\n## 2026-12-30 — Call\n")
        out = self.check()
        self.assertIn("Clients/TRACKER Client 2.md:5: open for 31 days", out)
        self.assertIn("Clients/TRACKER Client 1.md: updated on", out)
        self.assertIn("Findings: 2\n", out)

    def test_vault_without_contexts(self):
        self.build()
        for f in ("Calculus.md", "TRACKER.md", "Log Calculus.md"):
            (self.root / "wiki/study/Calculus" / f).unlink()
        self.edit("wiki/study/_index.md", "- [[Calculus]] — exam · active\n", "")
        self.edit("Dashboard.md", "| [[Calculus]] | Unit 1 | Unit 2 | 2027-01-20 |\n", "")
        out = self.check()
        self.assertIn("Findings: 0\n", out)
        self.assertIn("were not checked", out)

    # each fault is reported, and nothing else is

    def test_faults(self):
        self.build(ITALIAN)
        home = "wiki/study/Calculus/"
        self.edit(home + "TRACKER.md", "Ultimo aggiornamento: " + TODAY, "Ultimo aggiornamento: 2026-11-01")
        self.edit(home + "TRACKER.md", "## Prossimi passi", "- [ ] 2026-11-10 Which book? — from [[Log Calculus]]\n"
                  "- [ ] 2026-12-20 Recent one\n- [x] 2026-01-01 Closed\n- [ ] No date\n\n## Prossimi passi")
        self.edit(home + "TRACKER.md", "## Where we are", "x" * 8000 + "\n\n## Where we are")
        self.edit("Cruscotto.md", "2027-01-20", "2026-12-01")
        self.edit("Cruscotto.md", "| Date | What | Context |\n|---|---|---|\n",
                  "| Date | What | Context |\n|---|---|---|\n| 2026-12-02 | Hand in | x |\n| 2027-02-01 | Later | x |\n")
        self.edit(home + "Calculus.md", "## Links", "[[Gone]] [[Lone#Nope]] [[Twin]]\n\n## Links")
        self.write(home + "Lone.md", "[[Planned note]]\n")
        self.write(home + "Orphan.md", "IT60 X054 2811 1010 0000 0123 456\n4111 1111 1111 1111\n")
        self.write("wiki/study/Old/Twin.md", "x\n")
        self.write("wiki/study/Physics/Physics.md", "x\n")
        self.write("wiki/study/Physics/Twin.md", "x\n")
        self.write("wiki/study/Old/Old.md", "---\nstatus: done\n---\n# Old\n")
        self.write("wiki/study/Old/TRACKER.md", "# T\n- [ ] 2026-01-01 Forgotten\n")
        self.write("wiki/study/New/New.md", "---\nstatus: attivo\n---\n# New\n")
        self.write("wiki/study/Bare/Bare.md", "---\nstatus: active\n---\n# Bare\n")
        self.edit("wiki/study/_index.md", "- [[Calculus]] — exam · active",
                  "- [[Calculus]] — exam · paused\n- [[Old]] — exam · done\n- [[New]] — x · active\n- [[Bare]] — x · active")
        self.edit("Cruscotto.md", "| [[Calculus]] |", "| [[Old]] | a | b | — |\n| [[Calculus]] |")
        self.edit("CLAUDE.md", "Language: x", "Language: {{LANGUAGE}}")
        self.touch(home + "TRACKER.md", "2026-11-01")
        out = self.check("--all")
        for expected in (
                "decision (3)", "open for 41 days: Which book?", "open, without a date: No date",
                "wiki/study/Old/TRACKER.md: the context is done, but 1 still open",
                "state (8)", "but 2 of the notes changed later", "updated on 2026-11-01, but the log has an entry of 2026-12-21",
                "Calculus is paused here and active on its page", "the status is “attivo”",
                "wiki/study/Physics/: this folder is not in", "active, but it has no TRACKER.md",
                "no line for Bare", "Old has a line, but it is done",
                "deadline (2)", "2026-12-01 has passed: Calculus", "2026-12-02 has passed: Hand in",
                "link (3)", "no file for the link: Gone", "no such section: Lone#Nope", "Twin could be any of 2 files",
                "note-link (1)", "Lone.md:1: no file for the link: Planned note",
                "orphan (1)", "Orphan.md: nothing links to it", "size (1)",
                "setup (1)", "{{LANGUAGE}}", "privacy (2)", "number IT60…", "number …1111"):
            self.assertIn(expected, out)
        self.assertNotIn("Recent one", out)

    def test_notes_newer_than_the_tracker(self):
        self.build()
        note = "wiki/study/Calculus/Limits.md"
        self.write(note, "x\n")
        self.edit("wiki/study/Calculus/Calculus.md", "## Links", "[[Limits]]\n\n## Links")
        self.assertIn("Findings: 0\n", self.check())
        self.touch(note, "2026-12-23")
        self.assertIn("but 1 of the notes changed later (Limits)", self.check("--today", "2026-12-24"))
        for f in self.root.rglob("*.md"):  # a copied vault: every file has the date of the copy
            self.touch(f.relative_to(self.root), "2026-12-23")
        self.assertIn("Findings: 0\n", self.check("--today", "2026-12-24"))

    def test_waiting_files(self):
        self.build()
        self.write("raw/new.pdf", "x")
        self.write("wiki/study/Calculus/drafts/Draft.md", "x\n")
        self.assertNotIn("waiting", self.check("--today", time.strftime("%Y-%m-%d")))
        out = self.check("--today", "2099-01-01")
        self.assertIn("waiting (2)", out)
        self.assertNotIn("orphan", out)

    def test_accepted_findings(self):
        self.build()
        self.write("wiki/study/Calculus/Imported notes.md", "[[Gone]]\n")
        self.assertIn("Findings: 2\n", self.check())
        self.edit("CLAUDE.md", "## Rules", "- accept: * `wiki/study/Calculus/Imported*` — from Notion\n\n## Rules")
        self.assertIn("Findings: 0, plus 2 accepted in the schema\n", self.check())

    def test_long_reports_are_cut(self):
        self.build()
        self.write("Notes.md", "[[Gone]]\n" * 40)  # a loose note of the user, in the root
        out = self.check()
        self.assertIn("note-link (40)", out)
        self.assertIn("and 25 more, shown with --all", out)
        self.assertNotIn("more, shown", self.check("--all"))

    # finding the vault

    def test_works_from_a_folder_inside_the_vault(self):
        self.build()
        self.assertIn("Findings: 0\n", self.check(vault=self.root / "wiki/study"))

    def test_schema_of_version_0_1_0(self):
        self.build()
        self.edit("CLAUDE.md", "# Vault schema (noteclerk)", "# Vault schema")
        self.assertIn("heading from an older version", self.check())
        self.edit("CLAUDE.md", "# Vault schema", "# Schema del vault")
        self.edit("CLAUDE.md", "the noteclerk skill", "la skill noteclerk")
        self.assertIn("heading from an older version", self.check())

    def test_not_a_noteclerk_vault(self):
        self.write("CLAUDE.md", "# Vault schema\n\nSomebody else's rules, with a TRACKER.md and a wiki/.\n")
        self.assertIn("Not checked", self.check(code=2))
        self.assertIn("Not checked", self.check(vault=self.root / "missing", code=2))


if __name__ == "__main__":
    unittest.main()
