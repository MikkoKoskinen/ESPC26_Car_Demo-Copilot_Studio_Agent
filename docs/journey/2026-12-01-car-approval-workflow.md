# 2026-12-01 · Car Approval workflow (in progress)

**Goal:** B9 from [`agent-plan.md`](../../Planning/agent-plan.md). A standalone workflow that starts when a request is submitted, asks an approver through Human review, saves the decision and tells the employee in Teams. Written as files and deployed from the CLI, like B8.
**Result so far:** the workflow is deployed as a **draft** with three connection references. Activation is blocked by the environment's Advanced Connector Policy until the Human review connector is allowed (Mikko has allowed it; the change takes time to apply). In the designer, the trigger needed one hand fix. Nothing is committed yet; the session paused here.

## Tools

- **Claude Code** (CLI, Opus) in the repo folder.
- **`msagent` CLI** 0.2.198-beta: `agent create --agent-type MCSWorkflow` (scaffold, and a clone into the scratchpad), `deployment create`, `deployment connection add` and `list`, `agent deploy`.
- **The AgentHosting.Cli repo on GitHub** (public, read with `curl`): `docs/Working with workflows.md` and the standalone workflow fixtures (`SWCliNative`, `SWComplex`, `SWDataverse`).
- **Azure CLI** (`az rest`), read-only: connector definitions (Dataverse, Teams, Advanced approvals) from the Power Apps API, data policies from the BAP API, the workflow record from the Dataverse Web API and the Power Automate API.
- **Microsoft Learn MCP**: Request for information inputs, workflow building blocks, advanced connector policies.

## What happened

1. **Status check first.** Claude compared the build list with the repo and the journey: B1–B8 done and published, B9–B11 open, no formal eval run yet.
2. **Shapes from Microsoft's samples.** The standalone workflow fixtures had a designer-shape **Human review** node (`shared_advancedapprovals`, `RequestForInformation`, an `OpenApiConnectionWebhook`), **If/Else** and **Loop** nodes and variables. The connector's own schema documented the single-select dropdown: a text input with `enum`. No sample had a Dataverse trigger or an until loop.
3. **No loop.** Claude's first design used an until loop for up to three ask-back rounds, as the plan said. Mikko asked why a loop was needed when Human review already waits. It's only needed for repeated questions, so the design became one ask-back round: approver → (if asked) employee → approver decides with Approve or Reject only. That also removed one shape no sample covered.
4. **Branches don't merge.** In the designer samples, nothing follows an If/Else at the top level: each branch is a tree that runs to the end. So each branch ends with its own *Update a row* and Teams message, and a status expression (`if(decision = 'Approve', Approved, Rejected)`) avoids another branch.
5. **Values checked against the environment.** The connector definitions gave `SubscribeWebhookTrigger` and its parameters, `GetItem` with `$expand` for the owner's name and email, `UpdateOnlyRecord`, and Teams `PostMessageToConversation` (Flow bot). The status integers came from the plan.
6. **Scaffold, deployment, connections.** `agent create --agent-type MCSWorkflow --agent-name "Car Approval"` added a second, workflow-only project next to the agent in `Copilot Studio/`. Then a `develop` dev deployment and three references with `deployment connection add`: Dataverse (bound to Mikko's existing connection), Human review and Teams. The Teams connection didn't exist. The CLI created it and waited for a sign-in, but its consent link was hidden behind a `| tail` pipe. Mikko signed in to the connection in Power Apps, and the waiting CLI bound it.
7. **Generator and checker.** As in B8, a Python script writes `workflow.json` (designer shape, stable node IDs) and `metadata.yml`, and a checker validates the graph, mapping, `runAfter` scopes, expression references and connection references. Both are now in `scripts/`.
8. **Deploy.** The first deploy failed locally: the description in `metadata.yml` contained `: ` and wasn't quoted. After the fix, the workflow was created as a draft, but activation failed: *Admin data policy 'Advanced Connector Policy' restricts use of … shared_advancedapprovals.* The tenant's two classic data policies don't cover this environment; the block comes from an **advanced connector policy** (ACP), an allowlist where every connector not listed is blocked. Mikko added Human review to the policy in the admin center.
9. **Designer check.** The draft opened, but every Dataverse step showed *'body/mpk_carrequestid' is no longer available from the current trigger*, and the trigger showed no change type, table or scope. The Logic Apps trigger had all its parameters; the designer's start node expects them somewhere else than the guessed `connector.parameters`. Mikko set the trigger in the designer and re-picked the row ID in one step. After that, all errors were gone, in all steps: the steps were right, the trigger just hadn't loaded.
10. **Can't read the designer's draft yet.** A CLI clone writes only the published version (*"saved in the designer but not published"*), and the draft wasn't in Dataverse or the Power Automate API. Publishing needs the ACP change to apply, so the session stopped there.

## Decisions

- **One ask-back round instead of a loop.** It covers T11, keeps the canvas readable on stage and avoids the until-loop shape no sample had. A second question isn't possible: the second request offers only Approve and Reject.
- **Mikko's account instead of a service account,** for now. It reuses his existing Dataverse connection, and he's also the approver, so he approves his own test requests. The plan's service account stays the target for production.
- **The workflow gets its own references.** The Dataverse reference is new but bound to the existing connection, so the standalone workflow doesn't depend on the agent's components. The CLI named them `new_agent.*`: a standalone workflow project isn't tied to the `mpk` schema. Whether to move the workflow into the `mpk` solution is decided after it runs.
- **Ground truth from the designer instead of a second guess.** After the trigger failed to load, Mikko fixed it in the designer. Claude will read that shape and fix the generator, so the script reproduces it.
- **Don't deploy from the CLI until the designer version is pulled.** A standalone deploy replaces the workflow by ID and would overwrite the fixed draft.

## Gotchas

- **ACP blocks connectors that classic data policies don't show.** The BAP data policy list didn't explain the error; the policy name in the error message did. ACP changes take a while to apply.
- **`deployment connection add` can wait for a sign-in.** When the connector has no connection yet, the CLI prints a consent link and waits up to 8 minutes. Don't pipe its output through `tail`.
- **Quote YAML values that contain `: `** in a hand-written `metadata.yml`; the CLI refuses to read it otherwise.
- **The designer trigger needs its own config shape.** A correct Logic Apps trigger isn't enough: if the start node's config is wrong, the designer shows an empty trigger and flags every reference to its outputs.
- **A CLI clone or pull gets only the published version** of a workflow, not a draft saved in the designer.
- **The deploy's connection preview doesn't list standalone workflows**; check the workflow in Dataverse instead.

## Next

1. When the ACP change has applied: Mikko publishes the workflow in the designer, which also switches it on.
2. `msagent agent pull` the published version into `Copilot Studio/Car Approval/`, compare it with the generated file, and fix the trigger shape in `scripts/gen_car_approval.py`.
3. Test: submit from the agent, then Approve, Reject and Ask a question (T11, T12).
4. Update the plan, technical doc, CHANGELOG and README, and commit.
