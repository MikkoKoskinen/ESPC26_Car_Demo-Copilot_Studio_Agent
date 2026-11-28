# 2026-11-28 · Car request skill and its first test set

**Goal:** build item B6 from [`agent-plan.md`](../../Planning/agent-plan.md): the `company-car-request` skill from section 5.1, and a first Evaluate test set for it (part of B11).
**Result:** `behaviors/company-car-request/` in the agent workspace with `SKILL.md` and a generated `skill.mcs.yml`, deployed to the development draft (not published). The test set *Car request rules (T1 T2 T3 T4 T5 T8 T9)*, created but not run yet.

## Tools

- **Claude Code** (CLI, Opus) in the repo folder.
- **`msagent` CLI** 0.2.198-beta: `agent show`, `auth status`, `agent pull`, `agent deploy`, `agent eval testset create --from-csv`.
- Python (`zipfile`) to read the policy .docx text for the expected answers.
- **`msagent-assistant` plugin** 1.0.2, **`deploy-agent` skill** for the push, and the **`add-skill` skill**. It routes "create a skill from requirements" to its authoring guide, then imports with its bundled helper (`add-skill.bundle.js import`).

## What happened

1. **Checked the plan against the repo.** B1–B4 done, B7 partly (instructions, knowledge), B5 (custom connector) still open. The skill (B6) doesn't depend on the connector, so it came next.
2. **Wrote `SKILL.md` in a scratch folder** outside the workspace, as the skill asks, word for word from plan 5.1. The folder name has to match the `name` in the frontmatter.
3. **Dry run, then import** into `Copilot Studio/Company Car Assistant/` (the authored workspace, not the registration root). No warnings. The helper read the agent's schema name from `settings.mcs.yml` and generated the anchor `skill.mcs.yml` (`kind: InlineAgentSkill`, `authoringSource: Upload`, schema name `mpk_companycarassistant.skill.companycarrequest_yjB`).
4. **Checked locally:** `SKILL.md` identical to the source, anchor description matches the frontmatter, single-file skill so no bundle or sidecars, no other files changed.
5. **Deployed with `deploy-agent`.** The agent was already connected, so the skill pulls first. It asked Claude to snapshot every authored file (with hashes, in a scratch folder) and to get explicit consent for the pull, because a pull can overwrite local files. Pull: up to date. `msagent agent deploy` without `--publish`: `deployment-submitted`, 1 component pushed, no warnings, `published: false`.
6. **Round-trip pull** to confirm the cloud accepted the skill: up to date, `SKILL.md` unchanged. Mikko confirmed the skill in the portal and ran a chat check.
7. **Test set for the skill before any tools exist.** The skill's steps 1–4 (purpose, missing details, rule check, confirmation) need no tools, so most request cases can already be tested, if each expected answer stops before step 5 (save). Claude wrote `Evaluations/car-request-rules.csv` with T4, T2, T3, T5, T8 (two turns: tax question, then "I'd like to request one"), T9 and T1 up to the confirmation step. The tax and price-cap answers come from the text of *Contoso Company Car Policy 2027*. `msagent agent eval testset create --from-csv` created it as a 7-conversation multi-turn test set.

## Decisions

- **Upload layout, not inline.** The plugin's default: a real `SKILL.md` plus a generated companion. The skill text stays readable and diffable in Git.
- **Test now, extend later.** The rules test set is scoped to what works without tools rather than waiting for B5 and B7. T1, T2 and T5 get extended with the Draft row and the search results once the tools are attached.
- **Kept the text exactly as in 5.1**, which is B6's acceptance criterion. Tool and column names aren't in the skill yet: the Dataverse MCP and Car Search tools aren't attached, and only two `mpk_` column names are confirmed. Wording like "Save it to the Company Car Request table" leaves the tool choice to the orchestrator.

## Gotchas

- **Don't hand-write `skill.mcs.yml`.** The helper owns it; to change the description, edit `SKILL.md` and re-import (overwriting needs `--force`).
- **Import is local only.** The skill reaches Copilot Studio with the next `msagent agent deploy`.
- **The CLI rewrites `skill.mcs.yml` on the round trip.** After deploy and pull, `authoringSource: Upload` was replaced by `skillFolderName: company-car-request`, while the pull still reported `up-to-date` with no changes. The hash comparison against the snapshot caught it. The CLI's version was kept.

## Next

Add test methods (Compare meaning) and run *Car request rules* from the portal; watch for the agent claiming it saved a request or showing invented cars while no tools are attached. Then B5 (custom connector) and the rest of B7 (Dataverse MCP with 5 tools, Car Search connector, Work IQ removed), so T1–T5 can be tested.
