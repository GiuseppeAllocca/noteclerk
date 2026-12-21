# Setting up a vault with noteclerk

Read this only when the vault has no schema and the user agreed to set it up. Never copy this file into the vault. Paths below are relative to the skill folder.

## Goals

- **Short and pleasant**: 5-8 minutes, never more than 10. Reorganizing an existing vault comes after and may take longer; say so.
- **The user stays aware**: before anything is written, they know every file and folder that will be created and what it is for, in plain words.
- **One question at a time**, each with a default the user can accept with one word. Every question can be skipped, and a skipped question takes its default. If your app offers clickable choices, use them.
- Speak the user's language from the first message.

## 0. Before the first question (read only)

Look at the folder you are in, without changing anything. If you are not in any folder, ask where the vault should live.
- Empty or almost empty: **new vault**.
- Notes already there: **existing vault**. Read enough to tell which of the two kinds below it is. Count the files, note the folder structure, look for `.obsidian/` (Obsidian in use), for an existing instructions file (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`), for a file about the user, and for files that have the same name as one noteclerk would create (`Dashboard.md`, `Index.md`, `log.md`, `templates/`, `raw/`).

An existing vault is **organized** if it has at least one of these: its own rules for an agent, an index or a status page the user keeps, a skill for closing sessions (look in `.claude/skills/` and `.agents/skills/` too), scripts or queries that rely on folder paths, or a recognizable method such as PARA, a Zettelkasten or daily notes. Otherwise it is **messy**, and the steps below apply as they are.

### An organized vault: is noteclerk worth it?

Answer this before asking any question or showing any plan, even if the user asked for the whole plan at once. Say in a few lines what the vault already does well (state of the work, open decisions, closing a session, inbox, checks), what noteclerk would add that is really missing, and then recommend one of these, saying why:

- **Keep what you have.** The right answer when the vault already covers state, decisions and closing, or when nothing in it has a next step, a deadline or an open decision, as in a collection of ideas or reference notes. Say plainly that noteclerk would add little or duplicate what is there, offer at most two small improvements to the user's own system, and stop. Go on only if the user still wants it.
- **Add in place.** The right answer when there is ongoing work whose state is not kept anywhere. Nothing moves; you add only the missing files next to what exists. Follow "Setting up in place" in section 6.
- **Reorganize into noteclerk's folders.** Only if the user asks for it. Say first which links, queries, scripts and habits it would break.

## 1. Introduction (three lines)

Say, in the user's language, and confirm the language in the same message:
> I'll set up your second brain in a few minutes: you write, I keep everything in order, and I touch your notes only as much as you allow. I'll ask a few quick questions, and if you skip one I'll use a sensible default. Nothing is written until you have seen the plan and said yes. (I'll write your vault in English; just say if you prefer another language.)

## 2. About you (Profile)

Ask: **"Do you already have a file or a text about yourself I can read (who you are, what you do, how you like to work)?"** Default: no.
- **Yes**: read it (a file or pasted text) and use it as the Profile as it is.
- **No**: "Then let's create it with three quick questions":
  1. Who are you and what do you do?
  2. What are you working on right now?
  3. How do you like me to work with you? (short or detailed, formal or casual)

Never take the user's name from their account, the computer or a file path: use the name they give you, or leave it out.

Keep the answer to question 2: it becomes the first context at the end. From these answers, **propose** the areas of life and whether the study module is needed, so the user only confirms.

## 3. Closed questions

| # | Question | Default | What it changes |
|---|---|---|---|
| 1 | Areas of life, proposed from the Profile (for example study, work, courses, projects, interests, career) | as proposed | one folder and one area index per area |
| 2 | Do you study? Proposed from the Profile | as proposed | turns on the study module (`references/study.md`: sources, checked numbers, note review) and the lesson-notes template |
| 3 | Do you use Obsidian? Say what you saw in step 0 | yes if `.obsidian/` exists, else no | `[[Note]]` links and callouts, or standard markdown links |
| 4 | Your notes are the files you write; the Dashboard, trackers and logs are mine to keep, always through a plan you approve. May I edit your notes? **Hands off**: I never touch them and only suggest changes. **Ask first**: I show you each change and edit only after your yes. **Go ahead**: I edit them myself and record every change so you can undo it, but I still ask before deleting a note | ask first | the note permission in the schema |
| 5 | How careful should I be with the files I keep? **Light**: I show you a plan before changing anything. **Strict**: on top of that, I ask you to close the files in your editor before I write, I check each file after writing, and before shortening a key file or deleting anything I save a backup copy; slower but safer. You can switch any time | light | the mode in the schema |
| 6 | Which AI agents will you use with this vault? (Claude, Codex, Gemini, others) | only the current one | where the schema lives. **One agent**: only the file that agent reads on its own, which is `CLAUDE.md` for Claude, `AGENTS.md` for Codex and Antigravity, `GEMINI.md` for Gemini CLI. Tell the user: "If one day you add another agent, ask me and I'll move the rules to `AGENTS.md`, which every agent can read." **More agents**: the schema in `AGENTS.md`, plus a one-line pointer file (`@AGENTS.md`) for each agent that reads a different file (`CLAUDE.md` for Claude, `GEMINI.md` for Gemini CLI) |

If Obsidian is not used, add once, without insisting: "Obsidian is free, and with short links and the graph view your vault works better. Install it whenever you like and I'll adapt the links."

## 4. Open questions (optional, near the end)

1. **"Is there anything that must never go into the vault?"** (for example health records, financial or ID documents). Default: the examples just given. Add the answer to the privacy rule.
2. **"Do you already have in mind how you'll use your vault day to day?"** Default: no.
   - Yes: adapt the schema where you can, and give one or two concrete tips for their use.
   - No: show a short use case built on their answers, one day in three steps with their areas and settings. Example for a student with Obsidian and light mode: "After a lecture you drop the slides in `raw/`, write your notes in the exam folder and tell me 'review'. I check them against the slides, show you the corrections, and update the tracker and the Dashboard after your yes."

## 5. What will be created

Show the list with one plain sentence each, adapted to their answers and language, in two parts. Reference wording:

**Created now**
- **Dashboard**: a file to keep an eye on everything you have going on, one line for each active thing, with deadlines.
- **Index**: the front door, from which you reach every area.
- **One folder per area**, each with a small index listing its contexts.
- **Profile**: who you are, so I don't have to ask every time.
- **Vault log** (`log.md`): a history of the changes I make to the vault's structure.
- **`raw/`**: the inbox where you drop what you haven't filed yet.
- **`wiki/maps/`**: pages of links on topics that span several contexts, which I propose when it happens.
- **Templates**: ready-made starting pages for new files.
- **Schema** (`CLAUDE.md`, `AGENTS.md` or `GEMINI.md`, as chosen, plus pointer files for other agents): the rules I follow in your vault, the ones you just chose. You can change them whenever you like.
- **`backups/`**, in strict mode only, created the first time I need it: copies I make before shortening a key file or deleting anything. Only you delete them.

**Created later, for each context** (an exam, a project, a topic)
- **A folder** where everything about it lives.
- **Context page**: what the context is and where its files are.
- **Tracker**: where you stand, what still needs deciding, the next step.
- **Context log**: the diary of your work sessions, newest first.
- **`drafts/` and `materials/`**, only when needed: drafts waiting for your approval, and originals such as PDFs kept as they are.

## 6. Plan, yes, write

1. One plan with every folder and file, marked **new**. In an existing vault, no existing file is ever overwritten: for each file that already has the same name, propose in the plan whether to keep it, merge it or rename the new one, and state that no existing note changes in this step. For the schema file itself, keeping both or renaming the new one would leave the skill unable to find its rules, so propose merging the schema into the existing file, with the heading `# Vault schema (noteclerk)` kept as it is.
2. After the yes, create everything from `assets/templates/`. Translate headings and template text into the vault's language, and translate the names of the files the user reads (for example "Dashboard" becomes "Cruscotto" in Italian), updating the links to match. Structural names (`wiki/`, `raw/`, `drafts/`, `materials/`, `backups/`, `templates/`, `TRACKER.md`, `_index.md`, `log.md`) and front-matter keys and values stay in English, and so does the schema's heading `# Vault schema (noteclerk)`, which is how the skill recognizes the schema. Remove the HTML comments from the files the user will use right away (schema, Dashboard, Index, Profile, `log.md`, area indexes), but keep them in the copies in `templates/`, where they explain how to fill in each new page. A comment with an example line (for example `one line per area: …`) shows the format of the lines to write in its place; with nothing to list yet, leave the section empty.

| Template | Becomes |
|---|---|
| `schema-AGENTS.md` | the schema at the root, every `{{...}}` filled with the answers: `CLAUDE.md` if Claude is the only agent, `GEMINI.md` if Gemini CLI is the only agent, otherwise `AGENTS.md` (see question 6) |
| `schema-CLAUDE.md` | `CLAUDE.md` at the root (one line, `@AGENTS.md`), only when the schema is in `AGENTS.md` and Claude is among the agents. Create `GEMINI.md` the same way for Gemini CLI |
| `Dashboard.md`, `Index.md`, `Profile.md` | the same files at the root, with `Profile.md` filled from step 2 and `{{SCHEMA_FILE}}` in `Index.md` replaced by the schema's file name (fill `{{PROFILE}}`, `{{DASHBOARD}}` and `{{INDEX}}` in the schema with the translated names) |
| `vault-log.md` | `log.md` at the root, with the first entry listing every file created |
| `area-index.md` | `wiki/<area>/_index.md`, one per area chosen |
| `context-page.md`, `TRACKER.md`, `Log.md` | copied into `templates/`, for new contexts |
| `map.md` | copied into `templates/`, for maps |
| `lesson-notes.md` | copied into `templates/` only if the study module is on |

Also create the empty folders `raw/` and `wiki/maps/`. The `backups/` folder is created only in strict mode, the first time it is needed.

3. Re-read what you wrote and check that every link resolves. If the noteclerk-check skill is installed, run its script: a vault just set up should give no findings about the files you created, so fix any that appear, then write today's date in "Last vault check" at the top of the Dashboard.

### Setting up in place

For an organized vault the plan above changes as follows.

- **Nothing of the user's changes.** No note, folder, script or skill is moved, renamed or edited. The only file of theirs you may add to is the rules file, where the schema goes below their rules; if the two disagree, their rules win, and the schema says so.
- **Areas are their folders.** Put `_index.md` inside the existing folders that hold ongoing work (for example `1 Projects/_index.md`) and skip the others.
- **Contexts are their folders or notes too**, but only where there is a next step, a deadline or an open decision. The main note is the context page as it is, with no front matter added: its line in `_index.md` carries the status as the very last word, after any other link (`- [[Client 1]] — client · active`). Next to it add a tracker and a log. When several contexts are single notes in one folder, name the files after the note (`TRACKER Client 1.md`, `Log Client 1.md`).
- **Reuse, never duplicate.** If they have an inbox, an index, a status page, templates, a diary or a page about themselves, write its name in the schema in place of noteclerk's and do not create another. Ask before you start keeping a page the user keeps today, such as a status page; if they prefer to keep it, propose its changes instead of writing them.
- **Their way of closing stays.** If they have a skill or a rule for closing a session, the schema names it and you follow it, adding only the tracker and the log.
- Describe the real structure in the schema, with their folder names in place of `wiki/<area>/<context>/`, and leave out what you did not create.
- State the total: how many files you add, and that none of theirs moves.

## 7. Reorganizing a messy vault

Right after setup, in the same session, if the vault already had notes in no particular order (or the user asked for a full reorganization):
1. Warn first: "Your vault has about N files, so reorganizing takes longer than the setup. We can do it now in blocks, and stop whenever you like."
2. Propose a mapping, one context at a time, saying which existing folders and notes become which contexts. Make a context only where there is a next step, a deadline or an open decision, and leave the other notes where they are. Nothing is rewritten, and notes keep their names and content.
3. For each block, show a plan (moves, new context page, tracker, links to update), wait for the yes, then do the moves with the links updated in the same block. Never delete anything. In strict mode, put a zip of the folders involved in `backups/` before the first block.
4. Record each block in the vault log, then run the noteclerk-check script again, if it is installed, to catch the links broken by the moves.

## 8. Finish

1. Propose the first context from what the user said they are working on (step 2), with its plan: "You told me you're working on X. Shall I create its context now?" If they skipped that question, ask what they are working on.
2. Add one line on backups: if the vault folder has no backup yet, recommend one in a sentence, without configuring anything.
3. Mention in one line that any choice can be changed later by asking, and that at the end of a session you will offer a check of the whole vault about once a week, which can be turned off.
