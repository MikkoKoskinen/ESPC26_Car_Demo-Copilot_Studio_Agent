# 2026-11-28 · Dataverse MCP tool

**Goal:** the Dataverse part of B7 from [`agent-plan.md`](../../Planning/agent-plan.md): attach the Dataverse MCP Server with only 5 tools on, and let the skill save the request and add the picked car.
**Result:** a `McpTool` YAML file with `allowedTools`, bound and deployed from the CLI; skill, instructions and the T1 test updated; agent published. Nothing was changed in the Copilot Studio portal. One design change: `mpk_name` is a short title, not a CCR number, because the Dataverse MCP server fills the primary name itself.

## Tools

- **Claude Code** (CLI, Opus) in the repo folder.
- **`msagent` CLI** 0.2.198-beta: `deployment connection add` and `connectors`, `agent pull`, `agent deploy` (with and without `--publish`), `agent eval testset update --replace` and `export`. `test ask` failed against the unpublished draft (`transport-error`).
- **`msagent-assistant` plugin** 1.0.2: the `deploy-agent` and `publish-agent` skills. Its tool converter (`scripts/src/convert-actions-to-tools.js`) showed the `McpTool` fields.
- **Azure CLI** (`az rest`) for read-only calls: the Dataverse connector definition from the Power Apps API, bot components and column metadata through the Dataverse Web API. Also the autonumber change and its rollback.
- **Dataverse MCP local proxy** (`Microsoft.PowerPlatform.Dataverse.MCP`, the one in Claude desktop), driven over stdio from a small Python script that allowed only read-only calls (plus `create_record` for one agreed test).
- **Microsoft Learn MCP** for the MCP tool docs and autonumber seeds.

## What happened

1. **Plan first, then a question.** Claude's first plan had one portal step: add the MCP server there, then pull to get the YAML. Mikko asked if a CLI or another tool could do it without touching the agent by hand. That set the direction for the session.
2. **Finding the pieces without the portal.**
   - `msagent deployment connection add --connector shared_commondataserviceforapps` declared the reference and bound it to Mikko's existing Dataverse connection. No sign-in prompt and no manual connection, unlike the function-key connector.
   - The operation ID came from the connector's own definition (Power Apps API, read with `az`): `InvokeMCP` on `/api/mcp`. `mcp_DataverseMCPServer` is marked deprecated.
   - The per-tool limit: reflection over the CLI's `Microsoft.Agents.ObjectModel.dll` showed `McpTool.AllowedTools`, a list of tool names.
3. **Real tool names.** The names in `allowedTools` must match the server. Azure CLI is not an allowed MCP client (403), so Claude ran the Dataverse MCP local proxy from Mikko's Claude desktop config. By default it calls the deprecated path (old names: `list_tables`, `describe_table`). Setting `--MCPServerName ../api/mcp` made it call `InvokeMCP`, which lists 16 tools, including `describe` and `search`. Before that, the tool was deployed once without `allowedTools` to see if the agent would list its tools; that route failed because `test ask` couldn't reach the draft.
4. **Tool YAML and deploy.** `kind: McpTool`, `authMode: Invoker`, `operationId: InvokeMCP` and the 5 allowed tools. Deployed with `deploy-agent` (snapshot, pull, compare, deploy, round-trip pull). The round-trip returned the file unchanged, and the stored bot component in Dataverse matched it.
5. **Column names.** `describe tables/mpk_carrequest` confirmed every column in plan section 4 and the status integers.
6. **Request number: autonumber, then rolled back.** The agent can't count other employees' rows, so `mpk_name` was made an autonumber (`CCR-{SEQNUM:3}`, seed 4) with the Web API. Mikko's test chat then saved rows named `SC`, `C`, `R`… A controlled test (agreed beforehand, rows deleted afterwards) showed why: the Web API got `CCR-004`, but MCP `create_record` got a random letter whether `mpk_name` was left out, null or empty. Mikko chose a title instead of a number, and the autonumber was removed again.
7. **Skill, instructions, test set, publish.** The first version followed the plan: save a draft right after the confirmation, search, then add the car with `update_record`. A new step 10 reads the employee's own requests. T1 in `car-search.csv` was updated to match and the cloud test set replaced from the CSV. Then `publish-agent` made the agent live.
8. **Save once, after the pick.** Testing the published agent, Mikko saw the row created before the search and updated after the pick, and asked for a different order. Now the agent confirms, searches, confirms the pick with *Get company car*, then saves the request and the car in one `create_record`, titled with the car (*Skoda Superb Combi iV · 41 900 EUR*). `update_record` is only for later changes. Plan section 3, 5.1 and T1 were updated to match. After a deploy the preview still asked to *save this as a draft and search*; the cloud skill component already held the new text. After publishing and a new test session, T1 passed: one row, *Ford Kuga Plug-in Hybrid · 41500 EUR*, with the car and an empty status, created and modified in the same second.

## Decisions

- **YAML only, no portal.** Every value came from the environment or the CLI itself: the reference from `connection add`, the operation from the connector definition, the field from the object model, the names from the server. The round-trip pull was the check.
- **`Invoker`, not `Maker`.** The tool runs as the employee: they own their rows and row-level security limits reads (T13). Each user gets a Connection Required card the first time. The Car Search tools stay `Maker` because their connection holds the function key.
- **5 tools only.** The server also offers delete, table, skill, file and `invoke_api` tools. `invoke_api` could have bypassed the name problem, but it would give the agent far more power than the plan allows.
- **Status left empty.** Employees can't write the secured `mpk_status`, so empty means Draft (plan section 9).
- **One write per request.** Saving before the search left half-finished rows for anyone who stopped at the results, and needed two writes for every request. Saving after the pick gives one complete row, ready for Submit for Approval.
- **Title, not a CCR number.** A separate autonumber column would probably work, since the MCP server only fills the primary name, but it wasn't needed for the demo.

## Gotchas

- **Dataverse MCP fills the primary name.** `create_record` without `mpk_name` (or with null or "") writes 1–2 random letters, so an autonumber on the primary name never runs.
- **Two Dataverse MCP endpoints, two sets of names.** The local proxy and the `mcp_DataverseMCPServer` operation expose the old tool names; `InvokeMCP` exposes the new ones. Check the names on the endpoint the agent uses.
- **`GetNextAutoNumberValue` is a POST action,** and it seemed to use up a number, so the seed was set again.
- **Metadata reads can lag.** The first read after changing the column came back empty; `Consistency: Strong` showed the new value.
- **The preview kept the old skill after a draft deploy.** The new skill showed up only after publishing and starting a new test session. Which of the two was needed wasn't isolated.
- **`msagent test ask` doesn't reach an unpublished draft** (it failed with `transport-error` even when starting a conversation). Test the draft in the portal test chat.
- **The Dataverse MCP proxy needs .NET 8**; with only .NET 10 installed, `DOTNET_ROLL_FORWARD=Major` runs it.

## Next

B8, the Submit for Approval workflow, which completes step 6 of the skill. Check in the portal that the Dataverse tool page shows only the 5 tools on and that there's no Work IQ tool.
