# Changelog

Meaningful functional changes to the Company Car Assistant solution.

## 2026-11-28

- **Skill:** `company-car-request` added to the agent and deployed to the development draft (not published). It holds the car rules (45 000 EUR cap including VAT, electric or hybrid only, at most 3 cars, register only) and the request conversation from the plan.
- **Evaluation:** second Evaluate tab test set, *Car request rules (T1 T2 T3 T4 T5 T8 T9)*, for the skill's rule checks and conversation, from `Evaluations/car-request-rules.csv`. The expected answers stop before saving or searching, since those tools aren't attached yet.

## 2026-11-27

- **Agent:** Company Car Assistant created as a development draft in Copilot Studio, with the first version of its instructions (role, request behaviour, policy and damage answers, scope, status values). No skill, tools or knowledge attached yet.
- **Car Search API:** Python Azure Function mocking the AutoLease catalogue. `GET /api/cars` filters by fuel type, price, seats and range and returns at most 3 cars; `GET /api/cars/{id}` returns one car. 15 electric and hybrid cars. Includes a Swagger 2.0 definition for the custom connector and a setup guide in `Azure Function/`.
- **Dataverse:** request table in the *Company Car Assistant* solution, with status values Draft, Waiting for approval, Approved and Rejected.
- **Knowledge:** three Contoso policy documents in the *Car Policies* SharePoint library.
- **Agent knowledge:** the *Car Policies* library is attached to the agent as its only knowledge source, for policy questions with citations. It's deployed to the draft, and policy answers with citations were checked in the test pane.
- **Evaluation:** first Evaluate tab test set, *Knowledge and scope (T6 T7 T10 T14)*, with four cases: home charger, damage, pool car (out of scope) and eligibility. Its expected answers come from the policy documents, and its source is `Evaluations/knowledge-and-scope.csv`.
