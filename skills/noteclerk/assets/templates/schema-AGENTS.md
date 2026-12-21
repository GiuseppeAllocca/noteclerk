# Vault schema (noteclerk)

<!-- Written by noteclerk during setup from the user's answers. Replace every {{...}}; delete the comments. Keep the heading above in English and exactly as it is, because the skill uses it to recognize the schema. Translate the text and the names of the files the user reads (Dashboard, Index, Profile); structural names and front-matter keys and values stay in English. The user can change any rule; the agent changes this file only with a plan and the user's yes. -->

This folder is {{USER_NAME}}'s second brain. The user writes; the agent keeps everything in order with the noteclerk skill, which holds the method. This file holds the choices. When they disagree, this file wins. Load the noteclerk skill before working in this folder.

Language: {{LANGUAGE}}. Paths are relative to this folder.

## Choices

- **Editor**: {{EDITOR}} <!-- "Obsidian: link with `[[Note]]` and `[[Note#Section]]`, callouts allowed" or "no Obsidian: standard markdown links `[text](path.md)`, the agent updates them when files move" -->
- **The user's notes**: {{PERMISSION}} <!-- hands off | ask first | go ahead, with the rule from the skill -->
- **Mode**: {{MODE}} <!-- light | strict -->
- **Study module**: {{STUDY}} <!-- on: review notes against the context's sources; off -->
- **Agents**: {{AGENTS}} <!-- e.g. Claude only; or Claude (CLAUDE.md imports AGENTS.md), Codex, Gemini -->
- **Never in the vault**: {{PRIVACY}}

## Structure

<!-- For a vault set up in place, describe the user's own folders and files here instead: where contexts live, and which of their pages act as Dashboard, Index, inbox, templates and closing skill. Leave out what was not created, and add: "The user's own rules in this file win over this schema." -->

```
{{SCHEMA_FILE}}               this schema (CLAUDE.md or GEMINI.md with a single agent, else AGENTS.md with one-line pointer files)
{{DASHBOARD}}.md              what is in progress, one line per active context
{{INDEX}}.md                  the front door: the areas and the maps
log.md                        operations on the vault (imports, moves, new contexts, schema)
{{PROFILE}}.md                who the user is
templates/                    starting pages (not notes)
raw/                          inbox: material not filed yet
backups/                      strict mode only, created when first needed: copies made before shortening or deleting; only the user deletes them <!-- remove this line in light mode -->
wiki/<area>/<context>/        one folder per context
wiki/maps/                    maps of topics that span several contexts
```

Areas: {{AREAS}}. Each area has an `_index.md` with one line per context: `- [[Context page]] — description · status` (without Obsidian, a standard markdown link to the context page).

## Contexts

A context is an exam, a course, a project or a topic. Everything about it lives in its folder, which moves only with a plan that updates every link to it.
- **Context page**: same name as the folder; says what it is and its status: `active`, `done`, `paused`. An active context links its tracker and log.
- **Tracker** (`TRACKER.md`): where things stand, open decisions and commitments, next steps. Overwritten, never grows.
- **Log** (`Log <Context>.md`): one entry per session, newest first.
- Subfolders only where needed: `drafts/` (material to process or approve: nothing leaves it without the user's yes) and `materials/` (originals kept as they are, such as PDFs, slides and videos).

## Rules

1. Structure files (Dashboard, indexes, trackers, logs, context pages, maps, this schema) are kept by the agent through the plan, whatever the note permission. The Profile belongs to the user and changes only after the user's yes. Notes without `author:` belong to the user and follow the permission above; agent notes carry `author: <agent>`. Front-matter keys and values stay in English.
2. Plan before writing, one yes per plan, except edits to the user's notes when the permission is "go ahead"; deletions one at a time, each with its own yes.
3. Navigation links live in context pages, indexes and maps, not inside notes.
4. Files in `raw/` are not used for answers until they are filed.
5. Originals in `materials/` are never modified.
6. New file names: readable, no emoji, no `# | ^ : %% [[ ]]`; dated files as `YYYY-MM-DD Title.md`; dates always `YYYY-MM-DD`.
7. Open decisions live in the context's tracker until closed.
8. When the user signals they are done, even in passing ("that's it for today"), load the noteclerk skill and close the session before saying goodbye. What was done and decided goes into the vault, not into the agent's own memory. After the user's yes, update the tracker, context page, context log and Dashboard line of each context touched (plus the area index if a status changed and the vault log for operations on the vault), and list the files touched.
