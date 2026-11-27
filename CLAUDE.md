# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Demo agent for the ESPC26 session "Can AI Build Your Copilot Studio Agent? Let's Test the Limits". The project is a Microsoft Copilot Studio agent (a car demo).

## Current state

The repository is newly initialized and contains only `README.md`, `LICENSE` and a VS Code `.code-workspace` file. It has no source code, build system, tests or lint configuration yet, so there are no build, test or lint commands to document.

Update this file once the agent's solution files are added. Record how they are exported, imported or deployed, and how the agent is structured (topics, knowledge sources, tools and so on).

## Documentation structure

The target audience for this repository's documentation is the ESPC26 session's participants. On top of documenting the demo agent itself, the repo tracks *how* it was built, so readers get a sense of the tools and process, not just the result. Keep these in sync as work happens:

- **`README.md`** — basic solution description, technical highlights, a short use-case example. Links to the technical doc.
- **`docs/technical.md`** — the full solution/technical documentation (agent structure: topics, knowledge sources, tools, flows, entities, how it's exported/imported/deployed). This is a normal solution doc — it does not describe the build process.
- **`CHANGELOG.md`** — meaningful functional changes and updates, not a commit-by-commit log.
- **`docs/journey/overview.md`** — the narrative arc of the build: key decisions, tech stack, overall approach.
- **`docs/journey/YYYY-MM-DD-short-slug.md`** — one entry per coding-agent session, appended at the end of that session. Capture: tools/skills/MCP servers/agents used, notable approaches or prompts, decisions and the reasoning behind them, gotchas. Keep it a short recap, not a transcript.

When a coding session makes meaningful changes, add a journey entry (date + slug) before finishing, and update `README.md`/`docs/technical.md`/`CHANGELOG.md` if the change affects what they describe.
