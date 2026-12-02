# Company Car Assistant · ESPC26 demo

Demo repo for the ESPC26 session **"Can AI Build Your Copilot Studio Agent? Let's Test the Limits"**.

## The agent

Company Car Assistant is a Copilot Studio agent on the Microsoft Copilot harness. It helps employees of the fictional Contoso with company cars. They can ask about the car policy, charging or damage reporting, and request a new car through a short conversation.

A skill holds the company car rules and drives the conversation. The agent asks what the car is for, checks the request against the rules, saves it to Dataverse, searches a mock car catalogue, and sends the chosen car to the employee's manager for approval. Policy questions are answered from documents in SharePoint.

## The demo idea

Everything around the agent is built with a coding agent: the skill, the Dataverse table, the car search API, the approval workflow and the agent definition. The session follows the build from a meeting transcript to a working agent, and looks honestly at where the coding agent speeds things up and where a human still has to review, connect and approve.

## Example

> **Employee:** I need a new company car. We're a family of five and I'd like a hybrid, around 42 000 euros.
>
> **Agent:** Confirms the request against the car rules (electric or hybrid, at most 45 000 EUR including VAT), shows three matching hybrids, for example a Skoda Superb Combi iV, a Ford Kuga Plug-in Hybrid and a Hyundai Tucson Hybrid. The employee picks one, the agent saves the request with the car and submits it, and the request goes to the manager. The agent never says the car is approved; the employee hears the decision in Teams.

## Technical highlights

- Copilot Studio agent on the **Microsoft Copilot harness**, with the car rules and conversation in one **skill**
- **Dataverse** table for requests, used by the agent through the **Dataverse MCP server**
- **SharePoint** knowledge for policy questions with citations
- **Python Azure Function** mocking the leasing catalogue, exposed through a **custom connector** (Swagger 2.0)
- Two **Copilot Studio workflows** for approval: one called by the agent as the employee, one on its own trigger with human review by the manager
- Published to **Microsoft Teams** and **Microsoft 365 Copilot**, with the channels set in the agent's YAML
- **Evaluate tab** test sets kept as CSV in Git and imported with the `msagent` CLI, without portal clicks

## Repository contents

| Folder / file | Contents |
| --- | --- |
| [`Planning/agent-plan.md`](Planning/agent-plan.md) | Solution design and build plan: rules, architecture, data model, build list, test cases |
| [`Copilot Studio/`](Copilot%20Studio/Company%20Car%20Assistant/settings.mcs.yml) | The agent as an `msagent` project (settings and instructions, the `company-car-request` skill, knowledge, Car Search and Dataverse tools, the Submit for Approval workflow) and the standalone Car Approval workflow |
| [`Evaluations/`](Evaluations/knowledge-and-scope.csv) | Evaluate tab test sets as CSV files |
| [`docs/technical.md`](docs/technical.md) | Technical documentation: agent, environment, deployment |
| [`Azure Function/`](Azure%20Function/Azure-Function.md) | Car Search API: source, deployment zip, connector definition and a guide to set it up in your own tenant |
| [`docs/journey/`](docs/journey/overview.md) | How the agent is being built, one entry per coding-agent session |

This is a demo, not a production solution. All data and company details are fictional.
