# Setting up a vault with noteclerk

Read this only when the vault has no schema and the user agreed to set it up. Never copy this file into the vault.

## Goals

- **Short and pleasant**: 5-8 minutes, never more than 10. Reorganizing an existing vault comes after and may take longer; say so.
- **The user stays aware**: before anything is written, they know every file and folder that will be created and what it is for, in plain words.
- **One question at a time**, each with a default the user can accept with one word. Every question can be skipped; a skipped question takes its default. If your app offers clickable choices, use them.
- Speak the user's language from the first message; if unsure, ask it first.

## 0. Before the first question (read only)

Look at the folder you are in, without changing anything:
- empty or almost empty → **new vault**;
- notes already there → **existing vault**: count files, note the folder structure, look for `.obsidian/` (Obsidian in use), for an existing schema or instructions file (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`), and for a file about the user.

## 1. Introduction (three lines)

Say, in the user's words:
> I'll set up your second brain in a few minutes: you write, I keep everything in order, and I touch your notes only as much as you allow. I'll ask a few quick questions - skip any of them and I'll use a sensible default. Nothing is written until you have seen the plan and said yes.

## 2. About you (Profile)

Ask: **"Do you already have a file or a text about yourself I can read - who you are, what you do, how you like to work?"**
- **Yes**: read it (file or pasted text); it becomes the Profile as it is.
- **No**: "Then let's create it with three quick questions":
  1. Who are you and what do you do?
  2. What are you working on right now?
  3. How do you like me to work with you? (short or detailed, formal or casual)

From these answers, **propose** the areas of life and whether the study module is needed (next step), so the user only confirms.

## 3. Closed questions

| # | Question | Default | What it changes |
|---|---|---|---|
| 1 | Language: don't ask it, confirm it in one line with the first question ("I'll write your vault in English, just say if you prefer another language") | language of the conversation | all texts and file names |
| 2 | Areas of life - proposed from the Profile, e.g. study, work, courses, projects, interests, career | as proposed | one folder and one index per area |
| 3 | Do you study? - proposed from the Profile | as proposed | turns on the study module (`references/study.md`: sources, checked numbers, note review) and the lesson-notes template |
| 4 | Do you use Obsidian? - say what you saw in step 0 | yes if `.obsidian/` exists, else no | `[[Note]]` links and callouts, or standard markdown links |
| 5 | May I edit your notes? **Hands off** (I suggest) / **Ask first** (I show and write after your yes) / **Go ahead** (I edit, log every change, ask before deleting a note) | ask first | ownership rule in the schema |
| 6 | Mode: **Light** - "before changing anything I show you what changes and write after your yes". **Strict** - "in addition, before shortening or deleting anything I take a backup and check nothing is lost; slower but safer". You can switch any time. | light | protections |
| 7 | Which AI agents will you use with this vault? (Claude, Codex, Gemini, others) | the current one | where the schema lives. **One agent**: only the file that agent reads on its own (`CLAUDE.md` for Claude, `AGENTS.md` for Codex and Antigravity, `GEMINI.md` for Gemini CLI). Tell the user: "If one day you add another agent, ask me and I'll move the rules to `AGENTS.md`, which every agent can read." **More agents**: the schema in `AGENTS.md`, plus a one-line pointer file (`@AGENTS.md`) for each agent that reads a different file: `CLAUDE.md` for Claude, `GEMINI.md` for Gemini CLI |
| 8 | Do you have a backup of this folder? | - | if not, recommend one in one sentence; configure nothing |

If Obsidian is not used, add once, without insisting: "Obsidian is free: with short links and the graph view your vault works better. Install it whenever you like and I'll adapt the links."

## 4. Open questions (optional, near the end)

1. **"Is there anything that must never go into the vault?"** (for example health records, financial or ID documents). Add the answer to the privacy rule.
2. **"Do you already have in mind how you'll use this wiki?"**
   - Yes → adapt the schema where you can, and give one or two concrete tips for their use.
   - No → show a short use case built on their answers: one day, three steps, with their areas and settings. Example for a student with Obsidian and light mode: "After a lecture you drop the slides in `raw/`, write your notes in the exam folder, and tell me 'review'. I check them against the slides, show you the corrections, and update the tracker and the Dashboard after your yes."

## 5. What will be created

Show the list with one plain sentence each, adapted to their answers and language. Reference wording:

- **Dashboard** - a file to keep an eye on everything you have going on: one line for each active thing, with deadlines.
- **One folder per context** (an exam, a project, a topic) - everything about it lives there.
- **Context page** - says what the context is and where its files are.
- **Tracker** - where you are, what is still to decide, the next step.
- **Log** - the diary of your work sessions, newest first.
- **Index** - the front door: from here you reach every area.
- **Profile** - who you are, so I don't have to ask every time.
- **raw/** - the inbox: drop here what you haven't filed yet.
- **wiki/maps/** - pages of links on topics that span several contexts; I'll propose one when it happens.
- **Templates** - ready-made starting pages for new files.
- **backups/** (strict mode only) - copies I make before shortening or deleting anything; only you delete them.
- **Schema** (`CLAUDE.md` or `AGENTS.md`, as chosen) - the rules I follow in your vault: the ones you just chose. You can change them whenever you like.

## 6. Plan, yes, write

1. One plan: every folder and file, marked **new**; for an existing vault, state that no existing note is changed in this step.
2. After the yes, create everything from `../assets/templates/`. Translate file names, headings and template text into the vault's language (for example "Dashboard" becomes "Cruscotto" in Italian), and update the links to match.

| Template | Becomes |
|---|---|
| `schema-AGENTS.md` | the schema at the root, every `{{...}}` filled with the answers and the comments removed: named `CLAUDE.md` if Claude is the only agent, otherwise `AGENTS.md` (see question 7) |
| `schema-CLAUDE.md` | `CLAUDE.md` at the root (one line, `@AGENTS.md`), only when the schema is in `AGENTS.md` and Claude is among the agents. For any other agent that reads a different file, create it with one line pointing to `AGENTS.md` |
| `Dashboard.md`, `Index.md`, `Profile.md` | the same files at the root; `Profile.md` filled from step 2, and `{{SCHEMA_FILE}}` in `Index.md` replaced by the schema's file name |
| `vault-log.md` | `log.md` at the root, with the first entry listing every file created |
| `area-index.md` | `wiki/<area>/_index.md`, one per area chosen |
| `context-page.md`, `TRACKER.md`, `Log.md` | copied into `templates/`, for new contexts |
| `map.md` | copied into `templates/`, for maps |
| `lesson-notes.md` | copied into `templates/` only if the study module is on |

Also create the empty folders `raw/` and `wiki/maps/`.
3. Re-read what you wrote and check that every link resolves.

## 7. Reorganizing an existing vault

Right after setup, in the same session, if the vault already had notes:
1. Warn first: "Your vault has about N files: reorganizing takes longer than the setup. We can do it now in blocks, and stop whenever you like."
2. Propose a mapping, one context at a time: which existing folders and notes become which contexts. Nothing is rewritten; notes keep their names and content.
3. For each block: a plan (moves, new context page, tracker, links to update), a yes, then the moves with links updated in the same block. Never delete anything. In strict mode, put a zip of the folders involved in `backups/` before the first block.
4. Record each block in the vault log.

## 8. Finish

Close with one concrete first step, for example: "Tell me what you're working on and I'll create your first context." Mention in one line that you can change any choice later by asking.
