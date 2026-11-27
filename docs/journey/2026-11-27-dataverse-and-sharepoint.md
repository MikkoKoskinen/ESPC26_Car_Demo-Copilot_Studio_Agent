# 2026-11-27 · Dataverse table and SharePoint content

**Goal:** build the base of the agent from [`agent-plan.md`](../../Planning/agent-plan.md): the Dataverse table (B2) and the SharePoint policy content (B3).
**Result:** `mpk_carrequest` table in the *Company Car Assistant* solution in `espc2026-car-agent-qa`, with 3 example rows; *Car Policies* content in SharePoint; plan updated.

## Tools

- **Claude** (Claude app, linked to the local repo folder through the desktop app).
- **Dataverse MCP server** (local proxy in Claude desktop, through a Power Platform Dataverse connection) to create the table structure and data: `list_tables`, `describe_table`, `create_table`, `create_record`, `read_query`, `delete_table`. No portal clicks were needed for the table itself.
- **Microsoft Learn MCP server** to check how to point the Dataverse MCP server at another environment.
- **docx skill** to draft the three policy documents as Word files.
- **Power Apps maker portal and SharePoint** by hand, for the steps the MCP server can't do.

## What happened

1. **Built too early, in the wrong environment.** Claude read "build the Dataverse structure" as a go-ahead and created the table in the environment the MCP server happened to point at. The plan was meant to be reviewed first, and the environment was wrong. The table and its test rows were deleted.
2. **Switched the MCP server's environment.** The server's environment is set by `--ConnectionUrl` in `claude_desktop_config.json`. It was changed to a Dataverse connection in `espc2026-car-agent-qa`, and Claude desktop was restarted. A read-only query on `organization` confirmed the new environment.
3. **Checked before creating.** Read-only queries showed the *Company Car Assistant* solution and the `mpk` publisher prefix already existed. Naming was agreed before anything was created: readable display names ("Fuel Type"), with internal names using underscores (`mpk_fuel_type`).
4. **Created the table with Dataverse MCP** (`create_table`), then checked it with `describe_table` and the solution components. It got the `mpk` prefix and landed in the solution.
5. **Simplified the data model.** The plan's `Manager` lookup to the User table was dropped. The built-in **Created by** column is enough to identify the requester. The column was deleted in the portal and the User table removed from the solution. The plan was updated to match.
6. **SharePoint:** Mikko set up the *Fleet & Company Cars* site and the *Car Policies* content. Claude drafted the three policy documents.
7. **Example data:** 3 rows (Draft, Draft with a selected car, Waiting for approval) added with `create_record` and read back with `read_query`.

## Decisions

- **No approver stored in Dataverse.** Created by identifies the requester. Owner stays (built in) for row-level security.
- **Status values:** Draft 100000000, Waiting for approval 100000001, Approved 100000002, Rejected 100000003.
- **Review first, then build.** Confirm the target environment and the plan before any change to Dataverse.

## Gotchas

- **Check which environment the MCP server points at before creating anything.** It's whatever the configured connection says, not the environment you have in mind.
- `create_table` uses the environment's publisher prefix and puts the table in the solution only when the solution and prefix are set up beforehand. It can't target a solution itself.
- `create_table` builds internal names from display names with underscores: "Selected Car Id" → `mpk_selected_car_id`. The plan's `cr_` names no longer match.
- The MCP server has **no tool to delete a column or remove a solution component**. Those steps are done in the portal.
- A lookup column adds the related table (here User) to the solution as metadata only. Removing the lookup doesn't remove it from the solution.
- `delete_table` returned an error but the table was deleted, and `describe_table` still showed the old schema for a moment. Confirm with `list_tables` or a query.
- The Microsoft sign-in page in the built-in browser can trigger a passkey prompt by itself. Sign-ins stay with the user.

## Next

In a separate session: B1 project setup, B4–B5 Car Search API and connector, B6 skill, then the agent (B7). Before that, update the plan's column names to the real `mpk_` names and decide how to handle the Draft default on the secured Status column.
