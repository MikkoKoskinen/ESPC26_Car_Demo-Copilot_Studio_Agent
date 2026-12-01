# 2026-12-01 · Standard connector tools without the portal

**Goal:** a test outside [`agent-plan.md`](../../Planning/agent-plan.md). So far, each new tool needed a portal step: a connection made in the Power Platform UI before the coding agent could bind it. Can the coding agent add a tool on a standard Microsoft connector by itself? Two tries: MSN Weather *Get current weather* (no sign-in) and Azure Queues *Create a new queue (V2)* (access key).
**Result:** both tools added as `ConnectorTool` YAML and deployed to the draft, with no portal step. The only manual part was typing the Azure Queues credential into the CLI. The agent instructions were not changed. After the test, Mikko removed both tools and their connections from the agent in Copilot Studio, and the local files were deleted, so the agent and the repo are back to the car scope. This entry is all that's left of the test.

## Tools

- **Claude Code** (CLI, Opus) in the repo folder.
- **`msagent` CLI** 0.2.198-beta: `deployment connection connectors`, `add`, `update` and `list`, `agent deploy` (without `--publish`), `agent pull`.
- **`msagent-assistant` plugin** 1.0.2: the architect agent's docs gave the `toolInputs` syntax for fixed input values.
- **Microsoft Learn MCP** for the connector reference pages: operation IDs, inputs and auth types.
- **Azure CLI**, read-only: list the storage accounts. Mikko got the access key himself in his own terminal.

## What happened

1. **Read the connector docs, check the environment.** The Learn page gave the operation ID `CurrentWeather` and its two inputs, `Location` and `units`. `connection connectors --filter weather` showed that `shared_msnweather` is available in the environment and not used yet.
2. **MSN Weather connection from the CLI.** `connection add --connector shared_msnweather` declared the reference, then stopped at an interactive "Create a new connection" prompt that got no input in Claude's non-interactive shell. The reference was left unbound. Running `connection update` with `n` piped in created the connection and bound it. MSN Weather needs no sign-in, so there was nothing else to enter.
3. **Weather tool YAML, deploy, pull.** A plain `ConnectorTool` with `authMode: Maker` and `operationId: CurrentWeather`, written by hand like the Car Search tools. Deploy pushed it to the draft, and the round-trip pull said *Already up to date*.
4. **Azure Queues: decisions first.** This connector needs a credential, so Claude asked two questions: the auth type (access key, so the connection is shareable and the tool can use `Maker`, or Entra ID, which can't be shared and needs `Invoker` plus a storage data role for each user) and which storage account to use. Mikko chose the access key and the car demo's own storage account.
5. **Fixed storage account.** V2 operations take the storage account as an input (`storageAccountName`). The agent instructions stay car-only, so the tool sets it with `toolInputs` and a `defaultValue` (the full queue endpoint). The agent only fills in the queue name, and the description gives the naming rules.
6. **The credential step.** `connection add` declared the reference, again unbound. To keep the key out of the conversation, Mikko ran `connection update` himself. The first try used `!` in Claude Code, but that doesn't take interactive input either, and the prompt was skipped the same way. Run in a separate terminal window, the CLI asked for the endpoint and key, created the connection and bound it. `connection list` showed *connected*.
7. **Deploy and pull.** Pushed to the draft. The round-trip pull returned the file unchanged, including the `toolInputs` block.
8. **Removed again.** The tools were only a test, so Mikko deleted them and their connections from the agent in Copilot Studio. Claude deleted the two tool YAML files and the two CLI-generated connection files, and a pull confirmed the local project matched the agent. Neither tool was tried in a conversation.

## The two connectors side by side

| | MSN Weather | Azure Queues |
|---|---|---|
| Connector in the environment | Built in | Built in |
| Connection | The CLI created it on its own | The CLI created it, but only when Mikko ran it in a separate terminal to type the account and key |
| UI needed | None | None, but a person has to enter the credential |
| Tool YAML | Plain `ConnectorTool` | `ConnectorTool` plus `toolInputs` to fix the storage account |

## Decisions

- **No changes to the agent instructions.** The test is about adding tools. The tool descriptions alone tell the orchestrator when to use them.
- **Not in the solution docs.** These tools aren't part of the car scope, so `technical.md` and the changelog don't mention them. This entry is the record.
- **`Maker` for both.** MSN Weather has no user identity to sign in with, and the queue connection holds a shared access key, like the Car Search function key. Entra ID would have meant a sign-in and a storage role for every user.
- **Credentials stay with the person.** The key was never typed into Claude's shell or the chat. Claude prepared the command and the prompt answers, and Mikko ran it.

## Gotchas

- **`connection add` leaves the reference unbound when its prompt gets no input.** It declares the reference and prints the `connection update` command to bind it. For a connector with no sign-in, pipe the answer in (`echo n | msagent.cmd deployment connection update ...`).
- **`!` in Claude Code isn't interactive.** Prompts are skipped there just like in Claude's own shell. Commands that ask for a secret need a separate terminal.
- **`--project` is relative to the shell's current folder.** The first manual run pointed at `Copilot Studio\Copilot Studio` because the shell was already inside `Copilot Studio`.
- **Azure Queues V2 with an access key wants the full queue endpoint** (`https://<account>.queue.core.windows.net/`), both in the connection and in `storageAccountName`, according to the connector docs.


## Next

Back to the plan: B8, the Submit for Approval workflow.
