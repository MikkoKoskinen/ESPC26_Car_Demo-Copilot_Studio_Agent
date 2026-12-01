"""Generate the designer-shape workflow.json and metadata.yml for the Car Approval workflow (B9).

Usage: python gen_car_approval.py <workflow folder> <approver email> <dataverse ref> <approvals ref> <teams ref>
"""
import json, sys, uuid, pathlib

folder, APPROVER, REF_DV, REF_HR, REF_TEAMS = sys.argv[1:6]
folder = pathlib.Path(folder)
WORKFLOW_ID = folder.name.split("-", 1)[1]
NS = uuid.UUID(WORKFLOW_ID)  # stable node ids per workflow


def nid(kind, key):
    return f"{kind}-{uuid.uuid5(NS, key)}"


DV, HR, TEAMS = "shared_commondataserviceforapps", "shared_advancedapprovals", "shared_teams"
REFS = {DV: REF_DV, HR: REF_HR, TEAMS: REF_TEAMS}
CONNECTOR_UI = {
    DV: ("Microsoft Dataverse", "#742774"),
    HR: ("Human review", "#109CD1"),
    TEAMS: ("Microsoft Teams", "#4B53BC"),
}
ENTITY_SET = "mpk_carrequests"
CAP = "45 000 EUR including VAT"
WAITING, APPROVED, REJECTED = 100000001, 100000002, 100000003

TRIGGER = "When_a_row_is_added,_modified_or_deleted"
ROW = "body('Get_the_request')"
REQ_ID = "triggerOutputs()?['body/mpk_carrequestid']"
REQUESTER_EMAIL = f"{ROW}?['owninguser']?['internalemailaddress']"
REQUESTER_NAME = f"{ROW}?['owninguser']?['fullname']"


def text_input(title, placeholder, options=None):
    p = {"title": title, "description": placeholder, "type": "string",
         "x-ms-content-hint": "TEXT", "x-ms-dynamically-added": True}
    if options:
        p["enum"] = options
    return p


def rfi_schema(inputs, required):
    return {"type": "object", "properties": inputs, "required": required}


# ---------- steps (name, kind, details) in execution order, as a tree ----------
details_html = (
    "<p><b>Requester:</b> @{" + REQUESTER_NAME + "}<br>"
    "<b>What the car is for:</b> @{" + ROW + "?['mpk_usage']}<br>"
    "<b>Selected car:</b> @{" + ROW + "?['mpk_selected_car']}<br>"
    "<b>Price:</b> @{" + ROW + "?['mpk_car_price']} EUR<br>"
    "<b>Seats / fuel:</b> @{" + ROW + "?['mpk_seats']} / @{" + ROW + "?['mpk_fuel_type']}</p>"
    f"<p>Company policy: the price cap is {CAP}, electric or hybrid only.</p>"
)

decision_inputs_1 = {
    "decision": text_input("Decision", "Approve, reject, or ask the employee a question",
                           ["Approve", "Reject", "Ask a question"]),
    "comments": text_input("Comments", "Comments for the employee, or your question"),
}
decision_inputs_2 = {
    "decision": text_input("Decision", "Approve or reject", ["Approve", "Reject"]),
    "comments": text_input("Comments", "Comments for the employee"),
}
answer_inputs = {"answer": text_input("Answer", "Your answer to the approver")}


def status_expr(rfi):
    return f"@if(equals(body('{rfi}')?['decision'], 'Approve'), {APPROVED}, {REJECTED})"


def teams_message(rfi):
    return ("<p>Your company car request for <b>@{" + ROW + "?['mpk_selected_car']}</b> was <b>@{if(equals(body('"
            + rfi + "')?['decision'], 'Approve'), 'approved', 'rejected')}</b>.</p>"
            "<p>Comments: @{coalesce(body('" + rfi + "')?['comments'], '-')}</p>")


steps = [
    ("Get the request", "connector", dict(api=DV, op="GetItem", optype="OpenApiConnection", params={
        "entityName": ENTITY_SET,
        "recordId": "@" + REQ_ID,
        "$expand": "owninguser($select=fullname,internalemailaddress)",
    })),
    ("Set waiting for approval", "connector", dict(api=DV, op="UpdateOnlyRecord", optype="OpenApiConnection", params={
        "entityName": ENTITY_SET,
        "recordId": "@" + REQ_ID,
        "item/mpk_status": WAITING,
    })),
    ("Ask the approver", "connector", dict(api=HR, op="RequestForInformation", optype="OpenApiConnectionWebhook", params={
        "RequestForInformationInput/channel": "Outlook",
        "RequestForInformationInput/title": "Company car request: @{" + ROW + "?['mpk_name']}",
        "RequestForInformationInput/message": details_html,
        "RequestForInformationInput/assignedTo": APPROVER,
        "RequestForInformationInput/input": rfi_schema(decision_inputs_1, ["decision"]),
    }, outputs=decision_inputs_1)),
    ("Question for the employee", "ifElse", dict(
        expression={"and": [{"equals": ["@body('Ask_the_approver')?['decision']", "Ask a question"]}]},
        yes=[
            ("Ask the employee", "connector", dict(api=HR, op="RequestForInformation", optype="OpenApiConnectionWebhook", params={
                "RequestForInformationInput/channel": "Outlook",
                "RequestForInformationInput/title": "Question about your company car request",
                "RequestForInformationInput/message": "<p>Your approver has a question about your request for <b>@{"
                    + ROW + "?['mpk_selected_car']}</b>:</p><p>@{body('Ask_the_approver')?['comments']}</p>",
                "RequestForInformationInput/assignedTo": "@{" + REQUESTER_EMAIL + "}",
                "RequestForInformationInput/input": rfi_schema(answer_inputs, ["answer"]),
            }, outputs=answer_inputs)),
            ("Ask the approver again", "connector", dict(api=HR, op="RequestForInformation", optype="OpenApiConnectionWebhook", params={
                "RequestForInformationInput/channel": "Outlook",
                "RequestForInformationInput/title": "Company car request (answered): @{" + ROW + "?['mpk_name']}",
                "RequestForInformationInput/message": details_html
                    + "<p><b>Your question:</b> @{body('Ask_the_approver')?['comments']}<br>"
                    "<b>Employee's answer:</b> @{body('Ask_the_employee')?['answer']}</p>",
                "RequestForInformationInput/assignedTo": APPROVER,
                "RequestForInformationInput/input": rfi_schema(decision_inputs_2, ["decision"]),
            }, outputs=decision_inputs_2)),
            ("Save the decision after the question", "connector", dict(api=DV, op="UpdateOnlyRecord", optype="OpenApiConnection", params={
                "entityName": ENTITY_SET,
                "recordId": "@" + REQ_ID,
                "item/mpk_status": status_expr("Ask_the_approver_again"),
                "item/mpk_decision_comments": "@body('Ask_the_approver_again')?['comments']",
            })),
            ("Tell the employee after the question", "connector", dict(api=TEAMS, op="PostMessageToConversation", optype="OpenApiConnection", params={
                "poster": "Flow bot",
                "location": "Chat with Flow bot",
                "body/recipient": "@{" + REQUESTER_EMAIL + "}",
                "body/messageBody": teams_message("Ask_the_approver_again"),
            })),
        ],
        no=[
            ("Save the decision", "connector", dict(api=DV, op="UpdateOnlyRecord", optype="OpenApiConnection", params={
                "entityName": ENTITY_SET,
                "recordId": "@" + REQ_ID,
                "item/mpk_status": status_expr("Ask_the_approver"),
                "item/mpk_decision_comments": "@body('Ask_the_approver')?['comments']",
            })),
            ("Tell the employee", "connector", dict(api=TEAMS, op="PostMessageToConversation", optype="OpenApiConnection", params={
                "poster": "Flow bot",
                "location": "Chat with Flow bot",
                "body/recipient": "@{" + REQUESTER_EMAIL + "}",
                "body/messageBody": teams_message("Ask_the_approver"),
            })),
        ],
    )),
]

# Human review parameter schema, as the designer writes it (from the msagent E2E fixture)
HR_SCHEMA = {"type": "object", "properties": {"RequestForInformationInput": {"type": "object", "properties": {
    "title": {"type": "string", "title": "Title", "description": "Specify the title of the request.",
              "x-ms-visibility": "important", "x-ms-property-name-alias": "RequestForInformationInput/title"},
    "message": {"type": "string", "title": "Message", "description": "Specify the message for the request.",
                "x-ms-visibility": "important", "x-ms-property-name-alias": "RequestForInformationInput/message"},
    "assignedTo": {"type": "string", "title": "Assigned to (first to respond)", "format": "email",
                   "x-ms-dynamic-list": {"builtInOperation": "AadGraph.GetUsers", "parameters": {},
                                         "itemValuePath": "mail", "itemTitlePath": "displayName"},
                   "description": "Recipient email addresses, UPNs, or Microsoft Entra user ids separated by semicolons. The response from the first user to respond to the request is used.",
                   "x-ms-visibility": "important", "x-ms-property-name-alias": "RequestForInformationInput/assignedTo"},
    "channel": {"type": "string", "title": "Channel", "default": "Outlook", "enum": ["Outlook", "Teams"],
                "x-ms-enum-values": [{"displayName": "Outlook", "value": "Outlook"}, {"displayName": "Teams", "value": "Teams"}],
                "x-ms-visibility": "important", "x-ms-property-name-alias": "RequestForInformationInput/channel"},
    "input": {"type": "object", "title": "Input", "properties": {}, "required": [], "description": "Input definition.",
              "x-ms-visibility": "important", "x-ms-property-name-alias": "RequestForInformationInput/input"},
}, "required": ["assignedTo", "channel", "input", "message", "title"],
    "x-ms-property-name-alias": "RequestForInformationInput"}}, "required": ["RequestForInformationInput"]}


def simple_schema(params, required):
    props = {k: {"type": "integer" if isinstance(v, int) else "string", "title": k.split("/")[-1],
                 "x-ms-property-name-alias": k} for k, v in params.items()}
    return {"type": "object", "properties": props, "required": [r for r in required if r in params]}


nodes, edges, actions_root, mapping = [], [], {}, {}


def action_name(name):
    return name.replace(" ", "_")


def edge(src, tgt, sh="output", th="input"):
    edges.append({"id": f"edge-{src}-{sh}-{tgt}-{th}", "source": src, "target": tgt,
                  "sourceHandle": sh, "targetHandle": th})


def build(seq, container, prev_node, prev_action, prev_handle, x, y):
    """Emit nodes, edges and actions for a sequence. Returns nothing: branches end the sequence."""
    for name, kind, d in seq:
        aname = action_name(name)
        if kind == "connector":
            node_id = nid("connector", aname)
            api = d["api"]
            ui_name, color = CONNECTOR_UI[api]
            cfg = {"apiName": api, "displayName": ui_name, "iconUri": "", "brandColor": color,
                   "operationName": d["op"], "operationType": d["optype"], "connectionName": api,
                   "parameters": d["params"]}
            if api == HR:
                cfg["paletteIconHint"] = "humanReview"
                cfg["parametersSchema"] = HR_SCHEMA
            else:
                cfg["parametersSchema"] = simple_schema(d["params"], ["entityName", "recordId", "poster", "location"])
            out_schema = {"type": "object", "properties": d.get("outputs", {})}
            if d.get("outputs"):
                out_schema["required"] = list(d["outputs"])[:1]
            nodes.append({"id": node_id, "name": name, "type": "connector", "version": 1,
                          "position": {"x": x, "y": y},
                          "data": {"config": cfg, "outcomes": [{"id": "default", "label": "Default", "outcomeSchema": out_schema}]},
                          "measured": {"width": 240, "height": 66}})
            container[aname] = {
                "type": d["optype"],
                "inputs": {"parameters": d["params"],
                           "host": {"apiId": f"/providers/Microsoft.PowerApps/apis/{api}",
                                    "operationId": d["op"], "connectionName": api}},
                "runAfter": {prev_action: ["Succeeded"]} if prev_action else {},
                "metadata": {"description": name, "nodeId": node_id},
            }
        elif kind == "ifElse":
            node_id = nid("ifElse", aname)
            cond_id = str(uuid.uuid5(NS, aname + "/if"))
            nodes.append({"id": node_id, "name": name, "type": "ifElse", "version": 1,
                          "position": {"x": x, "y": y},
                          "data": {"config": {"conditions": [{"id": cond_id, "name": "If",
                                                              "expression": json.dumps(d["expression"], indent=2)}]},
                                   "outcomes": [{"id": f"condition:{cond_id}", "label": "If"},
                                                {"id": "else", "label": "Else"}]},
                          "measured": {"width": 240, "height": 169}})
            yes, no = {}, {}
            container[aname] = {"type": "If", "expression": d["expression"], "actions": yes,
                                "else": {"actions": no},
                                "runAfter": {prev_action: ["Succeeded"]} if prev_action else {},
                                "metadata": {"description": name, "nodeId": node_id}}
        else:
            raise ValueError(kind)
        mapping[node_id] = [aname]
        edge(prev_node, node_id, prev_handle)
        if kind == "ifElse":
            build(d["yes"], yes, node_id, None, f"condition:{cond_id}", x - 300, y + 250)
            build(d["no"], no, node_id, None, "else", x + 300, y + 250)
            return
        prev_node, prev_action, prev_handle = node_id, aname, "output"
        y += 130


trigger_params = {
    "subscriptionRequest/message": 3,           # Modified
    "subscriptionRequest/entityname": "mpk_carrequest",
    "subscriptionRequest/scope": 4,             # Organization
    "subscriptionRequest/filteringattributes": "mpk_submitted_on",
    "subscriptionRequest/filterexpression": "mpk_submitted_on ne null",
}
start_id = nid("start", "trigger")
nodes.append({"id": start_id, "name": "When a row is added, modified or deleted", "type": "start", "version": 1,
              "position": {"x": 250, "y": 0},
              "data": {"config": {"triggerType": "connector", "connector": {
                  "apiName": DV, "operationName": "SubscribeWebhookTrigger",
                  "displayName": "When a row is added, modified or deleted",
                  "operationType": "OpenApiConnectionWebhook", "connectionName": DV,
                  "parameters": trigger_params}},
                  "outcomes": [{"id": "default", "label": "Default",
                                "outcomeSchema": {"type": "object", "properties": {}, "required": []}}]},
              "measured": {"width": 261, "height": 66}})
build(steps, actions_root, start_id, None, "output", 250, 150)

conn_refs = {api: {"api": {"name": api}, "connection": {"connectionReferenceLogicalName": ref},
                   "runtimeSource": "embedded"} for api, ref in REFS.items()}
DESCRIPTION = ("Starts when a company car request is submitted: sets Waiting for approval, asks the approver "
               "(with one optional question to the employee), saves Approved or Rejected with comments and "
               "tells the employee in Teams.")

wf = {"properties": {
    "connectionReferences": conn_refs,
    "definition": {
        "$schema": "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
        "contentVersion": "1.0.0.0",
        "parameters": {"$authentication": {"defaultValue": {}, "type": "SecureObject"},
                       "$connections": {"defaultValue": {}, "type": "Object"}},
        "triggers": {TRIGGER: {
            "type": "OpenApiConnectionWebhook",
            "inputs": {"parameters": trigger_params,
                       "host": {"apiId": f"/providers/Microsoft.PowerApps/apis/{DV}",
                                "operationId": "SubscribeWebhookTrigger", "connectionName": DV}},
            "metadata": {"associatedData": {
                "graph": {"name": "Car Approval", "nodes": nodes, "edges": edges, "connectionReferences": conn_refs},
                "nodeActionMapping": mapping}},
        }},
        "actions": actions_root,
        "outputs": {},
        "description": DESCRIPTION,
        "metadata": {"telemetryMetadata": {"creationSource": "WorkflowDesigner", "modifiedSources": "WorkflowDesigner"}},
    }},
    "schemaVersion": "1.0.0.0"}

(folder / "workflow.json").write_text(json.dumps(wf, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

meta = (folder / "metadata.yml").read_text(encoding="utf-8-sig").splitlines()
out = []
for line in meta:
    if line.startswith("description:"):
        line = "description: " + json.dumps(DESCRIPTION)  # quoted: the text contains ': '
    if line.startswith("connectionReferences:"):
        out.append("connectionReferences:")
        out.extend(f"- {r}" for r in REFS.values())
        continue
    out.append(line)
(folder / "metadata.yml").write_text("\n".join(out) + "\n", encoding="utf-8")
print(f"{len(nodes)} nodes, {len(edges)} edges, {len(mapping)} mapped actions")
