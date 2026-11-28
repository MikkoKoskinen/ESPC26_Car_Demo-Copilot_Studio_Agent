# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Demo agent for the ESPC26 session "Can AI Build Your Copilot Studio Agent? Let's Test the Limits". The project is a Microsoft Copilot Studio agent (a car demo).

## Source of truth: the agent plan

**`Planning/agent-plan.md` is the authoritative solution description.** Read it before building anything. It holds the goal and scope, business rules, architecture, the `mpk_carrequest` data model, component specs (skill, Car Search API, agent instructions and configuration, the two workflows, knowledge), tooling, the **build list B1–B11 with acceptance criteria**, test cases T1–T14, risks and open questions. Build in the order of the build list, and treat the plan's business rules as authoritative (they live only in the `company-car-request` skill). If you deviate from the plan, record the decision in the journey entry and update the plan.

Other planning inputs live in `Planning/` (meeting transcript and notes, `ESPC26-Tooling-and-Demo.md`, the `Car Policies/` .docx files). `Planning/Claude outputs/` holds earlier drafts of the Car Search API; the deployed version is in `Azure Function/`.

## Current state

Repository contents:

- `Planning/` — plan and planning inputs (see above).
- `Azure Function/` — Car Search API (Python Azure Function in `src/`, `openapi.yaml` for the custom connector, deployment zip, setup guide `Azure-Function.md`). Build item B4 (and the connector definition for B5).
- `Copilot Studio/` — the `msagent` project root (B1). `Company Car Assistant/settings.mcs.yml` holds the agent settings and instructions (schema `mpk_companycarassistant`, environment *ESPC Car Demo · QA*). Deploy and pull commands are in `docs/technical.md`; get the local agent and deployment IDs with `msagent agent show --project .` (they're kept out of the docs). Don't edit `.config/`, `.mcs/` or `agent.sync.yaml` by hand; `.mcs/` and `.config/agent.config.json` are git-ignored (tenant, environment and user IDs stay out of the public repo). Keep the Azure Function hostname out of committed files (`openapi.yaml` uses a placeholder). From Git Bash, call the CLI as `msagent.cmd`.
- `Evaluations/` — Evaluate tab test sets as CSV (`conversationNumber,question,response`), imported with `msagent agent eval testset create --from-csv`. The command is in `docs/technical.md`.
- `docs/technical.md` — solution documentation.
- `docs/journey/` — build journey entries; Dataverse table and SharePoint content (B2, B3) were done in earlier sessions, see the entries there.
- `README.md`, `CHANGELOG.md`, `LICENSE`, `.code-workspace`.

The agent has instructions and one knowledge source, the SharePoint *Car Policies* library, in `Company Car Assistant/capabilities/knowledge/`. Add knowledge with the `msagent-assistant` `add-knowledge` skill; the URL is in `docs/technical.md`. Still to come: the skill, tools, workflows and channels (B5–B11). There are no automated build, test or lint commands yet; the agent is tested in the Copilot Studio Evaluate tab (T1–T14 in the plan).

Tooling (details in plan section 6): `msagent` CLI and `msagent-assistant` plugin for agent, skill, knowledge, channels and workflows; Dataverse MCP for the table; Azure Functions Core Tools for the function. Environment-bound steps (connections, security roles, publishing, sharing) need the user; ask rather than assume.

Update this section as the solution files are added. Record how they are exported, imported or deployed, and how the agent is structured (topics, knowledge sources, tools and so on).

## Documentation structure

The target audience for this repository's documentation is the ESPC26 session's participants. On top of documenting the demo agent itself, the repo tracks *how* it was built, so readers get a sense of the tools and process, not just the result. Keep these in sync as work happens:

- **`README.md`** — basic solution description, technical highlights, a short use-case example. Links to the technical doc.
- **`docs/technical.md`** — the full solution/technical documentation (agent structure: topics, knowledge sources, tools, flows, entities, how it's exported/imported/deployed). This is a normal solution doc — it does not describe the build process.
- **`CHANGELOG.md`** — meaningful functional changes and updates, not a commit-by-commit log.
- **`docs/journey/overview.md`** — the narrative arc of the build: key decisions, tech stack, overall approach.
- **`docs/journey/YYYY-MM-DD-short-slug.md`** — one entry per coding-agent session, appended at the end of that session. Capture: tools/skills/MCP servers/agents used, notable approaches or prompts, decisions and the reasoning behind them, gotchas. Keep it a short recap, not a transcript.

When a coding session makes meaningful changes, add a journey entry (date + slug) before finishing, and update `README.md`/`docs/technical.md`/`CHANGELOG.md` if the change affects what they describe.
