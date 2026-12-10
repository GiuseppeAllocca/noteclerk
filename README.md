<p align="center">
  <img src="assets/banner.jpg" alt="noteclerk: your second brain, shaped around you and kept in order by your AI agent." width="100%">
</p>

noteclerk is an [Agent Skill](https://agentskills.io) for people who keep their notes in markdown, with or without Obsidian, and work on them with an AI agent such as Claude, Codex or Antigravity. You write, and the agent acts as a clerk: it keeps track of where each piece of work stands, remembers what is still undecided and keeps everything linked, while touching your own notes only as much as you allow. A short setup at the start adapts the whole thing to you, so a student preparing exams and a developer juggling side projects end up with different vaults built on the same method.

## What it looks like

Say you come back from a lecture and drop your notes in the folder of that exam:

> **You:** I studied lesson 5, here are my notes. Update everything.
>
> **Agent:** I checked your notes against the slides. Two points disagree with slide 14 and I've marked them; your paragraph on the second example isn't in the slides, so I left it as it is and labelled it "not in the sources". Here's what I'd change: the exam page gets a link to the new note, the tracker marks lesson 5 as done and opens one decision (exercises before lesson 6, or after?), the session log gets today's entry and your dashboard line moves forward. Shall I go ahead?

Nothing is written until you say yes, and next week, when you ask where you are with that exam, the answer is already there.

## How your vault is organized

Every exam, project or topic you care about gets its own folder, called a context, and everything about it lives there. Around your notes the agent keeps a few small files, some for the vault as a whole and some inside each context, and during setup it explains each one in plain words before creating anything.

```
your-vault/
├── CLAUDE.md             the rules (AGENTS.md if you use more agents)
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

At the top of the vault live the files shared by everything:

| File | What it is for |
|---|---|
| Dashboard | One line for each thing you have going on, with deadlines, so you see everything at a glance |
| Index | The front door, from which you reach every area of your life and its contexts |
| Profile | Who you are and how you like to work, so the agent doesn't have to ask every time |
| `raw/` | The inbox, where you drop what you haven't sorted yet |
| Maps | Pages of links on a topic that spans several contexts, which the agent proposes when it happens |

Inside every context folder the agent keeps a set of its own, so each exam or project carries its full story with it:

| File | What it is for |
|---|---|
| Context page | What this context is and where its files are, with the same name as the folder |
| Tracker | Where you are with it, what still needs deciding and the next step |
| Log | A diary of the work sessions on this context, newest first |
| `drafts/` and `materials/` | Only when needed: drafts waiting for your approval, and originals such as PDFs kept as they are |

The rules the agent follows in your vault live in a single file at the top, `CLAUDE.md` if you only use Claude or `AGENTS.md` if you use more agents, and you can change them whenever you like.

## Why it is different

Most second-brain skills, many of them built on Andrej Karpathy's [LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) idea, let the agent write and rewrite the wiki for you. noteclerk starts from the opposite end: the notes are yours, and every note written by an agent says so in an `author:` field. During setup you choose what the agent may do with your notes, from only suggesting changes to editing them freely with every change recorded so it can be undone.

The other thing it cares about is the state of your work. Open decisions stay in the tracker of their context until you close them, so a plan you forgot about doesn't quietly die in some file, and before changing anything the agent shows you a short plan and waits for your yes.

## Why you can trust it

Your vault stays a folder of plain markdown files on your computer. noteclerk has no account, no database and no server, and it sends nothing anywhere: the only thing that reads your notes is the AI agent you already use, under that agent's own terms. Nothing is written without your yes and nothing is deleted before you have seen it, and if you ever stop using noteclerk your notes are still ordinary files that any app can open.

You can pick between two modes. Light mode is the default and works as described above. Strict mode adds a safety net for those who want it: the agent takes a backup before shortening or deleting anything and checks afterwards that nothing was lost. You can switch at any time.

## Install

### Claude Code

```
/plugin marketplace add GiuseppeAllocca/noteclerk
/plugin install noteclerk@noteclerk
```

### Claude app (chat and Cowork)

Open **Customize → Plugins**, add the repository `GiuseppeAllocca/noteclerk` and install noteclerk. The plugin also shows up in Claude Code on the same account. The agent needs to see your vault, so use Cowork or connect your vault folder to the chat; in a web chat without a folder it can only explain and advise.

### Codex, Antigravity and other agents

```
npx skills add GiuseppeAllocca/noteclerk --skill noteclerk -g
```

The `-g` flag installs the skill for your user instead of inside the vault, which keeps your notes folder clean. Add `-a codex` or `-a antigravity` to pick a specific agent.

### By hand

Copy the `skills/noteclerk/` folder into the skills folder of your agent: `~/.claude/skills/` for Claude Code, `~/.agents/skills/` for Codex, `~/.gemini/config/skills/` for Antigravity.

## First run

Open your agent in the folder you want to use as a vault, either an empty one or the one where your notes already live, and write:

```
Set up my vault with noteclerk
```

The agent introduces itself, asks a few quick questions (each with a sensible default you can accept with one word), shows you the list of files it will create and writes them only after your yes. The whole thing takes five to eight minutes. If you already have notes, it then offers to reorganize them into contexts, one block at a time, without deleting or rewriting anything; that part takes longer, and you can stop whenever you like.

## Good to know

Obsidian is optional. With it you get short `[[links]]`, the graph view and links that update themselves when you move a file; without it the agent uses standard markdown links and updates them for you.

If you use Gemini CLI, which reads `GEMINI.md` instead of `AGENTS.md`, the setup creates a one-line `GEMINI.md` that points to your rules. Codex may open a folder that isn't a Git repository as read-only, so give it write access to your vault; this comes from the Codex documentation and I haven't tested it myself.

A weekly check of the whole vault, with a script that finds broken links, forgotten decisions and stale files, is planned for the next version.

## License

MIT. noteclerk grew out of the vault I use every day for university and my projects, and I built it with the help of Claude.
