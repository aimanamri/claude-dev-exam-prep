# CCDV-P module notes: D3 Observability and Production Monitoring

> 🏠 [[claude-dev-exam-prep/Developer Exam Prep|Developer index]] · [[claude-dev-exam-prep/04-ccdv-p-blueprint-notes|Blueprint notes]]

3 lessons, approximately 29 minutes. Exam weight: 12%. These are my own summaries of the lessons, read on 2026-12-27. Product names, versions and limits can change.

**The module in one line:** turn on the records before people start, let a deterministic script find the problem, and look at the cause before you increase a budget.

## Visibility: what you can measure

**Turn it on before the first user gets access.** You cannot make records for a time when recording was off.

| Record | Question that it answers | Content of conversations? |
|---|---|---|
| **Compliance API** | What was said? What was shared? | Yes. It also includes audit log events |
| **Audit logs** | Who did what, and when? | No, only metadata |
| **OpenTelemetry** | How do the products run? | Mostly no. Some settings add content |
| **Full data export** | All the data of the organization at one time | Yes. Only the Primary Owner can do it |

**Compliance API**
- It covers chat, and also Cowork and Claude Code sessions.
- The Primary Owner turns it on. The scope of a key is set when you create the key: one organization, or all organizations below the parent.
- A record that no person reads is not a control. Send it to the SIEM (the central security log system) where a named person already does reviews.

**OpenTelemetry**
- For Claude Code, prompt logging is optional and off by default.
- For Cowork in current desktop versions, prompts, responses and tool inputs are off by default. The metadata includes email addresses and folder paths. Filter them in your collector if your policy requires it.

**Retention**

| Item | Rule |
|---|---|
| Default | Content stays until a person deletes it |
| Shortest custom window | 30 days. There is no zero option in this setting |
| Scope | The full organization. The strictest group sets the number for all groups |
| Activity feed in the Compliance API | 6 years, for any window |
| Local transcripts of Cowork and Claude Code | Your custom window, or 6 years if you set none |

- **Deleted content does not come back.** You can change the setting, but not undo the deletion. Agree on the window first.
- After retention deletes a chat, the Compliance API cannot return it. Export what you must keep.
- **Inference hooks** are different. Each prompt goes to your server for an allow or deny decision *before* Claude answers. Use them for content that must never reach Claude.

**Exam trap:** "Show me what Claude answered in this conversation" needs the Compliance API. Audit logs and default telemetry have no content.

**Lesson:** [Visibility: what you can measure](https://academy.claude.com/courses/deploying-claude-enterprise-with-confidence/visibility-what-you-can-measure)

## Closing the loop on metrics

**Idea:** a script watches production. It starts Claude when a metric leaves its normal range. Claude diagnoses, and it acts only through approved paths.

**Control band:** a range around the normal value. The baseline is the mean of the last 30 days. Sigma (σ) is the standard deviation.

| Band | Chance above it (normal distribution) | Action |
|---|---|---|
| 1σ | About 1 in 6 | Write a log only |
| 2σ, or a drift rule | About 1 in 44 | Start Claude **read-only** to diagnose |
| 3σ | About 1 in 740 | Claude can **propose** a pull request or start a **pre-approved runbook** |

- With hourly values, noise alone crosses 3σ approximately one time each month. Thus, also the highest band has gated actions only.
- **Drift rules** (Western Electric) find a slow change that never crosses 3σ: 4 of the last 5 values above 1σ, or 8 values in sequence above the mean.
- **Detection has no model in it.** The script is deterministic, in version control, and has unit tests.
- Remove old outages from the baseline. One very bad hour makes σ large and hides the next incident.

A small version of the detection logic, `bands.py`:

```python
import statistics


def band(history: list[float], latest: float, min_sigma: float = 0.01) -> str:
    """Return the action band for the latest reading."""
    mean = statistics.mean(history)
    sigma = max(statistics.stdev(history), min_sigma)
    recent = [*history, latest]
    if latest > mean + 3 * sigma:
        return "propose"
    slow_drift = sum(v > mean + sigma for v in recent[-5:]) >= 4 or all(v > mean for v in recent[-8:])
    if latest > mean + 2 * sigma or slow_drift:
        return "diagnose"
    return "log" if latest > mean + sigma else "none"
```

- `min_sigma` prevents an alarm for each small change when the baseline is flat. Its unit is the unit of the metric.

**The loop**
1. The script finds a breach and starts Claude in `dontAsk` mode with the tools of that band.
2. Claude writes the diagnosis: evidence, effect, proposed result, open questions. The lesson calls this file `intent.md`.
3. The service owner decides: correct now, schedule, or dismiss. Dismissals help you to adjust the bands.
4. The change goes through the usual pull request gate.
5. **The incident becomes an eval**, so that it cannot come back without a warning.

- At the 3σ band, the allowlist has only the runbook command. If Claude could edit or push, it could change what the runbook does.

| Metric | Example |
|---|---|
| Leading | Time from the breach to a diagnosis in the queue |
| Lagging | Findings that became merged corrections, and repeat incidents of the same type |

**Exam trap:** do not use a model to decide if a metric is abnormal. Use a script for detection and a model for diagnosis.

**Lesson:** [Closing the loop on metrics](https://academy.claude.com/courses/ai-native-sdlc-playbook/closing-the-loop-on-metrics)

## Managing spend

- Enterprise billing usually has a platform fee for each member plus shared token usage. Usage, not only the number of people, makes the bill. Your contract is the correct source.
- Agentic work (Cowork, Claude Code) uses more tokens than one chat message.
- A level without a cap is unlimited.

**A cap is a ceiling. These settings change how fast you get there:**

| Setting | Effect |
|---|---|
| Default model and effort level | The largest effect. Most people never change the default |
| Effort cap, for the organization or a role | Stops high effort for routine work |
| Organization instructions | Soft guidance, for example "give short answers". Not a hard limit |
| Skills | They load only when necessary. This costs less than the same prompt again |
| Habits | Scheduled tasks use tokens when nobody looks at the result. Pause the ones that you do not need |

**Before you increase a cap**
1. Find what used the tokens: which model, which effort, which task.
2. If the configuration is the cause, change the default.
3. If the cap is too low for the real work, increase the cap.
4. Review regularly, in both directions. Start monthly. Review weekly at the start of a rollout.

*Example from the lesson:* a team reached its cap. Most of the cost was the most capable model on routine pull request summaries. The company changed the default model for that role and kept the cap. The volume of work stayed the same.

| Tool | Use |
|---|---|
| Analytics dashboard | The regular review |
| Analytics chat | One question in plain language |
| Analytics API | Reports in your finance system. It **reads** usage |
| Spend Limits API | It **sets** the cap for a member |

**Exam trap:** a request for more budget is a signal to look at the usage. It is not an automatic yes, and it is not an automatic no.

**Lesson:** [Managing spend](https://academy.claude.com/courses/deploying-claude-enterprise-with-confidence/managing-spend)

## Recall questions

1. Which record has the text of a conversation: audit logs or the Compliance API?
2. Why must you turn on the records before the rollout?
3. What is the shortest custom retention window?
4. Which visibility decision can you not undo?
5. What does an inference hook do?
6. What can Claude do at 2σ? At 3σ?
7. Name one drift rule.
8. Why do you remove old outages from the baseline?
9. What do you add to the eval suite after an incident?
10. Which setting usually changes the cost most?
11. What is the difference between the Analytics API and the Spend Limits API?

## Answers

1. The Compliance API. Audit logs have only metadata.
2. You cannot record the past.
3. 30 days.
4. Retention. Deleted content does not come back.
5. It sends each prompt to your server for an allow or deny decision before Claude answers.
6. At 2σ: read-only diagnosis. At 3σ: a pull request or a pre-approved runbook.
7. 4 of the last 5 values above 1σ, or 8 values in sequence above the mean.
8. They make σ large and hide the next incident.
9. A case that fails if the same problem comes back.
10. The default model and effort level.
11. The first reads usage. The second sets caps.
