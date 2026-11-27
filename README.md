# Company Car Assistant · ESPC26 demo

Demo repo for the ESPC26 session **"Can AI Build Your Copilot Studio Agent? Let's Test the Limits"**.

## The agent

Company Car Assistant is a Copilot Studio agent on the Microsoft Copilot harness. It helps employees of the fictional Contoso with company cars. They can ask about the car policy, charging or damage reporting, and request a new car through a short conversation.

A skill holds the company car rules and drives the conversation. The agent asks what the car is for, checks the request against the rules, saves it to Dataverse, searches a mock car catalogue, and sends the chosen car to the employee's manager for approval. Policy questions are answered from documents in SharePoint.

## The demo idea

Everything around the agent is built with a coding agent: the skill, the Dataverse table, the car search API, the approval workflow and the agent definition. The session follows the build from a meeting transcript to a working agent, and looks honestly at where the coding agent speeds things up and where a human still has to review, connect and approve.

This is a demo, not a production solution. All data and company details are fictional.