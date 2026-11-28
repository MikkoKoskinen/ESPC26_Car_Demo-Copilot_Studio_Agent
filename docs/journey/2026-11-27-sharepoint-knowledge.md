# 2026-11-27 · SharePoint knowledge and first evaluations

**Goal:** attach the *Car Policies* documents to the agent as its knowledge source (part of B7), then turn the test cases that can already run into an Evaluate tab test set (start of B11).
**Result:**
- One SharePoint knowledge source, deployed to the development draft (not published). Policy answers with citations were checked in the test pane.
- The test set *Knowledge and scope (T6 T7 T10 T14)* was created from the CLI. It holds four conversations and hasn't been run yet.

## Tools and skills

| Tool / skill | Used for |
| --- | --- |
| **Claude Code**, plan mode | Read the plan and the agent settings, then wrote a short plan. Mikko approved it and each file edit. |
| `msagent-assistant:add-knowledge` (skill) | The authoring contract for the SharePoint knowledge YAML: file naming, `SharePointKnowledgeSource`, `targetKind`, URL normalization |
| `msagent-assistant:deploy-agent` (skill) | Safe deploy: resolve the agent and deployment, back up local files, pull, compare, then deploy without `--publish` |
| `msagent` CLI | `agent show`, `auth status`, `agent pull`, `agent deploy`; `agent eval testset list`, `create --from-csv`, `show` |
| **Microsoft Learn MCP** (`microsoft_docs_search`) | Found the Evaluate tab CSV format and its limits |
| Python (`zipfile`) | Read the text of the three policy .docx files to write the expected answers |

## What happened

1. **Checked what's needed.** Policy Q&A needs no skill. Two pieces do it: the instructions (answer from knowledge, name the document, damage answers start with the phone number and deadline), which were already in place, and the knowledge source with a good description. The only skill, `company-car-request`, handles car requests.
2. **Wrote the knowledge file** following the `add-knowledge` contract: `SharePointKnowledgeSource`, `targetKind: Folder` (a whole library), and the plan's description. The browser URL's trailing slash was removed.
3. **Web search:** nothing turns it on in the agent definition, so nothing needed changing.
4. **Pull, then deploy.** `deploy-agent` always pulls before a deploy, because a pull can overwrite local files. The authored files were backed up and their hashes checked before and after the pull. The pull was up to date, and the deploy pushed 1 component with `published: false`. A question in the test pane confirmed that answers came from the documents.
5. **Picked the test cases that are valid now.** With only instructions and knowledge, four cases run in full: T6 (home charger), T7 (pool car, out of scope), T10 (damage) and T14 (eligibility). T8 and T9 work only in part until the skill exists. The others need the skill, tools or workflows.
6. **Found the eval capability in the CLI.** The `msagent-assistant` plugin has no skill for evaluations. Running `msagent agent --help` showed an `eval` subgroup. **The CLI can do this: `msagent agent eval testset create --from-csv` builds a test set in the Evaluate tab.** Learn MCP then gave the CSV format it expects: `conversationNumber,question,response`, with up to 20 conversations, 6 questions each, and 1 000 characters per question.
7. **Wrote the expected answers from the source documents**, not from the plan: the 1 500 EUR charger limit, the +358 9 4242 1000 phone number, the 24-hour reporting deadline, and HR confirming eligibility. The CSV is `Evaluations/knowledge-and-scope.csv`.
8. **Created the test set** with `testset create --from-csv` and checked it with `testset show`: 4 conversations, imported correctly, with no portal clicks.

## Decisions

- ***Car Policies* is its own document library**, not a folder in Documents as the plan said. The plan was updated (5.3, 5.6, the architecture table, B7).
- **One knowledge source for all three documents.** The description lists what they cover, so the orchestrator uses the source for policy, charging and damage questions, not for requests.
- **Test sets are CSV files in Git** (`Evaluations/`), so they can be reviewed and rebuilt. More test sets get added as the skill and tools land.
- **The test set isn't run yet.** A run costs Copilot Credits. Test methods (Compare meaning, Keyword match for the phone number) are added in the portal before the first run.

- **Getting ready for a public repo.**
  - `Copilot Studio/.config/agent.config.json` is now git-ignored and untracked, because it holds tenant, environment and user object IDs. A clone registers the agent again with `msagent agent init`.
  - The IDs in `docs/technical.md` are now placeholders, and the deployed function's hostname in the earlier `openapi.yaml` draft is a placeholder too.
  - A root `.gitignore` now also covers `local.settings.json` and Python build output.

## Gotchas

- `add-knowledge` asks for a YAML parser to validate the file. There isn't one on this machine (no PyYAML, no Node `yaml`), so the deploy served as the validation.
- Deploy rewrote the knowledge YAML and dropped the quotes around `componentName` and `description`. The content is unchanged.
- SharePoint knowledge uses each user's own permissions. The author having access doesn't prove that testers have it.
- The Evaluate tab has two CSV formats. The older single-response one uses `Question,Expected response`. Agents on the Microsoft Copilot harness use the conversation format `conversationNumber,question,response`.
- `msagent agent eval run` without `--connection` evaluates unauthenticated. This agent needs a sign-in for SharePoint, so pass a connection or run it from the portal.

## Next

- Add test methods and run the test set; log any failures with their cause.
- B5 connector, B6 skill, then the rest of B7. After that, a test set for T1–T5, T8 and T9.
