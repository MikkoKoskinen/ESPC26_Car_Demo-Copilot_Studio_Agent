# Car Search API · setup in your own tenant

A mock of the AutoLease leasing catalogue for the **Contoso Company Car Assistant** (Copilot Studio). It's a Python Azure Function with two read-only endpoints, exposed to the agent through a Power Platform custom connector.

You need:

- An Azure subscription where you can create a resource group and a Function App
- A Power Platform environment where you can create a custom connector (the same environment as the agent)
- A browser. Everything else runs in Azure Cloud Shell, so nothing is installed locally.

## Folder contents

| File | Purpose |
| --- | --- |
| `car-search-api.zip` | Deployment package: `function_app.py`, `host.json`, `requirements.txt` |
| `openapi.yaml` | Swagger 2.0 definition for the custom connector. Template: the host is a placeholder |
| `apiProperties.json` | Connector properties for the `pac` CLI route (step 6b): the function key as a secure connection parameter |
| `src/` | Source of the zip, for reading or changing the code (`local.settings.json` is for local runs only) |

## What the API does

| Endpoint | Description |
| --- | --- |
| `GET /api/cars?fuelType=&maxPrice=&seats=&minRangeKm=&top=3` | Filters 15 mock cars. Most expensive first, never more than 3 |
| `GET /api/cars/{id}` | One car, or 404 |

Each car has `id`, `make`, `model`, `bodyType`, `fuelType`, `priceEur`, `seats`, `rangeKm`, `bootLitres` and `deliveryWeeks`. The data is electric and hybrid only, 18 900–59 900 EUR, with four cars above the 45 000 EUR cap on purpose. The API doesn't apply the cap; that rule lives in the agent's `company-car-request` skill. Both endpoints need the function key in the `x-functions-key` header.

---

## 1 · Create the Function App (Azure portal)

1. In the [Azure portal](https://portal.azure.com), select **Create a resource → Function App**.
2. Hosting plan: **Flex Consumption**.
3. Basics:
   - **Resource group:** create a new one, for example `rg-car-demo`.
   - **Function App name:** any globally unique name, for example `<initials>-car-search`.
   - **Region:** one close to you.
   - **Runtime stack:** Python. **Version:** 3.14 (3.11–3.13 also work).
   - Leave the instance size at the default.
4. Storage: let the wizard create a new storage account.
5. Leave networking on public access. Application Insights is optional.
6. Select **Review + create → Create** and wait until the deployment finishes.

Write down the **resource group** and **Function App name**.

## 2 · Open Cloud Shell and upload the files

1. Open [shell.azure.com](https://shell.azure.com) (or the `>_` icon in the portal) and choose **Bash**.
2. If the shell opens in another tenant, use the directory switcher (the icon next to the settings gear) to switch to yours.
3. Select **Manage files → Upload** and upload `car-search-api.zip` and `openapi.yaml`. Both go to your home folder.
4. Check: `ls ~/car-search-api.zip ~/openapi.yaml`

## 3 · Deploy the zip

Replace the two values on the first lines, then paste the whole block:

```bash
RG=<your-resource-group>
APP=<your-function-app-name>

az functionapp deployment source config-zip \
  -g $RG -n $APP --src ~/car-search-api.zip --build-remote true
```

`--build-remote true` makes Azure install the Python packages for the app's Python version. The deployment takes 1–2 minutes.

Check that both functions exist:

```bash
az functionapp function list -g $RG -n $APP --query "[].name" -o tsv
```

Expected: `get_car` and `search_cars`.

## 4 · Get the hostname and key, then test

```bash
HOST=$(az resource show -g $RG -n $APP --resource-type Microsoft.Web/sites \
  --query properties.defaultHostName -o tsv)
KEY=$(az functionapp keys list -g $RG -n $APP --query functionKeys.default -o tsv)
echo "Host: $HOST"

curl -s -w "\nHTTP %{http_code}\n" -H "x-functions-key: $KEY" \
  "https://$HOST/api/cars?fuelType=Hybrid&maxPrice=42000&seats=5"
```

Expected: `HTTP 200` and three hybrids, Skoda Superb Combi iV (41 900), Ford Kuga Plug-in Hybrid (41 500) and Hyundai Tucson Hybrid (39 500).

Notes:

- Use `az resource show` for the hostname, as above. On Flex Consumption apps, `az functionapp show --query defaultHostName` can return nothing. The hostname is also on the Function App's **Overview** page as **Default domain**.
- The secrets warning from `keys list` is expected.
- `HTTP 401`: the key is wrong. `HTTP 404`: the functions didn't deploy; repeat step 3. Empty `Host:`: check `echo $RG $APP`. Cloud Shell loses the variables when the session restarts, so set them again.

## 5 · Put your hostname into `openapi.yaml`

The template has `host: <your-function-app-hostname>`. In the same Cloud Shell session:

```bash
sed -i "s|<your-function-app-hostname>|$HOST|" ~/openapi.yaml
grep "^host" ~/openapi.yaml
```

The `host` line should now show your hostname, without `https://`. Download the file with `download ~/openapi.yaml`, or **Manage files → Download**.

You can also edit the line by hand in any text editor. Only `host` changes; leave `basePath: /api` and the rest as they are.

Rules if you change the file further:

- Keep it **Swagger 2.0** (`swagger: '2.0'`). Power Platform custom connectors don't support OpenAPI 3.0.
- The `summary` and `description` texts are what the agent reads to decide when and how to call the API. Keep them clear.
- If you add or change a response field in `function_app.py`, add it to `definitions/Car` too, or the agent won't see it.

## 6 · Create the custom connector (Power Platform)

1. In [Power Apps](https://make.powerapps.com), switch to the environment where the agent lives.
2. Select **Solutions**, open the agent's solution, then **New → Automation → Custom connector → Import an OpenAPI file**.
3. Name it `Contoso Car Search` and select your edited `openapi.yaml`.
4. Go through the pages. **Security** already shows API key, parameter `x-functions-key` in the header. Select **Create connector**.
5. Wait a few minutes. On **Test**, select **New connection** and paste the key (`echo $KEY` in Cloud Shell).
6. Test `SearchCars` with `fuelType` Hybrid, `maxPrice` 42000, `seats` 5. You should get the same three cars as in step 4.

The key is a secret. Don't commit it to Git or put it in documents.

## 6b · Or create the connector with the Power Platform CLI

Instead of step 6's import wizard, you can create the connector from a terminal with the [Power Platform CLI](https://aka.ms/PowerPlatformCLI). `pac connector create` reads JSON, not YAML, so convert the edited `openapi.yaml` first.

1. Sign in to the agent's environment: `pac auth create --environment <environment-url>`. Find the solution's unique name with `pac solution list`.
2. Convert the file (Python with PyYAML):
   ```bash
   python -c "import yaml, json; json.dump(yaml.safe_load(open('openapi.yaml')), open('apiDefinition.swagger.json', 'w'), indent=2)"
   ```
3. Create the connector in the solution, using `apiProperties.json` from this folder:
   ```bash
   pac connector create --api-definition-file apiDefinition.swagger.json --api-properties-file apiProperties.json --solution-unique-name <solution-unique-name>
   ```
4. Check it with `pac connector list`. Then do steps 5–6 of section 6 (new connection with the key, test `SearchCars`).

The connector's internal name gets the `new_` prefix rather than your solution publisher's prefix. It works the same.

## 7 · Add it to the agent

In Copilot Studio, open the agent and select **Tools → Add a tool**. Find the **Contoso Car Search** connector and add `SearchCars` and `GetCar`. Under the tool's authentication, use the maker's credentials, so employees never need the function key. The agent's `company-car-request` skill calls it with `maxPrice = min(budget, 45000)`.

The demo agent in this repo adds the tools from the CLI instead, as `ConnectorTool` YAML files bound with `msagent deployment connection add`. The connection from section 6 has to exist first. Its details URL in Power Apps gives the coding agent the connector and connection IDs, and the agent needs no manual changes. See [`docs/technical.md`](../docs/technical.md#tools).

---

## Changing the code

1. Edit the files in `src/`. The mock cars are the `CARS` list in `function_app.py`.
2. Rebuild the zip with the three files at the top level, not inside a folder:
   ```bash
   cd src && zip ../car-search-api.zip function_app.py host.json requirements.txt
   ```
3. Upload it to Cloud Shell and repeat step 3.

## Replacing the mock with the real AutoLease API

The response shape matches the expected AutoLease API. When it's available, change `host` (and `basePath` or security if needed) in `openapi.yaml` and update the connector. The agent stays the same.
