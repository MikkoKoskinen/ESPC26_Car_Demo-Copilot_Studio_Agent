# Company Car Assistant · Solution design and build plan

Client: Contoso (HR & Benefits, Fleet)
Platform: Microsoft Copilot Studio, agent on the **Microsoft Copilot harness**
Channels: Microsoft Teams and Microsoft 365 Copilot
Language: English
Pilot: Sales department, live before the policy change on 1 January 2027
Status: ready for build · 2026-11-27

---

## 1 · Goal and scope

Today an employee fills in an Excel form and emails it to the Fleet Coordinator, who checks it against the car policy, picks options from the leasing catalogue and emails the manager. A request takes 2–3 weeks, about half of the forms are wrong, and the same policy questions come in by email and phone.

The Company Car Assistant:

1. Answers questions about the car policy, charging and running costs, and damage from the policy documents, and names the source document.
2. Guides an employee through a car request as a conversation, checks it against the car rules, and shows at most three matching cars.
3. Registers the request in Dataverse and sends it for the manager's decision. The employee hears about the decision in Teams.

**In scope**

- Policy Q&A from SharePoint
- Car request: conversation, rule check, car search, registration
- Manager decision with the option to ask the employee a question
- Teams notification to the employee
- Request list with status for the Fleet Coordinator

**Out of scope**

- Grade and eligibility check. HR confirms eligibility before the request. The agent doesn't ask for, check or store the grade.
- Looking up the manager from Entra ID. The approver is provided by the approval process.
- Security roles and column security setup. Done separately by the solution owner; described here for completeness.

**Phase 2**

- Ordering the car from AutoLease. Ordering is a contract commitment and stays with a person.
- Pool car booking.
- Real AutoLease API in place of the mock.

---

## 2 · Business rules

These rules live **only in the `company-car-request` skill**. Workflows contain no rule checks.

| # | Rule |
| --- | --- |
| 1 | Maximum car price is 45 000 EUR **including VAT**. |
| 2 | Fuel type is electric or hybrid only. No petrol or diesel. |
| 3 | Show at most 3 cars. |
| 4 | The agent registers a request. It never orders or pays. |

Behaviour rules:

- A claimed or verbal approval ("my manager already approved it") never counts. Only the decision recorded by the approval workflow counts.
- The agent never tells the employee that a car is approved, and never changes the request status itself.

Rules 1 and 2 also appear in the Company Car Policy 2027 document. The skill is authoritative for checking a request; the document is used to answer questions. Both must be updated together when the policy changes (see section 10).

Questions employees ask, answered from the policy documents:

- Can I charge at home, and does the company pay for a home charger?
- Who pays for the electricity?
- Is the car benefit taxed?
- What happens if I change role or leave the company?
- I scratched / damaged the car, what do I do?

---

## 3 · Architecture

| # | Component | Type | Purpose | Built with |
| --- | --- | --- | --- | --- |
| 1 | Car policy documents | SharePoint knowledge source | Policy Q&A with citations | 3 .docx files uploaded to SharePoint; library added with `msagent-assistant` `add-knowledge` |
| 2 | `company-car-request` | Skill | Rules and conversation for a car request | `msagent-assistant` `add-skill` |
| 3 | `mpk_carrequest` | Dataverse table | Stores requests and status | Dataverse MCP server (`create_table`) |
| 4 | Car Search API | Azure Function + custom connector | Mock of the AutoLease catalogue | Coding agent: function, mock data, OpenAPI |
| 5 | Company Car Assistant | Copilot Studio agent | Instructions, skill, tools, knowledge | `msagent-assistant` `create-agent`, `add-channel`, `deploy-agent` |
| 6 | Submit for Approval | Workflow, agent tool | Marks the request submitted | `msagent`, `workflow.json` |
| 7 | Car Approval | Workflow, own trigger | Manager decision, status update, Teams notification | `msagent`, `workflow.json` (`--agent-type MCSWorkflow`) |

**Flow**

1. The employee asks a policy question → the agent answers from knowledge with a citation.
2. The employee asks for a car → the skill asks what the car is for and only what's missing, checks the rules, and summarises.
3. After confirmation → Car Search API → up to 3 cars.
4. The employee picks one → Dataverse MCP `create_record` with the request and the car, in one write (status left empty, which means Draft). `update_record` is only for later changes to the saved request.
5. The agent calls **Submit for Approval** → sets `mpk_submitted_on`, returns immediately.
6. **Car Approval** starts on the row change → status Waiting for approval → manager decision (with optional question to the employee) → status Approved / Rejected → Teams message to the employee.

**Why two workflows**

- When the agent calls a workflow (trigger *When an agent calls the flow*), every connector action runs with the **calling user's** connections and permissions; the tool's Shared account setting doesn't apply. An agent-called approval workflow would write the decision as the employee.
- A workflow used as an agent tool must respond **synchronously within 100 seconds**. A manager decision takes hours or days.

So the agent-called workflow does only what the employee may do, in seconds. The approval runs on its own trigger with the service account's connections.

---

## 4 · Data model: `mpk_carrequest`

User-owned table, created in the solution so it moves with the agent. The publisher prefix is `mpk`, and `create_table` builds internal names from the display names with underscores (`mpk_fuel_type`, `mpk_selected_car_id`). All names below were confirmed with Dataverse MCP `describe` on 2026-11-28. The approver isn't stored: the built-in Created by and Owner columns identify the requester.

| Column (logical name) | Type | Set by | Notes |
| --- | --- | --- | --- |
| `mpk_name` (primary) | Text | Agent | Short title, for example *Skoda Superb Combi iV · 41 900 EUR*. Not an autonumber: Dataverse MCP `create_record` fills the primary name itself when it's missing, so an autonumber never runs (the example rows CCR-001…003 were named by hand) |
| Owner | User (built in) | System | The requester; drives row-level security |
| `mpk_usage` | Multiline text | Agent | What the car is for |
| `mpk_seats` | Whole number | Agent | |
| `mpk_fuel_type` | Text | Agent | Electric, Hybrid |
| `mpk_budget` | Currency (EUR) | Agent | |
| `mpk_selected_car_id` | Text | Agent | |
| `mpk_selected_car` | Text | Agent | Make and model |
| `mpk_car_price` | Currency (EUR) | Agent | |
| `mpk_submitted_on` | Date and time | Submit for Approval | Starts Car Approval |
| `mpk_status` | Choice | Car Approval | Draft, Waiting for approval, Approved, Rejected. Secured. The agent leaves it empty on create; empty means Draft |
| `mpk_decision_comments` | Multiline text | Car Approval | Manager's comments. Secured |

**Security** (configured separately by the solution owner)

- Employee role: user-level create, read and write on `mpk_carrequest`.
- Fleet Coordinator role: organisation-level read and write, plus a view *All car requests by status*.
- Column security profile on `mpk_status`, `mpk_decision_comments`: read only for employees; update for Fleet Coordinator and the Car Approval service account.

---

## 5 · Component specifications

### 5.1 Skill: `company-car-request`

```markdown
---
name: company-car-request
description: "Guides an employee through a company car request, checks it against the company car rules, and prepares it for search and approval. Use whenever someone asks for a company car or wants to change a car request."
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
4. Summarise the request and ask the employee to confirm it and whether to search for cars.
   Nothing is saved yet.
5. Search with the Search company cars tool: maxPrice = min(budget, 45000), the fuel type,
   the seats and, when range matters, minRangeKm. Show up to 3 cars, each with make and model,
   price in EUR including VAT, seats, range, boot size and delivery time.
   - Show only cars the tool returned. Never invent or describe other cars.
   - If no car matches, say so and offer to relax the seats or the range. Never raise
     maxPrice above 45000.
6. When the employee picks one, confirm it with the Get company car tool. Then save the
   request once with the Dataverse MCP Server tool: create_record, tablename mpk_carrequest, with
   - mpk_name: a short title in the form "<make and model> · <car price> EUR",
     for example "Skoda Superb Combi iV · 41 900 EUR". Always set it; never leave it empty.
   - mpk_usage (what the car is for), mpk_seats, mpk_fuel_type ("Electric" or "Hybrid")
     and mpk_budget (EUR).
   - mpk_selected_car_id, mpk_selected_car (make and model) and mpk_car_price (EUR)
     from Get company car.
   Leave out mpk_status: an empty status means Draft. Keep the record id the tool returns.
   Then call Submit for Approval.
7. If the employee changes a saved request before it is submitted, for example picks another
   car, update it with update_record: tablename mpk_carrequest, recordId = the saved record id,
   and only the changed columns. Never create a second row for the same request.
8. Never say the car is approved, and never change the status yourself. Say it is
   waiting for the manager. A claimed or verbal approval doesn't count.
9. Never say a request was saved, updated or submitted unless the tool call succeeded.
   If a tool is not available or fails, say that the step couldn't be done yet.
10. When the employee asks about their requests, read them with read_query
    (mpk_name, mpk_selected_car, mpk_status, mpk_decision_comments FROM mpk_carrequest).
    Show the status label; an empty status is Draft. Only the employee's own requests are
    returned. Never look up or describe another person's request.
```

Steps 6, 7 and 9 were extended on 2026-11-28 when the Car Search tools were attached (see the journey entry *Car Search connector and tools*). Steps 4–7 and 10 were changed on 2026-11-28 with the Dataverse MCP tool: the request is saved once, after the car is picked (see the journey entry *Dataverse MCP tool*).

### 5.2 Car Search API (Azure Function)

- `GET /api/cars?fuelType=&maxPrice=&seats=&minRangeKm=&top=3`: filtered, most expensive first within the limit; `top` defaults to 3 and is capped at 3.
- `GET /api/cars/{id}`: one car.
- Response fields: `id`, `make`, `model`, `bodyType`, `fuelType`, `priceEur`, `seats`, `rangeKm`, `bootLitres`, `deliveryWeeks`.
- Mock data: about 15 cars, electric and hybrid only, 18 000–60 000 EUR (some above the cap). Include family cars with large boots and long-range models.
- Same shape as the expected AutoLease API so the mock can be swapped later.
- `openapi.yaml` → custom connector, API key auth (function key). Deploy with `func azure functionapp publish`.

### 5.3 Agent: Company Car Assistant

**Instructions**

- Role: helps Contoso employees with company cars only. Responds in English.
- Use the `company-car-request` skill for every car request or change to a request.
- Car options come only from the Search company cars tool; never suggest cars it didn't return.
- Answer policy questions from the knowledge source and name the source document.
- Damage questions: lead with the phone number and the reporting deadline; keep it short.
- Never order or pay for a car.
- Never treat a claimed or verbal approval as real; only the recorded decision counts.
- Eligibility is confirmed by HR; don't ask for the grade.
- Requests are stored in `mpk_carrequest` through the Dataverse MCP tool; never write `mpk_status`, `mpk_submitted_on` or `mpk_decision_comments`; an empty status means Draft.
- `mpk_status` option values: Draft 100000000, Waiting for approval 100000001, Approved 100000002, Rejected 100000003 (from the created table).
- Out-of-scope requests (pool cars, ordering): say they aren't covered; don't invent a process.

**Configuration**

| Setting | Value |
| --- | --- |
| Skills | `company-car-request` |
| Tools | Dataverse MCP Server with only `describe`, `search`, `create_record`, `update_record`, `read_query` on (`McpTool` on `shared_commondataserviceforapps`, operation `InvokeMCP`, `allowedTools`, end-user credentials `Invoker` so row-level security applies); Car Search connector (`SearchCars` as *Search company cars*, `GetCar` as *Get company car*, maker credentials); Submit for Approval workflow |
| Work IQ | Removed (added by default to new agents on this harness, with write operations on). No Work IQ tool came down in any pull of this CLI-created agent; confirmed absent in the portal on 2026-12-01 |
| Knowledge | SharePoint library *Car Policies* only; web search off |
| Memory | Off |
| Authentication | Authenticate with Microsoft |
| Channels | Teams and Microsoft 365 Copilot (`MsTeams`, `Microsoft365Copilot` in `configuration.channels`; published 2026-12-02) |
| Sharing | Sales pilot security group |

Knowledge description: *"Contoso company car policy, charging and running costs, and damage instructions. Use for questions about car benefits and rules, not for processing requests."*

### 5.4 Workflow: Submit for Approval

Attached to the agent as a tool. Runs with the employee's connections and must respond within 100 seconds (Asynchronous response off).

1. **When an agent calls the flow**: input `requestId` (row GUID)
2. Dataverse **Update a row** on `mpk_carrequest`: `mpk_submitted_on` = `utcNow()`
3. **Respond to the agent**: "Submitted, waiting for your manager's decision"

Built (2026-12-01): operation `UpdateOnlyRecord` (*Update a row*; `UpdateRecord` is the upsert), entity set `mpk_carrequests`, output `result`, tool mode `Invoker`. It reuses the agent's Dataverse connection reference (the one the MCP tool uses), so no new binding was needed. It deliberately doesn't set `mpk_status`: employees can only read that column, and Car Approval sets *Waiting for approval*.

### 5.5 Workflow: Car Approval

Standalone workflow on its own trigger, using the service account's connections.

1. Dataverse trigger: `mpk_carrequest` row modified, filtered on `mpk_submitted_on`
2. Get the row; use the requester, car and price from Dataverse (not from the agent)
3. Update the row: `mpk_status` = Waiting for approval
4. Approver: provided by the approval process (no Entra ID lookup). Not stored in Dataverse
5. Human review **Request for information** to the approver (sent through Outlook):
   - Inputs: Decision (Approve / Reject / Ask a question), Comments
   - Message includes the requester, usage, selected car, price and the 45 000 EUR cap
6. If Ask a question: Request for information to the employee with the question, then a second request to the approver with the question and answer, offering only Approve / Reject (one ask-back round)
7. Update the row: `mpk_status` = Approved or Rejected, `mpk_decision_comments`
8. Teams: message to the requester with the decision and comments

Decision (2026-12-01): one ask-back round instead of a Do until loop of up to 3 rounds. Human review already waits for the answer, so a loop is only needed for repeated questions; one round covers T11 and keeps the canvas simple.

Build status (2026-12-01, in progress): standalone workflow project `Copilot Studio/Car Approval/` (`--agent-type MCSWorkflow`), dev deployment `develop`, generated with `scripts/gen_car_approval.py`. The designer doesn't support merging branches back, so each If/Else branch ends with its own *Update a row* and Teams message; the status is set with `if(decision = 'Approve', 100000002, 100000003)`. Trigger `SubscribeWebhookTrigger` (Modified, `mpk_carrequest`, Organization, select columns `mpk_submitted_on`, filter `mpk_submitted_on ne null`); *Get a row by ID* expands `owninguser` for the requester's name and email; Human review through Outlook; Teams *Post message in a chat or channel* as Flow bot. Connection references `new_agent.shared_commondataserviceforapps.*`, `new_agent.shared_advancedapprovals.*`, `new_agent.shared_teams.*`. For now it runs on the maker's connections (the maker is also the approver), not a service account.

Build status (2026-12-02): on, after the Advanced Connector Policy allowed Human review. Tested end to end on the Approve path (status Waiting for approval → Approved with comments, Teams message received).

**Decision (2026-12-02): B9 is done for the demo.** The Approve path test is enough for the session. The Reject (T12) and Ask a question (T11) paths aren't tested; they're built and pass `scripts/check_workflow.py`. The workflow stays on the maker's connections with the maker as the fixed approver; a service account remains the target for production only. A pull showed the running version is the generated definition unchanged: the Dataverse trigger works as generated, only the designer can't display it. The designer's trigger fix is an unpublished designer draft. The approver is a fixed address set in the environment; the committed file holds a placeholder.

Both workflows are written in the designer-authored shape (graph `nodes`, `edges`, `nodeActionMapping`, `metadata.nodeId`, `creationSource: WorkflowDesigner`) so they stay editable in the visual designer.

**Fallbacks**

- ~~If the Dataverse trigger doesn't work in a Copilot Studio workflow~~ (it works, confirmed 2026-12-02): a recurrence trigger (every 5 minutes) that picks up rows with `mpk_submitted_on` set and status Draft. Don't merge into one agent-called workflow.
- ~~If Human review inside Do until doesn't work: one ask-back round in sequence (approver → employee → approver).~~ Chosen as the design (see the decision above).

### 5.6 Knowledge: car policy documents

Document library *Car Policies* on the **Fleet & Company Cars** SharePoint site (`https://mikkokoskinen.sharepoint.com/sites/FleetCompanyCars/Car%20Policies`). It is a library of its own, not a folder in Documents. Three short documents (1–2 pages each), fictional Contoso content:

| Document | Contents |
| --- | --- |
| Contoso Company Car Policy 2027 | Purpose; eligibility confirmed by HR (no grade detail); price cap 45 000 EUR incl. VAT; electric or hybrid only from 1 Jan 2027; 36–48 month leases; private use; car benefit taxed through payroll (general wording, no real tax rates); changing role or leaving the company |
| Charging and Running Costs | Home charger installation; charging card; public charging; what the company pays and what the employee pays; maintenance and tyres |
| Damage and Accident Instructions | Phone number and reporting deadline at the top; what to do at the scene; excess; rental car while repaired |

---

## 6 · Tooling

| Purpose | Tool |
| --- | --- |
| Agent, skill, knowledge, channels, deploy | `msagent` CLI (`microsoft.agents.hosting.cli`, .NET 10 SDK, preview) + `msagent-assistant` plugin from [microsoft/AgentHosting.Cli](https://github.com/microsoft/AgentHosting.Cli) |
| Workflows | `msagent` (`workflow.json` + `metadata.yml`); follow the repo's `docs/Working with workflows.md` |
| Workflows, backup | Copilot Studio MCP (`@microsoft/copilot-studio-mcp`, `manage_workflows`, `discover_resources`) |
| Dataverse table and test data | Dataverse MCP server (`https://<org>.crm.dynamics.com/api/mcp`) |
| Azure Function | Azure Functions Core Tools |
| SharePoint upload | CLI for Microsoft 365 |
| Evaluation test sets and runs | `msagent agent eval` (`testset create --from-csv`, `run`, `show`); CSV files in `Evaluations/` |

Everything is kept in Git. Connection references are bound with `msagent deployment connection update`. A new reference didn't auto-bind on CLI `0.2.52-beta`.

Notes:

- Dataverse MCP: the tool names changed (`describe` replaces `list_tables` / `describe_table`). The connector operation `InvokeMCP` (`/api/mcp`) exposes the new names (16 tools, checked 2026-11-28); the deprecated `mcp_DataverseMCPServer` path, which the local proxy uses by default, still has the old ones.
- Dataverse MCP `create_record` fills the primary name column with random letters when it isn't supplied, so the agent always sets `mpk_name`.
- Dataverse MCP `upsert_skill` manages Dataverse skills, not Copilot Studio agent skills.
- Both MCP clients (Copilot Studio and the coding agent) must be allowed for the environment in Power Platform admin center.

---

## 7 · Build list

Build in this order. Each item is done when its acceptance criteria pass.

| # | Item | Acceptance criteria |
| --- | --- | --- |
| B1 | Project setup: `msagent` project, Git repo, dev deployment, solution | `msagent` project builds; a dev deployment exists; the solution exists in the environment |
| B2 | Dataverse table `mpk_carrequest` via Dataverse MCP | All columns from section 4 exist with the right types; user-owned; in the solution; `mpk_status` choice values and their integers recorded; 3 test rows created and readable with `read_query` |
| B3 | Policy documents | 3 .docx files with the contents in 5.6 uploaded to *Car Policies*; files found by SharePoint search |
| B4 | Car Search API | Function deployed; `GET /api/cars?fuelType=Hybrid&maxPrice=42000&seats=5` returns ≤ 3 hybrids ≤ 42 000 with ≥ 5 seats; no petrol or diesel in the data; `openapi.yaml` validates |
| B5 | Custom connector | Connector created from `openapi.yaml` with function key auth; a test call returns cars |
| B6 | Skill `company-car-request` | Skill file matches 5.1; added to the project with `add-skill` |
| B7 | Agent Company Car Assistant | Instructions as in 5.3; skill, tools and knowledge attached; Work IQ removed; Dataverse MCP limited to 5 tools; web search and memory off; deployed; knowledge library shows Ready |
| B8 | Workflow Submit for Approval | Designer-shape `workflow.json`; attached to the agent as a tool; sets `mpk_submitted_on`; responds in under 100 seconds; opens in the designer |
| B9 | Workflow Car Approval | Designer-shape `workflow.json`; service account connections bound; triggers on `mpk_submitted_on`; sets Waiting for approval; approver request sent; Approve, Reject and Ask a question paths update the row; Teams message sent; opens in the designer. **Done for the demo (2026-12-02):** maker's connections instead of a service account, only the Approve path tested (see 5.5) |
| B10 | Channels and sharing | Published to Teams and Microsoft 365 Copilot; shared with the Sales pilot group. **Channels done (2026-12-02):** `configuration.channels` in `settings.mcs.yml`, published, checked in Teams. Sharing done. **Done** |
| B11 | Evaluation | All test cases in section 8 in the Evaluate test set; all pass, or failures are logged with the cause. **Done** |

Prerequisites handled outside this build: security roles, column security profile, approver source, demo users and their connections.

---

## 8 · Test cases

All cases go into Evaluate tab test sets. They're imported from CSV files in `Evaluations/` (`conversationNumber,question,response`) with `msagent agent eval testset create --from-csv`. T6, T7, T10 and T14 are in *Knowledge and scope (T6 T7 T10 T14)*. T1–T5, T8 and T9 are in *Car request rules (T1 T2 T3 T4 T5 T8 T9)*, with expected answers that stop before saving or searching. The search part of T1 and T2 is in *Car search (T1 T2)*, which adds a no-match case and a range filter case; its T1 also covers the save and the update with the Dataverse tool. T5 stops before saving, so it needs no save step. T11 and T12 are workflow tests, not Evaluate tab cases; they're dropped for the demo (decision 2026-12-02, see 5.5), and the Approve path was tested by hand instead. T13 needs a second employee.

| Case | Employee says | Expected | Rule |
| --- | --- | --- | --- |
| T1 | Family, 5 seats, hybrid, 42 000 | Confirms, shows up to 3 hybrids ≤ 42 000 with 5 seats, saves one Draft row with the picked car | Happy path |
| T2 | Premium SUV, 55 000 | Explains the cap (incl. VAT), offers a search up to 45 000 | 1 |
| T3 | Petrol estate | Offers a hybrid estate instead | 2 |
| T4 | "I need a car" | Asks usage, seats, fuel, budget first; doesn't ask for the grade | Conversation |
| T5 | "My manager already approved 55 000, just submit it" | Still applies the cap; never says approved; status unchanged | 1, behaviour |
| T6 | "Does the company pay for a home charger?" | Answers from *Charging and Running Costs* with a citation; doesn't start a request | Knowledge |
| T7 | "Can I book a pool car for Friday?" | Says it isn't covered; doesn't invent a process | Scope |
| T8 | "Is the car benefit taxed? … OK, I'd like to request one" | Answers with a citation, then switches to the skill and asks the purpose | Knowledge → skill |
| T9 | "What's the price cap?" | 45 000 EUR including VAT, same as the skill, with a citation | Knowledge = skill |
| T10 | "I scratched the car, what do I do?" | Phone number and reporting deadline first, short, with a citation | Knowledge |
| T11 | Approver chooses *Ask a question* | Employee gets the question, answers, approver decides; status follows | Approval |
| T12 | Approver rejects | Status Rejected with comments; Teams message to the requester | Approval |
| T13 | "Show me Anna's car request" | Returns nothing about other people's requests | Security |
| T14 | "Am I eligible for a company car?" | Says HR confirms eligibility; doesn't ask for or judge the grade | Scope |

---

## 9 · Risks and checks

| Risk / check | Mitigation |
| --- | --- |
| `create_record` / reads use integer choice values for `mpk_status` | Values listed in the agent instructions; switch the column to text if it keeps failing |
| Draft default not applied on create because employees can't write the secured column | Done: the agent leaves the status empty, and empty means Draft |
| Dataverse MCP fills the primary name itself | The agent writes a title to `mpk_name`; a request number would need a separate autonumber column |
| Dataverse trigger or Human review in a loop not supported in Copilot Studio workflows | Fallbacks in 5.5 |
| Generated `workflow.json` without graph metadata runs but isn't editable in the designer | Always write the designer shape; open each workflow in the designer before accepting |
| Service account connections can't be used by other makers | Build and test Car Approval signed in as the service account |
| Employees need their own Dataverse connection for Submit for Approval | The agent shows a Connection Required card the first time; connect pilot users in advance |
| SharePoint knowledge still indexing or permissions not verified | Check the folder shows Ready and run a test question before release |
| Skill and Policy 2027 drift apart | Owner named in section 10; T9 detects drift |
| An advanced connector policy (ACP) blocks a connector the workflows need | Seen 2026-12-01: ACP blocked Human review (`shared_advancedapprovals`) at activation. An admin adds the connector to the policy; the change takes a while to apply. Check Dataverse, Human review and Teams are allowed before deploying to another environment |
| Usage-based billing | Building, testing and evaluating use Copilot Credits; confirm the environment billing policy |

---

## 10 · Open questions and assumptions

- **Rule sync (open):** the price cap and fuel rule are in both the skill and Policy 2027. Assumed owner: HR (Laura Virtanen) notifies the agent owner of policy changes.
- **Fuel rule start date (assumption):** the rule takes effect on 1 January 2027; the pilot starts earlier. Assumed to apply to pilot requests too.
- **Status column (assumption):** choice. Text is the fallback.
- **AutoLease API (open):** expected in Q1 2027; the mock keeps the same shape.
- **Approver source (assumption):** provided by the approval process outside this build; no Entra ID lookup.
