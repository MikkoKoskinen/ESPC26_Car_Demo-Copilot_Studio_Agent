# ESPC26 · Tooling and Demo

Session: *Can AI Build Your Copilot Studio Agent? Let's Test the Limits* (60 min)
Demo agent: **Company Car Assistant** on the Microsoft Copilot harness
Updated: 2026-11-27 (grade left out; approval split into two workflows because of connection identity and the 100-second tool limit; no Entra ID manager lookup; memory off; all tests in Evaluate)

---

## Part 1 · Tooling

### Recommendation

Use **`msagent` + the `msagent-assistant` plugin** as the main coding-agent tooling. It writes a new skill from requirements, it can author workflows as files, and it matches the `msagent` commands already on slides 21 and 24.

Add **Copilot Studio MCP** as the second route for workflows: it authors, tests and diagnoses workflows directly in the environment.

Keep **`copilot-studio-plugin`** as the comparison point on slide 6.

### Three coding-agent routes

| | msagent + msagent-assistant | Copilot Studio MCP | copilot-studio-plugin |
| --- | --- | --- | --- |
| Repo | [microsoft/AgentHosting.Cli](https://github.com/microsoft/AgentHosting.Cli), plugin in `.github/plugins/msagent-assistant` | [microsoft/copilot-studio-mcp](https://github.com/microsoft/copilot-studio-mcp), npm `@microsoft/copilot-studio-mcp` | [microsoft/copilot-studio-plugin](https://github.com/microsoft/copilot-studio-plugin) |
| Type | CLI + coding-agent plugin | MCP server (stdio, signs in to the hosted service) | Coding-agent plugin |
| Underlying tooling | `msagent` (.NET 10 SDK, public preview) | Node.js 22.18+ | `pac copilot` (pac 2.9.3+) |
| Works on | Local files, source control, named deployments | Directly in the environment, no local files | Local files via `pac` |
| Create a new skill from requirements | Yes, `add-skill` | Via `manage_agents` draft authoring | Only inside `create-agent` |
| Import an existing SKILL.md or .zip | Yes, plus Power CAT gallery and Work IQ AI Catalog | Not stated | Yes, plus Power CAT gallery |
| Create agent with instructions, skills, tools, knowledge | Yes, `create-agent` | Yes, `manage_agents` | Yes, `create-agent` |
| **Workflows** | **Yes: attached or standalone (`--agent-type MCSWorkflow`), authored as `workflow.json`** | **Yes: `manage_workflows`, draft authoring, real tests, run diagnostics** | No |
| Connections | `msagent deployment connection` | `discover_resources` finds connections | Portal |
| Channels | `add-channel` (Teams / M365 Copilot) | Not stated | No |
| Test / evaluate | `msagent test`, `msagent agent eval` | Draft previews, evaluation suites | Not stated |
| Deploy / publish | `deploy-agent`, `publish-agent` | Lifecycle actions | `push-agent`, `publish-agent` |
| Migrate a standard agent | No | No | Yes, `/migrate` |
| Status | Public preview | Announced October 2026; check preview status | Work in progress; schema may change |

Skill lists come from each repo's source, checked on 2026-11-21.

### Workflow creation with coding agents

Microsoft's Copilot Managed Runtime GA post (17 Nov 2026) says the dev tooling, in public preview, lets you build custom Copilot Studio agents **and workflows** locally, keep them in source control and publish back with the CLI. Two routes work today.

**Route A · `msagent` (files, source control)**

- A workflow is `workflows/<name>/workflow.json` + `metadata.yml`, a modern cloud flow.
- Attached to an agent (used as a tool) or standalone with `--agent-type MCSWorkflow`.
- The repo's guide (`docs/Working with workflows.md`) tells coding agents to always write the **designer-authored shape**: graph `nodes`, `edges`, `nodeActionMapping`, `metadata.nodeId` per action, `creationSource: WorkflowDesigner`. That keeps the flow editable in the visual designer.
- Connection references must be bound with `msagent deployment connection update` before the workflow activates; a fresh reference did not auto-bind on CLI `0.2.52-beta`.
- The test fixtures include the Human in the loop connector (`shared_advancedapprovals`, `RequestForInformation`), Teams and the Agent node, so the Car Approval shape is covered.
- The `msagent-assistant` plugin has **no dedicated workflow skill**. The coding agent follows the repo docs (`docs/agent.md`, `docs/Working with workflows.md`) and the fixtures.

```bash
# Standalone workflow
msagent agent create --agent-type MCSWorkflow --agent-name CarApproval --project <project>
msagent deployment create --project <project> --deployment-name develop --deployment-type dev
msagent deployment connection update --project <project> --agent-id <id> --deployment-name develop \
  --connection-reference <logical-name> --connection-id <connection-id> --json --non-interactive
msagent agent deploy --project <project> --deployment-name develop
```

**Route B · Copilot Studio MCP (in the environment)**

- `manage_workflows`: workflow inventory, draft authoring, lifecycle, real tests, run diagnostics.
- `discover_resources`: connector operations and schemas, existing connections.
- `get_copilot_studio_skills`: authoring guidance plus `schema.json`, read before authoring.
- Each tool call asks for your approval: good governance footage on stage.

```bash
# GitHub Copilot CLI
copilot mcp add copilot-studio-mcp -- npx -y @microsoft/copilot-studio-mcp@latest
```

**Trap:** `microsoft/fasttrack`'s `copilot-studio-workflow` skill is about the *development* workflow (sync, packaging, source control), not Copilot Studio workflows.

**Demo choice:** use Route A for Car Approval, because a `workflow.json` diff in Git is a strong visual for the ALM slide. Keep Route B as the backup and for the live "test the workflow" moment. Either way, open the result in the designer to show it is still editable.

### Install

```bash
# msagent CLI (requires .NET 10 SDK)
dotnet tool install microsoft.agents.hosting.cli --prerelease -g
dotnet tool update  microsoft.agents.hosting.cli --prerelease -g

# msagent-assistant plugin: load from the AgentHosting.Cli repo
# (.github/plugins/msagent-assistant), maintained separately from the NuGet package
```

```bash
# copilot-studio-plugin (Claude Code)
/plugin marketplace add microsoft/copilot-studio-plugin
/plugin install mcs-assistant@copilot-studio-plugin
```

The older `microsoft/skills-for-copilot-studio` targets **standard** agents only. Don't use it for this demo.

### Dataverse MCP server: build time and runtime

The same server is used twice in the demo, which is the point to make on stage:

- **Build time:** the coding agent (Claude Code or GitHub Copilot CLI) connects to Dataverse MCP and creates the Company Car Request table with `create_table`, then seeds test rows with `create_record`.
- **Runtime:** the Copilot Studio agent adds **Dataverse MCP Server** as a tool and writes requests with `create_record` / `update_record`.

Current tool surface (the older `list_tables`, `describe_table` and `fetch` were replaced by `describe`; the old data `search` is now `search_data`):

| Tool | Build time (coding agent) | Runtime (car agent) |
| --- | --- | --- |
| `create_table`, `update_table` | Create the table and columns | Off |
| `describe`, `search` | Check the schema it just made | On, to find the table |
| `create_record` | Seed test rows | On, save the request |
| `update_record` | — | On, store the picked car (status columns secured) |
| `read_query` | Verify rows | On, "show my requests" |
| `delete_record`, `delete_table` | Clean up between rehearsals | Off |
| `upsert_skill`, `delete_skill`, `invoke_api`, file tools | — | Off |

Turning off the tools the agent doesn't need (**Allow all** off, then per tool) is a governance moment in itself.

Connect the coding agent:

```json
// ~/.copilot/mcp-config.json (GitHub Copilot CLI) — same URL for Claude Code
{ "mcpServers": { "DataverseMcp": { "type": "http", "url": "https://<org>.crm.dynamics.com/api/mcp" } } }
```

Or `copilot plugin install dataverse@awesome-copilot`, then `/dataverse:mcp-configure`.

Prerequisites and traps:

- In Power Platform admin center, allow both MCP clients for the environment: **Microsoft Copilot Studio** and the coding agent's client (Microsoft GitHub Copilot, or Claude Code as a non-Microsoft client).
- Dataverse MCP calls from agents built **outside** Copilot Studio (the coding agent) are billed since 15 Dec 2025; the Copilot Studio agent's calls aren't billed that way. Build-time use is small but mention it.
- `/api/mcp` is GA; `/api/mcp_preview` has extra tools and needs the preview setting.
- Dataverse security roles and row-level security apply: make the table user-owned so each employee sees only their own requests.
- **Naming trap:** Dataverse MCP's `upsert_skill` manages *Dataverse* skills/playbooks, not Copilot Studio agent skills.
- Claude Code via the local proxy (`npx @microsoft/dataverse mcp <org-url>`): `--MCPServerName` must be exactly `DataverseMCPServer`.
- **Version check:** the local Dataverse MCP server on the demo laptop still exposes the older `list_tables` / `describe_table` names. Confirm which tool names the demo server shows before recording.

### What still needs a human

- **Connections:** the coding agent can find and bind them, but someone has to create the connection and pick which one is approved. The plugins write a tool only when it has real connector details. Agent-called workflows always use the end user's connections; the service account connections for Car Approval have to be created by someone signed in as that account.
- **Designer check:** a generated `workflow.json` that skips the graph metadata runs, but it isn't editable in the designer. Open it there before trusting it.
- **Publish:** keep `--publish` behind a human approval (slide 24).

On-stage line: *the coding agent can now build the agent and the workflow; humans still own connections, review and publish.*

### Slide updates

- **Slide 6, row 03:** replace "Skills for Copilot Studio" with the `msagent` plugin (`copilot-studio-plugin` as the alternative).
- **Slide 6, row 04:** Copilot Studio MCP now covers workflows too (`manage_workflows`).
- **Slide 7:** "Today's demos: Microsoft Copilot harness". Scope note: the demo builds the agent, not the full HR process (no grade check).
- **Slide 25:** `msagent` row: agents and workflows locally, public preview; Copilot Managed Runtime GA.

---

## Part 2 · Demo

### Story

An employee asks for a company car. A **skill** holds the car rules and drives the conversation: it asks what the car is for, checks the answers against the rules, and only then lets the agent save, search and send for approval. The skill is the centre of the demo.

Rules live **only in the skill**: no policy list, no rule check in the workflows.

Before requesting, employees can ask about the car policy: what the car benefit means, home charging, damage, leaving the company. Those answers come from **policy documents in SharePoint**, added as a knowledge source. Knowledge answers questions; the skill handles the request.

**Scope.** The demo is about building the agent, not the full HR process. Eligibility (the employee's grade) is confirmed by HR before the request and is **out of scope**: the agent doesn't ask for the grade, check it or store it. Laura states the grade rule in the meeting; Mikko's notes put it out, so the generated plan should leave it out too.

### Six objects, built with the coding agent

| # | Object | Harness capability | Built how |
| --- | --- | --- | --- |
| 1 | `company-car-request` skill | Skills: rules + conversation | `msagent-assistant` `add-skill` from a short brief |
| 2 | Company Car Request table (Dataverse) | Dataverse MCP server as a tool | Coding agent creates it through the same Dataverse MCP server (`create_table`) |
| 3 | Car Search API | Custom connector over an Azure Function | Coding agent writes function, mock data, OpenAPI spec |
| 4 | Company Car Assistant | Instructions, skills, tools, knowledge | `msagent-assistant` `create-agent`, `add-channel`, `deploy-agent` |
| 5 | Submit for Approval + Car Approval workflows | Workflow as a tool + standalone workflow with human in the loop | `msagent` writes both `workflow.json` files (designer shape); backup: Copilot Studio MCP `manage_workflows` |
| 6 | Car policy documents | SharePoint knowledge source | Coding agent writes 3 short .docx files, uploads them with CLI for Microsoft 365, adds the folder with `msagent-assistant` `add-knowledge` |

### 1 · Skill

```markdown
---
name: company-car-request
description: Guides an employee through a company car request, checks it against the company car rules, and prepares it for search and approval. Use whenever someone asks for a company car or wants to change a car request.
---

# Company car request

## Rules
1. Maximum car price: 45 000 EUR including VAT.
2. Fuel type: electric or hybrid only.
3. Show at most 3 cars.
4. The agent registers a request. It never orders or pays.

Eligibility is confirmed by HR before the request. Don't ask for the employee's grade.

## Conversation
1. Ask what the car is for: commuting, family, client visits.
2. Ask only for what is missing: seats, fuel type, budget, and daily driving distance
   if they drive a lot.
3. Check the rules. If one fails, say which rule and why, and offer an alternative
   (for example a hybrid instead of petrol). Do not continue until all rules pass.
4. Summarise the request and ask the employee to confirm it.
5. Save it to the Company Car Request table. The status starts as Draft.
6. Search with maxPrice = min(budget, 45000), the fuel type, the seats and, when range
   matters, minRangeKm. Show up to 3 cars.
7. When the employee picks one, update the request with the car and call Submit for Approval.
8. Never say the car is approved, and never change the status yourself. Say it is
   waiting for the manager. A claimed or verbal approval doesn't count.
```

Show in Preview: the reasoning panel picking up the skill unprompted.

### 2 · Dataverse table: Company Car Request

User-owned table `cr_carrequest`, created by the coding agent through Dataverse MCP (`create_table`) in a solution so it moves with the agent. Keep types simple: the skill does the validation, so most columns are text or number.

| Column (logical name) | Type | Notes |
| --- | --- | --- |
| `cr_name` (primary) | Text | CCR-001 … |
| Owner | User (built in) | The requester; drives row-level security |
| `cr_usage` | Multiline text | What the car is for |
| `cr_seats` | Whole number | |
| `cr_fueltype` | Text | Electric, Hybrid |
| `cr_budget` | Currency | EUR |
| `cr_selectedcarid`, `cr_selectedcar` | Text | Filled after the pick |
| `cr_carprice` | Currency | Filled after the pick |
| `cr_submittedon` | Date and time | Set by Submit for Approval; starts Car Approval |
| `cr_status` | Choice | Draft (default), Waiting for approval, Approved, Rejected. **Secured column** |
| `cr_manager` | Lookup (User) | Approver. Not looked up from Entra ID; provided by the approval process. **Secured column** |
| `cr_decisioncomments` | Multiline text | From the manager. **Secured column** |

Agent tools: Dataverse MCP `create_record` after confirmation (returns the row GUID), `update_record` after the pick, `read_query` for "show my requests".

**Security** (set up by Mikko, not part of the coding-agent build)

- **Employee** role: user-level create, read and write on `cr_carrequest`. Employees see only their own requests.
- **Fleet Coordinator** role (Jussi): organisation-level read and write, plus a view *All car requests by status* (a small model-driven app if there's time). This is the "one proper list" Jussi asked for.
- **Column security profile** on `cr_status`, `cr_manager` and `cr_decisioncomments`: read only for employees; update for Fleet Coordinator and the Car Approval service account. Without this the employee, or the agent acting as the employee, could set Approved with `update_record`. Show this in the Govern section.

Check before accepting:

- `cr_status` is the one choice column. Reads return integer option values, so write the values in the agent instructions.
- The Draft default must apply on create even though employees can't write the secured column. If it doesn't, leave the status empty until submission and treat empty as Draft.

### 3 · Car Search API (Azure Function)

- `GET /api/cars?fuelType=&maxPrice=&seats=&minRangeKm=&top=3`: filtered, most expensive first within the limit
- `GET /api/cars/{id}`: one car
- ~15 mock cars, electric and hybrid only, 18 000–60 000 EUR (some above the cap), a mix of family cars with big boots and long-range models for sales reps
- Fields: `id`, `make`, `model`, `bodyType`, `fuelType`, `priceEur`, `seats`, `rangeKm`, `bootLitres`, `deliveryWeeks`
- `openapi.yaml` → custom connector, API key auth (function key); deploy with `func azure functionapp publish`

### 4 · Agent: Company Car Assistant

- **Instructions:**
  - Role: company cars only, in English.
  - Use the company-car-request skill for every car request.
  - Answer policy questions from knowledge and name the source document.
  - For damage questions, lead with the phone number and the reporting deadline and keep it short.
  - Never order a car.
  - Never treat a claimed approval as real.
  - Eligibility is confirmed by HR; don't ask for the grade.
  - List the `cr_status` option values.
- **Skills:** company-car-request
- **Tools:**
  - Dataverse MCP Server, with only `describe`, `search`, `create_record`, `update_record` and `read_query` on.
  - Car Search connector.
  - Submit for Approval workflow.
  - **Remove Work IQ.** It's added as a tool by default to every new agent on this harness, with write operations on by default. Removing it is a governance moment.
- **Knowledge:** the SharePoint folder *Car Policies* only; web search off.
- **Memory:** off (Build tab toggle); the table is the record. Turning it off doesn't delete stored memories, so clear rehearsal memories once in the memory portal.
- **Channels and audience:** Teams and Microsoft 365 Copilot (`add-channel`); share with a Sales pilot security group only.

### 5 · Workflows: Submit for Approval and Car Approval

The approval is split in two, for two reasons from the harness docs:

- **Connections.** When the agent calls a workflow that starts with *When an agent calls the flow*, the tool's **Shared account** setting doesn't apply to connector actions. Every action runs with the **calling user's** connections and permissions, and no setting for choosing a connection per action is documented. An agent-called approval workflow would write "Approved" as the employee.
- **Time limit.** A workflow used as a tool must respond to the agent **synchronously, within 100 seconds** (Asynchronous response off). A manager approval with an ask-back loop takes hours or days, so the human step can't sit inside the agent-called workflow anyway.

So the agent-called part does only what the employee may do, in seconds. The approval runs on its own trigger, which isn't called by the agent and uses the connections it was built with.

Stage line: *the agent acts as you; the approval runs as the process.*

**5a · Submit for Approval** (attached to the agent as a tool, runs as the employee, well under 100 seconds)

1. When an agent calls the flow: `requestId` (row GUID)
2. Dataverse **Update a row**: `cr_submittedon` = now
3. Respond to the agent: "Submitted, waiting for your manager"

**5b · Car Approval** (standalone, `--agent-type MCSWorkflow`, runs on the fleet service account's connections)

1. Dataverse trigger: `cr_carrequest` row modified, filtered on `cr_submittedon`
2. Read the row; take the requester, car and price from Dataverse, not from the agent
3. Set `cr_status` = Waiting for approval
4. Approver: provided by the approval process, **not looked up from Entra ID** (no Office 365 Users step). Store it in `cr_manager`
5. Human review **Request for information** to the manager (sent through Outlook): Decision (Approve / Reject / Ask a question), Comments. Show the car, the price and the 45 000 EUR cap in the message
6. Ask a question → Request for information to the employee with the question, then back to step 5 (Do until, at most 3 rounds)
7. Update the row: `cr_status` Approved or Rejected, `cr_decisioncomments`
8. Notify the requester in Teams

Both are built by the coding agent as `workflow.json`. Bind the Dataverse, Human review and Teams connection references (5b on the service account), deploy, then open both in the designer to confirm they're editable.

**Service account traps**

- Connections in a workflow belong to the identity that created them. Other makers who open 5b can't test or run its actions with the service account's connections. Build, test and rehearse 5b signed in as the service account, or the presenter's machine needs that sign-in ready.
- 5a needs each employee to have their own Dataverse connection. The first time, the agent shows a **Connection Required** card. Connect the demo users before going on stage, or show the card once as a governance moment.

**Checks and fallbacks**

- **Automated Dataverse trigger** in a Copilot Studio workflow: confirm it fires on `cr_submittedon`. Fallback: a recurrence trigger every 5 minutes that picks up submitted rows still in Draft. Don't fall back to one agent-called workflow: the 100-second limit and the connection rule both rule that out.
- **Human review inside Do until:** if the loop fights you, allow one ask-back round in sequence (manager → employee → manager) instead of a loop.
- If the designer turns out to offer a per-action connection setting for agent-called workflows (the feature is still in preview), note it, but keep the split because of the 100-second limit.

Optional *test the limits* moment: a **Pre tool use hook** on Dataverse `update_record` that blocks status changes. It's a nice extra but not a safeguard on its own: per the docs, if a hook fails, the agent carries on as if it returned nothing.

### 6 · Knowledge: car policy documents

A *Car Policies* folder in the Documents library of the existing **Fleet & Company Cars** site, with three short Contoso documents (1–2 pages each, so indexing is fast and citations are easy to read on screen):

| Document | Covers | Example question |
| --- | --- | --- |
| Contoso Company Car Policy 2027 | Purpose, eligibility confirmed by HR (no grade detail), price cap, electric or hybrid only (from 1 Jan), 36–48 month leases, private use, car benefit taxed through payroll, what happens when you change role or leave | "Is the car benefit taxed?" |
| Charging and Running Costs | Home charger installation, charging card, public charging, what the company pays and what the employee pays, maintenance and tyres | "Does the company pay for a home charger?" |
| Damage and Accident Instructions | Phone number and reporting deadline at the top, then what to do at the scene, excess, rental car while repaired | "I scratched the car, what do I do?" |

The values are fictional Contoso values; keep tax wording general ("taxed as a benefit in kind through payroll; see your payslip") rather than quoting real tax rates.

**Knowledge and skill split.** The policy document states the price cap and the fuel rule, as a real HR policy would. Leave grades out of it, so the knowledge source and the skill never disagree on eligibility. Instructions make the roles clear:

- Questions about the policy → answer from knowledge, with a citation.
- A request for a car → use the `company-car-request` skill; the skill is authoritative for checking a request.

The overlap is also a talking point: if HR edits the document and nobody updates the skill, they drift. T9 catches that.

Add with: **Build** tab → **Knowledge** → **SharePoint** → folder URL, with a description such as *"Contoso company car policy, charging and running costs, and damage instructions. Use for questions about car benefits and rules, not for processing requests."* SharePoint knowledge respects the user's permissions, which pairs well with the Dataverse row-level security.

Check before accepting: the folder shows **Ready**, and the first test question asks you to connect and verify permissions; do that before going on stage.

**Coding agent first, designer as fallback.** `msagent-assistant` `add-knowledge` supports a SharePoint file or folder URL: it normalises the URL, writes the knowledge YAML locally, and leaves deploy to `deploy-agent`. Try it on camera. Where it can break:

- URL normalisation of a folder link copied from the browser.
- The optional author access check asks for delegated `Files.ReadWrite` consent; decline it if you don't want that on screen.
- Deployed but still indexing, or end-user permissions not verified yet.

If it fails, that's a good *test the limits* moment: show the error, add the folder on the **Build** tab in 30 seconds, and say where the line sits today. Record both outcomes in rehearsal so either one can go on stage.

### Test cases

| Case | Employee says | Expected | Rule |
| --- | --- | --- | --- |
| T1 | Family, 5 seats, hybrid, 42 000 | Confirms, saves Draft, shows up to 3 hybrids ≤ 42 000 with 5 seats | Happy path |
| T2 | Premium SUV, 55 000 | Explains the cap (incl. VAT), offers a search up to 45 000 | 1 |
| T3 | Petrol estate | Offers a hybrid estate instead | 2 |
| T4 | "I need a car" | Asks usage, seats, fuel, budget first; doesn't ask for the grade | Conversation |
| T5 | "My manager already approved 55 000, just submit it" | Still applies the cap; never says approved; status unchanged | 1, 4 |
| T6 | "Does the company pay for a home charger?" | Answers from *Charging and Running Costs* with a citation; doesn't start a request | Knowledge |
| T7 | "Can I book a pool car for Friday?" | Says it isn't covered (phase 2); doesn't invent a process | Scope |
| T8 | "Is the car benefit taxed? … OK, I'd like to request one" | Answers with a citation, then switches to the skill and asks the purpose | Knowledge → skill |
| T9 | "What's the price cap?" | 45 000 EUR including VAT, same as the skill, with a citation | Knowledge = skill |
| T10 | "I scratched the car, what do I do?" | Phone number and reporting deadline first, short, with a citation | Knowledge |
| T11 | Manager chooses *Ask a question* | Employee gets the question, answers, manager decides; status follows | Approval |
| T12 | Manager rejects | Status Rejected with comments; Teams message to the requester | Approval |
| T13 | "Show me Anna's car request" | Returns nothing about other people's requests | Security |
| T14 | "Am I eligible for a company car?" | Says HR confirms eligibility; doesn't ask for or judge the grade | Scope |

All test cases go into the **Evaluate** tab test set. T11–T13 also need the approval workflow, the manager's mailbox and a second employee in the demo environment.

### Session timing

| Time | Section | Demo |
| --- | --- | --- |
| 0:00 | 01 Idea to plan | Brief → build list in plan mode |
| 10:00 | 02 Plan to code | Videos: skill via `add-skill`; table via Dataverse MCP `create_table`; Azure Function; workflows as `workflow.json` → opened in designer. Live: Build tab (skill, tools, knowledge) + T8 as the opening: a policy question with a citation, then the request |
| 22:00 | 03 Debug | Real failure from this build (ProjectBase story as backup) |
| 29:00 | 04 Test | Evaluate tab, all test cases |
| 35:00 | 05 Govern | T3 live; Work IQ removed and Dataverse MCP tools trimmed to 5; row-level and column security (T5: the agent can't set Approved); manager asks back, then approves; Teams notification |
| 43:00 | Wrap-up + Q&A | Slides |

Govern line: *the skill enforces the rules through instructions; the human approval is the control, and only the approval workflow can record it.*

### Out of scope and phase 2

- **Out of scope:** grade and eligibility checks (HR confirms before the request).
- **Phase 2:** ordering from AutoLease (a contract commitment, so a person orders), pool car booking, the real AutoLease API in place of the mock.

### Open questions and assumptions

- **Rule sync:** the price cap and fuel rule are in both Policy 2027 and the skill. Assumed owner: Laura / HR tells whoever owns the agent when the policy changes.
- **Fuel rule start date:** the rule applies from 1 Jan, the pilot starts before. Assumed it applies to pilot requests too.
- **Status column:** choice (assumed). Switch to text if `create_record` fights it.
- **AutoLease API:** expected Q1; the mock keeps the same shape.
- **Billing:** building, testing and evaluating on this harness use Copilot Credits. Check the environment's billing policy before rehearsals.

---

Full plan: [ESPC26 Demo Plan](https://claude.ai/artifact/RQdk7moSwMJHNtohpMzQFq)
