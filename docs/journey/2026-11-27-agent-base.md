# 2026-11-27 · Agent base and first instructions

**Goal:** build item B1 and the start of B7 from [`agent-plan.md`](../../Planning/agent-plan.md). Create the `msagent` project and the Company Car Assistant agent with a first version of the instructions only.
**Result:** the agent exists as a development draft in *ESPC Car Demo · QA*, with instructions from plan section 5.3. It has no skill, tools or knowledge yet. The plan now uses the real `mpk_` names.

## Tools

| Tool | Version | Used for |
| --- | --- | --- |
| **Claude Code** (CLI, Opus) | — | Coding agent, running in the repo folder. It read `CLAUDE.md` and the plan, ran the CLI, and wrote the docs |
| **`msagent-assistant` plugin** | 1.0.2 | Copilot Studio plugin for Claude Code from [microsoft/AgentHosting.Cli](https://github.com/microsoft/AgentHosting.Cli). It adds skills and sub-agents for authoring agents |
| ↳ **`create-agent` skill** | — | The step-by-step recipe for this session (see below) |
| **`msagent` CLI** (Microsoft Agent Hosting CLI, `microsoft.agents.hosting.cli`) | 0.2.198-beta | Every Copilot Studio operation. Installed as a .NET global tool |

The plugin's other skills (`add-skill`, `add-knowledge`, `add-channel`, `deploy-agent`, `publish-agent`, `pull-agent`) and its sub-agents (Architect, Describer, Manage) weren't needed yet. They come with B6–B10. No MCP servers were used in this session.

### How the `create-agent` skill drove the session

Mikko didn't call the skill by name. Claude picked it from the plugin's skill list because the request ("create the first version of the agent") matched its description. The skill is a checklist the agent has to follow, and it kept the session safe:

1. **Check the CLI supports the needed flags** with `msagent agent create --help`, and stop if it doesn't.
2. **Check sign-in** with `msagent auth status --json`. This only reads local state; any new sign-in stays with the user.
3. **Never pick an environment silently:** list them with `msagent env list --json --non-interactive` and match the request to an exact ID.
4. **Validate every value before running anything:** name length, description, instruction length, schema name pattern, quoting rules for the shell.
5. **Scaffold** with `msagent agent create`, then **verify** the result with `msagent agent show`: template `cliagent-*`, authoring model `CliCopilot`, Copilot recognizer, instructions present.
6. **Add only what is asked for.** Instructions only means no default topics, tools or knowledge.
7. **Create one dev deployment** with `msagent deployment create --deployment-name development --deployment-type dev`, after checking with `deployment list` that none exists.
8. **Deploy without publishing** with `msagent agent deploy` (never `--publish` or `--overwrite`), then **pull once** with `msagent agent pull` and read every warning.
9. **Report** the IDs, the deploy result and anything still open.

The skill also lists things not to do: don't edit `.config/agent.config.json`, `.mcs/` or `agent.sync.yaml`; don't retry a failed command without consent; publish only on an explicit request.

### CLI commands run

All with `--json --non-interactive`, so every result came back as structured JSON that Claude checked field by field (`success`, `status`, IDs).

| Command | Result |
| --- | --- |
| `msagent auth status` | Signed in; active environment ESPC Car Demo · QA |
| `msagent env list` | 27 environments; ESPC Car Demo · QA `<environment-id>` matched the plan's QA environment |
| `msagent agent create --agent-type MCSAgent --mcs-agent-type CLI --agent-name … --description … --initial-prompt … --environment-id … --schema-name mpk_companycarassistant --project "Copilot Studio"` | `agent-created`. Local files only: `settings.mcs.yml`, `agent.sync.yaml`, `.config/agent.config.json` |
| `msagent agent show` | One agent record, workspace `Company Car Assistant/` |
| `msagent deployment list` / `deployment create` | No existing slot; `development` slot created |
| `msagent agent deploy` | `deployment-submitted`; cloud agent created, `published: false`, no unbound connections |
| `msagent agent pull` | `up-to-date`, no warnings |

## What happened

1. **Read the plan and the journey first.** Claude found that the plan was out of date: it still used `cr_` names and the `cr_manager` column, which the B2 session had dropped. Mikko confirmed the `mpk_` prefix and that the approver column goes.
2. **Confirmed the environment before creating anything** (lesson from the B2 session). The plan's "espc2026-car-agent-qa" is *ESPC Car Demo · QA* in `msagent env list`, and it was already the active environment.
3. **Scaffolded locally** with `msagent agent create --agent-type MCSAgent --mcs-agent-type CLI`, using a new `Copilot Studio/` folder as the project root. `create` only writes local files. Nothing is in the cloud until you deploy.
4. **Reformatted the instructions** in `settings.mcs.yml`. `--initial-prompt` stores one long line, so it became a YAML block with headed sections. Claude also took out a guessed column name (`mpk_status`) that it couldn't verify at the time.
5. **Created a `development` dev deployment and deployed the draft**, then pulled. The pull was up to date and no default components came back.
6. **Documented the session** following the documentation structure in `CLAUDE.md`: the plan fix, a new `docs/technical.md`, this entry, and updates to the overview, README, CHANGELOG and `CLAUDE.md` itself.

## Decisions

- **Explicit schema name `mpk_companycarassistant`.** Without `--schema-name`, msagent derives `cr_companycarassistant`. The solution's publisher prefix is `mpk`, so the name was set explicitly.
- **Project root `Copilot Studio/`**, next to `Azure Function/`. The workflows will go in the same project later.
- **Instructions follow plan 5.3 as written, including the skill reference**, even though the skill isn't attached yet. It's a first version, and the skill comes in B6.
- **Plan updated:** `mpk_` names throughout, no `cr_manager` (the approver isn't stored), and the status integers in 5.3. Only `mpk_fuel_type` and `mpk_selected_car_id` are confirmed names. The others follow the same naming rule and get checked with `describe` when the Dataverse tool is attached.

## Gotchas

- **msagent's default schema prefix is `cr_`, whatever the solution's publisher prefix is.** Pass `--schema-name` to match the publisher.
- **`agent deploy` rewrites `settings.mcs.yml`** (quoting, blank lines, key order). The content stays the same. Expect a diff after every deploy.
- **`msagent` is a `.cmd` shim in `~/.dotnet/tools`.** From Git Bash, call `msagent.cmd`. PowerShell finds `msagent` directly.
- **`.mcs/` holds its own `.gitignore` that ignores everything in it.** Only `settings.mcs.yml`, `agent.sync.yaml` and `.config/` are tracked.

## Next

Check in the Copilot Studio portal that the agent sits in the *Company Car Assistant* solution and whether Work IQ was added by default. Then: B5 custom connector, B6 skill, and the rest of B7 (tools, knowledge, settings).
