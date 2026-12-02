# 2026-12-02 · Car Approval live, Teams and Microsoft 365 Copilot channels

**Goal:** finish B9 from [`agent-plan.md`](../../Planning/agent-plan.md) after the [2026-12-01 session](2026-12-01-car-approval-workflow.md) stopped at a draft blocked by a connector policy. Then the channel part of B10.
**Result:** Car Approval is on and works end to end on the Approve path. The repo now holds the version that runs. Mikko declared B9 done for the demo. The agent is published to Teams and Microsoft 365 Copilot and works there. Sharing with the Sales pilot group (the rest of B10) is still open.

## Tools

- **Claude Code** (CLI, Opus) in the repo folder.
- **`msagent` CLI**: `agent show` for the IDs, `agent pull --deployment-name develop --overwrite` for the published workflow, `agent deploy` and `agent deploy --publish` for the channels.
- **`msagent-assistant` plugin**: the `add-channel` skill.
- **Python** (a short script in the scratchpad) to compare the generated and the pulled `workflow.json` as JSON instead of as text.

## What happened

1. **The policy change applied.** Once the Advanced Connector Policy allowed Human review, the workflow could be switched on. Mikko tested it from the agent: request → pick → submit → *Waiting for approval* → approver request in Outlook → Approve with comments → status *Approved* → Teams message from Flow bot.
2. **Review of the plan first.** Before the docs, Claude checked the plan against the repo and listed what's still open for B9, B10 and B11, plus plan-level gaps. The biggest one: the Fleet Coordinator's request list is in scope but has no build item.
3. **Pull.** The first pull refused because of a local edit: the real approver address in place of the placeholder. That address was the only change, so it was saved in the scratchpad and the pull ran with `--overwrite`. The CLI warned that the workflow *"also has a draft … saved in the designer but not published, so only the published version was written."*
4. **The surprise.** A text diff showed 80 changed lines, but all of it was CLI formatting (`'` as `\u0027`, `<` as `\u003C`, BOM, no final newline). Compared as JSON, the only difference was the approver address. **The running workflow is the generated file.** The Dataverse trigger worked as generated; the designer just couldn't show it. Mikko's trigger fix only changed the designer's view and lives in the unpublished designer draft.
5. **Placeholder back.** The address was swapped back to the placeholder in the pulled file, so the real one stays out of the public repo.

| Version | Where | Trigger in the designer | Runs | Approver |
| --- | --- | --- | --- | --- |
| Generated (`gen_car_approval.py`) | Repo, deployed by the CLI | Empty (change type, table, scope missing) | Yes | Placeholder |
| Published (running) | Environment | Empty | Yes, tested on Approve | Real address |
| Designer draft | Environment, unpublished | Set by hand | Not published | Real address |

### Channels

6. **`add-channel` skill.** It checks that the agent is a CLI-authored agent on the Copilot harness (`cliagent-1.0.0`, `CLICopilotRecognizer`), then adds two entries under `configuration.channels` in `settings.mcs.yml`: `MsTeams` and `Microsoft365Copilot`, each with the same `id` and `channelId`. No other file, manifest or component. The skill wants the YAML parsed after the edit; no parser was installed, so Claude put PyYAML in the scratchpad.
7. **Deploy, then publish,** one step at a time with Mikko's go-ahead. The deploy reported `pushed 0` but did send the channels: the CLI's local copy of the cloud agent (`.mcs/botdefinition.json`) listed both. The deploy also moved `channels` to the top of `configuration`. The publish made it live.
8. **Checked by Mikko:** both channels show on the agent's Channels page, and the agent works in Teams.

## Decisions

- **B9 is done for the demo.** The Approve path test is enough for the session. Reject (T12) and Ask a question (T11) are built, and they pass the checker, but they aren't tested, and they're out of the evaluation. The service account is dropped too: the workflow runs on Mikko's connections, with him as the fixed approver. The plan's acceptance criteria record the deviation, and the service account stays the production target.
- **Placeholder in Git, real address in the environment.** The repo is public. The cost: a CLI deploy would push the placeholder.
- **No CLI deploys of Car Approval for now.** A deploy replaces the workflow by ID, which would reset the approver and drop the designer draft. Changes go through the designer → publish → pull.
- **The generator isn't changed.** The plan was to copy the designer's trigger shape into `gen_car_approval.py`, but that shape was never published, so it can't be pulled. The generated trigger works at run time; only its display in the designer is open.
- **The recurrence-trigger fallback is dropped.** The Dataverse trigger works.
- **Channels as YAML, not in the portal.** Two settings entries and a publish are enough; nothing was switched on by hand in Copilot Studio.

## Gotchas

- **Read a pulled workflow as JSON, not as a text diff.** The CLI's escaping makes a no-op pull look like a rewrite of every expression.
- **"Shows empty in the designer" doesn't mean "broken at run time".** The designer appears to read the trigger from its own node config in the graph metadata, while the run uses the Logic Apps definition.
- **A pull refuses when there are local edits** the environment hasn't seen. Save them, pull with `--overwrite`, then put them back.
- **The pulled `metadata.yml` says `stateCode: 0`** although the workflow runs. Don't use that file to tell whether the workflow is on.
- **`msagent deployment channel` is not for this agent.** It manages channels of code agents; a Copilot Studio agent's channels live in `settings.mcs.yml`.
- **`pushed 0` doesn't mean nothing was sent.** The count seems to cover components (tools, skills), not settings. Check `.mcs/botdefinition.json` instead.

## Next

1. B10: share the agent with the Sales pilot group (and admin approval of the Teams app, if the tenant's app policy needs it).
2. B11: run the three test sets, and add T13 once a second user exists.
