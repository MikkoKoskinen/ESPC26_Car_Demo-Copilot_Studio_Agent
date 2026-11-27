# Build journey · overview

How the Company Car Assistant is being built: from a discovery meeting to a working Copilot Studio agent, with AI doing as much of the work as possible and people reviewing it.

## Approach

1. **Idea to plan:** a Teams discovery meeting and short notes go to Claude, which writes the technical plan. Microsoft Learn MCP grounds the plan in current documentation.
2. **Plan to code:** a coding agent builds the solution from the plan's build list, so the whole solution is kept in Git.
3. **Test:** the plan's test cases run in the Copilot Studio Evaluate tab.

## Tech stack

- Copilot Studio agent on the **Microsoft Copilot harness**: instructions, a skill, tools, SharePoint knowledge
- Dataverse table for requests, with Dataverse MCP as the agent's tool
- Python Azure Function (Flex Consumption) mocking the leasing catalogue, used through a custom connector
- Two Copilot Studio workflows for approval, with human in the loop
- Build tooling: `msagent` CLI and the `msagent-assistant` plugin, Dataverse MCP, Copilot Studio MCP as a backup

## Key decisions

- Car rules live in one skill; the workflows don't check rules.
- Approval is split into an agent-called workflow (runs as the employee) and a separately triggered approval workflow (runs on a service account). See [2026-11-27 planning](2026-11-27-planning.md).
- Scope is kept to what the agent build needs: no grade check, no manager lookup, no ordering.
- The Dataverse table structure was created with the Dataverse MCP server, not in the maker portal. The requester is identified by the built-in Created by column; no approver is stored. See [2026-11-27 Dataverse and SharePoint](2026-11-27-dataverse-and-sharepoint.md).
- The Car Search API mock has no business rules. It filters the catalogue and returns at most 3 cars; the price cap and fuel rule stay in the skill. Deployed from Azure Cloud Shell, with a Swagger 2.0 definition for the connector. See [2026-11-27 Car Search API](2026-11-27-car-search-api.md).

## Sessions

- [2026-11-27 · Planning](2026-11-27-planning.md)
- [2026-11-27 · Dataverse table and SharePoint content](2026-11-27-dataverse-and-sharepoint.md)
- [2026-11-27 · Car Search API](2026-11-27-car-search-api.md)
