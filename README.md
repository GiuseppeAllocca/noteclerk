<p align="center">
  <img src="assets/banner.jpg" alt="noteclerk, your second brain shaped around you and kept in order by your AI agent" width="100%">
</p>

noteclerk is an [Agent Skill](https://agentskills.io) for people who keep their notes in markdown, with or without Obsidian, and work on them with an AI agent such as Claude, Codex or Antigravity. You write, and the agent acts as a clerk that keeps track of where each piece of work stands, remembers what is still undecided and keeps everything linked, touching your own notes only as much as you allow. A short setup at the start adapts the whole thing to you, so a student preparing for exams and a developer working on side projects end up with different vaults built on the same method.

## Who it is for

It helps most if your notes are scattered across folders, or if you are starting from nothing and have exams, projects or clients to keep moving. If you already have a method you like, noteclerk leaves your folders where they are and adds only what is missing, such as a tracker and a log next to each piece of ongoing work. If your vault already keeps track of its own state, or is a collection of ideas with nothing to follow up, you probably don't need it, and the skill tells the agent to say so before proposing any change.

## What it looks like

Say you come back from a lecture with the slides already in your exam folder, and you add your notes next to them.

> **You**<br>
> I finished lecture 5 and here are my notes. Update everything, please.
>
> **Agent**<br>
> I checked your notes against the slides and found two points that conflict with slide 14, which I'd correct. Your paragraph on the second example isn't in the slides, so I'd keep it as it is and point it out as "not in the sources". I'd also link the new note from the exam page, mark lecture 5 as done in the tracker and add one open decision (exercises before or after lecture 6?), write today's entry in the session log and update your Dashboard line. Shall I go ahead?

Nothing changes until you say yes, and next week, when you ask where you stand with that exam, the answer is already there.

## How your vault is organized

Every exam, project or topic you care about gets its own folder, called a context, and everything about it lives there. Around your notes the agent keeps a few small files, some for the vault as a whole and some inside each context, and during setup it explains each one in plain words before creating anything. This is the layout of a new vault, while in one you have already organized the same files go inside your own folders.

```
your-vault/
├── CLAUDE.md             the rules (AGENTS.md if you use several agents)
├── Dashboard.md          one for the whole vault
├── Index.md
├── Profile.md
├── log.md
├── raw/
├── templates/
└── wiki/
    ├── maps/
    └── study/
        ├── _index.md
        └── Calculus/     one folder per context, each with its own
            ├── Calculus.md       context page,
            ├── TRACKER.md        tracker
            ├── Log Calculus.md   and log, next to your notes
            └── your notes...
```

At the root of the vault live the files shared by everything.

| File | What it is for |
|---|---|
| Dashboard | One line for each thing you have going on, with deadlines, so you see everything |
| Index | The front door, with a link to each area of your life |
| `_index.md` | One per area, listing its contexts and their status |
| Profile | Who you are and how you like to work, so the agent doesn't have to ask every time |
| `log.md` | A history of the changes the agent makes to the structure of your vault |
| `raw/` | The inbox where you drop what you haven't sorted yet |
| `templates/` | Ready-made starting pages for new files |
| Maps | Pages of links on a topic that spans several contexts, which the agent proposes when a topic starts showing up in more than one place |

Inside every context folder the agent keeps a small set of files of its own, so each exam or project carries its whole history with it.

| File | What it is for |
|---|---|
| Context page | What this context is and where its files are, named after the folder |
| Tracker | Where you stand, what still needs deciding and the next step |
| Log | A diary of the work sessions on this context, newest first |
| `drafts/` and `materials/` | Created only when needed, for drafts waiting for your approval and for originals such as PDFs kept as they are |

The main rules the agent follows live in one file at the root of the vault, `CLAUDE.md` if you only use Claude or `AGENTS.md` if you use several agents, and you can change them whenever you like.

## Why it is different

Most second-brain skills, many of them built on Andrej Karpathy's [LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) idea, let the agent write and rewrite the wiki for you. noteclerk takes the opposite approach, because the notes are yours and every note written by an agent says so in an `author:` line at the top. During setup you choose what the agent may do with your notes, from only suggesting changes to editing them freely with every change recorded in the log so it can be undone.

The other thing it cares about is the state of your work. Open decisions stay in their context's tracker until you close them, so an idea you forgot about doesn't quietly die in some file, and before changing the files it keeps, the agent shows you a short plan and waits for your approval.

## Checking your vault

Even a tidy vault drifts after a few busy weeks, so when you ask the agent to check your vault it runs a small script that looks at the state of your work first and at the links second. It notices decisions that have been open for weeks, trackers and Dashboard lines that no longer agree, deadlines that have passed, notes newer than their tracker, broken links, notes nothing links to and files forgotten in `raw/` or `drafts/`, and then the agent explains what it found in plain words and proposes what to fix.

The script only reads your files, never goes online and needs nothing beyond Python 3.8 or later, while on a computer without Python the agent does a shorter check by hand and tells you what it left out. When something is fine the way it is you can say so once and it stops coming up, and if you don't want the agent to offer a check about once a week, when you close a session, you can turn that off too.

## Why you can trust it

Your vault stays a folder of plain markdown files on your computer. noteclerk has no account, no database and no server, and it sends nothing anywhere, so the only thing that reads your notes is the AI agent you already use, under that agent's own terms. The skill tells the agent to show you a plan before it changes the files it keeps and to show you any file before deleting it, and your own notes are edited without asking only if you allow it. The script that checks your vault can only read, and its automated tests compare every file before and after a check to make sure that nothing has changed. If you ever stop using noteclerk your notes are still ordinary files that any app can open.

You can pick between two modes. Light mode is the default and works as described above, while strict mode adds a safety net for those who want it, in which the agent saves a backup copy before it shortens a key file or deletes anything and checks afterwards that nothing was lost. You can switch at any time.

## Install

### Claude Code

Type these two commands inside a Claude Code session, not in your system terminal.

```
/plugin marketplace add GiuseppeAllocca/noteclerk
/plugin install noteclerk@noteclerk
```

### Claude app

Open **Customize → Plugins**, choose **Add marketplace** and type `GiuseppeAllocca/noteclerk`, then install noteclerk from the list. It also shows up in Claude Code on the same account. The agent needs to see your vault, so work in Cowork or connect your vault folder to the chat, because in a web chat without a folder it can only explain and advise.

### Codex, Antigravity and other agents

Run this in your terminal (it needs Node.js).

```
npx skills add GiuseppeAllocca/noteclerk --skill noteclerk --skill noteclerk-check --skill noteclerk-close -g
```

The command installs noteclerk together with its two companions, `noteclerk-check` for checking the vault and `noteclerk-close` for closing a session. The `-g` flag puts them at the user level instead of inside the vault, which keeps your notes folder clean, and you can add `-a codex` or `-a antigravity` to pick a specific agent.

### By hand

Download this repository (the green Code button, then Download ZIP) and copy the three folders inside `skills/` into your agent's skills folder, which is `~/.claude/skills/` for Claude Code, `~/.agents/skills/` for Codex and `~/.gemini/config/skills/` for Antigravity, so that you end up with `.../skills/noteclerk/SKILL.md` and the other two next to it. Then restart the agent.

### Updating from 0.1

Your vault keeps working as it is, and if you set it up with the very first version the agent will simply offer to update the heading of your rules file. If you installed noteclerk with `npx` you only need to run the install command again, while in Claude Code you update it by typing these two commands in your terminal and restarting.

```
claude plugin marketplace update noteclerk
claude plugin update noteclerk@noteclerk
```

## First run

Open your agent in the folder you want to use as a vault, either an empty one or the one where your notes already live, and type

```
Set up my vault with noteclerk
```

The agent introduces itself, asks a few quick questions in your language (each with a sensible default you can accept with one word), shows you the list of files it will create and writes them only after you approve. The whole thing takes five to eight minutes and ends by proposing your first context. If your notes are in no particular order, it then offers to group them into contexts one block at a time, without deleting or rewriting anything, which takes longer and can be stopped whenever you like. If they already follow a method of yours, the agent first tells you what noteclerk would really add and whether it is worth it, and moves nothing unless you ask.

After that the skill stays installed and you just talk to your agent as usual. You can ask where you stand with an exam, drop a PDF in `raw/` and ask the agent to file it, have your notes reviewed against the slides, or say "that's it for today" to have the tracker, the log and the Dashboard brought up to date. If you prefer to call things by name, `noteclerk-close` closes a session and `noteclerk-check` checks the vault.

## Good to know

Obsidian is optional. With it you get short `[[links]]` and the graph view, and without it the agent uses standard markdown links. In both cases the agent fixes the links itself whenever it moves or renames a file, because Obsidian only does that for the files you move inside the app.

If you use Gemini CLI, which reads `GEMINI.md` instead of `AGENTS.md`, the setup keeps your rules in `GEMINI.md`, or makes it point to them if you use several agents. Codex may open a folder that isn't a Git repository as read-only, so give it write access to your vault (this comes from the Codex documentation, and I haven't tested it myself).

## License

[MIT](LICENSE). noteclerk grew out of the vault I use every day for university and my projects, and I built it with the help of Claude.
