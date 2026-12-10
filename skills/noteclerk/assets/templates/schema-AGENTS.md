# Vault schema

<!-- Written by noteclerk during setup from the user's answers. Replace every {{...}}; delete the comments. Translate file and folder names (Profile.md, log.md, templates/, raw/, backups/) into the vault's language, as for the Dashboard and the Index. The user can change any rule; the agent changes this file only with a plan and the user's yes. -->

This folder is {{USER_NAME}}'s second brain. The user writes; the agent keeps everything in order with the noteclerk skill, which holds the method. This file holds the choices. When they disagree, this file wins.

Language: {{LANGUAGE}}. Paths are relative to this folder.

## Choices

- **Editor**: {{EDITOR}} <!-- "Obsidian: link with `[[Note]]` and `[[Note#Section]]`, callouts allowed" or "no Obsidian: standard markdown links `[text](path.md)`, the agent updates them when files move" -->
- **The user's notes**: {{PERMISSION}} <!-- hands off | ask first | go ahead, with the rule from the skill -->
- **Mode**: {{MODE}} <!-- light | strict -->
- **Study module**: {{STUDY}} <!-- on: review notes against the context's sources; off -->
- **Agents**: {{AGENTS}} <!-- e.g. Claude only; or Claude (CLAUDE.md imports AGENTS.md), Codex, Gemini -->
- **Never in the vault**: {{PRIVACY}}

## Structure

```
{{SCHEMA_FILE}}               this schema (CLAUDE.md if Claude is the only agent, else AGENTS.md; pointer files for other agents)
{{DASHBOARD}}.md              what is in progress, one line per active context
{{INDEX}}.md                  the front door: the areas and the maps
log.md                        operations on the vault (imports, moves, new contexts, schema)
Profile.md                    who the user is
templates/                    starting pages (not notes)
raw/                          inbox: material not filed yet
backups/                      strict mode only: copies made before shortening or deleting; only the user deletes them
wiki/<area>/<context>/        one folder per context
wiki/maps/                    maps of topics that span several contexts
```

Areas: {{AREAS}}. Each area has an `_index.md` with one line per context: `- [[Context page]] — description · status`.

## Contexts

A context is an exam, a course, a project or a topic. Everything about it lives in its folder, and the folder does not move.
- **Context page**: same name as the folder; says what it is and its status: `active`, `done`, `paused`. An active context links its tracker and log.
- **Tracker** (`TRACKER.md`): where things stand, open decisions and commitments, next steps. Overwritten, never grows.
- **Log** (`Log <Context>.md`): one entry per session, newest first.
- Subfolders only where needed: `drafts/` (material to process or approve: nothing leaves it without the user's yes) and `materials/` (originals kept as they are, such as PDFs, slides and videos).

## Rules

1. Notes without `author:` belong to the user and follow the permission above. Agent notes carry `author: <agent>`.
2. Plan before writing, one yes per plan; deletions one at a time, each with its own yes.
3. Navigation links live in context pages, indexes and maps, not inside notes.
4. Files in `raw/` are not used for answers until they are filed.
5. Non-markdown files are originals: never modified.
6. New file names: readable, no emoji, no `# | ^ : %% [[ ]]`; dated files as `YYYY-MM-DD Title.md`; dates always `YYYY-MM-DD`.
7. Open decisions live in the context's tracker until closed.
8. At the end of a session: update tracker, log and Dashboard line of each context touched, and list the files touched.
