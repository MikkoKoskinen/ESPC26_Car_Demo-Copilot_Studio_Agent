# Company Car Assistant · technical documentation

The solution as it stands now. The full design and build list is in [`Planning/agent-plan.md`](../Planning/agent-plan.md).

## Environment

| Item | Value |
| --- | --- |
| Power Platform environment | ESPC Car Demo · QA (`<environment-id>`) |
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

**Not yet attached:** the `company-car-request` skill, tools (Dataverse MCP, Car Search connector, Submit for Approval workflow), SharePoint knowledge, channels. They come with build items B5–B10.

## Project layout

```
Copilot Studio/                      msagent project root (registration root)
├── .config/agent.config.json        msagent project registration: agent and deployment IDs (CLI-managed)
└── Company Car Assistant/           authored agent workspace
    ├── settings.mcs.yml             agent settings and instructions
    ├── agent.sync.yaml              layout marker (CLI-managed)
    └── .mcs/                        local sync state and connection cache (git-ignored, CLI-managed)
```

Don't edit `.config/`, `.mcs/` or `agent.sync.yaml` by hand.

## Deploy

The project uses one dev deployment, `development` (`<deployment-id>`). Run from `Copilot Studio/`:

```
msagent agent deploy --project . --agent-id <agent-id> --deployment-id <deployment-id>
msagent agent pull   --project . --agent-id <agent-id>
```

`deploy` pushes the local files to the draft without publishing. `pull` brings changes made in the Copilot Studio portal back to the local files. Deploy reformats `settings.mcs.yml`, but the content stays the same.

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
