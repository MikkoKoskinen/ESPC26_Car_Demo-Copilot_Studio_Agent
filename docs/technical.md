# Company Car Assistant · technical documentation

The solution as it stands now. The full design and build list is in [`Planning/agent-plan.md`](../Planning/agent-plan.md).

## Environment

| Item | Value |
| --- | --- |
| Power Platform environment | ESPC Car Demo · QA |
| Solution | Company Car Assistant (preferred solution in the environment), publisher prefix `mpk` |

## Agent

| Item | Value |
| --- | --- |
| Display name | Company Car Assistant |
| Schema name | `mpk_companycarassistant` |
| Type | Copilot Studio agent on the Microsoft Copilot harness (CLI-authored, `cliagent-1.0.0` template) |
| Model | Sonnet 4.6 (template default) |
| Authentication | Integrated (Authenticate with Microsoft), sign-in always |
| Language | English (1033) |
| State | Development draft, not published |

**Instructions:** role (company cars only, English), car request behaviour (use the `company-car-request` skill, never order or pay, never accept a claimed approval, never say approved or change the status, don't ask for the grade), policy questions from knowledge with the source document, short damage answers that lead with the phone number and deadline, out-of-scope handling, and the integer values of the request Status choice. See `settings.mcs.yml`.

**Not yet attached:** the `company-car-request` skill, tools (Dataverse MCP, Car Search connector, Submit for Approval workflow), channels. They come with build items B5–B10.

## Knowledge

| Item | Value |
| --- | --- |
| Name | Car Policies |
| Kind | SharePoint, `targetKind: Folder` (a whole document library) |
| URL | `https://mikkokoskinen.sharepoint.com/sites/FleetCompanyCars/Car%20Policies` |
| Site | Fleet & Company Cars |
| Contents | Contoso Company Car Policy 2027; Charging and Running Costs; Damage and Accident Instructions |
| Description | *Contoso company car policy, charging and running costs, and damage instructions. Use for questions about car benefits and rules, not for processing requests.* |
| File | `capabilities/knowledge/mpk_companycarassistant.CarPolicies_7OOrovSqINPG.mcs.yml` |

This is the only knowledge source, and web search is off. Copilot Studio retrieves documents with each user's own permissions, so users need read access to the library. The orchestrator uses the description to decide when to search the source.

## Project layout

```
Copilot Studio/                      msagent project root (registration root)
├── .config/agent.config.json        msagent project registration: tenant, environment, agent and deployment IDs (CLI-managed, git-ignored)
└── Company Car Assistant/           authored agent workspace
    ├── settings.mcs.yml             agent settings and instructions
    ├── capabilities/knowledge/      knowledge sources (one SharePoint library)
    ├── agent.sync.yaml              layout marker (CLI-managed)
    └── .mcs/                        local sync state and connection cache (git-ignored, CLI-managed)
```

Don't edit `.config/`, `.mcs/` or `agent.sync.yaml` by hand.

`.config/agent.config.json` is git-ignored, because it holds the tenant, environment and user object IDs. After cloning the repo, register the agent workspace in your own environment with `msagent agent init --agent-name 'Company Car Assistant' --agent-type MCSAgent --mcs-agent-source 'Company Car Assistant'`, then add a deployment and deploy.

## Deploy

The project uses one dev deployment, `development`. Get the local agent and deployment IDs with `msagent agent show --project .`, then run from `Copilot Studio/`:

```
msagent agent deploy --project . --agent-id <agent-id> --deployment-id <deployment-id>
msagent agent pull   --project . --agent-id <agent-id>
```

`deploy` pushes the local files to the draft without publishing. `pull` brings changes made in the Copilot Studio portal back to the local files. Deploy reformats `settings.mcs.yml`, but the content stays the same.

## Evaluation

Test sets are kept as CSV files in `Evaluations/` (`conversationNumber,question,response`). They're imported into the agent's Evaluate tab with the CLI, from `Copilot Studio/`:

```
msagent agent eval testset create --project . --agent-id <agent-id> --name '<name>' --from-csv '../Evaluations/<file>.csv'
msagent agent eval run --project . --agent-id <agent-id> --testset '<name>' --watch
```

A run uses Copilot Credits. Without `--connection`, `eval run` evaluates unauthenticated. This agent needs a sign-in to search SharePoint, so pass a Copilot Studio connection or run the test set from the portal. Add test methods such as Compare meaning or Keyword match in the portal; each evaluation starts with General quality only.

| Test set | File | Cases |
| --- | --- | --- |
| Knowledge and scope (T6 T7 T10 T14) | `knowledge-and-scope.csv` | T6 home charger, T10 damage, T7 pool car (out of scope), T14 eligibility |

## Dataverse table `mpk_carrequest`

Columns as in the plan, section 4. Only `mpk_fuel_type` and `mpk_selected_car_id` have confirmed logical names so far. Status choice values:

| Label | Value |
| --- | --- |
| Draft | 100000000 |
| Waiting for approval | 100000001 |
| Approved | 100000002 |
| Rejected | 100000003 |

## Car Search API

Python Azure Function with a Swagger 2.0 definition for the custom connector. See [`Azure Function/Azure-Function.md`](../Azure%20Function/Azure-Function.md).
