Contoso · company car agent · discovery notes (Laura V. / HR, Jussi M. / fleet)

- Copilot Studio agent on the Microsoft Copilot harness. Teams + M365 Copilot.
- Q&A first: SharePoint knowledge, Fleet & Company Cars site → Car Policies folder (Car Policy 2027, Charging & Running Costs, Damage & Accident). Answer from the docs, name the source.
- Policy rules in ONE skill. Skill also drives the conversation. No rules in the flow.
- Requests → Dataverse table, user-owned (employees see only their own). Dataverse MCP server as the agent's tool.
- AutoLease API not available → Azure Function mock + custom connector. Same shape, swap later.
- Approval = two workflows. Submit for Approval: agent tool, runs as the employee, only marks the request submitted (agent tools must answer within 100 s). Car Approval: own Dataverse trigger, service account connections, human in the loop to the manager (manager can ask back), sets the status, Teams message to requester.
- Manager: no Entra ID lookup, the approver is handled outside the agent.
- Agent registers, never orders. Verbal approval never counts.
- Build with msagent so everything is in Git.
- Check: Status as choice or text? Skill rules = Policy 2027 (cap, fuel): who keeps them in sync?
- Out: grade / eligibility check. HR confirms eligibility before the request; the agent doesn't ask for or store the grade.
- Out: ordering, pool cars (phase 2).
