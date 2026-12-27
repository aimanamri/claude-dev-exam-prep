# CCDV-P module notes: D5 Evaluation Engineering and Quality Assurance

> 🏠 [[claude-dev-exam-prep/Developer Exam Prep|Developer index]] · [[claude-dev-exam-prep/04-ccdv-p-blueprint-notes|Blueprint notes]]

2 lessons, approximately 14 minutes, plus 1 public lesson that the prep page links to. Exam weight: 12%. These are my own summaries of the lessons, read on 2026-12-27. Product names, versions and limits can change.

**The module in one line:** a change to a prompt, a tool or a configuration is a code change. Test it with a fixed set of cases, and block the merge if the score goes down.

## Creating tools that Claude picks

**Start with the definition.** Claude sees only the tool definition and the results. It never sees your function.

| Part | Rule |
|---|---|
| `name` | Clear and specific |
| `description` | The most important part. Write at least 3 to 4 sentences |
| `input_schema` | Give each parameter a type and its own description. Include the format, for example `MEG-YYYY-NNNN` |
| `input_examples` | Optional. Each example must be valid for the schema, or the API returns error 400 |

**A description answers four questions**
1. What does the tool do?
2. When do you use it, and when do you **not** use it? Name the other tool.
3. What does each parameter mean?
4. What does the tool **not** return?

**Combine tools that overlap.** The lesson had 6 small tools. Four of them returned one fact each about a project. They became one tool with a `fields` parameter.

| Tool set | Tools | Correct tool calls |
|---|:-:|:-:|
| Small tools with one-line descriptions | 6 | 14 of 30 (47%) |
| Combined tools with full descriptions | 3 | 26 of 30 (87%) |

The model was the same in both runs. Only the definitions changed.

**Find the part that is wrong. Change only that part. Run the eval again.**

| Symptom | Change |
|---|---|
| Wrong tool, or too many calls | The description. Combine tools that overlap |
| Wrong type or format of a value | The parameter description, the schema and `input_examples` |

**Exam trap:** do not move to a more capable model before you examine the tool definitions.

**Lesson:** [Creating tools that Claude picks](https://academy.claude.com/courses/tool-use-with-the-messages-api/creating-tools-that-claude-picks)

## Continuous evals in CI

**What you test here:** the configuration of a coding agent (`CLAUDE.md`, skills, hooks), not only the code.

**Steps**
1. Collect 20 to 50 tasks that your team recently completed, with the accepted result.
2. Write each task as a prompt plus checks: tests pass, lint is clean, the policy is followed.
3. Run the suite on a schedule **and** for each change to the configuration.
4. Block the merge if the pass rate goes below the threshold.
5. Add one eval for each production incident. The team that owned the incident writes it.

- The suite is not fixed. When models improve, some cases become too easy. Add new cases from monitoring.

**Design details that the lesson teaches**

| Detail | Why |
|---|---|
| Start each run from the commit **before** the original change | The agent gets the same start state |
| Copy in the `CLAUDE.md` and `.claude/` from the branch | This is the configuration under test |
| Delete the eval files from the working copy | The agent must not find its own checks |
| Run the checks from a copy made before the run | The agent cannot easily change the grader |
| Check that the expected file **changed** | If not, a run that does nothing passes |
| List the folders that a run can change | A run that edits the `Makefile` fails |
| Test behavior, not text | A log check runs the code and reads the log. It does not search for a variable name |
| No `--bare` flag | `--bare` skips `CLAUDE.md`, skills and hooks. Those are the items under test |

**Required checks and path filters:** if a path filter skips a required workflow in GitHub, the check stays "pending" and the pull request cannot merge. Start the workflow always. Exit early with success if the configuration did not change.

*Example:* a pull request removes one line from `CLAUDE.md` about logs, because a hook already looks for tagged personal data. The eval fails: the agent logs the full response, and a free-text field in it has a name and a phone number. The tag check passed, but the behavior check failed.

| Metric | Example |
|---|---|
| Leading | Pass rate over time, and time from an incident to a permanent eval |
| Lagging | Regressions found in CI compared with regressions found in production |

**Exam trap:** two controls that look the same can cover different cases. Do not remove one before the eval proves it.

**Lesson:** [Continuous evals in CI](https://academy.claude.com/courses/ai-native-sdlc-playbook/continuous-evals-in-ci)

## Evals in production: CI, batch, and drift

Two things change after launch: **your prompt** and the **real inputs**. Thus, test each edit, and also grade live traffic.

| Layer | When | Size | API | Purpose |
|---|---|---|---|---|
| **Smoke eval** | Each pull request | A few cases that cover each input type. 10 of 50 in the lesson | Standard. A person waits | Block a bad edit |
| **Full suite** | Each prompt or model change | All cases, for each model | Batch, 50% of the price | Compare models and prompts |
| **Live sample** | Each night | 1 to 5% of the traffic | An LLM judge | Find drift |

**The merge gate**
- Set a threshold. The lesson uses 88%, which means that 9 of 10 cases must pass.
- Make the check **required** in branch protection. Without this rule, a red check is only a warning.
- The workflow posts the failed cases on the pull request.

**The batch run**
- Give each request a unique `custom_id`, for example case + model. Results can arrive in **any order**.
- Read `request_counts` before you calculate a score. A batch expires after 24 hours. Expired requests have no answer and no cost.
- Thinking tokens count in `max_tokens`. If the limit is too small, the response can stop before the text.

```python
def score(expected: dict[str, str], answers: dict[str, str]) -> tuple[float, list[str]]:
    """Return the pass rate and the IDs with no answer. Missing answers count as failures."""
    missing = [cid for cid in expected if cid not in answers]
    passed = sum(answers.get(cid) == want for cid, want in expected.items())
    return passed / len(expected), missing
```

**Drift**
- Drift is a slow loss of accuracy because real inputs change. CI stays green, because the suite has only old inputs.
- Live traffic has no expected answers. Use an LLM judge with a rubric. A person must read some of the judge's results regularly.
- Alert when the score is more than **two standard deviations** below the average of recent nights. This prevents alarms for noise.
- Each confirmed failure becomes a new case in the full suite.
- The 1 to 5% and the two standard deviations are start values. Adjust them for your traffic.

**Exam trap:** "CI is green, but customers complain" usually means drift or missing cases. The answer is to sample live traffic, not to run the same suite again.

**Lesson:** [Evals in production: CI, batch, and drift](https://academy.claude.com/courses/introduction-to-evals/evals-in-production). It is on the public Academy. The course on the prep page does not include it.

## Recall questions

1. Claude selects the wrong tool. What do you examine first?
2. Name the four questions that a tool description answers.
3. Claude sends `0142`, but your code needs the full number. What do you change?
4. How many real tasks do you collect for the first agent eval suite?
5. Why does an eval check that a file changed?
6. Why is `--bare` wrong for this suite?
7. Why is a path filter a problem for a required check?
8. What makes a red check block the merge?
9. Why does each batch request need a `custom_id`?
10. CI is green, but quality goes down. What is this, and how do you find it?
11. When does the nightly job send an alert?

## Answers

1. The tool definition, and first the description.
2. What it does, when to use it and not to use it, what the parameters mean, and what it does not return.
3. The parameter description (with the format) and `input_examples`.
4. 20 to 50.
5. A run that changes nothing can pass all the other checks.
6. It skips `CLAUDE.md`, skills and hooks, which are the items under test.
7. The skipped check stays pending, and the merge is blocked.
8. A branch protection rule that makes the check required.
9. Results can arrive in any order.
10. Drift. Grade a sample of live traffic with a judge.
11. When the score is more than two standard deviations below the recent average.
