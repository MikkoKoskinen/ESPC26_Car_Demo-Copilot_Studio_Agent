# Changelog

Meaningful functional changes to the Company Car Assistant solution.

## 2026-12-02

- **Channels:** the agent is published to Microsoft Teams and Microsoft 365 Copilot. Sharing with the Sales pilot group comes later.
- **Workflow:** *Car Approval* is on. When a request is submitted, it sets *Waiting for approval*, sends the approver a Human review request in Outlook (Approve, Reject or Ask a question, with comments), saves the decision and comments to the request and tells the employee in a Teams message from Flow bot. One ask-back round: if the approver asks a question, the employee answers it and the approver then approves or rejects. Tested end to end on the Approve path. For the demo it runs on the maker's connections, with a fixed approver.

## 2026-12-01

- **Workflow:** *Submit for Approval* attached to the agent as a tool. Called with the saved request's row ID, it sets `mpk_submitted_on` with the employee's own Dataverse connection and replies "Submitted, waiting for your manager's decision". It doesn't change the status; the Car Approval workflow will set *Waiting for approval*. Built in the designer shape, so it can be edited in the visual designer.
- **Published:** the agent is live (development deployment) with Submit for Approval and the updated skill.
- **Skill:** after saving the request, the agent calls Submit for Approval once with the saved record ID and tells the employee what it returned.

## 2026-11-28

- **Agent tools:** Dataverse MCP Server attached, limited to `describe`, `search`, `create_record`, `update_record` and `read_query`, running with each employee's own Dataverse connection so they only see their own requests.
- **Skill:** after the employee picks a car, the request and the car are saved to `mpk_carrequest` in one write, as a draft titled with the car (for example *Skoda Superb Combi iV · 41 900 EUR*). Employees can ask about their own requests and their status.
- **Instructions:** requests live only in `mpk_carrequest`; the agent never writes the status, submission or decision columns, and an empty status means Draft.
- **Evaluation:** *Car search (T1 T2)* T1 now expects one saved draft with the car after the pick.
- **Published:** the agent is live (development deployment), including the save-after-pick skill. Teams, Microsoft 365 Copilot and sharing come later.
- **Custom connector:** *Contoso Car Search* created in the agent's solution from `openapi.yaml`, with the function key as an API key connection parameter.
- **Agent tools:** *Search company cars* and *Get company car* attached to the agent on the Car Search connector, running on the maker's connection so employees never need the key. Deployed to the development draft (not published).
- **Skill:** the request steps now name the Car Search tools, list the car details to show, allow only cars the tool returned, never raise the price above 45 000 EUR when nothing matches, confirm the picked car, and never claim a save or submit that didn't succeed.
- **Instructions:** car options come only from the Search company cars tool.
- **Evaluation:** third Evaluate tab test set, *Car search (T1 T2)*, from `Evaluations/car-search.csv`: four multi-turn conversations that check the search results against the catalogue, the price cap in the search, the no-match case, the range filter and the pick confirmed with *Get company car*.
- **Skill:** `company-car-request` added to the agent and deployed to the development draft (not published). It holds the car rules (45 000 EUR cap including VAT, electric or hybrid only, at most 3 cars, register only) and the request conversation from the plan.
- **Evaluation:** second Evaluate tab test set, *Car request rules (T1 T2 T3 T4 T5 T8 T9)*, for the skill's rule checks and conversation, from `Evaluations/car-request-rules.csv`. The expected answers stop before saving or searching, since those tools aren't attached yet.

## 2026-11-27

- **Agent:** Company Car Assistant created as a development draft in Copilot Studio, with the first version of its instructions (role, request behaviour, policy and damage answers, scope, status values). No skill, tools or knowledge attached yet.
- **Car Search API:** Python Azure Function mocking the AutoLease catalogue. `GET /api/cars` filters by fuel type, price, seats and range and returns at most 3 cars; `GET /api/cars/{id}` returns one car. 15 electric and hybrid cars. Includes a Swagger 2.0 definition for the custom connector and a setup guide in `Azure Function/`.
- **Dataverse:** request table in the *Company Car Assistant* solution, with status values Draft, Waiting for approval, Approved and Rejected.
- **Knowledge:** three Contoso policy documents in the *Car Policies* SharePoint library.
- **Agent knowledge:** the *Car Policies* library is attached to the agent as its only knowledge source, for policy questions with citations. It's deployed to the draft, and policy answers with citations were checked in the test pane.
- **Evaluation:** first Evaluate tab test set, *Knowledge and scope (T6 T7 T10 T14)*, with four cases: home charger, damage, pool car (out of scope) and eligibility. Its expected answers come from the policy documents, and its source is `Evaluations/knowledge-and-scope.csv`.
