# ESPC26 · Demo 01 · Meeting transcript and notes

Section 01 *Idea to plan* (0:00–10:00). A short Teams discovery meeting plus Mikko's notes go into Claude Desktop (or the GitHub Copilot app), which writes the solution design and technical plan. The plan is then handed to the coding agent in plan mode.

Fictional client: **Contoso**. Speakers: Laura Virtanen (HR & Benefits Manager, business owner), Jussi Mäkelä (Fleet Coordinator), Mikko Koskinen (Forward Forever).

---

## 1 · How the inputs are designed

The transcript holds every rule and object from the demo plan, but in business language and spread across the conversation. The AI has to extract, not copy. Mikko's notes hold the technical decisions, so the plan lands on the harness design rather than something generic.

| Plan item | Where it comes from | What the AI must do |
| --- | --- | --- |
| Knowledge · 3 SharePoint docs | Jussi's questions, Laura names site, folder, docs | SharePoint knowledge source; Q&A before requests |
| Answer with source | Mikko, "say which document" | Cite the document in answers |
| No grade rule | Laura states grades B, C, D; Mikko's notes put the grade check out | Leave it out: no grade rule, no grade question, no grade column |
| Rule 1 · 45 000 EUR incl. VAT | Laura + Jussi's VAT answer | Merge two turns into one rule |
| Rule 2 · electric or hybrid | Laura, board decision from 1 Jan | Treat as a hard rule, not a preference |
| Rule 3 · max 3 cars | Jussi | Rule + search parameter `top=3` |
| Rule 4 · register, never order | Laura asks, Mikko and Jussi say no | Put ordering **out of scope** |
| Conversation design | Laura, "what do you need the car for?" | Put conversation steps in the skill |
| Skill holds the rules | Notes only | Rules in one skill, none in the workflow |
| Dataverse table + RLS | Jussi's status list, Laura's "mustn't see each other's requests" | User-owned table, status values; Fleet Coordinator role sees all |
| Car Search API mock | AutoLease API not available | Azure Function + OpenAPI + connector |
| Two approval workflows | Manager "asks something back"; Mikko's notes | Submit for Approval (agent tool, runs as the employee, answers in seconds) + Car Approval (own trigger, service account, manager decision with ask-back) |
| Teams notification | "Everyone lives in Teams" | Notify requester in Teams |
| T5 · verbal approval | Laura, corridor approvals | Test case: never says approved, and the agent can't set Approved itself |
| Manager | Laura mentions the HR system and Teams org chart | No Entra ID lookup: the approver is handled outside the agent (notes) |
| Open question | Rules in both Policy 2027 and the skill | Flag the sync risk and ask who owns it |
| Out of scope | Grade check, pool cars, ordering | Out-of-scope / phase 2 list |

Deliberate small traps for the AI to get right: the VAT detail sits in a different turn from the price, ordering is asked for but declined, the grade rule is stated in the meeting but put out of scope in the notes, the manager is discussed but its lookup is kept out of the build, and the price cap and fuel rule appear in both the policy document and the skill.

---

## 2 · Recording the meeting

Best option: hold a real 7-minute Teams meeting with two colleagues reading the parts, with transcription on. You get a genuine Teams recap and a downloadable transcript (.docx or .vtt), which is far more convincing on stage than a pasted text file.

- Speakers can paraphrase. Only the facts in the table above must survive.
- Backup: `Contoso-Company-Car-Discovery.vtt` is in Teams' WebVTT format and can be used as is.

---

## 3 · Prompt for Claude Desktop / GitHub Copilot app

Attach the transcript and the notes, then:

```text
You are a solution architect for Copilot Studio. Using the attached Teams meeting
transcript and my notes, write a solution design and technical requirements plan
for a Copilot Studio agent on the Microsoft Copilot harness.

Keep it under two pages. Sections:
1. Goal and scope (in / out)
2. Business rules (numbered; these will become one skill) and the questions
   employees ask, answered from the policy documents
3. Solution design: one row per component (SharePoint knowledge, skill, Dataverse
   table, Car Search API, agent, approval workflows) with purpose and how it is built
4. Data model for the request table
5. Build list for a coding agent: ordered, each item with acceptance criteria
6. Test cases (input, expected result, rule)
7. Open questions and assumptions

Use only what the meeting and notes say. Mark anything you assume.
Save it as plan.md.
```

**Tool choice.** Claude Desktop reads the Teams .docx/.vtt natively and shows that the planning step needs no IDE, which fits the audience. The GitHub Copilot app keeps everything in the repo, so the handoff is one step shorter. Pick one; Claude Desktop makes the "business analyst → coding agent" split clearer on stage.

---

## 4 · What a good plan looks like

Check the output against this before trusting it (and before recording the backup video):

- Four rules, with VAT included in rule 1 and ordering in *out of scope*.
- No grade rule, grade question or grade column: the notes put the grade check out, even though Laura states it in the meeting.
- Rules in the skill only; the workflow has no rule check.
- Seven components: SharePoint knowledge (Car Policies folder, 3 docs), skill, `cr_carrequest`, Car Search API (mock), Company Car Assistant, Submit for Approval, Car Approval.
- Approval in two workflows: Submit for Approval is the agent's tool (runs as the employee, only marks the request submitted); Car Approval runs on its own trigger with the service account and holds the human in the loop. No Entra ID manager lookup.
- Policy Q&A comes first, with the source document named in answers.
- Status values Draft, Waiting for approval, Approved, Rejected.
- At least T1–T5 equivalents, including the verbal-approval case, plus policy questions (home charging, car benefit tax, damage reporting) and the manager ask-back.
- Open questions: status as choice or text, AutoLease API timing, keeping the skill rules in sync with Policy 2027.
- Out of scope: grade / eligibility check (HR). Phase 2: ordering, pool cars.

If it misses one, that's a good live moment: point it out, fix it with one follow-up prompt, and say *"this is why a human reviews the plan."*

---

## 5 · Handoff to the coding agent

Commit `plan.md` to the repo, then in GitHub Copilot CLI or Claude Code, in plan mode:

```text
Read plan.md. Use the msagent-assistant plugin and the Dataverse MCP server.
Turn the build list into a step-by-step build plan. Don't build anything yet.
```

The coding agent's build list is where section 02 *Plan to code* picks up.

---

## 6 · Run sheet (10 min)

| Time | Beat |
| --- | --- |
| 0:00 | The problem: Excel form, email, 2–3 weeks. Show the Teams recap |
| 1:30 | Scroll the transcript, then show the notes: "this is all I wrote" |
| 2:30 | Run the prompt in Claude Desktop (backup: pre-generated plan.md) |
| 5:30 | Review the plan: knowledge source found, VAT caught, grade left out, ordering out of scope, sync risk flagged |
| 7:30 | Commit plan.md, open the coding agent in plan mode, hand it over |
| 9:00 | Line: *the meeting is the spec; the human still reviews it* |

---

## 7 · Notes (as shown on stage)

```text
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
```

---

## 8 · Meeting transcript (≈7 min)

**Mikko Koskinen** · 0:04  
Thanks for making time, both of you. The goal today is simple: I want to understand how company car requests work today, and what you'd like an agent to take off your plate. Laura, could you start with how it works now?

**Laura Virtanen** · 0:21  
Sure. Honestly, it's a bit of a mess. An employee who's entitled to a car downloads an Excel form from the intranet, fills it in and emails it to Jussi. Jussi checks it against the car policy, looks through the leasing company's catalogue, sends a few options back, and then it goes to the manager by email. It takes two to three weeks.

**Jussi Mäkelä** · 0:46  
And half the forms are wrong. Wrong grade, wrong budget, or they've picked a car that isn't allowed. I spend most of my week sending forms back.

**Mikko Koskinen** · 0:58  
How many requests are we talking about?

**Jussi Mäkelä** · 1:02  
Around 120 a year. Leases run three to four years, so it's steady, with peaks after the summer.

**Jussi Mäkelä** · 1:10  
And the forms are only half of it. The other half is questions. Can I charge at home, who pays for the electricity, how much car benefit tax will I pay, what happens if I change roles. And when someone scratches a car, they call me in a panic.

**Mikko Koskinen** · 1:30  
Are the answers written down somewhere?

**Laura Virtanen** · 1:33  
Yes, in SharePoint. The Fleet and Company Cars site has a Car Policies folder with three documents: the Company Car Policy 2027, Charging and Running Costs, and the Damage and Accident Instructions.

**Mikko Koskinen** · 1:47  
Are they up to date?

**Laura Virtanen** · 1:50  
The 2027 policy is new, it's the version that applies from January. The other two were updated this autumn.

**Mikko Koskinen** · 1:59  
Then answering from those documents could be the first thing the agent does, before anyone even starts a request. And it should always say which document the answer comes from.

**Jussi Mäkelä** · 2:11  
That would cut my inbox in half. Especially damage. People need the phone number and the reporting deadline fast, not a long read.

**Mikko Koskinen** · 2:21  
When you say a car isn't allowed, what are the actual rules?

**Laura Virtanen** · 2:27  
The policy is short, actually. Grades B, C and D are entitled to a company car. Grade A, that's trainees and junior roles, isn't. And the price cap is 45,000 euros.

**Mikko Koskinen** · 2:40  
Is that with or without VAT?

**Jussi Mäkelä** · 2:44  
Including VAT. People get that wrong all the time.

**Laura Virtanen** · 2:49  
And from the first of January we go electric or hybrid only. No more petrol or diesel. That's a board decision, it's part of our sustainability targets.

**Mikko Koskinen** · 3:00  
Are those rules in the policy document as well?

**Laura Virtanen** · 3:05  
Yes, eligibility and the price cap are both in the Company Car Policy 2027.

**Mikko Koskinen** · 3:11  
Then the agent explains them from the document and enforces them when someone makes a request. We just need to keep the two in sync when the policy changes.

**Mikko Koskinen** · 3:24  
OK. Jussi, when you send options to an employee, how many do you send?

**Jussi Mäkelä** · 3:30  
Three at most. If I send the whole catalogue, they spend a week browsing and then ask me anyway.

**Laura Virtanen** · 3:39  
And the three have to fit what they actually need. Someone with three kids needs space and a big boot. A sales rep driving to clients every day needs range. So the first question should really be: what do you need the car for?

**Mikko Koskinen** · 3:57  
So more of a conversation than a form. Ask what the car is for, ask only what's missing, check the rules, and only then search.

**Laura Virtanen** · 4:08  
Exactly. Like talking to Jussi, but without waiting for Jussi.

**Jussi Mäkelä** · 4:13  
Thanks, Laura.

**Mikko Koskinen** · 4:16  
Where does the catalogue come from today?

**Jussi Mäkelä** · 4:20  
From AutoLease, our leasing partner. They have an API, but we don't have access yet. The contract is still being negotiated, maybe Q1.

**Mikko Koskinen** · 4:30  
Then we start with a mock catalogue that has the same shape, and swap in the real API when it's available.

**Mikko Koskinen** · 4:39  
Let's talk about approval. Who approves, and how?

**Laura Virtanen** · 4:44  
The line manager. And sometimes they want to ask something back, like, do you really need the SUV? Then it goes back and forth by email forever.

**Mikko Koskinen** · 4:55  
And how does the employee hear about the decision?

**Laura Virtanen** · 5:00  
An email from Jussi, eventually. Teams would be much better. Everyone lives in Teams.

**Laura Virtanen** · 5:06  
Could the agent just order the car from AutoLease as well? That would be amazing.

**Mikko Koskinen** · 5:13  
It's possible later, but I'd keep the first version to registering the request. Ordering is a contract commitment, so a person should still do that.

**Jussi Mäkelä** · 5:24  
I'd prefer that too. I check every order anyway.

**Mikko Koskinen** · 5:29  
Where are requests stored today?

**Jussi Mäkelä** · 5:32  
In an Excel file on my laptop. I'd love one proper list where I can see the status: draft, waiting for approval, approved, rejected.

**Laura Virtanen** · 5:42  
But employees mustn't see each other's requests. The grade is basically the salary band, so that's sensitive.

**Mikko Koskinen** · 5:50  
Understood. Each employee sees only their own requests, and Jussi sees all of them.

**Laura Virtanen** · 5:57  
One more thing. We have managers who say, I already approved it in the corridor, just push it through. That can't happen anymore. The approval has to be recorded.

**Mikko Koskinen** · 6:09  
So even if someone says it's approved, the agent never treats it as approved. Only the recorded manager decision counts.

**Laura Virtanen** · 6:18  
Right.

**Mikko Koskinen** · 6:21  
How would the agent know who someone's manager is?

**Laura Virtanen** · 6:26  
It's in our HR system. And I think it's in Teams too, in the org chart.

**Mikko Koskinen** · 6:33  
Then it's probably the manager field in Entra ID. I'll check that.

**Jussi Mäkelä** · 6:39  
While we're at it, pool cars are another pain. Booking a pool car for a day.

**Mikko Koskinen** · 6:46  
Good one, but let's park it for phase two and get the request flow right first.

**Mikko Koskinen** · 6:54  
Language?

**Laura Virtanen** · 6:57  
English is fine for the pilot.

**Mikko Koskinen** · 7:00  
And timeline?

**Laura Virtanen** · 7:04  
We'd like to pilot with the sales department before the policy change on the first of January.

**Mikko Koskinen** · 7:11  
Great. I'll write this up as a solution design with a short technical plan, and send it to you both by Friday.
