# CCDV-P module notes: D4 Advanced Debugging and Incident Response

> 🏠 [[claude-dev-exam-prep/Developer Exam Prep|Developer index]] · [[claude-dev-exam-prep/04-ccdv-p-blueprint-notes|Blueprint notes]]

4 lessons, approximately 40 minutes. Exam weight: 10%. These are my own summaries of the lessons, read on 2026-12-27. Product names, versions and limits can change.

**The module in one line:** Claude collects the evidence and writes the first draft. A person approves the rollback, sends the reply and owns the result.

**Important:** the four lessons are use cases for Claude Tag (Claude in Slack) and Claude Cowork. The exam domain also covers traces, failure classes and multi-agent faults. For these subjects, read D4 in the [[claude-dev-exam-prep/04-ccdv-p-blueprint-notes|blueprint notes]].

## Triage on-call alerts and diagnose incidents

**Problem:** the on-call engineer must first find out if the alert is real and what changed.

**Setup**
1. Add Claude Tag to the on-call channel. Connect monitoring, paging and the code host.
2. Turn on proactive replies, so that Claude reads each alert without a mention from a person.
3. Send the job **one time** as a standing instruction. Include the runbook, the owners, who to mention, and the rule that a rollback waits for approval.

**The flow**

| Step | Who |
|---|---|
| Read the alert, dashboards, logs and recent deployments | Claude |
| Post in the alert thread: what broke, why, and a proposed correction | Claude |
| Check that the deployment came **before** the metric changed | On-call engineer |
| Approve the rollback | On-call engineer |
| Run the rollback step and confirm the recovery | Claude, if the channel has this access |
| Open a **draft** pull request and an incident summary | Claude |

**Extensions**
- A scheduled check compares the dashboard with its last state. This finds slow problems that do not send a page. It posts only when something changed.
- A weekly handoff collects the alert threads for the next engineer. Include the time zone.
- In a channel with much noise, say which posts Claude must examine and which it must ignore.

**Exam traps**
- A deployment close to the incident is a **hypothesis**, not a cause. Check the time order first.
- What Claude can do depends on the access of the channel, not on the text of the instruction.
- Mitigate first (roll back). Then make the permanent correction.

**Lesson:** [Triage on-call alerts and diagnose incidents](https://academy.claude.com/use-cases/triage-on-call-alerts-and-diagnose-incidents)

## Triage escalations and alert a person only for a P1

**Problem:** a support team looks at each escalation to find the one that is urgent.

**What Claude does for each escalation, in its own thread**
- It sets a severity.
- It finds related tickets and possible duplicates.
- It tags the team that owns the problem.
- It drafts a first response.
- It mentions a **person** only for a P1.

**What stays with a person**

| Action | Why |
|---|---|
| Send the customer reply | Claude drafts, a person sends |
| Merge duplicate tickets | Claude marks the possible duplicate. Open the matched ticket first |
| Correct a severity or owner | Reply in the thread. Ask Claude to remember the correction for the channel |

- Give the severity levels, the owners and the P1 contact if the channel history does not show them.
- **A group of reports can change the severity.** In the lesson, three related reports made one problem a P1. One ticket alone did not show it.
- If the automatic replies are too much, turn them off. Then Claude replies only to a mention.

**Exam trap:** if each alert goes to a person, people stop reading them. Put the threshold in the instruction, and keep the page for the P1.

**Lesson:** [Triage escalations automatically and alert a person only for a P1](https://academy.claude.com/use-cases/watch-the-escalations-channel-and-page-only-for-p1)

## Draft the incident postmortem

**Goal:** an internal, blameless document with a timeline, a root cause and owners.

**Sources:** the incident channel, the paging tool, graphs, logs and your template.

**What a good prompt asks for**

| Instruction | Effect |
|---|---|
| Reconstruct the events **with timestamps** | The timeline comes from evidence, not from memory |
| Separate the **root cause** from the **contributing factors** | You get a chain of causes, not one simple explanation |
| Be blameless: describe the system, not the person | People can speak openly |
| Give each action item an owner | The actions get done |
| Use our template | The draft fits your sections and severity levels |
| Mark the parts that are uncertain | You know where to look first |

**Make it repeatable**
1. Do the task one time and correct the result.
2. Save it as a skill with your template, severity levels and language rules.
3. Schedule it to run on resolved incidents.
4. Share the skill with the on-call team.

- Limit: a scheduled task that uses a folder on your computer needs the computer on and the desktop application open.

**Exam trap:** the draft is the start of the review, not the result. A person checks the causes.

**Lesson:** [Draft the incident postmortem](https://academy.claude.com/use-cases/incident-postmortem)

## Support incident postmortem

**Goal:** a document that a **customer** can read. The data is the same, but the reader is different.

| | Internal postmortem | Customer review |
|---|---|---|
| Reader | Engineers | Customers and account managers |
| Focus | Causes and action items | Effect, duration, and what you do next |
| Numbers | Error rate, latency | How many customers, for how long |
| Suspect deployments and customer quotes | In the document | Only in an internal appendix |

**What a good prompt asks for**
- **Name the reader first.** This changes the tone and the content.
- **Ask for numbers:** how many customers and for how long. You need them for the SLA credit discussion.
- **Limit the time range:** tickets from the incident window, and deployments from the 24 hours before it. This keeps the list of suspects short.
- **Ask for direct quotes** from customers, in the internal appendix.
- **Delete the internal appendix before you send the document.**

**Schedule rule from the lesson:** if the draft file already exists, do not overwrite it. Tell the owner. This makes the job safe to run again.

- *Python comparison:* this is `open(path, "x")`. It fails if the file exists, but `"w"` destroys the content.

**Exam trap:** the largest risk is internal data in an external document. A manual check before you send is part of the process.

**Lesson:** [Support incident postmortem](https://academy.claude.com/use-cases/support-incident-postmortem)

## Pattern of the four lessons

| Question | Answer in all four lessons |
|---|---|
| Where does the evidence come from? | The systems of record, through connections. Not from memory |
| What does Claude make? | A diagnosis, a severity or a draft |
| What does a person do? | Approve the rollback, send the reply, check the causes |
| How does it become repeatable? | A standing instruction or a skill, then a schedule |
| How does it improve? | Corrections in the thread, saved for the channel or in the skill |

## Recall questions

1. What must you check before you say that a deployment caused an incident?
2. Who approves the rollback?
3. Which problems does a scheduled dashboard check find, that paging does not?
4. When does Claude mention a person in the escalation channel?
5. What can three related reports change?
6. What is the difference between a root cause and a contributing factor in the prompt?
7. What does "blameless" mean for the text?
8. Which two numbers does a customer review need?
9. What must you delete before you send the customer review?
10. A scheduled job finds that its output file exists. What must it do?

## Answers

1. That the deployment occurred before the metric changed.
2. The on-call engineer.
3. Slow problems that do not cross the alert threshold.
4. Only for a P1.
5. The severity. Together they can be a P1.
6. The root cause starts the failure. The factors made it possible or made it worse.
7. It describes what the system did, not who made an error.
8. How many customers, and for how long.
9. The internal appendix with quotes and suspect deployments.
10. Keep the file and tell the owner.
