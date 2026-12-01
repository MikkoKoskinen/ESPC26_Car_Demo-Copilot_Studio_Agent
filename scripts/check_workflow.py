"""Check a designer-shape workflow.json: graph nodes, edges, mapping, nodeIds, runAfter and references."""
import json, re, sys

wf = json.load(open(sys.argv[1], encoding="utf-8-sig"))["properties"]
d = wf["definition"]
(tname, trig), = d["triggers"].items()
ad = trig["metadata"]["associatedData"]
nodes = {n["id"]: n for n in ad["graph"]["nodes"]}
mapping = ad["nodeActionMapping"]
errors = []

actions = {}


def walk(container, scope):
    names = set(container)
    for name, a in container.items():
        actions[name] = a
        for dep in a.get("runAfter", {}):
            if dep not in names:
                errors.append(f"{name}: runAfter {dep} not in the same scope")
        if a["type"] == "If":
            walk(a["actions"], name + "/if")
            walk(a["else"]["actions"], name + "/else")


walk(d["actions"], "root")

for name, a in actions.items():
    node = a.get("metadata", {}).get("nodeId")
    if node not in nodes:
        errors.append(f"{name}: nodeId {node} missing from graph")
    elif mapping.get(node) != [name]:
        errors.append(f"{name}: nodeActionMapping mismatch for {node}")
for node_id, names in mapping.items():
    for n in names:
        if n not in actions:
            errors.append(f"mapping {node_id} -> {n}: no such action")
starts = [n for n in nodes.values() if n["type"] == "start"]
if len(starts) != 1:
    errors.append("expected exactly one start node")
for n in nodes.values():
    if n["type"] != "start" and n["id"] not in mapping:
        errors.append(f"node {n['name']} not mapped")
targets = {}
for e in ad["graph"]["edges"]:
    for end in ("source", "target"):
        if e[end] not in nodes:
            errors.append(f"edge {e['id']}: unknown {end}")
    targets.setdefault(e["target"], []).append(e)
for n in nodes.values():
    if n["type"] != "start" and len(targets.get(n["id"], [])) != 1:
        errors.append(f"node {n['name']}: {len(targets.get(n['id'], []))} incoming edges")

# expression references point at real actions
text = json.dumps(d["actions"])
for ref in set(re.findall(r"body\('([^']+)'\)", text)):
    if ref not in actions:
        errors.append(f"expression references unknown action {ref}")

used = {a["inputs"]["host"]["connectionName"] for a in actions.values() if "host" in a.get("inputs", {})}
used.add(trig["inputs"]["host"]["connectionName"])
if used != set(wf["connectionReferences"]) or used != set(ad["graph"]["connectionReferences"]):
    errors.append(f"connection references {sorted(wf['connectionReferences'])} != used {sorted(used)}")

print(f"trigger {tname}; {len(nodes)} nodes, {len(actions)} actions, {len(ad['graph']['edges'])} edges")
print("\n".join(errors) if errors else "OK: graph, mapping, runAfter, expressions and references are consistent")
sys.exit(1 if errors else 0)
