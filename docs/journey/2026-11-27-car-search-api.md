# 2026-11-27 · Car Search API

**Goal:** build the mock of the AutoLease leasing catalogue (B4) from [`agent-plan.md`](../../Planning/agent-plan.md) section 5.2, and prepare the custom connector (B5).
**Result:** Python Azure Function deployed to a Flex Consumption app and passing the B4 test; Swagger 2.0 definition for the connector; a self-contained setup guide in [`Azure Function/`](../../Azure%20Function/Azure-Function.md) so others can deploy it in their own tenant.

## Tools

- **Claude** (Claude app, linked to the local repo folder through the desktop app). It wrote and tested the code in its own workspace and handed over the files.
- **Microsoft Learn MCP server** to check two things before relying on them: custom connectors need OpenAPI 2.0, and Python 3.14 is supported on Flex Consumption.
- **Azure portal** by hand, to create the Function App.
- **Azure Cloud Shell** (Bash, Azure CLI) for deployment and testing. No local Azure tooling was needed.

## Approach

1. **Clarified what the mock is.** The plan's mock is a REST API behind a custom connector, not an MCP server. The only MCP server in the plan is the real Dataverse one.
2. **Chose Python over the first suggestion.** Claude first proposed TypeScript, since Node is already in the toolchain. Mikko wanted Python and to bring the code to Azure himself, so Claude wrote a single `function_app.py` (Python v2 model) with the 15 cars embedded.
3. **Tested before handing over.** Claude called the functions directly with `azure.functions.HttpRequest` objects (B4 query, top cap, bad input, 404) and checked `openapi.yaml` with `openapi-spec-validator`.
4. **Deployed from Cloud Shell:** upload the zip, `az functionapp deployment source config-zip --build-remote true`, then curl the B4 query with the function key.
5. **Made it reusable:** a repo folder with a clean zip, the source, an `openapi.yaml` template with a hostname placeholder, and a step-by-step guide that doesn't refer to Mikko's tenant.

## Decisions

- **No business rules in the API.** The 45 000 EUR cap and fuel rule stay in the skill, which passes `maxPrice = min(budget, 45000)`. Four cars are above the cap on purpose, for T2 and T5.
- **The API only enforces its own contract:** never more than 3 cars, most expensive first, and a 400 with a readable message for an unknown fuel type or a non-numeric value, so the agent can correct itself.
- **Swagger 2.0, API key in the `x-functions-key` header.** Descriptions on operations and parameters are written for the agent, since that's what it reads to choose and call the tool.
- **The deployment zip holds only `function_app.py`, `host.json` and `requirements.txt`.** The repo copy of `openapi.yaml` keeps the placeholder; each tenant fills in its own hostname.

## Gotchas

- **Custom connectors don't support OpenAPI 3.0.** The definition has to be `swagger: '2.0'`.
- **Flex Consumption has no in-portal code editing**, so "copying the script to Azure" means a zip or CLI deployment.
- **`az functionapp show --query defaultHostName` returned null** on the Flex app. `az resource show ... --query properties.defaultHostName` worked. Flex apps also use the longer unique hostname format (`<name>-<hash>.<region>-01.azurewebsites.net`).
- **`curl -s` hides failures.** With an empty hostname it printed nothing. Adding `-w "HTTP %{http_code}"` makes every result visible.
- Cloud Shell variables are lost when the session restarts. Set `RG` and `APP` again before continuing.
- The function key is a secret: it goes into the connector connection only, never into Git.

## Next

Create the custom connector from `openapi.yaml` in the agent's solution and test `SearchCars` (B5). Then the skill (B6) and the agent (B7).
