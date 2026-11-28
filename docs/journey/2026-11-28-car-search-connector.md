# 2026-11-28 · Car Search connector and tools

**Goal:** build item B5 from [`agent-plan.md`](../../Planning/agent-plan.md), the custom connector from `openapi.yaml`, and the Car Search part of B7: attach the connector to the agent as tools, and make the skill use them.
**Result:** connector *Contoso Car Search* in the solution, with a connection; two `ConnectorTool` YAML files written locally and bound to the connection from the CLI; skill and instructions updated. Deployed to the development draft (not published). The only manual step was creating the connection in Power Platform; the agent itself wasn't changed by hand. Car search works in the agent's test chat. A small Evaluate tab test set, *Car search (T1 T2)*, was added afterwards for the tools.

## Tools

- **Claude Code** (CLI, Opus) in the repo folder, in plan mode first.
- **Power Platform CLI** (`pac` 2.12.2): `solution list`, `connector create`, `connector list`.
- **`msagent` CLI**: `deployment connection connectors`, `add` and `list`, `agent pull`, `agent deploy`.
- **`msagent-assistant` plugin** 1.0.2: the `add-skill` import helper and the `deploy-agent` skill. Its `migrate` command and Architect agent docs held the `ConnectorTool` YAML shape and the connection-binding rules; there's no "add tool" skill.
- Python with PyYAML (installed into a scratch folder only) to convert the YAML to JSON.

## What happened

1. **Plan first.** Claude checked the build list against the repo: B5 was next. Mikko asked to see the steps before anything ran, then to run them one by one.
2. **Connector files in a scratch folder**, never in the repo: `openapi.yaml` with the real hostname, converted to `apiDefinition.swagger.json`, plus an `apiProperties.json` that declares the function key as a `securestring`. The converter asserted Swagger 2.0, both operations and the `x-functions-key` header. A call without a key returned 401, which confirmed the hostname.
3. **`pac connector create`** into the `CompanyCarAssistant` solution.
4. **Connection in Power Platform: the one manual step.** Before the agent can use the connector, a connection has to exist. Mikko added it in the Power Platform connector settings (Power Apps → the connector → new connection with the function key) and tested `SearchCars`. The key is entered there only, never given to the coding agent.
5. **Tool YAML instead of the portal.** Mikko wanted to see the `ConnectorTool` YAML before adding anything in the portal, and pasted the connection's details URL from Power Platform. That was enough: from it Claude took the connector's internal ID and the connection ID. It checked the connector ID with `msagent deployment connection connectors --filter car`. `msagent deployment connection add --connector … --connection-id …` declared the connection reference and bound it (`connection-reference-bound`, `ready: true`). Claude then wrote two tool files with `kind: ConnectorTool`, `authMode: Maker`, the reference, the connector ID and the operation ID.
6. **Skill and instructions.** Steps 6–7 of `SKILL.md` name the tools and the car details to show, and allow only cars the tool returned. When nothing matches, the agent relaxes seats or range, never the cap. The picked car is confirmed with *Get company car*. A new step 9 forbids claiming a save or submit that didn't happen, because Dataverse and Submit for Approval aren't attached yet. One line in the instructions says car options come only from the Search tool. Plan 5.1 and 5.3 were updated to match.
7. **Deploy with `deploy-agent`:** snapshot with hashes, pull (up to date), deploy (`deployment-submitted`, 3 components, 0 unbound connections, not published), then a round-trip pull with no changes. The tools appeared on the agent without any change in the Copilot Studio portal, and Mikko confirmed the search works in the test chat.
8. **A test set for the tools, added afterwards.** The first pass forgot it. Claude wrote `Evaluations/car-search.csv` with four multi-turn conversations and took the expected cars from the mock catalogue in `function_app.py`, so each answer names the cars the filter really returns: three hybrids up to 42 000 EUR and the pick confirmed with *Get company car* (T1), a 55 000 EUR ask searched at 45 000 (T2), no electric 7-seater under the cap, and a 600 km range filter that leaves only one car. `msagent agent eval testset create --from-csv` imported it with 4 conversations (9 turns).

## Decisions

- **`pac` instead of the import wizard**, so the connector step is repeatable from a terminal. `apiProperties.json` is now in `Azure Function/`, and the guide has a step 6b.
- **Tools as YAML, bound by the CLI.** Writing a `ConnectorTool` by hand is only safe with the real connector ID, operation and a bound reference. `connection add` provides the reference, and the IDs came from the environment, not from guessing.
- **`authMode: Maker`.** The connection holds the function key. With `Invoker`, every employee would be asked for the key. The schema has only `Maker` and `Invoker`.
- **No `toolInputs`.** The orchestrator fills all inputs from the conversation, and the skill says how. The round-trip pull returned the files unchanged, so the cloud accepted this.
- **`GetCar` added too**, so the agent can check the pick against the catalogue before saving it.
- **A separate *Car search* test set** instead of extending T1 and T2 in *Car request rules*. The rule cases stay stable while the tools change, and the search cases can be run on their own. Expected answers allow for the save step not being available yet (skill step 9).

## Gotchas

- **`pac connector create` takes JSON only**, plus a separate properties file. YAML has to be converted first.
- **The connector got the `new_` prefix**, not `mpk_`, even though it was created in the solution. It works the same.
- **Re-importing a skill changes its schema name.** `add-skill import --force` generated `…companycarrequest_oIP` in place of the deployed `…_yjB`, which would have created a second skill in the cloud. The description hadn't changed, so the previous `skill.mcs.yml` was restored from a copy before deploying. Re-import only when the description changes.
- **A pull brings the custom connector into the workspace** (`connectors/<name>-<id>/`), because it's in the solution. Its `openapidefinition.json` contains the function hostname, so that file is now git-ignored.
- **Create the connection first.** The CLI binds a connection reference to an existing connection; the connection itself (with the function key) is made in the Power Platform connector settings. After that, its details URL holds both IDs the coding agent needs: `/connections/<connector internal id>/<connection id>/details`.

## Next

The rest of B7: the Dataverse MCP tool limited to 5 tools, and removing Work IQ. Run *Car search (T1 T2)* in the Evaluate tab (it's imported). When the Dataverse tool is attached, add the save step to T1 and T5.
