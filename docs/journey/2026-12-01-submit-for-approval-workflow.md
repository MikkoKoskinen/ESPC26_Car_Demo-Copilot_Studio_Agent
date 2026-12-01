# 2026-12-01 · Submit for Approval workflow

**Goal:** B8 from [`agent-plan.md`](../../Planning/agent-plan.md). The agent calls a workflow that marks a saved car request as submitted, written as files, deployed from the CLI, and still editable in the visual designer.
**Result:** an attached workflow and its `WorkflowTool`, deployed to the agent draft without touching the portal. In a test chat, the agent saved a request and called the workflow, and `mpk_submitted_on` was set two seconds after the save. The workflow opened in the designer, and the agent was then published with it. Before starting, Mikko confirmed the two open B7 checks in the portal: the Dataverse tool has only the 5 tools on, and there's no Work IQ tool.

## Tools

- **Claude Code** (CLI, Opus) in the repo folder.
- **`msagent` CLI** 0.2.198-beta: `agent create --agent-type MCSWorkflow` (a throwaway local scaffold only), `deployment connection list`, `agent pull`, `agent deploy` (without `--publish`).
- **`msagent-assistant` plugin** 1.0.2: the `deploy-agent` skill (snapshot, pull, compare, deploy, round-trip pull). The plugin has no workflow skill.
- **The AgentHosting.Cli repo on GitHub** (public, read with `curl`): `docs/Working with workflows.md`, `docs/agent.md` and the E2E fixtures.
- **Azure CLI** (`az rest`), read-only: the Dataverse connector definition from the Power Apps API, table metadata and the test row through the Dataverse Web API.
- **Microsoft Learn MCP** for the Dataverse *Update a row* action.

## What happened

1. **No CLI command for an attached workflow.** `msagent` has no `workflow` verb, and the plugin has no workflow skill. The repo's `docs/agent.md` describes an agent-called workflow as three files: `workflows/<name>-<id>/workflow.json`, `metadata.yml`, and a `kind: WorkflowTool` in `capabilities/tools/` with the same workflow ID and matching input and output names.
2. **Shapes from Microsoft's own samples.** The E2E fixtures gave the tool YAML (`MCSCliAgent/AgentFlow3`), the designer graph (`MCSWorkflow/WFHook2`) and a connector node (`SWComplex`). For the current shape, Claude scaffolded a throwaway standalone workflow in its scratchpad with `agent create --agent-type MCSWorkflow`. That only writes local files.
3. **Checking each value instead of guessing.**
   - The Dataverse connector definition in the environment showed that *Update a row* is `UpdateOnlyRecord`. `UpdateRecord` is *Upsert a row*, which could create a new row if the ID were wrong.
   - The Web API confirmed the entity set `mpk_carrequests` and that `mpk_submitted_on` is a DateTime column without column security.
4. **Files from a small generator script.** A Python script wrote `workflow.json`, so the graph node IDs, `nodeActionMapping` and each action's `metadata.nodeId` stay in step. It also wrote `metadata.yml` and the tool. A second script checked the graph, the IDs and the input/output names. The skill's step 6 got half a line: call Submit for Approval once with the saved record ID.
5. **No new connection.** The workflow uses the Dataverse connection reference the MCP tool already has. `connection list` showed it *connected*. The new workflow already showed as *published*, but a Dataverse lookup found nothing yet: the CLI reads that state from the local `metadata.yml`.
6. **Deploy.** The `deploy-agent` sequence ran: snapshot, pull (*up-to-date*, nothing changed), then the draft deploy. It pushed 2 components and reported 0 unbound connections and `published: false`. Dataverse showed the flow with our ID and switched on. The round-trip pull rewrote the workflow files in the CLI's format (BOM, `'` as `'`, no final newline). A JSON comparison showed the content was unchanged.
7. **Test.** Mikko ran a request in the test chat. The agent saved *MG MG4 Electric · 29900 EUR* at 18:50:17 and called the workflow, and `mpk_submitted_on` was set at 18:50:19. The designer showed the flow with its three steps.

8. **Publish.** With the `publish-agent` skill: snapshot, pull (*up-to-date*), then `agent deploy --publish`. Nothing was left to push (0 components), and the agent went live at 19:04 UTC.

## Decisions

- **The status stays out of this workflow.** After the test, Mikko noticed that *Update a row* doesn't set the status to *Waiting for approval*. The plan gives that step to Car Approval (B9), and the reason holds: this workflow runs with the employee's connection, and `mpk_status` is read-only for employees. Setting it here would either fail for real employees, or need employees to get write access to the column. That would also let them set *Approved* through the Dataverse MCP tool, which runs as them too. Mikko agreed, so the build stands as planned.
- **Reuse the existing connection reference.** It's the same connector and it's already bound, which avoided the unbound-reference problem the CLI docs describe for new references. The plan says the workflow runs with the employee's connection, so the tool mode is `Invoker`.
- **`UpdateOnlyRecord`, not `UpdateRecord`.** A bad ID should fail, not create a new, empty request.
- **Designer shape, from a generator script.** Hand-writing the graph means keeping node IDs in sync in three places. A script does that reliably, and it's easy to show.
- **Keep the CLI's formatting.** The pulled files go into Git as the CLI writes them, so the next pull doesn't show changes.
- **No guard against submitting twice.** The skill submits once. A guard (read the row, check `mpk_submitted_on`) can be added in B9 if the approval tests need it.

## Gotchas

- **The CLI guide is in the GitHub repo, not the plugin.** The plugin cache has nothing on workflows. `gh api` returned 404 for the repo; plain `curl` against the public API and raw URLs worked.
- **The Microsoft samples have no designer-shape Dataverse node.** The *Update a row* node was built from the generic connector node in `SWComplex` and the connector's own parameter names. The designer accepted it.
- **The scaffold requests activation.** The scaffold's `metadata.yml` has `stateCode: 1 / statusCode: 2`, so a draft deploy switches the flow on, even though the agent itself stays unpublished.
- **`connection list` shows local intent.** A workflow that only exists locally is listed as *published*.
- **A pull can report *up-to-date* and still rewrite files.** Only the formatting changed: BOM, escaped quotes, the final newline.

## Next

B9, the Car Approval workflow, as a standalone workflow (`--agent-type MCSWorkflow`) on the service account's connections. It sets *Waiting for approval* as its first write.
