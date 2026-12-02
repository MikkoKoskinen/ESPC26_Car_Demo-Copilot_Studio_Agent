# Build journey · overview

How the Company Car Assistant is being built: from a discovery meeting to a working Copilot Studio agent, with AI doing as much of the work as possible and people reviewing it.

## Approach

1. **Idea to plan:** a Teams discovery meeting and short notes go to Claude, which writes the technical plan. Microsoft Learn MCP grounds the plan in current documentation.
2. **Plan to code:** a coding agent builds the solution from the plan's build list, so the whole solution is kept in Git.
3. **Test:** the plan's test cases run in the Copilot Studio Evaluate tab. The test sets are CSV files in Git, imported with `msagent agent eval testset create --from-csv`.

## Tech stack

- Copilot Studio agent on the **Microsoft Copilot harness**: instructions, a skill, tools, SharePoint knowledge
- Dataverse table for requests, with Dataverse MCP as the agent's tool
- Python Azure Function (Flex Consumption) mocking the leasing catalogue, used through a custom connector
- Two Copilot Studio workflows for approval, with human in the loop
- Build tooling: `msagent` CLI and the `msagent-assistant` plugin (its skills, such as `create-agent`, guide the coding agent step by step), Dataverse MCP, Copilot Studio MCP as a backup
- Coding agents: Claude (desktop app) for planning, data, SharePoint content and the API; Claude Code (CLI) with the `msagent-assistant` plugin for the agent itself

## Key decisions

- Car rules live in one skill; the workflows don't check rules.
- Approval is split into an agent-called workflow (runs as the employee) and a separately triggered approval workflow (runs on a service account). See [2026-11-27 planning](2026-11-27-planning.md).
- Scope is kept to what the agent build needs: no grade check, no manager lookup, no ordering.
- The Dataverse table structure was created with the Dataverse MCP server, not in the maker portal. The requester is identified by the built-in Created by column; no approver is stored. See [2026-11-27 Dataverse and SharePoint](2026-11-27-dataverse-and-sharepoint.md).
- The Car Search API mock has no business rules. It filters the catalogue and returns at most 3 cars; the price cap and fuel rule stay in the skill. Deployed from Azure Cloud Shell, with a Swagger 2.0 definition for the connector. See [2026-11-27 Car Search API](2026-11-27-car-search-api.md).

- The agent is authored locally with the `msagent` CLI in `Copilot Studio/` and deployed as a development draft. Its schema name uses the `mpk` publisher prefix instead of msagent's default `cr_`. See [2026-11-27 Agent base](2026-11-27-agent-base.md).
- Policy questions need no skill, only the instructions and one knowledge source: the SharePoint *Car Policies* library. It was added as YAML with `add-knowledge`. Test sets are built from the CLI as soon as a feature can be tested, starting with T6, T7, T10 and T14. See [2026-11-27 SharePoint knowledge and first evaluations](2026-11-27-sharepoint-knowledge.md).
- The car rules and request conversation are one skill, `company-car-request`, written as a real `SKILL.md` and imported with the `add-skill` helper, which generates the Copilot Studio companion file. Its rule checks and conversation are tested before any tools exist, with expected answers that stop before saving or searching. See [2026-11-28 Car request skill](2026-11-28-car-request-skill.md).

- The Car Search custom connector was created with `pac connector create`, and its two operations were attached as `ConnectorTool` YAML bound with `msagent deployment connection add`, without adding them in the portal. The one manual step was creating the connection in the Power Platform connector settings. With that connection's details URL, the coding agent added the tools, and the agent didn't need any manual change. The tools run on the maker's connection, so only the maker holds the function key. See [2026-11-28 Car Search connector and tools](2026-11-28-car-search-connector.md).
- The Dataverse MCP Server was attached as `McpTool` YAML with `allowedTools`, again without the portal. The coding agent found the operation ID in the connector definition, the field in the CLI's object model, and the tool names from the server itself, through the local Dataverse MCP proxy. It runs as the employee, so row-level security applies. A planned CCR autonumber was dropped after a test showed that Dataverse MCP fills the primary name itself. See [2026-11-28 Dataverse MCP tool](2026-11-28-dataverse-mcp-tool.md).
- A side test outside the plan: tools on standard Microsoft connectors (MSN Weather, Azure Queues) need no portal step at all. The CLI creates the connection itself; only a connector that needs a credential needs a person to type it in, in a separate terminal. The tools were removed again after the test. See [2026-12-01 Standard connector tools](2026-12-01-standard-connector-tools.md).
- The Submit for Approval workflow was written as files: `workflow.json` in the designer shape, `metadata.yml` and a `WorkflowTool`. The CLI has no command for it, so the coding agent took the shapes from Microsoft's CLI samples and a local scaffold, and checked each connector value against the environment. It reuses the agent's Dataverse connection, so the deploy needed no portal step, and it opens in the visual designer. It only sets the submitted time: the status stays with the approval workflow, because employees can't write it. See [2026-12-01 Submit for Approval workflow](2026-12-01-submit-for-approval-workflow.md).
- The Car Approval workflow is a standalone workflow project next to the agent, built the same way. Human review already waits for the answer, so the planned until loop became one ask-back round. Two things needed people: an advanced connector policy blocked the Human review connector until an admin allowed it, and the designer couldn't load the Dataverse trigger from the generated shape, so Mikko set it in the designer. See [2026-12-01 Car Approval workflow](2026-12-01-car-approval-workflow.md).
- Once the policy change applied, the workflow ran end to end on the Approve path: from the agent's submit to the Teams message. A pull showed that the running version is the generated file unchanged. The trigger had been right all along; only the designer couldn't show it. For the demo, that one test was enough: the untested branches and the planned service account were dropped. See [2026-12-02 Car Approval live and channels](2026-12-02-car-approval-and-channels.md).
- The Teams and Microsoft 365 Copilot channels were two entries in `settings.mcs.yml`, added with the `add-channel` skill, then a deploy and a publish from the CLI. Nothing was switched on in the portal. Same entry.

## Sessions

- [2026-11-27 · Planning](2026-11-27-planning.md)
- [2026-11-27 · Dataverse table and SharePoint content](2026-11-27-dataverse-and-sharepoint.md)
- [2026-11-27 · Car Search API](2026-11-27-car-search-api.md)
- [2026-11-27 · Agent base and first instructions](2026-11-27-agent-base.md)
- [2026-11-27 · SharePoint knowledge and first evaluations](2026-11-27-sharepoint-knowledge.md)
- [2026-11-28 · Car request skill and its first test set](2026-11-28-car-request-skill.md)
- [2026-11-28 · Car Search connector and tools](2026-11-28-car-search-connector.md)
- [2026-11-28 · Dataverse MCP tool](2026-11-28-dataverse-mcp-tool.md)
- [2026-12-01 · Standard connector tools without the portal](2026-12-01-standard-connector-tools.md)
- [2026-12-01 · Submit for Approval workflow](2026-12-01-submit-for-approval-workflow.md)
- [2026-12-01 · Car Approval workflow (in progress)](2026-12-01-car-approval-workflow.md)
- [2026-12-02 · Car Approval live, Teams and Microsoft 365 Copilot channels](2026-12-02-car-approval-and-channels.md)
